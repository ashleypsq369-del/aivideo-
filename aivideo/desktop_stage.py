"""Capture the pack's unmodified desktop player using its JSON playback API.

Enhanced with V2 features:
- Intro hero slides
- Cursor movements and clicks
- Keyboard key display
- Multi-terminal types
- Advanced spotlight system
"""
from base64 import b64decode
import json
import subprocess
from contextlib import contextmanager
from html import escape
from pathlib import Path
import re

from .responsive_lesson import _browser
from .scene_validator import validate_lesson
from .text_fitting import board_rows
from .intro_stage import (
    intro_course, intro_words, intro_picture, 
    intro_today, intro_predict
)

# All desktop capture paths use the v28 Studio runtime.  It is the complete
# 198-design teaching library and exposes the playback API used by
# pack_capture.cjs.
_TEMPLATE = Path(__file__).parent / "design_stage_v28.html"

# Terminal type mappings
TERMINAL_TYPES = {
    "cmd": "cmd",
    "command": "cmd",
    "windows": "cmd",
    "powershell": "ps",
    "ps": "ps",
    "bash": "bash",
    "sh": "bash",
    "linux": "bash",
    "python": "py",
    "py": "py",
    "repl": "py"
}


def pack_lesson(scene, steps, with_intro=True):
    lesson = _pack_lesson(scene, steps, with_intro)
    lesson["narration"] = scene.narration
    visual = getattr(scene, "visual", {}) or {}
    # The browser capture uses these job-level tokens for the outer stage and
    # caption treatment. The authored source scene itself remains untouched.
    lesson["theme"] = str(visual.get("theme") or "auto")
    lesson["teaching_format"] = str(visual.get("teaching_format") or "animated_explainer")
    lesson["visual_detail"] = str(visual.get("visual_detail") or "detailed")
    # Display examples only on the action that introduces them.
    return lesson


