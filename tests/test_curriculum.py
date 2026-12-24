from io import BytesIO
from uuid import uuid4
from zipfile import ZipFile

from fastapi.testclient import TestClient
import pytest

import app
from aivideo import curriculum
from aivideo.qa.text_checks import copied_narration, repeated_teaching, validate_text
from aivideo.visual_director import choose_lesson_visuals


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(curriculum, "MEMORY", tmp_path / "memory.sqlite")
    return TestClient(app.app)


def test_all_installed_plans_keep_requirements_after_direction(client):
    units = client.get("/api/curriculum").json()["lessons"]
    assert len(units) == 153
    assert len({item["course_id"] for item in units}) == 10
    assert len({item["lesson_id"] for item in units}) == len(units)
    assert set(curriculum.examples()) == {item["lesson_id"] for item in units}
    for item in units:
        row = curriculum.lesson(item["lesson_id"])
        plan = curriculum.teaching_plan(row)
        choose_lesson_visuals(plan, row["brief"], [])
        evidence = curriculum.coverage(row, plan)
        assert all(evidence["requirements"].values()), item
        assert not evidence["concepts_to_review"], item
        assert not copied_narration(plan, row["brief"]), item
        assert not repeated_teaching(plan), item
        assert not validate_text(plan, row["brief"]), item


def test_example_correction_changes_next_render_and_rejects_stale_or_empty(client, monkeypatch):
    row = client.get("/api/curriculum/L023").json()
    payload = {**row["example"], "example_revision":row["example_revision"]}
    invalid = {**payload, "example":"for", "result":"while"}
    assert client.post("/api/curriculum/L023/example", json=invalid).status_code == 422
    payload.update(example='const queue = ["alpha", "beta"];\nfor (const task of queue) {\n  console.log(task);\n}',
                   result="alpha\nbeta")
    updated = client.post("/api/curriculum/L023/example", json=payload)
    assert updated.status_code == 200
    assert updated.json()["example_revision"] != row["example_revision"]
    assert client.post("/api/curriculum/L023/example", json=payload).status_code == 409
    captured = []
    monkeypatch.setattr(app, "create_job_endpoint", lambda req: captured.append(req) or {"id":"test"})
    assert client.post("/api/curriculum/L023/video",json={"reduced_motion":True}).is_success
    req = captured[0]
    assert req.reduced_motion and req.independent and req.planner_mode == "basic"
    trace = next(s for s in curriculum.teaching_plan(req._curriculum).scenes if s.visual.get("type")=="iteration_trace")
    assert trace.visual["values"] == ["alpha","beta"]


def test_local_attempt_assessment_reference_and_isolation(client):
    key = "/api/curriculum/L023"
    learner = str(uuid4())
    row = client.get(key).json()
    body = {"learner":learner, "version":row["version"], "example_revision":row["example_revision"],
            "work":"for (const item of tickets) { console.log(item); }", "reasoning":"The current ticket is logged each time."}
    def files():
        return ZipFile(BytesIO(client.get(key+"/workbook", params={"learner":learner}).content)).namelist()
    assert "starter.js" in files() and "reference.js" not in files()
    assert client.post(key+"/attempts", json={**body,"version":"older"}).status_code == 409
    attempt = client.post(key+"/attempts",json=body).json()
    assert attempt["loop_form_matched"] and attempt["project"] == "Awaiting instructor review"
    assert "reference.js" in files()
    assert not client.get(key+"/attempts/"+str(uuid4())).json()
    assert not client.get("/api/curriculum/L024/attempts/"+learner).json()
    review = {"learner":learner, "outcome":"Revision requested","note":"Also show what happens with no tickets."}
    assert client.post(key+"/attempts/"+attempt["id"]+"/review",json=review).is_success
    record = client.get(key+"/attempts/"+learner).json()[0]
    assert record["work"] == body["work"] and record["feedback"]["instructor_note"] == review["note"]


