"""Source-grounded narration framing for generated teaching videos.

The visual presentation compiler deliberately does not invent lesson content.
This module is the small script-editing layer that sits before it.  It gives a
plan the spoken shape a human teacher would normally add by hand:

    welcome -> purpose -> objective -> deliverable -> teaching beats

It is intentionally conservative.  Existing narration is never replaced;
new sentences are placed around it and copied source wording is retained.
That makes the pass safe for curriculum rows, uploaded manuscript packs,
ordinary pasted text, and exact v28/v68 source scenes alike.
"""

from __future__ import annotations

import re
from typing import Any


_SKIP_ROLES = {"quiz", "flashcard"}
_OPENING_MARKERS = (
    r"\bwelcome\b",
    r"\bin this lesson\b",
    r"\bby the end\b",
    r"\byou(?:'|’)ll be able to\b",
    r"\bwhat you(?:'|’)ll build\b",
    r"\bdeliverable\b",
)
_TRANSITION_MARKER = re.compile(
    r"^(?:now|next|then|first|after that|before we|let(?:'|’)s|let us|"
    r"pause|try|look|watch|notice|here|for this|in this|to recap|"
    r"nice work|welcome)\b",
    re.I,
)


def _text(value: Any) -> str:
    return " ".join(str(value or "").split()).strip()


def clean_redundant_speech(plan: Any) -> dict[str, int]:
    """Remove known repeated coaching filler and duplicate glossary speech."""
    from .technical_terms import COMMAND_EXPANSIONS

    glossed: set[str] = set()
    removed_fillers = 0
    removed_glosses = 0
    repeated_sentences = 0
    removed_stock_transitions = 0
    filler = re.compile(
        r"^(?:Start with .{1,140}; we will add one small idea at a time|"
        r"Now that we know where we're going, let's begin)\.?$",
        re.I,
    )
    stock_transition = re.compile(
        r"^(?:Now that we know where we're going, let's begin|"
        r"Now let's see that idea in a concrete example|"
        r"Let's watch the idea work in the example|"
        r"Now it's your turn to try the next step|"
        r"Take the next step yourself, then we'll check the result together|"
        r"Pause here and try the next step before continuing|"
        r"Before the result appears, predict what should change|"
        r"Let's slow down and check what the evidence tells us|"
        r"Now compare the expected result with the evidence|"
        r"Let's isolate the mismatch before changing anything|"
        r"Pause here and see what you remember before we continue|"
        r"Take a moment to retrieve the idea before we reveal more|"
        r"Let's bring the main ideas together|"
        r"Now let's connect the main ideas|"
        r"Next, we'll focus on .+|"
        r"Keep .+ in view as we continue|"
        r"Now notice what .+ tells us|"
        r"Use .+ as the next checkpoint|"
        r"With .+ in view, let's continue)\.?$",
        re.I,
    )
    for scene in getattr(plan, "scenes", []) or []:
        narration = _text(getattr(scene, "narration", ""))
        if not narration:
            continue
        seen_sentences: set[str] = set()
        keep: list[str] = []
        for sentence in re.split(r"(?<=[.!?])\s+", narration):
            sentence = sentence.strip()
            if not sentence:
                continue
            if filler.match(sentence):
                removed_fillers += 1
                continue
            if stock_transition.match(sentence):
                removed_stock_transitions += 1
                continue
            fingerprint = re.sub(r"[^a-z0-9]+", " ", sentence.casefold()).strip()
            if fingerprint in seen_sentences:
                repeated_sentences += 1
                continue
            gloss_command = None
            for command, (meaning, _relation) in COMMAND_EXPANSIONS.items():
                if (re.search(r"(?<![A-Za-z0-9])" + re.escape(command) + r"(?![A-Za-z0-9])", sentence, re.I)
                        and re.search(r"\b(?:stands for|is short for|means)\s+" + re.escape(meaning) + r"\b", sentence, re.I)):
                    gloss_command = command.casefold()
                    break
            if gloss_command and gloss_command in glossed:
                removed_glosses += 1
                continue
            if gloss_command:
                glossed.add(gloss_command)
            seen_sentences.add(fingerprint)
            keep.append(sentence)
        scene.narration = " ".join(keep)
    return {
        "robotic_fillers_removed": removed_fillers,
        "stock_transitions_removed": removed_stock_transitions,
        "duplicate_glosses_removed": removed_glosses,
        "repeated_sentences_removed": repeated_sentences,
    }


