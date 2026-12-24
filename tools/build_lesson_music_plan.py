"""Build a per-lesson, per-scene-role music selection plan.

The plan is generated from the 130 manuscript filenames and the selected
lesson stock manifest. It does not edit manuscripts or audio files.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path


MANUSCRIPT_ROOT = Path(
    r"C:\Users\User\Downloads\boame\Mayoba_CodeLaunch_130_Full_Lesson_Manuscripts_v1.0"
)
MANIFEST = Path("aivideo/assets/music/lesson_stock_manifest.json")
OUT_DIR = Path("output/music_catalog")

ROLE_ORDER = (
    "hook",
    "orientation",
    "explain",
    "worked_example",
    "guided_practice",
    "misconception",
    "knowledge_check",
    "recap",
)

SCENE_ALIASES = {
    "intro": ["hook", "orientation"],
    "illustration": ["explain", "worked_example"],
    "practice": ["guided_practice"],
    "debugging": ["misconception"],
}


def lesson_files() -> list[Path]:
    return sorted(
        path
        for path in MANUSCRIPT_ROOT.rglob("*.docx")
        if "_originals_backup" not in path.parts
        and path.name != "00_Manuscript_Library_Index.docx"
    )


def choose_track(pool: list[str], lesson_number: int, role_index: int) -> str:
    # Stable variation across the 130 lessons without random drift.
    return pool[(lesson_number + role_index * 2) % len(pool)]


def main() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    files = lesson_files()
    if len(files) != 130:
        raise RuntimeError(f"Expected 130 lesson manuscripts, found {len(files)}")

    tracks = manifest["tracks"]
    rows = []
    for path in files:
        match = re.search(r"L(\d{3})", path.stem)
        if not match:
            raise RuntimeError(f"No lesson number in {path}")
        number = int(match.group(1))
        scene_music = {}
        for role_index, role in enumerate(ROLE_ORDER):
            if role in manifest.get("silent_roles", []):
                scene_music[role] = {"track": None, "reason": "quiet thinking space"}
                continue
            pool = manifest["roles"].get(role, manifest["roles"]["default"])
            key = choose_track(pool, number, role_index)
            scene_music[role] = {
                "track": key,
                "title": tracks[key]["title"],
                "artist": tracks[key]["artist"],
                "file": tracks[key]["file"],
            }
        rows.append(
            {
                "lesson": f"L{number:03d}",
                "title": path.stem,
                "course": path.parent.name,
                "source": str(path),
                "scene_music": scene_music,
            }
        )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "version": 1,
        "lesson_count": len(rows),
        "scene_roles": ROLE_ORDER,
        "scene_aliases": SCENE_ALIASES,
        "silent_roles": manifest.get("silent_roles", []),
        "selection_policy": "Stable role-aware rotation across the six selected instrumental tracks.",
        "lessons": rows,
    }
    (OUT_DIR / "lesson_music_plan.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    audio_rows = []
    for key, track in tracks.items():
        audio_rows.append(
            f"<article><h3>{html.escape(track['title'])}</h3>"
            f"<p>{html.escape(track['artist'])} · {html.escape(track['use'])}</p>"
            f"<audio controls preload=\"none\" src=\"../../aivideo/assets/music/{html.escape(track['file'])}\"></audio></article>"
        )

    role_rows = []
    for row in rows:
        for role, selection in row["scene_music"].items():
            selected = selection.get("title") or "Silent"
            role_rows.append(
                f"<tr><td>{html.escape(row['lesson'])}</td>"
                f"<td>{html.escape(row['course'])}</td>"
                f"<td>{html.escape(role)}</td>"
                f"<td>{html.escape(selected)}</td>"
                f"<td>{html.escape(selection.get('artist', ''))}</td></tr>"
            )
    page = """<!doctype html>
<html lang="en"><meta charset="utf-8"><title>CodeLaunch lesson music plan</title>
<style>body{font:14px system-ui;max-width:1200px;margin:28px auto;padding:0 18px;color:#172033;background:#f5f7fb}table{width:100%;border-collapse:collapse;background:#fff}th,td{padding:8px;border:1px solid #dbe2ee;text-align:left}th{position:sticky;top:0;background:#eaf0f8}h1{margin-bottom:4px}.note{background:#fff;border:1px solid #dbe2ee;border-radius:10px;padding:14px;margin:14px 0}</style>
<h1>CodeLaunch lesson music plan</h1>
<div class="note">130 lessons mapped by scene role. Knowledge checks and recall scenes are intentionally silent. The plan uses only the six selected instrumental tracks.</div>
<section><h2>Listen to the selected tracks</h2>
""" + "\n".join(audio_rows) + """
</section>
<table><thead><tr><th>Lesson</th><th>Course</th><th>Scene role</th><th>Track</th><th>Artist</th></tr></thead><tbody>
""" + "\n".join(role_rows) + """
</tbody></table></html>
"""
    (OUT_DIR / "lesson_music_plan.html").write_text(page, encoding="utf-8")
    print(f"Mapped {len(rows)} lessons across {len(ROLE_ORDER)} scene roles")


if __name__ == "__main__":
    main()
