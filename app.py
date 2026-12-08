"""Studio backend.
Run:  uvicorn app:app --port 8080
      open http://localhost:8080
"""
import hashlib
import os
import re
import shutil
from pathlib import Path
import threading
import uuid
from urllib.parse import quote
from datetime import datetime, timezone
from typing import Literal
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field, PrivateAttr

from aivideo.db import init_db, create_job, update_job, get_job, list_jobs, index_video, record_job_stage, get_job_stages
from aivideo.teacher.personas.schema import TeacherId
from aivideo.design.lesson_designer import Audience
from aivideo.visual_director import preview_visuals
from aivideo.course import read_course
from aivideo import curriculum
from aivideo.curriculum_api import router as curriculum_router
from aivideo.pipeline import build_video
from aivideo.media_files import MediaFiles
from aivideo.responsive_lesson import TITLE as RESPONSIVE_TITLE, build_responsive_lesson
from aivideo.tts import KOKORO_ARTISTS

BASE     = os.path.dirname(os.path.abspath(__file__))
JOBS_DIR = os.path.join(BASE, "output", "jobs")
os.makedirs(JOBS_DIR, exist_ok=True)

# Initialise SQLite on startup
init_db()

app = FastAPI(title="aivideo Studio")
app.include_router(curriculum_router)
studio_origin = os.environ.get("AIVIDEO_STUDIO_ORIGIN", "").strip().rstrip("/")


@app.middleware("http")
async def check_browser_write_origin(request: Request, call_next):
    origin = request.headers.get("origin")
    local_origin = f"{request.url.scheme}://{request.url.netloc}"
    if request.method == "POST" and origin and origin not in (local_origin, studio_origin):
        return JSONResponse({"detail": "This Studio origin is not allowed."}, status_code=403)
    return await call_next(request)


if studio_origin:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[studio_origin],
        allow_methods=["GET", "HEAD", "POST"],
        allow_headers=["Content-Type", "Range"],
    )


# ── request model ─────────────────────────────────────────────────────────────
class JobRequest(BaseModel):
    _curriculum: dict | None = PrivateAttr(default=None)
    text: str
    topic: str | None = None
    engine: str = "kokoro"
    voice: str | None = None
    use_claude: bool = False
    independent: bool = False
    planner_mode: Literal["basic", "local", "cloud"] | None = None
    audience: Audience | None = None
    teacher_id: TeacherId | None = None
    format: str = "deep_dive"
    length: str = "default"
    focus: str = ""
    style: str = "auto"
    research_topic: str = ""
    quality: str = "standard"       # draft | standard | cinematic
    reduced_motion: bool = False
    low_bandwidth: bool = False
    # ── Adaptive learner profile ───────────────────────────────────────────────
    # Set any of these to activate adaptive personalisation on the main /api/jobs
    # endpoint — no need to use /api/jobs/adaptive separately.
    learning_style: str = ""        # visual | auditory | kinesthetic | reading_writing
    skill_level: str = ""           # beginner | intermediate | advanced
    pace_preference: str = ""       # slow | moderate | fast
    profile_preset: str = ""        # e.g. "visual_beginner" — overrides the three above

    def get_learner_profile(self):
        """Return a LearnerProfile when the request includes adaptive params, else None."""
        try:
            from aivideo.adaptive.profiles import (
                get_profile, LearnerProfile,
                LEARNING_STYLES, SKILL_LEVELS, PACE_PREFERENCES,
            )
            if self.profile_preset:
                return get_profile(self.profile_preset)
            if self.learning_style and self.learning_style in LEARNING_STYLES:
                return LearnerProfile(
                    learning_style  = self.learning_style,
                    skill_level     = self.skill_level     if self.skill_level     in SKILL_LEVELS     else "beginner",
                    pace_preference = self.pace_preference if self.pace_preference in PACE_PREFERENCES else "moderate",
                )
        except Exception:
            pass
        return None


# ── background worker ─────────────────────────────────────────────────────────
_render_lock = threading.Lock()
_worker_started = datetime.now(timezone.utc).isoformat()


_controls = threading.Condition()
_active_jobs = set()


class RenderStopped(BaseException):
    """Unwind through stage-level recovery handlers when the user ends a job."""


def _checkpoint(job_id):
    released_slot = False
    while True:
        with _controls:
            row = get_job(job_id)
            state = row["state"] if row else "cancelled"
            if state in ("pausing", "paused"):
                if job_id in _active_jobs and not released_slot:
                    _render_lock.release()
                    released_slot = True
                if state == "pausing":
                    update_job(job_id, state="paused", status="Paused at a render checkpoint")
                _controls.wait(timeout=1)
                continue
        if released_slot:
            _render_lock.acquire()
            released_slot = False
            continue
        if state in ("stopping", "cancelled"):
            raise RenderStopped()
        return


