"""Show what concepts the manuscript pipeline found for the recent job."""
import json, sys, os
sys.path.insert(0, ".")

job = sys.argv[1] if len(sys.argv) > 1 else "output/jobs/703b67ec55"

# Check if there's a manuscript pack stored
qa = json.load(open(f"{job}/07_qa_report.json"))
plan = json.load(open(f"{job}/scene_plan.json"))

# Look for the manuscript pack in the job metadata
for fname in ["lesson_spec.json", "scene_plan.json"]:
    p = os.path.join(job, fname)
    if os.path.exists(p):
        data = json.load(open(p))
        pack = data.get("manuscript_pack") or data.get("_manuscript_pack")
        if pack:
            ts = pack.get("teaching_script", {})
            concepts = ts.get("part_b_concepts", [])
            print(f"Found {len(concepts)} concepts in {fname}:")
            for c in concepts:
                name = c.get("name", "?")
                defn = (c.get("definition") or "")[:100]
                print(f"  - {name}: {defn!r}")
            break
else:
    print("No manuscript pack found in job files")
    print("Scenes in plan:")
    for i, s in enumerate(plan.get("scenes", [])[:8]):
        print(f"  {i+1}. [{s.get('teaching_role')}] {s.get('title')}")