def _pack_lesson(scene, steps, with_intro=True):  # Enable intro by default
    """Build lesson JSON with enhanced V2 features.

    Accepts both old-format steps (op: ...) and new-format steps from
    desktop_lesson.py (win:/card:/run: ...).  New-format steps are passed
    straight through as beats – they are already valid lesson_studio.html
    step objects and need no further translation.
    """
    role = {"guided_practice": "task", "misconception": "dbg", "recap": "sum",
            "worked_example": "how", "hook": "ex"}.get(scene.teaching_role, "def")
    beats = []
    draft = saved = ""
    width = 900

    # ── NEW-FORMAT FAST PATH ──────────────────────────────────────────────────
    # Steps from desktop_lesson.py use win:/card:/run: keys – they are already
    # valid lesson_studio.html step objects.  Wrap each one directly into a beat
    # and skip the old op: translation logic entirely.
    # Every current desktop renderer emits executable Studio actions without
    # an ``op`` field. Detect that contract directly so authored design/DZ/SVG
    # actions cannot fall through to the older op translator and raise KeyError.
    is_new_format = bool(steps and isinstance(steps[0], dict)
                         and "op" not in steps[0])

    if is_new_format:
        # Handle intro slide first (same as old path)
        has_intro_data = (with_intro and hasattr(scene, 'visual') and
                         scene.visual and isinstance(scene.visual, dict) and
                         scene.visual.get('intro_slide'))
        if has_intro_data:
            intro_data = scene.visual['intro_slide']
            intro_type = intro_data.get('type', 'intro-course')
            w_hold = intro_data.get('w', 2600)
            try:
                if intro_type == 'intro-course':
                    intro_step = intro_course(
                        brand=intro_data.get('brand', 'CodeLaunch'),
                        code=intro_data.get('code', 'L001'),
                        title=intro_data.get('title', scene.title),
                        course_name=intro_data.get('course', 'Course'),
                        when=intro_data.get('when', 'Day 1'),
                        narration=intro_data.get('narration'), w=w_hold)
                elif intro_type == 'intro-words':
                    intro_step = intro_words(
                        words_list=intro_data.get('words', []),
                        footer=intro_data.get('footer', ''),
                        narration=intro_data.get('narration'), w=w_hold)
                elif intro_type == 'intro-picture':
                    intro_step = intro_picture(
                        title=intro_data.get('title', ''),
                        symbols=intro_data.get('symbols', []),
                        footer=intro_data.get('footer', ''),
                        narration=intro_data.get('narration'), w=w_hold)
                elif intro_type == 'intro-today':
                    intro_step = intro_today(
                        heading=intro_data.get('heading', 'Today you will'),
                        objectives=intro_data.get('objectives', []),
                        narration=intro_data.get('narration'), w=w_hold)
                elif intro_type == 'intro-predict':
                    intro_step = intro_predict(
                        tag=intro_data.get('tag', 'PREDICT FIRST'),
                        question=intro_data.get('question', ''),
                        instruction=intro_data.get('instruction', ''),
                        narration=intro_data.get('narration'), w=w_hold)
                else:
                    intro_step = None
                if intro_step:
                    beats.append({"n": "Introduction", "s": [intro_step]})
            except Exception as e:
                print(f"Warning: Could not generate intro slide: {e}")

        # Wrap each new-format step as a beat.
        # E9: Blank window at scene start – ensure the first content step fires
        # AFTER the window is visible. Add a zero-narration window-switch beat
        # first so the window is "on" before narration plays.
        steps_have_hero = any(s.get("hero") for s in steps)
        if steps_have_hero and beats and beats[0].get("n") == "Introduction":
            beats.pop(0)  # remove the duplicate intro_slide beat

        native_steps = []
        native_source_indices = []
        capture_action_beats = [None] * len(steps)

        def flush_native_steps():
            if native_steps:
                # Keep a lesson scene's action sequence together.  Splitting
                # each card reveal, pause, and answer into a new video scene
                # reset the page between clips and left the learner staring
                # at an empty "Pause and think" board.
                beat_index = len(beats)
                beats.append({"n": scene.title, "s": list(native_steps)})
                for source_index in native_source_indices:
                    capture_action_beats[source_index] = beat_index
                native_steps.clear()
                native_source_indices.clear()

        for idx, step in enumerate(steps):
            say   = step.get("say") or ""
            title = step.get("card", {}).get("t") if step.get("card") else None
            name  = title or scene.title
            if step.get("tpl"):
                flush_native_steps()
                # v28 template scenes are expanded by design_stage_v28.html's
                # setL() contract.  Keep the full editable data together with
                # the template ID instead of flattening it into a card.
                data = dict(step.get("data") or {})
                data.setdefault("title", scene.title)
                data.setdefault("say", say)
                capture_action_beats[idx] = len(beats)
                beats.append({"n": name, "tpl": step["tpl"], "data": data,
                              "lesson": True})
                continue
            beat_step = dict(step)
            if "say" not in beat_step:
                beat_step["say"] = say

            native_steps.append(beat_step)
            native_source_indices.append(idx)

        flush_native_steps()

        lesson = validate_lesson({
            "k": scene.teaching_role,
            "title": scene.title,
            "scenes": beats
        })
        last_content_beat = max(0, len(lesson["scenes"]) - 1)
        lesson["_capture_action_beats"] = [
            last_content_beat if beat_index is None else beat_index
            for beat_index in capture_action_beats
        ]
        return lesson
    # ── END NEW-FORMAT FAST PATH ──────────────────────────────────────────────
    
    # Validate steps before processing
    for i, step in enumerate(steps):
        if not isinstance(step, dict):
            print(f"WARNING: Step {i} is not a dict: {type(step)}")
            continue
        if "op" not in step:
            print(f"WARNING: Step {i} missing 'op' field: {step.keys()}")
        if "say" not in step:
            print(f"WARNING: Step {i} missing 'say' field")
    
    # Check for intro slide in scene visual data (safely)
    has_intro_data = (with_intro and hasattr(scene, 'visual') and 
                     scene.visual and isinstance(scene.visual, dict) and 
                     scene.visual.get('intro_slide'))
    
    if has_intro_data:
        intro_data = scene.visual['intro_slide']
        intro_type = intro_data.get('type', 'intro-course')
        
        print(f"[pack_lesson] Generating intro slide: type={intro_type}, title={intro_data.get('title', 'N/A')}")
        
        try:
            # Generate intro slide step
            w_hold = intro_data.get('w', 2600)
            if intro_type == 'intro-course':
                intro_step = intro_course(
                    brand=intro_data.get('brand', 'CodeLaunch'),
                    code=intro_data.get('code', 'L001'),
                    title=intro_data.get('title', scene.title),
                    course_name=intro_data.get('course', 'Course'),
                    when=intro_data.get('when', 'Day 1'),
                    narration=intro_data.get('narration'),
                    w=w_hold
                )
            elif intro_type == 'intro-words':
                intro_step = intro_words(
                    words_list=intro_data.get('words', []),
                    footer=intro_data.get('footer', ''),
                    narration=intro_data.get('narration'),
                    w=w_hold
                )
            elif intro_type == 'intro-picture':
                intro_step = intro_picture(
                    title=intro_data.get('title', ''),
                    symbols=intro_data.get('symbols', []),
                    footer=intro_data.get('footer', ''),
                    narration=intro_data.get('narration'),
                    w=w_hold
                )
            elif intro_type == 'intro-today':
                intro_step = intro_today(
                    heading=intro_data.get('heading', 'Today you will'),
                    objectives=intro_data.get('objectives', []),
                    narration=intro_data.get('narration'),
                    w=w_hold
                )
            elif intro_type == 'intro-predict':
                intro_step = intro_predict(
                    tag=intro_data.get('tag', 'PREDICT FIRST'),
                    question=intro_data.get('question', ''),
                    instruction=intro_data.get('instruction', ''),
                    narration=intro_data.get('narration'),
                    w=w_hold
                )
            else:
                intro_step = None
            
            if intro_step:
                print(f"[pack_lesson] Intro step generated successfully!")
                print(f"[pack_lesson] Intro step has 'hero' key: {('hero' in intro_step)}")
                print(f"[pack_lesson] Intro step has 'say' key: {('say' in intro_step)}")
                beats.append({"n": "Introduction", "s": [intro_step]})
        except Exception as e:
            # Log error but don't crash - just skip intro slide
            print(f"Warning: Could not generate intro slide: {e}")
            intro_step = None
    
    render_steps = []
    render_step_sources = []
    index = 0
    while index < len(steps):
        step = dict(steps[index])
        op = step.get("op")
        pairable = op == "recall" or (op == "question" and not step.get("rows"))
        if (pairable and index + 1 < len(steps)
                and steps[index + 1].get("op") == "board"):
            step["_paired_answer"] = steps[index + 1]
            render_steps.append(step)
            render_step_sources.append((index, index + 1))
            index += 2
        else:
            render_steps.append(step)
            render_step_sources.append((index,))
            index += 1

    def answer_rows(answer_step):
        answer_heading = str(answer_step.get("heading") or "").strip()
        values = [str(value) for value in answer_step.get("values", [])]
        rows = []
        if answer_heading:
            if not answer_heading.casefold().startswith("answer"):
                answer_heading = "Answer: " + answer_heading
            rows.append("**" + answer_heading + "**")
        rows.extend(values)
        return [escape(value) for value in board_rows(rows)]

    capture_action_beats = [None] * len(steps)
    for render_index, step in enumerate(render_steps):
        heading = step.get("heading", scene.title)
        speech = step["say"]
        op = step["op"]
        filename = step.get("file", "index.html")
        if op == "template":
            action = {"win":"wb","clr":heading}
        elif op == "terminal":
            # Determine terminal type (default to bash)
            shell_type = step.get("shell", "bash")
            terminal_type = TERMINAL_TYPES.get(shell_type.lower(), "bash")
            
            action = {
                "win": "tm",
                "tm": terminal_type,
                "run": [[step["command"], step.get("output", [])]]
            }
            
            # Add keyboard key display if specified
            if step.get("show_key"):
                action["key"] = step["show_key"]
        elif op == "devtools":
            # Support multiple DevTools tabs
            tab = step.get("tab", "Console")
            lines = step.get("lines", [])
            
            action = {
                "win": "dt",
                "dt": {
                    "tab": tab,
                    "l": lines,
                    "ms": step.get("delay", 600)  # Delay between lines
                }
            }
            # lines variable not used anymore
        elif op == "diagram":
            # Handle new diagram format with diagram_type and labels
            diagram_type = step.get("diagram_type", step.get("diagram", "concept"))
            labels = step.get("labels", [heading])
            
            # Map diagram_type to whiteboard diagram codes
            diagram_map = {
                "browser-server": ["bs_model", 240, 100, labels[:4]],
                "flowchart": ["f", 180, labels[:6], "#1F5FBF"],
                "cycle": ["cy", 480, 240, 160, labels[:4], "#1F5FBF"],
                "concept": ["f", 180, labels[:4], "#1F5FBF"]
            }
            
            if isinstance(diagram_type, list):
                diagram_spec = diagram_type
            else:
                diagram_spec = diagram_map.get(diagram_type, ["f", 180, labels[:4], "#1F5FBF"])
            
            action = {"win":"wb","clr":heading,"bd":[diagram_spec]}
        elif op == "tool":
            action = {"win":"xw","xw":step["tool"]}
        elif op == "question":
            question = step.get("question", heading)
            paired = step.get("_paired_answer")
            choices = [escape(r) for r in step.get("rows", [])]
            if paired:
                action = {"win": "lb", "card": {"k": "q", "open": True,
                          "t": escape(question), "r": answer_rows(paired)}, "show": 0}
            elif choices:
                action = {"win": "lb", "card": {"k": "q", "t": escape(question), "r": choices},
                          "show": "all", "pr": step.get("countdown", 4)}
            else:
                answer = str(step.get("answer") or "")
                action = {"win": "lb", "card": {"k": "q", "open": True,
                          "t": escape(question), "r": [escape(answer)] if answer else []}}
        elif op == "recall" or (not step.get("values") and scene.teaching_role == "knowledge_check"):
            question = step.get("question", heading)
            paired = step.get("_paired_answer")
            answer = str(step.get("answer") or "")
            if answer.startswith(question):
                answer = answer[len(question):].strip()
            rows = answer_rows(paired) if paired else ([escape(answer)] if answer else [])
            action = {"win": "lb", "card": {"k": "q", "open": True,
                      "t": escape(question), "r": rows}, "show": 0}
        elif op in {"open", "type", "edit"}:
            if op == "type":
                draft = step["text"]
            elif op == "edit":
                draft = draft.replace(step["old"], step["text"], 1)
            action = {"win": "vs", "code": {"f": filename, "l": draft.splitlines()}}
            # num_lines and animate_cursor not used anymore
        elif op == "save":
            saved = draft or step.get("initial", "")
            action = {"win": "vs", "key": "Ctrl+S"}
            # animate_save not used anymore
        elif op in {"reload", "inspect", "predict", "viewport"}:
            source = step.get("html", saved)
            if op == "viewport":
                markup = step.get("markup", "<main class='cards'><article>Field notes</article><article>In the studio</article></main>")
                source = ("<style>*{box-sizing:border-box}body{margin:0;font:20px system-ui;color:#19354a}"
                          "main{background:#cde8ef;border:3px solid #16758c}article{background:white;"
                          "padding:12px;border:1px solid #597380}h1{margin:0}" + step["css"] + "</style>" + markup)
            title = re.search(r"<title>(.*?)</title>", source, re.I | re.S)
            # The pack uses a sandboxed srcdoc iframe. Disable active lesson content.
            policy = """<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; form-action 'none'; base-uri 'none'">"""
            action = {"win": "br", "br": {"u": "file:///" + filename,
                      "ti": title.group(1) if title else filename, "live": 1,
                      "h": policy + source, "w": width}}
            if op == "viewport":
                width = step["width"]
                action["vw"] = [width]
                action["br"].update(u="file:///index.html", ti="Responsive preview")
                # animate_resize not used
            elif op == "predict":
                action["pr"] = step.get("countdown", 5)
                # cursor_to not used
            elif op == "inspect":
                pass  # highlight_element not used
        elif re.search(r"\bbox model\b", heading + " " + speech, re.I) and not re.search(
                r"\b(predict|task|quiz|check)\b", heading, re.I):
            action = {"win": "wb", "clr": heading,
                      "bd": [["bm", 195, 24, ["Margin", "Border", "Padding", "Content"]]]}
        else:
            # Default: show content on lesson board card
            values = step.get("values", [])
            if not values:
                # Fallback: use the speech text as content
                values = [speech] if speech else [heading]
            rows = [escape(v) for v in board_rows(values)]
            if not rows:
                # Emergency fallback: at least show the heading
                rows = [escape(heading)]
            
            action = {"win": "lb", "card": {
                "k": step.get("card_kind", role), "t": escape(heading), "r": rows}}
            # Reveal every authored row sequentially on this same card.
            action["show"] = "all"
        beat_actions = [dict(action, say=escape(speech))]
        paired_answer = step.get("_paired_answer")
        reveal_speech = (str(paired_answer.get("say") or "") if paired_answer
                         else str(step.get("answer") or ""))
        if paired_answer or (action.get("card", {}).get("open") and reveal_speech):
            beat_actions.append({"pr": 4, "w": 1})
            if reveal_speech:
                beat_actions.append({"show": "all", "say": escape(reveal_speech)})
        beat_index = len(beats)
        beats.append({"n": heading, "s": beat_actions})
        for source_index in render_step_sources[render_index]:
            capture_action_beats[source_index] = beat_index
    lesson = validate_lesson({"k": scene.teaching_role, "title": scene.title, "scenes": beats})
    last_content_beat = max(0, len(lesson["scenes"]) - 1)
    lesson["_capture_action_beats"] = [
        last_content_beat if beat_index is None else beat_index
        for beat_index in capture_action_beats
    ]
    
    # Debug: Check if hero beats survived validation
    hero_beats = [b for b in lesson["scenes"] if b.get("s") and len(b["s"]) > 0 and b["s"][0].get("hero")]
    if hero_beats:
        print(f"[pack_lesson] OK {len(hero_beats)} hero beat(s) survived validation")
    else:
        print(f"[pack_lesson] NO hero beats found after validation!")
    
    # Post-process beats, but skip intro beats (they have 'hero' field and don't need processing)
    step_beats = [b for b in beats if not (b.get("s") and len(b["s"]) > 0 and b["s"][0].get("hero"))]
    for step,beat in zip(render_steps,step_beats):
        action = beat["s"][0]
        fields = {"heading":"", "say":step["say"]}
        if step["op"] == "template":
            beat.update(tpl=step["template"],data=dict(step["fields"],**fields,title=beat["n"]))
        elif action.get("vw"):
            preview = action["br"]
            beat.update(tpl="live-browser",data=dict(fields, url=preview["u"],tab=preview["ti"],
                        html=preview["h"], widths=[str(preview["w"]),str(action["vw"][-1])]))
        elif action.get("code") and len(action["code"]["l"]) <= 24:
            beat.update(tpl="code",data=dict(fields,file=action["code"]["f"],
                        code="\n".join(action["code"]["l"]),marks=[]))
        if action.get("bd"):
            diagram = action["bd"][0]
            template = {"f":"flowchart","net":"request","bm":"box-model","bs":"box-sizing",
                        "bs_model":"browser-server","cas":"cascade","pt":"file-paths",
                        "dl":"dom-link","sl":"script-loading","lm":"landmarks","ct":"contrast",
                        "tk":"tokens","gt":"git-areas","fw":"flex-wrap"}.get(diagram[0])
            if template and not (
                    diagram[0] == "f" and isinstance(diagram[2], list)
                    and len(diagram[2]) < 4):
                from html import unescape
                if diagram[0] in ("bm", "net", "f"):
                    if diagram[0] == "bm":
                        labels = diagram[-1]
                    else:
                        labels = diagram[2]
                    # Only proceed when labels is actually a list of strings
                    if isinstance(labels, list) and all(isinstance(v, str) for v in labels):
                        fields["items"] = [unescape(v) for v in labels]
                        beat.update(tpl=template, data=dict(fields, title=beat["n"]))
                else:
                    beat.update(tpl=template, data=dict(fields, title=beat["n"]))
    # Mark generated template scenes so the browser runtime can distinguish
    # real lesson payloads from the Studio's intentionally populated examples.
    for beat in lesson.get("scenes", []):
        if beat.get("tpl"):
            beat["lesson"] = True
    return lesson


