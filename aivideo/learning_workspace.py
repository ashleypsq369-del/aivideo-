"""Build a small, source-grounded learning workspace from one ScenePlan.

The video pipeline already has the authoritative lesson object: ``ScenePlan``.
This module turns that same object into the other study artifacts without
creating a second lesson planner.  The outputs are deliberately ordinary JSON,
Markdown, HTML, and PNG files so a teacher can inspect or edit them.
"""

from __future__ import annotations

import html
import json
import re
import wave
from pathlib import Path
from typing import Any, Iterable


LEARNER_MODES = ("standard", "show", "listen", "do", "study")
TEACHER_STYLES = ("guide", "coach", "challenge")
DIFFICULTIES = ("easy", "standard", "hard")


def normalize_learner_mode(value: Any) -> str:
    aliases = {
        "standard": "standard", "balanced": "standard",
        "visual": "show", "visual_beginner": "show", "show": "show",
        "auditory": "listen", "auditory_beginner": "listen", "listen": "listen",
        "kinesthetic": "do", "kinesthetic_beginner": "do", "hands_on": "do", "do": "do",
        "reading": "study", "reading_writing": "study", "reading_beginner": "study", "study": "study",
    }
    return aliases.get(str(value or "").strip().casefold(), "show")


def normalize_teacher_style(value: Any) -> str:
    aliases = {
        "guide": "guide", "standard": "guide", "mapper": "guide", "storyteller": "guide",
        "coach": "coach", "challenger": "challenge", "challenge": "challenge",
    }
    return aliases.get(str(value or "").strip().casefold(), "guide")


def normalize_difficulty(value: Any) -> str:
    value = str(value or "").strip().casefold()
    return value if value in DIFFICULTIES else "standard"


def mode_from_profile(profile: Any = None) -> str:
    return normalize_learner_mode(getattr(profile, "learning_style", "standard")) if profile else "standard"


def difficulty_from_profile(profile: Any = None) -> str:
    value = str(getattr(profile, "skill_level", "standard") or "standard").casefold()
    return {"beginner": "easy", "intermediate": "standard", "advanced": "hard"}.get(value, "standard")


def _clean(value: Any) -> str:
    text = re.sub(r"<[^>]+>", " ", str(value or ""))
    return re.sub(r"\s+", " ", text).strip()


def _sentences(value: Any) -> list[str]:
    text = _clean(value)
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+", text) if part.strip()]


def _points(scene: Any) -> list[str]:
    values = getattr(scene, "bullets", None) or (getattr(scene, "visual", {}) or {}).get("items") or []
    if isinstance(values, (list, tuple)):
        result = [_clean(item) for item in values if _clean(item)]
    else:
        result = []
    if not result:
        result = _sentences(getattr(scene, "narration", ""))[:4]
    return result[:6]


def _source_layer(scene: Any) -> str:
    visual = getattr(scene, "visual", {}) or {}
    contract = visual.get("presentation_contract") or {}
    return str(
        visual.get("source_layer")
        or contract.get("source_layer")
        or (visual.get("source_design") or {}).get("library_version")
        or (visual.get("source_design") or {}).get("player")
        or "v28"
    )


