"""
manuscript_ingest.py
--------------------
Reads any .docx from the Mayoba CodeLaunch 130-lesson manuscript library and
produces a validated lesson_pack dict (ready to serialise as lesson_pack.json).

Public API
----------
parse_manuscript(docx_path, manifest_entry=None) -> dict
parse_manuscript_bytes(data, manifest_entry=None) -> dict
validate_pack(pack) -> list[str]
load_library(manuscripts_root, manifest_path=None) -> dict[str, dict]
"""

from __future__ import annotations

import io
import json
import os
import re
import unicodedata
from pathlib import Path
from typing import Union

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph

from .debug_scenarios import resolve_authored_debug_guide, resolve_debug_case

# ---------------------------------------------------------------------------
# Boilerplate phrases that indicate template placeholder text (validation rule 1)
# ---------------------------------------------------------------------------
_BOILERPLATE = [
    "is treated as a practical design or implementation concept",
    "This concept concerns",
]

# L001 contains cross-topic glossary text from an unrelated data-model lesson.
# Replace those entries at ingest with definitions supported by L001's actual
# project, terminal commands, and browser/server demonstration.
_L001_CONCEPT_DEFINITIONS = {
    "browser/server mental model": (
        "A browser requests a web page from a server. The server finds or serves the requested files and returns a response; the browser uses that response to display the page."
    ),
    "vs code interface": (
        "The VS Code interface includes the Explorer for project files, an editor for changing them, and a terminal for running commands. Tabs and status information help you track the open file and editing context."
    ),
    "folders and files": (
        "A folder groups project files and other folders. A file stores content such as HTML, CSS, or JavaScript; the project uses separate files for the page, its styles, and its behavior."
    ),
    "pwd and ls": (
        "`pwd` prints the terminal's current working directory, the folder where relative commands start. `ls` lists the files and folders in that location, so the two commands help confirm where the project is and what it contains."
    ),
}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _style(para: Paragraph) -> str:
    """Return the paragraph style name, normalised to strip numeric prefixes."""
    return para.style.name


def _is_heading(para: Paragraph, level: int) -> bool:
    return _style(para) == f"Heading {level}"


def _strip_number(text: str) -> str:
    """Remove a leading '1. ' / '12. ' numbering from a heading."""
    return re.sub(r"^\d+\.\s*", "", text).strip()


def _word_count(text: str) -> int:
    return len(text.split())


def _normalise_cue_key(label: str) -> str:
    """'Solution/review clip' -> 'solution_review_clip'"""
    label = label.strip().rstrip(":")
    # Replace non-alphanumeric runs with underscores
    key = re.sub(r"[^a-zA-Z0-9]+", "_", label)
    return key.lower().strip("_")


_CUE_LABEL_MAP = {
    "opening_visual": "opening_visual",
    "concept_graphic": "concept_graphic",
    "screen_demonstration": "screen_demonstration",
    "prediction_pause": "prediction_pause",
    "debugging_segment": "debugging_segment",
    "practice_handoff": "practice_handoff",
    "solution_review_clip": "solution_review_clip",
    # Alternate spellings that may appear
    "solution_review": "solution_review_clip",
    "solution_clip": "solution_review_clip",
}

# ---------------------------------------------------------------------------
# Core parser
# ---------------------------------------------------------------------------

