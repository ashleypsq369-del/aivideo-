"""Read and review the installed CodeLaunch lesson manuscripts."""
from functools import lru_cache
from io import BytesIO
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile

from docx import Document
from docx.text.paragraph import Paragraph

ARCHIVE = Path(__file__).resolve().parents[1] / "curriculum" / "manuscripts" / "boame.zip"
GENERIC = (
    "is treated as a practical design or implementation concept",
    "the emphasis is on observable behaviour, correct terminology",
    "this concept concerns",
)
WRONG_SUBJECT = (
    ("browser/server mental model", "a data model defines the entities"),
)


@lru_cache(maxsize=1)
def manifest():
    with ZipFile(ARCHIVE) as archive:
        prefix = archive.namelist()[0].split("/")[0] + "/"
        rows = json.loads(archive.read(prefix + "00_manifest.json"))
    result = {row["lesson_id"]: {**row, "file": prefix + row["file"]} for row in rows}
    if len(result) != len(rows):
        raise ValueError("The manuscript manifest has duplicate lesson IDs.")
    return result


@lru_cache(maxsize=130)
def manuscript(lesson_id):
    item = manifest()[lesson_id]
    with ZipFile(ARCHIVE) as archive:
        document = Document(BytesIO(archive.read(item["file"])))
    sections = {}
    tables = []
    section = None
    subsection = None
    for block in document.iter_inner_content():
        if isinstance(block, Paragraph):
            text = block.text.strip()
            style = block.style.name
            if style == "Heading 1":
                section = re.sub(r"^\d+\.\s*", "", text)
                sections[section] = []
                subsection = None
            elif style == "Heading 2" and section:
                subsection = text
                # Store under "Section > Subsection" so callers can address it
                key = section + " > " + subsection
                sections.setdefault(key, [])
            elif style == "Heading 3" and section and subsection:
                key = section + " > " + subsection + " > " + text
                sections.setdefault(key, [])
            elif section and text:
                # Append to the most specific key that exists
                for key in (
                    (section + " > " + subsection) if subsection else None,
                    section,
                ):
                    if key and key in sections:
                        sections[key].append(text)
                        break
            continue
        if not section:
            continue
        cells = [[cell.text.strip() for cell in row.cells] for row in block.rows]
        if len(cells) < 2:
            continue
        headers = cells[0]
        rows = [dict(zip(headers, values)) for values in cells[1:]]
        tables.append({"section": section, "headers": headers, "rows": rows})
        dest = (section + " > " + subsection) if subsection else section
        for row in rows:
            sections.setdefault(dest, []).append(" | ".join(f"{key}: {value}" for key, value in row.items()))
    return {"manifest": item, "file": item["file"], "sections": sections, "tables": tables}


def library():
    return {lesson_id: manuscript(lesson_id) for lesson_id in manifest()}


def _has_manuscript_structure(document):
    """Return True if a docx Document has the minimum heading structure of a lesson manuscript."""
    required = {"Learning outcomes", "Detailed teaching script",
                "Audiovisual production script and cues", "Glossary"}
    found = set()
    for para in document.paragraphs:
        if para.style.name == "Heading 1":
            heading = re.sub(r"^\d+\.\s*", "", para.text.strip())
            found.add(heading)
    return required.issubset(found)


def _lesson_id_from_heading(document):
    """Try to extract 'Lesson N' from the first heading or title paragraph."""
    for para in document.paragraphs:
        m = re.search(r"\bL(?:esson\s+)?(\d{1,3})\b", para.text, re.I)
        if m:
            return f"L{int(m.group(1)):03d}"
    return None


@lru_cache(maxsize=1)
def document_hashes():
    with ZipFile(ARCHIVE) as archive:
        return {hashlib.sha256(archive.read(item["file"])).digest(): lesson_id
                for lesson_id, item in manifest().items()}


def identify_upload(data):
    # Fast path: exact SHA-256 match against the archive or a known individual file.
    if hashlib.sha256(data).digest() == hashlib.sha256(ARCHIVE.read_bytes()).digest():
        return list(manifest())
    cached_id = document_hashes().get(hashlib.sha256(data).digest())
    if cached_id:
        return [cached_id]

    # Structure-based path: accept any docx that looks like a lesson manuscript.
    # This handles edited copies that would previously be rejected.
    try:
        document = Document(BytesIO(data))
    except Exception:
        return []
    if not _has_manuscript_structure(document):
        return []
    lesson_id = _lesson_id_from_heading(document)
    if lesson_id and lesson_id in manifest():
        return [lesson_id]
    # Manuscript structure present but no recognised lesson ID – return a sentinel
    # so callers know it is a valid manuscript of an unknown or new lesson.
    return ["UNKNOWN"]


