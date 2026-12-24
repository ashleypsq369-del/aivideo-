"""Persistent job store using SQLite (upgrade path to Postgres via SQLAlchemy).

Every generated video is stored here so the system can analyse past jobs,
learn from them, and avoid repeating poor choices.

Schema
------
jobs
  id            TEXT PRIMARY KEY    -- 10-char hex uuid
  state         TEXT                -- running | done | error
  status        TEXT                -- human-readable progress message
  format        TEXT                -- deep_dive | brief | critique | debate
  length        TEXT                -- short | default | long
  style         TEXT                -- auto | classic | whiteboard | kawaii
  quality       TEXT                -- draft | standard | cinematic
  engine        TEXT                -- tts engine used
  topic         TEXT                -- lesson topic
  source_hash   TEXT                -- sha256 of source text (for dedup / cache)
  created_at    TEXT                -- ISO-8601
  updated_at    TEXT                -- ISO-8601
  result_json   TEXT                -- full pipeline result as JSON
  traceback     TEXT                -- last error traceback if state=error
  request_json  TEXT                -- source and settings needed for retry

video_index
  job_id        TEXT FK jobs.id
  video_path    TEXT                -- absolute path to lesson.mp4
  total_seconds REAL
  scene_count   INTEGER
  quality_score REAL                -- from qa_report if available
  created_at    TEXT
"""
import json
import os
import sqlite3
import threading
from datetime import datetime, timezone
from typing import Optional

_LOCK = threading.Lock()
_DB_PATH: Optional[str] = None
DB_SCHEMA_VERSION = 2
JOB_REQUEST_CONTRACT_VERSION = 2
DESIGN_CONTRACT_VERSION = 1


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_db_path() -> str:
    global _DB_PATH
    if _DB_PATH is None:
        _DB_PATH = os.environ.get(
            "DB_PATH",
            os.path.join(os.path.dirname(os.path.dirname(__file__)), "output", "jobs.db")
        )
    return _DB_PATH


def _conn() -> sqlite3.Connection:
    db = get_db_path()
    os.makedirs(os.path.dirname(db), exist_ok=True)
    c = sqlite3.connect(db, timeout=10)
    c.row_factory = sqlite3.Row
    return c


def init_db() -> None:
    """Create tables if they do not exist. Safe to call on every startup."""
    with _LOCK, _conn() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS jobs (
            id          TEXT PRIMARY KEY,
            state       TEXT NOT NULL DEFAULT 'running',
            status      TEXT NOT NULL DEFAULT '',
            format      TEXT NOT NULL DEFAULT 'deep_dive',
            length      TEXT NOT NULL DEFAULT 'default',
            style       TEXT NOT NULL DEFAULT 'auto',
            quality     TEXT NOT NULL DEFAULT 'standard',
            engine      TEXT NOT NULL DEFAULT 'kokoro',
            topic       TEXT,
            folder_name TEXT,
            job_request_version INTEGER NOT NULL DEFAULT 1,
            design_contract_version INTEGER NOT NULL DEFAULT 1,
            pipeline_version TEXT NOT NULL DEFAULT '0.1.0',
            source_hash TEXT,
            created_at  TEXT NOT NULL,
            updated_at  TEXT NOT NULL,
            result_json TEXT,
            traceback   TEXT,
            request_json TEXT
        );

        CREATE TABLE IF NOT EXISTS video_index (
            job_id        TEXT NOT NULL REFERENCES jobs(id),
            video_path    TEXT NOT NULL,
            total_seconds REAL,
            scene_count   INTEGER,
            quality_score REAL,
            created_at    TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS job_stages (
            job_id TEXT NOT NULL REFERENCES jobs(id),
            stage TEXT NOT NULL,
            status TEXT NOT NULL,
            reason TEXT NOT NULL,
            PRIMARY KEY (job_id, stage)
        );

        CREATE INDEX IF NOT EXISTS idx_jobs_state ON jobs(state);
        CREATE INDEX IF NOT EXISTS idx_jobs_created ON jobs(created_at);
        CREATE INDEX IF NOT EXISTS idx_video_job ON video_index(job_id);
        """)
        columns = {row[1] for row in c.execute("PRAGMA table_info(jobs)")}
        if "folder_name" not in columns:
            c.execute("ALTER TABLE jobs ADD COLUMN folder_name TEXT")
        if "request_json" not in columns:
            c.execute("ALTER TABLE jobs ADD COLUMN request_json TEXT")
        if "job_request_version" not in columns:
            c.execute("ALTER TABLE jobs ADD COLUMN job_request_version INTEGER NOT NULL DEFAULT 1")
        if "design_contract_version" not in columns:
            c.execute("ALTER TABLE jobs ADD COLUMN design_contract_version INTEGER NOT NULL DEFAULT 1")
        if "pipeline_version" not in columns:
            c.execute("ALTER TABLE jobs ADD COLUMN pipeline_version TEXT NOT NULL DEFAULT '0.1.0'")
        c.execute("CREATE TABLE IF NOT EXISTS schema_migrations (version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL)")
        applied = {row[0] for row in c.execute("SELECT version FROM schema_migrations")}
        for version in range(1, DB_SCHEMA_VERSION + 1):
            if version not in applied:
                c.execute("INSERT INTO schema_migrations(version, applied_at) VALUES (?, ?)", (version, _now()))


def create_job(job_id: str, **kwargs) -> None:
    """Insert a new job row."""
    now = _now()
    with _LOCK, _conn() as c:
        c.execute(
            """INSERT OR IGNORE INTO jobs
               (id, state, status, format, length, style, quality, engine,
                topic, folder_name, source_hash, request_json, job_request_version,
                design_contract_version, pipeline_version, created_at, updated_at)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                job_id,
                kwargs.get("state", "running"),
                kwargs.get("status", "Starting..."),
                kwargs.get("format", "deep_dive"),
                kwargs.get("length", "default"),
                kwargs.get("style",   "auto"),
                kwargs.get("quality", "standard"),
                kwargs.get("engine",  "kokoro"),
                kwargs.get("topic"),
                kwargs.get("folder_name"),
                kwargs.get("source_hash"),
                json.dumps(kwargs.get("request_json"), ensure_ascii=False, default=str) if kwargs.get("request_json") is not None else None,
                int(kwargs.get("job_request_version", JOB_REQUEST_CONTRACT_VERSION)),
                int(kwargs.get("design_contract_version", DESIGN_CONTRACT_VERSION)),
                str(kwargs.get("pipeline_version", "0.1.0")),
                now, now,
            )
        )


