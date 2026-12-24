"""Studio backend.
Run:  uvicorn app:app --port 8080
      open http://localhost:8080
"""
import hashlib
import json
import os
import re
import shutil
import tempfile
import time
from io import BytesIO
from pathlib import Path
import threading
import uuid
from urllib.parse import quote
from datetime import datetime, timezone
from typing import Literal
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile, ZipFile

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, PrivateAttr

from aivideo.db import (
    DESIGN_CONTRACT_VERSION, JOB_REQUEST_CONTRACT_VERSION,
    init_db, create_job, update_job, get_job, list_jobs, index_video,
    record_job_stage, get_job_stages,
)
from aivideo.teacher.personas.schema import TeacherId
from aivideo.design.lesson_designer import Audience
from aivideo.visual_director import preview_visuals
from aivideo.course import read_course
from aivideo import curriculum
from aivideo.upload_safety import (
    read_upload_limited, validate_archive_bytes,
)
from aivideo.curriculum_api import router as curriculum_router
from aivideo.pipeline import build_video
from aivideo.media_files import MediaFiles
from aivideo.responsive_lesson import TITLE as RESPONSIVE_TITLE, build_responsive_lesson
from aivideo.tts import KOKORO_ARTISTS
from aivideo.adaptive.learner_state import LearnerStateStore

BASE     = os.path.dirname(os.path.abspath(__file__))
JOBS_DIR = os.path.join(BASE, "output", "jobs")
VALID_SELECTED_OUTPUTS = {"video", "audio_explanation", "study_guide", "flashcards", "quiz", "visual_summary", "slides", "infographic"}
os.makedirs(JOBS_DIR, exist_ok=True)
LEARNER_STATE_DIR = os.path.join(BASE, "output", "learners")
learner_state_store = LearnerStateStore(LEARNER_STATE_DIR)
LESSON_REVIEW_DIR = os.path.join(BASE, "output", "previews", "lesson_001_real_design_settings_review")
os.makedirs(LESSON_REVIEW_DIR, exist_ok=True)
CURRICULUM_WORKSPACES_DIR = os.path.join(BASE, "output", "curriculum_workspaces")
os.makedirs(CURRICULUM_WORKSPACES_DIR, exist_ok=True)

# Initialise SQLite on startup
init_db()

app = FastAPI(title="aivideo Studio")
app.include_router(curriculum_router)
app.mount("/lesson-001-design-review/assets", StaticFiles(directory=LESSON_REVIEW_DIR), name="lesson-001-review-assets")
app.mount("/curriculum-workspaces", StaticFiles(directory=CURRICULUM_WORKSPACES_DIR), name="curriculum-workspaces")
SCENE_DESIGN_GALLERY_DIR = Path(BASE) / "output" / "previews"
SCENE_DESIGN_CAPTURE_DIR = SCENE_DESIGN_GALLERY_DIR / "all_130_design_route_captures"
if SCENE_DESIGN_CAPTURE_DIR.is_dir():
    app.mount("/scene-design-gallery/assets", StaticFiles(directory=SCENE_DESIGN_CAPTURE_DIR), name="scene-design-gallery-assets")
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
    _prebuilt_plan: dict | None = PrivateAttr(default=None)
    text: str = Field(min_length=20, max_length=60_000)
    topic: str | None = None
    engine: str = "kokoro"
    voice: str | None = None
    use_claude: bool = False
    independent: bool = False
    planner_mode: Literal["basic", "local", "cloud"] | None = None
    audience: Audience | None = None
    teacher_id: TeacherId | None = None
    subject_id: str | None = None
    learner_id: str | None = None
    # Learner adaptation is deliberately opt-in.  ``None``/empty values keep
    # the existing renderer path unchanged; a preset wins over manual fields.
    learning_style: str | None = None
    skill_level: str | None = None
    pace_preference: str | None = None
    profile_preset: str | None = None
    format: str = "deep_dive"
    length: str = "default"
    focus: str = ""
    style: str = "auto"
    research_topic: str = ""
    quality: str = "standard"       # draft | standard | cinematic
    reduced_motion: bool = False
    low_bandwidth: bool = False
    include_music: bool = True
    include_captions: bool = True
    narration_speed: float = Field(default=1.0, ge=0.75, le=1.25)
    source_design_native: bool = True
    generated_html_capture: bool = True
    # Small public teaching contract. Historical fields above remain accepted
    # for API and saved-job compatibility.
    teaching_format: str | None = None
    explanation_depth: Literal["brief", "detailed"] | None = None
    teaching_persona: str | None = None
    visual_detail: str | None = None
    theme: str = "auto"
    selected_outputs: list[str] = Field(default_factory=lambda: ["video"])
    preview_id: str | None = None

    def get_learner_profile(self):
        """Resolve the optional learner settings into a validated profile.

        Invalid optional settings return ``None`` so direct callers can keep
        the legacy behavior.  HTTP endpoints validate an explicitly supplied
        adaptive setting and return a useful 400 instead of silently
        generating an unadapted lesson.
        """
        from aivideo.adaptive.profiles import LearnerProfile, get_profile

        preset = (self.profile_preset or "").strip()
        if preset:
            try:
                return get_profile(preset)
            except KeyError:
                return None

        values = {
            "learning_style": self.learning_style,
            "skill_level": self.skill_level,
            "pace_preference": self.pace_preference,
        }
        if not any(str(value or "").strip() for value in values.values()):
            return None
        if any(value is not None and not str(value).strip() for value in values.values()):
            return None
        try:
            return LearnerProfile(
                learning_style=values["learning_style"] or "visual",
                skill_level=values["skill_level"] or "beginner",
                pace_preference=values["pace_preference"] or "moderate",
            )
        except ValueError:
            return None


class AdaptiveJobRequest(JobRequest):
    """Named request contract for callers that explicitly want adaptation."""


class ScenePreviewRequest(BaseModel):
    scene_index: int = Field(ge=0)
    narration: str | None = None
    desktop_steps: list[dict] | None = None
    actions: list[list] | None = None
    voice: str | None = None
    include_music: bool = True
    narration_speed: float = Field(default=1.0, ge=0.75, le=1.25)


class ProductionPreviewRequest(JobRequest):
    """Settings and source used to build the pre-generation review plan."""


@app.post("/api/production/preview-plan")
def create_production_preview_plan(req: ProductionPreviewRequest):
    if len(req.text.strip()) < 20:
        raise HTTPException(400, "Enter at least 20 characters of lesson text.")
    if req.engine == "mock":
        raise HTTPException(400, "Choose a production narration engine.")
    if req.subject_id:
        from aivideo.subject_library import get_subject
        if get_subject(req.subject_id) is None:
            raise HTTPException(400, "Choose a supported subject or leave Subject on Auto.")

    known = {row["brief"]: key for key, row in curriculum.library()[1].items()}
    if req.text.strip() in known:
        req._curriculum = curriculum.lesson(known[req.text.strip()])
    return _build_pre_generation_plan(req)