def _run(job_id: str, req: JobRequest | None = None) -> None:
    try:
        while True:
            _checkpoint(job_id)
            with _render_lock:
                with _controls:
                    row = get_job(job_id)
                    if not row or row["state"] in ("cancelled", "stopping"):
                        raise RenderStopped()
                    if row["state"] == "paused":
                        continue
                    _active_jobs.add(job_id)
                    update_job(job_id, state="running", status="Starting generation")
                try:
                    _render_job(job_id, req)
                finally:
                    with _controls:
                        _active_jobs.discard(job_id)
                return
    except RenderStopped:
        with _controls:
            if get_job(job_id):
                update_job(job_id, state="cancelled", status="Stopped by user")


def _render_job(job_id: str, req: JobRequest | None = None) -> None:
    outdir = os.path.join(JOBS_DIR, job_id)
    try:
        def progress(message):
            _checkpoint(job_id)
            update_job(job_id, status=message)

        previews = []

        def scene_ready(index, total, title):
            _checkpoint(job_id)
            previews.append({"title": title, "url": f"/files/{job_id}/clips/c_{index:02d}.mp4"})
            update_job(job_id, result_json={"render_preview": {"total": total, "scenes": previews}})

        if req is None:
            result = build_responsive_lesson(outdir, progress, scene_ready=scene_ready)
        else:
            result = build_video(
                req.text,
                outdir,
                req.topic,
                req.engine,
                req.voice,
                req.use_claude,
                fmt=req.format,
                length=req.length,
                focus=req.focus,
                style=req.style,
                quality=req.quality,
                research_topic=req.research_topic.strip(),
                independent=req.independent,
                planner_mode=req.planner_mode,
                audience=req.audience.model_dump(mode="json") if req.audience else None,
                teacher_id=req.teacher_id,
                reduced_motion=req.reduced_motion,
                low_bandwidth=req.low_bandwidth,
                curriculum=req._curriculum,
                learner_profile=req.get_learner_profile(),
                progress=progress,
                scene_ready=scene_ready,
                stage_ready=lambda stage, status, reason: record_job_stage(job_id, stage, status, reason),
            )
        with _controls:
            _checkpoint(job_id)
            # Index the video for analysis and future learning
            video_path = os.path.join(JOBS_DIR, job_id, "lesson.mp4")
            if os.path.exists(video_path):
                index_video(
                    job_id,
                    video_path,
                    total_seconds=result.get("total_seconds", 0),
                    scene_count=len(result.get("timeline", [])),
                    quality_score=result.get("qa", {}).get("overall_score"),
                )
            ready = result.get("qa", {}).get("ready", True)
            title = result.get("plan", {}).get("topic")
            update_job(job_id, state="done" if ready else "degraded",
                       **({"topic": title} if title else {}),
                       status="Ready" if ready else "Needs review", result_json=result)
    except Exception as e:
        import traceback as _tb
        record_job_stage(job_id, "job", "failed", str(e))
        update_job(job_id, state="error",
                   status=f"Failed: {e}",
                   traceback=_tb.format_exc())


def _job_response(job_id: str) -> dict:
    """Build the JSON response the UI expects from a job row."""
    job = get_job(job_id)
    if job is None:
        return {}
    job["stages"] = get_job_stages(job_id)
    if job.get("state") in ("done", "degraded"):
        base = f"/files/{job_id}"
        job.setdefault("video_url",       f"{base}/lesson.mp4")
        bandwidth_path = os.path.join(JOBS_DIR, job_id, "lesson-480p.mp4")
        if (os.path.isfile(bandwidth_path) and os.path.getsize(bandwidth_path)
                and any(stage["stage"] == "low_bandwidth" and stage["status"] == "ok" for stage in job["stages"])):
            job["low_bandwidth_url"] = f"{base}/lesson-480p.mp4"
        for extension in ("srt", "vtt"):
            if os.path.isfile(os.path.join(JOBS_DIR, job_id, f"captions.{extension}")):
                job.setdefault(f"{extension}_url", f"{base}/captions.{extension}")
        if os.path.isfile(os.path.join(JOBS_DIR, job_id, "cover.png")):
            job.setdefault("cover_url", f"{base}/cover.png")
        if os.path.isfile(os.path.join(JOBS_DIR, job_id, "poster.png")):
            job.setdefault("poster_url", f"{base}/poster.png")
        if os.path.isfile(os.path.join(JOBS_DIR, job_id, "07_qa_report.json")):
            job.setdefault("qa_url", f"{base}/07_qa_report.json")
        for filename, key in (("lesson_spec.json", "lesson_spec_url"), ("07_teaching_report.json", "teaching_report_url")):
            if os.path.isfile(os.path.join(JOBS_DIR, job_id, filename)):
                job.setdefault(key, f"{base}/{filename}")
        if os.path.isfile(os.path.join(JOBS_DIR, job_id, "visual_plan.json")):
            job.setdefault("visual_plan_url", f"{base}/visual_plan.json")
        for filename, key in (("teacher_plan.json", "teacher_plan_url"), ("self_review.json", "self_review_url")):
            if os.path.isfile(os.path.join(JOBS_DIR, job_id, filename)):
                job.setdefault(key, f"{base}/{filename}")
        if os.path.isfile(os.path.join(JOBS_DIR, job_id, "transcript.txt")):
            job.setdefault("transcript_url", f"{base}/transcript.txt")
        # ── Adaptive / new outputs ────────────────────────────────────────────
        for filename, key in (
            ("scene_plan_adapted.json",  "adapted_plan_url"),
            ("adaptation_report.json",   "adaptation_report_url"),
            ("learner_profile.json",     "learner_profile_url"),
            ("certificate.png",          "certificate_url"),
            ("next_lesson.png",          "next_lesson_url"),
        ):
            if os.path.isfile(os.path.join(JOBS_DIR, job_id, filename)):
                job.setdefault(key, f"{base}/{filename}")
        if job.get("lesson") == "cl01-responsive":
            job.setdefault("practice_url", f"{base}/practice.zip")
            job.setdefault("transcript_url", f"{base}/transcript.txt")
        else:
            job.setdefault("mindmap_url", f"{base}/mindmap.png")
            graphic = "visual-guide.png" if os.path.isfile(os.path.join(JOBS_DIR, job_id, "visual-guide.png")) else "infographic.png"
            job.setdefault("infographic_url", f"{base}/{graphic}")
            job.setdefault("report_url", f"{base}/report.html")
    return job


