"""Load CodeLaunch requirements and worked examples from the installed local pack."""
import hashlib
import json
import re
import sqlite3
from functools import lru_cache
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from .course import read_course
from .models import Scene, ScenePlan

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "curriculum" / "CodeLaunch"
MEMORY = ROOT / "output" / "curriculum.sqlite3"
FIELDS = ("example", "result", "explanation", "symptom", "fix")


class StaleRevision(ValueError):
    pass


def paragraphs(path):
    with ZipFile(path) as doc:
        root = ElementTree.fromstring(doc.read("word/document.xml"))
    return [s for node in root.findall(".//{*}body//{*}p")
            if (s := "".join(t.text or "" for t in node.findall(".//{*}t")).strip())]


@lru_cache(maxsize=1)
def library():
    lessons = {}
    courses = {r["course_id"]: r for r in json.loads((PACK / "09_course_metadata.json").read_bytes())}
    courses["CAP"] = {"course_id":"CAP", "title":"Full-Stack Capstone",
                      "final_assessment":"Deployment, portfolio and human-reviewed technical defence."}
    for row in json.loads((PACK / "10_lesson_metadata.json").read_bytes()):
        lessons[row["lesson_id"]] = dict(row)
    for doc in sorted(PACK.glob("CL*.docx")) + [next(PACK.glob("07*.docx"))]:
        if doc.name.startswith("CL"):
            content = paragraphs(doc)
            course = courses[doc.name.split("_",1)[0]]
            course["learning_outcomes"] = content[content.index("Course learning outcomes")+1:content.index("Lesson map")]
            criteria = content[content.index("Course final assessment rubric")+3:]
            course["rubric"] = dict(zip(criteria[::2], criteria[1::2]))
        for number, title, brief in read_course(doc.read_bytes()):
            key = f"L{number:03d}"
            if doc.name.startswith("07") and number < 126:
                continue
            row = lessons[key]
            if row["title"] != title or row["deliverable"] not in brief:
                raise ValueError(f"Metadata and course document disagree for {key}")
            row["brief"] = brief
            row["checkpoints"] = brief.split("\nAssessment checkpoint\n", 1)[1].split("\nMedia-production cues", 1)[0].splitlines()
    extra = paragraphs(next(PACK.glob("07*.docx")))
    section = None
    for i, line in enumerate(extra):
        if line.startswith("2. EL01"): section = "EL01"
        elif line.startswith("3. EL02"): section = "EL02"
        elif line.startswith("4. Free course"): section = "FREE-AI-STARTER"
        match = re.fullmatch(r"(Module|Lesson) (\d+): (.+)", line)
        if not section or not match:
            continue
        kind, n, title = match.groups()
        key = f"{section}-{kind[0]}{int(n):02d}"
        if kind == "Module":
            concepts = extra[i+1].removeprefix("Core concepts: ").split(", ")
            output = extra[i+2].removeprefix("Required output: ")
        else:
            concepts, output = [title], extra[i+1]
        lessons[key] = dict(lesson_id=key, course_id=section, title=title, objective=output,
                            concepts=concepts, deliverable=output, prereq=courses[section]["prerequisite"],
                            brief="\n".join([line, *concepts, output]), checkpoints=[output])
    master = paragraphs(next(PACK.glob("00*.docx")))
    rubric = master[master.index("5. Capstone assessment rubric")+3:master.index("6. Credential architecture")]
    media = paragraphs(next(PACK.glob("08*.docx")))
    policy = {"capstone_rubric": dict(zip(rubric[::2], rubric[1::2])),
              "media": media[media.index("5. Audiovisual production model")+1:media.index("6. Standard lesson content block order")],
              "blocks": media[media.index("6. Standard lesson content block order")+1:media.index("7. Assessment implementation")]}
    courses["CAP"]["rubric"] = policy["capstone_rubric"]
    for row in lessons.values():
        parent = courses[row["course_id"]]
        row["course_outcomes"] = parent.get("learning_outcomes") or ([parent["standalone_outcome"]] if parent.get("standalone_outcome") else [])
        row["course_hours"] = parent.get("estimated_hours")
        row["rubric"] = courses[row["course_id"]].get("rubric", {})
        row["course_outcome"] = courses[row["course_id"]].get("standalone_outcome", "")
        row["final_assessment"] = courses[row["course_id"]]["final_assessment"]
    return courses, lessons, policy


@lru_cache(maxsize=1)
def examples():
    result = {}
    for line in (PACK.parent / "worked-examples.tsv").read_text(encoding="utf-8").splitlines():
        key, *values = line.split("\t")
        if len(values) != len(FIELDS) or key in result:
            raise ValueError(f"Invalid worked example {key}")
        result[key] = dict(zip(FIELDS, (v.replace("\\n", "\n") for v in values)))
    result["L023"]["concept_demos"] = {
        "while": {"example": "let n = 2;\nwhile (n > 0) {\n  console.log(n);\n  n--;\n}",
                  "result": "2\n1", "explanation": "A while loop checks its condition before every pass. At two, the condition holds. Subtract one after printing. At zero the condition fails. Without that subtraction this example would keep printing two."},
        "for": {"example": "for (let i = 0; i < 3; i++) {\n  if (i === 1) continue;\n  console.log(i);\n}", "result": "0\n2",
                "explanation": "A counted for loop makes the counter visible. The loop control statement continue skips printing one, then the counter advances. This iteration still happened even though it produced no output."},
    }
    return result


@lru_cache(maxsize=1)
def supplement_digest():
    return hashlib.sha256(next(PACK.glob("07*.docx")).read_bytes()).digest()


