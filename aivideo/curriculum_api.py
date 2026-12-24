"""Local curriculum browser, author revisions and learner practice."""
import json
import re
import uuid
from io import BytesIO
from typing import Annotated
from typing import Literal
from zipfile import ZipFile, ZIP_DEFLATED

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field, StringConstraints

from . import curriculum as course

router = APIRouter()
Answer = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=5000)]


def get_lesson(key):
    if key not in course.library()[1]:
        raise HTTPException(404, "Unknown curriculum lesson.")
    return course.lesson(key)


@router.get("/curriculum")
def browser():
    return FileResponse(course.ROOT / "static" / "curriculum.html")


@router.get("/api/curriculum")
def catalog():
    courses, lessons, policy = course.library()
    return {"courses": list(courses.values()), "lessons": [
        {k: row[k] for k in ("lesson_id", "course_id", "title")} for row in lessons.values()
    ], "policy": policy}


def practice(row):
    return {
        "task": ("Open the L001 starter in VS Code. Predict and run pwd and ls. Change one heading, save, and verify it in the browser. Then inspect the broken variant: record the symptom, expected result, evidence, hypothesis, one change, retest result, and regression check. Build your own three-file project and explain the browser address, working directory, and file list."
                 if row["lesson_id"] == "L001" else
                 "Given an array named tickets, write a for...of loop with a braced body that logs "
                 "each ticket once. Submit only the loop. It should also handle an empty array."
                 if row["lesson_id"] == "L023" else row["walkthrough"]["scenario"]),
        "diagnostic": row["example"]["symptom"],
        "reasoning": "Describe how you investigated the symptom. Explain one design choice and the result you observed.",
    }


def knowledge_check(row):
    if row["lesson_id"] == "L001":
        return [
            ("What does a file address tell you?", "The browser is opening a saved file directly."),
            ("Which command prints the full path?", "pwd"),
            ("What does ls list?", "The entries inside the terminal's current folder."),
            ("How can you verify the correct page opened?", "Check the address bar and the heading you added."),
        ]
    if row["lesson_id"] == "L003":
        return [
            ("What is the difference between href and src?", "On a link, href is the destination. On an image, src is the resource address."),
            ("Where does a relative path start?", "In the folder containing the current document, unless the document specifies a base URL."),
            ("Which address moves up one folder?", "../ followed by the destination path."),
            ("What should useful alt text convey?", "The information or purpose the image contributes in context."),
        ]
    if row["lesson_id"] == "L002":
        return [
            ("What does the DOCTYPE declaration do?", "It requests standards mode."),
            ("Where do the tab title and visible heading belong?", "The title goes in head and the visible heading goes in body."),
            ("How does an HTML element differ from a tag?", "A tag marks a boundary. The element includes its tags and content in this example."),
            ("How do you verify that a heading belongs to Projects?", "Expand the section in DevTools Elements and check that the heading is a child."),
        ]
    case = row["example"]
    return [("What result should the worked example produce?",case["result"]),
            ("Which action would you take to investigate this symptom? "+case["symptom"],case["fix"]),
            ("Explain the decision that makes the demonstrated result possible.",case["explanation"])]


@router.get("/api/curriculum/{key}")
def details(key: str):
    row = get_lesson(key)
    from .manuscripts import lesson_delivery_checks
    from .lesson_sequence import compile_lesson
    from .visual_director import choose_lesson_visuals

    plan = course.teaching_plan(row)
    choose_lesson_visuals(plan, row["brief"], [])

    return {**row, "practice": practice(row), "knowledge_check":[q for q,_ in knowledge_check(row)],
            "production":course.production_contract(row),
            "lesson_delivery": lesson_delivery_checks(row.get("manuscript"), plan),
            "lesson_sequence": compile_lesson(row, plan),
            "coverage": course.coverage(row, plan)}


class ConceptDemo(BaseModel):
    example: Answer
    result: Answer
    explanation: Answer


class ExampleUpdate(ConceptDemo):
    symptom: Answer
    fix: Answer
    example_revision: str
    concept_demos: dict[str, ConceptDemo] = Field(default_factory=dict, max_length=20)


@router.post("/api/curriculum/{key}/example")
def revise(key: str, update: ExampleUpdate):
    get_lesson(key)
    try:
        course.save_example(key, update.model_dump(exclude={"example_revision"}), update.example_revision)
    except course.StaleRevision as error:
        raise HTTPException(409, str(error)) from error
    except ValueError as error:
        raise HTTPException(422, str(error)) from error
    return details(key)