def _parse_document(doc: Document, source_file: str, manifest_entry: dict | None) -> dict:
    """Walk the document body once, building the lesson_pack dict."""

    # --- seed pack with defaults ----------------------------------------
    pack: dict = {
        "lesson_id": "",
        "title": "",
        "course": "",
        "week": None,
        "day": None,
        "estimated_minutes": "",
        "objective": "",
        "deliverable": "",
        "starter_asset": "",
        "solution_asset": "",
        "source_file": source_file,
        "lesson_purpose": "",
        "learning_outcomes": [],
        "prerequisites": [],
        "lesson_flow": [],
        "teaching_script": {
            "part_a_opening": [],
            "part_b_concepts": [],
            "part_c_demo": {"language": "", "code": "", "context": []},
            "part_d_guided": [],
            "part_e_debug": {"scenario": "", "record_fields": []},
            "part_f_check": "",
        },
        "independent_task": {"deliverable": "", "conditions": []},
        "review_checklist": [],
        "assessment": {"summary": "", "rubric": []},
        "common_errors": [],
        "knowledge_check": [],
        "glossary": [],
        "production_cues": {
            "opening_visual": "",
            "concept_graphic": "",
            "screen_demonstration": "",
            "prediction_pause": "",
            "debugging_segment": "",
            "practice_handoff": "",
            "solution_review_clip": "",
        },
        "production_assets": [],
        "end_of_lesson_record": [],
        "validation": {
            "structure_complete": True,
            "blocker_count": 0,
            "blockers": [],
        },
    }

    # --- state machine ---------------------------------------------------
    current_h1: str = ""          # normalised H1 section name (lower, no number)
    current_h2: str = ""          # 'part_a' … 'part_f'
    current_h3_concept: str = ""  # concept name under Part B

    # Helpers for Part B concept accumulation
    _concept_buf: dict = {}  # {"name": ..., "definition": ..., "instructor_prompt": ""}

    def _flush_concept():
        """Push buffered concept into the pack."""
        nonlocal _concept_buf
        if _concept_buf.get("name"):
            pack["teaching_script"]["part_b_concepts"].append(dict(_concept_buf))
        _concept_buf = {}

    # Helpers for knowledge-check Q&A
    _kc_pending_q: str = ""

    # Helpers for common errors
    _ce_pending_error: str = ""

    # --- document-level metadata (before first H1) -----------------------
    # We read the first few paragraphs for Title / course / week-day
    header_done = False

    def _handle_metadata(para: Paragraph):
        nonlocal header_done
        style = _style(para)
        text = para.text.strip()
        if not text:
            return
        if style == "Title":
            # 'L001: How the Web Works…'
            m = re.match(r"(L\d+)\s*:\s*(.+)", text)
            if m:
                pack["lesson_id"] = m.group(1)
                pack["title"] = m.group(2).strip()
        elif style == "Normal":
            if not pack["course"]:
                # First Normal after Title = course name
                pack["course"] = text
            elif pack["week"] is None:
                # 'Week 1 | Day 1 | Suggested learning time: 90–120 minutes'
                wm = re.search(r"Week\s+(\d+)", text, re.I)
                dm = re.search(r"Day\s+(\d+)", text, re.I)
                em = re.search(r"(\d+[–\-]\d+)\s*minutes", text, re.I)
                if wm:
                    pack["week"] = int(wm.group(1))
                if dm:
                    pack["day"] = int(dm.group(1))
                if em:
                    pack["estimated_minutes"] = em.group(1)

    # --- section dispatch ------------------------------------------------

    def _h1_key(text: str) -> str:
        """Normalise an H1 heading to a lookup key."""
        return _strip_number(text).lower().strip()

    H1_MAP = {
        "lesson purpose": "lesson_purpose",
        "learning outcomes": "learning_outcomes",
        "prerequisites and preparation": "prerequisites",
        "suggested lesson flow": "lesson_flow",
        "detailed teaching script": "teaching_script",
        "independent learner task": "independent_task",
        "code/design review checklist": "review_checklist",
        "assessment and answer standard": "assessment",
        "common errors and instructor responses": "common_errors",
        "knowledge check with answers": "knowledge_check",
        "glossary": "glossary",
        "audiovisual production script and cues": "production_cues",
        "required production assets": "production_assets",
        "end-of-lesson record": "end_of_lesson_record",
    }

    H2_MAP = {
        "part a": "part_a",
        "part b": "part_b",
        "part c": "part_c",
        "part d": "part_d",
        "part e": "part_e",
        "part f": "part_f",
    }

    def _h2_key(text: str) -> str:
        # 'Part A - Opening and retrieval' → 'part_a'
        m = re.match(r"part\s+([a-f])", text, re.I)
        if m:
            return f"part_{m.group(1).lower()}"
        return ""

    # Iterate body elements in document order
    body_children = list(doc.element.body.iterchildren())
    idx = 0

    while idx < len(body_children):
        child = body_children[idx]
        tag = child.tag.split("}")[-1]

        if tag == "p":
            para = Paragraph(child, doc)
            style = _style(para)
            text = para.text.strip()

            # --- pre-H1 metadata ----------------------------------------
            if not current_h1 and style in ("Normal", "Title"):
                _handle_metadata(para)
                idx += 1
                continue

            # --- H1 heading ---------------------------------------------
            if _is_heading(para, 1):
                _flush_concept()
                current_h1 = _h1_key(text)
                current_h2 = ""
                current_h3_concept = ""
                idx += 1
                continue

            # --- H2 heading ---------------------------------------------
            if _is_heading(para, 2):
                _flush_concept()
                current_h2 = _h2_key(text)
                current_h3_concept = ""
                idx += 1
                continue

            # --- H3 heading (concepts in Part B) ------------------------
            if _is_heading(para, 3):
                _flush_concept()
                current_h3_concept = text
                _concept_buf = {"name": text, "definition": "", "instructor_prompt": ""}
                idx += 1
                continue

            # --- dispatch by current section ----------------------------
            if not text:
                idx += 1
                continue

            sec = H1_MAP.get(current_h1, current_h1)

            # ---- Lesson purpose ----------------------------------------
            if current_h1 == "lesson purpose":
                if pack["lesson_purpose"]:
                    pack["lesson_purpose"] += " " + text
                else:
                    pack["lesson_purpose"] = text

            # ---- Learning outcomes -------------------------------------
            elif current_h1 == "learning outcomes":
                if style == "List Bullet":
                    pack["learning_outcomes"].append(text)

            # ---- Prerequisites -----------------------------------------
            elif current_h1 == "prerequisites and preparation":
                if style == "List Bullet":
                    pack["prerequisites"].append(text)

            # ---- Teaching script ---------------------------------------
            elif current_h1 == "detailed teaching script":
                h2 = current_h2

                # Part A
                if h2 == "part_a":
                    # Strip the "Suggested instructor narration:" label line –
                    # it is an authoring note, not content to narrate.
                    if re.match(r"suggested instructor narration\s*:", text, re.I):
                        pass  # skip the label
                    else:
                        # Strip surrounding quotes from quoted narration blocks.
                        clean = text.strip('"').strip()
                        if clean:
                            pack["teaching_script"]["part_a_opening"].append(clean)

                # Part B – concepts (H3-driven)
                elif h2 == "part_b":
                    if current_h3_concept:
                        if text.lower().startswith("instructor prompt:"):
                            prompt = re.sub(r"(?i)^instructor prompt:\s*", "", text).strip()
                            _concept_buf["instructor_prompt"] = prompt
                        elif not _concept_buf.get("definition"):
                            _concept_buf["definition"] = text

                # Part C – demo
                elif h2 == "part_c":
                    if style == "CodeBlock":
                        pack["teaching_script"]["part_c_demo"]["code"] = text
                    else:
                        # Look for language hint
                        lang_m = re.search(r"Reference demonstration\s*\((\w+)\)", text, re.I)
                        if lang_m:
                            pack["teaching_script"]["part_c_demo"]["language"] = lang_m.group(1).lower()
                        pack["teaching_script"]["part_c_demo"]["context"].append(text)

                # Part D – guided steps
                elif h2 == "part_d":
                    if style == "List Number":
                        pack["teaching_script"]["part_d_guided"].append(text)

                # Part E – debug lab
                elif h2 == "part_e":
                    if style == "List Bullet":
                        pack["teaching_script"]["part_e_debug"]["record_fields"].append(text)
                    else:
                        # Normal paragraphs = scenario description
                        sc = pack["teaching_script"]["part_e_debug"]["scenario"]
                        if sc:
                            pack["teaching_script"]["part_e_debug"]["scenario"] = sc + " " + text
                        else:
                            pack["teaching_script"]["part_e_debug"]["scenario"] = text

                # Part F – check for understanding
                elif h2 == "part_f":
                    cf = pack["teaching_script"]["part_f_check"]
                    if cf:
                        pack["teaching_script"]["part_f_check"] = cf + " " + text
                    else:
                        pack["teaching_script"]["part_f_check"] = text

            # ---- Independent learner task ------------------------------
            elif current_h1 == "independent learner task":
                if style == "List Bullet":
                    pack["independent_task"]["conditions"].append(text)
                elif style == "Normal" and not text.lower().startswith("condition"):
                    # First Normal = deliverable; subsequent = more deliverable text
                    d = pack["independent_task"]["deliverable"]
                    if d:
                        pack["independent_task"]["deliverable"] = d + " " + text
                    else:
                        pack["independent_task"]["deliverable"] = text
                    # Also set top-level deliverable if not yet set
                    if not pack["deliverable"]:
                        pack["deliverable"] = pack["independent_task"]["deliverable"]

            # ---- Review checklist --------------------------------------
            elif current_h1 == "code/design review checklist":
                if style == "List Bullet":
                    pack["review_checklist"].append(text)

            # ---- Assessment --------------------------------------------
            elif current_h1 == "assessment and answer standard":
                if style == "Normal":
                    s = pack["assessment"]["summary"]
                    pack["assessment"]["summary"] = (s + " " + text).strip() if s else text

            # ---- Common errors -----------------------------------------
            elif current_h1 == "common errors and instructor responses":
                nonlocal_error_key = text  # just the text
                if text.lower().startswith("common error:"):
                    _ce_pending_error = re.sub(r"(?i)^common error:\s*", "", text).strip()
                elif text.lower().startswith("instructor response:"):
                    response = re.sub(r"(?i)^instructor response:\s*", "", text).strip()
                    pack["common_errors"].append({"error": _ce_pending_error, "response": response})
                    _ce_pending_error = ""

            # ---- Knowledge check ---------------------------------------
            elif current_h1 == "knowledge check with answers":
                nonlocal_q = text
                if text.lower().startswith("answer:"):
                    answer = re.sub(r"(?i)^answer:\s*", "", text).strip()
                    pack["knowledge_check"].append({"question": _kc_pending_q, "answer": answer})
                    _kc_pending_q = ""
                else:
                    # Lines starting with a number are questions
                    _kc_pending_q = re.sub(r"^\d+\.\s*", "", text).strip()

            # ---- Glossary ----------------------------------------------
            elif current_h1 == "glossary":
                if style == "Normal" and ":" in text:
                    term, _, definition = text.partition(":")
                    pack["glossary"].append({"term": term.strip(), "definition": definition.strip()})

            # ---- Production cues ---------------------------------------
            elif current_h1 == "audiovisual production script and cues":
                if style == "Normal" and ":" in text:
                    label, _, content = text.partition(":")
                    key = _normalise_cue_key(label)
                    mapped = _CUE_LABEL_MAP.get(key, key)
                    if mapped in pack["production_cues"]:
                        pack["production_cues"][mapped] = content.strip()

            # ---- Production assets -------------------------------------
            elif current_h1 == "required production assets":
                if style == "List Bullet":
                    pack["production_assets"].append(text)
                    # Extract starter / solution asset references
                    m_start = re.search(r"Starter[^:]*:\s*(\S+)", text, re.I)
                    m_sol = re.search(r"Solution[^:]*:\s*(\S+)", text, re.I)
                    if m_start and not pack["starter_asset"]:
                        pack["starter_asset"] = m_start.group(1)
                    if m_sol and not pack["solution_asset"]:
                        pack["solution_asset"] = m_sol.group(1)

            # ---- End-of-lesson record ----------------------------------
            elif current_h1 == "end-of-lesson record":
                if style == "List Bullet":
                    pack["end_of_lesson_record"].append(text)

            idx += 1

        elif tag == "tbl":
            tbl = Table(child, doc)

            if current_h1 == "suggested lesson flow":
                # Row 0 = headers, rows 1+ = data
                for row in tbl.rows[1:]:
                    cells = row.cells
                    if len(cells) >= 3:
                        pack["lesson_flow"].append({
                            "segment": cells[0].text.strip(),
                            "suggested_time": cells[1].text.strip(),
                            "evidence": cells[2].text.strip(),
                        })

            elif current_h1 == "assessment and answer standard":
                for row in tbl.rows[1:]:
                    cells = row.cells
                    if len(cells) >= 3:
                        try:
                            pts = int(cells[1].text.strip())
                        except ValueError:
                            pts = cells[1].text.strip()
                        pack["assessment"]["rubric"].append({
                            "criterion": cells[0].text.strip(),
                            "points": pts,
                            "evidence": cells[2].text.strip(),
                        })

            idx += 1
        else:
            idx += 1

    # Flush any in-progress concept
    _flush_concept()

    # --- merge manifest_entry -------------------------------------------
    if manifest_entry:
        me = manifest_entry
        if not pack["lesson_id"] and me.get("lesson_id"):
            pack["lesson_id"] = me["lesson_id"]
        if not pack["title"] and me.get("title"):
            pack["title"] = me["title"]
        if not pack["course"] and me.get("course"):
            pack["course"] = me["course"]
        if pack["week"] is None and me.get("week"):
            pack["week"] = int(me["week"])
        if pack["day"] is None and me.get("day"):
            pack["day"] = int(me["day"])
        if not pack["estimated_minutes"] and me.get("estimated_minutes"):
            pack["estimated_minutes"] = me["estimated_minutes"]
        if not pack["objective"] and me.get("objective"):
            pack["objective"] = me["objective"]
        if not pack["deliverable"] and me.get("deliverable"):
            pack["deliverable"] = me["deliverable"]
        if not pack["starter_asset"] and me.get("starter_asset"):
            pack["starter_asset"] = me["starter_asset"]
        if not pack["solution_asset"] and me.get("solution_asset"):
            pack["solution_asset"] = me["solution_asset"]
        if not pack["source_file"] and me.get("file"):
            pack["source_file"] = me["file"]

    # --- repair known cross-topic glossary contamination ----------------
    source_repairs = []
    if str(pack.get("lesson_id", "")).upper() == "L001":
        for concept in pack.get("teaching_script", {}).get("part_b_concepts", []):
            key = re.sub(r"\s+", " ", str(concept.get("name", "")).strip()).casefold()
            replacement = _L001_CONCEPT_DEFINITIONS.get(key)
            if replacement and concept.get("definition") != replacement:
                concept["definition"] = replacement
                source_repairs.append(f"Replaced cross-topic definition for '{concept.get('name', key)}'.")
        glossary_by_term = {entry.get("term", "").strip().casefold(): entry
                            for entry in pack.get("glossary", [])}
        for term, replacement in _L001_CONCEPT_DEFINITIONS.items():
            entry = glossary_by_term.get(term)
            if entry and entry.get("definition") != replacement:
                entry["definition"] = replacement
                source_repairs.append(f"Replaced cross-topic glossary entry for '{entry.get('term', term)}'.")

    pack["source_repairs"] = source_repairs

    # --- run validation -------------------------------------------------
    pack["validation"] = _build_validation(pack)
    pack["validation"]["review_flags"].extend(source_repairs)

    return pack


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def validate_pack(pack: dict) -> list[str]:
    """Re-run validation rules; return list of blocker messages."""
    blockers: list[str] = []

    # Rule 1 & 2: concept definitions
    for concept in pack.get("teaching_script", {}).get("part_b_concepts", []):
        defn = concept.get("definition", "")
        name = concept.get("name", "<unnamed>")
        for phrase in _BOILERPLATE:
            if phrase in defn:
                blockers.append(
                    f"Concept '{name}': definition contains boilerplate placeholder "
                    f"({phrase!r})"
                )
                break
        else:
            if _word_count(defn) < 10:
                blockers.append(
                    f"Concept '{name}': definition is empty or under 10 words"
                )

    # Rule 3: demo code
    if not pack.get("teaching_script", {}).get("part_c_demo", {}).get("code", "").strip():
        blockers.append("part_c_demo.code is empty")

    # Rule 4: deliverable
    if not pack.get("deliverable", "").strip():
        blockers.append("deliverable is empty")

    # Rule 5: lesson_flow
    if len(pack.get("lesson_flow", [])) < 5:
        blockers.append(
            f"lesson_flow has only {len(pack.get('lesson_flow', []))} segments "
            f"(minimum 5 required)"
        )

    # Rule 6: glossary definitions
    for entry in pack.get("glossary", []):
        if not entry.get("definition", "").strip():
            blockers.append(
                f"Glossary term '{entry.get('term', '<unnamed>')}' has an empty definition"
            )

    # A generic production instruction is not a usable debugging lesson.
    debug_scenario = str(pack.get("teaching_script", {}).get("part_e_debug", {}).get("scenario", ""))
    if (re.search(r"\bintroduce a .*? defect\b", debug_scenario, re.I)
            or re.search(r"\bthe learner must show the failing\b", debug_scenario, re.I)) \
            and resolve_debug_case(pack) is None \
            and resolve_authored_debug_guide(pack) is None:
        blockers.append(
            "part_e_debug.scenario is a generic instructor direction; provide a specific, reproducible failure and its observable symptom"
        )

    return blockers