# ── API ───────────────────────────────────────────────────────────────────────
@app.post("/api/jobs")
def create_job_endpoint(req: JobRequest):
    if len(req.text.strip()) < 20:
        raise HTTPException(400, "Paste at least a couple of sentences of lesson text.")
    if len(req.text) > 20000:
        raise HTTPException(400, "Lesson text is limited to 20,000 characters.")
    if req.format not in ("deep_dive", "brief", "critique", "debate"):
        raise HTTPException(400, "Invalid format.")
    if req.length not in ("short", "default", "long"):
        raise HTTPException(400, "Invalid length.")
    if len(req.research_topic.strip()) > 160:
        raise HTTPException(400, "Research topics must be at most 160 characters.")
    if req.quality not in ("draft", "standard", "cinematic"):
        raise HTTPException(400, "Invalid quality.")
    if req.style not in ("auto", "classic", "whiteboard", "kawaii"):
        raise HTTPException(400, "Invalid visual style.")
    if req.engine == "mock":
        raise HTTPException(400, "Choose a production narration engine.")
    if req.engine == "kokoro" and req.voice and req.voice not in KOKORO_ARTISTS:
        raise HTTPException(400, "Choose a supported Kokoro voice artist.")
    if req.independent and req.engine == "edge_tts":
        raise HTTPException(400, "Choose a local voice artist for Independent mode.")
    job_id = _register_job(req, "Queued for local render...")
    threading.Thread(target=_run, args=(job_id, req), daemon=True).start()
    return _job_response(job_id)


def _register_job(req, status):
    job_id = uuid.uuid4().hex[:10]
    src_hash = hashlib.sha256(req.text.encode()).hexdigest()[:16]
    create_job(
        job_id,
        state="queued", status=status,
        format=req.format, length=req.length,
        style=req.style, quality=req.quality,
        engine=req.engine, topic=req.topic,
        source_hash=src_hash,
    )
    return job_id


def _run_course(jobs):
    for job_id, req in jobs:
        threading.Thread(target=_run, args=(job_id, req), daemon=True).start()


class CurriculumVideoOptions(BaseModel):
    quality: Literal["draft","standard","cinematic"] = "standard"
    voice: Literal["af_heart","am_michael","bf_emma","bm_george"] = "af_heart"
    reduced_motion: bool = False
    low_bandwidth: bool = False
    style: Literal["auto","classic","whiteboard","kawaii"] = "auto"


def curriculum_request(key, options):
    row = curriculum.lesson(key)
    req = JobRequest(text=row["brief"], topic=key+" · "+row["title"], independent=True,
                     planner_mode="basic", length="long", **options.model_dump())
    req._curriculum = row
    return req


@app.post("/api/curriculum/{key}/video")
def render_curriculum_lesson(key: str, options: CurriculumVideoOptions):
    if key not in curriculum.library()[1]:
        raise HTTPException(404, "Unknown curriculum lesson.")
    return create_job_endpoint(curriculum_request(key, options))