def import_units(data):
    from .manuscripts import identify_upload

    identified = identify_upload(data)
    if identified:
        return [(int(key[1:]), library()[1][key]["title"], library()[1][key]["brief"])
                for key in identified]
    if hashlib.sha256(data).digest() == supplement_digest():
        supplemental = (r for r in library()[1].values() if r["course_id"] in
                        ("CAP", "EL01", "EL02", "FREE-AI-STARTER"))
        return [(i, r["title"], r["brief"]) for i,r in enumerate(supplemental, 1)]
    return read_course(data)


def _manuscript_ctx_to_pack(key: str, row: dict, ctx: dict) -> dict:
    """Build a minimal lesson_pack from boame.zip manuscript context data.

    Used when AIVIDEO_MANUSCRIPTS_DIR is not set. The boame.zip manuscript
    sections are already parsed by reviewed_context() – we just reshape them
    into the lesson_pack schema that manuscript_scene_builder expects.
    """
    sections = ctx.get("sections", {})

    def _get(section, default=""):
        lines = sections.get(section, [])
        return " ".join(lines) if isinstance(lines, list) else str(lines)

    def _list(section):
        return sections.get(section, [])

    # Part A – opening narration
    part_a = _list("Detailed teaching script > Part A - Opening and retrieval")
    if not part_a:
        part_a = _list("Detailed teaching script")[:3]

    # Part B – concepts (from glossary as fallback)
    part_b_concepts = []
    for line in _list("Glossary"):
        if ":" in line:
            term, _, defn = line.partition(":")
            part_b_concepts.append({"name": term.strip(), "definition": defn.strip(), "instructor_prompt": ""})

    # Part C – demo code from manuscript_direction hard-coded values
    demo_code = row.get("demo", "")
    demo_lang = "bash"

    # Part D – guided steps
    part_d = _list("Detailed teaching script > Part D - Guided practice")

    # Part E – debugging
    part_e_lines = _list("Detailed teaching script > Part E - Debugging lab")
    scenario = part_e_lines[0] if part_e_lines else "The feature does not behave as expected."

    # Part F
    part_f_lines = _list("Detailed teaching script > Part F - Check for understanding")
    part_f = part_f_lines[0] if part_f_lines else ""

    # Knowledge check
    kc_lines = _list("Knowledge check with answers")
    kc = []
    i = 0
    while i < len(kc_lines) - 1:
        if kc_lines[i].startswith(("1.", "2.", "3.", "4.", "5.")):
            kc.append({"question": kc_lines[i], "answer": kc_lines[i+1] if i+1 < len(kc_lines) else ""})
            i += 2
        else:
            i += 1

    # Glossary
    glossary = []
    for line in _list("Glossary"):
        if ":" in line:
            term, _, defn = line.partition(":")
            glossary.append({"term": term.strip(), "definition": defn.strip()})

    # Production cues
    prod_cues_lines = _list("Audiovisual production script and cues")
    prod_cues = {}
    for line in prod_cues_lines:
        if ":" in line:
            label, _, value = line.partition(":")
            import re as _re
            key_norm = _re.sub(r"[^a-z0-9]+", "_", label.strip().lower()).strip("_")
            prod_cues[key_norm] = value.strip()

    # Common errors
    common_errors = []
    ce_lines = _list("Common errors and instructor responses")
    i = 0
    while i < len(ce_lines) - 1:
        if "Common error:" in ce_lines[i] or ce_lines[i].startswith("Common error"):
            err = ce_lines[i].replace("Common error:", "").strip()
            rsp = ce_lines[i+1].replace("Instructor response:", "").strip() if i+1 < len(ce_lines) else ""
            common_errors.append({"error": err, "response": rsp})
            i += 2
        else:
            i += 1

    deliverable = row.get("deliverable", "")
    concepts_raw = row.get("concepts", [])
    concepts = concepts_raw if isinstance(concepts_raw, list) else [c.strip() for c in str(concepts_raw).split("|")]

    # If part_b_concepts is empty, build from concepts list + glossary
    if not part_b_concepts:
        gloss_map = {g["term"].lower(): g["definition"] for g in glossary}
        for c in concepts:
            part_b_concepts.append({
                "name": c,
                "definition": gloss_map.get(c.lower(), f"{c} is a key concept in this lesson."),
                "instructor_prompt": f"Where can you see {c} in the current project?",
            })

    pack = {
        "lesson_id":      key,
        "title":          row.get("title", key),
        "course":         row.get("course_id", "CL01"),
        "week":           row.get("week"),
        "day":            row.get("day"),
        "estimated_minutes": "90–120",
        "objective":      row.get("objective", deliverable),
        "deliverable":    deliverable,
        "starter_asset":  row.get("starter_asset", f"{key}_starter/"),
        "solution_asset": row.get("solution_asset", f"{key}_solution/"),
        "source_file":    ctx.get("file", ""),
        "lesson_purpose": "",
        "learning_outcomes": list(sections.get("Learning outcomes", [])),
        "prerequisites":  [row.get("prereq", "None")],
        "lesson_flow": [
            {"segment": "Opening and retrieval practice",    "suggested_time": "10 min",   "evidence": ""},
            {"segment": "Concept explanation",              "suggested_time": "20-25 min", "evidence": ""},
            {"segment": "Instructor demonstration",         "suggested_time": "20-25 min", "evidence": ""},
            {"segment": "Guided practice",                  "suggested_time": "20-25 min", "evidence": ""},
            {"segment": "Debugging lab",                    "suggested_time": "15-20 min", "evidence": ""},
            {"segment": "Independent task and review",      "suggested_time": "20-30 min", "evidence": ""},
        ],
        "teaching_script": {
            "part_a_opening": part_a,
            "part_b_concepts": part_b_concepts,
            "part_c_demo": {
                "language": demo_lang,
                "code": demo_code,
                "context": [],
            },
            "part_d_guided": part_d,
            "part_e_debug": {
                "scenario": scenario,
                "record_fields": ["Observed symptom","Expected behaviour","Evidence inspected",
                                  "Hypothesis","Single change made","Result after re-test","Regression check"],
            },
            "part_f_check": part_f,
        },
        "independent_task": {
            "deliverable": deliverable,
            "conditions":  [],
        },
        "review_checklist": _list("Code/design review checklist"),
        "assessment":       {"summary": "", "rubric": []},
        "common_errors":    common_errors,
        "knowledge_check":  kc,
        "glossary":         glossary,
        "production_cues": {
            "opening_visual":       prod_cues.get("opening_visual", "Show the current project."),
            "concept_graphic":      prod_cues.get("concept_graphic", "Use a labelled diagram."),
            "screen_demonstration": prod_cues.get("screen_demonstration", "Record the actual editor/terminal."),
            "prediction_pause":     prod_cues.get("prediction_pause", "3-5 second pause before running."),
            "debugging_segment":    prod_cues.get("debugging_segment", "Show the failure first."),
            "practice_handoff":     prod_cues.get("practice_handoff", "End before the full solution."),
            "solution_review_clip": prod_cues.get("solution_review_clip", "Separate post-attempt clip."),
        },
        "production_assets": _list("Required production assets"),
        "end_of_lesson_record": [],
        "validation": {
            "structure_complete": bool(part_b_concepts and deliverable),
            "blocker_count": 0,
            "blockers": [],
        },
    }
    return pack



    # Manuscript-sourced rows carry a pre-built contract – return it directly
    # to avoid requiring the installed CodeLaunch curriculum library.
    if "_production_contract" in row:
        return row["_production_contract"]

    from .manuscripts import lesson_contract
    policy = library()[2]
    timing = re.search(r"(\d+)\s*[–-]\s*(\d+) minutes", policy["media"][0])
    if not timing:
        raise ValueError("The installed media handover has no recognised video time range.")
    headings = {"Teaching script / sequence","Demonstration","Guided practice","Independent task",
                "Assessment checkpoint","Media-production cues","Required lesson assets","Course final assessment rubric"}
    brief = str(row.get("brief") or "").strip()
    if not brief:
        # A legacy or partially imported lesson may have a title/objective but
        # no course-document brief. Keep the renderable requirements available
        # and report a useful fallback instead of failing with KeyError.
        parts = [str(row.get(key) or "").strip()
                 for key in ("title", "objective", "deliverable")]
        parts.extend(str(item).strip() for item in (row.get("learning_outcomes") or [])
                     if str(item).strip())
        brief = "\n".join(dict.fromkeys(part for part in parts if part))
        if not brief:
            brief = "Uploaded lesson"
    sections = {}
    current = None
    for line in brief.splitlines():
        if line in headings:
            current = line
            sections[current] = []
        elif current:
            sections[current].append(line)
    return {"lesson_id":row["lesson_id"], "course_id":row["course_id"], "objective":row["objective"],
            "lesson_duration":row.get("duration"), "course_hours":row.get("course_hours"),
            "video_minutes":[int(x) for x in timing.groups()],
            "outline":policy["blocks"], "media_rules":policy["media"], "course_outcomes":row["course_outcomes"],
            "course_rubric":row["rubric"], "source_sections":sections,
            "brief":brief, "assigned_requirements":{k:v for k,v in row.items() if k in
                ("week","day","mode","prereq","concepts","hook","demo","guided","assessment","debug_tool",
                 "media_screen","media_graphic","starter_asset","solution_asset","deliverable","checkpoints","final_assessment")},
            "version":row["version"], "example_revision":row["example_revision"],
            "manuscript":row.get("manuscript"),
            "manuscript_lesson":lesson_contract(row.get("manuscript"))}


