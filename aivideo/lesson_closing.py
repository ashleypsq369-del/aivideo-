"""Build a short, learner-facing ending for every generated lesson.

The close uses three teacher moves on separate boards so narration and
animation stay aligned:

1. Keep the independent-task handoff on its own scene.
2. Add a summary/recap scene with a recap board.
3. Add a next-lesson preview scene with an intro/goals board.

Next-lesson vocabulary is preview only – it must not trigger first-use
acronym teaching cards on the current lesson.
"""

from __future__ import annotations

import json
import re
from html import escape as html_escape
from types import SimpleNamespace


def _clean(value: object, limit: int = 28) -> str:
    text = " ".join(str(value or "").split()).strip(" .")
    words = text.split()
    if len(words) > limit:
        text = " ".join(words[:limit]).rstrip(" ,;:") + "..."
    return text


def _join(items: list[str]) -> str:
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return ", ".join(items[:-1]) + ", and " + items[-1]


def _learner_point(value: str) -> str:
    """Turn objective fragments into short, learner-facing recap statements."""
    text = _clean(value, 36)
    text = re.sub(r"^(?:the learner can|learners can|you will be able to)\s+", "", text, flags=re.I)
    text = re.sub(r"^complete and explain the lesson deliverable:\s*", "build and explain ", text, flags=re.I)
    verbs = (
        "explain", "use", "connect", "diagnose", "complete", "create", "build",
        "write", "run", "inspect", "produce", "identify", "confirm", "predict",
        "compare", "describe", "test", "read", "find", "organize", "apply",
        "design", "trace", "debug", "style", "deploy", "implement",
    )
    if text.casefold().startswith(tuple(verb + " " for verb in verbs)):
        return "You can now " + text[0].lower() + text[1:] + "."
    return text if text.endswith((".", "!", "?")) else text + "."


def _recall_question(point: str) -> str:
    """Ask one concrete retrieval question without repeating an objective verb."""
    lower = str(point or "").casefold()
    if "browser" in lower and "server" in lower:
        return "Pause here: what does the browser request, and what does the server send back?"
    if "doctype" in lower:
        return "Where does DOCTYPE go, and what does it tell the browser?"
    if "href" in lower and "src" in lower:
        return "In the example, what does href point to, and what resource does src load?"
    if all(word in lower for word in ("html", "head", "body")):
        return "Which information belongs in head, and which content belongs in body?"
    phrase = re.sub(r"^You can now\s+", "", str(point or ""), flags=re.I).rstrip(".")
    match = re.match(r"(explain|use|connect|diagnose|complete|create|build|write|run|inspect|identify|confirm)\s+(.+)", phrase, re.I)
    if not match:
        return "Pause for a moment. Where did this idea appear in the example, and what did it help you do?"
    verb, detail = match.group(1).casefold(), match.group(2).strip()
    if verb == "explain":
        return f"Before we finish, how would you explain {detail} in your own words?"
    if verb == "use":
        return f"Where in your example did you use {detail}?"
    if verb == "connect":
        return f"Can you describe how {detail} fit together in your example?"
    if verb == "diagnose":
        return f"What evidence would you check first to {verb} {detail}?"
    return f"Which part of {detail} would you feel ready to show someone else?"