def audit(record, *, raise_on_block=False):
    issues = []
    manifest_data = record["manifest"]
    from .curriculum import library as course_library

    installed = course_library()[1].get(manifest_data["lesson_id"])
    if installed is None or any(installed[field] != manifest_data[field]
                                for field in ("title", "objective", "deliverable")):
        issues.append({"area": "manifest", "severity": "block",
                       "reason": "Manuscript and installed curriculum disagree", "excerpt": manifest_data["lesson_id"]})
    core = record["sections"].get("Detailed teaching script", [])
    glossary = record["sections"].get("Glossary", [])
    questions = record["sections"].get("Knowledge check with answers", [])
    definitions = {}
    for line in glossary:
        term, separator, definition = line.partition(":")
        normalized = re.sub(r"\s+", " ", definition.casefold()).strip()
        if separator and normalized:
            if normalized in definitions and term.casefold() != definitions[normalized].casefold():
                issues.append({"area": "glossary", "severity": "review",
                               "reason": f"Same definition as {definitions[normalized]}", "excerpt": line[:150]})
            definitions[normalized] = term
    for area, lines in (("teaching", core), ("glossary", glossary), ("knowledge_check", questions)):
        for index, line in enumerate(lines):
            if any(phrase in line.casefold() for phrase in GENERIC):
                issues.append({"area": area, "severity": "block",
                               "reason": "Boilerplate or template phrase – replace with lesson-specific content",
                               "excerpt": line[:150]})
            context = line if area == "glossary" else (lines[index - 1] + " " + line if index else line)
            if any(topic in context.casefold() and wrong in line.casefold() for topic, wrong in WRONG_SUBJECT):
                issues.append({"area": area, "severity": "block", "reason": "Explanation appears to describe another concept", "excerpt": line[:150]})
    result = {"lesson_id": manifest_data["lesson_id"], "file": record["file"], "issues": issues,
              "teaching_clear_of_flags": not any(issue["severity"] in ("review", "block") for issue in issues),
              "structure_complete": all(key in record["sections"] for key in
                ("Learning outcomes", "Detailed teaching script", "Audiovisual production script and cues", "Glossary"))}
    if raise_on_block:
        blockers = [issue for issue in issues if issue["severity"] == "block"]
        if blockers:
            lines = "\n".join(f"  [{i['area']}] {i['reason']}: {i['excerpt'][:80]}" for i in blockers)
            raise ValueError(
                f"Manuscript for {manifest_data['lesson_id']} has {len(blockers)} blocking issue(s) "
                f"that must be fixed before building:\n{lines}"
            )
    return result


def reviewed_context(lesson_id):
    if lesson_id not in manifest():
        return None
    record = manuscript(lesson_id)
    # raise_on_block=False here: reviewed_context loads manuscript data for
    # the existing curriculum pipeline which has always tolerated boilerplate
    # by filtering it out.  The build gate (raise_on_block=True) is enforced
    # explicitly in manuscript_pipeline.build_from_manuscript, not here.
    finding = audit(record, raise_on_block=False)
    sections = record["sections"]
    # Keep every manuscript section available while excluding passages with detected content problems.
    selected = {}
    for heading, lines in sections.items():
        area = {"Detailed teaching script": "teaching", "Glossary": "glossary",
                "Knowledge check with answers": "knowledge_check"}.get(heading)
        flagged = [issue["excerpt"] for issue in finding["issues"] if issue["area"] == area]
        selected[heading] = [line for line in lines if not any(line.startswith(excerpt) for excerpt in flagged)]
    ledger = []
    for heading, lines in sections.items():
        for index, line in enumerate(lines, 1):
            available = line in selected.get(heading, [])
            flagged = any(line.startswith(issue["excerpt"]) for issue in finding["issues"])
            ledger.append({"section": heading, "paragraph": index,
                           "text": line, "status": "held_for_review" if flagged else
                           "available_to_planner" if available else "stored_for_requirement_check"})
    return {"file": record["file"], "manifest": record["manifest"], "sections": selected,
            "tables": record["tables"],
            "audit": finding, "source_ledger": ledger}


def lesson_contract(context):
    """Keep the whole taught lesson distinct from its short media segments."""
    if not context:
        return None
    flow = next((table for table in context["tables"]
                 if table["section"] == "Suggested lesson flow"), None)
    rubric = next((table for table in context["tables"]
                   if table["section"] == "Assessment and answer standard"), None)
    segments = flow["rows"] if flow else []
    return {
        "lesson_time": str(context["manifest"].get("estimated_minutes", "not specified"))
                       .replace("\ufffd", "–") + " minutes",
        "segments": segments,
        "rubric": rubric["rows"] if rubric else [],
        "learning_outcomes": context["sections"].get("Learning outcomes", []),
        "preparation": context["sections"].get("Prerequisites and preparation", []),
        "independent_task": context["sections"].get("Independent learner task", []),
        "production_cues": context["sections"].get("Audiovisual production script and cues", []),
        "required_assets": context["sections"].get("Required production assets", []),
        "content_flags": context["audit"]["issues"],
    }