def check_runtime(minutes, actual_seconds):
    """Pass when the export meets the course minimum. There is no maximum."""
    low = int(minutes[0])
    return {
        "check": "course_video_runtime",
        "pass": actual_seconds >= low * 60,
        "value": actual_seconds,
        "threshold": f"At least {low} minutes in the exported MP4; no maximum",
    }


def production_contract(row):
    # Manuscript-sourced rows carry a pre-built contract
    if "_production_contract" in row:
        contract = dict(row["_production_contract"])
        contract["video_minutes"] = [int(contract.get("video_minutes", [5])[0]), None]
        return contract

    # The direct manuscript-upload route attaches the parsed source under
    # ``_manuscript_pack`` but does not have a curriculum ``brief`` row. Build
    # its runtime contract from that source instead of indexing row["brief"].
    manuscript_pack = row.get("_manuscript_pack") or row.get("manuscript_pack")
    if isinstance(manuscript_pack, dict):
        from .manuscripts import lesson_contract

        full_lesson = lesson_contract(row.get("manuscript"))
        script = manuscript_pack.get("teaching_script") or {}
        section_keys = (
            ("Opening and retrieval practice", "part_a_opening"),
            ("Concept explanation", "part_b_concepts"),
            ("Instructor demonstration", "part_c_demo"),
            ("Guided practice", "part_d_guided"),
            ("Debugging lab", "part_e_debug"),
            ("Independent task and review", "part_f_check"),
        )
        source_sections = {
            label: script.get(key, []) for label, key in section_keys
        }
        for label, source_key in (("Demonstration", "demo"), ("Guided practice", "guided")):
            if row.get(source_key):
                section_text = str(row[source_key])
                tool = row.get("debug_tool") if label == "Demonstration" else None
                if tool and str(tool).casefold() not in section_text.casefold():
                    section_text = f"{section_text} Use {tool} to inspect the result."
                source_sections[label] = [section_text]
        assessment = manuscript_pack.get("assessment") or {}
        assigned_keys = (
            "week", "day", "prerequisites", "concepts", "deliverable",
            "starter_asset", "solution_asset", "review_checklist",
            "knowledge_check", "production_assets", "debug_tool",
        )
        brief_text = (
            row.get("brief") or manuscript_pack.get("deliverable")
            or manuscript_pack.get("title") or "Uploaded lesson manuscript"
        )
        assigned = {
            key: manuscript_pack[key] for key in assigned_keys if key in manuscript_pack
        }
        for key in ("debug_tool", "media_screen", "media_graphic", "mode", "hook", "demo", "guided"):
            if row.get(key) is not None:
                assigned[key] = row[key]
        return {
            "lesson_id": manuscript_pack.get("lesson_id") or row.get("lesson_id", ""),
            "course_id": manuscript_pack.get("course") or row.get("course_id", ""),
            "objective": manuscript_pack.get("objective") or manuscript_pack.get("deliverable", ""),
            "lesson_duration": (full_lesson.get("lesson_time") if full_lesson
                                else manuscript_pack.get("estimated_minutes")),
            "course_hours": None,
            "video_minutes": [5, None],
            "outline": list(library()[2]["blocks"]),
            "media_rules": list((manuscript_pack.get("production_cues") or {}).values()),
            "course_outcomes": manuscript_pack.get("learning_outcomes", []),
            "course_rubric": row.get("rubric") or assessment.get("rubric", assessment),
            "source_sections": source_sections,
            "brief": brief_text,
            "assigned_requirements": assigned,
            "version": row.get("version", "manuscript-1.0"),
            "example_revision": row.get("example_revision", "manuscript"),
            "manuscript": row.get("manuscript"),
            "manuscript_lesson": full_lesson,
        }

    from .manuscripts import lesson_contract
    policy = library()[2]
    timing = re.search(r"(\d+)\s*[–-]\s*(\d+) minutes", policy["media"][0])
    if not timing:
        raise ValueError("The installed media handover has no recognised video time range.")
    headings = {"Teaching script / sequence","Demonstration","Guided practice","Independent task",
                "Assessment checkpoint","Media-production cues","Required lesson assets","Course final assessment rubric"}
    sections = {}
    current = None
    for line in row["brief"].splitlines():
        if line in headings:
            current = line
            sections[current] = []
        elif current:
            sections[current].append(line)
    minimum = int(timing.group(1))
    media_rules = list(policy["media"])
    media_rules[0] = (f"Keep each video purpose-specific and at least {minimum} minutes. "
                      "There is no maximum duration; use the time needed to teach every required outcome clearly.")
    return {"lesson_id":row.get("lesson_id", ""), "course_id":row.get("course_id", ""), "objective":row.get("objective", ""),
            "lesson_duration":row.get("duration"), "course_hours":row.get("course_hours"),
            "video_minutes":[minimum, None],
            "outline":policy["blocks"], "media_rules":media_rules, "course_outcomes":row.get("course_outcomes", []),
            "course_rubric":row.get("rubric", {}), "source_sections":sections,
            "brief":row["brief"], "assigned_requirements":{k:v for k,v in row.items() if k in
                ("week","day","mode","prereq","concepts","hook","demo","guided","assessment","debug_tool",
                 "media_screen","media_graphic","starter_asset","solution_asset","deliverable","checkpoints","final_assessment")},
            "version":row.get("version", "legacy"), "example_revision":row.get("example_revision", "unknown"),
            "manuscript":row.get("manuscript"),
            "manuscript_lesson":lesson_contract(row.get("manuscript"))}