def _build_pre_generation_plan(req: ProductionPreviewRequest):
    preview_id = uuid.uuid4().hex[:16]
    previews_root = Path(JOBS_DIR).parent / "scene_previews" / "pre_generation"
    preview_dir = previews_root / preview_id
    preview_dir.mkdir(parents=True, exist_ok=False)
    run_dir = Path(tempfile.mkdtemp(prefix="plan-", dir=str(previews_root)))
    try:
        # Preserve the registered lesson route only when the submitted source
        # exactly matches that lesson's current brief.
        result = build_video(
            req.text, str(run_dir), req.topic, req.engine, req.voice,
            req.use_claude, fmt=req.format, length=req.length, focus=req.focus,
            style=req.style, quality=req.quality, research_topic=req.research_topic,
            independent=req.independent, planner_mode=req.planner_mode,
            audience=req.audience.model_dump(mode="json") if req.audience else None,
            teacher_id=req.teacher_id, reduced_motion=req.reduced_motion,
            low_bandwidth=req.low_bandwidth, include_music=req.include_music,
            include_captions=req.include_captions, narration_speed=req.narration_speed,
            subject_id=req.subject_id, learner_id=req.learner_id,
            learner_profile=req.get_learner_profile(),
            source_design_native=req.source_design_native,
            generated_html_capture=req.generated_html_capture,
            teaching_format=req.teaching_format,
            explanation_depth=req.explanation_depth,
            teaching_persona=req.teaching_persona,
            visual_detail=req.visual_detail, theme=req.theme,
            selected_outputs=["video"], curriculum=req._curriculum,
            preview_only=True,
        )
        plan = result.get("plan")
        if not isinstance(plan, dict) or not plan.get("scenes"):
            raise ValueError("The production planner returned no scenes to review.")
        route_report = SCENE_DESIGN_GALLERY_DIR / "all_130_scene_route_verification.json"
        if route_report.is_file():
            try:
                route_data = json.loads(route_report.read_text(encoding="utf-8"))
                detail = str(result.get("visual_detail") or req.visual_detail or "detailed").casefold()
                setting = "basic" if detail == "basic" else "detailed"
                lesson_routes = {}
                for lesson in route_data.get("settings", {}).get(setting, {}).get("lessons", []):
                    for route in lesson.get("scenes", []):
                        lesson_routes[str(route.get("scene_id") or "")] = route
                for scene in plan["scenes"]:
                    visual = scene.get("visual") if isinstance(scene.get("visual"), dict) else {}
                    source_design = visual.get("source_design") if isinstance(visual.get("source_design"), dict) else {}
                    scene_id = str(source_design.get("scene_id") or "")
                    route = lesson_routes.get(scene_id)
                    if route and route.get("capture"):
                        filename = Path(str(route["capture"])).name
                        image_path = (SCENE_DESIGN_CAPTURE_DIR / filename).resolve()
                        if image_path.parent == SCENE_DESIGN_CAPTURE_DIR.resolve() and image_path.is_file():
                            visual["preflight_image_url"] = f"/scene-design-gallery/assets/{filename}"
                            visual["preflight_image_label"] = (
                                f"{route.get('layer', 'Scene design')} · {scene_id}"
                            )
                    scene["visual"] = visual
            except (OSError, ValueError, TypeError):
                # Narration remains reviewable if an optional gallery capture
                # cannot be resolved; the modal labels the image as missing.
                pass
        (preview_dir / "scene_plan.json").write_text(
            json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
        request_model = req.model_dump(exclude={"preview_id"})
        request_fingerprint = hashlib.sha256(json.dumps(
            request_model, sort_keys=True, ensure_ascii=False, default=str
        ).encode("utf-8")).hexdigest()
        (preview_dir / "request.json").write_text(json.dumps({
            "request_fingerprint": request_fingerprint,
            "lesson_id": (req._curriculum or {}).get("lesson_id"),
        }), encoding="utf-8")
        return {
            "preview_id": preview_id,
            "plan": plan,
            "teaching_treatment": result.get("teaching_treatment", {}),
            "teaching_persona": result.get("teaching_persona"),
            "visual_detail": result.get("visual_detail"),
            "theme": result.get("theme"),
        }
    except Exception as error:
        shutil.rmtree(preview_dir, ignore_errors=True)
        raise HTTPException(400, f"Could not prepare the production preview: {error}") from error
    finally:
        shutil.rmtree(run_dir, ignore_errors=True)


@app.post("/api/courses/preview-plan")
def preview_uploaded_course(file: UploadFile = File(...), start: int = Form(1),
                           settings_json: str = Form(...)):
    if start < 1:
        raise HTTPException(400, "Choose a lesson position of 1 or higher.")
    try:
        data = read_upload_limited(file)
        if data[:4] == bytes((0x50, 0x4B, 0x03, 0x04)):
            validate_archive_bytes(data)
        settings = json.loads(settings_json)
        if not isinstance(settings, dict):
            raise ValueError("Production settings must be a JSON object.")
    except (ValueError, TypeError) as error:
        raise HTTPException(400, f"Could not read the selected course: {error}") from error

    try:
        from aivideo.manuscripts import identify_upload
        from aivideo.manuscript_ingest import parse_manuscript_bytes
        manifest = _manuscript_archive_manifest(data)
        pack = None
        if manifest:
            prefix, rows = manifest
            selected = rows[start - 1:start]
            if not selected:
                raise HTTPException(400, "The selected lesson position is past the end of the course.")
            row = selected[0]
            pack = parse_manuscript_bytes(_manuscript_archive_document(data, prefix, row), row)
            number = int(row.get("global_no") or start)
            title = pack.get("title") or row.get("title") or "Lesson"
            source = pack.get("deliverable") or pack.get("title", "Lesson")
        elif len(identify_upload(data)) == 1:
            pack = parse_manuscript_bytes(data)
            number = 1
            title = pack.get("title") or "Lesson"
            source = pack.get("deliverable") or pack.get("title", "Lesson")
        else:
            units = curriculum.import_units(data)
            selected = units[start - 1:start]
            if not selected:
                raise HTTPException(400, "The selected lesson position is past the end of the course.")
            number, title, source = selected[0]
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(400, f"Could not prepare the selected lesson: {error}") from error

    options = {
        key: settings.get(key) for key in (
            "voice", "quality", "style", "include_music", "include_captions",
            "narration_speed", "teacher_id", "subject_id", "learner_id",
            "profile_preset", "learning_style", "skill_level", "pace_preference",
            "source_design_native", "generated_html_capture", "teaching_format",
            "explanation_depth", "teaching_persona", "visual_detail", "theme",
            "selected_outputs",
        ) if key in settings
    }
    if pack is not None:
        req = _manuscript_request(pack, **{
            "voice": options.get("voice", "af_heart"),
            "quality": options.get("quality", "standard"),
            "style": options.get("style", "auto"),
            "include_music": options.get("include_music", True),
            "include_captions": options.get("include_captions", True),
            "narration_speed": options.get("narration_speed", 1.0),
            "teacher_id": options.get("teacher_id"), "subject_id": options.get("subject_id"),
            "learner_id": options.get("learner_id"),
            "profile_preset": options.get("profile_preset"),
            "learning_style": options.get("learning_style"), "skill_level": options.get("skill_level"),
            "pace_preference": options.get("pace_preference"),
            "source_design_native": options.get("source_design_native", True),
            "generated_html_capture": options.get("generated_html_capture", True),
            "teaching_format": options.get("teaching_format"),
            "explanation_depth": options.get("explanation_depth", "detailed"),
            "teaching_persona": options.get("teaching_persona"),
            "visual_detail": options.get("visual_detail"), "theme": options.get("theme", "auto"),
            "selected_outputs": options.get("selected_outputs", ["video"]),
        })
    else:
        known = {row["brief"]: key for key, row in curriculum.library()[1].items()}
        if source in known:
            option_keys = CurriculumVideoOptions.model_fields.keys()
            req = curriculum_request(known[source], CurriculumVideoOptions(**{
                key: value for key, value in options.items() if key in option_keys
            }))
        else:
            req = JobRequest(
                text=source, topic=f"Lesson {number}: {title}", engine="kokoro",
                voice=options.get("voice", "af_heart"), quality=options.get("quality", "standard"),
                style=options.get("style", "auto"), length="long", independent=True,
                planner_mode="basic", include_music=options.get("include_music", True),
                include_captions=options.get("include_captions", True),
                narration_speed=options.get("narration_speed", 1.0),
                source_design_native=options.get("source_design_native", True),
                generated_html_capture=options.get("generated_html_capture", True),
                teaching_format=options.get("teaching_format"),
                explanation_depth=options.get("explanation_depth", "detailed"),
                teaching_persona=options.get("teaching_persona"),
                visual_detail=options.get("visual_detail"), theme=options.get("theme", "auto"),
                selected_outputs=options.get("selected_outputs", ["video"]),
                teacher_id=options.get("teacher_id"), subject_id=options.get("subject_id"),
                learner_id=options.get("learner_id"), profile_preset=options.get("profile_preset"),
                learning_style=options.get("learning_style"), skill_level=options.get("skill_level"),
                pace_preference=options.get("pace_preference"),
            )
    return _build_pre_generation_plan(req)


@app.post("/api/production/scene-preview/{preview_id}")
def render_production_scene_preview(preview_id: str, request: ScenePreviewRequest):
    if not re.fullmatch(r"[0-9a-f]{16}", preview_id):
        raise HTTPException(404, "Unknown production preview.")
    preview_dir = Path(JOBS_DIR).parent / "scene_previews" / "pre_generation" / preview_id
    plan_file = preview_dir / "scene_plan.json"
    if not plan_file.is_file():
        raise HTTPException(404, "Prepare a production preview before rendering a scene.")
    try:
        from aivideo.models import ScenePlan
        plan = ScenePlan.from_dict(json.loads(plan_file.read_text(encoding="utf-8")))
        if request.scene_index >= len(plan.scenes):
            raise HTTPException(404, "Scene number is outside this production.")
        return _render_scene_preview_files(
            plan.scenes[request.scene_index], request.scene_index, request, preview_dir,
            lambda filename: f"/api/production/scene-preview-files/{preview_id}/{filename}")
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(500, f"Scene preview failed: {error}") from error


@app.get("/api/production/scene-preview-files/{preview_id}/{filename}")
def get_production_scene_preview_file(preview_id: str, filename: str):
    if (not re.fullmatch(r"[0-9a-f]{16}", preview_id) or
            not re.fullmatch(r"preview-[0-9a-f]{10}(?:-music)?\.mp4", filename)):
        raise HTTPException(404, "Unknown production scene preview.")
    root = (Path(JOBS_DIR).parent / "scene_previews" / "pre_generation" / preview_id).resolve()
    target = (root / filename).resolve()
    if target.parent != root or not target.is_file():
        raise HTTPException(404, "Production scene preview file not found.")
    return FileResponse(target, media_type="video/mp4", filename=filename)


class LearningWorkspaceRequest(BaseModel):
    """Small Notebook-style artifact contract shared by lessons and sources."""

    learner_mode: str = "standard"  # standard | show | listen | do | study
    teacher_style: str = "guide"     # guide | coach | challenge
    difficulty: str = "standard"    # easy | standard | hard
    include_audio: bool = True
    voice: str | None = "af_heart"
    selected_outputs: list[str] | None = None


# ── background worker ─────────────────────────────────────────────────────────
_render_lock = threading.Lock()
_worker_started = datetime.now(timezone.utc).isoformat()


_controls = threading.Condition()
_active_jobs = set()
_job_runtime_started: dict[str, float] = {}


class ResourceLimitExceeded(RuntimeError):
    """A render exceeded its configured runtime or memory budget."""


class RenderStopped(BaseException):
    """Unwind through stage-level recovery handlers when the user ends a job."""


def _remove_incomplete_job_files(job_id: str) -> bool:
    """Remove render output for a stopped or failed job, never a sibling path."""
    if not re.fullmatch(r"[a-fA-F0-9]{10}", str(job_id or "")):
        return False
    root = Path(JOBS_DIR).resolve()
    target = _job_directory(job_id).resolve()
    if target.parent != root or target == root:
        return False
    try:
        if target.exists():
            shutil.rmtree(target)
        return True
    except OSError:
        return False


def _job_slug(value: str | None) -> str:
    """Make a short, readable Windows-safe label for a job folder."""
    import unicodedata

    value = unicodedata.normalize("NFKD", str(value or ""))
    value = value.encode("ascii", "ignore").decode("ascii").lower()
    value = re.sub(r"[^a-z0-9]+", "-", value).strip("-")
    return value[:56].rstrip("-") or "video"


def _job_folder_name(job_id: str, topic: str | None, created_at: str | None = None) -> str:
    date = str(created_at or "")[:10].replace("-", "")
    if not re.fullmatch(r"\d{8}", date):
        date = datetime.now(timezone.utc).strftime("%Y%m%d")
    return f"{date}_{_job_slug(topic)}__{job_id}"


def _job_directory(job_id: str, *, create: bool = False) -> Path:
    """Resolve legacy ID folders and stable, human-readable job folders."""
    if not re.fullmatch(r"[a-fA-F0-9]{10}", str(job_id or "")):
        raise ValueError("Invalid job id")
    root = Path(JOBS_DIR).resolve()
    legacy = root / job_id
    if legacy.is_dir():
        return legacy
    job = get_job(job_id) or {}
    name = job.get("folder_name")
    if not isinstance(name, str) or not re.fullmatch(rf"\d{{8}}_[a-z0-9-]{{1,56}}__{job_id}", name):
        if not create or not job:
            return legacy
        name = _job_folder_name(job_id, job.get("topic"), job.get("created_at"))
        update_job(job_id, folder_name=name)
    folder = root / name
    if folder.is_dir() or not create:
        return folder
    if folder.exists():
        raise FileExistsError(f"Job folder already exists: {folder.name}")
    folder.mkdir(parents=False, exist_ok=False)
    return folder


def _job_file_prefix(job_id: str) -> str:
    return f"/files/{quote(_job_directory(job_id).name, safe='')}"


@app.on_event("startup")
def mark_interrupted_jobs_for_resume():
    """Mark abandoned workers resumable while retaining their completed scenes."""
    from aivideo.db import active_render_jobs

    for job in active_render_jobs(_worker_started):
        if job.get("state") != "interrupted":
            continue
        update_job(
            job["id"],
            state="interrupted",
            status="Interrupted by server restart; completed scenes were kept",
        )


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
        started = _job_runtime_started.get(job_id)
        if started is not None:
            try:
                runtime_limit = max(0.0, float(os.environ.get("AIVIDEO_JOB_TIMEOUT_SECONDS", "14400")))
            except ValueError:
                runtime_limit = 14400.0
            if runtime_limit and time.monotonic() - started > runtime_limit:
                raise ResourceLimitExceeded(
                    f"Job exceeded its {runtime_limit:.0f}-second runtime limit. "
                    "Completed scenes are retained; retry or restart the job."
                )
            try:
                memory_limit_mb = max(0, int(os.environ.get("AIVIDEO_JOB_MEMORY_MB", "8192")))
            except ValueError:
                memory_limit_mb = 8192
            if memory_limit_mb:
                try:
                    import psutil
                    rss_mb = psutil.Process(os.getpid()).memory_info().rss / (1024 * 1024)
                except (ImportError, OSError, RuntimeError):
                    rss_mb = 0
                if rss_mb > memory_limit_mb:
                    raise ResourceLimitExceeded(
                        f"Studio process used {rss_mb:.0f} MB, above the configured "
                        f"{memory_limit_mb} MB job memory limit."
                    )
        return


def _run(job_id: str, req: JobRequest | None = None) -> None:
    _job_runtime_started[job_id] = time.monotonic()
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
    except ResourceLimitExceeded as error:
        with _controls:
            if get_job(job_id):
                update_job(job_id, state="error", status=f"Resource limit: {error}", traceback=str(error))
    except RenderStopped:
        with _controls:
            if get_job(job_id):
                update_job(job_id, state="cancelled", status="Stopped by user; completed scenes were kept")
    finally:
        _job_runtime_started.pop(job_id, None)


def _render_job(job_id: str, req: JobRequest | None = None) -> None:
    job_dir = _job_directory(job_id, create=True)
    outdir = str(job_dir)
    file_prefix = f"/files/{quote(job_dir.name, safe='')}"
    try:
        def progress(message):
            _checkpoint(job_id)
            update_job(job_id, status=message)

        previews = []

        def scene_ready(index, total, title):
            _checkpoint(job_id)
            previews.append({"title": title, "url": f"{file_prefix}/clips/c_{index:02d}.mp4"})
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
                subject_id=req.subject_id,
                learner_id=req.learner_id,
                learner_profile=req.get_learner_profile(),
                reduced_motion=req.reduced_motion,
                low_bandwidth=req.low_bandwidth,
                include_music=req.include_music,
                include_captions=req.include_captions,
                narration_speed=req.narration_speed,
                source_design_native=req.source_design_native,
                generated_html_capture=req.generated_html_capture,
                teaching_format=req.teaching_format,
                explanation_depth=req.explanation_depth,
                teaching_persona=req.teaching_persona,
                visual_detail=req.visual_detail,
                theme=req.theme,
                selected_outputs=req.selected_outputs,
                curriculum=req._curriculum,
                prebuilt_plan=req._prebuilt_plan,
                progress=progress,
                scene_ready=scene_ready,
                stage_ready=lambda stage, status, reason: record_job_stage(job_id, stage, status, reason),
            )
        with _controls:
            _checkpoint(job_id)
            # Index the video for analysis and future learning
            video_path = str(job_dir / "lesson.mp4")
            if os.path.exists(video_path):
                index_video(
                    job_id,
                    video_path,
                    total_seconds=result.get("total_seconds", 0),
                    scene_count=len(result.get("timeline", [])),
                    quality_score=result.get("qa", {}).get("overall_score"),
                )
            result.setdefault("contracts", {})
            result["contracts"].update({
                "job_request_version": JOB_REQUEST_CONTRACT_VERSION,
                "design_contract_version": DESIGN_CONTRACT_VERSION,
                "pipeline_version": "0.1.0",
            })
            ready = result.get("qa", {}).get("ready", True)
            title = result.get("plan", {}).get("topic")
            update_job(job_id, state="done" if ready else "degraded",
                       **({"topic": title} if title else {}),
                       status="Ready" if ready else "Needs review", result_json=result)
    except Exception as e:
        import traceback as _tb
        is_limit = isinstance(e, ResourceLimitExceeded)
        record_job_stage(job_id, "resource_budget" if is_limit else "job", "failed", str(e))
        update_job(job_id, state="error",
                   status=f"Resource limit: {e}" if is_limit else f"Failed: {e}",
                   traceback=_tb.format_exc())