@app.post("/api/courses/docx")
def create_course(file: UploadFile = File(...), count: int = Form(5), start: int = Form(1),
                  voice: str = Form("af_heart"), quality: str = Form("standard")):
    if start < 1 or not 1 <= count <= 130 or voice not in KOKORO_ARTISTS or quality not in ("draft", "standard", "cinematic"):
        raise HTTPException(400, "Choose a valid first position, lesson count, voice and video quality.")
    data = file.file.read(8_000_001)
    if len(data) > 8_000_000:
        raise HTTPException(400, "Upload a DOCX under 8 MB.")
    try:
        lessons = curriculum.import_units(data)[start-1:start-1+count]
    except (BadZipFile, KeyError, ParseError, ValueError) as error:
        raise HTTPException(400, f"Could not read course lessons. {error}") from error
    if any(not 20 <= len(text) <= 20_000 for _, _, text in lessons):
        raise HTTPException(400, "Each lesson needs between 20 and 20,000 characters.")
    if not lessons:
        raise HTTPException(400, "The selected position is past the last lesson in this document.")
    known = {r["brief"]: key for key,r in curriculum.library()[1].items()}
    if any(text not in known for _, _, text in lessons) and health()["local_planner"] != "ready":
        raise HTTPException(503, "Start Studio with a configured local planner before generating a course.")
    jobs = []
    for number, title, text in lessons:
        req = JobRequest(text=text, topic=f"Lesson {number}: {title}", independent=True, engine="kokoro",
                         voice=voice, quality=quality, length="long")
        if text in known:
            req = curriculum_request(known[text], CurriculumVideoOptions(quality=quality,voice=voice))
        jobs.append((_register_job(req, "Queued for course generation…"), req))
    threading.Thread(target=_run_course, args=(jobs,), daemon=True).start()
    return {"jobs": [{"id": job_id, "topic": req.topic} for job_id, req in jobs]}


@app.post("/api/courses/inspect")
def inspect_course(file: UploadFile = File(...)):
    data = file.file.read(8_000_001)
    if len(data) > 8_000_000:
        raise HTTPException(400, "Upload a DOCX or manuscript ZIP under 8 MB.")
    try:
        from aivideo.manuscripts import identify_upload

        identified = identify_upload(data)
        units = curriculum.import_units(data)
    except (BadZipFile, KeyError, ParseError, ValueError) as error:
        raise HTTPException(400, f"Could not read lessons. {error}") from error
    kind = "manuscript library" if len(identified) > 1 else "lesson manuscript" if identified else "course document"
    first = identified[0] if identified else None
    review = curriculum.lesson(first)["manuscript"]["audit"] if first else None
    return {"kind":kind, "count":len(units), "first_lesson":units[0][1] if units else None,
            "first_id":first, "review":review}


@app.post("/api/manuscript/inspect")
def inspect_manuscript(file: UploadFile = File(...)):
    """Parse a single lesson manuscript docx and return its lesson_pack with
    validation results, production cues, and blocker list.  No video is built.
    Returns 422 if the manuscript has blocking content issues.
    """
    data = file.file.read(8_000_001)
    if len(data) > 8_000_000:
        raise HTTPException(400, "Upload a DOCX under 8 MB.")
    try:
        from aivideo.manuscript_ingest import parse_manuscript_bytes
        pack = parse_manuscript_bytes(data)
    except Exception as error:
        raise HTTPException(400, f"Could not parse manuscript: {error}") from error
    blockers = pack.get("validation", {}).get("blockers", [])
    if blockers:
        raise HTTPException(422, {
            "message": f"Manuscript has {len(blockers)} blocking issue(s) to fix before recording.",
            "blockers": blockers,
            "lesson_id": pack.get("lesson_id"),
        })
    return {
        "lesson_id": pack.get("lesson_id"),
        "title": pack.get("title"),
        "concepts": [c.get("name") for c in pack.get("teaching_script", {}).get("part_b_concepts", [])],
        "deliverable": pack.get("deliverable") or pack.get("independent_task", {}).get("deliverable"),
        "production_cues": pack.get("production_cues", {}),
        "demo_language": pack.get("teaching_script", {}).get("part_c_demo", {}).get("language"),
        "structure_complete": pack.get("validation", {}).get("structure_complete", False),
        "blocker_count": 0,
    }


@app.post("/api/manuscript/video")
def render_manuscript(
    file: UploadFile = File(...),
    voice: str = Form("af_heart"),
    quality: str = Form("standard"),
    style: str = Form("auto"),
):
    """Upload a single lesson manuscript docx and generate a video from it.
    Returns 422 immediately if the manuscript has blocking content issues.
    """
    if voice not in KOKORO_ARTISTS or quality not in ("draft", "standard", "cinematic"):
        raise HTTPException(400, "Invalid voice or quality setting.")
    data = file.file.read(8_000_001)
    if len(data) > 8_000_000:
        raise HTTPException(400, "Upload a DOCX under 8 MB.")
    try:
        from aivideo.manuscript_ingest import parse_manuscript_bytes
        pack = parse_manuscript_bytes(data)
    except Exception as error:
        raise HTTPException(400, f"Could not parse manuscript: {error}") from error

    blockers = pack.get("validation", {}).get("blockers", [])
    if blockers:
        raise HTTPException(422, {
            "message": f"Manuscript has {len(blockers)} blocking issue(s) to fix before recording.",
            "blockers": blockers,
            "lesson_id": pack.get("lesson_id"),
        })

    lesson_id = pack.get("lesson_id", "UNKNOWN")
    topic = lesson_id + " · " + pack.get("title", "Lesson")

    req = JobRequest(
        text=pack.get("deliverable") or pack.get("title", ""),
        topic=topic,
        engine="kokoro",
        voice=voice,
        quality=quality,
        style=style,
        length="long",
        independent=True,
        planner_mode="basic",
    )
    # Attach the pack so the pipeline knows to use manuscript_pipeline
    req._curriculum = {"_manuscript_pack": pack, "lesson_id": lesson_id,
                       "title": pack.get("title", ""), "edited": False}

    return create_job_endpoint(req)