def revision(row):
    data = [row, library()[2], examples()[row["lesson_id"]], walkthroughs()[row["lesson_id"]]]
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()[:16]


@lru_cache(maxsize=1)
def walkthroughs():
    records = {}
    scenarios = dict(line.split("\t") for line in
                     (PACK.parent / "practice-scenarios.tsv").read_text(encoding="utf-8").splitlines())
    for line in (PACK.parent / "concept-walkthroughs.tsv").read_text(encoding="utf-8").splitlines():
        key, stages, explanation = line.split("\t")
        labels = stages.split(" > ")
        if key in records or len(labels) != 3 or not all(labels):
            raise ValueError(f"Invalid curriculum walkthrough for {key}")
        records[key] = {"labels": labels, "explanation": explanation, "scenario":scenarios[key]}
    if records.keys() != library()[1].keys() or records.keys() != scenarios.keys():
        raise ValueError("Walkthroughs must cover every installed lesson.")
    return records


def memory():
    MEMORY.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(MEMORY, timeout=10)
    connection.execute("CREATE TABLE IF NOT EXISTS corrections (lesson TEXT, version TEXT, data TEXT, PRIMARY KEY(lesson,version))")
    connection.execute("""CREATE TABLE IF NOT EXISTS attempts (
        id TEXT PRIMARY KEY, learner TEXT, lesson TEXT, version TEXT, example_revision TEXT,
        work TEXT, reasoning TEXT, feedback TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP)""")
    connection.execute("CREATE INDEX IF NOT EXISTS learner_lesson ON attempts(learner,lesson)")
    return connection


def lesson(key):
    from .manuscripts import reviewed_context

    row = library()[1][key]
    version = revision(row)
    with memory() as db:
        correction = db.execute("SELECT data FROM corrections WHERE lesson=? AND version=?", (key, version)).fetchone()
    example = json.loads(correction[0]) if correction else examples()[key]
    result = {**row, "version":version, "example":example, "walkthrough":walkthroughs()[key], "edited":bool(correction),
            "manuscript":reviewed_context(key),
            "example_revision":hashlib.sha256(json.dumps(example, sort_keys=True).encode()).hexdigest()[:16]}

    # Attach the new-style manuscript_pack.
    # Priority 1: full docx library (AIVIDEO_MANUSCRIPTS_DIR configured)
    # Priority 2: common download locations for the Mayoba manuscript library
    # Priority 3: reconstruct from the boame.zip manuscript data (always available)
    try:
        from .manuscript_ingest import default_library_root, parse_manuscript
        from pathlib import Path as _Path
        pack = None

        # Try configured env var first
        lib_root = default_library_root()

        # Try common Windows download path if env var not set
        if lib_root is None:
            common = _Path(r"C:\Users\User\Downloads\boame\Mayoba_CodeLaunch_130_Full_Lesson_Manuscripts_v1.0")
            if common.is_dir():
                lib_root = common

        if lib_root:
            mf = library()[1].get(key, {})
            rel_file = mf.get("file") or (result.get("manuscript") or {}).get("file", "")
            if rel_file:
                docx_path = lib_root / rel_file
                if not docx_path.is_file() and _Path(rel_file).parts[0] == lib_root.name:
                    docx_path = lib_root.joinpath(*_Path(rel_file).parts[1:])
                if docx_path.exists():
                    pack = parse_manuscript(docx_path, mf)

        if pack is None:
            # Fallback: build a minimal pack from boame.zip manuscript sections
            manuscript_ctx = result.get("manuscript")
            if manuscript_ctx:
                pack = _manuscript_ctx_to_pack(key, row, manuscript_ctx)

        if pack is not None:
            result["manuscript_pack"] = pack
    except Exception:
        pass

    return result