class Submission(BaseModel):
    learner: uuid.UUID
    example_revision: str
    version: str
    work: Answer
    reasoning: Answer


@router.post("/api/curriculum/{key}/attempts")
def submit(key: str, submission: Submission):
    row = get_lesson(key)
    if (submission.version, submission.example_revision) != (row["version"], row["example_revision"]):
        raise HTTPException(409, "The lesson changed. Reopen it before submitting this attempt.")
    feedback = {"project": "Awaiting instructor review", "diagnostic_guidance": row["example"]["fix"],
                "checkpoints": row["checkpoints"], "exercise": practice(row)["task"]}
    if key == "L023":
        # Recognise a single safe loop form. Other valid JavaScript stays available for human review.
        pattern = r"for\s*\(\s*(?:const|let)\s+([a-zA-Z_$][\w$]*)\s+of\s+tickets\s*\)\s*\{\s*console\.log\(\s*\1\s*\)\s*;?\s*\}\s*;?"
        matched = bool(re.fullmatch(pattern, submission.work))
        feedback["loop_check"] = ("Matched the exercise: each pass logs the current ticket once."
                                  if matched else "Loop form needs review. Trace which variable is logged on each pass.")
        feedback["loop_form_matched"] = matched
    attempt = uuid.uuid4().hex
    with course.memory() as db:
        db.execute("INSERT INTO attempts(id,learner,lesson,version,example_revision,work,reasoning,feedback) "
                   "VALUES(?,?,?,?,?,?,?,?)", (attempt, str(submission.learner), key, row["version"],
                   row["example_revision"], submission.work, submission.reasoning, json.dumps(feedback)))
    return {"id": attempt, **feedback}


@router.get("/api/curriculum/{key}/attempts/{learner}")
def attempts(key: str, learner: uuid.UUID):
    get_lesson(key)
    with course.memory() as db:
        rows = db.execute("SELECT id,created,work,reasoning,feedback,version,example_revision FROM attempts "
                          "WHERE learner=? AND lesson=? ORDER BY rowid DESC", (str(learner), key)).fetchall()
    return [{"id": i, "created": t, "work": w, "reasoning": r, "feedback": json.loads(f),
             "version": v, "example_revision": e} for i,t,w,r,f,v,e in rows]


class ProjectReview(BaseModel):
    learner: uuid.UUID
    outcome: Literal["Revision requested", "Accepted by instructor"]
    note: Answer


@router.post("/api/curriculum/{key}/attempts/{attempt_id}/review")
def review(key: str, attempt_id: str, assessment: ProjectReview):
    get_lesson(key)
    with course.memory() as db:
        db.execute("BEGIN IMMEDIATE")
        args = (attempt_id, key, str(assessment.learner))
        record = db.execute("SELECT feedback FROM attempts WHERE id=? AND lesson=? AND learner=?", args).fetchone()
        if not record:
            raise HTTPException(404, "Unknown learner attempt.")
        result = json.loads(record[0])
        result.update(project=assessment.outcome, instructor_note=assessment.note)
        db.execute("UPDATE attempts SET feedback=? WHERE id=? AND lesson=? AND learner=?", (json.dumps(result), *args))
    return result


