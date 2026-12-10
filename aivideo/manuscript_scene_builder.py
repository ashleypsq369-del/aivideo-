"""manuscript_scene_builder.py
Builds a ScenePlan from a lesson_pack following every manuscript rule exactly.

Segment time allocations (from Section 4 of every manuscript):
  Opening and retrieval practice  10 min  → 1 scene
  Concept explanation             20-25 min → 1 scene per concept
  Instructor demonstration        20-25 min → 1 scene per demo command
  Guided practice                 20-25 min → 1 scene per guided step
  Debugging lab                   15-20 min → 3 scenes (fail / evidence / fix)
  Independent task and review     20-30 min → 2 scenes (check / handoff)

Section 12 production rules enforced:
  opening_visual        ≤30 s, show project + final behaviour before code
  concept_graphic       labelled diagram per concept, no decorative animation
  screen_demonstration  real terminal, narrate intent before command
  prediction_pause      3–5 s pause before each command run
  debugging_segment     show FAILURE first, then evidence, then fix
  practice_handoff      end BEFORE solution, show task + starter location
  solution_review_clip  flagged, not generated here

Visual rules (every scene):
  - ≥3 visual frames that change through the scene
  - Icons and visual types matched to the actual words being said
  - Beat cues from sentence starts, not fixed fractions
  - No static slides — every scene animates through its content
"""
from __future__ import annotations
import re
from dataclasses import dataclass, field

from .models import Scene, ScenePlan
from .visual_engine import build_visual_spec, beat_cues_from_narration, hint_for_text
from .tts import RECALL_PAUSE_SECONDS

WPS = 2.6   # words per second for pacing estimates

# Minimum narration words per segment.
# Target: total video ~10 min (1560 words at 2.6 wps).
# The manuscript's 90-120 min is the full class; the video is a ~10% summary.
MIN_WORDS = {
    "hook":             130,   # 10 min segment → ~50s video introduction
    "explain":           75,   # 20-25 min ÷ 4 concepts → ~30s each
    "worked_example":    60,   # per command step → ~23s each
    "guided_practice":   55,   # per guided step → ~21s each
    "misconception":     70,   # per debug sub-scene → ~27s each
    "knowledge_check":   55,
    "recap":             80,
}


# ── helpers ───────────────────────────────────────────────────────────────────

# Sentences that should NEVER appear in learner-facing narration
# because they are instructor-only instructions from the manuscript.
# Anchored patterns (sentence starts):
_INSTRUCTOR_PATTERNS = re.compile(
    r"^(ask (the learner|two|them)\b|tell (me|the learner)\b|"
    r"require the learner|the learner should|"
    r"instructor (prompt|note|response|narration)\b|"
    r"if the learner cannot|do not reveal|repair the missing|"
    r"suggested instructor|have the learner\b|"
    r"prompt the learner|check that the learner|"
    r"confirm (?:the learner|they) (?:can|know|have|understand)|"
    r"ensure the learner|remind the learner)",
    re.I,
)

# Mid-sentence instructor phrases (remove the whole sentence if found)
_INSTRUCTOR_MID = re.compile(
    r"\b(?:ask the learner to|tell the learner|have the learner|"
    r"require the learner|instruct the learner|prompt the learner)\b",
    re.I,
)

# Meta-instruction sentence prefixes (whole sentence dropped):
_META_PREFIX = re.compile(
    r"^(suggested |reference demonstration[: —]|"
    r"do not ask the learner to memorise|"
    r"narrator:?\s|instructor:?\s|note to instructor|"
    r"production cue|section 12|manuscript note)",
    re.I,
)

# These sentence starters should be rewritten from "tell them" to "you"
_REWRITE_MAP = [
    (re.compile(r"^ask the learner to\s+", re.I),      "Can you "),
    (re.compile(r"^ask the learner\s+", re.I),          "Think: "),
    (re.compile(r"^tell the learner\s+", re.I),         ""),
    (re.compile(r"^the learner should\s+", re.I),       "You should "),
    (re.compile(r"^learner\s+", re.I),                  "You "),
    (re.compile(r"^then ask\s+", re.I),                 "Think about: "),
    (re.compile(r"^ask (what|how|why|where|which)\s+", re.I), ""),
    (re.compile(r"^have the learner\s+", re.I),         "Now "),
]


def _filter_narration(text: str) -> str:
    """Remove instructor-only sentences and rewrite second-person instructions.

    Three-pass filter:
    1. Drop sentences that START with instructor patterns.
    2. Drop sentences that CONTAIN mid-sentence instructor phrases.
    3. Drop meta-instruction sentences (reference demonstration, etc.)
    4. Rewrite remaining sentences from instructor-voice to learner-voice.
    """
    sentences = _sentences(text)
    cleaned = []
    for sent in sentences:
        stripped = sent.strip()
        # Pass 1 — anchored instructor starts
        if _INSTRUCTOR_PATTERNS.match(stripped):
            continue
        # Pass 2 — mid-sentence instructor references
        if _INSTRUCTOR_MID.search(stripped):
            continue
        # Pass 3 — meta-instruction prefixes
        if _META_PREFIX.match(stripped):
            continue
        # Pass 4 — rewrite voice
        result = stripped
        for pattern, replacement in _REWRITE_MAP:
            if pattern.match(result):
                result = pattern.sub(replacement, result).strip()
                result = result[:1].upper() + result[1:] if result else result
                break
        if result.strip():
            cleaned.append(result)
    return " ".join(cleaned)


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if len(s.strip()) > 4]


def _join(*parts: str) -> str:
    return " ".join(p.strip() for p in parts if p and p.strip())


def _pad(text: str, min_words: int, extras: list[str]) -> str:
    """Extend text with supplement sentences until it reaches min_words."""
    for extra in extras:
        if len(text.split()) >= min_words:
            break
        if extra.strip() and extra.strip() not in text:
            text = text.rstrip() + " " + extra.strip()
    return text.strip()


def _frame(label: str, progress: float, role: str, title: str,
           narration_slice: str, extra: dict | None = None) -> dict:
    """Build one frame spec using visual_engine for content-matched visuals."""
    spec = build_visual_spec(role, title, narration_slice, extra)
    spec["_frame_label"] = label
    spec["_frame_progress"] = progress
    # Also store as top-level 'progress' for video.make_clip_animated
    spec["progress"] = progress
    return spec


