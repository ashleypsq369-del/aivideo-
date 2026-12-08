"""Batch video generation across learner profiles.

Generates one video per learner profile for a single lesson, or
generates all profiles for all 130 lessons.

Output hierarchy
----------------
    output/batch/<lesson_id>/<profile_name>/lesson.mp4
    output/batch/<lesson_id>/<profile_name>/learner_profile.json
    output/batch/<lesson_id>/<profile_name>/scene_plan_adapted.json
    output/batch/<lesson_id>/generation_report.json

Usage — CLI
-----------
    python -m aivideo.adaptive.batch --lesson samples/lesson.txt \
        --id L001 --profiles visual_beginner auditory_beginner \
        --outdir output/batch --quality draft

    python -m aivideo.adaptive.batch --courses curriculum/manuscripts/ \
        --range 1 10 --all-beginner-profiles --outdir output/batch

Usage — Python
--------------
    from aivideo.adaptive.batch import generate_lesson_all_profiles
    report = generate_lesson_all_profiles(
        text       = lesson_text,
        lesson_id  = "L001",
        outdir     = "output/batch",
        profiles   = ["visual_beginner", "auditory_beginner"],
        quality    = "standard",
    )
"""

from __future__ import annotations

import json
import logging
import os
import threading
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

# Default profile set for batch generation — 3 primary learning styles
# × beginner.  Add more profiles via the --profiles flag.
DEFAULT_PROFILES = [
    "visual_beginner",
    "auditory_beginner",
    "kinesthetic_beginner",
]

ALL_BEGINNER_PROFILES = [
    "visual_beginner",
    "auditory_beginner",
    "kinesthetic_beginner",
    "reading_beginner",
]

ALL_PROFILES = [
    "visual_beginner",    "visual_intermediate",    "visual_advanced",
    "auditory_beginner",  "auditory_intermediate",  "auditory_advanced",
    "kinesthetic_beginner","kinesthetic_intermediate","kinesthetic_advanced",
    "reading_beginner",   "reading_intermediate",   "reading_advanced",
    "visual_kinesthetic_beginner",
]