def _scene_record(index: int, scene: Any) -> dict[str, Any]:
    visual = getattr(scene, "visual", {}) or {}
    source_design = visual.get("source_design") or {}
    source_id = source_design.get("scene_id") or visual.get("source_scene_id")
    skill_contract = visual.get("design_skill_contract") or {}
    composition = skill_contract.get("composition") or {}
    learned_design = skill_contract.get("design") or {}
    understanding = skill_contract.get("understanding") or {}
    motion = skill_contract.get("motion") or {}
    title = _clean(getattr(scene, "title", "")) or f"Scene {index + 1}"
    narration = _clean(getattr(scene, "narration", ""))
    takeaway = _clean(getattr(scene, "takeaway", ""))
    points = _points(scene)
    if takeaway and takeaway not in points:
        points.append(takeaway)
    return {
        "concept_id": str(source_id or getattr(scene, "chunk_id", "") or f"scene-{index + 1:03d}"),
        "order": index + 1,
        "title": title,
        "kind": str(getattr(scene, "kind", "") or "explanation"),
        "teaching_role": str(getattr(scene, "teaching_role", "") or "explanation"),
        "explanation": narration or title,
        "key_points": points,
        "takeaway": takeaway,
        "question": _clean(getattr(scene, "question", "")),
        "options": [_clean(item) for item in (getattr(scene, "options", None) or []) if _clean(item)],
        "answer_index": int(getattr(scene, "answer_index", 0) or 0),
        "authored_flashcards": [
            {"front": _clean(item.get("front")), "back": _clean(item.get("back"))}
            for item in (getattr(scene, "flashcards", None) or [])
            if isinstance(item, dict) and _clean(item.get("front")) and _clean(item.get("back"))
        ],
        "source_excerpt": _clean(getattr(scene, "source_excerpt", "")),
        "source_refs": [str(item) for item in (getattr(scene, "source_refs", None) or [])],
        "design": {
            "source_layer": _source_layer(scene),
            "source_scene_id": source_id,
            "native": bool(visual.get("source_design_native")),
            "template_id": visual.get("template_id") or visual.get("v28_template"),
            "design_id": visual.get("design_id") or visual.get("preview_design_id"),
            "route": composition.get("route") or visual.get("adaptive_visual_route_detail"),
            "layout_family": composition.get("layout_family"),
            "app_surface": composition.get("app_surface"),
            "theme": skill_contract.get("setting", {}).get("theme") or visual.get("theme"),
            "visual_detail": skill_contract.get("setting", {}).get("visual_detail") or visual.get("visual_detail"),
            "source_evidence": list(understanding.get("evidence") or []),
            "animation_profile": motion.get("profile"),
            "reference_player": learned_design.get("player"),
            "reference_scene_id": learned_design.get("scene_id"),
            "editable": True,
        },
    }


def _records(plan: Any) -> list[dict[str, Any]]:
    return [_scene_record(index, scene) for index, scene in enumerate(getattr(plan, "scenes", []) or [])]