def _debug_recap_point(scenes) -> str:
    """Summarize the lesson's observed failure, evidence, and verified repair."""
    debug = [scene for scene in scenes if getattr(scene, "teaching_role", "") == "misconception"]
    phases = {
        str((getattr(scene, "visual", {}) or {}).get("debug_phase") or "").casefold(): scene
        for scene in debug
    }
    failure_scene = phases.get("failure")
    evidence_scene = phases.get("evidence")
    fix_scene = phases.get("fix") or phases.get("verify")
    failure_visual = (getattr(failure_scene, "visual", {}) or {}) if failure_scene else {}
    failure = str(failure_visual.get("output") or getattr(failure_scene, "takeaway", "") or "").strip()
    evidence = str(getattr(evidence_scene, "takeaway", "") or "").strip()
    fix = str(getattr(fix_scene, "takeaway", "") or "").strip()
    context = " ".join((failure, evidence, fix,
                         " ".join(getattr(scene, "narration", "") or "" for scene in debug))).casefold()

    def first_sentence(value: str) -> str:
        value = " ".join(str(value or "").split()).strip()
        return re.split(r"(?<=[.!?])\s+", value, maxsplit=1)[0].strip()

    if ("styles.css" in context and "style.css" in context
            and re.search(r"extra s", context)):
        return (
            "The project has `style.css`, but `index.html` requests `styles.css` with an extra s. "
            "Change `href` to `style.css` and reload to confirm the green heading returns."
        )

    filename_mismatch = re.search(
        r"(?:the )?(?:link|href) asks for [`\"']?([a-z0-9_.-]+)[`\"']?"
        r".{0,100}?(?:project|folder|directory) contains [`\"']?([a-z0-9_.-]+)",
        context, re.I,
    )
    if filename_mismatch:
        requested, existing = filename_mismatch.groups()
        suffix_note = (
            " (with an extra s)"
            if requested.casefold() == existing.casefold() + "s" else ""
        )
        return (
            f"The folder contains `{existing}`, but the link asks for `{requested}`{suffix_note}. "
            f"Change the href to `{existing}` and reload to confirm the stylesheet loads."
        )

    fix_visual = (getattr(fix_scene, "visual", {}) or {}) if fix_scene else {}
    fix_template = fix_visual.get("template_data") or {}
    authored_repair = str(fix_template.get("fix") or "").strip()
    if authored_repair and not str(fix_visual.get("fix_code") or "").strip():
        # The authored debug scene separates the concrete repair from its
        # verification narration. Recap that repair once instead of repeating
        # the failure, evidence prompt, and verification as three near-identical
        # bullet points.
        repair_line = first_sentence(authored_repair).rstrip(" .")
        verification = str(fix_template.get("out") or fix_visual.get("output") or "").strip()
        generic_verification = bool(re.fullmatch(
            r"(?:repeat the original test to verify the repair|"
            r"repeat the same input and action, compare the observed result with the expected result, "
            r"and check one nearby behavior that should still work|"
            r"repeat the same action and compare the result with the behavior we wanted)\.?",
            verification, re.I,
        ))
        if verification and not generic_verification:
            verification_line = first_sentence(verification).rstrip(" .")
            return f"{repair_line}. {verification_line}."
        return repair_line + "."
    fix_sentence = first_sentence(fix)
    evidence_sentence = first_sentence(evidence)
    generic_retest = bool(re.fullmatch(
        r"(?:repeat|run|retest) the (?:same|original) (?:test|check) to verify the repair|"
        r"repeat the same input and action, compare the observed result with the expected result, "
        r"and check one nearby behavior that should still work",
        fix_sentence.rstrip("."), re.I,
    ))
    if generic_retest:
        fix_sentence = ""
        observed_sentence = first_sentence(failure)
        if observed_sentence and evidence_sentence and observed_sentence.casefold() not in evidence_sentence.casefold():
            evidence_sentence = f"{observed_sentence} {evidence_sentence}"
    if evidence_sentence and fix_sentence:
        # Avoid saying the repair twice when the authored fix scene repeats its
        # evidence sentence before the verification step.
        if fix_sentence.casefold().startswith(evidence_sentence.casefold().rstrip(".")):
            return fix_sentence
        return f"{evidence_sentence} {fix_sentence}"
    if evidence_sentence:
        return evidence_sentence
    if fix_sentence:
        return fix_sentence
    if failure:
        return first_sentence(failure)
    return "We used the observed result as evidence, made one targeted change, and repeated the same check."


def _lesson_rows() -> list[dict]:
    try:
        from .curriculum import library

        return list(library()[1].values())
    except Exception:
        return []