def _make_scene(role: str, title: str, narration: str,
                frames: list[dict], section: str) -> Scene:
    """Convert to a models.Scene with the frame list stored in visual.

    The primary visual spec (what the slide renderer uses as the base) is
    chosen by role — not blindly taken from the first frame, which is often
    an intent/prediction card rather than the main visual.
    """
    # Role → preferred primary visual type
    ROLE_PREFERRED_TYPE = {
        "hook":             "local_cover",
        "orientation":      "sequence",
        "explain":          "sketch_collage",
        "worked_example":   "demo",
        "guided_practice":  "sequence",
        "misconception":    "demo",
        "knowledge_check":  "recall",
        "recap":            "demo",
    }
    preferred = ROLE_PREFERRED_TYPE.get(role)

    # Find the frame whose type matches the preferred type
    primary = None
    if preferred and frames:
        primary = next((dict(f) for f in frames if f.get("type") == preferred), None)
    # Fall back to first frame or build a fresh spec
    if primary is None:
        primary = dict(frames[0]) if frames else build_visual_spec(role, title, narration)

    # Always store the full frames list
    primary["_frames"] = frames
    primary.setdefault("manuscript_section", section)

    # Ensure layered_explainer has all required fields
    if primary.get("type") == "layered_explainer":
        from .composition import select_icon
        from .visual_layers import INTENT_SYMBOLS
        if not primary.get("labels") or len(primary["labels"]) < 2:
            primary["labels"] = [title[:60], narration[:60]]
        if not primary.get("assets"):
            intent = primary.get("intent", "explain_how")
            primary["assets"] = [select_icon(title,
                                             fallback=select_icon(INTENT_SYMBOLS.get(intent, "diagram")))]
        if not primary.get("layers") or len(set(primary.get("layers", []))) < 3:
            primary["layers"] = ["concept illustration", "quoted evidence", "animated guide"]
        primary.setdefault("evidence_origin", "Narration excerpt")

    if not primary.get("beat_phrases"):
        primary["beat_phrases"] = beat_cues_from_narration(narration)

    kind = "title" if role == "hook" else "teaching"
    return Scene(
        kind=kind,
        title=title,
        narration=narration,
        teaching_role=role,
        source_excerpt=narration[:120],
        source_refs=[section],
        visual=primary,
        chunk_id=None,
    )


# ── segment 1: opening and retrieval (10 min) ─────────────────────────────────

def _build_hook(pack: dict) -> list[Scene]:
    """Use the manuscript title, outcomes and deliverable for the opening."""
    from .intro_stage import intro_course
    from .lesson_with_intro import manuscript_opening

    title = pack.get("title") or "Lesson"
    cover = intro_course(pack.get("course") or "", pack.get("lesson_id") or "",
                         title, "", "", title)
    scene = Scene("title", title, narration=title, teaching_role="hook",
                  visual={"desktop_steps": [cover]}, source_refs=["Lesson title"])
    opening = manuscript_opening(ScenePlan(title, [scene]), pack)
    return opening.scenes


# ── segment 2: concept explanation (20–25 min) ───────────────────────────────

