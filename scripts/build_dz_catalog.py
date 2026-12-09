"""Build visual_library/catalog_dz.json from the DZ_REGISTRY.

Run once after any change to dz_designs.py to update the catalog
so the visual director can auto-select DZ designs by subject.
"""
import json, sys, os
sys.path.insert(0, ".")

from aivideo.dz_designs import DZ_REGISTRY

catalog = []
for did, info in DZ_REGISTRY.items():
    if not info.get("subjects"):
        continue
    catalog.append({
        "id":       did,
        "filename": f"{did}.dz",          # virtual filename — engine uses dz_design key
        "subjects": info["subjects"],
        "lessons":  info.get("lessons", []),
        "name":     info["name"],
        "type":     "dz_design",
        "credit":   "Mayoba CodeLaunch",
        "license":  "CC-BY-4.0",
    })

os.makedirs("visual_library", exist_ok=True)
out = "visual_library/catalog_dz.json"
with open(out, "w", encoding="utf-8") as f:
    json.dump(catalog, f, indent=2, ensure_ascii=False)

print(f"Wrote {len(catalog)} entries to {out}")
for e in catalog[:5]:
    print(f"  {e['id']}: {e['name']} — subjects: {e['subjects'][:3]}")
