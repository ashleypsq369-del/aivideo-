"""Compile manuscript lesson actions into the renderer's visible step format.

The HTML lesson authoring path uses small semantic operations (``type``,
``reload``, ``diagram``, and so on). The video renderer consumes ``win`` and
``card`` steps. Keeping this adapter at the boundary makes authored actions
visible in both full renders and single-scene previews.
"""
from __future__ import annotations

import copy
import re
from typing import Any


_CARD_KINDS = {
    "definition": "def", "def": "def",
    "abbreviation": "abbr", "abbr": "abbr",
    "question": "q", "q": "q", "recall": "q",
    "guided": "gp", "guided_practice": "gp", "gp": "gp", "how": "how",
    "summary": "sum", "sum": "sum", "recap": "rec", "rec": "rec",
    "task": "task", "debug": "dbg", "dbg": "dbg",
    "example": "ex", "ex": "ex", "demo": "demo",
}


def _say(step: dict[str, Any]) -> str:
    text = re.sub(r"\s+", " ", str(step.get("say") or "")).strip()
    sentences = re.split(r"(?<=[.!?])\s+", text)
    cleaned: list[str] = []

    def opener_topic(sentence: str) -> str:
        match = re.match(
            r"^(?:let's\s+(?:start with|take a look at|look at|unpack)|"
            r"now let's\s+(?:turn to|look at)|that brings us to)\s+(.+?)[.!?]$",
            sentence.strip(), re.I,
        )
        return re.sub(r"[^a-z0-9]+", " ", match.group(1).casefold()).strip() if match else ""

    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
        if cleaned and sentence.casefold() == cleaned[-1].casefold():
            continue
        topic = opener_topic(sentence)
        if topic and cleaned and topic == opener_topic(cleaned[-1]):
            # Avoid saying the same concept name twice in consecutive stock
            # bridges such as "Now let's turn to X. Let's take a look at X."
            if re.match(r"^let's\s+take a look at\b", sentence, re.I):
                continue
        cleaned.append(sentence)
    return " ".join(cleaned)


_VIDEO_PROMPT_START = re.compile(
    r"^(?:quick check\b|recall\b|predict\b|pause and think\b|pause here\b|"
    r"take a moment\b|think about\b|before the answer\b|"
    r"observe and predict\b|predict before\b)",
    re.I,
)


def _video_speech(text: Any) -> str:
    """Keep learner-facing explanation; remove quiz and prediction prompts."""
    source = re.sub(r"\s+", " ", str(text or "")).strip()
    if not source:
        return ""
    kept: list[str] = []
    for sentence in re.split(r"(?<=[.!?])\s+", source):
        sentence = sentence.strip()
        if not sentence:
            continue
        if sentence.endswith("?") or _VIDEO_PROMPT_START.search(sentence):
            continue
        kept.append(sentence)
    return " ".join(kept)


def _video_card_title(value: Any, fallback: str) -> str:
    raw_title = re.sub(r"<[^>]+>", "", str(value or "")).strip()
    if re.fullmatch(r"test (?:the )?doctype prediction", raw_title, re.I):
        return "Confirm document mode"
    prediction_title = re.fullmatch(r"test (?:the )?(.+?) prediction", raw_title, re.I)
    if prediction_title:
        raw_title = prediction_title.group(1).strip()
    title = raw_title
    title = re.sub(
        r"^(?:(?:a )?question about|quick check|knowledge check|recall|predict|"
        r"check your prediction|test (?:the )?(?:doctype )?prediction|pause and think)\s*[:\-––]*\s*",
        "", title, flags=re.I,
    ).strip()
    if not title or "?" in title:
        title = re.sub(
            r"^(?:(?:a )?question about|quick check|knowledge check|recall|predict|"
            r"check your prediction|test (?:the )?(?:doctype )?prediction|pause and think)\s*[:\-––]*\s*",
            "", str(fallback or "Key idea"), flags=re.I,
        ).strip()
    title = title[:1].upper() + title[1:] if title else ""
    return title if title and "?" not in title else "Key idea"