def generate_lesson_all_profiles(
    text:       str,
    lesson_id:  str    = "L001",
    outdir:     str    = "output/batch",
    profiles:   list   | None = None,
    quality:    str    = "standard",
    engine:     str    = "kokoro",
    voice:      str | None = None,
    fmt:        str    = "deep_dive",
    topic:      str | None = None,
    teacher_id: str | None = None,
    parallel:   bool   = False,
    progress_cb        = None,
) -> dict:
    """Generate one video per profile for a single lesson.

    Parameters
    ----------
    text        : lesson source text
    lesson_id   : e.g. "L001" — used to apply difficulty-band scaffolding
    outdir      : base output directory; profile sub-dirs created inside
    profiles    : list of profile preset names; defaults to DEFAULT_PROFILES
    quality     : draft | standard | cinematic
    engine      : TTS engine
    voice       : TTS voice override
    fmt         : deep_dive | brief | critique | debate
    topic       : optional topic hint
    teacher_id  : optional teacher persona
    parallel    : run profiles concurrently (uses threads)
    progress_cb : optional callable(profile_name, status, message)

    Returns
    -------
    dict  — generation report with per-profile status, paths, durations
    """
    from aivideo.adaptive.profiles import get_profile
    from aivideo.adaptive.difficulty import auto_profile_for_lesson, band_for_lesson
    from aivideo.pipeline import build_video

    profiles = profiles or DEFAULT_PROFILES
    say      = progress_cb or (lambda pname, status, msg: None)
    band     = band_for_lesson(lesson_id)
    report   = {
        "lesson_id":  lesson_id,
        "band":       band.name,
        "assume":     band.assume,
        "started_at": datetime.now(timezone.utc).isoformat(),
        "profiles":   {},
    }

    lesson_outdir = os.path.join(outdir, lesson_id)
    os.makedirs(lesson_outdir, exist_ok=True)

    def _run_one(profile_name: str):
        profile_outdir = os.path.join(lesson_outdir, profile_name)
        os.makedirs(profile_outdir, exist_ok=True)
        result_entry: dict = {"profile": profile_name, "outdir": profile_outdir}

        try:
            say(profile_name, "starting", f"Generating {lesson_id}/{profile_name}")
            profile = get_profile(profile_name)

            # Apply difficulty-band scaffolding: band.scaffold can only
            # tighten the learner's chosen skill level, never loosen it.
            band_scaffold = band.scaffold
            if _skill_rank(band_scaffold) < _skill_rank(profile.skill_level):
                profile = profile.copy(skill_level=band_scaffold)

            result = build_video(
                text            = text,
                outdir          = profile_outdir,
                topic           = topic,
                engine          = engine,
                voice           = voice,
                fmt             = fmt,
                quality         = quality,
                teacher_id      = teacher_id,
                learner_profile = profile,
            )

            result_entry["status"]    = "done"
            result_entry["video"]     = os.path.join(profile_outdir, "lesson.mp4")
            result_entry["duration"]  = (result or {}).get("total_seconds", 0)
            result_entry["qa_score"]  = (result or {}).get("qa", {}).get("overall_score")
            say(profile_name, "done", f"✓ {lesson_id}/{profile_name}")

        except Exception as exc:
            logger.error("Batch %s/%s failed: %s", lesson_id, profile_name, exc)
            result_entry["status"] = "failed"
            result_entry["error"]  = str(exc)
            say(profile_name, "failed", f"✗ {lesson_id}/{profile_name}: {exc}")

        report["profiles"][profile_name] = result_entry

    if parallel and len(profiles) > 1:
        threads = [threading.Thread(target=_run_one, args=(p,)) for p in profiles]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
    else:
        for pname in profiles:
            _run_one(pname)

    report["finished_at"]  = datetime.now(timezone.utc).isoformat()
    report["total_done"]   = sum(1 for v in report["profiles"].values()
                                 if v.get("status") == "done")
    report["total_failed"] = sum(1 for v in report["profiles"].values()
                                 if v.get("status") == "failed")

    report_path = os.path.join(lesson_outdir, "generation_report.json")
    with open(report_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, ensure_ascii=False)

    return report


def generate_curriculum_all_profiles(
    manuscripts_dir: str,
    outdir:          str   = "output/batch",
    lesson_range:    tuple = (1, 130),
    profiles:        list  | None = None,
    quality:         str   = "draft",
    engine:          str   = "kokoro",
    teacher_id:      str   | None = None,
    progress_cb             = None,
) -> list[dict]:
    """Generate every lesson in lesson_range for every profile.

    Reads .docx files named L001.docx … L130.docx from manuscripts_dir.
    Falls back to a plain-text stub when a manuscript is missing.

    Returns list of per-lesson reports.
    """
    import re
    from pathlib import Path

    say     = progress_cb or (lambda lid, pname, status, msg: None)
    reports = []
    start, end = lesson_range

    for n in range(start, end + 1):
        lid  = f"L{n:03d}"
        docx = Path(manuscripts_dir) / f"{lid}.docx"
        txt  = Path(manuscripts_dir) / f"{lid}.txt"

        if docx.exists():
            try:
                from aivideo.manuscript_ingest import parse_manuscript_bytes
                pack = parse_manuscript_bytes(docx.read_bytes())
                text = json.dumps(pack)
                topic = pack.get("title", lid)
            except Exception as exc:
                logger.warning("Could not parse %s: %s", docx, exc)
                text, topic = f"Lesson {n}: placeholder", lid
        elif txt.exists():
            text  = txt.read_text(encoding="utf-8")
            topic = None
        else:
            logger.info("No manuscript for %s — using placeholder", lid)
            text  = f"Lesson {n} of the CodeLaunch curriculum."
            topic = lid

        logger.info("Batch: %s", lid)
        rpt = generate_lesson_all_profiles(
            text       = text,
            lesson_id  = lid,
            outdir     = outdir,
            profiles   = profiles,
            quality    = quality,
            engine     = engine,
            topic      = topic,
            teacher_id = teacher_id,
            progress_cb= lambda pname, status, msg: say(lid, pname, status, msg),
        )
        reports.append(rpt)

    return reports