def update_job(job_id: str, **kwargs) -> None:
    """Update any subset of job columns."""
    if not kwargs:
        return
    now = _now()
    # serialise result_json if passed as dict
    if "result_json" in kwargs and isinstance(kwargs["result_json"], dict):
        kwargs["result_json"] = json.dumps(kwargs["result_json"])
    kwargs["updated_at"] = now
    cols = ", ".join(f"{k} = ?" for k in kwargs)
    vals = list(kwargs.values()) + [job_id]
    with _LOCK, _conn() as c:
        c.execute(f"UPDATE jobs SET {cols} WHERE id = ?", vals)


def get_job(job_id: str) -> Optional[dict]:
    """Return job as a dict, or None if not found."""
    with _LOCK, _conn() as c:
        row = c.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    if row is None:
        return None
    d = dict(row)
    if d.get("result_json"):
        try:
            d.update(json.loads(d["result_json"]))
        except Exception:
            pass
    return d


def active_render_jobs(worker_started: str) -> list:
    with _LOCK, _conn() as connection:
        rows = connection.execute("""
            SELECT id, topic, CASE WHEN updated_at < ? AND state IN ('queued','running','paused','pausing','stopping') THEN 'interrupted' ELSE state END AS state,
                   status, created_at, updated_at, request_json, result_json FROM jobs WHERE state IN ('queued','running','paused','pausing','stopping','interrupted','cancelled','error')
            ORDER BY created_at DESC, rowid DESC LIMIT 50
        """, (worker_started,)).fetchall()
    result = []
    for row in rows:
        item = dict(row)
        try:
            item["has_request"] = bool(json.loads(item.pop("request_json") or "null"))
            payload = json.loads(item.pop("result_json") or "{}")
            item["completed_scenes"] = len(payload.get("render_preview", {}).get("scenes", []))
        except (ValueError, TypeError, AttributeError):
            item["has_request"] = False
            item["completed_scenes"] = 0
        result.append(item)
    return result


def list_jobs(limit: int = 50, offset: int = 0) -> list:
    """List recent jobs, newest first."""
    with _LOCK, _conn() as c:
        rows = c.execute(
            "SELECT * FROM jobs ORDER BY created_at DESC LIMIT ? OFFSET ?",
            (limit, offset)
        ).fetchall()
    out = []
    for row in rows:
        d = dict(row)
        if d.get("result_json"):
            try:
                d.update(json.loads(d["result_json"]))
            except Exception:
                pass
        out.append(d)
    return out


def index_video(job_id: str, video_path: str,
                total_seconds: float = 0, scene_count: int = 0,
                quality_score: float = None) -> None:
    """Record a completed video in the video_index for analysis."""
    with _LOCK, _conn() as c:
        c.execute(
            """INSERT INTO video_index
               (job_id, video_path, total_seconds, scene_count, quality_score, created_at)
               VALUES (?,?,?,?,?,?)""",
            (job_id, video_path, total_seconds, scene_count, quality_score, _now())
        )


def video_history(limit: int = 20) -> list:
    """Return recent completed videos with their metadata for analysis/learning."""
    with _LOCK, _conn() as c:
        rows = c.execute(
            """SELECT v.*, COALESCE(NULLIF(j.topic, ''),
                       CASE WHEN json_valid(j.result_json)
                            THEN NULLIF(json_extract(j.result_json, '$.plan.topic'), '') END) AS topic,
                       j.format, j.style, j.quality, j.engine,
                      CASE WHEN j.source_hash = 'cl01-responsive'
                           THEN j.source_hash END AS lesson
               FROM video_index v JOIN jobs j ON v.job_id = j.id
               ORDER BY v.created_at DESC LIMIT ?""",
            (limit,)
        ).fetchall()
    return [dict(r) for r in rows]


def record_job_stage(job_id: str, stage: str, status: str, reason: str = ""):
    with _LOCK, _conn() as connection:
        connection.execute(
            """INSERT INTO job_stages VALUES (?, ?, ?, ?)
               ON CONFLICT(job_id, stage) DO UPDATE
               SET status = excluded.status, reason = excluded.reason""",
            (job_id, stage, status, reason),
        )


def get_job_stages(job_id: str):
    with _LOCK, _conn() as connection:
        return [dict(row) for row in connection.execute(
            "SELECT stage, status, reason FROM job_stages WHERE job_id = ? ORDER BY rowid",
            (job_id,),
        )]


def clear_job_stages(job_id: str) -> None:
    with _LOCK, _conn() as connection:
        connection.execute("DELETE FROM job_stages WHERE job_id = ?", (job_id,))

def delete_job_records(job_id):
    with _LOCK, _conn() as c:
        for table in ("video_index", "job_stages", "jobs"):
            column = "id" if table == "jobs" else "job_id"
            c.execute(f"DELETE FROM {table} WHERE {column} = ?", (job_id,))