def _build_validation(pack: dict) -> dict:
    blockers = validate_pack(pack)
    glossary_flags = []
    for entry in pack.get("glossary", []):
        definition = str(entry.get("definition", ""))
        if any(phrase.casefold() in definition.casefold() for phrase in _BOILERPLATE):
            glossary_flags.append(
                f"Glossary entry '{entry.get('term', '<unnamed>')}' is generic and will be omitted from learner definition cards."
            )
    debug_case = resolve_debug_case(pack)
    if debug_case:
        glossary_flags.append(
            f"Lesson-specific debugging exercise selected: {debug_case['title']}. "
            "It is an illustrative case grounded in this lesson's demo; review its example against the starter project."
        )
    else:
        authored_guide = resolve_authored_debug_guide(pack)
        if authored_guide:
            glossary_flags.append(
                f"Source-matched debugging storyboard selected: {authored_guide['title']}. "
                "The scene will use the lesson's authored investigation steps and ask the learner to verify the exact repair in the project."
            )
    return {
        "structure_complete": len(blockers) == 0,
        "blocker_count": len(blockers),
        "blockers": blockers,
        "review_flags": glossary_flags,
    }


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def parse_manuscript(
    docx_path: Union[str, Path],
    manifest_entry: dict | None = None,
) -> dict:
    """Parse a manuscript .docx and return a lesson_pack dict.

    manifest_entry: optional dict from 00_manifest.json to merge metadata.
    Always returns a dict. Check result['validation']['blocker_count'] == 0
    before building.
    """
    docx_path = Path(docx_path)
    # Build a source_file relative-ish path from the last two parts
    # e.g. 'CL01_Web_Development_Foundations/L001_...docx'
    try:
        source_file = str(docx_path.parent.name + "/" + docx_path.name)
    except Exception:
        source_file = str(docx_path)

    doc = Document(str(docx_path))
    return _parse_document(doc, source_file, manifest_entry)