@app.get("/api/jobs/{job_id}")
def get_job_endpoint(job_id: str):
    job = _job_response(job_id)
    if not job:
        raise HTTPException(404, "Unknown job")
    return job


@app.post("/api/lessons/cl01-responsive")
def create_responsive_lesson():
    job_id = uuid.uuid4().hex[:10]
    create_job(job_id, state="queued", status="Queued for the motion lesson...",
               format="deep_dive", length="default", style="classic",
               quality="cinematic", engine="windows" if os.name == "nt" else "espeak",
               topic=RESPONSIVE_TITLE, source_hash="cl01-responsive")
    threading.Thread(target=_run, args=(job_id,), daemon=True).start()
    return _job_response(job_id)


def downloadable_video(job_id, *, low_bandwidth=False):
    if not re.fullmatch(r"[0-9a-f]{10}", job_id):
        raise HTTPException(404, "Video not found.")
    job = get_job(job_id)
    path = os.path.join(JOBS_DIR, job_id, "lesson-480p.mp4" if low_bandwidth else "lesson.mp4")
    if not job or job["state"] not in ("done", "degraded") or not os.path.isfile(path):
        raise HTTPException(404, "Video not found.")
    title = (job.get("plan") or {}).get("topic") or job.get("topic") or "Lesson"
    stem = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "-", title).strip(" .")[:150].rstrip(" .")
    if re.fullmatch(r"(?i)(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?", stem):
        stem = f"Video - {stem}"
    suffix = " (480p)" if low_bandwidth else ""
    return path, f"{stem or 'Lesson'}{suffix}.mp4"


@app.get("/api/jobs/{job_id}/download")
def download_video(job_id: str, asset: Literal["video","transcript","srt","vtt","certificate","next_lesson"] = "video"):
    path, filename = downloadable_video(job_id)
    if asset == "certificate":
        cert_path = os.path.join(os.path.dirname(path), "certificate.png")
        if not os.path.isfile(cert_path):
            raise HTTPException(404, "Certificate not yet generated for this lesson.")
        return FileResponse(cert_path, media_type="image/png",
                            filename=filename.removesuffix(".mp4") + " - Certificate.png")
    if asset == "next_lesson":
        nl_path = os.path.join(os.path.dirname(path), "next_lesson.png")
        if not os.path.isfile(nl_path):
            raise HTTPException(404, "Next-lesson preview not available.")
        return FileResponse(nl_path, media_type="image/png",
                            filename=filename.removesuffix(".mp4") + " - Next Lesson.png")
    if asset != "video":
        source, suffix = {"transcript":("transcript.txt"," - Transcript.txt"),
                          "srt":("captions.srt"," - Captions.srt"),
                          "vtt":("captions.vtt"," - Captions.vtt")}[asset]
        path = os.path.join(os.path.dirname(path),source)
        if not os.path.isfile(path):
            raise HTTPException(404,"This file is unavailable for this video.")
        return FileResponse(path, filename=filename.removesuffix(".mp4")+suffix)
    return FileResponse(path, media_type="video/mp4", filename=filename)


@app.api_route("/api/jobs/{job_id}/play/{filename}", methods=["GET","HEAD"])
def play_named_video(job_id: str, filename: str, request: Request, low_bandwidth: bool = False):
    path, title = downloadable_video(job_id, low_bandwidth=low_bandwidth)
    response = job_media.file_response(path, os.stat(path), request.scope)
    response.headers["content-disposition"] = "inline; filename*=UTF-8''"+quote(title,safe="")
    return response


@app.post("/api/jobs/{job_id}/control/{action}")
def control_job(job_id: str, action: Literal["pause", "resume", "stop", "delete"]):
    from aivideo.db import delete_job_records

    with _controls:
        row = get_job(job_id)
        if not row:
            raise HTTPException(404, "Job no longer exists.")
        state = row["state"]
        if action == "delete":
            if state not in ("done", "degraded", "error", "cancelled") or job_id in _active_jobs:
                raise HTTPException(409, "Stop this job before deleting its files.")
            root = Path(JOBS_DIR).resolve()
            target = root / job_id
            if not re.fullmatch(r"[a-fA-F0-9]{10}", job_id) or target.resolve().parent != root or target.resolve() != target:
                raise HTTPException(400, "Invalid job directory.")
            try:
                if target.exists():
                    shutil.rmtree(target)
            except OSError as exc:
                raise HTTPException(409, "Close any open render files and retry deletion.") from exc
            delete_job_records(job_id)
            return {"state":"deleted"}
        if action=="pause" and state in ("running","queued"):
            active = state=="running"
            state, message = ("pausing","Pause requested at the next checkpoint") if active else ("paused","Paused in queue")
        elif action=="resume" and state in ("paused","pausing"):
            if row["created_at"] < _worker_started and job_id not in _active_jobs:
                raise HTTPException(409, "The original worker exited. Submit the lesson again.")
            state = "running" if job_id in _active_jobs else "queued"
            message = "Resuming render" if state=="running" else "Queued to resume"
        elif action=="stop" and state in ("queued","paused","pausing","running","stopping"):
            if job_id in _active_jobs:
                state, message = "stopping","Stopping at the next checkpoint"
            else:
                state, message = "cancelled","Stopped by user"
        else:
            raise HTTPException(409, "Job state changed. Refresh the queue.")
        update_job(job_id,state=state,status=message)
        _controls.notify_all()
        return {"state":state,"status":message}