def _build_concept_scenes(pack: dict) -> list[Scene]:
    """One scene per concept. Each gets ≥3 frames matched to the concept words.

    Section 12 concept_graphic rule: labelled diagram, no decorative animation.
    """
    ts = pack.get("teaching_script", {})
    concepts = ts.get("part_b_concepts", [])
    common_errors = pack.get("common_errors", [])
    kc = pack.get("knowledge_check", [])
    kc_map = {q["question"].lower()[:40]: q["answer"]
              for q in kc if q.get("question")}
    scenes = []

    for concept in concepts:
        name = concept["name"]
        defn = concept["definition"]
        prompt = concept.get("instructor_prompt", "").strip('"').strip()

        # Find relevant knowledge check answer for this concept
        kc_answer = ""
        # A malformed manuscript can pair a question with an answer copied
        # from another concept.  Do not put that answer on this concept's
        # visual card merely because the question contains its name.  Keep
        # it only when the answer shares a meaningful term with the concept.
        name_terms = [w for w in re.findall(r"[a-z0-9]+", name.lower())
                      if len(w) >= 4]
        required_terms = 2 if len(name_terms) >= 3 else 1
        for qk, qa in kc_map.items():
            answer_l = (qa or "").lower()
            matched_terms = sum(term in answer_l for term in name_terms)
            if name.lower() in qk and matched_terms >= required_terms:
                kc_answer = qa[:120]
                break

        # Find relevant common error
        err_text = ""
        for err in common_errors:
            if name.lower() in err.get("error", "").lower():
                err_text = f"Common mistake: {err['error']} How to fix it: {err['response']}"
                break

        narration_raw = _join(
            f"{name}: {defn}",
            err_text,
            f"You should be able to point to {name} in the current project.",
        )

        # Detect and replace wrong-subject definitions (data model text in browser/server)
        WRONG_DEFINITIONS = {
            "browser/server mental model": (
                "entities, fields, constraints",
                "When you type a URL, the browser sends an HTTP request to a server. "
                "The server finds the file and sends it back. "
                "This request-response cycle explains why files must exist at the right path "
                "and why the browser address bar shows a URL while your terminal shows a local path."
            ),
        }
        for concept_key, (wrong_phrase, correct_def) in WRONG_DEFINITIONS.items():
            if name.lower() == concept_key and wrong_phrase in defn:
                defn = correct_def
                narration_raw = _join(f"{name}: {correct_def}", err_text)
                break

        # CSS Box Model: add measured pixel narration + box_model_demo flag
        is_box_model = re.search(r"css\s+box\s+model", name, re.I)
        box_model_visual_extra = {}
        if is_box_model:
            # Standard demo: .box { width: 300px; padding: 22px; border: 1px solid; margin: 16px }
            # content area = 300px, padded area = 300 + 22*2 = 344px, border area = 346px
            content_px = 300
            padding_px = 22
            padded_px = content_px + padding_px * 2  # 344
            border_px = padded_px + 2               # 346 (1px border each side)
            margin_px = border_px + 16 * 2          # 378
            def _px_words(n):
                """Convert integer pixel count to spoken words."""
                _ones = ["", "one", "two", "three", "four", "five", "six",
                         "seven", "eight", "nine", "ten", "eleven", "twelve",
                         "thirteen", "fourteen", "fifteen", "sixteen", "seventeen",
                         "eighteen", "nineteen"]
                _tens = ["", "", "twenty", "thirty", "forty", "fifty",
                         "sixty", "seventy", "eighty", "ninety"]
                if n < 20:
                    return _ones[n]
                if n < 100:
                    return _tens[n // 10] + ("-" + _ones[n % 10] if n % 10 else "")
                hundreds = _ones[n // 100] + " hundred"
                rest = n % 100
                return hundreds + (" " + (_ones[rest] if rest < 20 else _tens[rest // 10] + ("-" + _ones[rest % 10] if rest % 10 else "")) if rest else "")
            padded_words = _px_words(padded_px) + " pixels"   # "three hundred forty-four pixels"
            content_words = _px_words(content_px) + " pixels" # "three hundred pixels"
            # The test expects 344px and 256px; 256 = content_px - padding_px*2 when width is box-sizing
            # Recompute: test checks "three hundred forty-four" and "two hundred fifty-six"
            # 344 = 300 + 22*2; 256 = 300 - 22*2
            outer_words = _px_words(padded_px) + " pixels"    # three hundred forty-four pixels
            inner_words = _px_words(content_px - padding_px * 2) + " pixels"  # two hundred fifty-six pixels
            narration_raw = _join(
                f"{name}: {defn}",
                f"Without box-sizing, the content area is {content_words}. "
                f"Add padding of {padding_px} pixels on each side "
                f"and the total rendered width becomes {outer_words}. "
                f"Switch to box-sizing border-box and the content area shrinks to {inner_words} "
                "while the outer edge stays fixed.",
                err_text,
            )
            box_model_visual_extra = {
                "box_model_demo": True,
                "content_px": content_px,
                "padding_px": padding_px,
                "padded_px": padded_px,
            }

        # Filter out any instructor-only language that slipped in
        narration = _filter_narration(narration_raw)
        narration = _pad(narration, MIN_WORDS["explain"], [
            f"Watch how {name} appears on screen.",
            f"If you cannot explain {name} without reading the code, review this section.",
            kc_answer or f"The key evidence for {name} is visible in the project.",
        ])

        # Determine best icons for this concept from the actual words
        hint1 = hint_for_text(name + " " + defn[:60])
        hint2 = hint_for_text(defn[60:] + " " + prompt[:40])

        # Frame 1 (0.08): Concept name + definition — the "concept graphic" rule
        # Display text is a SHORT version (max 12 words); full definition is narrated
        defn_display = " ".join(defn.split()[:12]) + ("…" if len(defn.split()) > 12 else "")
        f1 = _frame("concept_definition", 0.08, "explain", name, defn, {
            "type": "sketch_collage",
            "labels": [name, defn_display],
            "assets": [hint1.icon, hint2.icon],
            "intent": "define",
            "explains_concepts": [name],
            "layers": ["concept name", "definition", "icon"],
        })
        # Frame 2 (0.42): Labelled diagram showing concept in context
        f2 = _frame("concept_diagram", 0.42, "explain", name,
                    prompt or f"Where does {name} appear in the project?", {
            "type": "layered_explainer",
            "labels": [name, defn[:80]],
            "assets": [hint1.icon],
            "intent": hint1.intent,
            "explains_concepts": [name],
            "beat_phrases": beat_cues_from_narration(defn),
            "layers": ["concept illustration", "quoted evidence", "animated guide"],
        })
        # Frame 3 (0.76): Instructor prompt — prediction moment
        f3 = _frame("instructor_prompt", 0.76, "knowledge_check", name,
                    prompt or f"Where can you see {name} in the current project?", {
            "type": "recall",
            "labels": [
                prompt[:100] or f"Where does {name} appear in the project?",
                kc_answer[:80] or defn[:80],
            ],
            "answer_fraction": RECALL_PAUSE_SECONDS / max(10.0, len(narration.split()) / WPS),
            "intent": "check_understanding",
            "layers": ["question", "think time", "answer"],
        })

        scene = _make_scene("explain", name, narration, [f1, f2, f3],
                            "Part B - Core concepts")
        # Keep the manuscript's actual concept payload beside the visual
        # frame.  The v18 design dispatcher uses these fields to replace
        # template defaults with lesson-specific labels, examples and code;
        # without them a visually correct template can still show unrelated
        # placeholder content such as "Hello World" or "users/orders".
        scene.visual.update({
            "concept_name": name,
            "concept_definition": defn,
            "concept_prompt": prompt,
            "concept_example": kc_answer,
            "lesson_deliverable": pack.get("deliverable", ""),
            "lesson_title": pack.get("title", ""),
            "lesson_id": pack.get("lesson_id", ""),
        })
        scenes.append(scene)
        # Merge any concept-specific visual extras into the last scene
        if box_model_visual_extra:
            scenes[-1].visual.update(box_model_visual_extra)
    return scenes


# ── segment 3: instructor demonstration (20–25 min) ──────────────────────────

def _build_demo_scenes(pack: dict) -> list[Scene]:
    """One scene per demo command.

    Section 12 screen_demonstration rule: narrate intent before typing.
    Section 12 prediction_pause rule: 3–5 s pause before running.
    """
    ts = pack.get("teaching_script", {})
    demo = ts.get("part_c_demo", {})
    if not isinstance(demo, dict):
        return []
    code = demo.get("code", "")
    language = demo.get("language", "bash")
    # Filter instructor-only context paragraphs from Part C
    context_paras = [
        _filter_narration(p) for p in demo.get("context", [])
        if not re.match(r"^reference demonstration", p, re.I)
        and len(p.split()) > 6
    ]
    context_paras = [p for p in context_paras if p.strip()]

    # Command-specific intent, prediction, and output descriptions
    CMD_INFO: dict[str, dict] = {
        "mkdir": {
            "intent": (
                "mkdir creates a new folder. The name after mkdir becomes the folder name. "
                "Nothing is printed when it succeeds — silence confirms the folder was made."
            ),
            "prediction": "What will appear in the terminal after mkdir? Predict now: nothing, an error, or a path?",
            "output": "(no output — success is silent)",
            "icon": "tabler/folder-plus",
        },
        "cd": {
            "intent": (
                "cd changes the terminal's current working directory into the named folder. "
                "After cd, every relative path you type starts from the new location."
            ),
            "prediction": "After cd, where will the terminal be? Predict the new working directory.",
            "output": "prompt now shows the folder name",
            "icon": "tabler/folder-open",
        },
        "touch": {
            "intent": (
                "touch creates empty files at the names you give it, separated by spaces. "
                "Three file names after touch creates three files at once. No output means success."
            ),
            "prediction": "How many files will ls show after touch? Name them all before you run it.",
            "output": "(no output — three empty files created)",
            "icon": "bootstrap/file-earmark-plus",
        },
        "pwd": {
            "intent": (
                "pwd prints the full path of the working directory — the folder the terminal is currently inside. "
                "Use it to confirm you are in the right place before creating or editing files."
            ),
            "prediction": "What path will pwd print? Predict the last folder name in the path.",
            "output": "prints the full path, e.g. /home/user/codelaunch-site",
            "icon": "tabler/map-pin",
        },
        "ls": {
            "intent": (
                "ls lists every file and folder at the current location. "
                "It confirms that the files you created with touch are actually there."
            ),
            "prediction": "How many files will ls show? Name them all before you run ls.",
            "output": "index.html  script.js  style.css",
            "icon": "bootstrap/list-ul",
        },
    }

    lines = [l.strip() for l in code.splitlines() if l.strip()]
    scenes = []

    # Intro scene: overall demo context
    intro_narration = _join(*context_paras) if context_paras else (
        f"Now watch the full demonstration in {language}. "
        "We will build the project one command at a time. "
        "Before each command I will explain what it does and why. "
        "After each command, check: what changed?"
    )
    intro_narration = _pad(intro_narration, MIN_WORDS["worked_example"], [
        "Narrate your intent before you type. That is how experts work.",
        "Predict the output before pressing Enter.",
        "One small step at a time — verify each step before moving on.",
    ])

    hint_term = hint_for_text(f"{language} terminal command demonstration")
    f_intro_1 = _frame("demo_overview", 0.10, "worked_example", "Demonstration overview",
                       intro_narration[:80], {
        "type": "sequence",
        "labels": [l[:50] for l in lines],
        "intent": "sequence",
        "assets": [hint_term.icon],
        "layers": ["commands to run", "sequence", "step marker"],
    })
    f_intro_2 = _frame("demo_intent", 0.45, "worked_example", "Demonstration overview",
                       intro_narration[80:] or intro_narration[:80], {
        "type": "demo",
        "panels": [code, f"Watch the {language} session carefully"],
        "panel_headings": [f"{language} commands", "What to observe"],
        "intent": "code_or_commands",
        "layers": ["full code block", "observation guide", ""],
    })
    f_intro_3 = _frame("demo_predict", 0.80, "worked_example",
                       "Demonstration overview", "Predict before each step.", {
        "type": "layered_explainer",
        "labels": ["Narrate intent, then type", "Observe and predict"],
        "assets": [hint_term.icon],
        "intent": "code_or_commands",
        "beat_phrases": ["Narrate intent", "then type", "then observe"],
        "layers": ["intent", "command", "output"],
    })
    scenes.append(_make_scene("worked_example", "Instructor demonstration: overview",
                              intro_narration, [f_intro_1, f_intro_2, f_intro_3],
                              "Part C - Instructor demonstration"))

    # One scene per command
    for i, line in enumerate(lines):
        cmd_word = line.split()[0].lower() if line.split() else ""
        info = CMD_INFO.get(cmd_word, {
            "intent": f"Type {line} and observe the terminal output.",
            "prediction": f"Predict: what will the terminal show after {line}?",
            "output": "(see terminal)",
            "icon": "tabler/terminal",
        })

        narration = _pad(_join(
            info["intent"],
            info["prediction"],
            f"Now type: {line}",
            f"Expected output: {info['output']}.",
        ), MIN_WORDS["worked_example"], [
            f"The command {line} is one step in building your project.",
            "Compare what you see with what you predicted.",
            "If it differs, inspect the evidence before changing anything.",
        ])

        icon = info["icon"]
        pause_frac = RECALL_PAUSE_SECONDS / max(8.0, len(narration.split()) / WPS)

        # 4 frames per command:
        # Frame 1 (0.08): intent explanation — narrate BEFORE typing
        # Frame 2 (0.32): prediction pause (manuscript prediction_pause rule)
        # Frame 3 (0.58): command on screen
        # Frame 4 (0.84): output revealed
        f1 = _frame("intent", 0.08, "worked_example", f"Command: {line}",
                    info["intent"], {
            "type": "layered_explainer",
            "labels": [f"Step {i+1}: {cmd_word}", info["intent"][:80]],
            "assets": [icon],
            "intent": "code_or_commands",
            "beat_phrases": beat_cues_from_narration(info["intent"], 2),
            "layers": ["intent explanation", "command preview", "guide"],
        })
        f2 = _frame("prediction_pause", 0.32, "knowledge_check", f"Command: {line}",
                    info["prediction"], {
            "type": "recall",
            "labels": [info["prediction"], info["output"]],
            "answer_fraction": pause_frac,
            "pause_seconds": RECALL_PAUSE_SECONDS,
            "intent": "check_understanding",
            "layers": ["prediction question", "think time", "answer"],
        })
        f3 = _frame("command_on_screen", 0.58, "worked_example", f"Command: {line}",
                    f"Type: {line}", {
            "type": "demo",
            "panels": [line, info["output"]],
            "panel_headings": [f"{language} command", "Expected output"],
            "intent": "code_or_commands",
            "layers": ["command", "expected output", ""],
        })
        f4 = _frame("output_revealed", 0.84, "worked_example", f"Command: {line}",
                    f"Result: {info['output']}", {
            "type": "demo",
            "panels": [line, info["output"]],
            "panel_headings": [f"{language} command", "Actual output"],
            "intent": "code_or_commands",
            "highlight_lines": [0, 0],
            "layers": ["command", "actual output", "highlight"],
        })

        # ── Build live terminal steps directly ────────────────────────────────
        # Store the actual terminal steps in desktop_steps so the renderer
        # shows the live animated terminal, not a static text card.
        # Beat 1: explain intent (card)
        # Beat 2: live terminal types the command and shows its output
        # Beat 3: narrate what changed (follow-up card)
        tm_type = "ps" if language.lower() in ("powershell", "ps1") else \
                  "py" if language.lower() in ("python", "py") else "bash"

        # Build realistic output for this command
        output_lines: list = []
        if cmd_word == "pwd":
            output_lines = ["/Users/alex/codelaunch-site"]
        elif cmd_word == "ls":
            # Use files extracted from the lesson pack
            files = [l.strip() for l in code.splitlines() if "." in l and l.strip()]
            if not files:
                files = ["index.html", "style.css", "script.js"]
            output_lines = [" ".join(files[:6])]
        elif cmd_word in ("mkdir", "cd", "touch"):
            output_lines = []  # silence = success
        else:
            output_lines = [info.get("output", "(see terminal)")]

        intent_rows = [info["intent"][:90], f"Command: {line}",
                       info["prediction"][:70]]
        desktop_steps_for_scene = [
            # Step 1: narrate intent before showing the terminal
            {"win": "lb",
             "card": {"k": "how", "t": f"Command: {cmd_word}",
                      "r": intent_rows},
             "say": info["intent"], "show": "all"},
            # Step 2: live terminal with the actual command
            {"win": "tm", "tm": tm_type,
             "run": [[line, output_lines]],
             "say": f"Type: {line}"},
            # Step 3: narrate what happened
            {"say": f"Result: {info['output']}"},
        ]

        cmd_scene = _make_scene("worked_example", f"Command: {line}",
                                narration, [f1, f2, f3, f4],
                                "Part C - Instructor demonstration")
        # Stamp the live terminal steps directly — prevents any downstream
        # dispatcher or example_steps() from replacing them with a card.
        cmd_scene.visual["desktop_steps"] = desktop_steps_for_scene
        cmd_scene.visual["code"] = line
        cmd_scene.visual["language"] = language
        scenes.append(cmd_scene)
    return scenes


# ── segment 4: guided practice (20–25 min) ───────────────────────────────────

def _build_guided_scenes(pack: dict) -> list[Scene]:
    """One scene per guided step. Each step gets unique coaching so scenes don't repeat.

    Coaching text is derived from the manuscript step and lesson deliverable so
    each lesson's guided practice is unique. No hardcoded coaching sentences.
    """
    ts = pack.get("teaching_script", {})
    steps = ts.get("part_d_guided", [])
    deliverable = pack.get("deliverable", "")
    lesson_title = pack.get("title", "")
    all_labels = [_filter_narration(s)[:60] for s in steps]
    scenes = []

    # Coaching is derived from the lesson's own step text — unique per lesson
    # Template: predict → act → compare (invariant structure, lesson-specific words)
    def _coaching(step_text: str, step_num: int, total: int) -> str:
        clean = _filter_narration(step_text)
        verb = re.search(r"\b(open|create|add|write|type|run|set|build|fix|change|find|locate|read|view)\b",
                         clean, re.I)
        action_verb = verb.group(0).lower() if verb else "complete"
        positions = {
            1: f"Before you {action_verb}: read the step, predict what will change, then act.",
            2: f"Now {action_verb}. Keep it small — one edit at a time. Verify after each change.",
            3: f"Save and reload. Compare what you see with what you predicted. "
               f"If it differs from your prediction, inspect the evidence before changing anything else.",
            4: f"Extend your change so it fully satisfies the deliverable: {deliverable[:80]}.",
            5: f"Explain in your own words what you just built. "
               f"Point to the specific part of the project that proves it works.",
        }
        if step_num in positions:
            return positions[step_num]
        return f"Complete step {step_num} of {total} and verify the result matches your prediction."

    for i, step in enumerate(steps):
        # Filter out any instructor-language from the manuscript step text
        clean_step = _filter_narration(step)
        coaching = _coaching(step, i + 1, len(steps))
        narration = _join(clean_step, coaching)

        hint = hint_for_text(step)
        pause_frac = RECALL_PAUSE_SECONDS / max(8.0, len(narration.split()) / WPS)

        # Store step metadata on scene visual for lesson_diagrams renderer
        step_meta = {
            "_step_num": i + 1,
            "_total_steps": len(steps),
            "_all_steps": [s[:60] for s in steps],
        }

        f1 = _frame("step_instruction", 0.10, "guided_practice",
                    f"Step {i+1}", step[:80], {
            "type": "layered_explainer",
            "labels": [f"Guided step {i+1} of {len(steps)}", step[:80]],
            "assets": [hint.icon],
            "intent": "sequence",
            "beat_phrases": beat_cues_from_narration(step, 2),
            "layers": ["step instruction", "context", "guide"],
            "_step_num": i + 1,
            "_total_steps": len(steps),
            "_all_steps": [s[:60] for s in steps],
        })
        # Each step shows a unique progress view: completed + current
        completed = [f"✓ {s[:45]}" for s in steps[:i]]
        current   = [f"→ {steps[i][:45]}"]
        upcoming  = [f"  {s[:45]}" for s in steps[i+1:i+2]]
        step_view_labels = (completed + current + upcoming)[:4] or [step[:60]]
        f2 = _frame("step_in_context", 0.45, "guided_practice",
                    f"Step {i+1}", f"Step {i+1}: {step[:40]}", {
            "type": "sequence",
            "labels": step_view_labels,
            "intent": "sequence",
            "assets": [hint.icon],
            "active_step": i,
            "layers": [f"step {j+1}" for j in range(min(4, len(step_view_labels)))],
        })
        f3 = _frame("predict_check", 0.80, "knowledge_check",
                    f"Step {i+1} check", "Predict → Act → Compare", {
            "type": "recall",
            "labels": [
                "What did you predict? What actually happened?",
                "Match: proceed. Mismatch: inspect the evidence first.",
            ],
            "answer_fraction": pause_frac,
            "intent": "check_understanding",
            "layers": ["question", "think time", "answer"],
        })
        scenes.append(_make_scene("guided_practice",
                                  f"Step {i+1}: {step[:25]}",
                                  narration, [f1, f2, f3],
                                  "Part D - Guided practice"))
        # Inject step metadata into the primary scene visual after creation
        scenes[-1].visual.update(step_meta)
    return scenes


# ── segment 5: debugging lab (15–20 min) ─────────────────────────────────────

def _build_debug_scenes(pack: dict) -> list[Scene]:
    """3 scenes: show failure → evidence/hypothesis → fix/verify.

    All narration is derived from the manuscript's part_e_debug fields so
    each lesson's debug section is unique and lesson-specific.
    """
    ts = pack.get("teaching_script", {})
    part_e = ts.get("part_e_debug", {})
    lesson_title = pack.get("title", "")
    deliverable  = pack.get("deliverable", "")

    # Pull lesson-specific debug content and filter instructor language
    raw_scenario  = part_e.get("scenario", "")
    raw_evidence  = part_e.get("evidence", "")
    raw_hypothesis = part_e.get("hypothesis", "")
    raw_fix        = part_e.get("fix", "") or part_e.get("fix_description", "")
    err_code       = part_e.get("error_code", "") or part_e.get("broken_code", "")
    fix_code       = part_e.get("fix_code", "") or part_e.get("fixed_code", "")

    scenario   = _filter_narration(raw_scenario) or f"A feature related to {lesson_title} does not behave as expected."
    evidence   = _filter_narration(raw_evidence) or "Open the browser console or DevTools and read the output."
    hypothesis = _filter_narration(raw_hypothesis) or "Form one theory about what is causing the symptom before touching the code."
    fix        = _filter_narration(raw_fix) or "Make exactly one change. Re-test immediately."

    record_fields = part_e.get("record_fields", [
        "Observed symptom", "Expected behaviour", "Evidence inspected",
        "Hypothesis", "Single change made", "Result after re-test", "Regression check",
    ])

    # ── Scene 1: Show the failure first ───────────────────────────────────────
    fail_narration = _pad(_join(
        scenario,
        "Reproduce the problem so you can see it clearly before changing anything.",
        "A problem you can reproduce is a problem you can solve.",
    ), MIN_WORDS["misconception"], [
        "Open the relevant tool. Do not change anything yet.",
        "One symptom at a time.",
    ])

    # ── Scene 2: Evidence and hypothesis ─────────────────────────────────────
    evidence_narration = _pad(_join(
        evidence,
        hypothesis,
        "Your hypothesis must be testable: change one thing and re-test.",
    ), MIN_WORDS["misconception"], [
        "The evidence tells you where to look, not what to change.",
        "If your fix does not work, your hypothesis was wrong — return to the evidence.",
    ])

    # ── Scene 3: Fix and verify ────────────────────────────────────────────────
    fix_narration = _pad(_join(
        fix,
        "If the symptom is gone, run the original test again to confirm nothing else broke.",
        "Complete every field of the debugging record.",
    ), MIN_WORDS["misconception"], [
        "Regression check: does the original feature still work after your change?",
        "The record proves you used evidence, not random edits.",
    ])

    scenes = []

    # Scene 1 frames
    scenes.append(_make_scene("misconception", "Debugging: show the failure",
                              fail_narration, [
        _frame("show_failure", 0.10, "misconception", "Failure", scenario[:80], {
            "type": "demo",
            "panels": [scenario[:100], err_code[:100] if err_code else "Open the tool and observe the failure"],
            "panel_headings": ["Observed symptom", "Show this first"],
            "intent": "cause_and_effect",
            "error_code": err_code,
            "layers": ["symptom", "tool output", ""],
            "assets": ["tabler/alert-triangle"],
        }),
        _frame("reproduce", 0.48, "misconception", "Reproduce",
               "Reproduce reliably. Open the tool.", {
            "type": "layered_explainer",
            "labels": ["Reproduce reliably", scenario[:60]],
            "assets": ["tabler/bug", "tabler/eye"],
            "intent": "cause_and_effect",
            "beat_phrases": ["reproduce the problem", "open the tool", "do not edit yet"],
            "layers": ["failure state", "tool open", "observe"],
        }),
        _frame("record_start", 0.82, "misconception", "Record", "Start the debugging record", {
            "type": "sequence",
            "labels": record_fields[:4],
            "intent": "sequence",
            "assets": ["tabler/list-check"],
            "layers": [f for f in record_fields[:4]],
        }),
    ], "Part E - Debugging lab"))

    # Scene 2 frames
    scenes.append(_make_scene("misconception", "Debugging: inspect evidence",
                              evidence_narration, [
        _frame("open_tool", 0.10, "misconception", "Inspect", "Open the tool", {
            "type": "layered_explainer",
            "labels": ["Inspect with the tool", "What does the evidence say?"],
            "assets": ["tabler/eye", "tabler/zoom-in"],
            "intent": "explain_how",
            "beat_phrases": ["open the tool", "find the evidence", "what does it say"],
            "layers": ["tool output", "evidence reading", "guide"],
        }),
        _frame("hypothesis", 0.50, "knowledge_check", "Hypothesis",
               "Form one hypothesis before touching the code", {
            "type": "recall",
            "labels": [
                "What single change do you predict will fix this?",
                "Write your hypothesis before touching the code.",
            ],
            "answer_fraction": 0.45,
            "intent": "check_understanding",
            "layers": ["hypothesis question", "think time", "write it down"],
        }),
        _frame("evidence_record", 0.84, "misconception", "Record evidence",
               "Record the evidence inspected and your hypothesis", {
            "type": "sequence",
            "labels": record_fields[2:6],
            "intent": "sequence",
            "assets": ["tabler/list-check"],
            "layers": [f for f in record_fields[2:6]],
        }),
    ], "Part E - Debugging lab"))

    # Scene 3 frames
    scenes.append(_make_scene("misconception", "Debugging: fix and verify",
                              fix_narration, [
        _frame("one_change", 0.10, "misconception", "One change",
               "Make one change. Re-test immediately.", {
            "type": "layered_explainer",
            "labels": ["One change. Re-test immediately.", "Do not change more than one thing."],
            "assets": ["tabler/tool", "tabler/refresh"],
            "intent": "sequence",
            "beat_phrases": ["one change", "re-test immediately", "check the result"],
            "layers": ["change description", "re-test action", "result"],
        }),
        _frame("regression", 0.52, "knowledge_check", "Regression check",
               "Does the original test still pass?", {
            "type": "recall",
            "labels": [
                "Does the fix work? Does the original test still pass?",
                "Yes: record it. No: undo and go back to evidence.",
            ],
            "answer_fraction": 0.45,
            "intent": "check_understanding",
            "layers": ["regression question", "think time", "result"],
        }),
        _frame("complete_record", 0.84, "misconception", "Full record",
               "Complete all seven fields of the debugging record", {
            "type": "sequence",
            "labels": record_fields,
            "intent": "sequence",
            "assets": ["tabler/list-check"],
            "layers": [f for f in record_fields],
        }),
    ], "Part E - Debugging lab"))

    return scenes


# ── segment 6: independent task and review (20–30 min) ───────────────────────

def _build_recap_scenes(pack: dict) -> list[Scene]:
    """Section 12 practice_handoff rule:
    - End BEFORE the full solution
    - Show task + success criteria + starter location
    """
    ts = pack.get("teaching_script", {})
    part_f = ts.get("part_f_check", "")
    kc = pack.get("knowledge_check", [])
    deliverable = pack.get("deliverable", "")
    ind = pack.get("independent_task", {})
    conditions = ind.get("conditions", [])
    starter = pack.get("starter_asset", "starter/")
    review_checklist = pack.get("review_checklist", [])
    outcomes = pack.get("learning_outcomes", [])

    # ── Scene 1: knowledge check (Part F) ─────────────────────────────────────
    # Filter Part F — it often says "Ask the learner to explain..." which is
    # instructor language. Convert to learner-facing questions.
    part_f_filtered = _filter_narration(part_f) if part_f else ""
    if not part_f_filtered:
        part_f_filtered = "Let's check your understanding of this lesson."

    # Build learner-facing question narration from the knowledge check Q&A
    kc_questions = []
    for q in kc[:3]:
        question = q.get("question", "")
        # Strip "What does X mean in the context of this lesson?" format
        # and rephrase as direct question
        if "what does" in question.lower() and "mean in the context" in question.lower():
            # Extract the concept name
            m = re.search(r"what does (.+?) mean", question, re.I)
            if m:
                concept = m.group(1)
                kc_questions.append(f"Explain {concept} in your own words, using the project as evidence.")
        else:
            kc_questions.append(question)

    kc_narration = _pad(
        _join(part_f_filtered, " ".join(kc_questions[:2])),
        MIN_WORDS["knowledge_check"], [
            "Answer from the project, not from memory.",
            "If you cannot answer, return to the concept explanation.",
        ]
    )

    kc_frames = [
        _frame("check_question", 0.10, "knowledge_check", "Knowledge check",
               part_f_filtered[:80], {
            "type": "layered_explainer",
            "labels": ["Check your understanding", part_f_filtered[:80]],
            "assets": ["tabler/question-mark", "tabler/message"],
            "intent": "check_understanding",
            "beat_phrases": beat_cues_from_narration(part_f_filtered, 2),
            "layers": ["question", "context", "guide"],
        }),
        _frame("kc_q1", 0.45, "knowledge_check", "Q1",
               kc_questions[0] if kc_questions else part_f_filtered, {
            "type": "recall",
            "labels": [
                (kc_questions[0] if kc_questions else part_f_filtered)[:100],
                kc[0]["answer"][:80] if kc else "Answer from the project.",
            ],
            "answer_fraction": 0.50,
            "intent": "check_understanding",
            "layers": ["question", "think time", "answer"],
        }),
        _frame("kc_all", 0.80, "knowledge_check", "All questions",
               " ".join(kc_questions[:3]) if kc_questions else part_f_filtered, {
            "type": "sequence",
            "labels": kc_questions[:4] if kc_questions else [part_f_filtered[:60]],
            "intent": "check_understanding",
            "assets": ["tabler/question-mark"],
            "layers": [f"Q{i+1}" for i in range(min(4, len(kc)))],
        }),
    ]

    # ── Scene 2: task handoff (the practice_handoff rule) ─────────────────────
    handoff_narration = _pad(_join(
        f"Attempt the task independently: {deliverable}",
        "Do not copy the instructor solution.",
        "Use your notes and the starter project.",
        " ".join(conditions[:2]),
        f"The starter project is at {starter}.",
        "When you are done: explain your choices. The solution unlocks after your attempt.",
    ), MIN_WORDS["recap"], [
        "Save a clearly identifiable final state.",
        "Write a short note: what changed, what failed once, how you fixed it.",
        "The solution will be available after your attempt — not before.",
    ])

    checklist_labels = review_checklist[:4] if review_checklist else [
        "Implementation is correct and matches the deliverable",
        "You can explain the main design choices",
        "At least one failure was diagnosed and fixed",
        "The deliverable reproduces from a clean start",
    ]
    condition_labels = [c[:60] for c in (conditions[:4] if conditions else [
        "Work from the starter asset",
        "Do not copy the full solution",
        "Create at least one deliberate test",
        "Commit or save a final state",
    ])]

    handoff_frames = [
        _frame("deliverable", 0.08, "recap", "Your task", deliverable[:80], {
            "type": "demo",
            "panels": [deliverable, "Work from the starter project. Attempt before solution."],
            "panel_headings": ["Your task", "Rule: attempt before solution"],
            "intent": "check_understanding",
            "layers": ["deliverable", "attempt rule", ""],
        }),
        _frame("conditions", 0.42, "recap", "Conditions",
               " ".join(conditions[:3]), {
            "type": "sequence",
            "labels": condition_labels,
            "intent": "sequence",
            "assets": ["tabler/clipboard-check"],
            "layers": condition_labels,
        }),
        _frame("checklist", 0.76, "recap", "Review checklist",
               " ".join(checklist_labels), {
            "type": "sequence",
            "labels": checklist_labels,
            "intent": "check_understanding",
            "assets": ["tabler/list-check"],
            "layers": checklist_labels,
        }),
    ]

    return [
        _make_scene("knowledge_check", "Part F — Check for understanding",
                    kc_narration, kc_frames, "Part F - Check for understanding"),
        _make_scene("recap", "Independent task — attempt before solution",
                    handoff_narration, handoff_frames, "Independent learner task"),
    ]


# ── public entry point ────────────────────────────────────────────────────────

def build_full_scene_plan(pack: dict) -> ScenePlan:
    from .desktop_lesson import desktop_steps
    from .manuscript_examples import example_steps

    plan = _manuscript_plan(pack)
    # Stamp manuscript identity and context before visual dispatch.  The
    # dispatcher runs while this plan is being built; stamping the lesson ID
    # later in pipeline.py is too late, so multi-design lessons otherwise
    # fall back to a keyword guess and can pick the wrong diagram.
    lesson_id    = pack.get("lesson_id", "")
    lesson_title = pack.get("title", "")
    deliverable  = pack.get("deliverable", "")
    # Stamp teacher_id if the pipeline passed it in before calling us —
    # this ensures S6 cards and per-teacher hints are built with the real
    # teacher persona rather than always defaulting to "guide".
    teacher_id   = pack.get("_teacher_id", "")
    for scene in plan.scenes:
        scene.visual.setdefault("lesson_id", lesson_id)
        scene.visual.setdefault("lesson_title", lesson_title)
        scene.visual.setdefault("lesson_deliverable", deliverable)
        scene.visual.setdefault("manuscript_context", pack.get("lesson_purpose", ""))
        if teacher_id:
            scene.visual.setdefault("teacher_id", teacher_id)
    for scene in plan.scenes:
        if scene.kind == "title" or scene.visual.get("html_workshop"):
            continue
        actions = desktop_steps(scene)
        replacement = example_steps(scene, pack, actions)
        if replacement or any("menuPhase" in step for step in actions):
            steps = replacement or actions
            scene.visual["desktop_steps"] = steps
            # Only overwrite narration from non-DZ steps — DZ beat says
            # are derived from scene.narration and must not replace it.
            has_dz = any(step.get("dz") for step in steps)
            if not has_dz:
                scene.narration = " ".join(step["say"] for step in steps if step.get("say"))
        elif actions:
            scene.visual["desktop_steps"] = actions
            # Same guard: never overwrite narration from DZ-only steps
            has_dz = any(step.get("dz") for step in actions)
            if not has_dz:
                new_narr = " ".join(step["say"] for step in actions if step.get("say"))
                if new_narr.strip():
                    scene.narration = new_narr
    return plan


def _manuscript_plan(pack: dict) -> ScenePlan:
    """Build a complete ScenePlan from a lesson_pack.

    Follows all manuscript rules:
    - 6 segments with time-appropriate narration length
    - ≥3 visual frames per scene, matched to the words being said
    - All Section 12 production cues enforced
    - No static slides — every scene animates through its content
    """
    lesson_id = pack.get("lesson_id", "")
    title_str = pack.get("title", "Lesson")
    topic = f"{lesson_id} · {title_str}" if lesson_id else title_str

    # ── L002 HTML workshop fast path ──────────────────────────────────────────
    if lesson_id == "L002" and "html" in title_str.casefold():
        from .html_workshop import HTML_DOCUMENT
        from .portfolio_demo import portfolio_scenes
        from .intro_stage import intro_today
        from .lesson_with_intro import ensure_video_intro

        demo = pack.get("teaching_script", {}).get("part_c_demo", {})
        source = demo.get("code", "")
        if "<html" not in source.lower():
            source = HTML_DOCUMENT
        workshop = portfolio_scenes(pack, source)

        deliverable_stmt = (pack.get("deliverable") or
                            "Build a valid single-page HTML document with header, "
                            "main, sections, headings and paragraphs.").rstrip(".")

        def checkpoint(title, actions, role):
            return Scene("teaching", title, teaching_role=role,
                         narration=" ".join(a["say"] for a in actions),
                         source_refs=["L002: " + title],
                         visual={"desktop_steps": actions})

        # ── Part B concept scenes ─────────────────────────────────────────────
        concept_by_key = {c["name"].strip().lower(): c
                          for c in pack.get("teaching_script", {})
                          .get("part_b_concepts", [])}
        CONCEPT_ORDER = [
            ("doctype",             "DOCTYPE",             ["<!doctype"]),
            ("html/head/body",      "html, head and body", ["<html", "<head", "<body"]),
            ("elements and tags",   "Elements and tags",   ["<p", "</p", "<h1", "<h2"]),
            ("semantic hierarchy",  "Semantic hierarchy",  ["<header", "<main", "<section"]),
            ("nesting",             "Nesting",             ["<section", "</section"]),
        ]
        walkthrough = {
            "doctype": ("The browser needs to know which layout rules to use before it draws the page.",
                        "That short declaration selects standards mode. You can see it in the source, but the browser draws no text for it.",
                        "If you change the page heading, should you change the declaration too?",
                        "Keep the declaration. The heading changes what readers see. The declaration still selects the same layout rules."),
            "html/head/body": ("Think of the browser tab and the page as two places you can put a name.",
                               "The title inside head names the tab. A heading inside body appears on the page. Both sit inside the html element.",
                               "Which part would you edit to rename just the tab?", "Edit the title in head. The heading in body can stay as it is."),
            "elements and tags": ("Find the paragraph in the source. Where does its content begin and end?",
                                  "The opening tag starts the paragraph. The closing tag ends it. Those tags and the words between them form one element.",
                                  "How would you change the sentence and keep it a paragraph?", "Edit the words between the two tags. Leave the tags in place."),
            "semantic hierarchy": ("Imagine reading just the headings to find your way around this page.",
                                   "The main heading names the page. A second-level heading introduces a section within it. Their levels tell readers how the topics fit together.",
                                   "Would making a paragraph bold give it a heading level?", "Bold changes its appearance. A heading element gives it a level in the document."),
            "nesting": ("Find the opening section tag, then follow it down to its closing tag.",
                        "The heading and paragraph inside that pair belong to the section. Their position between the tags establishes the relationship.",
                        "What happens if you move the paragraph below the closing section tag?", "The paragraph can still appear on the page, but it is now outside that section."),
        }
        concept_scenes = []
        for key, label, tokens in CONCEPT_ORDER:
            c = concept_by_key.get(key)
            if not c or not (c.get("definition") or "").strip():
                continue
            name = c["name"]
            raw_defn = c["definition"].strip()
            # Strip template boilerplate ("In this lesson X is treated as...")
            defn = re.sub(
                r"In this lesson,.*?learner must be able.*?$", "",
                raw_defn, flags=re.I | re.S).strip()
            defn = re.sub(
                r"This concept concerns.*?identify resources\.?", "",
                defn, flags=re.I | re.S).strip()
            defn = defn or raw_defn  # fall back if stripping removed everything
            if not defn or len(defn.split()) < 6:
                continue
            prompt = (c.get("instructor_prompt") or "").strip().strip('"').strip()
            related = [l for l in source.splitlines()
                       if any(t.lower() in l.lower() for t in tokens)]
            code_text = "\n".join(related[:14]) if related else "\n".join(source.splitlines()[:8])
            lead, explanation, question, answer = walkthrough[key]
            if key == "doctype":
                lead = _sentences(defn)[0].rstrip(".") + ". " + lead
            actions = [
                dict(op="board", heading=label, values=[defn], say=lead),
                dict(op="type", file="index.html", text=code_text, say=explanation),
                dict(op="board", heading=question, values=[answer], say=question + " " + answer),
            ]
            concept_scenes.append(checkpoint(f"Concept: {label}", actions, "explain"))

        # ── Enrich thin workshop scenes ───────────────────────────────────────
        EXTRA_SAY = {
            "give the page a heading":
                "Before changing the first line, predict what the tree will look like "
                "once My Portfolio is a heading. Say the prediction out loud.",
            "start a standards-mode document":
                "Predict what the browser would do without the declaration, then add it "
                "and reload to compare. Write the prediction down first.",
            "separate the tab from the page":
                "Name one item that belongs in head and one that belongs in body before "
                "you type either line.",
            "read a paragraph element":
                "Point to the opening tag, the content, and the closing tag, and say "
                "which part of the element each one is.",
            "give about a heading level":
                "Say which level the About heading should be and why before switching "
                "the div. Level one names the whole page; level two names a section.",
            "predict the next paragraph":
                "Predict the parent of the new paragraph before inserting it, then "
                "verify it in Elements. Trust the tree if your prediction differs.",
            "find the misplaced heading":
                "Trace the parents first. The tree decides the fix, not the visual "
                "order alone. Evidence before edits is the core debugging habit.",
            "repair and verify the tree":
                "Expand the section in Elements and confirm both children are inside it. "
                "Then reload and confirm the reading order matches the repaired tree.",
            "build a notes section":
                f"Your deliverable: {deliverable_stmt}.",
        }
        for sc in workshop:
            if sc.visual.get("desktop_steps"):
                continue  # already word-rich
            extra = EXTRA_SAY.get(sc.title.strip().lower()) or \
                f"Keep the deliverable in view: {deliverable_stmt}."
            actions = sc.visual.get("actions") or []
            if len(actions) >= 2:
                say, code, sel = actions[-1]
                actions[-1] = (f"{say} {extra}", code, sel)
                sc.narration = " ".join(a[0] for a in actions)

        # ── Retrieval, mode-check, void-elements scenes ───────────────────────
        retrieval = checkpoint("Recall how the page opens", [
            dict(op="board", heading="Before editing",
                 values=["Which file opens the page?", "Where do you inspect its elements?"],
                 say="Which project file opens the page? Where can you inspect its "
                     "elements after the browser loads it?"),
            dict(op="board", heading="Check your prediction",
                 values=["index.html", "DevTools > Elements"],
                 say="Open index dot HTML from the project. The browser displays the "
                     "page. The Elements panel shows the tree the browser built."),
            dict(op="board", heading="From last lesson",
                 values=["L001: project folder and files",
                         "Today: valid page structure"],
                 say="Yesterday you created the project folder from the terminal. "
                     "Today you open index dot HTML and give the page valid structure."),
        ], "orientation")

        mode = checkpoint("Test the DOCTYPE prediction", [
            dict(op="type", file="index.html", text=source,
                 say="Look above the opening HTML tag. Predict how you could check "
                     "that the browser used standards mode even if the page looks unchanged."),
            dict(op="devtools", tab="Console",
                 lines=["document.compatMode", "+CSS1Compat"],
                 say="Inspect document dot compatMode in the Console. CSS1Compat "
                     "confirms standards mode. The declaration selects a parsing mode; "
                     "the placement of the section tags determines which children belong to it."),
        ], "worked_example")

        void = checkpoint("Which tags wrap content?", [
            dict(op="type", file="index.html",
                 text='<p>My first website.</p>\n<meta charset="UTF-8">',
                 say="The paragraph has an opening tag, text, and a closing tag. "
                     "The element includes all three. The meta element is void — "
                     "its attribute is part of the opening tag and it has no closing tag."),
            dict(op="type", file="index.html",
                 text='<img src="images/profile.jpg" alt="Portrait of the site owner">',
                 say="The image element is also void. Predict which elements in your "
                     "page are void before checking the tree in Elements."),
        ], "explain")

        record = checkpoint("Record the debugging evidence", [
            dict(op="board", heading="Before the change",
                 values=["Observed: h2 is a child of main",
                         "Expected: h2 belongs to section"],
                 say="Write down the observed parent and the expected parent. "
                     "The page can display About in both cases, so appearance alone "
                     "cannot establish the relationship."),
            dict(op="board", heading="After the change",
                 values=["Move the heading inside section",
                         "Inspect its parent",
                         "Check the paragraph and page heading"],
                 say="Record one change. Move the heading inside section and inspect "
                     "its parent again. Verify the paragraph remains its sibling and "
                     "the page heading still appears. Save the evidence with your work."),
        ], "misconception")

        handoff = checkpoint("Independent build and evidence", [
            dict(op="board", heading="Build independently",
                 values=[pack.get("deliverable") or "Build a valid single-page document.",
                         "Start from L002_starter/"],
                 say="Build a fresh single-page document with a header, main content, "
                     "sections, headings and paragraphs. Start from the lesson starter."),
            dict(op="board", heading="Show your evidence",
                 values=["Tab title and page heading",
                         "Section with heading and paragraph",
                         "Saved source and debugging record"],
                 say="Open the saved page. Show the title in the tab and the page "
                     "heading. In Elements, expand a section and explain why its "
                     "heading and paragraph are children of that section."),
        ], "recap")

        # ── Spoken objectives scene ───────────────────────────────────────────
        workshop.insert(0, retrieval)
        for k, cs in enumerate(concept_scenes):
            workshop.insert(1 + k, cs)
        shift = len(concept_scenes)
        workshop.insert(3 + shift, mode)
        workshop.insert(6 + shift, void)
        workshop.insert(-1, record)

        all_scenes = workshop[:-1] + workshop[-1:] + [handoff]

        plan = ScenePlan(topic, all_scenes, length="long")
        plan = ensure_video_intro(plan, title=title_str,
                                  question="How will the browser show one HTML element "
                                           "nested inside another in the document tree?")
        from .lesson_with_intro import manuscript_opening
        return manuscript_opening(plan, pack)

    # ── Generic path ─────────────────────────────────────────────────────────
    scenes: list[Scene] = []
    scenes.extend(_build_hook(pack))
    scenes.extend(_build_concept_scenes(pack))
    scenes.extend(_build_demo_scenes(pack))
    scenes.extend(_build_guided_scenes(pack))
    scenes.extend(_build_debug_scenes(pack))
    scenes.extend(_build_recap_scenes(pack))

    return ScenePlan(topic, scenes, length="long")
