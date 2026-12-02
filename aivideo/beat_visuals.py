"""beat_visuals.py — Narration-to-Visual Analysis Engine

SYSTEM ROLE
-----------
This module is the permanent bridge between *what the narrator says*
and *what appears on screen*.  It is called automatically for every
scene in every lesson.

HOW IT WORKS
------------
1. analyse_narration(narration_text, role, title, visual_context)
   → returns a list of Beat objects, one per sentence.
   Each Beat has:
     • topic  : what concept/idea this sentence is about
     • visual : the best diagram type for that idea
     • renderer: the function that draws it

2. For every lesson in the 130-lesson course the TOPIC_PATTERNS table
   maps keyword patterns to visual renderers.  New lessons get new
   entries here — nowhere else.

3. render_beat_clip(scene, audio, out) encodes a clip where the visual
   changes at every sentence boundary to match what is being said.

ADDING A NEW TOPIC
------------------
Add one line to TOPIC_PATTERNS:
    (r"\\bmy_new_term\\b",  "my_topic",  my_diagram_function),
The function signature must be: fn(progress, style, title) -> Image.

This covers the whole course automatically without touching any other file.
"""
from __future__ import annotations
import re
from dataclasses import dataclass, field
from typing import Callable

from PIL import Image


# ═══════════════════════════════════════════════════════════════════════════════
# TOPIC → VISUAL PATTERN TABLE
# One entry per distinct concept type across all 130 lessons.
# Format: (regex_pattern, topic_name, renderer_fn_or_None)
#   renderer_fn = None  →  use the generic terminal or fallback renderer
#   renderer_fn = fn    →  call fn(progress, style, title) directly
# ═══════════════════════════════════════════════════════════════════════════════