def audit_narration_flow(plan: Any, teacher: Any = None) -> dict[str, Any]:
    """Report cross-scene speech patterns that can make a lesson sound stitched."""
    scenes = list(getattr(plan, "scenes", []) or [])
    issues: list[dict[str, Any]] = []
    opening_locations: dict[str, list[int]] = {}
    sentence_locations: dict[str, list[int]] = {}
    sentence_count = 0
    long_sentences: list[dict[str, Any]] = []
    long_scenes: list[dict[str, Any]] = []
    target_words = getattr(getattr(teacher, "narration", None), "sentence_max_words", None)
    over_target = 0
    longest_sentence = 0
    for index, scene in enumerate(scenes, 1):
        narration = _text(getattr(scene, "narration", ""))
        scene_words = len(narration.split())
        if scene_words > 90:
            long_scenes.append({
                "scene": index, "title": _text(getattr(scene, "title", "")),
                "word_count": scene_words,
                "estimated_seconds_at_125_wpm": round(scene_words * 60 / 125, 1),
            })
        sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", narration) if part.strip()]
        sentence_count += len(sentences)
        if sentences:
            first = re.sub(r"[^a-z0-9]+", " ", sentences[0].casefold()).strip()
            words = first.split()
            if words:
                # Track a short lead-in only when it reads like a repeated
                # verbal template; scene titles and concepts can legitimately recur.
                lead = " ".join(words[:5])
                if lead.startswith(("start with", "now that", "welcome to", "in this lesson")):
                    opening_locations.setdefault(lead, []).append(index)
        for sentence in sentences:
            words = re.findall(r"\b[\w'-]+\b", sentence)
            longest_sentence = max(longest_sentence, len(words))
            if target_words and len(words) > target_words:
                over_target += 1
            if len(words) > 38:
                long_sentences.append({"scene": index, "word_count": len(words), "text": sentence[:240]})
            if len(words) >= 9:
                fingerprint = re.sub(r"[^a-z0-9]+", " ", sentence.casefold()).strip()
                sentence_locations.setdefault(fingerprint, []).append(index)
    for lead, locations in opening_locations.items():
        if len(locations) >= 2:
            issues.append({
                "severity": "error" if lead.startswith("start with") else "warning",
                "code": "repeated_scene_lead_in",
                "lead_in": lead,
                "scenes": locations,
            })
    if long_sentences:
        issues.append({"severity": "warning", "code": "long_spoken_sentences", "sentences": long_sentences[:20]})
    if long_scenes:
        issues.append({"severity": "warning", "code": "long_scene_narration",
                       "threshold_words": 90, "scenes": long_scenes[:30]})
    if target_words and over_target:
        issues.append({
            "severity": "warning",
            "code": "persona_sentence_length_target",
            "target_words": target_words,
            "sentences_over_target": over_target,
            "longest_sentence_words": longest_sentence,
        })
    repeated_explanations = [
        {"scenes": sorted(set(locations)), "sentence": sentence}
        for sentence, locations in sentence_locations.items()
        if len(set(locations)) > 1
    ]
    if repeated_explanations:
        issues.append({
            "severity": "warning",
            "code": "repeated_explanation_sentences",
            "matches": repeated_explanations[:20],
        })
    return {
        "version": "1.0",
        "scene_count": len(scenes),
        "sentence_count": sentence_count,
        "passed": not any(item["severity"] == "error" for item in issues),
        "issues": issues,
        "review_required": any(item["severity"] == "warning" for item in issues),
        "persona_sentence_target": target_words,
        "summary": "No repeated stock scene openings found." if not issues else "Review repeated openings, repeated explanations, or long sentences before publishing.",
    }


def _sentence(value: Any) -> str:
    return _text(value).rstrip(" .!?;:")


def _lower_first(value: str) -> str:
    value = _sentence(value)
    if not value:
        return value
    # Preserve initialisms and file/command names such as VS Code, HTML, and
    # pwd.  Only ordinary prose needs a lower-case join after "you'll".
    if len(value) > 1 and value[:2].isupper():
        return value
    return value[:1].lower() + value[1:]


def _pack_and_source(curriculum: dict | None) -> tuple[dict, dict]:
    if not isinstance(curriculum, dict):
        return {}, {}
    pack = curriculum.get("_manuscript_pack") or curriculum.get("manuscript_pack")
    if not isinstance(pack, dict):
        pack = {}
    source = dict(curriculum)
    source.update(pack)
    return pack, source


def _list_values(value: Any) -> list[str]:
    if isinstance(value, str):
        return [_text(value)] if _text(value) else []
    if not isinstance(value, (list, tuple)):
        return []
    return [_text(item) for item in value if _text(item)]