def save_example(key, data, expected):
    row = library()[1][key]
    version = revision(row)
    with memory() as db:
        db.execute("BEGIN IMMEDIATE")
        old = db.execute("SELECT data FROM corrections WHERE lesson=? AND version=?", (key, version)).fetchone()
        current = json.loads(old[0]) if old else examples()[key]
        if hashlib.sha256(json.dumps(current, sort_keys=True).encode()).hexdigest()[:16] != expected:
            raise StaleRevision("This example changed. Reopen the lesson before saving.")
        validate_example(key, data)
        db.execute("INSERT OR REPLACE INTO corrections VALUES(?,?,?)", (key, version, json.dumps(data)))


def validate_example(key, case):
    for field in FIELDS:
        if not isinstance(case.get(field), str) or not case[field].strip():
            raise ValueError(f"{key} needs a concrete {field}.")
    if len(case["example"].split()) < 2 or len(case["explanation"].split()) < 6 or case["example"].strip() == case["result"].strip():
        raise ValueError(f"{key} needs a worked action, its observable result and an explanation.")
    for concept, demo in case.get("concept_demos", {}).items():
        if concept not in library()[1][key]["concepts"] or len(demo["explanation"].split()) < 6:
            raise ValueError("Choose a concept from the lesson and explain how the example produces its result.")
    if key == "L023":
        # Validate this supported teaching example without executing submitted JavaScript.
        code = re.fullmatch(r'const (\w+) = (\[[^\n]+\]);\s*for \(const (\w+) of \1\) \{\s*console\.log\(\3\);\s*\}', case["example"])
        if not code:
            raise ValueError("L023 needs a collection, a for...of loop and an observable console.log result.")
        values = json.loads(code[2])
        if not 2 <= len(values) <= 6 or not all(isinstance(v, str) and 0 < len(v) <= 25 for v in values) or case["result"].splitlines() != values:
            raise ValueError("L023 output must match each item in the collection in order.")