def next_lesson_details(curriculum: dict | None) -> tuple[str, list[str]]:
    """Return the next curriculum title and a few useful preview ideas."""
    if not isinstance(curriculum, dict):
        return "", []

    explicit = curriculum.get("next_lesson")
    if isinstance(explicit, dict):
        title = _clean(explicit.get("title"))
        bullets = [_clean(item, 16) for item in explicit.get("concepts", []) if item]
        return title, bullets[:3]
    if isinstance(explicit, str):
        return _clean(explicit), []

    lesson_id = str(curriculum.get("lesson_id") or "")
    if not re.fullmatch(r"L\d{3}", lesson_id, re.I):
        rows = _lesson_rows()
        current_index = next(
            (index for index, row in enumerate(rows) if row.get("lesson_id") == lesson_id),
            None,
        )
        if current_index is None:
            return "", []
        current = rows[current_index]
        course_id = curriculum.get("course_id") or current.get("course_id")
        following = next((
            row for row in rows[current_index + 1:]
            if course_id and row.get("course_id") == course_id
        ), None)
        if not following:
            return "", []
        bullets = [_clean(item, 16) for item in following.get("concepts", []) if item]
        return _clean(following.get("title")), bullets[:3]

    match = re.search(r"L\d+", lesson_id, re.I)
    if not match:
        return "", []
    current_id = match.group(0).upper()
    current_no = int(current_id[1:])
    course_id = curriculum.get("course_id")
    rows = _lesson_rows()
    current = next((row for row in rows if row.get("lesson_id") == current_id), None)
    if current:
        course_id = course_id or current.get("course_id")
    candidates = [
        row for row in rows
        if row.get("lesson_id") != current_id
        and (not course_id or row.get("course_id") == course_id)
        and str(row.get("lesson_id", "")).startswith("L")
        and int(str(row["lesson_id"])[1:]) > current_no
    ]
    if not candidates:
        # Course boundaries do not end the numbered curriculum. Keep the
        # closing preview connected to the next actual lesson when a course
        # has no in-course successor.
        candidates = [
            row for row in rows
            if re.fullmatch(r"L\d+", str(row.get("lesson_id", "")), re.I)
            and int(str(row["lesson_id"])[1:]) > current_no
        ]
    if not candidates:
        return "", []
    following = min(candidates, key=lambda row: int(str(row["lesson_id"])[1:]))
    bullets = [_clean(item, 16) for item in following.get("concepts", []) if item]
    return _clean(following.get("title")), bullets[:3]