def parse_manuscript_bytes(
    data: bytes,
    manifest_entry: dict | None = None,
) -> dict:
    """Same as parse_manuscript but accepts raw docx bytes (for upload handling)."""
    doc = Document(io.BytesIO(data))
    source_file = manifest_entry.get("file", "") if manifest_entry else ""
    return _parse_document(doc, source_file, manifest_entry)


def load_library(
    manuscripts_root: Union[str, Path],
    manifest_path: Union[str, Path, None] = None,
) -> dict[str, dict]:
    """Load all manuscripts from a folder tree.

    manuscripts_root: folder containing course subfolders (CL01_..., CL02_..., etc.)
    manifest_path: optional 00_manifest.json path; auto-discovered if None.
    Returns dict mapping lesson_id -> lesson_pack.
    """
    root = Path(manuscripts_root)

    # Load manifest for metadata merge
    manifest_by_file: dict[str, dict] = {}
    if manifest_path is None:
        candidate = root / "00_manifest.json"
        if candidate.exists():
            manifest_path = candidate
    if manifest_path and Path(manifest_path).exists():
        with open(manifest_path, encoding="utf-8") as f:
            entries = json.load(f)
        for entry in entries:
            # Key by relative file path as stored in manifest
            if "file" in entry:
                manifest_by_file[entry["file"]] = entry
            if "lesson_id" in entry:
                manifest_by_file[entry["lesson_id"]] = entry

    library: dict[str, dict] = {}
    for course_dir in sorted(root.iterdir()):
        if not course_dir.is_dir():
            continue
        # Only process CL* and CAP* subfolders
        name = course_dir.name
        if not (name.startswith("CL") or name.startswith("CAP")):
            continue
        for docx_file in sorted(course_dir.glob("*.docx")):
            rel = f"{course_dir.name}/{docx_file.name}"
            manifest_entry = manifest_by_file.get(rel)
            # Also try by lesson_id extracted from filename
            lid_m = re.match(r"(L\d+|CAP\d+)", docx_file.name, re.I)
            if manifest_entry is None and lid_m:
                manifest_entry = manifest_by_file.get(lid_m.group(1).upper())

            try:
                pack = parse_manuscript(docx_file, manifest_entry)
            except Exception as exc:
                # Return a stub with error info so callers see every lesson
                lesson_id = lid_m.group(1).upper() if lid_m else docx_file.stem
                pack = {
                    "lesson_id": lesson_id,
                    "source_file": rel,
                    "validation": {
                        "structure_complete": False,
                        "blocker_count": 1,
                        "blockers": [f"Parse error: {exc}"],
                    },
                }

            lesson_id = pack.get("lesson_id") or docx_file.stem
            library[lesson_id] = pack

    return library


