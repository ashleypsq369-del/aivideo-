"""Generate listenable previews of the synthesized lesson music."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from aivideo.music import MusicSpec, _write_wav, build_music_track


OUT = Path("output/music_previews")
AUDIO = OUT / "audio"
OUT.mkdir(parents=True, exist_ok=True)
AUDIO.mkdir(parents=True, exist_ok=True)

SCENES = [
    ("hook", "How the Web Works, VS Code, Files & Terminal"),
    ("explain", "browser/server mental model"),
    ("explain", "VS Code interface"),
    ("explain", "folders and files"),
    ("explain", "pwd and ls"),
    ("worked_example", "Instructor demonstration: overview"),
    ("worked_example", "Command: mkdir codelaunch-site"),
    ("worked_example", "Command: cd codelaunch-site"),
    ("worked_example", "Command: touch index.html style.css script.js"),
    ("worked_example", "Command: pwd"),
    ("worked_example", "Command: ls"),
    ("guided_practice", "Step 1: Open the starter project"),
    ("guided_practice", "Step 2: Implement a smaller parallel change"),
    ("guided_practice", "Step 3: Run or render the project"),
    ("guided_practice", "Step 4: Extend the change"),
    ("guided_practice", "Step 5: Explain the completed change"),
    ("misconception", "Debugging: show the failure"),
    ("misconception", "Debugging: inspect evidence"),
    ("misconception", "Debugging: fix and verify"),
    ("knowledge_check", "Part F: Check for understanding"),
    ("recap", "Independent task: attempt before solution"),
]

ROLE_LABELS = {
    "hook": "Full warm pad",
    "explain": "Sparse explanation pad",
    "worked_example": "Medium worked-example pad",
    "guided_practice": "Light practice pad",
    "misconception": "Medium debugging pad",
    "knowledge_check": "Silence",
    "recap": "Medium-low recap pad",
}


def safe_name(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")[:70]


def convert_to_mp3(wav: Path, mp3: Path) -> None:
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav),
         "-codec:a", "libmp3lame", "-b:a", "64k", str(mp3)],
        check=True,
    )


def write_preview(name: str, roles: list[str], durations: list[float],
                  teacher: str = "guide") -> str:
    spec = MusicSpec(
        teacher_id=teacher,
        learner_style="auditory",
        scene_roles=roles,
        scene_durations=durations,
    )
    wav = AUDIO / f"{name}.wav"
    mp3 = AUDIO / f"{name}.mp3"
    _write_wav(build_music_track(spec), str(wav))
    convert_to_mp3(wav, mp3)
    wav.unlink()
    return str(mp3.relative_to(OUT)).replace("\\", "/")


def main() -> None:
    roles = [role for role, _ in SCENES]
    durations = [2.4] * len(roles)
    manifest = {
        "default": {
            "teacher": "guide",
            "learner_style": "auditory",
            "description": "L001, one short section per scene; each section is 2.4 seconds for listening.",
            "file": write_preview("l001-all-scenes-guide-auditory", roles, durations),
        },
        "scenes": [],
        "teacher_variants": [],
    }

    for index, (role, title) in enumerate(SCENES, 1):
        filename = write_preview(
            f"scene-{index:02d}-{safe_name(role)}", [role], [2.4]
        )
        manifest["scenes"].append({
            "scene": index,
            "role": role,
            "title": title,
            "music": ROLE_LABELS[role],
            "file": filename,
        })

    variant_roles = ["hook", "explain", "worked_example", "guided_practice",
                     "misconception", "recap"]
    for teacher in ("guide", "mapper", "challenger", "coach", "storyteller"):
        filename = write_preview(
            f"teacher-{teacher}", variant_roles, [2.8] * len(variant_roles), teacher
        )
        manifest["teacher_variants"].append({
            "teacher": teacher,
            "file": filename,
            "sections": variant_roles,
        })

    (OUT / "manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    rows = []
    for item in manifest["scenes"]:
        rows.append(
            f'<article><h3>Scene {item["scene"]}: {item["title"]}</h3>'
            f'<p>{item["music"]}</p><audio controls preload="none" '
            f'src="{item["file"]}"></audio></article>'
        )
    teacher_rows = []
    for item in manifest["teacher_variants"]:
        teacher_rows.append(
            f'<article><h3>{item["teacher"].title()}</h3>'
            f'<p>Hook → explain → worked example → practice → debugging → recap</p>'
            f'<audio controls preload="none" src="{item["file"]}"></audio></article>'
        )
    html = """<!doctype html>
<html lang="en"><meta charset="utf-8"><title>Lesson music previews</title>
<style>body{font:16px system-ui;max-width:980px;margin:32px auto;padding:0 18px;background:#f5f7fb;color:#172033}
h1{margin-bottom:6px}p{color:#526078}section{background:#fff;border:1px solid #dbe2ee;border-radius:12px;padding:18px;margin:18px 0}
article{border-top:1px solid #e7ebf2;padding:12px 0}article:first-child{border-top:0}
audio{width:min(620px,100%)}h3{margin:0 0 4px}</style>
<h1>Lesson music previews</h1><p>These are synthesized previews of the current renderer. The production lesson uses the same sounds with real scene durations.</p>
<section><h2>L001 continuous scene timeline</h2>
<audio controls preload="metadata" src="audio/l001-all-scenes-guide-auditory.mp3"></audio>
<p>Each scene is shortened to 2.4 seconds for this preview.</p></section>
<section><h2>Every L001 scene section</h2>
__SCENES__
</section><section><h2>Teacher variants</h2>__TEACHERS__</section>
</html>""".replace("__SCENES__", "\n".join(rows)).replace("__TEACHERS__", "\n".join(teacher_rows))
    (OUT / "index.html").write_text(html, encoding="utf-8")
    print(f"Generated {len(manifest['scenes']) + len(manifest['teacher_variants']) + 1} MP3 previews in {OUT}")


if __name__ == "__main__":
    main()