def _get_patterns():
    """Build the pattern table lazily to avoid circular imports."""
    from .lesson_diagrams import (
        draw_browser_server, draw_vscode_interface, draw_folder_tree,
        draw_pwd_ls, draw_debug_failure, draw_debug_evidence, draw_debug_fix,
        draw_project_overview, draw_recap_task, draw_lesson_route,
    )
    from .course_diagrams import (
        draw_html_structure, draw_css_box_model, draw_flexbox, draw_css_grid,
        draw_responsive_design, draw_git_workflow, draw_dns_https,
        draw_js_variables, draw_js_dom, draw_js_array_methods, draw_fetch_async,
        draw_python_data_types, draw_oop_classes,
        draw_sql_relations, draw_rest_api,
        draw_react_component, draw_cicd_pipeline,
        draw_before_after, draw_concept_card,
    )

    # ── Terminal / shell commands ──────────────────────────────────────────────
    TERM = None   # signals "use terminal renderer with this command"
    RECALL = "recall"  # signals "show prediction pause card"

    return [
        # ── Shell commands (highest priority — exact command words) ───────────
        (r"\bmkdir\b",                              "mkdir",        TERM),
        (r"\bcd\s+\S|\bcd\b.*\bfolder\b",          "cd",           TERM),
        (r"\btouch\b",                              "touch",        TERM),
        (r"\bpwd\b(?!.*and ls)",                    "pwd",          TERM),
        (r"\bls\b(?!.*lists?\b)",                   "ls",           TERM),
        (r"\bgit\s+(?:add|commit|push|pull|status|log|diff|clone|merge|branch)",
                                                    "git_cmd",      TERM),
        (r"\bnpm\s+(?:install|run|start|build)",    "npm",          TERM),
        (r"\bpip\s+install\b|\bpython\s+-m\b",      "python_cmd",   TERM),
        (r"\bdocker\s+(?:build|run|compose)",        "docker_cmd",   TERM),

        # ── Prediction / check pauses ─────────────────────────────────────────
        (r"\bpredict\b|\bwhat will\b|\bbefore you run\b|\bbefore.*press enter\b"
         r"|\bwhat (?:do you think|would you expect)\b",
                                                    "predict",      RECALL),

        # ── CL01 — Web Foundations ─────────────────────────────────────────────
        # Browser/server
        (r"\bbrowser\b.*\bserver\b|\bserver\b.*\bbrowser\b"
         r"|\bhttp request\b|\bget request\b|\bhtml response\b"
         r"|\burl\b.*\bbrowser\b|\bbrowser\b.*\burl\b",
                                                    "browser_server",   draw_browser_server),
        # VS Code
        (r"\bvs\s*code\b|\bcode editor\b|\bfile sidebar\b|\bexplorer panel\b"
         r"|\btabbed editing\b|\bintegrated terminal\b",
                                                    "vscode",           draw_vscode_interface),
        # Folders and files
        (r"\bfolder\b|\bdirectory\b|\bfile path\b|\brelative path\b"
         r"|\bproject folder\b|\bproject structure\b",
                                                    "folders",          draw_folder_tree),
        # pwd and ls
        (r"\bpwd\b|\bworking directory\b|\bprint.*directory\b"
         r"|\bls\b.*\bfiles\b|\blist.*files\b",
                                                    "pwd_ls",           draw_pwd_ls),
        # HTML structure
        (r"\bhtml\b.*\btree\b|\bdoctype\b|\bhtml\b.*\bhead\b|\bhtml\b.*\bbody\b"
         r"|\bnesting\b|\belements?\b.*\btags?\b|\bdocument.*structure\b",
                                                    "html_structure",   draw_html_structure),
        # CSS box model
        (r"\bbox model\b|\bpadding\b|\bmargin\b|\bborder\b.*\bcss\b|\bbox-sizing\b"
         r"|\bcontent area\b",
                                                    "css_box_model",    draw_css_box_model),
        # Flexbox
        (r"\bflex(?:box)?\b|\bflex container\b|\bjustify-content\b|\balign-items\b"
         r"|\bflex-wrap\b|\bmain axis\b|\bcross axis\b",
                                                    "flexbox",          draw_flexbox),
        # CSS Grid
        (r"\bcss grid\b|\bgrid container\b|\bgrid-template\b|\bfr units?\b"
         r"|\bauto-fit\b|\bminmax\b|\btracks?\b.*grid\b",
                                                    "css_grid",         draw_css_grid),
        # Responsive
        (r"\bresponsive\b|\bmedia quer(?:y|ies)\b|\bmobile-first\b|\bbreakpoint\b"
         r"|\bviewport\b|\bfluid sizing\b",
                                                    "responsive",       draw_responsive_design),
        # Git workflow
        (r"\bgit\b.*\bcommit\b|\bgit\b.*\bpush\b|\bgit\b.*\bstage\b"
         r"|\bworking tree\b|\bstaging area\b|\blocal repo\b|\bremote\b.*\bgit\b",
                                                    "git_workflow",     draw_git_workflow),
        # DNS / HTTPS
        (r"\bdns\b|\bdomain name\b|\bhttps?\b|\bssl\b|\btls\b|\bencrypt\b"
         r"|\bip address\b.*\bdomain\b",
                                                    "dns_https",        draw_dns_https),

        # ── CL02 — JavaScript ─────────────────────────────────────────────────
        # Variables / types
        (r"\bconst\b|\blet\b|\bvar\b(?!iable)|string.*number\b|\bboolean\b"
         r"|\btypeof\b|\bdata type\b|\btype conversion\b",
                                                    "js_variables",     draw_js_variables),
        # DOM
        (r"\bdom\b|\bdocument object model\b|\bqueryselector\b|\btextcontent\b"
         r"|\bclasslist\b|\belement reference\b|\bdom tree\b",
                                                    "js_dom",           draw_js_dom),
        # Array methods
        (r"\barray\.map\b|\barray\.filter\b|\b\.reduce\b|\b\.find\b"
         r"|\bmap.*filter\b|\barray methods?\b|\b\.some\b|\b\.every\b",
                                                    "js_array_methods", draw_js_array_methods),
        # Fetch / async
        (r"\bfetch\b|\basync\b|\bawait\b|\bpromise\b|\bxmlhttprequest\b"
         r"|\bhttp request\b.*\bjavascript\b|\btry.*catch\b",
                                                    "fetch_async",      draw_fetch_async),

        # ── CL03 — Python ─────────────────────────────────────────────────────
        # Python types
        (r"\bpython\b.*\btype\b|\bstr\b.*\bint\b|\bdict\b|\blist\b.*\bpython\b"
         r"|\bboolean\b.*\bpython\b",
                                                    "python_types",     draw_python_data_types),
        # OOP / Classes
        (r"\bclass\b.*\b(?:python|def|__init__)\b|\binstance\b|\bself\b"
         r"|\bobject-oriented\b|\boop\b|\binheritance\b",
                                                    "oop_classes",      draw_oop_classes),

        # ── CL04 — Databases / API ────────────────────────────────────────────
        # SQL
        (r"\bsql\b|\bselect\b.*\bfrom\b|\bjoin\b.*\btable\b|\bforeign key\b"
         r"|\brelational\b|\bentities?\b.*\btable\b|\bprimary key\b",
                                                    "sql_relations",    draw_sql_relations),
        # REST API
        (r"\brest api\b|\bhttp verbs?\b|\bget\b.*\bpost\b|\bendpoint\b"
         r"|\bcrud\b|\bstatus code\b|\b404\b|\b200\b.*\bapi\b",
                                                    "rest_api",         draw_rest_api),

        # ── CL05 — React / Next.js ────────────────────────────────────────────
        # React
        (r"\breact\b|\bcomponent\b.*\bprops?\b|\bjsx\b|\busestate\b|\buseeffect\b"
         r"|\brender\b.*\bcomponent\b|\bcomponent tree\b",
                                                    "react_component",  draw_react_component),

        # ── CL06 — Professional engineering ──────────────────────────────────
        # CI/CD
        (r"\bci/?cd\b|\bpipeline\b.*\bdeploy\b|\bgithub actions\b|\bbuild.*test.*deploy\b"
         r"|\bquality gate\b|\bartifact\b.*\bpipeline\b",
                                                    "cicd_pipeline",    draw_cicd_pipeline),

        # ── Cross-course structural patterns ─────────────────────────────────
        # Demonstration context (fires for demo overview narration)
        (r"\bdemonstrate\b|\bsmallest working slice\b|\bnarrate intent\b"
         r"|\bobservable (?:output|result|step)\b|\bstep by step\b",
                                                    "demo_overview",    None),
        # Debugging (generic — fires when no specific debug diagram matched first)
        (r"\bshow.*fail|\bfailure first\b|\bsymptom\b|\bdoes not behave\b",
                                                    "debug_failure",    draw_debug_failure),
        (r"\binspect.*evidence\b|\bevidence.*inspect\b|\bdevtools\b|\bhypothesis\b"
         r"|\bform.*hypothesis\b",
                                                    "debug_evidence",   draw_debug_evidence),
        (r"\bone change\b|\bre-test\b|\bregression check\b|\bundo and try\b",
                                                    "debug_fix",        draw_debug_fix),
        # Task handoff — requires stronger signals to avoid false matches
        (r"\battempt.*(?:task|independent)\b|\bindependent.*task\b"
         r"|\bdeliver(?:able)?\b.*(?:attempt|build now)\b"
         r"|\bbuild it yourself\b|\battempt before\b",
                                                    "recap_task",       draw_recap_task),
        # Lesson structure
        (r"\blesson (?:route|structure|flow|segment)\b|\bsix segment\b",
                                                    "lesson_route",     draw_lesson_route),
        # Project overview
        (r"\bwhat you will build\b|\bend product\b|\bfinal (?:project|result)\b",
                                                    "project_overview", draw_project_overview),
        # Before/after comparison (generic)
        (r"\bbefore.*after\b|\bchanges? from\b|\bnow it shows?\b",
                                                    "before_after",     draw_before_after),
    ]


