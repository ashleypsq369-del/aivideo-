"""lesson_builder.py – lesson state extractor, scene skeleton builder, and pre-render gates.

Three-step pipeline:
  1. extract_lesson_state(pack)   → LessonState
  2. build_scene_skeleton(pack, ledger) → list[SceneSkeleton]
  3. run_prerender_gates(state, scenes, pack) → list[str]   (empty = all pass)

Convenience:
  build_lesson(pack, ledger) → (LessonState, list[SceneSkeleton], list[str])

Pack schema (produced by manuscript_ingest.parse_manuscript):
  - lesson_id, title, deliverable, starter_asset, solution_asset
  - teaching_script.part_b_concepts: list[{"name": str, "definition": str, ...}]
  - teaching_script.part_c_demo: {"language": str, "code": str, "context": [str]}
    OR a plain list[str] when using the legacy/stub format
  - lesson_flow: list[{"segment": str, ...}]
    Some callers also include "video_scenes" per segment (from generated_lessons JSON).

Ledger schema (produced by requirements_ledger.build_ledger):
  - sentences: list[{"id": str, "section": str, "subsection": str,
                      "concept": str, "text": str, "disposition": str}]
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field


# ── constants ─────────────────────────────────────────────────────────────────

VALID_SHELLS = frozenset({"bash", "powershell", "html", "css", "javascript", "python"})

#: Maps manuscript lesson-flow segment names to scene roles.
SEGMENT_TO_ROLE: dict[str, str] = {
    "Opening and retrieval practice": "hook",
    "Concept explanation": "explain",
    "Instructor demonstration": "worked_example",
    "Guided practice": "guided_practice",
    "Debugging lab": "misconception",
    "Independent task and review": "recap",
}

#: Manuscript production-rule definitions (Section 12).
PRODUCTION_RULES: dict[str, dict] = {
    "opening_visual": {
        "check": "opening_max_seconds",
        "threshold": 30,
        "description": "Opening visual must be at most 30 seconds",
    },
    "prediction_pause": {
        "check": "prediction_pause_seconds",
        "range": (3, 5),
        "description": "Prediction pause must be 3–5 seconds",
    },
    "debugging_segment": {
        "check": "show_failure_first",
        "must_have_role": "misconception",
        "description": "Show failure before fix",
    },
    "practice_handoff": {
        "check": "end_before_solution",
        "description": "Video ends before showing full solution",
    },
    "screen_demonstration": {
        "check": "real_capture_required",
        "description": "Demo must be a real screen capture, not a mockup",
    },
}

#: Which production rules apply to each scene role.
_ROLE_RULES: dict[str, list[str]] = {
    "hook": ["opening_visual", "prediction_pause"],
    "explain": ["prediction_pause"],
    "worked_example": ["screen_demonstration"],
    "guided_practice": ["prediction_pause"],
    "misconception": ["debugging_segment"],
    "recap": ["practice_handoff"],
    "orientation": ["opening_visual"],
    "knowledge_check": ["prediction_pause"],
}

#: Filename extensions to harvest from demo code.
_FILE_EXTENSIONS = re.compile(r"\b[\w.\-/]+\.(?:html|css|js|py|json)\b")

#: `mkdir <name>` or `md <name>`.
_MKDIR_PATTERN = re.compile(r"^\s*(?:mkdir|md)\s+([^\s]+)", re.MULTILINE)

#: Ledger section names that map to lesson-flow segment names.
_LEDGER_SECTION_MAP: dict[str, str] = {
    "Part A - Opening and retrieval": "Opening and retrieval practice",
    "Part B - Core concepts":         "Concept explanation",
    "Part C - Instructor demonstration": "Instructor demonstration",
    "Part D - Guided practice":       "Guided practice",
    "Part E - Debugging lab":         "Debugging lab",
    "Part F - Check for understanding": "Independent task and review",
    "Independent learner task":       "Independent task and review",
    # Allow direct segment names as a passthrough
    "Opening and retrieval practice": "Opening and retrieval practice",
    "Concept explanation":            "Concept explanation",
    "Instructor demonstration":       "Instructor demonstration",
    "Guided practice":                "Guided practice",
    "Debugging lab":                  "Debugging lab",
    "Independent task and review":    "Independent task and review",
}


# ── dataclasses ───────────────────────────────────────────────────────────────

@dataclass
class LessonState:
    lesson_id: str
    shell: str              # "bash" | "powershell" | "html" | "css" | "javascript" | "python"
    demo_code: str          # raw code block from Part C
    demo_language: str      # from "Reference demonstration (bash):" line
    deliverable: str        # from pack["deliverable"]
    concepts: list[str]     # concept names from Part B
    project_folder: str     # extracted from demo code (e.g. "codelaunch-site")
    files: list[str]        # file names mentioned in demo code
    starter_asset: str
    solution_asset: str


@dataclass
class BeatSkeleton:
    beat_id: str        # e.g. "b1", "b2"
    spoken: str         # the narration sentence
    display: str        # same, or shortened for screen
    source_id: str      # ledger sentence ID
    intent: str         # from visual_layers.intent_for_text(spoken)
    cue_phrase: str     # first 5 words of spoken


@dataclass
class SceneSkeleton:
    scene_id: int
    role: str               # hook | orientation | explain | worked_example |
                            # guided_practice | misconception | knowledge_check | recap
    title: str
    source_ids: list[str]   # ledger sentence IDs with disposition "narrate"
    beats: list[BeatSkeleton] = field(default_factory=list)
    rules: list[str] = field(default_factory=list)  # applicable PRODUCTION_RULES keys


# ── private helpers ───────────────────────────────────────────────────────────

def _cue_phrase(text: str, n: int = 5) -> str:
    """Return the first *n* words, stripped of trailing punctuation."""
    return " ".join(text.split()[:n]).rstrip(".,!?;:")


def _make_beat(beat_id: str, spoken: str, source_id: str) -> BeatSkeleton:
    """Create one BeatSkeleton, calling visual_layers for the intent."""
    from .visual_layers import intent_for_text

    display = spoken if len(spoken) <= 120 else spoken[:117].rsplit(" ", 1)[0] + "…"
    return BeatSkeleton(
        beat_id=beat_id,
        spoken=spoken,
        display=display,
        source_id=source_id,
        intent=intent_for_text(spoken),
        cue_phrase=_cue_phrase(spoken),
    )


def _resolve_part_c(pack: dict) -> tuple[str, str]:
    """Return (demo_language, demo_code) handling both dict and list formats of part_c_demo."""
    ts = pack.get("teaching_script", {})
    part_c = ts.get("part_c_demo", {})

    if isinstance(part_c, dict):
        # Schema produced by manuscript_ingest.parse_manuscript
        lang = part_c.get("language", "bash")
        code = part_c.get("code", "")
        return lang.strip(), code.strip()

    if isinstance(part_c, list):
        # Legacy / stub format: list of raw lines including "Reference demonstration (bash):" marker
        return _extract_demo_from_lines(part_c)

    return "bash", ""


def _extract_demo_from_lines(lines: list[str]) -> tuple[str, str]:
    """Parse a "Reference demonstration (<lang>):" marker out of raw Part C lines."""
    lang = "bash"
    code_lines: list[str] = []
    collecting = False
    for line in lines:
        m = re.match(r"Reference demonstration\s*\((\w[\w\s]*?)\)\s*:", line, re.I)
        if m:
            lang = m.group(1).strip().lower()
            collecting = True
            continue
        if collecting:
            if (line.strip()
                    and not line[0].isspace()
                    and re.match(r"[A-Z]", line.strip())
                    and not re.match(
                        r"^(mkdir|cd|touch|pwd|ls|New-Item|python|pip|npm|git)\b",
                        line.strip(), re.I)):
                collecting = False
                continue
            code_lines.append(line.rstrip())
    code = "\n".join(l for l in code_lines if l.strip()).strip()
    return lang, code


def _extract_project_folder(demo_code: str) -> str:
    """Return the first folder argument of a mkdir / md command."""
    m = _MKDIR_PATTERN.search(demo_code)
    return m.group(1).strip("\"'/\\") if m else ""


def _extract_files(demo_code: str) -> list[str]:
    """Return unique filenames with tracked extensions from demo_code."""
    seen: set[str] = set()
    result: list[str] = []
    for raw in _FILE_EXTENSIONS.findall(demo_code):
        name = raw.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]
        if name not in seen:
            seen.add(name)
            result.append(name)
    return result


def _normalise_shell(lang: str) -> str:
    """Map a demo-language label to one of VALID_SHELLS."""
    lang = lang.lower().strip()
    if "power" in lang:
        return "powershell"
    if lang in VALID_SHELLS:
        return lang
    if "java" in lang or lang == "js":
        return "javascript"
    if lang in ("sh", "zsh", "terminal"):
        return "bash"
    return "bash"


def _sentences(text: str) -> list[str]:
    """Split text into individual sentences."""
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]


def _resolve_concepts(pack: dict) -> list[str]:
    """Extract concept names from pack, handling multiple storage locations.

    Priority:
      1. teaching_script.part_b_concepts[].name  (manuscript_ingest output)
      2. pack["concepts"]                          (pipe-separated string or list)
    """
    ts = pack.get("teaching_script", {})
    part_b = ts.get("part_b_concepts", [])
    if isinstance(part_b, list) and part_b:
        names = [c.get("name", "").strip() for c in part_b if isinstance(c, dict)]
        names = [n for n in names if n]
        if names:
            return names

    raw = pack.get("concepts", "")
    if isinstance(raw, list):
        return [c.strip() for c in raw if str(c).strip()]
    return [c.strip() for c in str(raw).split("|") if c.strip()]


def _resolve_segment_name(segment: dict) -> str:
    """Accept both 'name' and 'segment' keys for the flow-segment name."""
    return segment.get("name") or segment.get("segment") or ""


def _section_to_segment(section: str) -> str:
    """Map a ledger subsection/section string to the canonical segment name."""
    return _LEDGER_SECTION_MAP.get(section, section)


def _build_section_index(sentences: list[dict]) -> dict[str, list[dict]]:
    """Build {canonical_segment_name → [narrate sentences]} from a ledger."""
    index: dict[str, list[dict]] = {}
    for sent in sentences:
        if sent.get("disposition") != "narrate":
            continue
        raw_section = sent.get("subsection") or sent.get("section") or ""
        canonical = _section_to_segment(raw_section)
        index.setdefault(canonical, []).append(sent)
    return index


def _build_beats(
    ledger_sents: list[dict],
    video_scenes: list[dict],
    beat_counter: int,
) -> tuple[list[BeatSkeleton], int]:
    """Return (beats, updated_beat_counter).

    Uses ledger sentences when available; falls back to video_scenes narration.
    """
    beats: list[BeatSkeleton] = []

    if ledger_sents:
        for sent in ledger_sents:
            text = sent.get("text", "").strip()
            if not text:
                continue
            beats.append(_make_beat(f"b{beat_counter}", text, sent["id"]))
            beat_counter += 1
    elif video_scenes:
        for vs_idx, vs in enumerate(video_scenes):
            narration = vs.get("narration", "").strip()
            if not narration:
                continue
            for s_idx, sentence in enumerate(_sentences(narration)):
                beats.append(_make_beat(
                    f"b{beat_counter}", sentence, f"vs{vs_idx+1}s{s_idx+1}"
                ))
                beat_counter += 1

    return beats, beat_counter


# ── public API ────────────────────────────────────────────────────────────────

def extract_lesson_state(pack: dict) -> LessonState:
    """Extract environment and content state from a parsed lesson_pack."""
    lesson_id: str = pack.get("lesson_id", "UNKNOWN")
    concepts = _resolve_concepts(pack)
    demo_language, demo_code = _resolve_part_c(pack)
    shell = _normalise_shell(demo_language)
    project_folder = _extract_project_folder(demo_code)
    files = _extract_files(demo_code)

    return LessonState(
        lesson_id=lesson_id,
        shell=shell,
        demo_code=demo_code,
        demo_language=demo_language,
        deliverable=pack.get("deliverable", ""),
        concepts=concepts,
        project_folder=project_folder,
        files=files,
        starter_asset=pack.get("starter_asset", ""),
        solution_asset=pack.get("solution_asset", ""),
    )


def build_scene_skeleton(pack: dict, ledger: dict) -> list[SceneSkeleton]:
    """Build the scene skeleton from pack and ledger.

    One SceneSkeleton per lesson-flow segment; "Concept explanation" splits into
    one explain scene per concept.  Each ledger sentence lands in exactly one beat.
    """
    lesson_flow: list[dict] = pack.get("lesson_flow", [])
    sentences: list[dict] = ledger.get("sentences", [])
    section_index = _build_section_index(sentences)
    concept_names = _resolve_concepts(pack)

    scenes: list[SceneSkeleton] = []
    scene_id = 1
    beat_counter = 1

    for segment in lesson_flow:
        seg_name = _resolve_segment_name(segment)
        role = SEGMENT_TO_ROLE.get(seg_name)
        if role is None:
            continue

        applicable_rules = list(_ROLE_RULES.get(role, []))
        seg_title: str = segment.get("title", seg_name)
        video_scenes: list[dict] = segment.get("video_scenes", [])

        if role == "explain" and concept_names:
            # One SceneSkeleton per concept; each ledger sentence goes to exactly one concept.
            all_seg_sents = section_index.get(seg_name, [])
            claimed: set[str] = set()

            # Assign each sentence to the first concept whose name it mentions
            # (or whose concept field matches).
            concept_sents: dict[str, list[dict]] = {c: [] for c in concept_names}
            for sent in all_seg_sents:
                sent_text = sent.get("text", "").lower()
                sent_concept = sent.get("concept", "").lower()
                matched = False
                for concept in concept_names:
                    if sent["id"] in claimed:
                        continue
                    if concept.lower() == sent_concept or concept.lower() in sent_text:
                        concept_sents[concept].append(sent)
                        claimed.add(sent["id"])
                        matched = True
                        break
                # Sentence doesn't name any specific concept – leave unclaimed for fallback

            # Distribute unclaimed sentences evenly across concepts that need them
            unclaimed = [s for s in all_seg_sents if s["id"] not in claimed]
            concepts_without = [c for c in concept_names if not concept_sents[c]]
            if concepts_without and unclaimed:
                chunk = max(1, len(unclaimed) // len(concepts_without))
                for i, concept in enumerate(concepts_without):
                    start = i * chunk
                    end = start + chunk if i < len(concepts_without) - 1 else len(unclaimed)
                    concept_sents[concept] = unclaimed[start:end]

            for concept in concept_names:
                c_sents = concept_sents.get(concept, [])
                # Filter video_scenes to those related to this concept
                c_vscenes = [
                    vs for vs in video_scenes
                    if concept.lower() in vs.get("title", "").lower()
                    or concept.lower() in vs.get("narration", "").lower()
                ]
                beats, beat_counter = _build_beats(
                    c_sents, c_vscenes or video_scenes, beat_counter
                )
                source_ids = [b.source_id for b in beats]
                scenes.append(SceneSkeleton(
                    scene_id=scene_id,
                    role="explain",
                    title=concept,
                    source_ids=source_ids,
                    beats=beats,
                    rules=applicable_rules,
                ))
                scene_id += 1

        else:
            seg_sents = section_index.get(seg_name, [])
            beats, beat_counter = _build_beats(seg_sents, video_scenes, beat_counter)
            source_ids = [b.source_id for b in beats]
            scenes.append(SceneSkeleton(
                scene_id=scene_id,
                role=role,
                title=seg_title,
                source_ids=source_ids,
                beats=beats,
                rules=applicable_rules,
            ))
            scene_id += 1

    return scenes


def run_prerender_gates(
    state: LessonState,
    scenes: list[SceneSkeleton],
    pack: dict,
) -> list[str]:
    """Run all pre-render gates.  Returns failure messages; empty list = all pass."""
    failures: list[str] = []
    ledger: dict = pack.get("_ledger", {})
    sentences: list[dict] = ledger.get("sentences", [])

    # ── Gate 1: every narrate sentence in exactly one beat ────────────────────
    narrate_ids = {s["id"] for s in sentences if s.get("disposition") == "narrate"}
    beat_map: dict[str, str] = {}  # source_id → beat_id
    for scene in scenes:
        for beat in scene.beats:
            sid = beat.source_id
            if sid.startswith("vs"):
                # Synthetic IDs from the video-scene fallback – not in the ledger
                continue
            if sid in beat_map:
                failures.append(
                    f"Gate 1: sentence '{sid}' is assigned to multiple beats "
                    f"({beat_map[sid]} and {beat.beat_id})"
                )
            else:
                beat_map[sid] = beat.beat_id

    for sid in narrate_ids:
        if sid not in beat_map:
            failures.append(
                f"Gate 1: narrate sentence '{sid}' is not assigned to any beat"
            )

    # ── Gate 2: every concept appears in at least one explain scene ───────────
    explain_scenes = [s for s in scenes if s.role == "explain"]
    for concept in state.concepts:
        in_title = any(s.title.lower() == concept.lower() for s in explain_scenes)
        in_beats = any(
            concept.lower() in beat.spoken.lower()
            for s in explain_scenes
            for beat in s.beats
        )
        if not in_title and not in_beats:
            failures.append(
                f"Gate 2: concept '{concept}' does not appear in any explain scene beat"
            )

    # ── Gate 3: at least one misconception scene exists ───────────────────────
    if not any(s.role == "misconception" for s in scenes):
        failures.append(
            "Gate 3: no 'misconception' scene found – debugging lab is required by Section 12"
        )

    # ── Gate 4: recap references deliverable, not the full solution ───────────
    stop_words = {"a", "an", "the", "and", "or", "to", "with", "in", "of", "for",
                  "from", "is", "it", "be", "by", "as", "at", "if", "on"}
    deliverable_kw = {
        w.strip(".,;:").lower()
        for w in state.deliverable.split()
        if w.strip(".,;:").lower() not in stop_words and len(w) > 2
    }

    recap_scenes = [s for s in scenes if s.role == "recap"]
    if not recap_scenes:
        failures.append("Gate 4: no 'recap' scene found")
    else:
        for scene in recap_scenes:
            all_spoken = " ".join(b.spoken.lower() for b in scene.beats)
            if deliverable_kw:
                matched = sum(1 for kw in deliverable_kw if kw in all_spoken)
                threshold = max(1, len(deliverable_kw) // 3)
                if matched < threshold:
                    failures.append(
                        f"Gate 4: recap scene {scene.scene_id} covers only "
                        f"{matched}/{len(deliverable_kw)} deliverable keywords "
                        f"(need at least {threshold})"
                    )
            # Solution asset path must not appear verbatim in narration
            sol = state.solution_asset.strip("/").lower()
            if sol and sol in all_spoken:
                failures.append(
                    f"Gate 4: recap scene {scene.scene_id} names the solution asset "
                    f"'{sol}' – video should end before the full solution"
                )

    # ── Gate 5: shell / folder / file names in beats match LessonState ───────
    for scene in scenes:
        for beat in scene.beats:
            # Check for invented folder names in mkdir / cd commands
            if state.project_folder:
                for m in re.finditer(r"\b(?:mkdir|cd)\s+([\w.\-/]+)", beat.spoken, re.I):
                    candidate = m.group(1).strip("\"'/\\")
                    if candidate in ("..", "~", "/", ""):
                        continue
                    if candidate.lower() != state.project_folder.lower():
                        failures.append(
                            f"Gate 5: beat {beat.beat_id} in scene {scene.scene_id} "
                            f"references folder '{candidate}' "
                            f"(expected '{state.project_folder}')"
                        )
            # Check for invented filenames in spoken text
            if state.files:
                expected = {f.lower() for f in state.files}
                for found_file in _FILE_EXTENSIONS.findall(beat.spoken):
                    fname = found_file.rsplit("/", 1)[-1].rsplit("\\", 1)[-1].lower()
                    if fname not in expected:
                        failures.append(
                            f"Gate 5: beat {beat.beat_id} in scene {scene.scene_id} "
                            f"mentions '{fname}' which is not in lesson files {state.files}"
                        )

    # ── Gate 6: demo code is covered by worked_example beats ─────────────────
    if state.demo_code:
        demo_lines = [l.strip() for l in state.demo_code.splitlines() if l.strip()]
        we_spoken = " ".join(
            beat.spoken
            for scene in scenes if scene.role == "worked_example"
            for beat in scene.beats
        ).lower()

        if not we_spoken:
            failures.append(
                "Gate 6: no worked_example beats found – demo code is never covered"
            )
        else:
            uncovered = [
                line for line in demo_lines
                if len(line) > 2 and line.lower() not in we_spoken
            ]
            if len(uncovered) > len(demo_lines) // 2:
                failures.append(
                    f"Gate 6: {len(uncovered)}/{len(demo_lines)} demo code lines "
                    f"not referenced in any worked_example beat. "
                    f"First uncovered: {uncovered[0]!r}"
                )

    return failures


def build_lesson(
    pack: dict,
    ledger: dict,
) -> tuple[LessonState, list[SceneSkeleton], list[str]]:
    """Convenience wrapper: extract state, build skeleton, run gates.

    Returns (state, scenes, failures).
    """
    # Stash ledger into a copy of pack so gates can access it.
    pack_with_ledger = {**pack, "_ledger": ledger}

    state = extract_lesson_state(pack_with_ledger)
    scenes = build_scene_skeleton(pack_with_ledger, ledger)
    failures = run_prerender_gates(state, scenes, pack_with_ledger)
    return state, scenes, failures


# ── self-test ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import json
    import sys
    import os

    sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

    # ── try to import the real pipeline modules ────────────────────────────────
    _HAVE_INGEST = False
    _HAVE_LEDGER = False

    try:
        from aivideo.manuscript_ingest import parse_manuscript
        _HAVE_INGEST = True
        print("[import] manuscript_ingest available (parse_manuscript)")
    except ImportError as _e:
        print(f"[import] manuscript_ingest not importable: {_e} – using stub")

    try:
        from aivideo.requirements_ledger import build_ledger
        _HAVE_LEDGER = True
        print("[import] requirements_ledger available")
    except ImportError as _e:
        print(f"[import] requirements_ledger not importable: {_e} – using stub")

    # ── load L001 manuscript from disk ────────────────────────────────────────
    MANUSCRIPT_PATH = (
        r"C:\Users\User\Downloads\boame"
        r"\Mayoba_CodeLaunch_130_Full_Lesson_Manuscripts_v1.0"
        r"\CL01_Web_Development_Foundations"
        r"\L001_How_the_Web_Works_VS_Code_Files_Terminal.docx"
    )

    if _HAVE_INGEST:
        print(f"\n[ingest] Parsing {os.path.basename(MANUSCRIPT_PATH)} …")
        pack = parse_manuscript(MANUSCRIPT_PATH)
        # Enrich lesson_flow with video_scenes from generated_lessons/L001.json
        # so scene titles and narration are available as a beat fallback.
        gen_path = os.path.join(
            os.path.dirname(__file__), "..", "curriculum", "generated_lessons", "L001.json"
        )
        if os.path.exists(gen_path):
            with open(gen_path, encoding="utf-8") as fh:
                gen_lesson = json.load(fh)
            # Build a lookup by segment name from generated_lessons stages
            gen_by_seg: dict[str, list] = {}
            for stage in gen_lesson.get("stages", []):
                seg_name = stage.get("name", "")
                gen_by_seg[seg_name] = stage.get("video_scenes", [])
            # Inject video_scenes into each lesson_flow entry
            for entry in pack.get("lesson_flow", []):
                seg = entry.get("segment", "")
                if seg in gen_by_seg:
                    entry["video_scenes"] = gen_by_seg[seg]
                    entry["name"] = seg  # normalise key
            print("[ingest] Merged video_scenes from generated_lessons/L001.json")
    else:
        # ── Stub pack assembled from manuscripts.py + generated_lessons ────────
        try:
            from aivideo.manuscripts import manuscript as _load_ms, manifest as _manifest
            _ms = _load_ms("L001")
            _mf = _manifest()["L001"]

            gen_path = os.path.join(
                os.path.dirname(__file__), "..", "curriculum", "generated_lessons", "L001.json"
            )
            _gen_lesson: dict = {}
            if os.path.exists(gen_path):
                with open(gen_path, encoding="utf-8") as fh:
                    _gen_lesson = json.load(fh)

            # Normalise generated_lessons stages so each has "name" key
            _stages = []
            for stage in _gen_lesson.get("stages", []):
                stage = dict(stage)
                if "name" not in stage:
                    stage["name"] = stage.get("segment", "")
                _stages.append(stage)

            pack = {
                "lesson_id": "L001",
                "deliverable": _mf["deliverable"],
                "starter_asset": _mf.get("starter_asset", ""),
                "solution_asset": _mf.get("solution_asset", ""),
                "teaching_script": {
                    "part_b_concepts": [
                        {"name": c.strip(), "definition": ""}
                        for c in _mf["concepts"].split("|")
                        if c.strip()
                    ],
                    "part_c_demo": {
                        "language": "bash",
                        "code": (
                            "mkdir codelaunch-site\n"
                            "cd codelaunch-site\n"
                            "touch index.html style.css script.js\n"
                            "pwd\n"
                            "ls"
                        ),
                        "context": [],
                    },
                },
                "lesson_flow": _stages,
            }
            print("[stub] Built pack from manuscripts.py + generated_lessons/L001.json")

        except Exception as exc:
            print(f"[stub] Could not load from manuscripts.py: {exc}")
            print("[stub] Falling back to hardcoded minimal L001 pack")
            pack = {
                "lesson_id": "L001",
                "deliverable": (
                    "Create a local project folder with index.html, style.css and script.js; "
                    "confirm the working directory and files from the terminal."
                ),
                "starter_asset": "L001_starter/",
                "solution_asset": "L001_solution/",
                "teaching_script": {
                    "part_b_concepts": [
                        {"name": "browser/server mental model", "definition": ""},
                        {"name": "VS Code interface", "definition": ""},
                        {"name": "folders and files", "definition": ""},
                        {"name": "pwd and ls", "definition": ""},
                    ],
                    "part_c_demo": {
                        "language": "bash",
                        "code": (
                            "mkdir codelaunch-site\n"
                            "cd codelaunch-site\n"
                            "touch index.html style.css script.js\n"
                            "pwd\n"
                            "ls"
                        ),
                        "context": [],
                    },
                },
                "lesson_flow": [
                    {"name": "Opening and retrieval practice", "video_scenes": [
                        {"title": "Build a working website project",
                         "narration": (
                             "We will build one project folder with index.html, style.css, and script.js. "
                             "The editor shows the files we change. The terminal checks our working folder."
                         )},
                    ]},
                    {"name": "Concept explanation", "video_scenes": [
                        {"title": "browser/server mental model",
                         "narration": (
                             "In the browser/server mental model, a browser can open a saved file "
                             "directly or request it from a server."
                         )},
                        {"title": "pwd and ls",
                         "narration": (
                             "Use pwd to print your working directory. Use ls to list files. "
                             "These two commands confirm your location."
                         )},
                    ]},
                    {"name": "Instructor demonstration", "video_scenes": [
                        {"title": "Demo",
                         "narration": (
                             "Type mkdir codelaunch-site and press Enter. "
                             "Type cd codelaunch-site to enter the folder. "
                             "Run touch index.html style.css script.js to create the files. "
                             "Type pwd to verify the location. "
                             "Type ls to confirm index.html, style.css and script.js are present."
                         )},
                    ]},
                    {"name": "Guided practice", "video_scenes": [
                        {"title": "Predict, then check",
                         "narration": (
                             "After you enter codelaunch-site, which two commands tell you where "
                             "you are and what files are there?"
                         )},
                    ]},
                    {"name": "Debugging lab", "video_scenes": [
                        {"title": "Find a missing stylesheet request",
                         "narration": (
                             "Link index.html to style.css. If the link says styles.css the browser "
                             "asks for a different file and the request fails. Correct the spelling and reload."
                         )},
                    ]},
                    {"name": "Independent task and review", "video_scenes": [
                        {"title": "Try it independently",
                         "narration": (
                             "Create a local project folder with index.html, style.css and script.js; "
                             "confirm the working directory and files from the terminal."
                         )},
                    ]},
                ],
            }

    # ── build or stub ledger ───────────────────────────────────────────────────
    if _HAVE_LEDGER:
        print("[ledger] Building requirements ledger …")
        ledger = build_ledger(pack)
    else:
        # Minimal stub: assign "narrate" to each video-scene sentence
        _stub_sents: list[dict] = []
        _sid = 1
        for _stage in pack.get("lesson_flow", []):
            _seg = _stage.get("name", _stage.get("segment", ""))
            for _vs in _stage.get("video_scenes", []):
                for _sent in _sentences(_vs.get("narration", "")):
                    _stub_sents.append({
                        "id": f"S{_sid:04d}",
                        "text": _sent,
                        "section": _seg,
                        "subsection": _seg,
                        "concept": "",
                        "disposition": "narrate",
                    })
                    _sid += 1
        # Also add narrate sentences from part_b_concepts definitions
        ts = pack.get("teaching_script", {})
        for _c in ts.get("part_b_concepts", []):
            _cname = _c.get("name", "")
            for _sent in _sentences(_c.get("definition", "")):
                _stub_sents.append({
                    "id": f"S{_sid:04d}",
                    "text": _sent,
                    "section": "Part B - Core concepts",
                    "subsection": "Part B - Core concepts",
                    "concept": _cname,
                    "disposition": "narrate",
                })
                _sid += 1
        ledger = {"sentences": _stub_sents}
        print(f"[stub] Built ledger with {len(_stub_sents)} narrate sentences")

    # ── run the pipeline ───────────────────────────────────────────────────────
    state, scenes, failures = build_lesson(pack, ledger)

    print("\n" + "=" * 60)
    print(f"lesson_id      : {state.lesson_id}")
    print(f"shell          : {state.shell}")
    print(f"demo_language  : {state.demo_language}")
    print(f"project_folder : {state.project_folder!r}")
    print(f"files          : {state.files}")
    print(f"deliverable    : {state.deliverable[:80]}…")
    print(f"concepts       : {state.concepts}")
    print(f"starter_asset  : {state.starter_asset}")
    print(f"solution_asset : {state.solution_asset}")
    print(f"\nscenes built   : {len(scenes)}")
    for s in scenes:
        print(
            f"  scene {s.scene_id:2d}  role={s.role:<18s}  "
            f"title={s.title!r:<45s}  beats={len(s.beats)}  "
            f"rules={s.rules}"
        )

    total_beats = sum(len(s.beats) for s in scenes)
    print(f"\ntotal beats    : {total_beats}")
    print(f"\ngate results   : {'ALL PASS' if not failures else f'{len(failures)} failure(s)'}")
    for f in failures:
        print(f"  ✗ {f}")
    if not failures:
        print("  ✓ All pre-render gates passed")