def lesson_delivery_checks(context, plan):
    """Report observable lesson pieces for every imported manuscript."""
    if not context:
        return []
    root = Path(__file__).resolve().parents[1] / "curriculum" / "assets"
    scenes = plan.scenes
    roles = {scene.teaching_role for scene in scenes}
    lesson_id = context["manifest"]["lesson_id"]
    starter = root / Path(context["manifest"].get("starter_asset") or f"{lesson_id}_starter").name
    broken = root / f"{lesson_id}_broken"
    solution = root / Path(context["manifest"].get("solution_asset") or f"{lesson_id}_solution").name
    return [
        {"part": "Opening and retrieval", "ready": "hook" in roles and "orientation" in roles,
         "evidence": "Goal and prediction are in the video plan; learner response remains interactive."},
        {"part": "Concept explanation", "ready": any(s.teaching_role == "explain" and s.visual for s in scenes),
         "evidence": "Concept scenes are planned; accuracy and explanation depth need frame review."},
        {"part": "Instructor demonstration", "ready": any(s.visual.get("real_project_capture") for s in scenes),
         "evidence": "Requires a successful capture of the actual starter in the browser."},
        {"part": "Guided practice", "ready": starter.is_dir() and "guided_practice" in roles,
         "evidence": "Requires starter files and a guided prediction prompt."},
        {"part": "Debugging lab", "ready": broken.is_dir() and "misconception" in roles,
         "evidence": "Requires a broken variant and a seven-field diagnosis record."},
        {"part": "Independent task and review", "ready": solution.is_dir() and "recap" in roles,
         "evidence": "Requires an independent task and a separate post-attempt solution."},
    ]


def media_checks(context, plan, outdir, timeline=()):
    """Turn concrete manuscript media directions into observable export checks."""
    if context is None:
        return []
    cues = " ".join(context["sections"].get("Audiovisual production script and cues", [])).casefold()
    scenes = plan.scenes
    checks = []

    def add(name, mentioned, passed, expected):
        if mentioned:
            checks.append({"check": "manuscript_" + name, "pass": bool(passed),
                           "value": context["file"], "threshold": expected})

    opening = next((item for item in timeline if item.get("kind") == "title"), None)
    add("opening", "opening visual" in cues,
        bool(opening and opening.get("duration", 999) <= 30) if timeline else
        any(scene.kind == "title" for scene in scenes), "Opening visual lasts at most 30 seconds")
    concept_visual_types = {
        "technical_workflow", "grouped_pipeline", "html_tree", "html_anatomy",
        "html_semantics", "sketch_collage", "layered_explainer", "mapping",
        "comparison", "browser_navigation", "click_counter", "image_path_repair",
        "expression_trace",
    }
    def has_concept_visual(scene):
        if scene.visual.get("type") in concept_visual_types:
            return True
        return any(frame.get("type") in concept_visual_types
                   for frame in scene.visual.get("_frames", []))

    add("concept_graphic", "concept graphic" in cues,
        any(has_concept_visual(scene) for scene in scenes),
        "A concept-specific diagram appears in the lesson")
    add("screen_demo", "screen demonstration" in cues,
        any(scene.visual.get("browser_capture") for scene in scenes),
        "Real editor, terminal or browser evidence is captured")
    recalls = [item for item in timeline if item.get("visual_type") == "recall"]
    from .tts import RECALL_PAUSE_MIN, RECALL_PAUSE_MAX
    add("prediction", "prediction pause" in cues,
        any(RECALL_PAUSE_MIN <= (item.get("recall_pause_seconds") or 0) <= RECALL_PAUSE_MAX
            for item in recalls) if timeline else
        any(scene.visual.get("type") == "recall" for scene in scenes),
        f"A prediction and reveal with a {RECALL_PAUSE_MIN}–{RECALL_PAUSE_MAX} second pause appears")
    add("debugging", "debugging segment" in cues,
        any(scene.teaching_role == "misconception" for scene in scenes),
        "Failure, diagnosis and repair appear in the lesson")
    add("practice_handoff", "practice handoff" in cues,
        any(scene.teaching_role == "recap" for scene in scenes),
        "The learner task is displayed")
    add("solution_review", "solution/review clip" in cues,
        any((Path(outdir) / name).is_file() for name in ("solution-review.mp4", "solution-review.txt")),
        "A separate post-attempt review is available")
    assets = context["manifest"]
    root = Path(__file__).resolve().parents[1] / "curriculum" / "assets"
    for kind in ("starter", "solution"):
        name = assets.get(kind + "_asset")
        if name:
            folder = root / Path(name).name
            checks.append({"check": "manuscript_" + kind + "_asset", "pass": folder.is_dir(),
                           "value": context["file"], "threshold": f"{name} exists in the local curriculum assets"})
    return checks
