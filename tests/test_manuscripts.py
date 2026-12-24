from aivideo.curriculum import lesson, production_contract
from aivideo.manuscripts import media_checks, reviewed_context
from aivideo.manuscripts import lesson_contract
from aivideo.manuscripts import lesson_delivery_checks


def test_manuscript_excludes_wrong_and_generic_explanations():
    context = reviewed_context("L001")
    combined = " ".join(context["sections"]["Detailed teaching script"] + context["sections"]["Glossary"])
    assert "A data model defines" not in combined
    assert "is treated as a practical design or implementation concept" not in combined
    assert context["audit"]["structure_complete"]
    assert production_contract(lesson("L001"))["manuscript"]["file"].endswith(".docx")


def test_l001_ingest_repairs_cross_topic_definitions_before_validation():
    from zipfile import ZipFile
    from aivideo.manuscript_ingest import parse_manuscript_bytes
    from aivideo.manuscripts import ARCHIVE, manifest

    entry = manifest()["L001"]
    with ZipFile(ARCHIVE) as archive:
        pack = parse_manuscript_bytes(archive.read(entry["file"]), entry)

    definitions = {
        item["name"].casefold(): item["definition"]
        for item in pack["teaching_script"]["part_b_concepts"]
    }
    assert "A data model defines" not in definitions["browser/server mental model"]
    assert "is treated as a practical design or implementation concept" not in " ".join(definitions.values())
    assert not pack["validation"]["blockers"]
    assert len(pack["source_repairs"]) == 8
    assert len(pack["validation"]["review_flags"]) >= 8


def test_media_check_reports_unmet_real_capture():
    from aivideo.curriculum import teaching_plan
    row = lesson("L001")
    checks = media_checks(row["manuscript"], teaching_plan(row), "output")
    screen = next(check for check in checks if check["check"] == "manuscript_screen_demo")
    assert screen["pass"] is False


def test_l001_full_lesson_flow_and_starter_package():
    from io import BytesIO
    from zipfile import ZipFile
    from aivideo.curriculum_api import workbook

    contract = lesson_contract(reviewed_context("L001"))
    assert [segment["Segment"] for segment in contract["segments"]] == [
        "Opening and retrieval practice", "Concept explanation", "Instructor demonstration",
        "Guided practice", "Debugging lab", "Independent task and review",
    ]
    with ZipFile(BytesIO(workbook("L001").body)) as archive:
        names = set(archive.namelist())
        assert "L001_starter/index.html" in names
        assert "L001_broken/index.html" in names
        assert "debugging-record.md" in names
        assert "L001_solution/review.txt" not in names
    from aivideo.curriculum import teaching_plan
    checks = lesson_delivery_checks(reviewed_context("L001"), teaching_plan(lesson("L001")))
    demo = next(check for check in checks if check["part"] == "Instructor demonstration")
    assert demo["ready"] is False