# ── Beat dataclass ────────────────────────────────────────────────────────────

@dataclass
class Beat:
    index:     int
    sentence:  str
    topic:     str
    renderer:  str              # name of renderer function
    renderer_fn: object         # actual callable or None
    progress:  float            # 0–1, when this beat becomes active
    extra:     dict = field(default_factory=dict)


# ── Core analyser ─────────────────────────────────────────────────────────────

def analyse_narration(narration: str, role: str = "", title: str = "",
                      visual_context: dict | None = None) -> list[Beat]:
    """Analyse narration text sentence-by-sentence.

    Returns one Beat per sentence.  Each beat carries:
      - topic     : what concept is being discussed
      - renderer  : which visual function to call
      - progress  : when in the clip this beat starts (0–1)

    This is the single entry point for all narration→visual analysis.
    Every lesson in the course flows through here.
    """
    visual_context = visual_context or {}
    patterns = _get_patterns()

    sentences = [s.strip() for s in
                 re.split(r"(?<=[.!?])\s+", narration.strip())
                 if len(s.strip().split()) >= 3]

    if not sentences:
        return []

    beats: list[Beat] = []
    n = len(sentences)

    for i, sent in enumerate(sentences):
        progress = i / n
        low = sent.lower()

        # Match against pattern table
        matched_topic = "general"
        matched_renderer = None
        matched_name = "fallback"

        for pattern, topic, fn in patterns:
            if re.search(pattern, low, re.I):
                matched_topic = topic
                matched_renderer = fn
                matched_name = fn.__name__ if callable(fn) else (
                    "terminal_command" if fn is None and topic not in ("predict",)
                    else "recall_card"
                )
                break

        # Build extra context for this beat
        extra: dict = {}

        # Role-level overrides: some roles always need their role diagram
        # regardless of sentence content (hook, orientation, recap)
        if role == "hook":
            # Hook always shows project overview regardless of sentence content
            from .lesson_diagrams import draw_project_overview
            matched_topic = "project_overview"
            matched_renderer = draw_project_overview
            matched_name = "draw_project_overview"
            extra["deliverable"] = visual_context.get("deliverable", "")

        elif role == "orientation" and i == 0:
            from .lesson_diagrams import draw_lesson_route
            matched_topic = "lesson_route"
            matched_renderer = draw_lesson_route
            matched_name = "draw_lesson_route"

        elif role == "orientation":
            # All orientation sentences show the lesson route map
            # (not folder diagrams even if sentences mention deliverable/folders)
            from .lesson_diagrams import draw_lesson_route
            matched_topic = "lesson_route"
            matched_renderer = draw_lesson_route
            matched_name = "draw_lesson_route"

        elif role == "recap":
            from .lesson_diagrams import draw_recap_task
            matched_topic = "recap_task"
            matched_renderer = draw_recap_task
            matched_name = "draw_recap_task"
            extra = dict(visual_context)

        elif role == "misconception":
            # Debugging scenes: use the sub-stage based on title
            tl = title.lower()
            if "failure" in tl or "show" in tl:
                from .lesson_diagrams import draw_debug_failure
                matched_renderer = draw_debug_failure
                matched_name = "draw_debug_failure"
                matched_topic = "debug_failure"
                panels = visual_context.get("panels", [""])
                extra["symptom"] = panels[0] if panels else ""
            elif "evidence" in tl or "inspect" in tl:
                from .lesson_diagrams import draw_debug_evidence
                matched_renderer = draw_debug_evidence
                matched_name = "draw_debug_evidence"
                matched_topic = "debug_evidence"
            elif "fix" in tl or "verify" in tl:
                from .lesson_diagrams import draw_debug_fix
                matched_renderer = draw_debug_fix
                matched_name = "draw_debug_fix"
                matched_topic = "debug_fix"

        elif role == "guided_practice":
            # Guided steps always show the step progress diagram as default,
            # but concept mentions override to show that concept
            if matched_topic == "general":
                from .lesson_diagrams import draw_guided_step
                matched_renderer = draw_guided_step
                matched_name = "draw_guided_step"
                matched_topic = "guided_step"
                extra = {
                    "_step_num":    visual_context.get("_step_num", 1),
                    "_total_steps": visual_context.get("_total_steps", 5),
                    "_all_steps":   visual_context.get("_all_steps", [title]),
                }

        elif role == "knowledge_check" and matched_topic == "general":
            matched_topic = "recall_card"
            matched_renderer = None
            matched_name = "recall_card"

        beats.append(Beat(
            index=i,
            sentence=sent,
            topic=matched_topic,
            renderer=matched_name,
            renderer_fn=matched_renderer,
            progress=progress,
            extra=extra,
        ))

    return beats