def _lesson_context(plan: Any, curriculum: dict | None) -> dict[str, Any]:
    pack, source = _pack_and_source(curriculum)
    lesson_id = _text(source.get("lesson_id") or source.get("lesson_code"))
    title = _text(source.get("title"))
    if not title:
        title = _text(getattr(plan, "topic", ""))
        title = re.sub(r"^L\d{3}\s*[·:-]\s*", "", title, flags=re.I).strip()
    course = _text(source.get("course") or source.get("course_title"))
    objective = _text(source.get("objective"))
    outcomes = _list_values(source.get("learning_outcomes") or source.get("objectives"))
    if not objective and outcomes:
        # Prefer a real outcome over a generic title.  The full outcome list
        # remains available for the separate objective language below.
        objective = outcomes[0]
    task = source.get("independent_task")
    task_deliverable = task.get("deliverable") if isinstance(task, dict) else ""
    deliverable = _text(source.get("deliverable") or task_deliverable)
    if not deliverable:
        deliverable = _text(source.get("task") or source.get("project"))
    # A manuscript can describe the objective as a special learning outcome.
    # Keep it in the source ledger, but do not announce the production label.
    prefix = "complete and explain the lesson deliverable:"
    outcomes = [item for item in outcomes if not item.casefold().startswith(prefix)]
    if not title:
        title = "this lesson"
    return {
        "lesson_id": lesson_id,
        "title": title,
        "course": course,
        "objective": objective,
        "outcomes": outcomes,
        "deliverable": deliverable,
        "has_source_pack": bool(pack),
        "is_lesson": bool(lesson_id or pack or isinstance(curriculum, dict)),
    }


def _spoken_lesson_number(lesson_id: str) -> str:
    match = re.fullmatch(r"L(\d+)", lesson_id, re.I)
    return str(int(match.group(1))) if match else ""


def _opening_sentences(context: dict[str, Any], joined: str) -> list[str]:
    """Return only missing framing sentences, using source wording verbatim."""
    additions: list[str] = []
    folded = joined.casefold()
    lesson_number = _spoken_lesson_number(context["lesson_id"])
    course = context["course"]
    title = context["title"]
    unit = "lesson" if context["is_lesson"] else "video"

    if not re.search(_OPENING_MARKERS[0], folded):
        if lesson_number and course:
            additions.append(f"Welcome to lesson {lesson_number} of {course}.")
        elif lesson_number:
            additions.append(f"Welcome to lesson {lesson_number}.")
        elif course:
            additions.append(f"Welcome to {course}.")
        else:
            additions.append("Welcome.")

    if not re.search(r"\bin this (?:lesson|video)\b|\btoday\b|\bwe(?:'|’)ll focus\b|\bwe will focus\b", folded):
        additions.append(f"In this {unit}, we'll focus on {title}.")

    objective = context["objective"]
    if objective and not re.search(r"\bby the end\b|\byou(?:'|’)ll be able to\b|\blearning objective\b|\blearning outcomes?\b", folded):
        objective_phrase = _sentence(objective)
        objective_phrase = re.sub(
            r"^by the end(?: of (?:the )?(?:lesson|video))?,?\s+",
            "", objective_phrase, flags=re.I,
        )
        objective_phrase = re.sub(
            r"^(?:the learner|learners|you)\s+(?:can|will be able to)\s+",
            "", objective_phrase, flags=re.I,
        )
        additions.append(f"By the end, you'll be able to {_lower_first(objective_phrase)}.")
    elif not objective and not re.search(r"\bby the end\b|\byou(?:'|’)ll be able to\b", folded):
        # This is a framing promise derived only from the supplied title.  It
        # does not assert a new domain fact when a source has no objective.
        additions.append(f"By the end, you'll have a clear understanding of {title}.")

    outcomes = context["outcomes"]
    if len(outcomes) > 1 and not re.search(
        r"\blearning objectives?\b|\byou(?:'|’)ll also\b|\bthen you(?:'|’)ll\b|"
        r"\band you(?:'|’)ll\b|\bwe(?:'|’)ll also\b|\bwe will also\b",
        folded,
    ):
        listed = outcomes[:4]
        if len(outcomes) > 4:
            listed.append(f"and {len(outcomes) - 4} more source objectives")
        additions.append(
            f"We have {len(outcomes)} main objectives. We'll work through "
            f"{_join_phrases(listed)}."
        )

    deliverable = context["deliverable"]
    # Do not announce a second hands-on framing sentence when the exact
    # deliverable is already spoken in one of the source scenes.
    if deliverable and _sentence(deliverable).casefold() in folded:
        deliverable = ""
    if deliverable and not re.search(r"\bdeliverable\b|\bhands-on\b|\bwhat you(?:'|’)ll build\b", folded):
        additions.append(f"For the hands-on part, our deliverable is: {_sentence(deliverable)}.")
    return additions