def _job_response(job_id: str) -> dict:
    """Build the JSON response the UI expects from a job row."""
    job = get_job(job_id)
    if job is None:
        return {}
    job.pop("request_json", None)
    job["stages"] = get_job_stages(job_id)
    job_dir = _job_directory(job_id)
    file_key = quote(job_dir.name, safe="")
    job["folder_name"] = job_dir.name
    job["file_prefix"] = f"/files/{file_key}"
    if job.get("state") in ("done", "degraded"):
        base = job["file_prefix"]
        video_path = str(job_dir / "lesson.mp4")
        if os.path.isfile(video_path):
            job.setdefault("video_url", f"{base}/lesson.mp4")
        bandwidth_path = str(job_dir / "lesson-480p.mp4")
        if (os.path.isfile(bandwidth_path) and os.path.getsize(bandwidth_path)
                and any(stage["stage"] == "low_bandwidth" and stage["status"] == "ok" for stage in job["stages"])):
            job["low_bandwidth_url"] = f"{base}/lesson-480p.mp4"
        for extension in ("srt", "vtt"):
            if os.path.isfile(job_dir / f"captions.{extension}"):
                job.setdefault(f"{extension}_url", f"{base}/captions.{extension}")
        if os.path.isfile(job_dir / "cover.png"):
            job.setdefault("cover_url", f"{base}/cover.png")
        if os.path.isfile(job_dir / "poster.png"):
            job.setdefault("poster_url", f"{base}/poster.png")
        if os.path.isfile(job_dir / "07_qa_report.json"):
            job.setdefault("qa_url", f"{base}/07_qa_report.json")
        for filename, key in (("lesson_spec.json", "lesson_spec_url"), ("07_teaching_report.json", "teaching_report_url")):
            if os.path.isfile(job_dir / filename):
                job.setdefault(key, f"{base}/{filename}")
        if os.path.isfile(job_dir / "visual_plan.json"):
            job.setdefault("visual_plan_url", f"{base}/visual_plan.json")
        for filename, key in (("teacher_plan.json", "teacher_plan_url"), ("self_review.json", "self_review_url")):
            if os.path.isfile(job_dir / filename):
                job.setdefault(key, f"{base}/{filename}")
        if os.path.isfile(job_dir / "teaching_treatment.json"):
            job.setdefault("teaching_treatment_url", f"{base}/teaching_treatment.json")
        for filename, key in (("learner_profile.json", "learner_profile_url"),
                              ("subject_profile.json", "subject_profile_url"),
                              ("adaptation_report.json", "adaptation_report_url"),
                              ("presentation_contracts.json", "presentation_contracts_url"),
                              ("visual_narration_report.json", "visual_narration_report_url"),
                              ("visual_authoring_report.json", "visual_authoring_report_url"),
                              ("narration_polish_report.json", "narration_polish_report_url"),
                              ("source_design_report.json", "source_design_report_url")):
            if os.path.isfile(job_dir / filename):
                job.setdefault(key, f"{base}/{filename}")
        if os.path.isfile(job_dir / "authoring" / "index.html"):
            job.setdefault("visual_authoring_index_url", f"{base}/authoring/index.html")
        if os.path.isfile(job_dir / "transcript.txt"):
            job.setdefault("transcript_url", f"{base}/transcript.txt")
        if os.path.isfile(job_dir / "storyboard.md"):
            job.setdefault("storyboard_url", f"{base}/storyboard.md")
        if os.path.isfile(job_dir / "03_storyboard.json"):
            job.setdefault("storyboard_json_url", f"{base}/03_storyboard.json")
        workspace_root = job_dir / "learning_workspace"
        if os.path.isfile(workspace_root / "index.html"):
            job.setdefault("learning_workspace_url", f"{base}/learning_workspace/index.html")
        if os.path.isfile(workspace_root / "workspace_manifest.json"):
            job.setdefault("learning_workspace_manifest_url", f"{base}/learning_workspace/workspace_manifest.json")
            try:
                manifest = json.loads((workspace_root / "workspace_manifest.json").read_text(encoding="utf-8"))
                job["selected_output_files"] = [
                    {**item, "url": f"{base}/learning_workspace/{item['file']}"}
                    for item in manifest.get("outputs", [])
                ]
                for item in job["selected_output_files"]:
                    if item.get("kind") == "visual_summary":
                        job["mindmap_url"] = item["url"]
                    elif item.get("kind") == "infographic":
                        job["infographic_url"] = item["url"]
            except (OSError, ValueError, KeyError, TypeError):
                job["selected_output_files"] = []
        if job.get("lesson") == "cl01-responsive":
            job.setdefault("practice_url", f"{base}/practice.zip")
            job.setdefault("transcript_url", f"{base}/transcript.txt")
        else:
            if os.path.isfile(job_dir / "mindmap.png"):
                job.setdefault("mindmap_url", f"{base}/mindmap.png")
            if os.path.isfile(job_dir / "report.html"):
                job.setdefault("report_url", f"{base}/report.html")
    return job


def _recover_job_request(row):
    """Load a saved request or safely rebuild a built-in curriculum request.

    Old installs did not persist request settings. The source hash lets us
    recover a built-in lesson only when its current source is byte-for-byte
    the one used by the old job. Recovered requests use current defaults.
    """
    try:
        saved = json.loads(row.get("request_json") or "null")
        if isinstance(saved, dict) and saved.get("model"):
            saved_version = saved.get("job_request_version", row.get("job_request_version", 1))
            if not isinstance(saved_version, int) or saved_version > JOB_REQUEST_CONTRACT_VERSION:
                return None, False
            req = JobRequest.model_validate(saved["model"])
            req._curriculum = saved.get("curriculum")
            return req, False
    except (ValueError, TypeError, AttributeError):
        pass

    match = re.match(r"^\s*(L\d{3})\b", str(row.get("topic") or ""), re.IGNORECASE)
    if not match:
        return None, False
    lesson_id = match.group(1).upper()
    try:
        if lesson_id not in curriculum.library()[1]:
            return None, False
        options = CurriculumVideoOptions(
            quality=row.get("quality") if row.get("quality") in ("draft", "standard", "cinematic") else "standard",
            style=row.get("style") if row.get("style") in ("auto", "classic", "whiteboard", "kawaii", "anime") else "auto",
        )
        req = curriculum_request(lesson_id, options)
        if hashlib.sha256(req.text.encode()).hexdigest()[:16] != row.get("source_hash"):
            return None, False
        return req, True
    except (KeyError, TypeError, ValueError):
        return None, False


# ── API ───────────────────────────────────────────────────────────────────────
@app.post("/api/jobs")
def create_job_endpoint(req: JobRequest):
    if len(req.text.strip()) < 20:
        raise HTTPException(400, "Paste at least a couple of sentences of lesson text.")
    if not req.selected_outputs or set(req.selected_outputs) - VALID_SELECTED_OUTPUTS:
        raise HTTPException(400, "Choose one or more supported outputs to generate.")
    if req.format not in ("deep_dive", "brief", "critique", "debate"):
        raise HTTPException(400, "Invalid format.")
    if req.length not in ("short", "default", "long"):
        raise HTTPException(400, "Invalid length.")
    if len(req.research_topic.strip()) > 160:
        raise HTTPException(400, "Research topics must be at most 160 characters.")
    if req.quality not in ("draft", "standard", "cinematic"):
        raise HTTPException(400, "Invalid quality.")
    if req.style not in ("auto", "classic", "whiteboard", "kawaii", "anime"):
        raise HTTPException(400, "Invalid visual style.")
    try:
        from aivideo.teaching_treatment import resolve_treatment, normalize_persona
        resolve_treatment(
            req.teaching_format, explanation_depth=req.explanation_depth,
            visual_detail=req.visual_detail, theme=req.theme,
            legacy_format=req.format, legacy_length=req.length, legacy_quality=req.quality,
        )
        normalize_persona(req.teaching_persona)
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    if req.engine == "mock":
        raise HTTPException(400, "Choose a production narration engine.")
    if req.preview_id:
        if not re.fullmatch(r"[0-9a-f]{16}", req.preview_id):
            raise HTTPException(400, "The production preview has expired. Review the plan again.")
        preview_dir = Path(JOBS_DIR).parent / "scene_previews" / "pre_generation" / req.preview_id
        metadata_file = preview_dir / "request.json"
        plan_file = preview_dir / "scene_plan.json"
        try:
            metadata = json.loads(metadata_file.read_text(encoding="utf-8"))
            supplied = req.model_dump(exclude={"preview_id"})
            fingerprint = hashlib.sha256(json.dumps(
                supplied, sort_keys=True, ensure_ascii=False, default=str
            ).encode("utf-8")).hexdigest()
            if fingerprint != metadata.get("request_fingerprint") or not plan_file.is_file():
                raise ValueError("The source or settings changed after preview.")
            req._prebuilt_plan = json.loads(plan_file.read_text(encoding="utf-8"))
            lesson_id = metadata.get("lesson_id")
            if lesson_id in curriculum.library()[1]:
                req._curriculum = curriculum.lesson(lesson_id)
        except (OSError, ValueError, TypeError) as error:
            raise HTTPException(409, "The preview no longer matches your source and settings. Review the production again.") from error
    if req.engine == "kokoro" and req.voice and req.voice not in KOKORO_ARTISTS:
        raise HTTPException(400, "Choose a supported Kokoro voice artist.")
    if req.subject_id:
        from aivideo.subject_library import get_subject
        if get_subject(req.subject_id) is None:
            raise HTTPException(400, "Choose a supported subject or leave Subject on Auto.")
    if req.independent and req.engine == "edge_tts":
        raise HTTPException(400, "Choose a local voice artist for Independent mode.")
    adaptive_requested = any(str(value or "").strip() for value in (
        req.profile_preset, req.learning_style, req.skill_level, req.pace_preference
    ))
    if adaptive_requested and req.get_learner_profile() is None:
        raise HTTPException(400, "Choose a valid learner profile or adaptive settings.")
    job_id = _register_job(req, "Queued for local render...")
    threading.Thread(target=_run, args=(job_id, req), daemon=True).start()
    return _job_response(job_id)


@app.post("/api/jobs/adaptive")
def create_adaptive_job_endpoint(req: AdaptiveJobRequest):
    """Create a render job with an explicit learner adaptation contract."""
    if req.get_learner_profile() is None:
        raise HTTPException(400, "Choose a valid learner profile preset or learner settings.")
    return create_job_endpoint(req)


class AdaptiveBatchRequest(BaseModel):
    text: str
    lesson_id: str = "L001"
    profiles: list[str] | None = None
    quality: Literal["draft", "standard", "cinematic"] = "draft"
    engine: str = "kokoro"
    voice: str | None = None
    teacher_id: TeacherId | None = None
    subject_id: str | None = None
    learner_id: str | None = None


@app.post("/api/jobs/batch")
def create_adaptive_batch(req: AdaptiveBatchRequest):
    """Queue one ordinary render job per selected learner profile.

    The batch endpoint deliberately reuses the normal job worker, keeping
    cancellation, progress, QA, and downloadable artifacts identical to a
    single render.
    """
    from aivideo.adaptive.batch import DEFAULT_PROFILES
    from aivideo.adaptive.profiles import list_profiles

    if len(req.text.strip()) < 20:
        raise HTTPException(400, "Paste at least a couple of sentences of lesson text.")
    profiles = req.profiles or DEFAULT_PROFILES
    unknown = sorted(set(profiles) - set(list_profiles()))
    if unknown:
        raise HTTPException(400, f"Unknown learner profile(s): {', '.join(unknown)}")
    jobs = []
    for profile_name in profiles:
        job = JobRequest(
            text=req.text, topic=req.lesson_id, engine=req.engine, voice=req.voice,
            quality=req.quality, teacher_id=req.teacher_id, profile_preset=profile_name,
            subject_id=req.subject_id,
            learner_id=req.learner_id,
        )
        job_id = _register_job(job, f"Queued adaptive render for {profile_name}...")
        threading.Thread(target=_run, args=(job_id, job), daemon=True).start()
        jobs.append({"job_id": job_id, "profile": profile_name})
    return {"lesson_id": req.lesson_id, "jobs": jobs}