def _flashcards(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    cards: list[dict[str, Any]] = []
    for record in records:
        if record["kind"] in {"title", "next"}:
            continue
        if record.get("authored_flashcards"):
            for authored in record["authored_flashcards"]:
                cards.append({
                    "id": f"card-{len(cards) + 1:03d}",
                    "front": authored["front"],
                    "back": authored["back"],
                    "concept_id": record["concept_id"],
                    "source_refs": record["source_refs"],
                })
            continue
        options = record.get("options") or []
        question = record.get("question")
        if question:
            answer = options[record["answer_index"]] if options and record["answer_index"] < len(options) else record["takeaway"] or record["explanation"]
            front = question
        else:
            front = f"What is the main idea of: {record['title']}?"
            answer = record["takeaway"] or (record["key_points"][0] if record["key_points"] else record["explanation"])
        cards.append({
            "id": f"card-{len(cards) + 1:03d}",
            "front": front,
            "back": answer,
            "concept_id": record["concept_id"],
            "source_refs": record["source_refs"],
        })
    return cards[:40]


def _quiz(records: list[dict[str, Any]], cards: list[dict[str, Any]]) -> list[dict[str, Any]]:
    questions: list[dict[str, Any]] = []
    for record in records:
        options = record.get("options") or []
        if record.get("question") and options:
            questions.append({
                "id": f"question-{len(questions) + 1:03d}",
                "type": "multiple_choice",
                "question": record["question"],
                "options": options,
                "answer_index": min(record["answer_index"], len(options) - 1),
                "explanation": record["takeaway"] or record["explanation"],
                "concept_id": record["concept_id"],
                "source_refs": record["source_refs"],
            })
        elif record["kind"] not in {"title", "next"} and (record["takeaway"] or record["key_points"]):
            answer = record["takeaway"] or record["key_points"][0]
            questions.append({
                "id": f"question-{len(questions) + 1:03d}",
                "type": "short_answer",
                "question": f"In your own words, explain {record['title'] }.",
                "answer": answer,
                "explanation": record["explanation"],
                "concept_id": record["concept_id"],
                "source_refs": record["source_refs"],
            })
    return questions[:20]


def _mode_note(mode: str) -> str:
    return {
        "standard": "Balance clear explanation, useful visuals, and readable pacing.",
        "show": "Emphasise diagrams, labelled relationships, and visible changes.",
        "listen": "Keep the screen calm and let the narration carry the explanation.",
        "do": "Insert pauses for prediction, practice, and checking the result.",
        "study": "Keep definitions, steps, tables, and annotations available for review.",
    }[mode]


def _teacher_note(style: str) -> str:
    return {
        "guide": "Introduce one idea at a time and check the learner's understanding.",
        "coach": "Ask the learner to attempt, check, and explain the result.",
        "challenge": "Ask for a prediction before revealing or explaining the result.",
    }[style]


def _html_page(title: str, body: str, *, kind: str, data: Any = None) -> str:
    # Keep this as JavaScript, not HTML-escaped text.  Escape a closing script
    # sequence so a source excerpt cannot terminate the artifact's editor code.
    payload = json.dumps(data if data is not None else {}, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><style>
:root{{--bg:#0b1220;--panel:#121d31;--line:#2b3a55;--text:#eef4ff;--muted:#9fb1ca;--accent:#55d6be}}
*{{box-sizing:border-box}}body{{margin:0;background:linear-gradient(140deg,#09111f,#101c32);color:var(--text);font:16px/1.55 Segoe UI,Arial,sans-serif}}
main{{max-width:1120px;margin:auto;padding:32px 22px}}header{{display:flex;justify-content:space-between;gap:18px;align-items:start;border-bottom:1px solid var(--line);padding-bottom:18px;margin-bottom:22px}}
h1{{margin:0;font-size:clamp(26px,4vw,44px)}}h2{{margin-top:0;color:var(--accent)}}p,li{{max-width:85ch}}.card{{background:rgba(18,29,49,.92);border:1px solid var(--line);border-radius:14px;padding:20px;margin:14px 0}}
.muted{{color:var(--muted)}}button{{background:var(--accent);color:#06131b;border:0;border-radius:8px;padding:9px 13px;font-weight:700;cursor:pointer}}[contenteditable=true]{{outline:1px dashed transparent;border-radius:6px;padding:2px}}[contenteditable=true]:focus{{outline-color:var(--accent)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}}.tag{{display:inline-block;color:#07131a;background:var(--accent);border-radius:99px;padding:3px 9px;font-size:12px;margin:3px}}
pre{{white-space:pre-wrap;background:#07101d;padding:13px;border-radius:8px;overflow:auto}}a{{color:#8de9d7}}
</style></head><body><main><header><div><h1 contenteditable="true">{html.escape(title)}</h1><p class="muted">Editable {html.escape(kind)} · changes are local until you save a copy.</p></div><button type="button" onclick="saveCopy()">Save edited copy</button></header>
{body}
<script>const artifact={payload};function saveCopy(){{const blob=new Blob([document.documentElement.outerHTML],{{type:'text/html'}});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='{html.escape(kind)}-edited.html';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)}}</script>
</main></body></html>"""


def _write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _write_study_guide(path: Path, title: str, records: list[dict[str, Any]], mode: str, style: str, difficulty: str) -> None:
    lines = [f"# {title}", "", f"Mode: {mode} · Teacher: {style} · Difficulty: {difficulty}", "", _mode_note(mode), _teacher_note(style), ""]
    for record in records:
        lines.extend([f"## {record['order']}. {record['title']}", "", record["explanation"], ""])
        for point in record["key_points"]:
            lines.append(f"- {point}")
        if record["takeaway"]:
            lines.extend(["", f"**Key idea:** {record['takeaway']}"])
        lines.append("")
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8-sig")


def _write_artifact_htmls(root: Path, title: str, records: list[dict[str, Any]], cards: list[dict[str, Any]], quiz: list[dict[str, Any]], mode: str, style: str, difficulty: str, only: set[str] | None = None) -> None:
    only = only or {"study_guide", "flashcards", "quiz", "slides"}
    study_body = [f"<section class='card'><span class='tag'>{html.escape(mode)}</span><span class='tag'>{html.escape(style)}</span><span class='tag'>{html.escape(difficulty)}</span><p>{html.escape(_mode_note(mode))}</p><p>{html.escape(_teacher_note(style))}</p></section>"]
    for record in records:
        points = "".join(f"<li contenteditable='true'>{html.escape(item)}</li>" for item in record["key_points"])
        study_body.append(f"<article class='card'><h2 contenteditable=\"true\">{record['order']}. {html.escape(record['title'])}</h2><p contenteditable=\"true\">{html.escape(record['explanation'])}</p><ul>{points}</ul><p contenteditable=\"true\"><strong>Key idea:</strong> {html.escape(record['takeaway'])}</p></article>")
    if "study_guide" in only:
        (root / "study_guide.html").write_text(_html_page(title, "".join(study_body), kind="study-guide", data=records), encoding="utf-8")

    card_body = ["<section class='grid'>"]
    for card in cards:
        card_body.append(f"<article class='card'><h2 contenteditable='true'>Question</h2><p contenteditable='true'>{html.escape(card['front'])}</p><hr><h2>Answer</h2><p contenteditable='true'>{html.escape(card['back'])}</p></article>")
    card_body.append("</section>")
    if "flashcards" in only:
        (root / "flashcards.html").write_text(_html_page(f"{title} · Flashcards", "".join(card_body), kind="flashcards", data=cards), encoding="utf-8")

    quiz_body = []
    for question in quiz:
        options = question.get("options") or []
        option_html = "".join(f"<li contenteditable='true'>{html.escape(item)}</li>" for item in options)
        answer = question.get("answer") or (options[question.get("answer_index", 0)] if options else "")
        quiz_body.append(f"<article class='card'><h2 contenteditable=\"true\">{html.escape(question['question'])}</h2>{'<ol>'+option_html+'</ol>' if options else ''}<p contenteditable=\"true\"><strong>Answer:</strong> {html.escape(answer)}</p><p contenteditable=\"true\">{html.escape(question.get('explanation',''))}</p></article>")
    if "quiz" in only:
        (root / "quiz.html").write_text(_html_page(f"{title} · Quiz", "".join(quiz_body) or "<p class='card'>No grounded quiz questions were available.</p>", kind="quiz", data=quiz), encoding="utf-8")

    slides = []
    for record in records:
        points = "".join(f"<li>{html.escape(item)}</li>" for item in record["key_points"][:4])
        slides.append(f"<article class='card' style='min-height:220px'><h2 contenteditable='true'>{html.escape(record['title'])}</h2><p contenteditable='true'>{html.escape(record['takeaway'] or record['explanation'])}</p><ul>{points}</ul><small class='muted'>Design layer: {html.escape(record['design']['source_layer'])}</small></article>")
    if "slides" in only:
        (root / "slides.html").write_text(_html_page(f"{title} · Slides", "<section class='grid'>" + "".join(slides) + "</section>", kind="slides", data=records), encoding="utf-8")


def _write_workspace_index(root: Path, title: str, manifest: dict[str, Any]) -> None:
    links = []
    for item in manifest["outputs"]:
        links.append(f"<li><a href='{html.escape(item['file'])}'>{html.escape(item['label'])}</a> <span class='muted'>({html.escape(item['kind'])})</span></li>")
    design_rows = []
    for layer in manifest["design_layers"]:
        design_rows.append(f"<li><strong>{html.escape(layer['id'])}</strong>: {html.escape(layer['description'])} · editable {str(layer['editable']).lower()}</li>")
    body = f"""<section class='card'><h2>Learning workspace</h2><p>This workspace is generated from one final, source-grounded lesson plan. Edit the HTML artifacts, then save an edited copy.</p><p><span class='tag'>{html.escape(manifest['learner_mode'])}</span><span class='tag'>{html.escape(manifest['teacher_style'])}</span><span class='tag'>{html.escape(manifest['difficulty'])}</span></p></section>
<section class='card'><h2>Outputs</h2><ul>{''.join(links)}</ul></section>
<section class='card'><h2>Design layers</h2><ul>{''.join(design_rows)}</ul><p class='muted'>v68 and v26 are authored source lesson players. v28 supplies editable artifact and generated-scene layouts.</p><p><a href='/design-stage-v28' target='_blank' rel='noopener'>Open editable v28 design stage</a> · <a href='/visual-gallery' target='_blank' rel='noopener'>Review visual library</a></p></section>
<section class='card'><h2>Source-grounding</h2><p>{manifest['scene_count']} concept records · {manifest['flashcard_count']} flashcards · {manifest['quiz_count']} quiz questions. Every record keeps its source references and design provenance.</p></section>"""
    (root / "index.html").write_text(_html_page(title, body, kind="learning-workspace", data=manifest), encoding="utf-8")


def _combine_wav_files(audio_dir: Path, output: Path) -> str | None:
    files = sorted(audio_dir.glob("a_*.wav")) if audio_dir.is_dir() else []
    if not files:
        return None
    try:
        with wave.open(str(files[0]), "rb") as first:
            params = first.getparams()
            frames = [first.readframes(first.getnframes())]
        for path in files[1:]:
            with wave.open(str(path), "rb") as source:
                if source.getparams()[:4] != params[:4]:
                    return None
                frames.append(source.readframes(source.getnframes()))
        with wave.open(str(output), "wb") as target:
            target.setparams(params)
            target.writeframes(b"".join(frames))
        return str(output)
    except (OSError, wave.Error):
        return None


def build_learning_workspace(plan: Any, outdir: str | Path, *, learner_mode: Any = "show", teacher_style: Any = "guide", difficulty: Any = "standard", source: str = "final scene plan", include_images: bool = True, synthesize_audio: bool = False, audio_engine: str = "auto", audio_voice: str | None = None, selected_outputs: list[str] | None = None) -> dict[str, Any]:
    """Write only explicitly selected learning artifacts for a final plan."""
    root = Path(outdir) / "learning_workspace"
    root.mkdir(parents=True, exist_ok=True)
    # A regenerated workspace can choose a different output set. Remove only
    # artifacts owned by this generator so the on-disk files match its new
    # manifest, while preserving unrelated user files in the workspace.
    for filename in (
        "study_guide.html", "study_guide.md", "flashcards.html", "flashcards.json",
        "quiz.html", "quiz.json", "visual_summary.json", "visual_summary.png",
        "slides.html", "audio_script.txt", "audio_overview.wav", "infographic.png",
    ):
        (root / filename).unlink(missing_ok=True)
    mode = normalize_learner_mode(learner_mode)
    style = normalize_teacher_style(teacher_style)
    level = normalize_difficulty(difficulty)
    selected = set(selected_outputs) if selected_outputs is not None else {
        "audio_explanation", "study_guide", "flashcards", "quiz", "visual_summary", "slides", "infographic"
    }
    records = _records(plan)
    cards = _flashcards(records)
    questions = _quiz(records, cards)
    title = _clean(getattr(plan, "topic", "Learning workspace")) or "Learning workspace"

    learning_plan = {
        "schema_version": 1,
        "topic": title,
        "source": source,
        "learner_mode": mode,
        "teacher_style": style,
        "difficulty": level,
        "mode_note": _mode_note(mode),
        "teacher_note": _teacher_note(style),
        "concepts": records,
    }
    _write_json(root / "learning_plan.json", learning_plan)
    outputs = []
    if "study_guide" in selected:
        _write_study_guide(root / "study_guide.md", title, records, mode, style, level)
        _write_artifact_htmls(root, title, records, [], [], mode, style, level, {"study_guide"})
        outputs += [{"label": "Study guide", "file": "study_guide.html", "kind": "study_guide"}, {"label": "Study guide Markdown", "file": "study_guide.md", "kind": "study_guide_markdown"}]
    if "flashcards" in selected:
        _write_json(root / "flashcards.json", {"schema_version": 1, "topic": title, "cards": cards})
        _write_artifact_htmls(root, title, records, cards, [], mode, style, level, {"flashcards"})
        outputs += [{"label": "Flashcards", "file": "flashcards.html", "kind": "flashcards"}, {"label": "Flashcards JSON", "file": "flashcards.json", "kind": "flashcards_json"}]
    if "quiz" in selected:
        _write_json(root / "quiz.json", {"schema_version": 1, "topic": title, "questions": questions})
        _write_artifact_htmls(root, title, records, [], questions, mode, style, level, {"quiz"})
        outputs += [{"label": "Quiz", "file": "quiz.html", "kind": "quiz"}, {"label": "Quiz JSON", "file": "quiz.json", "kind": "quiz_json"}]
    if "visual_summary" in selected:
        _write_json(root / "visual_summary.json", {"schema_version": 1, "topic": title, "nodes": [{"id": r["concept_id"], "label": r["title"], "summary": r["takeaway"] or r["explanation"]} for r in records], "edges": [{"from": records[i - 1]["concept_id"], "to": records[i]["concept_id"], "label": "next"} for i in range(1, len(records))]})
        outputs.append({"label": "Visual summary data", "file": "visual_summary.json", "kind": "visual_summary_json"})
    if "slides" in selected:
        _write_artifact_htmls(root, title, records, [], [], mode, style, level, {"slides"})
        outputs.append({"label": "Editable slides", "file": "slides.html", "kind": "slides"})
    if "audio_explanation" in selected:
        audio_lines = [title, "", f"Teaching style: {style}", ""]
        for record in records:
            audio_lines.extend([record["title"], record["explanation"], ""])
        (root / "audio_script.txt").write_text("\n".join(audio_lines).rstrip() + "\n", encoding="utf-8-sig")
        outputs.append({"label": "Audio script", "file": "audio_script.txt", "kind": "audio_script"})

    audio_file = (_combine_wav_files(Path(outdir) / "audio", root / "audio_overview.wav")
                  if "audio_explanation" in selected else None)
    if audio_file is None and synthesize_audio and records:
        try:
            from .tts import synthesize

            spoken = " ".join(record["explanation"] for record in records if record["explanation"])
            synthesize(spoken, str(root / "audio_overview.wav"), audio_engine, audio_voice)
            audio_file = str(root / "audio_overview.wav")
        except Exception:
            # The text script remains available when a local speech engine is
            # not installed.  Audio generation must never make cards or notes
            # unavailable.
            audio_file = None
    image_outputs: list[dict[str, str]] = []
    if include_images and ("visual_summary" in selected or "infographic" in selected):
        if "visual_summary" in selected:
            try:
                from .mindmap import render_mindmap
                render_mindmap(plan, str(root / "visual_summary.png"))
                image_outputs.append({"label": "Visual summary PNG", "file": "visual_summary.png", "kind": "visual_summary"})
            except Exception:
                pass
        if "infographic" in selected:
            try:
                from .infographic import render_infographic
                render_infographic(plan, str(root / "infographic.png"), style="auto")
                image_outputs.append({"label": "Infographic PNG", "file": "infographic.png", "kind": "infographic"})
            except Exception:
                pass
    outputs.extend(image_outputs)
    if "audio_explanation" in selected and synthesize_audio and records and audio_file is None:
        try:
            from .tts import synthesize
            spoken = " ".join(record["explanation"] for record in records if record["explanation"])
            synthesize(spoken, str(root / "audio_overview.wav"), audio_engine, audio_voice)
            audio_file = str(root / "audio_overview.wav")
        except Exception:
            audio_file = None
    if audio_file and "audio_explanation" in selected:
        outputs.append({"label": "Audio overview", "file": "audio_overview.wav", "kind": "audio"})
    manifest = {
        "schema_version": 1,
        "topic": title,
        "source": source,
        "learner_mode": mode,
        "teacher_style": style,
        "difficulty": level,
        "scene_count": len(records),
        "flashcard_count": len(cards),
        "quiz_count": len(questions),
        "outputs": outputs,
        "design_layers": [
            {"id": "v68", "description": "Exact authored lesson scenes", "editable": True},
            {"id": "general_subject_v26", "description": "Subject-themed reusable lesson scenes", "editable": True},
            {"id": "general_basic_v26", "description": "Basic reusable lesson scenes", "editable": True},
            {"id": "v28", "description": "Editable generated templates, diagrams, cards, and slides", "editable": True},
        ],
        "editable_fields": ["title", "explanation", "key_points", "takeaway", "learner_mode", "teacher_style", "difficulty", "template_id", "motion", "density"],
    }
    _write_json(root / "workspace_manifest.json", manifest)
    _write_workspace_index(root, title, manifest)
    return {**manifest, "directory": str(root), "index": str(root / "index.html"), "manifest_path": str(root / "workspace_manifest.json")}


__all__ = [
    "DIFFICULTIES", "LEARNER_MODES", "TEACHER_STYLES", "build_learning_workspace",
    "difficulty_from_profile", "mode_from_profile", "normalize_difficulty",
    "normalize_learner_mode", "normalize_teacher_style",
]
