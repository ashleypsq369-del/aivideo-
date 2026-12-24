"""Lesson-specific, editable debugging exercises grounded in manuscript content.

Some manuscripts have a generic Part E prompt, so the curated registry supplies
specific examples for L061-L105. Other CodeLaunch lessons already have an
authored, lesson-specific debugging storyboard in ``generated_lessons``. Both
sources are used only when they match the uploaded manuscript; unrelated
uploads keep the normal validation blocker.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any


_REGISTRY_PATH = Path(__file__).resolve().parent.parent / "curriculum" / "debug_scenarios.json"
_LESSONS_DIR = Path(__file__).resolve().parent.parent / "curriculum" / "generated_lessons"
_REQUIRED_FIELDS = (
    "concepts", "anchor", "title", "reproduce", "expected", "broken",
    "symptom", "evidence", "diagnosis", "fix", "corrected", "verify",
)


@lru_cache(maxsize=1)
def _registry() -> dict[str, dict[str, Any]]:
    try:
        raw = json.loads(_REGISTRY_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    if not isinstance(raw, dict):
        return {}
    return {str(key).upper(): value for key, value in raw.items()
            if isinstance(value, dict)}


def _normalise(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "")).casefold().strip()


def _strings(value: Any):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for nested in value.values():
            yield from _strings(nested)
    elif isinstance(value, (list, tuple)):
        for nested in value:
            yield from _strings(nested)


def resolve_debug_case(pack: dict | None) -> dict[str, Any] | None:
    """Return a complete case only when the lesson content itself matches it."""
    if not isinstance(pack, dict):
        return None
    lesson_id = str(pack.get("lesson_id") or "").strip().upper()
    case = _registry().get(lesson_id)
    # Match only the lesson's purpose, concepts, demo, guided work, and task.
    # The generic Part E placeholder is deliberately excluded so it cannot
    # make a mismatched, hardcoded case appear to fit a changed upload.
    teaching_script = pack.get("teaching_script")
    if not isinstance(teaching_script, dict):
        return None
    source = {
        key: pack.get(key)
        for key in (
            "lesson_id", "title", "lesson_purpose", "learning_outcomes",
            "objective", "deliverable", "independent_task",
        )
    }
    source["teaching_script"] = {
        key: teaching_script.get(key)
        for key in ("part_b_concepts", "part_c_demo", "part_d_guided")
    }
    authored_concepts = {
        _normalise(item.get("name"))
        for item in (teaching_script.get("part_b_concepts") or [])
        if isinstance(item, dict) and item.get("name")
    }
    source_text = _normalise(" ".join(_strings(source)))
    if (case and not any(not case.get(field) for field in _REQUIRED_FIELDS)
            and _normalise(case.get("broken")) != _normalise(case.get("corrected"))):
        case_concepts = {_normalise(item) for item in case.get("concepts", []) if item}
        if (_normalise(case["anchor"]) in source_text
                and authored_concepts.intersection(case_concepts)):
            return dict(case)

    # Derive a small illustrative debugging case from the actual JavaScript
    # demonstration only when it shows the exact quoted-number pattern and the
    # lesson teaches breakpoints, types, or coercion. This is a concrete,
    # verifiable example of a known JavaScript behavior; it does not claim the
    # authored project itself contains this extra expression.
    script = pack.get("teaching_script")
    demo = script.get("part_c_demo") if isinstance(script, dict) else None
    if not isinstance(demo, dict) or str(demo.get("language") or "").casefold() not in {
        "javascript", "js", "typescript", "ts",
    }:
        return None
    demo_code = str(demo.get("code") or "")
    lesson_terms = _normalise(" ".join(_strings({
        "title": pack.get("title"),
        "learning_outcomes": pack.get("learning_outcomes"),
        "concepts": (script or {}).get("part_b_concepts", []),
        "demo": demo,
    })))
    if not re.search(r"breakpoint|type mismatch|coercion|type conversion", lesson_terms):
        return None
    string_value = re.search(
        r"\b(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(['\"])(\d+)\2\s*;",
        demo_code,
    )
    numeric_value = re.search(
        r"\b(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(\d+)\s*;",
        demo_code,
    )
    if not string_value or not numeric_value or string_value.group(1) == numeric_value.group(1):
        return None
    text_name, numeric_name = string_value.group(1), numeric_value.group(1)
    number_text, number_value = string_value.group(3), int(numeric_value.group(2))
    intended_total = int(number_text) + number_value
    broken = (
        f'const {text_name} = "{number_text}";\n'
        f"const {numeric_name} = {number_value};\n"
        f"console.log({text_name} + {numeric_name});"
    )
    corrected = (
        f"const {text_name} = {number_text};\n"
        f"const {numeric_name} = {number_value};\n"
        f"console.log({text_name} + {numeric_name});"
    )
    return {
        "concepts": ["breakpoints", "console inspection"],
        "anchor": string_value.group(0),
        "title": "A quoted number joins text instead of adding",
        "reproduce": f"Run `console.log({text_name} + {numeric_name})` with the two values shown.",
        "expected": f"For a numeric total, the result should be {intended_total}.",
        "broken": broken,
        "symptom": f"The console displays the text `{number_text}{number_value}` instead of the number {intended_total}.",
        "evidence": f"`typeof {text_name}` is `string` because its digits are inside quotes; JavaScript `+` concatenates when an operand is a string.",
        "diagnosis": f"`{text_name}` is text, so adding it to the numeric `{numeric_name}` joins their text representations.",
        "fix": f"Use the numeric value `{number_text}` for `{text_name}` instead of the quoted string.",
        "corrected": corrected,
        "verify": f"Run the same expression again and confirm it prints {intended_total} as a number.",
    }


@lru_cache(maxsize=130)
def _authored_guide(lesson_id: str) -> dict[str, Any] | None:
    """Load one existing lesson storyboard without loading the whole library."""
    path = _LESSONS_DIR / f"{lesson_id}.json"
    try:
        lesson = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(lesson, dict) or str(lesson.get("lesson_id", "")).upper() != lesson_id:
        return None
    stage = next((item for item in lesson.get("stages", [])
                  if isinstance(item, dict)
                  and "debug" in str(item.get("name", "")).casefold()), None)
    if not stage:
        return None
    scenes = stage.get("video_scenes")
    if not isinstance(scenes, list) or not scenes:
        return None
    guides = []
    for guide in scenes:
        if not isinstance(guide, dict):
            continue
        narration = str(guide.get("narration") or "").strip()
        refs = guide.get("source_refs") or []
        if len(narration.split()) < 12 or not any(
            "#part e - debugging lab" in str(ref).casefold() for ref in refs
        ):
            continue
        guides.append({
            "title": str(guide.get("title") or "Diagnose the lesson example"),
            "narration": narration,
            "visual_type": str(guide.get("visual_type") or "demo"),
            "source_refs": [str(ref) for ref in refs],
        })
    if not guides:
        return None
    return {
        "lesson_id": lesson_id,
        "lesson_title": str(lesson.get("title") or ""),
        **guides[0],
        "cases": guides,
    }


_TITLE_PUNCTUATION = re.compile(r"[^a-z0-9]+")
_ANCHOR_STOP_WORDS = frozenset({
    "about", "after", "again", "also", "before", "because", "being", "between",
    "build", "check", "complete", "correct", "could", "debug", "demonstrate",
    "does", "during", "each", "edit", "error", "every", "example", "feature",
    "first", "from", "have", "into", "issue", "lesson", "make", "more", "must",
    "only", "original", "other", "page", "part", "project", "repeat", "result",
    "same", "should", "show", "specific", "system", "test", "that", "their",
    "there", "these", "this", "through", "until", "user", "using", "verify",
    "what", "when", "where", "which", "while", "with", "work", "works", "your",
})


def _title_key(value: Any) -> str:
    return _TITLE_PUNCTUATION.sub(" ", str(value or "").casefold()).strip()


def _anchor_tokens(value: Any) -> set[str]:
    return {
        token for token in re.findall(r"[a-z][a-z0-9_./-]{2,}", str(value or "").casefold())
        if token not in _ANCHOR_STOP_WORDS and not token.isdigit()
    }


def resolve_authored_debug_guide(pack: dict | None) -> dict[str, Any] | None:
    """Resolve an existing authored debug storyboard only for matching content.

    An ID by itself is never enough. The uploaded title must match, then either
    the source file must match the authored document and have topic overlap, or
    a renamed upload must independently contain several lesson-specific terms.
    The generic Part E prompt is excluded from that content comparison.
    """
    if not isinstance(pack, dict):
        return None
    lesson_id = str(pack.get("lesson_id") or "").strip().upper()
    if not re.fullmatch(r"L\d{3}", lesson_id):
        return None
    guide = _authored_guide(lesson_id)
    if not guide or _title_key(pack.get("title")) != _title_key(guide["lesson_title"]):
        return None

    teaching_script = pack.get("teaching_script")
    if not isinstance(teaching_script, dict):
        return None
    source = {
        key: pack.get(key)
        for key in ("objective", "lesson_purpose", "learning_outcomes", "deliverable", "independent_task")
    }
    source["teaching_script"] = {
        key: teaching_script.get(key)
        for key in ("part_b_concepts", "part_c_demo", "part_d_guided")
    }
    source_tokens = _anchor_tokens(" ".join(_strings(source)))
    guide_tokens = _anchor_tokens(" ".join(
        str(item.get("title", "")) + " " + str(item.get("narration", ""))
        for item in guide.get("cases", [guide])
    ))
    overlap = source_tokens & guide_tokens
    expected_files = {
        Path(ref.split("#", 1)[0].replace("\\", "/")).name.casefold()
        for item in guide.get("cases", [guide])
        for ref in item.get("source_refs", []) if "#" in ref
    }
    actual_file = Path(str(pack.get("source_file") or "").replace("\\", "/")).name.casefold()
    same_source_file = bool(actual_file and actual_file in expected_files)
    # Exact document identity plus an in-lesson topic term is a strong match;
    # renamed files need several independent content anchors.
    if (same_source_file and len(overlap) < 1) or (not same_source_file and len(overlap) < 4):
        return None

    return {
        **guide,
        "matched_terms": sorted(overlap),
        "source_file_matched": same_source_file,
    }


__all__ = ["resolve_authored_debug_guide", "resolve_debug_case"]