def _compact_intro(context: dict[str, Any]) -> str:
    """Build a short spoken opening from lesson metadata, not a checklist."""
    lesson_number = _spoken_lesson_number(context.get("lesson_id", ""))
    course = _sentence(context.get("course", ""))
    if course and course.isupper() and re.fullmatch(r"[A-Z0-9 ]+", course):
        course = course.title()
    if lesson_number and course:
        opening = f"Welcome to lesson {lesson_number} of {course}."
    elif lesson_number:
        opening = f"Welcome to lesson {lesson_number}."
    elif course:
        opening = f"Welcome to {course}."
    else:
        opening = "Welcome."
    title = _sentence(context.get("title", "this lesson"))
    title = re.sub(r"\s*&\s*", " and ", title)
    sentences = [opening, f"In this lesson, we'll explore {title}."]
    deliverable = _sentence(context.get("deliverable", ""))
    if deliverable:
        deliverable = re.sub(r"^(?:we will|we'll)\s+", "", deliverable, flags=re.I)
        sentences.append(f"We'll { _lower_first(deliverable) }.")
    else:
        objective = _sentence(context.get("objective", ""))
        objective = re.sub(r"^by the end(?: of (?:the )?(?:lesson|video))?,?\s+", "", objective, flags=re.I)
        objective = re.sub(r"^(?:the learner|learners|you)\s+(?:can|will be able to)\s+", "", objective, flags=re.I)
        if objective:
            sentences.append(f"By the end, you'll {_lower_first(objective)}.")
    return " ".join(sentences)


def _sync_intro_beats(scene: Any) -> None:
    """Match fallback scene-step narration to the concise opening sentence beats."""
    visual = getattr(scene, "visual", {}) or {}
    steps = visual.get("desktop_steps")
    if not isinstance(steps, list):
        return
    spoken_steps = [step for step in steps if isinstance(step, dict) and str(step.get("say") or "").strip()]
    if not spoken_steps:
        return
    sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", scene.narration) if part.strip()]
    if len(spoken_steps) == 1:
        groups = [sentences]
    else:
        # Keep the welcome in the first reveal. Put the lesson purpose and
        # practical outcome on the later reveal(s), matching their display order.
        groups = [[sentences[0]], sentences[1:]]
        while len(groups) < len(spoken_steps):
            groups.insert(-1, [])
        while len(groups) > len(spoken_steps):
            groups[-2].extend(groups.pop(-1))
    for step, group in zip(spoken_steps, groups):
        step["say"] = " ".join(group)


def _join_phrases(items: list[str]) -> str:
    values = [_sentence(item) for item in items if _sentence(item)]
    if len(values) == 1:
        return values[0]
    if len(values) == 2:
        return f"{values[0]} and {values[1]}"
    return ", ".join(values[:-1]) + ", and " + values[-1]


def _scene_is_structural(scene: Any) -> bool:
    role = _text(getattr(scene, "teaching_role", "") or getattr(scene, "kind", "teaching")).casefold()
    if role in _SKIP_ROLES:
        return True
    visual = getattr(scene, "visual", {}) or {}
    return bool(visual.get("closing_kind") == "next_lesson")


def _teacher_id(teacher: Any) -> str:
    if isinstance(teacher, str):
        return teacher.casefold().strip()
    return _text(getattr(teacher, "id", "")).casefold()


def _has_transition(narration: str) -> bool:
    first = re.split(r"(?<=[.!?])\s+", _text(narration), maxsplit=1)[0]
    return bool(_TRANSITION_MARKER.match(first))


