"""Collect every boilerplate concept with its full lesson context."""
import json
from aivideo.manuscript_ingest import load_library

ROOT = r"C:\Users\User\Downloads\boame\Mayoba_CodeLaunch_130_Full_Lesson_Manuscripts_v1.0"
library = load_library(ROOT)

BOILERPLATE = (
    "is treated as a practical design or implementation concept",
    "This concept concerns",
)

output = {}
for lid, pack in sorted(library.items()):
    ts = pack.get("teaching_script", {})
    bad = []
    for c in ts.get("part_b_concepts", []):
        defn = c.get("definition", "")
        if any(phrase in defn for phrase in BOILERPLATE):
            bad.append({
                "name": c["name"],
                "current_definition": defn,
                "instructor_prompt": c.get("instructor_prompt", ""),
            })
    if bad:
        output[lid] = {
            "title": pack.get("title", ""),
            "deliverable": pack.get("deliverable", ""),
            "lesson_purpose": pack.get("lesson_purpose", "")[:300],
            "demo_language": ts.get("part_c_demo", {}).get("language", ""),
            "demo_code": ts.get("part_c_demo", {}).get("code", ""),
            "all_concepts": [c["name"] for c in ts.get("part_b_concepts", [])],
            "bad_concepts": bad,
            "part_d_guided": ts.get("part_d_guided", []),
            "part_e_scenario": ts.get("part_e_debug", {}).get("scenario", "")[:200],
        }

with open("bad_concepts.json", "w", encoding="utf-8") as f:
    json.dump(output, f, indent=2, ensure_ascii=False)

print(f"Lessons with boilerplate: {len(output)}")
total_bad = sum(len(v['bad_concepts']) for v in output.values())
print(f"Total bad concept definitions: {total_bad}")
print("Written to bad_concepts.json")