@router.get("/api/curriculum/{key}/workbook")
def workbook(key: str, learner: uuid.UUID | None = None):
    row = get_lesson(key)
    attempted = False
    if learner:
        with course.memory() as db:
            attempted = bool(db.execute("SELECT 1 FROM attempts WHERE learner=? AND lesson=? AND version=? "
                "AND example_revision=? LIMIT 1", (str(learner),key,row["version"],row["example_revision"])).fetchone())
    data = BytesIO()
    with ZipFile(data, "w", ZIP_DEFLATED) as archive:
        archive.writestr("lesson.txt", "\n\n".join([row["title"], row["objective"], row["prereq"], row["brief"]]))
        manuscript = row.get("manuscript")
        if manuscript:
            full = course.production_contract(row)["manuscript_lesson"]
            archive.writestr("manuscript-lesson-flow.txt", "Whole learning session: " + full["lesson_time"] + "\n\n" +
                "\n".join(f"{part.get('Segment', 'Segment')} ({part.get('Suggested time', 'time not specified')}): {part.get('Evidence', '')}"
                          for part in full["segments"]))
            archive.writestr("manuscript-teaching-brief.txt", "\n\n".join(
                heading + "\n" + "\n".join(lines)
                for heading, lines in manuscript["sections"].items()
                if heading not in ("Knowledge check with answers", "Glossary")))
            archive.writestr("manuscript-content-flags.json", json.dumps(manuscript["audit"]["issues"], indent=2))
            archive.writestr("manuscript-media-checklist.txt", "\n".join(full["production_cues"] + full["required_assets"]))
        archive.writestr("practice.txt", "\n\n".join([practice(row)["task"], row["example"]["symptom"],
                          practice(row)["reasoning"], *row["checkpoints"]]))
        archive.writestr("knowledge-check.txt", "\n\n".join(q for q,_ in knowledge_check(row)))
        archive.writestr("evidence.md", "# Work submitted\n\n## Result observed\n\n## Debugging evidence\n\n## Design choice\n")
        if key == "L023":
            archive.writestr("starter.js",'const tickets = ["amber", "blue"];\n// Write the loop here. Then test [] and a longer queue.\n')
        if key == "L002":
            archive.writestr("L002_starter/index.html", """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>My Portfolio</title>
</head>
<body>
  <header><h1>My Portfolio</h1></header>
  <main>
    <section>
      <h2>Projects</h2>
      <!-- Add a paragraph that explains this section. -->
    </section>
  </main>
</body>
</html>
""")
        if key == "L001":
            asset_root = course.ROOT / "curriculum" / "assets"
            lesson = course.production_contract(row)["manuscript_lesson"]
            archive.writestr("lesson-flow.txt", "L001 whole learning session: " + lesson["lesson_time"] + "\n\n" +
                "\n".join(f"{part['Segment']} ({part['Suggested time']}): {part['Evidence']}"
                          for part in lesson["segments"]) + "\n\n" +
                "The video demonstrates and explains. Complete the guided, debugging, and independent tasks separately.\n")
            for folder in ("L001_starter", "L001_broken"):
                for path in (asset_root / folder).rglob("*"):
                    if path.is_file():
                        archive.write(path, str(path.relative_to(asset_root)).replace("\\", "/"))
            archive.writestr("debugging-record.md", "# L001 debugging record\n\nSymptom:\n\nExpected result:\n\nEvidence before editing:\n\nHypothesis:\n\nOne change made:\n\nRetest result:\n\nRegression check:\n")
        if key == "L003":
            archive.writestr("L003_starter/index.html","<!DOCTYPE html><html lang=\"en\"><title>Home</title><h1>Home</h1></html>")
        if attempted:
            if key == "L001":
                for path in (asset_root / "L001_solution").rglob("*"):
                    if path.is_file():
                        archive.write(path, str(path.relative_to(asset_root)).replace("\\", "/"))
            if key == "L003":
                archive.writestr("L003_solution/index.html",'<!DOCTYPE html><html lang="en"><title>Home</title><nav><a href="about/index.html">About</a></nav><h1>Home</h1></html>')
                archive.writestr("L003_solution/about/index.html",'<!DOCTYPE html><html lang="en"><title>About</title><nav><a href="../index.html">Home</a> <a href="https://www.nasa.gov/">NASA</a></nav><h1>About</h1><img src="../images/earth.jpg" alt="Earth seen from space"> </html>')
                archive.write(course.ROOT/"visual_library"/"blue-marble.jpg","L003_solution/images/earth.jpg")
                archive.writestr("L003_solution/credits.txt","Blue Marble image: NASA Johnson Space Center.")
            if key == "L002":
                from .html_workshop import HTML_DOCUMENT

                archive.writestr("L002_solution/index.html",HTML_DOCUMENT)
                archive.writestr("L002_solution/README.txt","Open index.html and inspect main and section in DevTools Elements. Verify that Projects and its paragraph share the section as their parent.")
            case = row["example"]
            archive.writestr("answer-key.txt", "\n\n".join(q+"\n"+a for q,a in knowledge_check(row)))
            archive.writestr("worked-reference.txt", "\n\n".join([case["example"],case["result"],case["explanation"],case["fix"]]))
            if key == "L023":
                archive.writestr("reference.js",'const tickets = ["amber", "blue"];\nfor (const ticket of tickets) {\n  console.log(ticket);\n}\n')
    return Response(data.getvalue(), media_type="application/zip",
                    headers={"Content-Disposition":f'attachment; filename="{key}-practice.zip"', "Cache-Control":"no-store"})