@app.get("/api/render-queue")
def render_queue():
    from aivideo.db import active_render_jobs
    return active_render_jobs(_worker_started)


@app.get("/api/videos")
def video_history_endpoint(limit: int = 20):
    """Return recently generated videos from the DB index."""
    from aivideo.db import video_history
    return video_history(limit=limit)


@app.get("/api/jobs")
def list_jobs_endpoint(limit: int = 20, offset: int = 0):
    """List recent jobs — used by the history panel."""
    return list_jobs(limit=limit, offset=offset)


@app.get("/api/health")
def health():
    configured = bool(os.environ.get("AIVIDEO_LOCAL_MODEL"))
    ready = False
    if configured:
        import httpx

        url = ("http://127.0.0.1:11435/health" if os.environ.get("AIVIDEO_LOCAL_RUNTIME") == "llama.cpp"
               else "http://127.0.0.1:11434/api/tags")
        try:
            with httpx.Client(trust_env=False, timeout=0.8) as client:
                ready = client.get(url).is_success
        except httpx.HTTPError:
            pass
    return {
        "local_planner": "ready" if ready else "unavailable" if configured else "rules",
        "ok": True,
        "claude_planning": bool(os.environ.get("ANTHROPIC_API_KEY")),
        "db": os.path.exists(os.path.join(BASE, "output", "jobs.db")),
    }


@app.get("/api/teachers")
def teacher_options(level: Literal["beginner", "intermediate", "advanced"] | None = None,
                    goal: Literal["deadline", "explore"] | None = None):
    from typing import get_args
    from aivideo.teacher.loop import recommend
    from aivideo.teacher.profiles import profile_for

    identifier, reason = recommend(level, goal)
    return {"recommended": identifier, "reason": reason,
            "teachers": [profile_for(item).model_dump(mode="json") for item in get_args(TeacherId)]}


class SuggestRequest(BaseModel):
    text: str


@app.post("/api/suggest-topics")
def suggest_topics(req: SuggestRequest):
    """Return 3 keyword-extracted focus topic suggestions."""
    import re
    from collections import Counter
    STOP = set("a an the and or but of to in on for with as at by from is are was were be it "
               "its this that these those can will would should not so than too very into about "
               "their there which what when where who how also more most such other each many "
               "any some you we they them he she".split())
    words = [w for w in re.findall(r"[A-Za-z][A-Za-z'\-]+", req.text.lower())
             if w not in STOP and len(w) > 4]
    top = [w.capitalize() for w, _ in Counter(words).most_common(12)]
    suggestions: list[str] = []
    for i in range(0, min(6, len(top)-1), 2):
        suggestions.append(f"{top[i]} & {top[i+1]}")
    suggestions = suggestions[:3]
    if len(suggestions) < 3:
        suggestions += [top[j] for j in range(len(suggestions)*2, len(top))][:3-len(suggestions)]
    return {"topics": suggestions[:3]}


job_media = MediaFiles(directory=JOBS_DIR)
app.mount("/files", job_media, name="files")


class VisualPreviewRequest(BaseModel):
    text: str = Field(default="", max_length=20000)
    topic: str | None = Field(default=None, max_length=160)
    format: Literal["deep_dive", "brief", "critique", "debate"] = "deep_dive"
    length: Literal["short", "default", "long"] = "default"
    focus: str = Field(default="", max_length=500)


@app.post("/api/visual-plan")
def get_visual_preview(request: VisualPreviewRequest):
    try:
        return preview_visuals(request.text, (request.topic or "").strip() or None,
                               request.format, request.length, request.focus)
    except ValueError as error:
        raise HTTPException(422, str(error)) from error


@app.get("/api/visual-library/pack")
def download_visual_pack():
    path = os.path.join(BASE, "visual_library", "studio-visual-pack.zip")
    if not os.path.isfile(path):
        raise HTTPException(404, "The visual resource pack is unavailable.")
    return FileResponse(path, filename="studio-visual-pack.zip", media_type="application/zip")


@app.get("/")
def index():
    return FileResponse(os.path.join(BASE, "static", "index.html"))


# ── Adaptive teaching endpoints ───────────────────────────────────────────────
# These are ADDITIVE — no existing endpoint is modified.
# Gated by AIVIDEO_ADAPTIVE=1; returns 503 when the flag is off so callers
# get a clear error rather than a silent no-op.

