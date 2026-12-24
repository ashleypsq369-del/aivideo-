"""Write the storyboard and transcript from one final scene plan.

The render pipeline used to write the transcript from the final scene objects
but leave the human-readable storyboard in a different, older artifact.  That
made it possible for the narration in a video and the storyboard shown to a
reviewer to disagree.  This module deliberately derives both files from the
same filtered scene list.
"""
from __future__ import annotations

import json
import re
from pathlib import Path


VIDEO_KINDS = {"quiz", "flashcard"}


def _plain_cue(value: object) -> str:
    """Return a cue as clean speech text, without display markup."""
    text = str(value or "")
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _cue_covered(cue: str, narration: str) -> bool:
    """Treat a cue as covered when its opening phrase is already spoken."""
    words = cue.casefold().split()
    if len(words) < 6:
        return True
    opening = " ".join(words[: min(14, len(words))])
    return opening in narration.casefold()


def align_scene_narration(plan) -> None:
    """Make the spoken script contain every learner-facing storyboard cue.

    Visual steps often split a scene's narration into shorter cues.  If a
    storyboard step contains additional learner-facing speech, fold that cue
    into ``scene.narration`` before audio and transcript generation.  The
    scene narration remains the single value exported to both artifacts.
    """
    for scene in plan.scenes:
        if scene.kind in VIDEO_KINDS:
            continue
        narration = _plain_cue(scene.narration or scene.title)
        missing = []
        for step in (scene.visual or {}).get("desktop_steps", []):
            if not isinstance(step, dict) or not step.get("say"):
                continue
            cue = _plain_cue(step.get("say"))
            if cue and not _cue_covered(cue, narration) and cue not in missing:
                missing.append(cue)
        if missing:
            scene.narration = " ".join([narration, *missing]).strip()
        else:
            scene.narration = narration


def video_scenes(plan):
    """Return the scenes that are actually rendered and narrated."""
    return [(index, scene) for index, scene in enumerate(plan.scenes)
            if scene.kind not in VIDEO_KINDS]


def _step_summary(step: dict) -> dict:
    """Keep the storyboard useful without duplicating every runtime detail."""
    keys = (
        "op", "win", "tm", "tpl", "template", "menuPhase", "card", "hero",
        "data", "code", "command", "output", "text", "say", "show", "run",
        "bd", "dt", "pr",
    )
    return {key: step[key] for key in keys if key in step}


def _scene_record(index: int, scene) -> dict:
    visual = scene.visual or {}
    frames = visual.get("_frames") or []
    return {
        "order": index + 1,
        "title": scene.title,
        "kind": scene.kind,
        "teaching_role": scene.teaching_role,
        # This exact value is also written to transcript.txt and sent to TTS.
        "narration": scene.narration or scene.title,
        "source_excerpt": scene.source_excerpt,
        "source_refs": scene.source_refs,
        "visual": {
            "type": visual.get("type"),
            "template_id": visual.get("template_id"),
            "template_data": {
                key: value for key, value in
                (visual.get("template_data") or {}).items() if key != "say"
            },
            "layers": visual.get("layers", []),
            "intent": visual.get("intent"),
            "frames": [
                {
                    "label": frame.get("_frame_label"),
                    "progress": frame.get("_frame_progress", frame.get("progress")),
                    "type": frame.get("type"),
                    "title": frame.get("title"),
                    "labels": frame.get("labels", []),
                }
                for frame in frames
            ],
            "desktop_steps": [
                _step_summary(step) for step in (visual.get("desktop_steps") or [])
                if isinstance(step, dict)
            ],
            "actions": [
                {"say": action[0], "html": action[1], "selector": action[2]}
                for action in (visual.get("actions") or [])
                if isinstance(action, (list, tuple)) and len(action) >= 3
            ],
        },
    }


def _write_text(path: Path, content: str) -> None:
    # utf-8-sig lets Windows Notepad and older editors detect UTF-8 reliably.
    path.write_text(content, encoding="utf-8-sig", newline="\n")