def _skill_rank(level: str) -> int:
    return {"beginner": 0, "intermediate": 1, "advanced": 2}.get(level, 0)


# ── CLI entry point ────────────────────────────────────────────────────────────

def _cli():
    import argparse, sys

    parser = argparse.ArgumentParser(
        description="Batch generate adaptive lesson videos",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Single lesson, three beginner profiles, draft quality
  python -m aivideo.adaptive.batch \\
      --lesson samples/lesson.txt --id L001 \\
      --profiles visual_beginner auditory_beginner kinesthetic_beginner \\
      --quality draft --outdir output/batch

  # Full 130-lesson curriculum, all beginner profiles
  python -m aivideo.adaptive.batch \\
      --courses curriculum/manuscripts/ --range 1 130 \\
      --all-beginner-profiles --quality draft --outdir output/batch
""",
    )
    parser.add_argument("--lesson",   help="Path to lesson text file")
    parser.add_argument("--id",       default="L001", help="Lesson ID e.g. L001")
    parser.add_argument("--courses",  help="Directory containing lesson .docx files")
    parser.add_argument("--range",    nargs=2, type=int, default=[1, 130],
                        metavar=("START", "END"))
    parser.add_argument("--profiles", nargs="+", default=None,
                        help="Profile preset names")
    parser.add_argument("--all-beginner-profiles", action="store_true")
    parser.add_argument("--all-profiles",          action="store_true")
    parser.add_argument("--quality",  default="draft",
                        choices=["draft", "standard", "cinematic"])
    parser.add_argument("--engine",   default="kokoro")
    parser.add_argument("--teacher",  default=None)
    parser.add_argument("--outdir",   default="output/batch")
    parser.add_argument("--parallel", action="store_true")

    args = parser.parse_args()

    profiles = args.profiles
    if args.all_beginner_profiles:
        profiles = ALL_BEGINNER_PROFILES
    elif args.all_profiles:
        profiles = ALL_PROFILES

    def cb(lesson_id, profile_name, status, msg):
        icon = "✓" if status == "done" else ("✗" if status == "failed" else "·")
        print(f"  {icon} [{lesson_id}] {profile_name}: {msg}")

    if args.lesson:
        with open(args.lesson, encoding="utf-8") as fh:
            text = fh.read()
        rpt = generate_lesson_all_profiles(
            text        = text,
            lesson_id   = args.id,
            outdir      = args.outdir,
            profiles    = profiles,
            quality     = args.quality,
            engine      = args.engine,
            teacher_id  = args.teacher,
            parallel    = args.parallel,
            progress_cb = lambda pname, status, msg: cb(args.id, pname, status, msg),
        )
        print(f"\nDone: {rpt['total_done']} succeeded, "
              f"{rpt['total_failed']} failed")
        print(f"Report: {args.outdir}/{args.id}/generation_report.json")

    elif args.courses:
        reports = generate_curriculum_all_profiles(
            manuscripts_dir = args.courses,
            outdir          = args.outdir,
            lesson_range    = tuple(args.range),
            profiles        = profiles,
            quality         = args.quality,
            engine          = args.engine,
            teacher_id      = args.teacher,
            progress_cb     = cb,
        )
        total_ok  = sum(r["total_done"]   for r in reports)
        total_err = sum(r["total_failed"] for r in reports)
        print(f"\nCurriculum batch done: {total_ok} succeeded, {total_err} failed")

    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    _cli()
