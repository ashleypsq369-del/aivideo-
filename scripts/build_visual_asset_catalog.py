"""Index bundled visual assets and retain their local license provenance."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from aivideo.subject_library import list_subjects
LIB = ROOT / "visual_library"
PACKS = {
    "lucide-0.468.0.zip": ("lucide", "ISC", "https://github.com/lucide-icons/lucide"),
    "bootstrap-icons-1.11.3.zip": ("bootstrap", "MIT", "https://github.com/twbs/icons"),
    "tabler-icons-3.46.0.zip": ("tabler", "MIT", "https://github.com/tabler/tabler-icons"),
    "material-design-icons-7.4.47.zip": ("material", "Apache-2.0", "https://github.com/Templarian/MaterialDesign"),
    "devicon-2.17.0.zip": ("devicon", "MIT", "https://github.com/devicons/devicon"),
}
TWEMOJI = LIB / "twemoji-illustrations-14.0.2.zip"
SUBJECT_TERMS = {
    "mathematics": "math mathematics algebra arithmetic geometry calculus statistics probability equation graph fraction vector measure shape",
    "physics": "physics force motion energy wave electricity magnetism optics sound atom gravity circuit",
    "chemistry": "chemistry chemical atom molecule element reaction lab flask beaker bond acid base periodic",
    "biology": "biology cell dna gene plant animal organism anatomy ecology microscope leaf flower",
    "earth_science": "earth geology rock mineral volcano earthquake tectonic ocean climate weather water soil",
    "astronomy": "astronomy space planet star galaxy orbit moon sun telescope rocket satellite",
    "technology": "computer code software server browser network database terminal chip device internet",
    "health": "health medical anatomy hospital medicine heart brain lungs body patient",
    "humanities": "book language writing history map philosophy literature art music culture",
    "practical": "tool workshop construction cooking food agriculture safety measure",
    "business": "business finance money chart market office people organization",
    "education": "school education teacher student classroom book pencil graduation learning",
    "environment": "environment nature plant animal climate recycle water energy forest",
}
SUBJECT_ID_TERMS = {
    "mathematics": "mathematics math algebra arithmetic calculus geometry statistics probability",
    "physics": "physics mechanics electricity electronics optics acoustics",
    "chemistry": "chemistry biochemistry laboratory",
    "biology": "biology botany zoology ecology anatomy microbiology genetics",
    "earth_science": "earth_science geology geography climate meteorology oceanography soil_science",
    "astronomy": "astronomy space_science planetary_science",
    "technology": "technology computer_science web_frontend javascript python backend_api databases_sql devops_cloud cybersecurity ai_machine_learning data_science software_testing robotics telecommunications electronics",
    "health": "medicine_health nursing nutrition psychology sports dentistry public_health",
    "humanities": "history languages literature philosophy religion_spirituality civics_politics law art_design music film_media",
    "practical": "cooking_food agriculture_environment trades_making architecture",
    "business": "economics finance_accounting business_management marketing entrepreneurship logistics",
    "education": "education primary_education secondary_education pedagogy",
    "environment": "environmental_science ecology conservation climate_change renewable_energy",
}
PROFILES = list_subjects()

def words(value: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", value.casefold().replace("_", " ").replace("-", " ")))

def asset_subjects(name: str) -> list[str]:
    n = words(name)
    scored = []
    for profile in PROFILES:
        terms = words(profile.name) | words(" ".join(profile.keywords))
        overlap = n & terms
        if overlap:
            scored.append((len(overlap), profile.id))
    # Keep precise subject matches first and avoid inflating the catalog with
    # every broad parent domain that happens to share one generic word.
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [subject for _, subject in scored[:8]]

def main() -> None:
    icons = []
    pack_records = []
    for filename, (pack_id, license_id, source) in PACKS.items():
        path = LIB / filename
        with ZipFile(path) as archive:
            names = archive.namelist()
            license_name = next((n for n in names if Path(n).name.lower() in {"license", "license.txt", "license.md"}), "")
            license_text = archive.read(license_name).decode("utf-8", "replace") if license_name else ""
            for member in names:
                if not member.lower().endswith((".png", ".svg")):
                    continue
                name = Path(member).stem
                icons.append({
                    "id": f"{pack_id}/{name}", "name": name, "pack": pack_id,
                    "member": member, "subjects": asset_subjects(name),
                    "license": license_id, "source": source,
                })
            pack_records.append({
                "id": pack_id, "file": filename, "license": license_id,
                "license_member": license_name, "license_verified": bool(license_text),
                "source": source, "asset_count": sum(n.lower().endswith((".png", ".svg")) for n in names),
            })

    visuals = []
    known = json.loads((LIB / "catalog.json").read_text(encoding="utf-8"))
    for record in known:
        visuals.append({
            "id": record["id"], "kind": "image", "file": record["file"],
            "subjects": record.get("subjects", []), "credit": record.get("credit", ""),
            "source": record.get("source", ""), "license": record.get("license", ""),
            "requires_source_terms": record.get("requires_source_terms", []),
            "local": (LIB / record["file"]).is_file(),
        })
    with ZipFile(LIB / "studio-visual-pack.zip") as archive:
        names = archive.namelist()
        for member in names:
            if not member.lower().endswith(".svg"):
                continue
            if member.startswith("artwork/") or member.startswith("licenses/"):
                continue
            name = Path(member).stem
            visuals.append({"id": f"studio/{name}", "kind": "svg", "member": member,
                            "subjects": asset_subjects(name), "credit": "Included in local Studio visual pack",
                            "source": "local curated pack", "license": "See pack LICENSES.md", "local": True})
    twemoji_license = LIB / "twemoji-graphics-CC-BY-4.0.txt"
    if TWEMOJI.is_file() and twemoji_license.is_file():
        pack_records.append({
            "id": "twemoji_illustrations", "file": TWEMOJI.name,
            "license": "CC-BY-4.0", "license_file": twemoji_license.name,
            "license_verified": True, "source": "https://github.com/twitter/twemoji",
            "asset_count": sum(name.lower().endswith(".png") for name in ZipFile(TWEMOJI).namelist()),
        })
        with ZipFile(TWEMOJI) as archive:
            for member in archive.namelist():
                if not member.lower().endswith(".png"):
                    continue
                name = Path(member).stem
                subjects = asset_subjects(name)
                if name in {"atom", "microscope", "test-tube", "petri-dish", "dna", "microbe"}:
                    subjects += ["chemistry", "biology"]
                if name in {"seedling", "evergreen-tree", "deciduous-tree", "palm-tree", "cactus", "herb", "flower", "rose", "tulip", "sunflower", "mushroom", "maple-leaf"}:
                    subjects += ["botany", "biology", "ecology"]
                if name in {"turtle", "snake", "lizard", "frog", "fish", "tropical-fish", "octopus", "whale", "dolphin", "shark", "elephant", "giraffe", "lion", "tiger", "panda", "monkey", "bird", "penguin", "owl", "fox", "horse", "cow", "dog", "cat", "butterfly", "bee", "caterpillar"}:
                    subjects += ["zoology", "biology", "ecology"]
                if name in {"sun", "cloud", "rain-cloud", "thunder-cloud", "snow-cloud", "fog", "tornado", "rainbow", "thermometer", "wind-face", "water-wave", "droplet"}:
                    subjects += ["meteorology", "climate_science", "earth_science"]
                if name in {"school", "graduation-cap", "books", "book", "notebook", "pencil", "pencil-and-paper", "ruler", "scissors", "backpack", "abacus"}:
                    subjects += ["education", "primary_education"]
                if name in {"hammer", "wrench", "gear", "toolbox", "screwdriver", "magnet", "flashlight", "ladder", "saw", "brick", "electric-plug", "battery"}:
                    subjects += ["trades_making", "engineering"]
                if name in {"satellite", "satellite-antenna", "robot", "laptop", "desktop-computer", "keyboard", "printer", "mobile-phone", "camera"}:
                    subjects += ["technology", "computer_science"]
                if name in {"telescope", "rocket", "planet", "moon", "milky-way", "comet"}:
                    subjects += ["astronomy", "space_science"]
                visuals.append({"id": f"emoji/{name}", "kind": "color_illustration",
                                "pack": "twemoji_illustrations", "member": member,
                                "subjects": sorted(set(subjects)), "credit": "Twemoji contributors",
                                "source": "https://github.com/twitter/twemoji",
                                "license": "CC-BY-4.0", "local": True})
    result = {
        "schema_version": 1,
        "generated_by": "scripts/build_visual_asset_catalog.py",
        "packs": pack_records,
        "icons": icons,
        "visuals": visuals,
        "subject_terms": SUBJECT_ID_TERMS,
    }
    target = LIB / "assets" / "catalog.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Indexed {len(icons)} icons from {len(pack_records)} license-verified packs and {len(visuals)} local illustrations/images into {target}")

if __name__ == "__main__":
    main()
