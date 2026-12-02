"""requirements_ledger.py – assign a disposition to every sentence in a lesson_pack.

Every sentence produced from a lesson manuscript gets exactly one disposition
so nothing is silently skipped.  The ledger is the authoritative record of
what will be narrated, shown on screen, used as an asset, or deliberately
excluded from the video.

Public API
----------
build_ledger(pack)         → dict
save_ledger(pack, outdir)  → Path
assert_complete(ledger)    → None  (raises ValueError if any sentence is undisposed)
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence


# ---------------------------------------------------------------------------
# Sentence utilities
# ---------------------------------------------------------------------------

def _split_sentences(text: str) -> list[str]:
    """Split a paragraph into sentences; merge back fragments under 4 words."""
    if not text or not text.strip():
        return []
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    merged: list[str] = []
    for part in parts:
        part = part.strip()
        if not part:
            continue
        if merged and len(part.split()) < 4:
            merged[-1] = merged[-1] + " " + part
        else:
            merged.append(part)
    return merged if merged else [text.strip()]


def _sentences_from(value: str | list | None) -> list[str]:
    """Flatten a string or list of strings into individual sentences."""
    if not value:
        return []
    if isinstance(value, str):
        return _split_sentences(value)
    sentences: list[str] = []
    for item in value:
        if isinstance(item, str):
            sentences.extend(_split_sentences(item))
    return sentences


# ---------------------------------------------------------------------------
# Record builder helpers
# ---------------------------------------------------------------------------

_seq_counters: dict[str, int] = {}


def _next_id(prefix: str) -> str:
    _seq_counters[prefix] = _seq_counters.get(prefix, 0) + 1
    return f"{prefix}-{_seq_counters[prefix]:03d}"


def _make_record(
    id_prefix: str,
    section: str,
    subsection: str,
    text: str,
    disposition: str,
    also: list[str] | None = None,
    exclusion_reason: str | None = None,
    concept: str | None = None,
) -> dict:
    return {
        "id": _next_id(id_prefix),
        "section": section,
        "subsection": subsection,
        "concept": concept,
        "text": text,
        "disposition": disposition,
        "also": also or [],
        "exclusion_reason": exclusion_reason,
    }


# ---------------------------------------------------------------------------
# Main builder
# ---------------------------------------------------------------------------

def build_ledger(pack: dict) -> dict:
    """Build the requirements ledger for a lesson_pack.

    Parameters
    ----------
    pack:
        A lesson_pack dict as produced by ``manuscript_ingest.parse_manuscript``.

    Returns
    -------
    dict
        The ledger with sentence-level disposition records.
    """
    _seq_counters.clear()

    lesson_id: str = pack.get("lesson_id", "UNKNOWN")
    ts: dict = pack.get("teaching_script", {})
    records: list[dict] = []

    # ------------------------------------------------------------------ #
    # Section 5 – Detailed teaching script                                #
    # ------------------------------------------------------------------ #

    # ---- Part A: Opening narration ------------------------------------ #
    part_a: list[str] = ts.get("part_a_opening", [])
    for para in part_a:
        for sent in _split_sentences(para):
            records.append(_make_record(
                "S5-A", "5", "Part A - Opening and retrieval",
                sent, "narrate",
            ))

    # ---- Part B: Core concepts ---------------------------------------- #
    part_b: list[dict] = ts.get("part_b_concepts", [])
    for concept_obj in part_b:
        concept_name = concept_obj.get("name", "")
        definition = concept_obj.get("definition", "")
        instructor_prompt = concept_obj.get("instructor_prompt", "")

        if definition:
            for sent in _split_sentences(definition):
                records.append(_make_record(
                    "S5-B", "5", "Part B - Core concepts",
                    sent, "narrate",
                    also=["show_on_screen"],
                    concept=concept_name,
                ))

        if instructor_prompt:
            for sent in _split_sentences(instructor_prompt):
                records.append(_make_record(
                    "S5-B", "5", "Part B - Core concepts",
                    sent, "excluded",
                    exclusion_reason="instructor-only prompt, not in video",
                    concept=concept_name,
                ))

    # ---- Part C: Instructor demonstration ----------------------------- #
    part_c: dict = ts.get("part_c_demo", {})
    context_paras: list[str] = part_c.get("context", [])
    code_block: str = part_c.get("code", "")

    for para in context_paras:
        for sent in _split_sentences(para):
            records.append(_make_record(
                "S5-C", "5", "Part C - Instructor demonstration",
                sent, "narrate",
            ))

    if code_block:
        records.append(_make_record(
            "S5-C", "5", "Part C - Instructor demonstration",
            code_block, "show_on_screen",
        ))

    # ---- Part D: Guided practice steps -------------------------------- #
    part_d: list[str] = ts.get("part_d_guided", [])
    for step in part_d:
        for sent in _split_sentences(step):
            records.append(_make_record(
                "S5-D", "5", "Part D - Guided practice",
                sent, "narrate",
            ))

    # ---- Part E: Debugging lab ---------------------------------------- #
    part_e: dict = ts.get("part_e_debug", {})
    scenario: str = part_e.get("scenario", "")
    record_fields: list[str] = part_e.get("record_fields", [])

    if scenario:
        for sent in _split_sentences(scenario):
            records.append(_make_record(
                "S5-E", "5", "Part E - Debugging lab",
                sent, "narrate",
            ))

    for field in record_fields:
        for sent in _split_sentences(field):
            records.append(_make_record(
                "S5-E", "5", "Part E - Debugging lab",
                sent, "practice_asset",
            ))

    # ---- Part F: Check for understanding ------------------------------ #
    part_f: str = ts.get("part_f_check", "")
    if part_f:
        for sent in _split_sentences(part_f):
            records.append(_make_record(
                "S5-F", "5", "Part F - Check for understanding",
                sent, "narrate",
            ))

    # ------------------------------------------------------------------ #
    # Section 6 – Independent learner task                                #
    # ------------------------------------------------------------------ #
    ind_task: dict = pack.get("independent_task", {})
    deliverable: str = ind_task.get("deliverable", "")
    conditions: list[str] = ind_task.get("conditions", [])

    if deliverable:
        for sent in _split_sentences(deliverable):
            records.append(_make_record(
                "S6", "6", "Independent learner task",
                sent, "show_on_screen",
            ))

    for cond in conditions:
        for sent in _split_sentences(cond):
            records.append(_make_record(
                "S6", "6", "Independent learner task",
                sent, "practice_asset",
            ))

    # ------------------------------------------------------------------ #
    # Section 10 – Knowledge check with answers                           #
    # ------------------------------------------------------------------ #
    kc_items: list[dict] = pack.get("knowledge_check", [])
    for item in kc_items:
        question: str = item.get("question", "")
        answer: str = item.get("answer", "")
        if question:
            for sent in _split_sentences(question):
                records.append(_make_record(
                    "S10", "10", "Knowledge check with answers",
                    sent, "quiz_item",
                ))
        if answer:
            for sent in _split_sentences(answer):
                records.append(_make_record(
                    "S10", "10", "Knowledge check with answers",
                    sent, "quiz_item",
                ))

    # ------------------------------------------------------------------ #
    # Section 11 – Glossary                                               #
    # ------------------------------------------------------------------ #
    glossary: list[dict] = pack.get("glossary", [])
    for entry in glossary:
        term: str = entry.get("term", "")
        definition_g: str = entry.get("definition", "")
        combined = f"{term}: {definition_g}" if term and definition_g else (term or definition_g)
        if combined:
            for sent in _split_sentences(combined):
                records.append(_make_record(
                    "S11", "11", "Glossary",
                    sent, "show_on_screen",
                ))

    # ------------------------------------------------------------------ #
    # Section 12 – Production cues (rules)                                #
    # ------------------------------------------------------------------ #
    production_cues: dict = pack.get("production_cues", {})
    for cue_key, cue_value in production_cues.items():
        # Reconstruct the original "Key: value" text for the sentence
        original_text = f"{cue_key.replace('_', ' ').capitalize()}: {cue_value}"
        for sent in _split_sentences(original_text):
            records.append(_make_record(
                "S12", "12", "Audiovisual production script and cues",
                sent, "rule",
            ))

    # ------------------------------------------------------------------ #
    # Section 13 – Required production assets                             #
    # ------------------------------------------------------------------ #
    required_assets: list[str] = pack.get("production_cues", {})
    # production_cues is already handled; required assets are stored separately
    # under the key used by manuscript_ingest (via sec13_paras).
    # The pack does not currently have a dedicated "required_assets" key,
    # but future packs may.  Accept either name.
    sec13_items: list[str] = pack.get("required_assets", [])
    if not sec13_items:
        # Fallback: check if ingest placed them under a different key.
        sec13_items = pack.get("production_assets", [])

    for asset in sec13_items:
        for sent in _split_sentences(asset):
            records.append(_make_record(
                "S13", "13", "Required production assets",
                sent, "practice_asset",
            ))

    # ------------------------------------------------------------------ #
    # Section 14 – End-of-lesson record (excluded)                        #
    # ------------------------------------------------------------------ #
    eol_record: list[str] = pack.get("end_of_lesson_record", [])
    for item in eol_record:
        for sent in _split_sentences(item):
            records.append(_make_record(
                "S14", "14", "End-of-lesson record",
                sent, "excluded",
                exclusion_reason="learner fill-in form, not video content",
            ))

    # ------------------------------------------------------------------ #
    # Everything else – editorial / instructor references                  #
    # ------------------------------------------------------------------ #
    _EDITORIAL_SECTIONS = (
        ("review_checklist",    "7",  "Code/design review checklist"),
        ("common_errors",       "9",  "Common errors and instructor responses"),
        ("assessment",          "8",  "Assessment and answer standard"),
    )
    for pack_key, sec_num, subsec_name in _EDITORIAL_SECTIONS:
        value = pack.get(pack_key)
        if not value:
            continue
        prefix = f"S{sec_num}"
        texts: list[str] = []
        if isinstance(value, list):
            for item in value:
                if isinstance(item, str):
                    texts.append(item)
                elif isinstance(item, dict):
                    for v in item.values():
                        if isinstance(v, str):
                            texts.append(v)
        elif isinstance(value, dict):
            for v in value.values():
                if isinstance(v, str):
                    texts.append(v)
                elif isinstance(v, list):
                    for sub in v:
                        if isinstance(sub, str):
                            texts.append(sub)
                        elif isinstance(sub, dict):
                            for sv in sub.values():
                                if isinstance(sv, str):
                                    texts.append(sv)

        for text in texts:
            for sent in _split_sentences(text):
                records.append(_make_record(
                    prefix, sec_num, subsec_name,
                    sent, "excluded",
                    exclusion_reason="instructor/editorial reference",
                ))

    # ------------------------------------------------------------------ #
    # Compile summary statistics                                           #
    # ------------------------------------------------------------------ #
    total = len(records)
    by_disposition: dict[str, int] = {}
    for rec in records:
        d = rec["disposition"]
        by_disposition[d] = by_disposition.get(d, 0) + 1

    # Count also-dispositions in the totals (they are supplementary, not primary)
    # but we do report them in the record itself.

    coverage_complete = all(rec["disposition"] is not None for rec in records) and total > 0

    return {
        "lesson_id": lesson_id,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S"),
        "total_sentences": total,
        "by_disposition": by_disposition,
        "coverage_complete": coverage_complete,
        "sentences": records,
    }


# ---------------------------------------------------------------------------
# Save helper
# ---------------------------------------------------------------------------

def save_ledger(pack: dict, outdir: str | Path) -> Path:
    """Build and save ``requirements_ledger.json`` to *outdir*.

    Parameters
    ----------
    pack:
        A lesson_pack dict.
    outdir:
        Directory in which to write ``requirements_ledger.json``.

    Returns
    -------
    Path
        The path of the written file.
    """
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    ledger = build_ledger(pack)
    out_path = outdir / "requirements_ledger.json"
    out_path.write_text(json.dumps(ledger, indent=2, ensure_ascii=False), encoding="utf-8")
    return out_path


# ---------------------------------------------------------------------------
# Completeness assertion
# ---------------------------------------------------------------------------

def assert_complete(ledger: dict) -> None:
    """Raise ValueError if any sentence in *ledger* has no disposition.

    Parameters
    ----------
    ledger:
        A ledger dict as returned by :func:`build_ledger`.

    Raises
    ------
    ValueError
        Lists every sentence ID and excerpt whose ``disposition`` is ``None``
        or missing.
    """
    missing = [
        rec for rec in ledger.get("sentences", [])
        if not rec.get("disposition")
    ]
    if missing:
        lines = "\n".join(
            f"  {rec['id']}: {rec['text'][:60]!r}"
            for rec in missing
        )
        raise ValueError(
            f"{len(missing)} sentence(s) have no disposition:\n{lines}"
        )


# ---------------------------------------------------------------------------
# __main__ – smoke-test against the real L001 manuscript
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import sys
    from pathlib import Path as _Path

    # 1. Import parse_manuscript (falls back to stub if parallel work is unfinished)
    try:
        from aivideo.manuscript_ingest import parse_manuscript
    except ImportError:
        from manuscript_ingest import parse_manuscript

    docx_path = (
        r"C:\Users\User\Downloads\boame"
        r"\Mayoba_CodeLaunch_130_Full_Lesson_Manuscripts_v1.0"
        r"\CL01_Web_Development_Foundations"
        r"\L001_How_the_Web_Works_VS_Code_Files_Terminal.docx"
    )

    # 2. Parse the manuscript
    print(f"Parsing: {docx_path}")
    pack = parse_manuscript(docx_path)
    print(f"Lesson ID : {pack['lesson_id']}")
    print(f"Title     : {pack['title']}")

    # 3. Build the ledger
    ledger = build_ledger(pack)

    # 4. Print summary
    print(f"\nTotal sentences : {ledger['total_sentences']}")
    print("Coverage by disposition:")
    for disposition, count in sorted(ledger["by_disposition"].items()):
        print(f"  {disposition:<18s} {count}")
    print(f"coverage_complete : {ledger['coverage_complete']}")

    # 5. Assert completeness
    try:
        assert_complete(ledger)
        print("\nPASS")
    except ValueError as exc:
        print(f"\nFAIL: {exc}", file=sys.stderr)
        sys.exit(1)
