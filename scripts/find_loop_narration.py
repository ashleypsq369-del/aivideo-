"""Find where 'initialise once' loop narration comes from."""
import sys
sys.path.insert(0, ".")
from aivideo.dz_designs import DZ_REGISTRY

print("DZ beats containing 'initialise' or 'init once':")
for did, info in DZ_REGISTRY.items():
    for beat in info.get("beats", []):
        say = beat.get("say", "")
        if "initialise" in say.lower() or "init" in say.lower():
            print(f"  {did} ({info['name']}) beat {beat['i']}: {say[:80]}")

print()

# Check the _build_demo_scenes — where does the 'Instructor demo' scene narration come from?
import json
pack = json.load(open("output/jobs/703b67ec55/lesson_pack.json"))
ts = pack.get("teaching_script", {})
demo = ts.get("part_c_demo", {})
print("part_c_demo code:", str(demo.get("code",""))[:200])
print("part_c_demo context:", [str(c)[:80] for c in demo.get("context",[])])

# Now build concept scenes and show what narrations they get
from aivideo.manuscript_scene_builder import _build_concept_scenes, _build_demo_scenes
concept_scenes = _build_concept_scenes(pack)
print("\n=== Concept scenes narrations ===")
for s in concept_scenes:
    print(f"  {s.title!r}: {s.narration[:80]!r}")

demo_scenes = _build_demo_scenes(pack)
print("\n=== Demo scenes narrations ===")
for s in demo_scenes:
    print(f"  {s.title!r}: {s.narration[:80]!r}")