# ── Frame renderer ────────────────────────────────────────────────────────────

def render_beat(beat: Beat, scene, local_progress: float,
                style: str = "auto") -> Image.Image | None:
    """Render one beat frame.

    local_progress: 0→1 within this individual beat's duration
                    (drives the diagram's internal animation)
    """
    title = scene.title
    visual = scene.visual

    fn = beat.renderer_fn

    # Named function renderers
    if callable(fn):
        name = fn.__name__
        if name == "draw_project_overview":
            return fn(local_progress, style, beat.extra.get("deliverable","") or title)
        if name == "draw_lesson_route":
            return fn(local_progress, style, title)
        if name == "draw_guided_step":
            return fn(local_progress,
                      beat.extra.get("_step_num", 1),
                      beat.extra.get("_total_steps", 5),
                      title,
                      beat.extra.get("_all_steps", [title]),
                      style)
        if name == "draw_debug_failure":
            symptom = beat.extra.get("symptom") or (
                visual.get("panels", [""])[0] if visual.get("panels") else "")
            return fn(local_progress, symptom[:200], style, title)
        if name == "draw_debug_evidence":
            return fn(local_progress, style, title)
        if name == "draw_debug_fix":
            return fn(local_progress, style, title)
        if name == "draw_recap_task":
            deliverable = (visual.get("panels", [""])[0]
                          if visual.get("panels") else title)
            return fn(local_progress, style, title, deliverable, visual)
        # All other named renderers: fn(progress, style, title)
        try:
            return fn(local_progress, style, title)
        except Exception:
            return fn(local_progress, style)

    # Terminal command renderer
    if beat.topic in ("mkdir","cd","touch","pwd","ls","git_cmd","npm",
                      "python_cmd","docker_cmd","demo_overview"):
        from .scene_visuals import draw_terminal_scene

        class _S:
            teaching_role = "worked_example"
            title = beat.sentence[:60]
            narration = beat.sentence
            visual = {
                "type": "demo",
                "panels": [beat.sentence, ""],
                "demo_language": scene.visual.get("demo_language","bash"),
                "beat_phrases": [],
                "_frames": [],
            }

        return draw_terminal_scene(_S(), local_progress, style)

    # Recall / prediction pause
    if beat.topic in ("predict", "recall_card"):
        from .scene_visuals import draw_recall_scene

        class _R:
            teaching_role = "knowledge_check"
            title = beat.sentence[:60]
            narration = beat.sentence
            visual = {
                "type": "recall",
                "labels": [beat.sentence[:100],
                           "Think before continuing."],
                "answer_fraction": 0.45,
                "_frames": [],
            }

        return draw_recall_scene(_R(), local_progress, style)

    # Fallback: use the scene's own visual renderer
    from .scene_visuals import draw_scene_visual
    result = draw_scene_visual(scene, local_progress, style)
    if result is not None:
        return result

    from .teaching_visuals import render_teaching_frame
    return render_teaching_frame(scene, local_progress, style)