def default_library_root() -> Path | None:
    """Return the manuscript library root from AIVIDEO_MANUSCRIPTS_DIR env var,
    or None if not set / path does not exist."""
    env = os.environ.get("AIVIDEO_MANUSCRIPTS_DIR", "").strip()
    if env:
        p = Path(env)
        if p.is_dir():
            return p
    return None


# ---------------------------------------------------------------------------
# Self-test
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import sys

    SINGLE = (
        r"C:\Users\User\Downloads\boame"
        r"\Mayoba_CodeLaunch_130_Full_Lesson_Manuscripts_v1.0"
        r"\CL01_Web_Development_Foundations"
        r"\L001_How_the_Web_Works_VS_Code_Files_Terminal.docx"
    )

    LIBRARY_ROOT = (
        r"C:\Users\User\Downloads\boame"
        r"\Mayoba_CodeLaunch_130_Full_Lesson_Manuscripts_v1.0"
    )

    # 1. Single lesson
    print("=" * 60)
    print("SINGLE LESSON PARSE")
    print("=" * 60)
    pack = parse_manuscript(SINGLE)

    print(f"lesson_id      : {pack['lesson_id']}")
    print(f"title          : {pack['title']}")
    concepts = pack["teaching_script"]["part_b_concepts"]
    print(f"concepts count : {len(concepts)}")
    code = pack["teaching_script"]["part_c_demo"]["code"]
    first_line = code.split("\n")[0] if code else "<empty>"
    print(f"demo code[0]   : {first_line}")
    cue_keys = list(pack["production_cues"].keys())
    print(f"production_cues: {cue_keys}")
    print(f"blocker_count  : {pack['validation']['blocker_count']}")
    if pack["validation"]["blockers"]:
        for b in pack["validation"]["blockers"]:
            print(f"  BLOCKER: {b}")

    # 2. Full library
    print()
    print("=" * 60)
    print("FULL LIBRARY LOAD")
    print("=" * 60)
    library = load_library(LIBRARY_ROOT)
    total = len(library)
    with_blockers = {lid: p for lid, p in library.items() if p["validation"]["blocker_count"] > 0}
    print(f"Total parsed   : {total}")
    print(f"With blockers  : {len(with_blockers)}")

    if with_blockers:
        first_blocked_id = next(iter(with_blockers))
        first_blocked = with_blockers[first_blocked_id]
        print(f"\nFirst lesson with blockers: {first_blocked_id}")
        for b in first_blocked["validation"]["blockers"][:5]:
            print(f"  - {b}")
        if first_blocked["validation"]["blocker_count"] > 5:
            remaining = first_blocked["validation"]["blocker_count"] - 5
            print(f"  … and {remaining} more")