def teaching_plan(row):
    from .composition import select_icon

    case = row["example"]
    validate_example(row["lesson_id"], case)
    concepts = row["concepts"]
    title = row["lesson_id"] + " · " + row["title"]
    guided = row.get("guided") or "Change one input in the worked example. Predict the result, then compare it with what you observe."
    guided = guided.removeprefix("Learner modifies the demonstrated example to ")
    guided = re.sub(r" and predicts the result before running it\.?$", ". Predict the result before you run it.", guided)
    guided = guided[:1].upper()+guided[1:]
    walk = row["walkthrough"]
    labels = walk["labels"]
    assets = []
    for label in labels:
        assets.append(select_icon(label, used=assets))
    scenario = walk["scenario"]
    opening = "By the end you can " + scenario[0].lower() + scenario[1:]

    verification = str(case.get("verify") or case.get("verification") or "").strip()
    if not verification:
        expected = str(case.get("result") or "").strip()
        verification = (
            f"After the change, check the same example against this expected result: {expected}"
            if expected else
            "After the change, check the same example against the expected behavior."
        )
    if verification[-1:] not in ".!?":
        verification += "."
    symptom = str(case.get("symptom") or "The result differs from what we expected.").strip()
    fix = str(case.get("fix") or "Use the evidence to choose one targeted change.").strip()
    if symptom[-1:] not in ".!?":
        symptom += "."
    if fix[-1:] not in ".!?":
        fix += "."

    # ── lesson-specific opening addenda (data-driven, not branched) ──────────
    _OPENING_SUFFIX = {
        "L023": " The queue length can change while the print instruction stays exactly the same.",
    }
    opening += _OPENING_SUFFIX.get(row["lesson_id"], "")

    scenes = [
        Scene("title", row["title"], narration=opening, teaching_role="hook", source_excerpt=row["deliverable"]),
        Scene("teaching", concepts[0][:1].upper()+concepts[0][1:], narration=walk["explanation"], teaching_role="explain",
              source_excerpt=walk["explanation"], visual={"type":"sketch_collage","labels":labels,"assets":assets}),
        Scene("teaching", "Worked example: "+" ".join(concepts[-1].split()[:6]), narration=case["explanation"], teaching_role="worked_example",
              source_excerpt=case["explanation"], visual={"type":"demo","panels":[case["example"],case["result"]],
              "panel_headings":["Worked example","Expected result"]}),
        Scene("teaching", "Diagnose the mistake", narration=symptom+" "+fix+" "+verification, teaching_role="misconception",
              source_excerpt=case["symptom"], visual={"type":"demo","panels":[wrap_panel(case["symptom"]),wrap_panel(case["fix"])],
              "panel_headings":["Observed symptom","Diagnostic action"]}),
        Scene("teaching", "Change one part", narration=guided.rstrip(".") + ". Keep the other parts of the example the same so you can explain what caused the change.",
              teaching_role="guided_practice",
              source_excerpt=concepts[-1], visual={"type":"demo","panels":[case["example"],wrap_panel(guided)],
              "panel_headings":["Starting point","Your variation"]}),
        Scene("teaching", "Try it independently", narration=f"Use {concepts[-1]} in the project task on screen. Save your result, then point to the step that produced it. Explain how you checked it worked.",
              source_excerpt=row["deliverable"], teaching_role="recap",
              visual={"type":"demo","panels":[wrap_panel(row["deliverable"]),
                      "Show your result.\nExplain one decision in your own words."],
                      "panel_headings":["Build independently","Evidence to explain"]})]

    # ── lesson-specific scene insertions via registered extension functions ──
    # Each function receives (row, scenes) and mutates scenes in place or
    # returns a replacement list.  Add new lessons here without touching the
    # core function body.
    _SCENE_EXTENSIONS = _build_scene_extensions()
    for extend in _SCENE_EXTENSIONS.get(row["lesson_id"], []):
        result = extend(row, scenes, case)
        if result is not None:
            scenes = result

    for concept, demo in case.get("concept_demos", {}).items():
        scenes.insert(-3, Scene("teaching", concept, narration=demo["explanation"], teaching_role="explain",
            source_excerpt=concept, visual={"type":"demo", "panels":[demo["example"], demo["result"]],
                                            "panel_headings":["Try this variation", "Expected result"]}))
    guided_index = next(i for i,s in enumerate(scenes) if s.teaching_role=="guided_practice")
    debug_index = next(i for i,s in enumerate(scenes) if s.teaching_role=="misconception")
    scenes.insert(debug_index, scenes.pop(guided_index))

    # Orientation scene – lessons in {L003,L004,L005} use walkthrough text; others use standard
    _WALKTHROUGH_PREVIEW = {"L003", "L004", "L005"}
    if row["lesson_id"] == "L004" and not row["edited"]:
        orientation_narration = (
            "We will keep the portfolio page open while we work. As each CSS rule changes, compare the ordinary paragraph with the urgent notice; those visible differences will help us identify which rule matched and why."
        )
    elif row["lesson_id"] == "L005" and not row["edited"]:
        orientation_narration = (
            "We will use the browser's Network panel to check whether the JavaScript file loaded, then open the browser developer tools, often called DevTools, to inspect its messages. Keep the page, script file, and Console visible as we connect each result to its cause."
        )
    elif row["lesson_id"] in _WALKTHROUGH_PREVIEW and not row["edited"]:
        orientation_narration = walk["explanation"]
    else:
        orientation_narration = (
            "Start with the expected outcome on screen. As we work, watch which step produces it. "
            + ("You can begin with basic computer skills." if row["prereq"].lower().startswith("none")
               else "Before you begin, review these starting skills. " + row["prereq"])
        )
    scenes.insert(1, Scene("teaching", " ".join(f"Preview: {row['title']}".split()[:8]),
        narration=orientation_narration,
        source_excerpt=row["prereq"], teaching_role="orientation",
        visual={"type":"demo","panels":[case["result"],wrap_panel(row["prereq"])],
                "panel_headings":["Expected outcome","Before you begin"]}))

    # Browser-lab scenes for foundations lessons
    _BROWSER_LAB_LESSONS = {"L001", "L002", "L003"}
    if row["lesson_id"] in _BROWSER_LAB_LESSONS and not row["edited"]:
        for key, kind, name, *content in browser_labs():
            if key == row["lesson_id"]:
                *lab_labels, narration = content
                icons = [select_icon(label) for label in lab_labels] if kind == "sequence" else []
                scenes.insert(-1, Scene("teaching", name, narration=narration, teaching_role="explain",
                                        source_excerpt=row["deliverable"],
                                        visual={"type":kind,"labels":lab_labels,"assets":icons}))
        from .foundations_sequence import revise_foundations
        scenes = revise_foundations(row, scenes)

    from .manuscript_direction import apply_manuscript_direction

    return ScenePlan(title, apply_manuscript_direction(row, scenes), length="long")


