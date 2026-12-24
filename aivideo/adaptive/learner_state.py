"""Small, file-backed learner state store for adaptive follow-up lessons.

The render pipeline remains stateless: a learner profile describes the lesson
being generated, while this module records the learner's observed outcomes so
the next lesson can be recommended consistently across browser sessions.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from threading import RLock
from typing import Any


_LEARNER_ID = re.compile(r"^[A-Za-z0-9_-]{1,80}$")
_SKILLS = ("beginner", "intermediate", "advanced")
_STYLE_PRESET = {
    "visual": "visual",
    "auditory": "auditory",
    "kinesthetic": "kinesthetic",
    "reading_writing": "reading",
}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _validate_learner_id(learner_id: str) -> str:
    value = str(learner_id or "").strip()
    if not _LEARNER_ID.fullmatch(value):
        raise ValueError("learner_id must contain only letters, numbers, '_' or '-' (1-80 characters).")
    return value


def _empty_state(learner_id: str) -> dict[str, Any]:
    return {
        "learner_id": learner_id,
        "attempts": 0,
        "mastery": {},
        "history": [],
        "profile": None,
        "last_result": None,
        "recommendation": None,
        "updated_at": None,
    }


def _skill_step(skill: str, direction: int) -> str:
    try:
        index = _SKILLS.index(skill)
    except ValueError:
        index = 0
    return _SKILLS[max(0, min(len(_SKILLS) - 1, index + direction))]


def _recommendation(profile: dict[str, Any] | None, score: float, total: int) -> dict[str, Any]:
    current = deepcopy(profile or {})
    style = current.get("learning_style", "visual")
    skill = current.get("skill_level", "beginner")
    pace = current.get("pace_preference", "moderate")
    if total == 0:
        reason = "Complete a check so the next lesson can be calibrated."
        target_skill = skill
        target_pace = pace
    elif score < 0.6:
        target_skill = _skill_step(skill, -1)
        target_pace = "slow"
        reason = "Revisit the shaky ideas with more scaffolding and a slower pace."
    elif score >= 0.85:
        target_skill = _skill_step(skill, 1)
        target_pace = "fast" if target_skill == "advanced" else "moderate"
        reason = "The learner is ready for a little more challenge and less repetition."
    else:
        target_skill = skill
        target_pace = pace
        reason = "Keep the current level and reinforce the ideas that were missed."

    target = {
        "learning_style": style,
        "skill_level": target_skill,
        "pace_preference": target_pace,
    }
    preset_prefix = _STYLE_PRESET.get(style, "visual")
    # The blended preset is intentionally kept for beginner learners because
    # it is the only blended preset currently in the public profile catalog.
    preset = "visual_kinesthetic_beginner" if (
        style == "visual" and current.get("secondary_styles") == ["kinesthetic"] and target_skill == "beginner"
    ) else f"{preset_prefix}_{target_skill}"
    try:
        from .profiles import get_profile

        candidate = get_profile(preset).to_dict()
        if any(candidate.get(key) != target[key] for key in ("learning_style", "skill_level", "pace_preference")):
            preset = None
    except KeyError:
        preset = None
    return {
        "reason": reason,
        "recommended_preset": preset,
        "recommended_profile": target,
        "score": round(score, 3),
    }


class LearnerStateStore:
    """Persist bounded learner progress as one JSON document per learner."""

    def __init__(self, directory: str | Path):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self._lock = RLock()

    def _path(self, learner_id: str) -> Path:
        return self.directory / f"{_validate_learner_id(learner_id)}.json"

    def get(self, learner_id: str) -> dict[str, Any]:
        learner_id = _validate_learner_id(learner_id)
        path = self._path(learner_id)
        with self._lock:
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (FileNotFoundError, OSError, json.JSONDecodeError):
                return _empty_state(learner_id)
        if not isinstance(data, dict):
            return _empty_state(learner_id)
        state = _empty_state(learner_id)
        state.update(data)
        state["learner_id"] = learner_id
        return state

    def record(
        self,
        learner_id: str,
        *,
        lesson_id: str | None = None,
        topic: str | None = None,
        profile_preset: str | None = None,
        profile: dict[str, Any] | None = None,
        responses: list[dict[str, Any]] | None = None,
        correct: int | None = None,
        total: int | None = None,
    ) -> dict[str, Any]:
        learner_id = _validate_learner_id(learner_id)
        cleaned_responses = []
        for item in responses or []:
            if not isinstance(item, dict) or not isinstance(item.get("correct"), bool):
                continue
            response = {
                "chunk_id": str(item.get("chunk_id") or "")[:120],
                "correct": item["correct"],
            }
            if item.get("confidence") is not None:
                response["confidence"] = str(item["confidence"])[:40]
            cleaned_responses.append(response)

        derived_total = len(cleaned_responses)
        derived_correct = sum(1 for item in cleaned_responses if item["correct"])
        result_total = max(0, int(total if total is not None else derived_total))
        result_correct = max(0, min(result_total, int(correct if correct is not None else derived_correct)))
        score = result_correct / result_total if result_total else 0.0
        profile_copy = deepcopy(profile) if isinstance(profile, dict) else None
        if profile_copy is not None:
            profile_copy = {str(key): value for key, value in profile_copy.items()}

        with self._lock:
            state = self.get(learner_id)
            state["attempts"] = int(state.get("attempts") or 0) + 1
            if profile_copy:
                state["profile"] = profile_copy
            result = {
                "lesson_id": str(lesson_id or "")[:160],
                "topic": str(topic or "")[:200],
                "profile_preset": str(profile_preset or "")[:80] or None,
                "correct": result_correct,
                "total": result_total,
                "score": round(score, 3),
                "responses": cleaned_responses,
                "recorded_at": _now(),
            }
            history = list(state.get("history") or [])
            history.append(result)
            state["history"] = history[-20:]
            state["last_result"] = result

            mastery = dict(state.get("mastery") or {})
            for response in cleaned_responses:
                chunk_id = response["chunk_id"]
                if not chunk_id:
                    continue
                bucket = dict(mastery.get(chunk_id) or {})
                bucket["attempts"] = int(bucket.get("attempts") or 0) + 1
                bucket["correct"] = int(bucket.get("correct") or 0) + int(response["correct"])
                bucket["score"] = round(bucket["correct"] / bucket["attempts"], 3)
                bucket["updated_at"] = result["recorded_at"]
                mastery[chunk_id] = bucket
            state["mastery"] = mastery
            state["recommendation"] = _recommendation(state.get("profile"), score, result_total)
            state["updated_at"] = result["recorded_at"]
            self._write(learner_id, state)
            return deepcopy(state)

    def _write(self, learner_id: str, state: dict[str, Any]) -> None:
        path = self._path(learner_id)
        temp = path.with_suffix(path.suffix + ".tmp")
        temp.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")
        temp.replace(path)