def _code_text(value: Any) -> str:
    """Format HTML tokens as inline code so card text never parses them as markup."""
    text = str(value or "")
    pieces = re.split(r"(`[^`]*`)", text)
    for index in range(0, len(pieces), 2):
        pieces[index] = re.sub(
            r"</?[A-Za-z][^<>]*>",
            lambda match: f"`{match.group(0)}`",
            pieces[index],
        )
    return "".join(pieces)


def _answer_from_board(step: dict[str, Any]) -> str:
    title = str(step.get("heading") or "").strip()
    title = re.sub(r"^(?:answer\s*:\s*)", "", title, flags=re.I)
    values = [str(value).strip() for value in step.get("values", []) if str(value).strip()]
    parts = ([title] if title and title.casefold() not in {v.casefold() for v in values} else []) + values
    return "Answer: " + " · ".join(_code_text(part) for part in parts) if parts else "Let's check the example together."


def _page_title(markup: str, fallback: str) -> str:
    match = re.search(r"<title\b[^>]*>(.*?)</title\s*>", markup, re.I | re.S)
    if match:
        title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", match.group(1))).strip()
        if title:
            return title
    return fallback or "Lesson page"


def _template_action(scene: Any, step: dict[str, Any]) -> list[dict[str, Any]]:
    from .v28_designs import template_step_for_scene

    template_id = str(step.get("template") or "").strip()
    if not template_id:
        raise ValueError(f"Template operation in {scene.title!r} has no template ID.")
    local_scene = copy.copy(scene)
    local_scene.title = str(step.get("heading") or scene.title or "Lesson")
    local_scene.narration = _say(step) or scene.narration
    local_scene.visual = dict(scene.visual or {})
    local_scene.visual.pop("desktop_steps", None)
    local_scene.visual["template_id"] = template_id
    actions = template_step_for_scene(
        local_scene, template_id=template_id,
        data_overrides=step.get("fields") or None,
    )
    if not actions:
        raise ValueError(f"Could not render template {template_id!r} in {scene.title!r}.")
    for index, action in enumerate(actions):
        # One authored instruction is spoken once while the template's visual
        # sequence runs. Repeating it on every generated action sounded robotic.
        if index == 0 and _say(step):
            action["say"] = _say(step)
        elif "say" in action:
            action["say"] = ""
    return actions