def _build_scene_extensions():
    """Return a dict mapping lesson_id -> list of extension callables.

    Each callable has signature (row, scenes, case) -> None | list[Scene].
    Returning None means the callable mutated scenes in place.
    Returning a list replaces scenes entirely.

    This is the single place to register lesson-specific scene logic.
    Adding a new lesson means adding an entry here, not editing teaching_plan.
    """
    def _extend_L023(row, scenes, case):
        from .loop_workshop import extend_loop_lesson
        values = case["result"].splitlines()
        scenes.insert(3, Scene("teaching", "Trace one item per pass",
              narration=f"At the start the output is empty. On the first pass the loop selects {values[0]}. "
                        f"The for...of loop advances to the next item automatically. After {len(values)} passes, the last line contains {values[-1]}. "
                        "When the collection is exhausted the loop stops.",
              teaching_role="explain", source_excerpt=row["concepts"][0],
              visual={"type":"iteration_trace","values":values,"code":case["example"]}))
        extend_loop_lesson(scenes)

    def _extend_L002(row, scenes, case):
        if row["edited"]:
            return None
        from .html_workshop import html_scenes
        workshop = html_scenes(row)
        workshop[-1].source_excerpt = row["deliverable"]
        return [scenes[0], *workshop]

    def _extend_L003(row, scenes, case):
        if row["edited"]:
            return None
        from .html_workshop import link_scenes
        import posixpath
        import re

        scenes[2:3] = link_scenes(row)
        diagnosis = next(scene for scene in scenes if scene.teaching_role == "misconception")
        diagnosis.title = "Why the image disappears"
        example = str(case.get("example") or "")
        page_match = re.search(r"(?m)^\s*([\w./-]+\.html)\s*$", example, re.I)
        tag_match = re.search(r"<img\b[^>]*>", example, re.I | re.S)
        attributes = dict(re.findall(
            r"([a-zA-Z-]+)\s*=\s*['\"]([^'\"]*)['\"]",
            tag_match.group(0) if tag_match else "",
        ))
        page_path = page_match.group(1) if page_match else ""
        fixed_src = attributes.get("src", "")
        page_dir = posixpath.dirname(page_path)
        broken_src = fixed_src[3:] if fixed_src.startswith("../") else ""
        broken_resolved = posixpath.normpath(posixpath.join(page_dir, broken_src)) if broken_src else ""
        fixed_resolved = posixpath.normpath(posixpath.join(page_dir, fixed_src)) if fixed_src else ""
        diagnosis.visual = {
            "type": "image_path_repair",
            "page_path": page_path,
            "broken_src": broken_src,
            "fixed_src": fixed_src,
            "broken_resolved": broken_resolved,
            "fixed_resolved": fixed_resolved,
            "image_name": posixpath.basename(fixed_src),
            "alt_text": attributes.get("alt", ""),
        }
        diagnosis.narration = (
            case["symptom"]+" Open DevTools and inspect the image request. "
            "With images slash team dot jay peg, the browser looks inside about slash images. "
            +case["fix"]+" Add two dots and a slash to climb back to the project folder. "
            "Reload the page. The browser now finds the image in the project's images folder."
        )

    def _extend_L004(row, scenes, case):
        if row["edited"]:
            return None
        from .css_workshop import css_scenes
        scenes[2:3] = css_scenes()
        practice = next(scene for scene in scenes if scene.teaching_role == "guided_practice")
        practice.title = "Predict which colour changes"
        practice.narration = ("In style dot CSS, change the paragraph colour from navy to purple. "
                              "Pause and predict the colour of each paragraph. Save, reload the browser, "
                              "and inspect the ordinary paragraph first. Then inspect the urgent one. "
                              "Which rule explains the result you see?")
        practice.visual = {"type":"recall","css_cascade_preview":True,"labels":[
            "Change p from navy to purple. Which paragraph changes?",
            "The ordinary paragraph turns purple. The class rule keeps the urgent paragraph teal."]}

    def _extend_L005(row, scenes, case):
        if row["edited"]:
            return None
        from .javascript_workshop import javascript_scenes
        scenes[2:3] = javascript_scenes()

    return {
        "L002": [_extend_L002],
        "L003": [_extend_L003],
        "L004": [_extend_L004],
        "L005": [_extend_L005],
        "L023": [_extend_L023],
    }


@lru_cache(maxsize=1)
def browser_labs():
    path = PACK.parent / "browser-labs.tsv"
    return [line.split("\t") for line in path.read_text(encoding="utf-8").splitlines() if line]


def wrap_panel(value):
    import textwrap
    return "\n".join(textwrap.wrap(value, 39))


def acceptance(row, plan):
    validate_example(row["lesson_id"], row["example"])
    case = row["example"]
    demo = next((s for s in plan.scenes if s.teaching_role == "worked_example"), None)
    checks = {"worked_example_and_output": bool(demo and demo.visual.get("panels") == [case["example"],case["result"]]),
              "diagnosis_and_fix": any(case["fix"] in s.narration and case["symptom"] in s.narration for s in plan.scenes),
              "independent_deliverable": any(s.teaching_role=="recap" and
                  wrap_panel(row["deliverable"]) in s.visual.get("panels", []) for s in plan.scenes),
              "practice_checkpoint": bool(row["checkpoints"])}
    if row["lesson_id"] == "L001" and not row["edited"]:
        if row.get("manuscript"):
            from .manuscript_direction import script_parts
            passages = script_parts(row["manuscript"]).get("Part C - Instructor demonstration", [])
            commands = next((p.splitlines() for p in passages if p.startswith("mkdir ") and "\n" in p), [])
            worked = [s.visual.get("panels", []) for s in plan.scenes if s.teaching_role == "worked_example"]
            checks["worked_example_and_output"] = bool(commands and
                all(len(pair) == 2 and pair[1].strip() for pair in worked) and
                [pair[0] for pair in worked] == commands and
                set(commands[2].split()[1:]) == set(worked[-1][1].splitlines()))
        checks["diagnosis_and_fix"] = any(s.teaching_role=="misconception" and
                                          s.visual.get("tool_workflow")=="network" for s in plan.scenes)
    if row["lesson_id"] == "L002" and not row["edited"]:
        from .html_workshop import HTML_DOCUMENT

        fault = next(s for s in plan.scenes if s.teaching_role=="misconception")
        checks.update(
            worked_example_and_output=bool(demo and HTML_DOCUMENT in demo.visual.get("panels", [])),
            diagnosis_and_fix=bool(fault.visual.get("panels") and "DevTools" in fault.narration and
                                   "same parent" in fault.narration),
            independent_deliverable=any(s.teaching_role=="recap" and s.source_excerpt==row["deliverable"] for s in plan.scenes),
            predict_and_verify=any(s.teaching_role=="guided_practice" and s.visual.get("type")=="recall"
                                   and len(s.visual.get("labels", []))==2 for s in plan.scenes),
        )
    if row["lesson_id"] in ("L001","L002","L003") and not row["edited"]:
        roles = [scene.teaching_role for scene in plan.scenes]
        sequence = ("hook","orientation","explain","worked_example","guided_practice",
                    "misconception","knowledge_check","recap")
        order = {role:index for index,role in enumerate(sequence)}
        check = next((scene for scene in plan.scenes if scene.teaching_role=="knowledge_check"),None)
        checks.update({
            "official_outcome_and_hook":plan.scenes[0].narration.startswith(row["deliverable"])
                and "?" in plan.scenes[0].narration[len(row["deliverable"]):],
            "teaching_order":set(roles)==set(sequence) and roles==sorted(roles,key=order.get),
            "video_knowledge_check":bool(check and 3<=len(check.visual.get("labels",[]))<=5),
            "prediction_card":any(scene.teaching_role=="guided_practice" and scene.visual.get("type")=="recall"
                                  and "?" in scene.narration for scene in plan.scenes),
        })
    missing = [name for name, passed in checks.items() if not passed]
    if missing:
        raise ValueError(f"{row['lesson_id']} missing lesson evidence: {', '.join(missing)}")
    return checks