class AdaptiveJobRequest(BaseModel):
    """Request model for the adaptive generation endpoint.

    All fields except ``profile_name`` mirror ``JobRequest`` exactly so the
    Studio form can share the same payload builder.
    """
    text:           str
    profile_name:   str                      # e.g. "visual_beginner"
    topic:          str | None = None
    engine:         str = "kokoro"
    voice:          str | None = None
    use_claude:     bool = False
    independent:    bool = False
    planner_mode:   Literal["basic", "local", "cloud"] | None = None
    teacher_id:     TeacherId | None = None
    format:         str = "deep_dive"
    length:         str = "default"
    focus:          str = ""
    style:          str = "auto"
    research_topic: str = ""
    quality:        str = "standard"
    reduced_motion: bool = False
    low_bandwidth:  bool = False


@app.get("/api/adaptive/profiles")
def list_adaptive_profiles():
    """Return all available learner profile names and their metadata.

    Available regardless of the AIVIDEO_ADAPTIVE flag — the UI uses this
    to populate the profile selector.
    """
    from aivideo.adaptive.profiles import list_profiles, get_profile
    return {
        name: get_profile(name).to_dict()
        for name in list_profiles()
    }


@app.get("/api/adaptive/difficulty-bands")
def list_difficulty_bands():
    """Return all curriculum difficulty bands (L001-L020 Foundation, etc.)."""
    from aivideo.adaptive.difficulty import all_bands
    return {"bands": all_bands()}


@app.get("/api/adaptive/difficulty-bands/{lesson_id}")
def get_lesson_band(lesson_id: str):
    """Return the difficulty band and recommended profile for a lesson id."""
    from aivideo.adaptive.difficulty import band_for_lesson, scaffold_level_for_lesson
    band = band_for_lesson(lesson_id)
    return {
        "lesson_id":    lesson_id,
        "band":         band.name,
        "lessons":      f"L{band.first:03d}-L{band.last:03d}",
        "assume":       band.assume,
        "scaffold":     band.scaffold,
        "description":  band.description,
    }


@app.post("/api/jobs/adaptive")
def create_adaptive_job(req: AdaptiveJobRequest):
    """Submit an adaptive lesson generation job.

    Requires AIVIDEO_ADAPTIVE=1 in the server environment.
    Returns the same ``{job_id}`` shape as ``POST /api/jobs``.
    """
    from aivideo.adaptive import ENABLED
    if not ENABLED:
        raise HTTPException(
            503,
            "Adaptive generation is not enabled on this server. "
            "Set AIVIDEO_ADAPTIVE=1 and restart."
        )

    from aivideo.adaptive.profiles import get_profile
    try:
        profile = get_profile(req.profile_name)
    except KeyError as exc:
        raise HTTPException(400, str(exc)) from exc

    job_id = str(uuid.uuid4())
    create_job(job_id, source_hash=hashlib.md5(req.text.encode()).hexdigest(),
               settings={
                   "profile":  req.profile_name,
                   "format":   req.format,
                   "quality":  req.quality,
                   "engine":   req.engine,
                   "adaptive": True,
               })

    threading.Thread(
        target=_run_adaptive_job,
        args=(job_id, req, profile),
        daemon=True,
    ).start()

    return {"job_id": job_id}


def _run_adaptive_job(job_id: str, req: AdaptiveJobRequest, profile) -> None:
    """Background worker for adaptive jobs — mirrors ``_run`` / ``_render_job``."""
    outdir = os.path.join(JOBS_DIR, job_id)
    try:
        update_job(job_id, state="running", status="Starting adaptive generation")

        def progress(message):
            update_job(job_id, status=message)

        previews = []

        def scene_ready(index, total, title):
            previews.append({"title": title, "url": f"/files/{job_id}/clips/c_{index:02d}.mp4"})
            update_job(job_id, result_json={"render_preview": {"total": total, "scenes": previews}})

        from aivideo.adaptive.pipeline_wrapper import build_adaptive_video
        result = build_adaptive_video(
            text    = req.text,
            outdir  = outdir,
            profile = profile,
            topic   = req.topic,
            engine  = req.engine,
            voice   = req.voice,
            use_claude   = req.use_claude,
            independent  = req.independent,
            planner_mode = req.planner_mode,
            fmt          = req.format,
            length       = req.length,
            focus        = req.focus,
            style        = req.style,
            quality      = req.quality,
            research_topic = req.research_topic.strip(),
            reduced_motion = req.reduced_motion,
            low_bandwidth  = req.low_bandwidth,
            teacher_id     = getattr(req, "teacher_id", None),
            learner_profile = profile,
            progress    = progress,
            scene_ready = scene_ready,
            stage_ready = lambda stage, status, reason: record_job_stage(
                job_id, stage, status, reason
            ),
        )

        video_path = os.path.join(JOBS_DIR, job_id, "lesson.mp4")
        if os.path.exists(video_path):
            index_video(
                job_id, video_path,
                total_seconds = result.get("total_seconds", 0) if result else 0,
                scene_count   = len(result.get("timeline", [])) if result else 0,
                quality_score = result.get("qa", {}).get("overall_score") if result else None,
            )

        ready = (result or {}).get("qa", {}).get("ready", True)
        title = (result or {}).get("plan", {}).get("topic")
        update_job(
            job_id,
            state  = "done" if ready else "degraded",
            status = "Ready" if ready else "Needs review",
            **({"topic": title} if title else {}),
            result_json = result or {},
        )

    except Exception as exc:
        import traceback as _tb
        record_job_stage(job_id, "job", "failed", str(exc))
        update_job(job_id, state="error",
                   status=f"Failed: {exc}",
                   traceback=_tb.format_exc())