def _register_job(req, status):
    job_id = uuid.uuid4().hex[:10]
    src_hash = hashlib.sha256(req.text.encode()).hexdigest()[:16]
    folder_name = _job_folder_name(job_id, req.topic or req.research_topic or req.text)
    request_payload = None
    if req is not None:
        request_payload = {"job_request_version": JOB_REQUEST_CONTRACT_VERSION,
                           "design_contract_version": DESIGN_CONTRACT_VERSION,
                           "model": req.model_dump(mode="json"), "curriculum": req._curriculum}
    create_job(
        job_id,
        state="queued", status=status,
        format=req.format, length=req.length,
        style=req.style, quality=req.quality,
        engine=req.engine, topic=req.topic,
        folder_name=folder_name,
        source_hash=src_hash,
        request_json=request_payload,
        job_request_version=JOB_REQUEST_CONTRACT_VERSION,
        design_contract_version=DESIGN_CONTRACT_VERSION,
    )
    job_dir = _job_directory(job_id, create=True)
    provider_mode = req.planner_mode or ("cloud" if req.use_claude else "local_or_rules")
    (job_dir / "job_contract.json").write_text(json.dumps({
        "schema_version": 1,
        "job_request_version": JOB_REQUEST_CONTRACT_VERSION,
        "design_contract_version": DESIGN_CONTRACT_VERSION,
        "pipeline_version": "0.1.0",
        "provider_mode": provider_mode,
        "tts_engine": req.engine,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    return job_id


def _run_course(jobs):
    for job_id, req in jobs:
        threading.Thread(target=_run, args=(job_id, req), daemon=True).start()


class CurriculumVideoOptions(BaseModel):
    quality: Literal["draft","standard","cinematic"] = "standard"
    voice: Literal["af_heart","am_michael","bf_emma","bm_george"] = "af_heart"
    reduced_motion: bool = False
    low_bandwidth: bool = False
    include_music: bool = True
    include_captions: bool = True
    narration_speed: float = Field(default=1.0, ge=0.75, le=1.25)
    source_design_native: bool = True
    generated_html_capture: bool = True
    style: Literal["auto","classic","whiteboard","kawaii","anime"] = "auto"
    teacher_id: TeacherId | None = None
    subject_id: str | None = None
    learner_id: str | None = None
    profile_preset: str | None = None
    learning_style: str | None = None
    skill_level: str | None = None
    pace_preference: str | None = None
    teaching_format: str | None = None
    explanation_depth: Literal["brief", "detailed"] | None = None
    teaching_persona: str | None = None
    visual_detail: str | None = None
    theme: str = "auto"
    selected_outputs: list[str] = Field(default_factory=lambda: ["video"])


def curriculum_request(key, options):
    row = curriculum.lesson(key)
    req = JobRequest(text=row["brief"], topic=key+" · "+row["title"], independent=True,
                     planner_mode="basic", length="long", **options.model_dump())
    req._curriculum = row
    return req


def _manuscript_request(pack, *, voice, quality, style="auto", include_music=True,
                        include_captions=True, narration_speed=1.0, teacher_id=None,
                        subject_id=None, learner_id=None, profile_preset=None,
                        learning_style=None, skill_level=None, pace_preference=None,
                        source_design_native=True, generated_html_capture=True,
                        teaching_format=None, explanation_depth=None, teaching_persona=None,
                        visual_detail=None, theme="auto", selected_outputs=None):
    """Build a render request whose source of truth is the uploaded manuscript."""
    lesson_id = pack.get("lesson_id", "UNKNOWN")
    req = JobRequest(
        text=pack.get("deliverable") or pack.get("title", "Lesson"),
        topic=lesson_id + " · " + pack.get("title", "Lesson"),
        engine="kokoro", voice=voice, quality=quality, style=style,
        length="long", independent=True, planner_mode="basic",
        include_music=include_music, include_captions=include_captions,
        narration_speed=narration_speed,
        teacher_id=teacher_id, subject_id=subject_id, learner_id=learner_id,
        profile_preset=profile_preset, learning_style=learning_style,
        skill_level=skill_level, pace_preference=pace_preference,
        source_design_native=source_design_native,
        generated_html_capture=generated_html_capture,
        teaching_format=teaching_format, explanation_depth=explanation_depth,
        teaching_persona=teaching_persona,
        visual_detail=visual_detail, theme=theme,
        selected_outputs=selected_outputs or ["video"],
    )
    req._curriculum = {"_manuscript_pack": pack, "lesson_id": lesson_id,
                       "title": pack.get("title", ""), "edited": False,
                       "use_uploaded_manuscript": True}
    return req


def _manuscript_archive_manifest(data):
    """Find a lesson-library manifest inside an uploaded ZIP, if present."""
    try:
        with ZipFile(BytesIO(data)) as archive:
            entries = archive.infolist()
            if len(entries) > 2_000:
                raise ValueError("The uploaded archive contains too many files.")
            candidates = [entry for entry in entries
                          if Path(entry.filename).name.casefold() == "00_manifest.json"]
            for entry in candidates:
                if entry.file_size > 2_000_000:
                    raise ValueError("The uploaded lesson manifest expands beyond 2 MB.")
                try:
                    rows = json.loads(archive.read(entry))
                except (KeyError, ValueError):
                    continue
                if (isinstance(rows, list) and rows and
                        all(isinstance(row, dict) and row.get("lesson_id") and row.get("file")
                            for row in rows)):
                    if len(rows) > 1_000:
                        raise ValueError("The uploaded lesson manifest lists too many lessons.")
                    for row in rows:
                        relative = str(row["file"]).replace("\\", "/")
                        if (relative.startswith("/") or
                                any(part in {"", ".", ".."} for part in relative.split("/"))):
                            raise ValueError("The uploaded lesson manifest contains an unsafe file path.")
                    return entry.filename.rpartition("/")[0], rows
    except BadZipFile:
        return None
    return None


def _manuscript_archive_document(data, prefix, manifest_row):
    """Read one DOCX named by an uploaded library manifest."""
    relative = str(manifest_row["file"]).replace("\\", "/").lstrip("/")
    candidates = [relative]
    if prefix and not relative.startswith(prefix + "/"):
        candidates.insert(0, prefix + "/" + relative)
    with ZipFile(BytesIO(data)) as archive:
        names = set(archive.namelist())
        member = next((name for name in candidates if name in names), None)
        if member is None:
            suffix = "/" + relative
            member = next((name for name in names if name.endswith(suffix)), None)
        if member is None:
            raise ValueError(f"The uploaded archive is missing {relative}.")
        info = archive.getinfo(member)
        if info.file_size > 8_000_000:
            raise ValueError(f"The manuscript {relative} expands beyond 8 MB.")
        return archive.read(member)


@app.post("/api/curriculum/{key}/video")
def render_curriculum_lesson(key: str, options: CurriculumVideoOptions):
    if key not in curriculum.library()[1]:
        raise HTTPException(404, "Unknown curriculum lesson.")
    return create_job_endpoint(curriculum_request(key, options))


@app.post("/api/courses/docx")
def create_course(file: UploadFile = File(...), count: int = Form(5), start: int = Form(1),
                  voice: str = Form("af_heart"), quality: str = Form("standard"),
                  include_music: bool = Form(True), include_captions: bool = Form(True),
                  narration_speed: float = Form(1.0), style: str = Form("auto"),
                  source_design_native: bool = Form(True), generated_html_capture: bool = Form(True),
                  teacher_id: TeacherId | None = Form(None), subject_id: str | None = Form(None),
                  learner_id: str | None = Form(None), profile_preset: str | None = Form(None),
                  learning_style: str | None = Form(None), skill_level: str | None = Form(None),
                  pace_preference: str | None = Form(None),
                  teaching_format: str | None = Form(None),
                  explanation_depth: Literal["brief", "detailed"] = Form("detailed"),
                  teaching_persona: str | None = Form(None),
                  visual_detail: str | None = Form(None),
                  theme: str = Form("auto"), selected_outputs: list[str] = Form(["video"]),
                  preview_id: str | None = Form(None)):
    if not selected_outputs or set(selected_outputs) - VALID_SELECTED_OUTPUTS:
        raise HTTPException(400, "Choose one or more supported outputs to generate.")
    # Keep direct Python calls (used by local tooling/tests) equivalent to an
    # HTTP form submission, where FastAPI replaces Form defaults with values.
    if not isinstance(include_music, bool):
        include_music = True
    if not isinstance(include_captions, bool):
        include_captions = True
    if not isinstance(narration_speed, (int, float)):
        narration_speed = 1.0
    if not isinstance(style, str):
        style = "auto"
    if not isinstance(source_design_native, bool):
        source_design_native = True
    if not isinstance(generated_html_capture, bool):
        generated_html_capture = True
    if (start < 1 or not 1 <= count <= 130 or voice not in KOKORO_ARTISTS
            or quality not in ("draft", "standard", "cinematic")
            or style not in ("auto", "classic", "whiteboard", "kawaii", "anime")):
        raise HTTPException(400, "Choose a valid first position, lesson count, voice and video quality.")
    if not 0.75 <= narration_speed <= 1.25:
        raise HTTPException(400, "Narration speed must be between 0.75 and 1.25.")
    if subject_id:
        from aivideo.subject_library import get_subject
        if get_subject(subject_id) is None:
            raise HTTPException(400, "Choose a supported subject or leave Subject on Auto.")
    try:
        data = read_upload_limited(file)
        if data[:4] == bytes((0x50, 0x4B, 0x03, 0x04)):
            validate_archive_bytes(data)
    except ValueError as error:
        raise HTTPException(413, str(error)) from error
    from aivideo.manuscripts import identify_upload
    single_pack = None
    archive_packs = []
    try:
        archive_manifest = _manuscript_archive_manifest(data)
        if archive_manifest:
            prefix, manifest_rows = archive_manifest
            selected_rows = manifest_rows[start-1:start-1+count]
            if not selected_rows:
                raise HTTPException(400, "The selected position is past the last lesson in this manuscript library.")
            from aivideo.manuscript_ingest import parse_manuscript_bytes
            for row in selected_rows:
                pack = parse_manuscript_bytes(_manuscript_archive_document(data, prefix, row), row)
                blockers = pack.get("validation", {}).get("blockers", [])
                if blockers:
                    raise HTTPException(422, {
                        "message": f"{row.get('lesson_id', 'Lesson')} has {len(blockers)} blocking issue(s) to fix before recording.",
                        "blockers": blockers,
                        "lesson_id": row.get("lesson_id"),
                    })
                archive_packs.append(pack)
            lessons = [(int(row.get("global_no") or index + start),
                        pack.get("title") or row.get("title") or "Lesson",
                        pack.get("deliverable") or pack.get("title", "Lesson"))
                       for index, (row, pack) in enumerate(zip(selected_rows, archive_packs))]
        else:
            identified = identify_upload(data)
            if len(identified) == 1:
                from aivideo.manuscript_ingest import parse_manuscript_bytes
                single_pack = parse_manuscript_bytes(data)
                blockers = single_pack.get("validation", {}).get("blockers", [])
                if blockers:
                    raise HTTPException(422, {
                        "message": f"Manuscript has {len(blockers)} blocking issue(s) to fix before recording.",
                        "blockers": blockers,
                        "lesson_id": single_pack.get("lesson_id"),
                    })
                lessons = [(1, single_pack.get("title") or "Lesson", single_pack.get("deliverable") or single_pack.get("title", "Lesson"))]
            else:
                lessons = curriculum.import_units(data)[start-1:start-1+count]
    except HTTPException:
        raise
    except (BadZipFile, KeyError, ParseError, ValueError) as error:
        raise HTTPException(400, f"Could not read course lessons. {error}") from error
    if not lessons:
        raise HTTPException(400, "The selected position is past the last lesson in this document.")
    known = {r["brief"]: key for key,r in curriculum.library()[1].items()}
    if single_pack is None and not archive_packs and any(text not in known for _, _, text in lessons) and health()["local_planner"] != "ready":
        raise HTTPException(503, "Start Studio with a configured local planner before generating a course.")
    jobs = []
    for index, (number, title, text) in enumerate(lessons):
        req = JobRequest(text=text, topic=f"Lesson {number}: {title}", independent=True, engine="kokoro",
                         voice=voice, quality=quality, length="long",
                         style=style,
                         include_music=include_music, include_captions=include_captions,
                         narration_speed=narration_speed, teacher_id=teacher_id,
                         source_design_native=source_design_native,
                         generated_html_capture=generated_html_capture,
                         teaching_format=teaching_format, explanation_depth=explanation_depth,
                         teaching_persona=teaching_persona,
                         visual_detail=visual_detail, theme=theme,
                         selected_outputs=selected_outputs,
                         subject_id=subject_id, learner_id=learner_id,
                         profile_preset=profile_preset, learning_style=learning_style,
                         skill_level=skill_level, pace_preference=pace_preference)
        if single_pack is not None:
            req = _manuscript_request(single_pack, voice=voice, quality=quality,
                                      style=style, include_music=include_music,
                                      include_captions=include_captions,
                                      narration_speed=narration_speed, teacher_id=teacher_id,
                                      source_design_native=source_design_native,
                                      generated_html_capture=generated_html_capture,
                                      teaching_format=teaching_format, explanation_depth=explanation_depth,
                                      teaching_persona=teaching_persona,
                                      visual_detail=visual_detail, theme=theme,
                                      selected_outputs=selected_outputs,
                                      subject_id=subject_id, learner_id=learner_id,
                                      profile_preset=profile_preset, learning_style=learning_style,
                                      skill_level=skill_level, pace_preference=pace_preference)
        elif archive_packs:
            req = _manuscript_request(archive_packs[index], voice=voice, quality=quality,
                                      style=style, include_music=include_music,
                                      include_captions=include_captions,
                                      narration_speed=narration_speed, teacher_id=teacher_id,
                                      source_design_native=source_design_native,
                                      generated_html_capture=generated_html_capture,
                                      teaching_format=teaching_format, explanation_depth=explanation_depth,
                                      teaching_persona=teaching_persona,
                                      visual_detail=visual_detail, theme=theme,
                                      selected_outputs=selected_outputs,
                                      subject_id=subject_id, learner_id=learner_id,
                                      profile_preset=profile_preset, learning_style=learning_style,
                                      skill_level=skill_level, pace_preference=pace_preference)
        elif text in known:
            req = curriculum_request(known[text], CurriculumVideoOptions(
                quality=quality, voice=voice, include_music=include_music,
                include_captions=include_captions, narration_speed=narration_speed,
                style=style, teacher_id=teacher_id, subject_id=subject_id,
                source_design_native=source_design_native,
                generated_html_capture=generated_html_capture,
                explanation_depth=explanation_depth,
                learner_id=learner_id, profile_preset=profile_preset,
                learning_style=learning_style, skill_level=skill_level,
                pace_preference=pace_preference, selected_outputs=selected_outputs,
            ))
        if index == 0 and preview_id:
            req.preview_id = preview_id
            preview_dir = Path(JOBS_DIR).parent / "scene_previews" / "pre_generation" / preview_id
            try:
                metadata = json.loads((preview_dir / "request.json").read_text(encoding="utf-8"))
                supplied = req.model_dump(exclude={"preview_id"})
                fingerprint = hashlib.sha256(json.dumps(
                    supplied, sort_keys=True, ensure_ascii=False, default=str
                ).encode("utf-8")).hexdigest()
                if fingerprint != metadata.get("request_fingerprint"):
                    raise ValueError("The source or settings changed after preview.")
                req._prebuilt_plan = json.loads((preview_dir / "scene_plan.json").read_text(encoding="utf-8"))
                lesson_id = metadata.get("lesson_id")
                if lesson_id in curriculum.library()[1]:
                    req._curriculum = curriculum.lesson(lesson_id)
            except (OSError, ValueError, TypeError) as error:
                raise HTTPException(409, "The course preview no longer matches the first selected lesson and settings. Review it again.") from error
        adaptive_requested = any(str(value or "").strip() for value in (
            req.profile_preset, req.learning_style, req.skill_level, req.pace_preference
        ))
        if adaptive_requested and req.get_learner_profile() is None:
            raise HTTPException(400, "Choose a valid learner profile or adaptive settings.")
        jobs.append((_register_job(req, "Queued for course generation..."), req))
    threading.Thread(target=_run_course, args=(jobs,), daemon=True).start()
    return {"jobs": [{"id": job_id, "topic": req.topic} for job_id, req in jobs]}


@app.post("/api/courses/inspect")
def inspect_course(file: UploadFile = File(...)):
    try:
        data = read_upload_limited(file)
        if data[:4] == bytes((0x50, 0x4B, 0x03, 0x04)):
            validate_archive_bytes(data)
    except ValueError as error:
        raise HTTPException(413, str(error)) from error
    try:
        from aivideo.manuscripts import identify_upload

        archive_manifest = _manuscript_archive_manifest(data)
        if archive_manifest:
            prefix, rows = archive_manifest
            from aivideo.manuscript_ingest import parse_manuscript_bytes
            first_row = rows[0]
            first_pack = parse_manuscript_bytes(
                _manuscript_archive_document(data, prefix, first_row), first_row)
            blockers = first_pack.get("validation", {}).get("blockers", [])
            review = {"issues": blockers, "blockers": blockers,
                      "warnings": first_pack.get("validation", {}).get("review_flags", []),
                      "structure_complete": not blockers}
            return {"kind": "manuscript library", "count": len(rows),
                    "first_lesson": first_pack.get("title") or first_row.get("title"),
                    "first_id": first_pack.get("lesson_id") or first_row.get("lesson_id"),
                    "review": review}

        identified = identify_upload(data)
        if len(identified) == 1:
            from aivideo.manuscript_ingest import parse_manuscript_bytes
            pack = parse_manuscript_bytes(data)
            blockers = pack.get("validation", {}).get("blockers", [])
            review = {"issues": blockers, "blockers": blockers,
                      "warnings": pack.get("validation", {}).get("review_flags", []),
                      "structure_complete": not blockers}
            return {"kind": "lesson manuscript", "count": 1,
                    "first_lesson": pack.get("title") or "Lesson",
                    "first_id": pack.get("lesson_id") or identified[0],
                    "review": review}
        units = curriculum.import_units(data)
    except (BadZipFile, KeyError, ParseError, ValueError) as error:
        raise HTTPException(400, f"Could not read lessons. {error}") from error
    kind = "manuscript library" if len(identified) > 1 else "lesson manuscript" if identified else "course document"
    first = identified[0] if identified else None
    # The upload is a multi-lesson archive. Its old embedded audit may not
    # describe the current manuscript files, so do not present it as current.
    review = None
    return {"kind":kind, "count":len(units), "first_lesson":units[0][1] if units else None,
            "first_id":first, "review":review}


@app.post("/api/manuscript/inspect")
def inspect_manuscript(file: UploadFile = File(...)):
    """Parse a single lesson manuscript docx and return its lesson_pack with
    validation results, production cues, and blocker list.  No video is built.
    Returns 422 if the manuscript has blocking content issues.
    """
    try:
        data = read_upload_limited(file)
        if data[:4] == bytes((0x50, 0x4B, 0x03, 0x04)):
            validate_archive_bytes(data)
    except ValueError as error:
        raise HTTPException(413, str(error)) from error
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
        "review_flags": pack.get("validation", {}).get("review_flags", []),
        "blocker_count": 0,
    }


@app.post("/api/manuscript/video")
def render_manuscript(
    file: UploadFile = File(...),
    voice: str = Form("af_heart"),
    quality: str = Form("standard"),
    style: str = Form("auto"),
    include_music: bool = Form(True),
    include_captions: bool = Form(True),
    narration_speed: float = Form(1.0),
    source_design_native: bool = Form(True),
    generated_html_capture: bool = Form(True),
    teacher_id: TeacherId | None = Form(None),
    subject_id: str | None = Form(None),
    learner_id: str | None = Form(None),
    profile_preset: str | None = Form(None),
    learning_style: str | None = Form(None),
    skill_level: str | None = Form(None),
    pace_preference: str | None = Form(None),
    teaching_format: str | None = Form(None),
    explanation_depth: Literal["brief", "detailed"] = Form("detailed"),
    teaching_persona: str | None = Form(None),
    visual_detail: str | None = Form(None),
    theme: str = Form("auto"),
    selected_outputs: list[str] = Form(["video"]),
):
    """Upload a single lesson manuscript docx and generate a video from it.
    Returns 422 immediately if the manuscript has blocking content issues.
    """
    if not isinstance(include_music, bool):
        include_music = True
    if not selected_outputs or set(selected_outputs) - VALID_SELECTED_OUTPUTS:
        raise HTTPException(400, "Choose one or more supported outputs to generate.")
    if not isinstance(include_captions, bool):
        include_captions = True
    if not isinstance(narration_speed, (int, float)):
        narration_speed = 1.0
    if not isinstance(style, str):
        style = "auto"
    if not isinstance(source_design_native, bool):
        source_design_native = True
    if not isinstance(generated_html_capture, bool):
        generated_html_capture = True
    if (voice not in KOKORO_ARTISTS or quality not in ("draft", "standard", "cinematic")
            or style not in ("auto", "classic", "whiteboard", "kawaii", "anime")
            or not 0.75 <= narration_speed <= 1.25):
        raise HTTPException(400, "Invalid voice or quality setting.")
    if subject_id:
        from aivideo.subject_library import get_subject
        if get_subject(subject_id) is None:
            raise HTTPException(400, "Choose a supported subject or leave Subject on Auto.")
    try:
        data = read_upload_limited(file)
        if data[:4] == bytes((0x50, 0x4B, 0x03, 0x04)):
            validate_archive_bytes(data)
    except ValueError as error:
        raise HTTPException(413, str(error)) from error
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

    return create_job_endpoint(_manuscript_request(
        pack, voice=voice, quality=quality, style=style,
        include_music=include_music, include_captions=include_captions,
        narration_speed=narration_speed, teacher_id=teacher_id,
        subject_id=subject_id, learner_id=learner_id,
        profile_preset=profile_preset, learning_style=learning_style,
        skill_level=skill_level, pace_preference=pace_preference,
        source_design_native=source_design_native,
        generated_html_capture=generated_html_capture,
        teaching_format=teaching_format, explanation_depth=explanation_depth,
        teaching_persona=teaching_persona,
        visual_detail=visual_detail, theme=theme,
        selected_outputs=selected_outputs,
    ))


@app.get("/api/jobs/{job_id}")
def get_job_endpoint(job_id: str):
    job = _job_response(job_id)
    if not job:
        raise HTTPException(404, "Unknown job")
    return job


def _preview_plan_for_job(job_id: str, job_dir: Path):
    """Prefer the exact scene plan saved with this job for honest previews."""
    from aivideo.models import ScenePlan

    plan_file = job_dir / "scene_plan.json"
    if plan_file.is_file():
        try:
            return ScenePlan.from_dict(json.loads(plan_file.read_text(encoding="utf-8-sig")))
        except (OSError, ValueError, TypeError, KeyError):
            pass
    pack_file = job_dir / "lesson_pack.json"
    if pack_file.is_file():
        try:
            pack = json.loads(pack_file.read_text(encoding="utf-8-sig"))
            lesson_id = str(pack.get("lesson_id", ""))
            if re.fullmatch(r"L\d{3}", lesson_id):
                from aivideo.codelaunch_scene_guide import build_guide_plan
                plan = build_guide_plan(lesson_id)
                if plan is not None:
                    return plan
        except (OSError, ValueError, TypeError):
            pass
    return None


@app.get("/api/jobs/{job_id}/scene-preview-plan")
def get_scene_preview_plan(job_id: str):
    if not re.fullmatch(r"[0-9a-f]{10}", job_id):
        raise HTTPException(404, "Unknown job")
    job_dir = _job_directory(job_id).resolve()
    if job_dir.parent != Path(JOBS_DIR).resolve() or not get_job(job_id):
        raise HTTPException(404, "Unknown job")
    plan = _preview_plan_for_job(job_id, job_dir)
    if plan is None:
        raise HTTPException(404, "This job has no scene plan to preview.")
    source = "attached lesson manuscript" if (job_dir / "lesson_pack.json").is_file() else "saved scene plan"
    return {"plan": plan.to_dict(), "source": source}


def _render_scene_preview_files(scene, scene_index: int, request: ScenePreviewRequest,
                                preview_dir: Path, url_for_file):
    from aivideo.portfolio_demo import render_portfolio
    from aivideo import tts, video

    if request.narration is not None:
        scene.narration = request.narration.strip() or scene.title
    if request.actions is not None:
        scene.visual["actions"] = request.actions
        scene.visual["html_workshop"] = True
        scene.visual.pop("desktop_steps", None)
    elif request.desktop_steps is not None:
        scene.visual["desktop_steps"] = request.desktop_steps
        scene.visual["_preview_steps_authoritative"] = True
    if (request.desktop_steps is None and
            not (scene.visual.get("html_workshop") and scene.visual.get("actions"))):
        from aivideo.desktop_lesson import desktop_steps
        scene.visual["desktop_steps"] = desktop_steps(scene)

    preview_dir.mkdir(parents=True, exist_ok=True)
    nonce = uuid.uuid4().hex[:10]
    audio_file = preview_dir / f"preview-{nonce}.wav"
    output_file = preview_dir / f"preview-{nonce}.mp4"
    tts.synthesize(scene.narration, str(audio_file), "kokoro", request.voice,
                   role=scene.teaching_role or "explain", speed=request.narration_speed)
    if scene.visual.get("recall_pause_seconds"):
        tts.add_visual_hold(str(audio_file), float(scene.visual["recall_pause_seconds"]))
    try:
        render_portfolio(scene, str(audio_file), str(output_file), None,
                         reduced_motion=False)
    finally:
        scene.visual.pop("_preview_steps_authoritative", None)
    duration = video.audio_seconds(str(audio_file))
    preview_file = output_file
    music_added = False
    if request.include_music:
        music_file = preview_dir / f"preview-{nonce}-music.mp4"
        music_timeline = [{"scene": scene_index,
                           "teaching_role": scene.teaching_role or "explain",
                           "title": scene.title,
                           "duration": video.audio_seconds(str(output_file))}]
        mixed = video.add_lesson_music(str(output_file), str(music_file),
                                       music_timeline, enabled=True)
        if mixed == str(music_file) and music_file.is_file() and music_file.stat().st_size:
            preview_file = music_file
            music_added = True
    return {"scene_index": scene_index, "title": scene.title, "duration": duration,
            "music_added": music_added, "url": url_for_file(preview_file.name)}


@app.get("/api/curriculum/{key}/scene-preview-plan")
def get_curriculum_scene_preview_plan(key: str):
    if key not in curriculum.library()[1]:
        raise HTTPException(404, "Unknown curriculum lesson.")
    row = curriculum.lesson(key)
    pack = row.get("manuscript_pack")
    if pack:
        from aivideo.manuscript_scene_builder import build_full_scene_plan
        plan = build_full_scene_plan(pack)
        context = {**row, "_manuscript_pack": pack}
        source = "lesson manuscript"
    else:
        from aivideo.codelaunch_scene_guide import build_guide_plan
        plan = build_guide_plan(key)
        if plan is None:
            plan = curriculum.teaching_plan(row)
        context = row
        source = "curriculum lesson plan"

    from aivideo.lesson_closing import add_lesson_closing
    from aivideo.technical_terms import (
        attach_terms, expand_acronyms, expand_command_terms,
        glossary_definitions, materialize_term_cards,
    )
    add_lesson_closing(plan, context)
    manuscript = row.get("manuscript") or {}
    sections = manuscript.get("sections") if isinstance(manuscript, dict) else {}
    if isinstance(sections, dict):
        attach_terms(plan, glossary_definitions(sections.get("Glossary", [])))
    expand_acronyms(plan)
    expand_command_terms(plan)
    materialize_term_cards(plan)
    from aivideo.scene_visual_router import select_registered_design
    for scene in plan.scenes:
        visual = scene.visual if isinstance(scene.visual, dict) else {}
        scene.visual = visual
        selected_design = select_registered_design(scene)
        if selected_design:
            visual["preview_design_id"] = selected_design
    return {"plan": plan.to_dict(), "source": source}


def _workspace_response(manifest: dict, prefix: str) -> dict:
    """Attach browser URLs to the relative files in a workspace manifest."""
    result = dict(manifest)
    result["index_url"] = prefix + "index.html"
    result["manifest_url"] = prefix + "workspace_manifest.json"
    result["outputs"] = [
        {**item, "url": prefix + str(item["file"])} for item in manifest.get("outputs", [])
    ]
    return result


@app.post("/api/curriculum/{key}/workspace")
def generate_curriculum_workspace(key: str, request: LearningWorkspaceRequest):
    """Generate the editable Notebook-style artifact set for any lesson."""
    if request.selected_outputs is not None and (not request.selected_outputs or set(request.selected_outputs) - (VALID_SELECTED_OUTPUTS - {"video"})):
        raise HTTPException(400, "Choose one or more supported study materials.")
    if key not in curriculum.library()[1]:
        raise HTTPException(404, "Unknown curriculum lesson.")
    from aivideo.models import ScenePlan
    from aivideo.learning_workspace import build_learning_workspace

    preview = get_curriculum_scene_preview_plan(key)
    plan = ScenePlan.from_dict(preview["plan"])
    root = Path(CURRICULUM_WORKSPACES_DIR) / key
    root.mkdir(parents=True, exist_ok=True)
    manifest = build_learning_workspace(
        plan, root,
        learner_mode=request.learner_mode,
        teacher_style=request.teacher_style,
        difficulty=request.difficulty,
        source=f"curriculum:{key}",
        synthesize_audio=request.include_audio and (request.selected_outputs is None or "audio_explanation" in request.selected_outputs),
        audio_engine="auto",
        audio_voice=request.voice,
        selected_outputs=request.selected_outputs,
    )
    return _workspace_response(manifest, f"/curriculum-workspaces/{quote(key, safe='')}/learning_workspace/")


@app.post("/api/jobs/{job_id}/workspace")
def generate_job_workspace(job_id: str, request: LearningWorkspaceRequest):
    """Regenerate workspace artifacts for a completed lesson or source job."""
    if request.selected_outputs is not None and (not request.selected_outputs or set(request.selected_outputs) - (VALID_SELECTED_OUTPUTS - {"video"})):
        raise HTTPException(400, "Choose one or more supported study materials.")
    if not re.fullmatch(r"[0-9a-f]{10}", job_id):
        raise HTTPException(404, "Unknown job.")
    job = get_job(job_id)
    root = _job_directory(job_id).resolve()
    if not job or root.parent != Path(JOBS_DIR).resolve() or job["state"] not in ("done", "degraded"):
        raise HTTPException(409, "The job must finish before its learning workspace can be generated.")
    plan_file = root / "scene_plan.json"
    if not plan_file.is_file():
        raise HTTPException(404, "This job has no final scene plan.")
    from aivideo.models import ScenePlan
    from aivideo.learning_workspace import build_learning_workspace

    try:
        plan = ScenePlan.from_dict(json.loads(plan_file.read_text(encoding="utf-8-sig")))
        manifest = build_learning_workspace(
            plan, root,
            learner_mode=request.learner_mode,
            teacher_style=request.teacher_style,
            difficulty=request.difficulty,
            source=f"job:{job_id}",
            synthesize_audio=request.include_audio and (request.selected_outputs is None or "audio_explanation" in request.selected_outputs),
            audio_engine="auto",
            audio_voice=request.voice,
            selected_outputs=request.selected_outputs,
        )
    except Exception as error:
        raise HTTPException(500, f"Could not build learning workspace: {error}") from error
    return _workspace_response(manifest, f"{_job_file_prefix(job_id)}/learning_workspace/")


@app.post("/api/manuscript/scene-preview-plan")
def load_manuscript_scene_preview_plan(file: UploadFile = File(...)):
    try:
        data = read_upload_limited(file)
        if data[:4] == bytes((0x50, 0x4B, 0x03, 0x04)):
            validate_archive_bytes(data)
    except ValueError as error:
        raise HTTPException(413, str(error)) from error
    try:
        from aivideo.manuscript_ingest import parse_manuscript_bytes
        from aivideo.manuscript_scene_builder import build_full_scene_plan

        pack = parse_manuscript_bytes(data)
    except Exception as error:
        raise HTTPException(400, f"Could not parse manuscript: {error}") from error
    blockers = pack.get("validation", {}).get("blockers", [])
    if blockers:
        raise HTTPException(422, {"message": "Fix the manuscript issues before previewing.",
                                  "lesson_id": pack.get("lesson_id"), "blockers": blockers})

    lesson_id = str(pack.get("lesson_id", ""))
    plan = build_full_scene_plan(pack)
    source = "uploaded lesson manuscript"

    from aivideo.lesson_closing import add_lesson_closing
    from aivideo.technical_terms import expand_acronyms, expand_command_terms, materialize_term_cards
    context = ({**curriculum.lesson(lesson_id), "_manuscript_pack": pack}
               if lesson_id in curriculum.library()[1] else pack)
    add_lesson_closing(plan, context)
    expand_acronyms(plan)
    expand_command_terms(plan)
    materialize_term_cards(plan)

    preview_id = uuid.uuid4().hex[:16]
    preview_dir = Path(JOBS_DIR).parent / "scene_previews" / "uploads" / preview_id
    preview_dir.mkdir(parents=True, exist_ok=False)
    (preview_dir / "scene_plan.json").write_text(
        json.dumps(plan.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
    return {"preview_id": preview_id, "lesson_id": lesson_id,
            "title": pack.get("title", plan.topic), "source": source,
            "plan": plan.to_dict()}


@app.post("/api/curriculum/{key}/scene-preview")
def render_curriculum_scene_preview(key: str, request: ScenePreviewRequest):
    if key not in curriculum.library()[1]:
        raise HTTPException(404, "Unknown curriculum lesson.")
    preview_response = get_curriculum_scene_preview_plan(key)
    from aivideo.models import ScenePlan
    plan = ScenePlan.from_dict(preview_response["plan"])
    if request.scene_index >= len(plan.scenes):
        raise HTTPException(404, "Scene number is outside this lesson.")
    preview_dir = Path(JOBS_DIR).parent / "scene_previews" / key
    try:
        return _render_scene_preview_files(
            plan.scenes[request.scene_index], request.scene_index, request, preview_dir,
            lambda filename: f"/api/curriculum/{key}/scene-preview-files/{filename}")
    except Exception as error:
        raise HTTPException(500, f"Scene preview failed: {error}") from error


@app.post("/api/manuscript/scene-preview/{preview_id}")
def render_manuscript_scene_preview(preview_id: str, request: ScenePreviewRequest):
    if not re.fullmatch(r"[0-9a-f]{16}", preview_id):
        raise HTTPException(404, "Unknown manuscript preview.")
    preview_dir = Path(JOBS_DIR).parent / "scene_previews" / "uploads" / preview_id
    plan_file = preview_dir / "scene_plan.json"
    if not plan_file.is_file():
        raise HTTPException(404, "Load a lesson manuscript before previewing a scene.")
    try:
        from aivideo.models import ScenePlan
        plan = ScenePlan.from_dict(json.loads(plan_file.read_text(encoding="utf-8")))
        if request.scene_index >= len(plan.scenes):
            raise HTTPException(404, "Scene number is outside this lesson.")
        return _render_scene_preview_files(
            plan.scenes[request.scene_index], request.scene_index, request, preview_dir,
            lambda filename: f"/api/manuscript/scene-preview-files/{preview_id}/{filename}")
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(500, f"Scene preview failed: {error}") from error


@app.get("/api/curriculum/{key}/scene-preview-files/{filename}")
def get_curriculum_scene_preview_file(key: str, filename: str):
    if (key not in curriculum.library()[1] or
            not re.fullmatch(r"preview-[0-9a-f]{10}(?:-music)?\.mp4", filename)):
        raise HTTPException(404, "Unknown scene preview.")
    root = (Path(JOBS_DIR).parent / "scene_previews").resolve()
    target = (root / key / filename).resolve()
    if target.parent != (root / key).resolve() or not target.is_file():
        raise HTTPException(404, "Scene preview file not found.")
    return FileResponse(target, media_type="video/mp4", filename=filename)


@app.get("/api/manuscript/scene-preview-files/{preview_id}/{filename}")
def get_manuscript_scene_preview_file(preview_id: str, filename: str):
    if (not re.fullmatch(r"[0-9a-f]{16}", preview_id) or
            not re.fullmatch(r"preview-[0-9a-f]{10}(?:-music)?\.mp4", filename)):
        raise HTTPException(404, "Unknown manuscript scene preview.")
    root = (Path(JOBS_DIR).parent / "scene_previews" / "uploads").resolve()
    target = (root / preview_id / filename).resolve()
    if target.parent != (root / preview_id).resolve() or not target.is_file():
        raise HTTPException(404, "Scene preview file not found.")
    return FileResponse(target, media_type="video/mp4", filename=filename)


@app.post("/api/jobs/{job_id}/scene-preview")
def render_single_scene_preview(job_id: str, request: ScenePreviewRequest):
    """Render one editable scene to a new file without changing the lesson."""
    if not re.fullmatch(r"[0-9a-f]{10}", job_id):
        raise HTTPException(404, "Unknown job")
    job = get_job(job_id)
    job_dir = _job_directory(job_id).resolve()
    root = Path(JOBS_DIR).resolve()
    plan_file = job_dir / "scene_plan.json"
    if not job or job_dir.parent != root or not plan_file.is_file():
        raise HTTPException(404, "This job has no saved scene plan yet.")
    try:
        from aivideo.portfolio_demo import render_portfolio
        from aivideo import tts, video

        plan = _preview_plan_for_job(job_id, job_dir)
        if plan is None:
            raise HTTPException(404, "This job has no scene plan to preview.")
        if request.scene_index >= len(plan.scenes):
            raise HTTPException(404, "Scene number is outside this lesson.")
        scene = plan.scenes[request.scene_index]
        source_narration = scene.narration or scene.title
        if request.narration is not None:
            scene.narration = request.narration.strip() or scene.title
        if request.actions is not None:
            scene.visual["actions"] = request.actions
            scene.visual["html_workshop"] = True
            scene.visual.pop("desktop_steps", None)
        elif request.desktop_steps is not None:
            scene.visual["desktop_steps"] = request.desktop_steps
            scene.visual["_preview_steps_authoritative"] = True
        if (request.desktop_steps is None and
                not (scene.visual.get("html_workshop") and scene.visual.get("actions"))):
            from aivideo.desktop_lesson import desktop_steps
            scene.visual["desktop_steps"] = desktop_steps(scene)

        previews = job_dir / "scene_previews"
        previews.mkdir(exist_ok=True)
        nonce = uuid.uuid4().hex[:10]
        audio_file = previews / f"preview-{nonce}.wav"
        output_file = previews / f"preview-{nonce}.mp4"
        existing_audio = job_dir / "audio" / f"a_{request.scene_index:02d}.wav"
        narration_changed = (request.narration is not None or
                             (scene.narration or scene.title) != source_narration)
        if existing_audio.is_file() and not narration_changed:
            audio_file = existing_audio
        else:
            engine = job.get("engine") or "kokoro"
            tts.synthesize(scene.narration, str(audio_file), engine,
                           request.voice, role=scene.teaching_role)
            if scene.visual.get("recall_pause_seconds"):
                tts.add_visual_hold(str(audio_file), float(scene.visual["recall_pause_seconds"]))
        try:
            render_portfolio(scene, str(audio_file), str(output_file), None,
                             reduced_motion=bool(job.get("reduced_motion", False)))
        finally:
            scene.visual.pop("_preview_steps_authoritative", None)
        duration = video.audio_seconds(str(audio_file))
        preview_file = output_file
        music_added = False
        if request.include_music:
            music_file = previews / f"preview-{nonce}-music.mp4"
            music_timeline = [{
                "scene": request.scene_index,
                "teaching_role": scene.teaching_role or "explain",
                "title": scene.title,
                "duration": video.audio_seconds(str(output_file)),
            }]
            mixed = video.add_lesson_music(str(output_file), str(music_file),
                                           music_timeline, enabled=True)
            if mixed == str(music_file) and music_file.is_file() and music_file.stat().st_size:
                preview_file = music_file
                music_added = True
        return {"scene_index": request.scene_index, "title": scene.title,
                "duration": duration, "music_added": music_added,
                "url": f"{_job_file_prefix(job_id)}/scene_previews/{preview_file.name}"}
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(500, f"Scene preview failed: {error}") from error


def _music_remix_file(job_id: str) -> Path:
    return _job_directory(job_id) / "remixes" / "lesson-music-remix.mp4"


@app.get("/api/jobs/{job_id}/music-remix")
def get_music_remix(job_id: str):
    if not re.fullmatch(r"[0-9a-f]{10}", job_id):
        raise HTTPException(404, "Unknown job")
    target = _music_remix_file(job_id)
    if not target.is_file():
        raise HTTPException(404, "No separate music remix has been made for this lesson.")
    return {"url": f"{_job_file_prefix(job_id)}/remixes/{target.name}"}


@app.post("/api/jobs/{job_id}/music-remix")
def create_music_remix(job_id: str):
    """Make an audible music version from voice-only scene clips, preserving the original."""
    if not re.fullmatch(r"[0-9a-f]{10}", job_id):
        raise HTTPException(404, "Unknown job")
    job = get_job(job_id)
    if not job or job.get("state") not in ("done", "degraded"):
        raise HTTPException(409, "Wait for this lesson render to finish before remixing it.")
    job_dir = _job_directory(job_id)
    timeline_path = job_dir / "timeline.json"
    if not timeline_path.is_file():
        raise HTTPException(404, "This lesson has no saved scene timeline.")
    try:
        timeline = json.loads(timeline_path.read_text(encoding="utf-8-sig"))
        clips = sorted((job_dir / "clips").glob("c_*.mp4"))
        if not clips or len(clips) != len(timeline):
            raise HTTPException(409, "The voice-only scene clips do not match the saved timeline.")
        target = _music_remix_file(job_id)
        target.parent.mkdir(parents=True, exist_ok=True)
        from aivideo import video
        with tempfile.TemporaryDirectory(dir=target.parent) as temporary:
            voice_only = Path(temporary) / "voice-only.mp4"
            video.concat([str(path) for path in clips], str(voice_only))
            video.normalize_mix(str(voice_only), title=job.get("topic") or "Lesson")
            mixed = video.add_lesson_music(str(voice_only), str(target), timeline, enabled=True)
            if mixed != str(target) or not target.is_file():
                raise RuntimeError("The background music mix did not complete. Check the FFmpeg log and stock music files.")
        return {"url": f"{_job_file_prefix(job_id)}/remixes/{target.name}"}
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(500, f"Music remix failed: {error}") from error


@app.post("/api/lessons/cl01-responsive")
def create_responsive_lesson():
    job_id = uuid.uuid4().hex[:10]
    create_job(job_id, state="queued", status="Queued for the motion lesson...",
               format="deep_dive", length="default", style="classic",
               quality="cinematic", engine="windows" if os.name == "nt" else "espeak",
               topic=RESPONSIVE_TITLE,
               folder_name=_job_folder_name(job_id, RESPONSIVE_TITLE), source_hash="cl01-responsive")
    _job_directory(job_id, create=True)
    threading.Thread(target=_run, args=(job_id,), daemon=True).start()
    return _job_response(job_id)


def downloadable_video(job_id, *, low_bandwidth=False):
    if not re.fullmatch(r"[0-9a-f]{10}", job_id):
        raise HTTPException(404, "Video not found.")
    job = get_job(job_id)
    path = str(_job_directory(job_id) / ("lesson-480p.mp4" if low_bandwidth else "lesson.mp4"))
    if not job or job["state"] not in ("done", "degraded") or not os.path.isfile(path):
        raise HTTPException(404, "Video not found.")
    title = (job.get("plan") or {}).get("topic") or job.get("topic") or "Lesson"
    stem = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "-", title).strip(" .")[:150].rstrip(" .")
    if re.fullmatch(r"(?i)(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?", stem):
        stem = f"Video - {stem}"
    created = str(job.get("created_at") or "")[:10]
    job_tag = f"{created} - {job_id}" if created else job_id
    suffix = " (480p)" if low_bandwidth else ""
    return path, f"{stem or 'Lesson'} - {job_tag}{suffix}.mp4"


@app.api_route("/api/jobs/{job_id}/download", methods=["GET", "HEAD"])
def download_video(job_id: str, asset: Literal["video","transcript","srt","vtt"] = "video"):
    path, filename = downloadable_video(job_id)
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
def control_job(job_id: str, action: Literal["pause", "resume", "stop", "retry", "restart", "delete"]):
    from aivideo.db import clear_job_stages, delete_job_records

    with _controls:
        row = get_job(job_id)
        if not row:
            raise HTTPException(404, "Job no longer exists.")
        state = row["state"]
        if action == "delete":
            if state not in ("done", "degraded", "error", "cancelled", "interrupted") or job_id in _active_jobs:
                raise HTTPException(409, "Stop this job before deleting its files.")
            root = Path(JOBS_DIR).resolve()
            target = _job_directory(job_id)
            if not re.fullmatch(r"[a-fA-F0-9]{10}", job_id) or target.resolve().parent != root or target.resolve() != target:
                raise HTTPException(400, "Invalid job directory.")
            try:
                if target.exists():
                    shutil.rmtree(target)
            except OSError as exc:
                raise HTTPException(409, "Close any open render files and retry deletion.") from exc
            delete_job_records(job_id)
            return {"state":"deleted"}
        if action in ("retry", "restart"):
            if state not in ("error", "cancelled", "interrupted") or job_id in _active_jobs:
                raise HTTPException(409, "Only stopped, interrupted, or failed jobs can be restarted.")
            req, recovered = _recover_job_request(row)
            if req is None:
                raise HTTPException(409, "This older job has no saved source/settings. Re-submit its source to render again.")
            if recovered and action == "retry":
                raise HTTPException(409, "This older job has no saved scene checkpoints. Choose Restart fresh instead.")
            if recovered:
                request_payload = {"job_request_version": JOB_REQUEST_CONTRACT_VERSION,
                                   "design_contract_version": DESIGN_CONTRACT_VERSION,
                                   "model": req.model_dump(mode="json"), "curriculum": req._curriculum}
                update_job(job_id, request_json=json.dumps(request_payload, ensure_ascii=False, default=str))
            if action == "restart":
                _remove_incomplete_job_files(job_id)
                _job_directory(job_id, create=True)
                update_job(job_id, result_json={})
                status = ("Fresh restart queued from the current curriculum source and default settings"
                          if recovered else "Fresh restart queued; partial scene renders were cleared")
            else:
                status = ("Retry queued from the current curriculum source and default settings"
                          if recovered else "Retry queued; checking saved scene renders")
            clear_job_stages(job_id)
            update_job(job_id, state="queued", status=status, traceback=None)
            threading.Thread(target=_run, args=(job_id, req), daemon=True).start()
            _controls.notify_all()
            return {"state":"queued", "status":status}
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
                state, message = "cancelled","Stopped by user; completed scenes were kept"
        else:
            raise HTTPException(409, "Job state changed. Refresh the queue.")
        update_job(job_id,state=state,status=message)
        _controls.notify_all()
        return {"state":state,"status":message}


@app.get("/api/render-queue")
def render_queue():
    from aivideo.db import active_render_jobs
    jobs = active_render_jobs(_worker_started)
    for job in jobs:
        job["folder_name"] = _job_directory(job["id"]).name
        job_dir = _job_directory(job["id"])
        job["completed_scenes"] = len(list((job_dir / "clips").glob("c_*.mp4")))
        row = get_job(job["id"]) or {}
        req, recovered = _recover_job_request(row)
        job["has_request"] = bool(req is not None and not recovered)
        job["can_restart"] = req is not None
    return jobs


@app.get("/api/videos")
def video_history_endpoint(limit: int = 20):
    """Return recently generated videos from the DB index."""
    from aivideo.db import video_history
    rows = video_history(limit=limit)
    available = []
    for row in rows:
        # Older seeded/library records may use descriptive IDs rather than
        # the current ten-hex job IDs. They cannot be resolved through the
        # managed job directory; skip them instead of failing the whole API
        # response and hiding every valid generated video.
        job_id = str(row.get("job_id") or "")
        if not re.fullmatch(r"[a-fA-F0-9]{10}", job_id):
            continue
        job_dir = _job_directory(job_id)
        video_path = job_dir / "lesson.mp4"
        if not video_path.is_file():
            continue
        row["video_path"] = str(video_path)
        row["folder_name"] = job_dir.name
        for image_name in ("poster.png", "cover.png"):
            if (job_dir / image_name).is_file():
                row["poster_url"] = f"{_job_file_prefix(row['job_id'])}/{image_name}"
                break
        available.append(row)
    return available


@app.get("/api/jobs")
def list_jobs_endpoint(limit: int = 20, offset: int = 0):
    """List recent jobs – used by the history panel."""
    rows = list_jobs(limit=limit, offset=offset)
    for row in rows:
        row.pop("request_json", None)
        row["folder_name"] = _job_directory(row["id"]).name
    return rows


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


@app.get("/api/adaptive/profiles")
def adaptive_profiles():
    """Return the learner presets used by both the API and Studio UI."""
    from aivideo.adaptive.profiles import PROFILE_PRESETS

    return {name: profile.to_dict() for name, profile in sorted(PROFILE_PRESETS.items())}


class SubjectDetectRequest(BaseModel):
    text: str = ""
    topic: str | None = None
    subject_id: str | None = None


@app.get("/api/subjects")
def subject_catalog():
    """Return the open-world subject catalog and engine capabilities."""
    from aivideo.subject_library import subject_catalog as get_catalog

    return get_catalog()


@app.get("/api/visual-assets")
def visual_asset_search(q: str = "", subject_id: str | None = None, limit: int = 12):
    """Inspect the local, license-indexed assets available to scene composition."""
    from aivideo.subject_library import get_subject
    from aivideo.visual_assets import catalog as get_assets, search_icons, search_visuals

    limit = max(1, min(int(limit), 100))
    if subject_id and not get_subject(subject_id):
        raise HTTPException(status_code=422, detail=f"Unknown subject id: {subject_id}")
    assets = get_assets()
    return {
        "catalog_version": assets.get("schema_version", 0),
        "icon_count": len(assets.get("icons", [])),
        "illustration_count": len(assets.get("visuals", [])),
        "packs": assets.get("packs", []),
        "icons": search_icons(q, subject_id=subject_id, limit=limit) if q or subject_id else [],
        "illustrations": search_visuals(q, subject_id=subject_id, limit=limit) if q or subject_id else [],
    }


@app.get("/api/design-library")
def design_library_status():
    """Expose the actual design layers the generation engine can resolve.

    This is deliberately an inventory, not a promise that every lesson uses
    every layer. Source players are selected by exact scene ID/title and the
    v28 library remains the editable fallback when no supplied frame matches.
    """
    from aivideo.source_design_bridge import SOURCE_PRECEDENCE, public_player_name, source_catalog
    from aivideo.v28_designs import LIBRARY

    # Match production scene counts, including v118 batches constructed by
    # JavaScript helpers that static text extraction cannot see.
    catalog = source_catalog(prefer_runtime=True)
    edit_packs = {}
    for layer, path in {
        "v68": Path(BASE) / "visual_library" / "custom_designs" / "edits" / "v68_scene_edits.json",
        "general_subject_v26": Path(BASE) / "visual_library" / "custom_designs" / "edits" / "general_subject_v26_edits.json",
        "general_basic_v26": Path(BASE) / "visual_library" / "custom_designs" / "edits" / "general_basic_v26_edits.json",
    }.items():
        edit_count = 0
        if path.is_file():
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
                edits = payload.get("edits", {}) if isinstance(payload, dict) else {}
                edit_count = len(edits) if isinstance(edits, dict) else 0
            except (OSError, json.JSONDecodeError):
                pass
        edit_packs[layer] = {"available": path.is_file(), "edit_count": edit_count}
    if "v68" in edit_packs:
        edit_packs["v118"] = edit_packs.pop("v68")
    layers = []
    for player in SOURCE_PRECEDENCE:
        rows = catalog.get(player, ())
        path = rows[0].path if rows else None
        lessons = sorted({item.lesson_id for item in rows if item.lesson_id != "CUSTOM"})
        custom_scenes = sum(item.lesson_id == "CUSTOM" for item in rows)
        public_id = public_player_name(player, path) or player
        layers.append({
            "id": public_id,
            **({"legacy_id": player} if public_id != player else {}),
            "available": bool(rows),
            "path": path,
            "scene_count": len(rows),
            "custom_scene_count": custom_scenes,
            "lesson_count": len(lessons),
            "lessons": lessons,
        })
    return {
        "precedence": [
            public_player_name(player, next(iter(catalog.get(player, ())), None).path
                               if catalog.get(player) else None) or player
            for player in SOURCE_PRECEDENCE
        ] + ["v28"],
        "source_layers": layers,
        "saved_editor_edits": edit_packs,
        "v28": {
            "template_count": int(LIBRARY.get("count", 0)),
            "design_runtime_count": int(LIBRARY.get("design_runtime_count", 0)),
            "video_runtime_count": int(LIBRARY.get("video_runtime_count", 0)),
            "groups": LIBRARY.get("groups", {}),
        },
        "selection_rule": "Detailed scenes use exact v118 illustrations where available, then subject-custom general scenes for reusable teaching roles. Basic uses the general-basic library. Uncovered scenes use editable v28 patterns. Narration is checked against each selected scene's authored beats before rendering.",
    }


@app.post("/api/design-library/edits/{layer}")
async def upload_design_library_edits(layer: str, file: UploadFile = File(...)):
    """Persist an exported edit pack so fresh video-renderer sessions apply it."""
    filenames = {
        "v68": "v68_scene_edits.json",
        "v118": "v68_scene_edits.json",
        "general_subject_v26": "general_subject_v26_edits.json",
        "general_basic_v26": "general_basic_v26_edits.json",
    }
    if layer not in filenames:
        raise HTTPException(404, "Choose v118 or one of the v26 general design libraries.")
    if not str(file.filename or "").casefold().endswith(".json"):
        raise HTTPException(415, "Upload the JSON file exported by the design editor.")
    try:
        raw = await file.read(12_000_001)
        if len(raw) > 12_000_000:
            raise ValueError("The design edits file is larger than 12 MB.")
    except ValueError as error:
        raise HTTPException(413, str(error)) from error
    try:
        payload = json.loads(raw.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise HTTPException(422, "The selected file is not valid UTF-8 JSON.") from error
    if not isinstance(payload, dict) or not isinstance(payload.get("edits"), dict):
        raise HTTPException(422, "The file must contain an edits object exported by a scene editor.")
    if layer in {"v68", "v118"} and not isinstance(payload.get("added", []), list):
        raise HTTPException(422, "The v118 edit file has an invalid added-scenes list.")
    if layer.startswith("general_") and not isinstance(payload.get("added", []), list):
        raise HTTPException(422, "The general-player edit file has an invalid added-scenes list.")
    target_dir = Path(BASE) / "visual_library" / "custom_designs" / "edits"
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / filenames[layer]
    temporary = target.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(target)
    from aivideo.source_design_bridge import player_for, source_catalog
    from aivideo.design_grammar import _learn, _learn_scene_profile
    source_catalog.cache_clear()
    player_for.cache_clear()
    _learn.cache_clear()
    _learn_scene_profile.cache_clear()
    return {"ok": True, "layer": "v118" if layer in {"v68", "v118"} else layer,
            "filename": target.name,
            "edit_count": len(payload["edits"]),
            "added_scene_count": len(payload.get("added", [])),
            "message": "Saved. New preview and video captures will apply these edits."}


@app.post("/api/subjects/detect")
def detect_subject_endpoint(req: SubjectDetectRequest):
    from aivideo.subject_library import detect_subject

    try:
        profile, evidence = detect_subject(req.text, req.topic, req.subject_id)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return {"subject": profile.to_dict(), "evidence": evidence}


class AdaptiveFeedbackRequest(BaseModel):
    learner_id: str = Field(min_length=1, max_length=80)
    lesson_id: str | None = Field(default=None, max_length=160)
    topic: str | None = Field(default=None, max_length=200)
    profile_preset: str | None = Field(default=None, max_length=80)
    profile: dict | None = None
    responses: list[dict] = Field(default_factory=list)
    correct: int | None = Field(default=None, ge=0)
    total: int | None = Field(default=None, ge=0)


@app.get("/api/adaptive/learners/{learner_id}")
def adaptive_learner_state(learner_id: str):
    try:
        return learner_state_store.get(learner_id)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.post("/api/adaptive/feedback")
def adaptive_feedback(req: AdaptiveFeedbackRequest):
    """Record a completed learner check for future lesson recommendations."""
    from aivideo.adaptive.profiles import LearnerProfile, get_profile

    profile = req.profile
    if req.profile_preset:
        try:
            profile = get_profile(req.profile_preset).to_dict()
        except KeyError as exc:
            raise HTTPException(400, "Unknown learner profile preset.") from exc
    elif profile is not None:
        try:
            profile = LearnerProfile.from_dict(profile).to_dict()
        except (TypeError, ValueError) as exc:
            raise HTTPException(400, "Invalid learner profile.") from exc
    try:
        return learner_state_store.record(
            req.learner_id,
            lesson_id=req.lesson_id,
            topic=req.topic,
            profile_preset=req.profile_preset,
            profile=profile,
            responses=req.responses,
            correct=req.correct,
            total=req.total,
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.get("/api/adaptive/difficulty-bands")
def adaptive_difficulty_bands():
    from aivideo.adaptive.difficulty import all_bands

    return {"bands": all_bands()}


@app.get("/api/adaptive/difficulty-bands/{lesson_id}")
def adaptive_difficulty_band(lesson_id: str):
    from aivideo.adaptive.difficulty import band_for_lesson, scaffold_level_for_lesson

    band = band_for_lesson(lesson_id)
    return {
        "lesson_id": lesson_id,
        "band": band.name,
        "lessons": f"L{band.first:03d}-L{band.last:03d}",
        "assume": band.assume,
        "scaffold": scaffold_level_for_lesson(lesson_id),
        "description": band.description,
    }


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
    text: str = Field(default="", max_length=20_000)
    topic: str | None = Field(default=None, max_length=160)
    format: Literal["deep_dive", "brief", "critique", "debate"] = "deep_dive"
    length: Literal["short", "default", "long"] = "default"
    focus: str = Field(default="", max_length=500)


@app.get("/external-planner")
def external_planner_page():
    return FileResponse(Path(BASE) / "static" / "external_planner.html", headers={"Cache-Control": "no-store"})


@app.get("/api/external-planner/templates")
def external_template_choices(q: str = ""):
    from aivideo.external_scene_plan import exchange_library
    query = q.casefold().strip()
    rows = [t for t in exchange_library() if t.get("html_template") and
            (not query or query in (t["id"] + " " + str(t.get("name", ""))).casefold())]
    return {"total": len(rows), "templates": [{"id": t["id"], "name": t.get("name", "")} for t in rows[:80]]}


class ExternalRenderRequest(BaseModel):
    package_id: str = Field(pattern=r"^[0-9a-f]{32}$")
    review_id: str = Field(pattern=r"^[0-9a-f]{32}$")
    voice: str = "af_heart"
    narration_speed: float = Field(default=0.94, ge=0.75, le=1.25)


@app.post("/api/external-planner/render")
def external_plan_render(request: ExternalRenderRequest):
    from aivideo.external_scene_plan import _folder, validate_plan
    try:
        raw = json.loads((_folder(request.package_id) / request.review_id / "plan.json").read_text(encoding="utf-8"))
        plan, package = validate_plan(raw)
        if plan.package_id != request.package_id:
            raise ValueError("Plan package mismatch")
    except (ValueError, FileNotFoundError) as error:
        raise HTTPException(422, str(error)) from error
    req = JobRequest(text=package["source"], topic=plan.title, engine="kokoro", voice=request.voice,
                     include_music=False, selected_outputs=["video"], planner_mode="basic",
                     narration_speed=request.narration_speed)
    req._curriculum = {"_external_plan": plan.model_dump()}
    return create_job_endpoint(req)


class ExternalPackageRequest(BaseModel):
    source: str = Field(min_length=20, max_length=60000)
    template_ids: list[str] = Field(min_length=1, max_length=8)
    settings: dict = Field(default_factory=dict)


@app.post("/api/external-planner/package")
def external_package(request: ExternalPackageRequest):
    from aivideo.external_scene_plan import export_package, Settings
    from fastapi.responses import Response
    try:
        identifier, data = export_package(request.source, request.template_ids, Settings.model_validate(request.settings))
    except ValueError as error:
        raise HTTPException(422, str(error)) from error
    return Response(data, media_type="application/zip", headers={
        "Content-Disposition": 'attachment; filename="ai-scene-package.zip"', "X-Package-ID": identifier})


@app.post("/api/external-planner/import")
def external_plan_import(file: UploadFile = File(...)):
    from aivideo.external_scene_plan import import_plan
    try:
        raw = read_upload_limited(file)
        if len(raw) > 2_000_000:
            raise ValueError("Plan exceeds 2 MB")
        return import_plan(json.loads(raw.decode("utf-8-sig")))
    except (ValueError, UnicodeError) as error:
        raise HTTPException(422, str(error)) from error


@app.get("/external-planner/{package_id}/{review_id}/{filename}")
def external_plan_file(package_id: str, review_id: str, filename: str):
    from aivideo.external_scene_plan import _folder
    import re
    if not re.fullmatch(r"[0-9a-f]{32}", review_id) or not re.fullmatch(r"scene-\d{3}\.html|plan\.json", filename):
        raise HTTPException(404, "Preview not found")
    try:
        path = _folder(package_id) / review_id / filename
    except ValueError:
        raise HTTPException(404, "Preview not found")
    if not path.is_file():
        raise HTTPException(404, "Preview not found")
    return FileResponse(path)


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


@app.get("/visual-gallery")
def visual_gallery():
    return FileResponse(os.path.join(BASE, "static", "visual_gallery.html"))


@app.get("/scene-design-gallery")
def scene_design_gallery():
    path = SCENE_DESIGN_GALLERY_DIR / "all_130_design_routes.html"
    if not path.is_file():
        raise HTTPException(404, "The captured 130-lesson scene design gallery is not available.")
    return FileResponse(path, headers={"Cache-Control": "no-cache"})


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return FileResponse(os.path.join(BASE, "static", "favicon.svg"), media_type="image/svg+xml")


@app.get("/design-stage-v28")
def design_stage_v28():
    """Open the editable v28 Studio design surface used by the engine."""
    path = os.path.join(BASE, "aivideo", "design_stage_v28.html")
    if not os.path.isfile(path):
        raise HTTPException(404, "The v28 design stage is unavailable.")
    return FileResponse(path)


@app.get("/lesson-001-design-review")
def lesson_001_design_review():
    path = os.path.join(BASE, "output", "previews", "lesson_001_real_design_settings_review.html")
    if not os.path.isfile(path):
        raise HTTPException(404, "Build the Lesson 1 real-design review first.")
    return FileResponse(path)


@app.get("/")
def index():
    # Keep the Studio form in sync with the current UI so a cached page cannot
    # retain an obsolete, non-functional upload control after an app restart.
    return FileResponse(
        os.path.join(BASE, "static", "index.html"),
        headers={"Cache-Control": "no-store, no-cache, must-revalidate"},
    )