def test_docx_range_reaches_last_core_lesson(client, monkeypatch):
    class Deferred:
        def __init__(self, **kwargs):
            self.jobs = kwargs["args"][0]
        def start(self):
            pass
    selected = []
    monkeypatch.setattr(app.threading, "Thread", Deferred)
    monkeypatch.setattr(app, "_register_job", lambda req, status: selected.append(req._curriculum["lesson_id"]) or "test")
    doc = next(curriculum.PACK.glob("CL05*.docx"))
    # Call the sync handler directly to keep the test's thread stub away from the ASGI transport.
    from fastapi import UploadFile
    with doc.open("rb") as file:
        response = app.create_course(
            UploadFile(file), count=5, start=21, voice="af_heart", quality="standard",
            include_music=True, include_captions=True, narration_speed=1.0, style="auto",
            source_design_native=True, generated_html_capture=True, teacher_id=None,
            subject_id=None, learner_id=None, profile_preset=None, learning_style=None,
            skill_level=None, pace_preference=None, teaching_format=None,
            explanation_depth="detailed", teaching_persona=None, visual_detail=None,
            theme="auto", selected_outputs=["video"],
        )
    assert selected == [f"L{i}" for i in range(101,106)]
    assert len(response["jobs"]) == 5


def test_course_production_targets_and_supplement(client):
    row = client.get("/api/curriculum/L023").json()
    policy = row["production"]
    assert policy["video_minutes"] == [5,None]
    assert policy["lesson_duration"] == "90–120 minutes"
    assert policy["assigned_requirements"]["debug_tool"] == "browser DevTools"
    assert len(policy["course_rubric"]) == 6
    assert "browser DevTools" in policy["source_sections"]["Demonstration"][-1]
    assert len(policy["outline"]) == 10 and len(row["knowledge_check"]) == 3
    plan = curriculum.teaching_plan(curriculum.lesson("L023"))
    roles = [s.teaching_role for s in plan.scenes]
    assert roles.index("guided_practice") < roles.index("misconception")
    assert sum(len(s.narration.split()) for s in plan.scenes) >= 825
    assert not client.get("/api/curriculum/EL01-M01").json()["production"]["lesson_duration"]
    entries = curriculum.import_units(next(curriculum.PACK.glob("07*.docx")).read_bytes())
    assert len(entries)==28
    assert entries[-1][1] == curriculum.library()[1]["FREE-AI-STARTER-L08"]["title"]
    assert [curriculum.check_runtime(policy["video_minutes"],s)["pass"] for s in
            (123.2,299.9,300,720,720.1,5400)] == [False,False,True,True,True,True]


def test_short_course_stops_without_planner_and_preserves_source(client, monkeypatch):
    from aivideo.curriculum_direction import develop_unit
    monkeypatch.delenv("AIVIDEO_LOCAL_MODEL", raising=False)
    row = curriculum.lesson("L049")
    plan = curriculum.teaching_plan(row)
    with pytest.raises(ValueError,match="duration|runtime"):
        develop_unit(row,plan)
    assert row["brief"] == curriculum.production_contract(row)["brief"]
    assert row["example"]["example"] in next(s.visual["panels"] for s in plan.scenes if s.teaching_role=="worked_example")


def test_shorter_valid_scenes_accumulate_across_planner_rounds(client, monkeypatch):
    import json
    import httpx
    from aivideo.curriculum_direction import develop_unit

    row = curriculum.lesson("L049")
    plan = curriculum.teaching_plan(row)
    original = [s.narration for s in plan.scenes]
    requests = []

    def reply(request):
        messages = json.loads(request.content)["messages"]
        evidence = json.loads(messages[1]["content"])["evidence_choices"][0]
        requests.append(messages)
        entries = []
        for i in range(8):
            n = len(requests)*8+i
            case = curriculum.examples()[f"L{41+n:03}"]
            entries.append({"role":"explain","concept":"CSV","title":f"Inspect CSV batch {n}",
                "action":f"Parse row {n}", "observation":f"Record {n}", "evidence":evidence,
                "narration":" ".join(case[k] for k in ("explanation","symptom","fix"))})
        return httpx.Response(200,json={"message":{"content":json.dumps({"scenes":entries})}})

    test_model = httpx.Client(transport=httpx.MockTransport(reply))
    monkeypatch.setattr(httpx,"Client",lambda **kwargs:test_model)
    monkeypatch.setenv("AIVIDEO_LOCAL_MODEL","test-model")
    monkeypatch.setenv("AIVIDEO_LOCAL_RUNTIME","ollama")
    develop_unit(row,plan)
    assert len(requests)>=2
    assert all(any(s.narration==text for s in plan.scenes) for text in original)
    assert sum(len(s.narration.split()) for s in plan.scenes)>=825