def _markdown_storyboard(plan, records: list[dict], source: str) -> str:
    lines = [
        "# Video storyboard",
        "",
        f"Source: {source}",
        f"Topic: {plan.topic}",
        f"Scenes rendered: {len(records)}",
        "",
        "This file is generated from the same final scene plan as the audio transcript.",
        "",
    ]
    for record in records:
        visual = record["visual"]
        lines.extend([
            f"## {record['order']:02d}. {record['title']}",
            "",
            f"Role: {record['teaching_role'] or record['kind']}",
            "",
            "### Narration",
            "",
            record["narration"],
            "",
            "### Visual design and animation",
            "",
            f"- Visual type: {visual.get('type') or 'desktop lesson visual'}",
        ])
        if visual.get("template_id"):
            lines.append(f"- Selected template: `{visual['template_id']}`")
        template_data = visual.get("template_data") or {}
        for key, value in template_data.items():
            if key == "s_code_lines" and isinstance(value, list):
                lines.extend(["- Editor source shown:", "```html", *map(str, value), "```"])
            elif isinstance(value, list):
                lines.append(f"- {key}: {'; '.join(map(str, value))}")
            elif value:
                lines.append(f"- {key}: {value}")
        if visual.get("layers"):
            lines.append(f"- Layers: {', '.join(str(item) for item in visual['layers'])}")
        for frame in visual.get("frames", []):
            label = frame.get("label") or "frame"
            frame_type = frame.get("type") or "visual"
            labels = "; ".join(str(item) for item in frame.get("labels", []) if item)
            detail = f" – {labels}" if labels else ""
            lines.append(f"- Animate {label} ({frame_type}){detail}")
        for action_state in visual.get("actions", []):
            lines.append(f"- Animate the simulated page and document tree, highlighting {action_state.get('selector') or 'the selected element'}.")
            if action_state.get("say"):
                lines.append(f"  - Spoken cue: {action_state['say']}")
        for step in visual.get("desktop_steps", []):
            action = step.get("op") or step.get("tpl") or step.get("win") or "visual step"
            card = step.get("card") or {}
            card_title = card.get("t") if isinstance(card, dict) else ""
            data = step.get("data") or {}
            if not card_title and isinstance(data, dict):
                card_title = data.get("title") or data.get("heading") or ""
            detail = f" – {card_title}" if card_title else ""
            lines.append(f"- Run {action}{detail}")
            if step.get("say"):
                lines.append(f"  - Spoken cue: {step['say']}")
        lines.extend(["", "---", ""])
    return "\n".join(lines).rstrip() + "\n"


def write_plan_outputs(plan, outdir: str, source: str = "final scene plan") -> dict[str, str]:
    """Write the authoritative per-job storyboard and transcript.

    Both files use the exact same ``scene.narration`` values.  The returned
    paths are useful to callers and tests, while the files remain ordinary job
    artifacts for the existing UI and file endpoint.
    """
    output_dir = Path(outdir)
    output_dir.mkdir(parents=True, exist_ok=True)
    records = [_scene_record(index, scene) for index, scene in video_scenes(plan)]

    storyboard_json = {
        "schema_version": 1,
        "source": source,
        "topic": plan.topic,
        "scene_count": len(records),
        "scenes": records,
    }
    storyboard_json_path = output_dir / "03_storyboard.json"
    storyboard_json_path.write_text(
        json.dumps(storyboard_json, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8-sig",
        newline="\n",
    )

    storyboard_path = output_dir / "storyboard.md"
    _write_text(storyboard_path, _markdown_storyboard(plan, records, source))

    transcript = "\n\n".join(
        f"{record['title']}\n{record['narration']}" for record in records
    ) + "\n"
    transcript_path = output_dir / "transcript.txt"
    _write_text(transcript_path, transcript)

    return {
        "storyboard": str(storyboard_path),
        "storyboard_json": str(storyboard_json_path),
        "transcript": str(transcript_path),
    }