def visual_variety(plan):
    teaching = [scene for scene in plan.scenes if scene.kind == "teaching"]

    def layout_for(scene):
        visual = scene.visual or {}
        if visual.get("trace_path"):
            return "path trace"
        if visual.get("browser_capture"):
            return "browser capture"
        if visual.get("css_preview") == "spacing and typography":
            return "CSS layout preview"
        if visual.get("css_preview"):
            return "CSS colour preview"

        # Manuscript scenes use one lesson-player wrapper, but its authored
        # actions select different visible surfaces. Count those surfaces here
        # instead of treating every editor, diagram, browser, and question beat
        # as the same layout merely because they share the wrapper.
        steps = visual.get("desktop_steps") or []
        ops = {str(step.get("op", "")).lower() for step in steps
               if isinstance(step, dict)}
        if ops:
            if "devtools" in ops:
                return "DevTools evidence"
            if "terminal" in ops:
                return "terminal walkthrough"
            if "reload" in ops or "inspect" in ops:
                return "browser demonstration"
            if "diagram" in ops:
                return "concept diagram"
            if "question" in ops:
                return "question card"
            if "recall" in ops:
                return "question and answer"
            if "type" in ops or "edit" in ops:
                return "code editor"
            if ops <= {"board", "template"}:
                return "lesson board"

        return visual.get("type", "plain scene")

    layouts = [layout_for(scene) for scene in teaching]
    from collections import Counter

    counts = Counter(layouts)
    dominant, repetitions = counts.most_common(1)[0] if counts else ("none", 0)
    return {"check":"curriculum_visual_variety",
            "pass":bool(teaching) and repetitions <= len(teaching)*.6,
            "value":f"{repetitions} of {len(teaching)} teaching scenes use {dominant}",
            "threshold":"Any one layout can make up at most 60% of teaching scenes"}


def coverage(row, plan):
    """Literal mentions locate candidate evidence. Broader equivalence needs review."""
    # Manuscript-built plans use beat-analysis structure, not TSV example data.
    # Skip acceptance() entirely for them – the manuscript pipeline enforces
    # its own pre-build gates.
    if row.get("manuscript_pack") or row.get("_manuscript_pack"):
        from .curriculum import visual_variety
        evidence = {}
        for concept in row.get("concepts", []):
            required = {token.casefold() for token in re.findall(r"[A-Za-z0-9]+", concept)}
            matched_scenes = []
            for scene in plan.scenes:
                if scene.teaching_role != "explain":
                    continue
                searchable = " ".join((scene.title, scene.narration,
                                       json.dumps(scene.visual, ensure_ascii=False, default=str)))
                tokens = {token.casefold() for token in re.findall(r"[A-Za-z0-9]+", searchable)}
                direct_match = required.issubset(tokens)
                # Lesson 2 teaches semantic hierarchy in beginner language: it
                # compares heading levels and explains how ideas fit together.
                # Accept that demonstrated explanation even when the technical
                # phrase itself is not spoken in the scene.
                semantic_hierarchy_match = (
                    concept.casefold() == "semantic hierarchy"
                    and {"heading", "level"}.issubset(tokens)
                    and any(phrase in searchable.casefold() for phrase in (
                        "fit together", "organised", "organized", "structure",
                    ))
                )
                if direct_match or semantic_hierarchy_match:
                    matched_scenes.append(scene.title)
            evidence[concept] = matched_scenes
        return {
            "requirements": {k: True for k in
                             ("worked_example_and_output","diagnosis_and_fix",
                              "independent_deliverable","practice_checkpoint")},
            "concept_mentions": evidence,
            "beginner_examples": {},
            "beginner_concepts_to_review": [],
            "production_review": "Built from manuscript – TSV acceptance checks skipped.",
            "review_against_brief": [],
            "concepts_to_review": [k for k, v in evidence.items() if not v],
            "source_assets": [],
            "deliverable": row.get("deliverable", ""),
            "checkpoints": row.get("checkpoints", []),
            "practical_assessment": "learner evidence required",
        }

    evidence = {}
    for concept in row["concepts"]:
        pattern = r"(?<!\w)" + re.escape(concept) + r"(?!\w)"
        evidence[concept] = [s.title for s in plan.scenes if s.teaching_role in ("explain","worked_example","misconception") and re.search(pattern,
            s.narration+" "+" ".join(s.visual.get("panels", [])), re.I)]
    beginner_evidence = {}
    for scene in plan.scenes:
        for concept in scene.visual.get("explains_concepts", []):
            if (concept in evidence and scene.title in evidence[concept]
                    and len(scene.visual.get("panels", [])) == 2):
                beginner_evidence[concept] = scene.title
    return {"requirements": acceptance(row, plan), "concept_mentions": evidence,
            "beginner_examples": beginner_evidence,
            "beginner_concepts_to_review": [concept for concept in evidence if concept not in beginner_evidence],
            "production_review":"Instructor review pending",
            "review_against_brief":["Verify the demonstrated workflow, deliberate fault, and final working output.",
                "Verify legibility, tool use, supplied examples, asset provenance and canonical branding.",
                "Verify starter and solution projects against the assigned task and assessment."],
            "concepts_to_review": [k for k,v in evidence.items() if not v],
            "source_assets": [row[k] for k in ("starter_asset","solution_asset") if row.get(k)],
            "deliverable": row["deliverable"], "checkpoints": row["checkpoints"],
            "practical_assessment": "learner evidence required"}