class PackCapture:
    def __init__(self, process):
        self.process = process

    def send(self, value):
        self.process.stdin.write(json.dumps(value).encode("ascii") + b"\n")
        self.process.stdin.flush()

    def frame(self, state):
        # The optional fifth flag tells capture to retain the outgoing design
        # across an in-scene template handoff. Four-field callers remain valid.
        if not isinstance(state, (list, tuple)) or len(state) not in (4, 5):
            raise RuntimeError(f"Invalid state for frame: {state!r} (expected [beat, elapsed, word, span, keep_visual?])")
        self.send(state)
        frame = self.process.stdout.readline()
        if not frame:
            stderr_output = self.process.stderr.read() if self.process.stderr else b""
            error_msg = stderr_output.decode('utf-8', errors='ignore')[:500] if stderr_output else "No error details"
            raise RuntimeError(f"Playwright closed during desktop capture. Error: {error_msg}")
        return b64decode(frame, validate=False)


@contextmanager
def pack_capture(scene, steps, words):
    """Single-scene capture – one Node/Chromium process per scene."""
    script = Path(__file__).with_name("pack_capture.cjs")
    with subprocess.Popen(["node", str(script)], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE) as process:
        capture = PackCapture(process)
        try:
            lesson_data = pack_lesson(scene, steps)
            print(f"Capturing {len(lesson_data.get('scenes', []))} scenes...")
            capture.send({"browser": str(_browser()), "url": _TEMPLATE.as_uri(),
                          "lesson": lesson_data, "words": words})
            yield capture
            capture.send("finish")
            scene.visual["rendered_beats"] = json.loads(process.stdout.readline())
        finally:
            process.stdin.close()
            try:
                process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