def compile_authored_operations(scene: Any, operations: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    """Translate authored manuscript operations into animated renderer steps.

    Video lessons teach the idea directly. Recall/question operations become a
    stable explanation card with the answer visible from the start; quiz pauses
    belong in a separate assessment, not in the teaching narration.
    """
    source = list(operations if operations is not None else (scene.visual or {}).get("desktop_steps", []))
    if not source:
        return []

    actions: list[dict[str, Any]] = []
    files: dict[str, str] = {}
    prompt_seen = False
    for index, step in enumerate(source):
        if not isinstance(step, dict) or "op" not in step:
            action = dict(step) if isinstance(step, dict) else step
            if not isinstance(action, dict):
                actions.append(action)
                continue
            card = action.get("card")
            if isinstance(card, dict) and str(card.get("k") or "").casefold() in {"q", "quiz"}:
                prompt_seen = True
                choices = [str(value).strip() for value in card.get("r", [])]
                if card.get("open"):
                    answer_rows = [
                        re.sub(r"^\s*Answer\s*:\s*", "", _video_speech(value), flags=re.I)
                        for value in choices if _video_speech(value)
                    ]
                    if answer_rows:
                        action = {**action, "card": {
                            "k": "ex",
                            "t": _video_card_title(card.get("t"), scene.title or "Key idea"),
                            "r": [_code_text(value) for value in answer_rows],
                        }, "show": "all", "say": _video_speech(action.get("say")) or " ".join(answer_rows)}
                        actions.append(action)
                    continue
                correct = next((re.sub(r"^\*\s*", "", value).strip()
                                for value in choices if value.startswith("*")), "")
                if correct:
                    actions.append({**action, "card": {
                        "k": "ex", "t": _video_card_title(scene.title, "Key idea"),
                        "r": [_code_text(correct)],
                    }, "show": "all", "say": _video_speech(action.get("say")) or correct})
                continue
            if action.get("qz"):
                prompt_seen = True
                continue
            if prompt_seen and action.get("pr"):
                continue
            if action.get("pr"):
                prompt_seen = False
            if "say" in action:
                action["say"] = _video_speech(action.get("say"))
            actions.append(action)
            if prompt_seen:
                prompt_seen = False
            continue
        op = str(step.get("op") or "").casefold()
        say = _video_speech(_say(step))
        filename = str(step.get("file") or "index.html")

        if op in {"recall", "question"}:
            prompt_seen = True
            answer = str(step.get("answer") or "").strip()
            next_step = source[index + 1] if index + 1 < len(source) else None
            paired = isinstance(next_step, dict) and next_step.get("op") == "board"
            if paired:
                answer = _answer_from_board(next_step)
            answer = re.sub(r"^\s*Answer\s*:\s*", "", answer, flags=re.I).strip()
            answer_say = _video_speech(_say(next_step)) if paired else _video_speech(answer)
            answer_say = re.sub(r"^\s*Answer\s*:\s*", "", answer_say, flags=re.I).strip()
            answer = answer or answer_say
            if answer:
                title = _video_card_title(scene.title, "Key idea")
                actions.append({
                    "win": "lb",
                    "card": {"k": "ex", "t": title, "r": [_code_text(answer)]},
                    "say": answer_say or answer,
                    "show": "all",
                })
            if paired:
                # The answer is now taught directly on the explanation card.
                source[index + 1] = {"op": "_paired_answer"}
            continue

        if op == "_paired_answer":
            prompt_seen = False
            continue
        if op == "board":
            # Fenced rows are examples rendered in a code panel. Preserve their
            # HTML tokens verbatim; inline-code wrapping would corrupt the code.
            values = [
                str(value) if str(value).startswith("```") else _code_text(value)
                for value in step.get("values", []) if str(value).strip()
            ]
            if not values:
                values = [_code_text(say or step.get("heading") or scene.title)]
            kind = _CARD_KINDS.get(str(step.get("card_kind") or "").casefold(), "ex")
            actions.append({
                "win": "lb",
                "card": {"k": kind, "t": _code_text(step.get("heading") or scene.title), "r": values},
                "say": say,
                "show": "all",
            })
        elif op in {"type", "edit"}:
            if op == "type":
                files[filename] = str(step.get("text") or "")
                edit = None
            else:
                current = files.get(filename)
                old, replacement = str(step.get("old") or ""), str(step.get("text") or "")
                if current is None or not old or old not in current:
                    raise ValueError(f"Cannot apply authored edit to {filename!r} in {scene.title!r}: source text did not match.")
                files[filename] = current.replace(old, replacement, 1)
                edit = {"f": filename, "old": old, "text": replacement,
                        "final": files[filename]}
            if op == "type":
                actions.append({"win": "vs", "code": {"f": filename, "l": files[filename].splitlines()}, "say": say})
            else:
                actions.append({"win": "vs", "edit": edit, "say": say})
        elif op == "save":
            actions.append({"win": "vs", "saved": filename, "say": say})
        elif op == "reload":
            markup = str(step.get("html") or files.get(filename) or "")
            if not markup:
                raise ValueError(f"Reload operation in {scene.title!r} has no lesson HTML to display.")
            files[filename] = markup
            actions.append({
                "win": "br",
                "br": {"u": f"file:///C:/Users/Learner/project/{filename}",
                       "ti": _page_title(markup, scene.title), "h": markup},
                "say": say,
            })
        elif op == "diagram":
            diagram = step.get("diagram_type") or step.get("diagram")
            if not isinstance(diagram, list) or not diagram:
                raise ValueError(f"Diagram operation in {scene.title!r} has no renderer primitive.")
            actions.append({"win": "wb", "clr": str(step.get("heading") or scene.title),
                            "bd": [diagram], "say": say})
        elif op == "template":
            actions.extend(_template_action(scene, step))
        elif op == "devtools":
            actions.append({"win": "dt",
                            "dt": {"tab": str(step.get("tab") or "Elements"),
                                   "l": [str(line) for line in step.get("lines", [])], "ms": 500},
                            "say": say})
        elif op == "terminal":
            from .desktop_lesson import _shell_commands, _tm_type
            language = str(step.get("language") or step.get("shell") or "bash")
            commands = str(step.get("commands") or step.get("command") or step.get("code") or "")
            run = _shell_commands(commands, language=language)
            actions.append({"win": "tm", "tm": _tm_type(language), "run": run, "say": say})
        elif op == "tool":
            tool = str(step.get("tool") or "").strip()
            if not tool:
                raise ValueError(f"Tool operation in {scene.title!r} has no tool ID.")
            actions.append({"xw": tool, "say": say})
        elif op == "viewport":
            width = int(step.get("width") or 900)
            markup = str(step.get("markup") or "")
            css = str(step.get("css") or "")
            if not markup:
                raise ValueError(f"Viewport operation in {scene.title!r} has no page markup.")
            if css:
                style = f"<style>{css}</style>"
                if re.search(r"</head\s*>", markup, re.I):
                    markup = re.sub(r"</head\s*>", style + "</head>", markup, count=1, flags=re.I)
                else:
                    markup = style + markup
            actions.append({"win": "br",
                            "br": {"u": "lesson preview", "ti": scene.title or "Responsive preview",
                                   "live": 1, "w": width, "h": markup},
                            "say": say})
            actions.append({"vw": [width], "say": ""})
        else:
            raise ValueError(f"Unsupported manuscript operation {op!r} in {scene.title!r}.")

    # A recall prompt and its answer used to share one scene narration. Make
    # the spoken transcript follow the remaining visual teaching actions.
    if any(isinstance(step, dict) and str(step.get("op") or "").casefold()
           in {"recall", "question"} for step in source):
        scene.narration = " ".join(
            _video_speech(action.get("say")) for action in actions
            if isinstance(action, dict) and _video_speech(action.get("say"))
        )
    return actions


def sanitize_video_teaching(plan: Any) -> Any:
    """Remove quiz interruptions from exported teaching scenes, keeping answers explanatory."""
    kept_scenes = []
    for scene in getattr(plan, "scenes", []) or []:
        if getattr(scene, "kind", "") in {"quiz", "flashcard"}:
            continue  # The export pipeline already excludes these assessment-only scenes.
        visual = scene.visual if isinstance(scene.visual, dict) else {}
        steps = visual.get("desktop_steps")
        if isinstance(steps, list):
            # Normalize both authored operations and older native question-card
            # actions through one path, then remove every residual prompt cue.
            if any(isinstance(step, dict) and ("op" in step or step.get("qz") or
                   (isinstance(step.get("card"), dict) and
                    str(step["card"].get("k") or "").casefold() in {"q", "quiz"}))
                   for step in steps):
                steps = compile_authored_operations(scene, steps)
                visual["desktop_steps"] = steps
                visual["desktop_steps_authoritative"] = True
                scene.visual = visual
            for action in steps:
                if isinstance(action, dict) and "say" in action:
                    action["say"] = _video_speech(action.get("say"))
            visual_type = str(visual.get("type") or "").casefold()
            if visual_type in {"recall", "knowledge_check", "question", "quiz"}:
                visual["type"] = "sequence"
            if visual.get("phase") == "recall" or visual_type == "recall":
                for key in ("phase", "recall_pause_seconds", "answer_fraction",
                            "pause_start", "pause_seconds"):
                    visual.pop(key, None)
        else:
            visual_type = str(visual.get("type") or "").casefold()
        # Remove embedded question/prediction-only beats as well as their
        # countdown metadata, so no old frame can reintroduce a quiz screen.
        frames = visual.get("_frames")
        if isinstance(frames, list):
            clean_frames = []
            for frame in frames:
                if not isinstance(frame, dict):
                    continue
                frame_type = str(frame.get("type") or "").casefold()
                frame_label = str(frame.get("_frame_label") or "").casefold()
                if (frame_type in {"recall", "question", "knowledge_check", "quiz"} or
                        any(tag in frame_label for tag in (
                            "prediction", "predict", "recall", "question",
                            "knowledge_check", "instructor_prompt", "quick_check"))):
                    continue
                frame = dict(frame)
                for key in ("labels", "beat_phrases", "guide_phrases"):
                    values = frame.get(key)
                    if isinstance(values, list):
                        frame[key] = [cleaned for value in values
                                      if (cleaned := _video_speech(value))]
                for key in ("answer_fraction", "pause_start", "pause_seconds",
                            "recall_pause_seconds", "question_only"):
                    frame.pop(key, None)
                clean_frames.append(frame)
            visual["_frames"] = clean_frames
            if visual_type in {"recall", "knowledge_check", "question", "quiz"} and clean_frames:
                preserved = {key: value for key, value in visual.items()
                             if key not in clean_frames[0] and key != "_frames"}
                visual = dict(clean_frames[0])
                visual.update(preserved)
                visual["_frames"] = clean_frames
                visual["type"] = str(visual.get("type") or "sequence")
        for key in ("answer_fraction", "pause_start", "pause_seconds",
                    "recall_pause_seconds", "question_only"):
            visual.pop(key, None)
        for key in ("labels", "beat_phrases", "guide_phrases"):
            values = visual.get(key)
            if isinstance(values, list):
                visual[key] = [cleaned for value in values
                               if (cleaned := _video_speech(value))]
        if isinstance(visual.get("layers"), list):
            visual["layers"] = [value for value in visual["layers"]
                                if not re.search(r"question|predict|think time|recall",
                                                 str(value), re.I)]
        template_data = visual.get("template_data")
        if isinstance(template_data, dict) and "say" in template_data:
            template_data["say"] = _video_speech(template_data.get("say"))
        for key in ("title", "heading", "example_label", "check", "caption"):
            if isinstance(visual.get(key), str):
                visual[key] = _video_speech(visual[key]) or scene.title
        scene.visual = visual
        scene.narration = _video_speech(scene.narration)
        scene.bullets = [cleaned for bullet in (scene.bullets or [])
                         if (cleaned := _video_speech(bullet))]
        if scene.dialogue:
            scene.dialogue = [dict(line, text=_video_speech(line.get("text")))
                              for line in scene.dialogue
                              if isinstance(line, dict) and _video_speech(line.get("text"))]
        old_title = str(scene.title or "")
        if re.search(r"\b(?:question|quick check|knowledge check|recall|predict|pause and think)\b|\?", old_title, re.I):
            scene.title = _video_card_title(old_title, "")
        # No exported teaching scene should become a silent blank when its only
        # content was a quiz prompt. Retain a short, topic-specific explanation
        # from the lesson's own takeaway if one is available.
        if not scene.narration and scene.takeaway:
            scene.narration = _video_speech(scene.takeaway)
        if not scene.narration and isinstance(steps, list):
            scene.narration = " ".join(
                _video_speech(action.get("say")) for action in steps
                if isinstance(action, dict) and _video_speech(action.get("say"))
            )
        if isinstance(steps, list) and not steps and not scene.narration:
            continue
        kept_scenes.append(scene)
    plan.scenes = kept_scenes
    return plan
