import json
from pathlib import Path

from aivideo.desktop_lesson import desktop_steps
from aivideo.desktop_stage import pack_lesson
from aivideo.manuscript_scene_builder import build_full_scene_plan
from aivideo.storyboard_export import align_scene_narration

pack_path = Path("output/jobs/152c7a57bd/lesson_pack.json")
pack = json.loads(pack_path.read_text(encoding="utf-8-sig"))
plan = build_full_scene_plan(pack)
align_scene_narration(plan)
selected = [
    scene for scene in plan.scenes
    if scene.teaching_role in {"guided_practice", "misconception"}
]
beats = []
for scene in selected:
    packed = pack_lesson(scene, desktop_steps(scene), with_intro=False)
    beats.extend(packed.get("scenes", []))

out = {
    "k": "PREVIEW · GUIDED AND DEBUG",
    "title": "Guided practice and debugging preview",
    "scenes": beats,
}
Path("output/preview_guided_debug_lesson.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(json.dumps({"scenes": len(beats), "titles": [s.title for s in selected]}, ensure_ascii=False))