@contextmanager
def shared_capture_process(first_scene, first_steps, first_words):
    """Launch ONE Node/Chromium process to be shared across all scenes.

    Usage:
        with shared_capture_process(scene0, steps0, words0) as (proc, capture):
            # First scene already sent; yield capture to render it.
            # For subsequent scenes call pack_capture(scene, steps, words,
            # _process=proc) which sends just the lesson without relaunching.
    """
    script = Path(__file__).with_name("pack_capture.cjs")
    lesson_data = pack_lesson(first_scene, first_steps)
    process = subprocess.Popen(
        ["node", str(script)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    capture = PackCapture(process)
    try:
        capture.send({
            "browser": str(_browser()),
            "url":     _TEMPLATE.as_uri(),
            "lesson":  lesson_data,
            "words": [], "wordTracks": word_tracks, "beatTracks": beat_tracks,
        })
        yield process, capture
    finally:
        try:
            capture.send("close")
        except Exception:
            pass
        process.stdin.close()
        try:
            process.wait(timeout=15)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


# ── BATCH RENDERER ────────────────────────────────────────────────────────────
# Renders all scenes in one Node/Chromium process instead of one per scene.
# This reduces startup overhead from O(N_scenes) to O(1).

class BatchCapture:
    """Wraps the pack_capture.cjs process for multi-scene use."""

    def __init__(self, process):
        self._proc = process
        self._frame_cache = {}   # beat_index -> last frame bytes

    def send(self, value):
        self._proc.stdin.write(json.dumps(value).encode("ascii") + b"\n")
        self._proc.stdin.flush()

    def frame(self, state):
        self.send(state)
        line = self._proc.stdout.readline()
        if not line:
            err = self._proc.stderr.read().decode("utf-8", errors="ignore")[:400]
            raise RuntimeError(f"pack_capture.cjs closed: {err}")
        return b64decode(line.strip(), validate=False)

    def finish(self):
        self.send("finish")
        evidence_line = self._proc.stdout.readline()
        return json.loads(evidence_line) if evidence_line else []


@contextmanager
def batch_pack_capture(scenes_steps_words: list):
    """Single Node process that renders every scene.

    Args:
        scenes_steps_words: list of (scene, steps, caption_words) tuples

    Yields:
        (BatchCapture, batch_lesson_dict) where batch_lesson contains all
        scenes as beats, indexed 0..N-1.
    """
    script = Path(__file__).with_name("pack_capture.cjs")

    # Build a single lesson JSON with one beat per scene
    all_beats = []
    word_tracks = []
    beat_tracks = []
    for scene, steps, caption_words in scenes_steps_words:
        lesson = pack_lesson(scene, steps, with_intro=True)
        # pack_lesson returns {k, title, scenes:[{n, s:[...]}]}
        # Flatten: each scene's beats become top-level beats
        track = len(word_tracks)
        word_tracks.append([w["word"] if isinstance(w, dict) else w for w in caption_words])
        for beat in lesson.get("scenes", []):
            all_beats.append(beat)
            beat_tracks.append(track)

    batch_lesson = {
        "k":      "BATCH",
        "title":  "Batch lesson render",
        "scenes": all_beats,
    }
    if scenes_steps_words:
        first_visual = getattr(scenes_steps_words[0][0], "visual", {}) or {}
        batch_lesson.update({
            "theme": str(first_visual.get("theme") or "auto"),
            "teaching_format": str(first_visual.get("teaching_format") or "animated_explainer"),
            "visual_detail": str(first_visual.get("visual_detail") or "detailed"),
        })

    with subprocess.Popen(
        ["node", str(script)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    ) as process:
        capture = BatchCapture(process)
        try:
            capture.send({
                "browser": str(_browser()),
                "url":     _TEMPLATE.as_uri(),
                "lesson":  batch_lesson,
                "words": [], "wordTracks": word_tracks, "beatTracks": beat_tracks,
            })
            yield capture, batch_lesson
            capture.finish()
        finally:
            process.stdin.close()
            try:
                process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