def _summary_points(plan, curriculum: dict | None) -> list[str]:
    """Choose teachable conclusions that map back to the lesson outcomes."""
    source = curriculum.get("_manuscript_pack") if isinstance(curriculum, dict) else None
    if not isinstance(source, dict) and isinstance(curriculum, dict):
        source = curriculum.get("manuscript_pack")
    source = source if isinstance(source, dict) else curriculum if isinstance(curriculum, dict) else {}
    scenes = getattr(plan, "scenes", [])
    raw_outcomes = source.get("learning_outcomes", [])
    if isinstance(raw_outcomes, str):
        raw_outcomes = [raw_outcomes]
    outcomes = [str(item).strip() for item in raw_outcomes if str(item).strip()] \
        if isinstance(raw_outcomes, list) else []

    candidates = []
    for scene in scenes:
        if scene.kind in {"title", "quiz", "flashcard"}:
            continue
        value = " ".join(str(getattr(scene, "takeaway", "") or "").split()).strip()
        if value:
            candidates.append((scene, value))

    task = source.get("independent_task", {})
    task_deliverable = (
        task.get("deliverable") if isinstance(task, dict) else ""
    ) or source.get("deliverable")
    if task_deliverable:
        task_text = " ".join(str(task_deliverable).split()).strip().rstrip(".")
        task_text = task_text[:1].lower() + task_text[1:]
        candidates.append((
            SimpleNamespace(teaching_role="guided_practice", title="Lesson deliverable"),
            f"The lesson deliverable is to {task_text}.",
        ))

    stop = {
        "the", "and", "for", "are", "from", "into", "with", "that", "this",
        "you", "your", "can", "will", "what", "when", "where", "before",
        "after", "each", "then", "now", "one", "our", "same", "more", "than",
        "only", "not", "does", "have", "which", "all", "using", "use", "used",
        "lesson", "project", "correctly", "working", "example", "explain", "complete",
        "within", "plain", "technical", "language", "purpose", "directly", "required",
    }

    def terms(text: str) -> set[str]:
        words = set(re.findall(r"[a-z][a-z0-9_-]{1,}", text.casefold()))
        words = {word.rstrip("s") if len(word) > 4 and word.endswith("s") else word for word in words}
        return words - stop

    used: set[int] = set()
    points: list[str] = []
    for outcome in outcomes:
        target_terms = terms(outcome)
        if not target_terms:
            continue
        lower = outcome.casefold()
        is_deliverable_outcome = bool(re.search(r"deliverable|complete and explain", lower))
        # A task can itself be diagnostic (for example, "Complete and explain
        # the deliverable: diagnose a broken app"). Give that outcome its
        # actual task point; reserve the separate debugging takeaway for the
        # explicit debugging objective. Likewise, "connect X to debugging" is
        # a concept-linking outcome, not a second request for the same debug recap.
        is_debug_outcome = bool(
            re.match(r"\s*(?:diagnos\w*|debug\w*|troubleshoot\w*|reproduc\w*)\b", lower)
            and not is_deliverable_outcome
        )
        if is_deliverable_outcome:
            task_candidate = next((
                index for index, (scene, _point) in enumerate(candidates)
                if index not in used and getattr(scene, "title", "") == "Lesson deliverable"
            ), None)
            if task_candidate is not None:
                used.add(task_candidate)
                points.append(candidates[task_candidate][1])
                continue
        if is_debug_outcome:
            debug_candidates = []
            for index, (scene, point) in enumerate(candidates):
                if index in used or getattr(scene, "teaching_role", "") != "misconception":
                    continue
                visual = getattr(scene, "visual", {}) or {}
                phase = str(visual.get("debug_phase") or "").casefold()
                phase_score = {"fix": 5, "evidence": 4, "verify": 5, "diagnosis": 4, "failure": 1}.get(phase, 2)
                point_score = len(target_terms & terms(point))
                debug_candidates.append((phase_score, point_score, -index, index))
            if debug_candidates:
                best = max(debug_candidates)[-1]
                # The three debug phases are summarized together. Mark all of
                # them as consumed so the recap does not append failure,
                # evidence, and repair cards again as separate outcomes.
                used.update(
                    index for index, (scene, _point) in enumerate(candidates)
                    if getattr(scene, "teaching_role", "") == "misconception"
                )
                points.append(_debug_recap_point(scenes))
                continue
        if is_debug_outcome:
            preferred_roles = {"misconception": 5, "worked_example": 2, "guided_practice": 1, "explain": 0}
        elif any(word in lower for word in ("deliverable", "create", "build", "implement", "write", "produce")):
            preferred_roles = {"guided_practice": 5, "worked_example": 4, "explain": 1, "misconception": 0}
        else:
            preferred_roles = {"explain": 5, "worked_example": 3, "guided_practice": 2, "misconception": 1}

        best = None
        best_score = 0
        for index, (scene, point) in enumerate(candidates):
            if index in used:
                continue
            point_overlap = len(target_terms & terms(point))
            title_overlap = len(target_terms & terms(scene.title))
            if point_overlap == 0 and title_overlap == 0:
                continue
            explicit_command_terms = sum(
                1 for command in ("pwd", "ls", "cd", "mkdir", "touch")
                if command in target_terms and command in terms(point)
            )
            score = (point_overlap * 10 + title_overlap * 15 + explicit_command_terms * 20
                     + preferred_roles.get(scene.teaching_role, 0))
            if score > best_score:
                best, best_score = index, score
        if best is not None:
            used.add(best)
            points.append(candidates[best][1])

    # Use other explicit teaching conclusions only; scene titles alone are not
    # evidence that the learner was taught a concept.
    for index, (scene, point) in enumerate(candidates):
        if len(points) >= 5:
            break
        if index not in used and scene.teaching_role in {
            "explain", "worked_example", "guided_practice", "misconception"
        }:
            used.add(index)
            points.append(point)

    unique: list[str] = []
    seen: set[str] = set()
    for point in points:
        normalized = re.sub(r"[^a-z0-9]+", " ", point.casefold()).strip()
        if normalized and normalized not in seen:
            unique.append(point.rstrip(" .") + ".")
            seen.add(normalized)
    return [_learner_point(point) for point in unique[:5]]