# ── Batch adaptive generation endpoint ───────────────────────────────────────

class BatchRequest(BaseModel):
    """Request to generate one lesson across multiple learner profiles."""
    text:         str
    lesson_id:    str = "L001"
    topic:        str | None = None
    profiles:     list[str] = []        # empty = all three default beginner profiles
    quality:      str = "draft"
    engine:       str = "kokoro"
    voice:        str | None = None
    teacher_id:   TeacherId | None = None


@app.post("/api/jobs/batch")
def create_batch_job(req: BatchRequest):
    """Submit a batch job: generate one video per learner profile for a lesson.

    Returns a list of job_ids, one per profile.  Each job can be polled
    via GET /api/jobs/{job_id}.
    """
    from aivideo.adaptive.profiles import get_profile, list_profiles, DEFAULT_PROFILES  # noqa: F401
    from aivideo.adaptive.batch import DEFAULT_PROFILES as _DEF_PROFILES

    profiles = req.profiles or _DEF_PROFILES
    job_ids  = []

    for profile_name in profiles:
        try:
            get_profile(profile_name)       # validate
        except KeyError:
            raise HTTPException(400, f"Unknown profile: {profile_name!r}")

        job_id = str(uuid.uuid4())
        create_job(
            job_id,
            source_hash = hashlib.md5(req.text.encode()).hexdigest(),
            settings    = {
                "profile":   profile_name,
                "lesson_id": req.lesson_id,
                "quality":   req.quality,
                "engine":    req.engine,
                "batch":     True,
            },
        )
        threading.Thread(
            target = _run_batch_job,
            args   = (job_id, req, profile_name),
            daemon = True,
        ).start()
        job_ids.append({"job_id": job_id, "profile": profile_name})

    return {"jobs": job_ids, "lesson_id": req.lesson_id,
            "total": len(job_ids)}


def _run_batch_job(job_id: str, req: BatchRequest, profile_name: str) -> None:
    """Background worker for one batch-job slot."""
    outdir = os.path.join(JOBS_DIR, job_id)
    try:
        update_job(job_id, state="running",
                   status=f"Starting {profile_name} generation")

        def progress(msg):
            update_job(job_id, status=msg)

        previews = []

        def scene_ready(index, total, title):
            previews.append({"title": title,
                              "url": f"/files/{job_id}/clips/c_{index:02d}.mp4"})
            update_job(job_id, result_json={
                "render_preview": {"total": total, "scenes": previews}})

        from aivideo.adaptive.profiles import get_profile
        from aivideo.pipeline import build_video

        profile = get_profile(profile_name)

        # Apply curriculum difficulty band tightening
        from aivideo.adaptive.difficulty import band_for_lesson
        band = band_for_lesson(req.lesson_id)
        from aivideo.adaptive.batch import _skill_rank
        if _skill_rank(band.scaffold) < _skill_rank(profile.skill_level):
            profile = profile.copy(skill_level=band.scaffold)

        result = build_video(
            req.text,
            outdir,
            topic          = req.topic,
            engine         = req.engine,
            voice          = req.voice,
            quality        = req.quality,
            teacher_id     = req.teacher_id,
            learner_profile= profile,
            progress       = progress,
            scene_ready    = scene_ready,
            stage_ready    = lambda stage, status, reason: record_job_stage(
                job_id, stage, status, reason),
        )

        video_path = os.path.join(outdir, "lesson.mp4")
        if os.path.exists(video_path):
            index_video(
                job_id, video_path,
                total_seconds = (result or {}).get("total_seconds", 0),
                scene_count   = len((result or {}).get("timeline", [])),
                quality_score = (result or {}).get("qa", {}).get("overall_score"),
            )

        ready = (result or {}).get("qa", {}).get("ready", True)
        title = (result or {}).get("plan", {}).get("topic")
        update_job(
            job_id,
            state       = "done" if ready else "degraded",
            status      = "Ready" if ready else "Needs review",
            result_json = result or {},
            **({"topic": title} if title else {}),
        )

    except Exception as exc:
        import traceback as _tb
        record_job_stage(job_id, "job", "failed", str(exc))
        update_job(job_id, state="error",
                   status=f"Failed: {exc}",
                   traceback=_tb.format_exc())