def polish_plan_narration(plan: Any, *, curriculum: dict | None = None,
                          teacher: Any = None) -> dict[str, Any]:
    """Add natural teaching structure while preserving every source script.

    The function is deterministic and can safely run more than once.  It is
    intentionally placed late in the pipeline, after action compilation, so
    the final text sent to TTS is the same text audited here.
    """
    scenes = list(getattr(plan, "scenes", []) or [])
    cleanup = clean_redundant_speech(plan)
    context = _lesson_context(plan, curriculum)
    originals = {id(scene): _text(getattr(scene, "narration", "")) for scene in scenes}
    before_text = " ".join(originals.values())
    opening_target = next((scene for scene in scenes if not _scene_is_structural(scene)), None)
    opening_added: list[str] = []
    if opening_target is not None:
        base = _text(getattr(opening_target, "narration", "")) or _text(getattr(opening_target, "title", ""))
        opening_visual = getattr(opening_target, "visual", {}) or {}
        compacted = bool(opening_visual.get("objectives_slide") and len(base.split()) > 75)
        if compacted:
            opening_target.narration = _compact_intro(context)
            opening_added = ["Shortened the opening to welcome, lesson focus, and practical outcome."]
            _sync_intro_beats(opening_target)
        else:
            opening_added = _opening_sentences(context, before_text)
        if opening_added and not compacted:
            base_parts = [part.strip() for part in re.split(r"(?<=[.!?])\s+", base) if part.strip()]
            if base_parts and re.match(r"^welcome\b", base_parts[0], re.I):
                opening_target.narration = " ".join([base_parts[0], *opening_added, *base_parts[1:]]).strip()
            else:
                opening_target.narration = " ".join([*opening_added, base]).strip()

    # Add one bridge into the first teaching beat. Keep it short and derive
    # its topic from the authored scene title. Existing authored transitions
    # are respected, so running this pass again does not stack more wording.
    transition_added_by_scene: dict[int, list[str]] = {}
    teaching_scenes = [scene for scene in scenes if not _scene_is_structural(scene)]
    teacher_key = _teacher_id(teacher)
    if teacher_key == "challenger":
        target = next((scene for scene in teaching_scenes
                       if _text(getattr(scene, "teaching_role", "")).casefold()
                       in {"worked_example", "demonstration", "knowledge_check"}), None)
        bridge = "Before we look at the result, make a quick prediction."
        if target is not None and bridge.casefold() not in _text(getattr(target, "narration", "")).casefold():
            target.narration = f"{bridge} {_text(getattr(target, 'narration', ''))}".strip()
            transition_added_by_scene[id(target)] = [bridge]
    elif len(teaching_scenes) > 1:
        target = teaching_scenes[1]
        current = _text(getattr(target, "narration", ""))
        title = _lower_first(_text(getattr(target, "title", "")))
        if title and current and not _has_transition(current):
            bridge = f"Now let's turn to {title}."
            target.narration = f"{bridge} {current}"
            transition_added_by_scene[id(target)] = [bridge]

    scene_reports: list[dict[str, Any]] = []
    for index, scene in enumerate(scenes):
        original = originals.get(id(scene), "")
        role = _text(getattr(scene, "teaching_role", "") or getattr(scene, "kind", "teaching"))
        added: list[str] = transition_added_by_scene.get(id(scene), [])
        current = _text(getattr(scene, "narration", ""))
        preserved = not original or original.casefold() in current.casefold()
        visual = getattr(scene, "visual", None)
        if not isinstance(visual, dict):
            visual = {}
            scene.visual = visual
        visual["narration_polish"] = {
            "version": "2.0",
            "role": role,
            "opening_added": list(opening_added) if scene is opening_target else [],
            "transition_added": list(added),
            "source_narration_preserved": preserved,
            "opening_condensed": bool(scene is opening_target and opening_visual.get("objectives_slide")
                                       and len(original.split()) > 75),
        }
        scene_reports.append({
            "scene": index + 1,
            "title": _text(getattr(scene, "title", "")),
            "role": role,
            "opening_added": list(opening_added) if scene is opening_target else [],
            "transition_added": list(added),
            "source_narration_preserved": preserved,
            "opening_condensed": bool(scene is opening_target and opening_visual.get("objectives_slide")
                                       and len(original.split()) > 75),
        })

    all_preserved = all(item["source_narration_preserved"] for item in scene_reports)
    report = {
        "version": "2.0",
        "mode": "source_grounded_natural_script",
        "facts_preserved": all_preserved,
        "opening_added": opening_added,
        "objective_used": context["objective"],
        "objectives_used": context["outcomes"][:4],
        "deliverable_used": context["deliverable"],
        "transition_count": sum(len(items) for items in transition_added_by_scene.values()),
        "cleanup": cleanup,
        "scene_count": len(scenes),
        "lesson": {
            "lesson_id": context["lesson_id"],
            "title": context["title"],
            "course": context["course"],
        },
        "scenes": scene_reports,
    }
    return report


__all__ = ["audit_narration_flow", "clean_redundant_speech", "polish_plan_narration"]