def _already_closed(plan) -> bool:
    scenes = getattr(plan, "scenes", [])
    # A saved or authored plan may contain only the spoken hand-off rather
    # than the newer visual ``closing_kind`` marker. Treat that as a complete
    # close so a second summary/preview pair is not appended.
    if any(re.search(r"\b(?:i(?:'|’)ll|i will) see you in the next lesson\b",
                    str(getattr(scene, "narration", "") or ""), re.I)
           for scene in scenes):
        return True
    has_marked_close = any(
        isinstance(getattr(scene, "visual", None), dict)
        and scene.visual.get("closing_kind") in {"summary", "next_lesson"}
        for scene in scenes
    )
    if has_marked_close:
        return True
    has_summary = any(
        scene.teaching_role == "recap"
        and re.search(r"^(?:lesson summary|what you learned|what we learned|what you covered)",
                      str(scene.title or ""), re.I)
        for scene in scenes
    )
    has_preview = any(
        scene.teaching_role in {"recap", "orientation"}
        and re.search(r"(?:next lesson|coming up next)", str(scene.title or ""), re.I)
        for scene in scenes
    )
    return has_summary and has_preview


def add_lesson_closing(plan, curriculum: dict | None = None) -> dict:
    """Append separate summary and next-lesson scenes with distinct boards."""
    from .models import Scene

    scenes = getattr(plan, "scenes", [])
    if not scenes:
        return {"added": False, "summary_points": [], "next_title": ""}

    if _already_closed(plan):
        return {"added": False, "summary_points": [], "next_title": ""}

    next_title, next_bullets = next_lesson_details(curriculum)
    is_lesson = isinstance(curriculum, dict) and bool(curriculum.get("lesson_id"))
    summary_title = "What you covered today" if is_lesson else "Key ideas to take with you"
    points = _summary_points(plan, curriculum)
    points = points[:4]
    lesson_id = str((curriculum or {}).get("lesson_id") or "").upper()
    lesson_title = str((curriculum or {}).get("title") or "").casefold()
    if lesson_id == "L001" and "how the web works" in lesson_title:
        points = [
            "A browser opens saved files locally or requests web pages from a server.",
            "VS Code Explorer lists project files; the editor opens them; the terminal runs commands.",
            "`pwd` shows the current folder path; `ls` lists visible files and subfolders.",
            "A stylesheet link must match the file name; reload to check that the style applied.",
        ]
    # Some compact curriculum rows contain one explicit outcome but still
    # produce several teachable scenes.  Build the remaining recap points
    # from those scenes' own takeaways, rather than leaving a visible recap
    # card with one item or inventing a new fact.
    if len(points) < 3:
        seen_points = {
            re.sub(r"[^a-z0-9]+", " ", str(point).casefold()).strip()
            for point in points
        }
        for scene in scenes:
            if len(points) >= 4 or getattr(scene, "kind", "") in {"title", "quiz", "flashcard"}:
                continue
            if getattr(scene, "teaching_role", "") in {"recap", "orientation"}:
                continue
            candidate = " ".join(str(getattr(scene, "takeaway", "") or "").split()).strip()
            if not candidate:
                narration = " ".join(str(getattr(scene, "narration", "") or "").split()).strip()
                candidate = re.split(r"(?<=[.!?])\s+", narration, maxsplit=1)[0]
            candidate = _clean(candidate, 24)
            normalized = re.sub(r"[^a-z0-9]+", " ", candidate.casefold()).strip()
            if len(candidate.split()) >= 3 and normalized not in seen_points:
                points.append(candidate)
                seen_points.add(normalized)
        points = points[:4]
    if points:
        summary = " ".join(points)
        item_rows = [
            {"text": point, "sub": ""}
            for point in points
        ]
    else:
        summary = "That brings us to the end of the lesson."
        item_rows = [
            {"text": "The main idea", "sub": ""},
            {"text": "The worked example", "sub": ""},
            {"text": "The next step", "sub": ""},
        ]

    preview = ""
    goals = []
    if next_title:
        if not preview:
            preview = f"In the next lesson, we will build on this with {next_title}."
            def learner_goal(value):
                cleaned = _clean(value, 16)
                folded = cleaned.casefold().strip(" .")
                if folded == "doctype":
                    return "The Document Type Declaration"
                if folded in {"html/head/body", "html, head, body"}:
                    return "The html, head, and body elements"
                if folded in {"elements and tags", "tags and elements"}:
                    return "How tags mark and nest elements"
                if re.search(r"(?:\s|\.)(?:by|of)$", folded):
                    return f"How {cleaned} works"
                if len(cleaned.split()) < 2:
                    return f"The idea of {cleaned}"
                return cleaned

            goals = [learner_goal(item) for item in next_bullets] or [
                "A new concept", "A guided example", "A small project step",
            ]
            # A preview board is a teaching scene too.  When the curriculum
            # only names one upcoming topic, keep the card structurally useful
            # without fabricating extra subject facts.
            for fallback in ("A guided example", "A practice step"):
                if len(goals) >= 3:
                    break
                if fallback not in goals:
                    goals.append(fallback)
            if next_bullets:
                preview += " We will focus on " + _join(goals) + "."
    else:
        preview = ""
        goals = []

    summary_payload = {
        "title": summary_title,
        "items": item_rows,
    }
    # Each visible recap paragraph is one spoken beat. A separate retrieval
    # question used to appear on the summary board without any spoken lead-in,
    # and the renderer rejected the resulting mismatch (or showed a blank
    # paragraph while waiting). Keep the recap declarative and let the distinct
    # next-lesson scene provide the spoken close and hand-off.
    beats = [str(item["text"]).strip() for item in item_rows if str(item.get("text", "")).strip()]
    summary_lead = "Today we brought together the main ideas and practiced how to explain them."
    spoken_beats = [summary_lead, *beats] if beats else [summary_lead]
    summary_narration = "\n".join(spoken_beats) if spoken_beats else summary
    summary_html = "".join(f"<p>{html_escape(beat)}</p>" for beat in spoken_beats)
    summary_scene = Scene(
        kind="summary",
        title=summary_title,
        bullets=[str(item.get("text", "")).strip() for item in item_rows
                 if str(item.get("text", "")).strip()],
        narration=summary_narration,
        teaching_role="recap",
        takeaway=points[0] if points else "",
        visual={
            "closing_kind": "summary",
            "closing_statement": True,
            "closing_summary_points": points,
            "closing_summary_beats": spoken_beats,
            "type": "sequence",
            "template_id": "lv-recap",
            "template_data": {
                "title": summary_title,
                "json": json.dumps(summary_payload, ensure_ascii=False),
                "html": summary_html,
                "exh": "TODAY'S KEY IDEAS",
                "src": "",
                "out": "",
                "fix": "",
                "say": "\n".join(spoken_beats),
            },
        },
    )

    next_scene = None
    if next_title:
        next_payload = {
            "title": "Coming up next",
            "heading": next_title,
            "summary": "We will build on today's work and take the next step together.",
            "goals": goals,
        }
        has_page_structure_preview = any(
            item.casefold().strip(" .") in {"doctype", "html/head/body", "html, head, body"}
            for item in next_bullets
        )
        next_line_1 = (
            f"Nice work today. In the next lesson, we'll look at how a web page is structured: {next_title}."
            if has_page_structure_preview else
            f"Nice work today. In the next lesson, we'll build on this with {next_title}."
        )
        if next_bullets:
            next_line_2 = "We'll focus on " + _join(goals) + "."
        else:
            next_line_2 = "We'll work through a clear example and try the idea together."
        next_line_2 += " Bring your project along, and I'll see you in the next lesson."
        next_narration = next_line_1 + " " + next_line_2
        next_html = (
            f"<p>{html_escape(next_line_1)}</p>"
            f"<p>{html_escape(next_line_2)}</p>"
        )
        next_src = "\n".join(f"{index} | {goal}" for index, goal in enumerate(goals, 1))
        next_scene = Scene(
            kind="summary",
            title="Coming up next",
            bullets=list(goals),
            narration=next_narration,
            teaching_role="orientation",
            visual={
                "closing_kind": "next_lesson",
                "closing_statement": True,
                "next_lesson_title": next_title,
                "next_lesson_bullets": next_bullets,
                "type": "flow",
                "template_id": "lv-intro",
                "template_data": {
                    "title": "Coming up next",
                    "json": json.dumps(next_payload, ensure_ascii=False),
                    "html": next_html,
                    "exh": "NEXT LESSON",
                    "src": next_src,
                    "out": "",
                    "fix": "",
                    "say": "\n".join([next_line_1, next_line_2]),
                },
            },
        )

    scenes.append(summary_scene)
    if next_scene:
        scenes.append(next_scene)
    return {
        "added": True,
        "summary_points": points,
        "next_title": next_title,
        "scenes_added": [summary_title, *(["Coming up next"] if next_scene else [])],
    }