# ── Clip encoder ──────────────────────────────────────────────────────────────

def render_beat_clip(scene, audio_path: str, out_path: str,
                     style: str = "auto", fps: int = 12,
                     threads: int = 4) -> float:
    """Encode a clip with one visual frame per narration beat.

    This is the central rendering function for the manuscript pipeline.
    Every scene in every lesson is encoded here.

    Flow:
      1. analyse_narration → list[Beat]
      2. For each beat: render_beat → Image
      3. ffmpeg concat → MP4 (each image held for its beat's duration)
    """
    import os
    import tempfile

    from .video import audio_seconds, PAD, _ffmpeg, _run

    dur = audio_seconds(audio_path) + PAD
    total_frames = round(dur * fps)

    beats = analyse_narration(
        scene.narration,
        role=scene.teaching_role or "",
        title=scene.title,
        visual_context=scene.visual,
    )

    if not beats:
        # No analysable sentences — fall back to standard animated clip
        from .video import make_clip_animated
        return make_clip_animated(scene, audio_path, out_path, style,
                                  fps=fps, threads=threads)

    with tempfile.TemporaryDirectory(
            dir=os.path.dirname(os.path.abspath(out_path)),
            ignore_cleanup_errors=True) as tmp:

        # Render one PNG per beat (use mid-point of beat for the image)
        beat_starts = [b.progress for b in beats] + [1.0]
        beat_images = []

        for bi, beat in enumerate(beats):
            # local_progress = 0.6 (mid-beat, ensures content is revealed)
            local_p = 0.6
            img = None
            try:
                img = render_beat(beat, scene, local_p, style)
            except Exception:
                pass
            if img is None:
                # Hard fallback
                try:
                    from .scene_visuals import draw_scene_visual
                    img = draw_scene_visual(scene, beat.progress + 0.05, style)
                except Exception:
                    pass
            if img is None:
                from .teaching_visuals import render_teaching_frame
                img = render_teaching_frame(scene, beat.progress + 0.05, style)

            kpath = os.path.join(tmp, f"beat_{bi:03d}.png")
            img.save(kpath, optimize=True)
            beat_images.append(kpath)

        # Build ffmpeg concat list
        listfile = os.path.join(tmp, "frames.txt")
        with open(listfile, "w") as f:
            for bi, kpath in enumerate(beat_images):
                p_start = beat_starts[bi]
                p_end   = beat_starts[bi + 1]
                hold    = max(1, round((p_end - p_start) * total_frames))
                for _ in range(hold):
                    f.write(f"file '{kpath}'\n")
                    f.write(f"duration {1/fps:.6f}\n")
            # Concat demuxer requires a final frame entry without duration
            f.write(f"file '{beat_images[-1]}'\n")

        cmd = [
            _ffmpeg(), "-y", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", listfile,
            "-i", audio_path,
            "-t", f"{dur:.4f}",
            "-af", f"apad=pad_dur={PAD}",
            "-c:v", "libx264", "-threads", str(threads),
            "-preset", "ultrafast", "-tune", "zerolatency",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "24000", "-ac", "1",
            "-shortest", out_path,
        ]
        _run(cmd)

    return dur


# ── Public summary (for diagnostics) ─────────────────────────────────────────

def describe_beats(scene) -> list[dict]:
    """Return a human-readable list of beats for a scene (for auditing)."""
    beats = analyse_narration(
        scene.narration,
        role=scene.teaching_role or "",
        title=scene.title,
        visual_context=scene.visual,
    )
    return [
        {
            "sentence": b.sentence[:80],
            "topic":    b.topic,
            "renderer": b.renderer,
            "progress": round(b.progress, 3),
        }
        for b in beats
    ]
