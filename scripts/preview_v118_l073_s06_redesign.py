from __future__ import annotations

import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from aivideo.design_template_library import list_templates, render_template_document
from aivideo.template_editing import EditPlan, Binding, ComponentEdit, Cue, apply_edit_plan, inspect_template


OUT = Path("output/previews/v118_l073_s06_redesign")
OUT.mkdir(parents=True, exist_ok=True)
template = next(row for row in list_templates() if row["id"] == "v68:L073-S06")

# Fictional demo content: an invented museum app and invented users.
narration = (
    "Imagine a small museum app with two roles. Visitors can view artifacts, while curators can view and archive them. "
    "The app checks each requested action against a permission list. Maya is a visitor, so her archive request is refused. "
    "Leo is a curator, so the same request is allowed. This makes the rule clear: grant actions through permissions, "
    "and check the requested action instead of trusting a role name alone. A permission is one allowed action, like artifact archiving."
)
texts = [
    "museum.py", "– ☐ ✕", "py", "museum.py", "1", "ROLES = {", "2", '"visitor"', ": {", '"artifact:view"', "},", "3", '"curator"', ": {", '"artifact:view"', ",", "4", '"artifact:archive"', "}}", "5", "def", "can(role, perm):", "6", "return", "perm", "in", "ROLES[role]", "Terminal", "– ☐ ✕", "Museum Access", "– ☐ ✕",
    "Permission = one allowed action:", "artifact:archive", "(archive an artifact)",
    "Role: visitor", "☑ artifact:view", "☐ artifact:archive", "Role: curator", "☑ artifact:view", "☑ artifact:archive",
    "👤 Maya → visitor", "👤 Leo → curator", "Business logic asks",
    'can(role, "artifact:archive")', ", not", 'role == "curator"', "maya: ARCHIVE /artifacts/7", "refused: no permission", "leo: ARCHIVE /artifacts/7", "allowed", "MAP", "= Museum Access Permissions",
    "A permission allows one action, like artifact archiving."
]
manifest_slots = inspect_template(template)["slots"]
texts.extend(["py", "museum.py"])
if len(texts) != len(manifest_slots):
    raise RuntimeError(f"Expected {len(manifest_slots)} slots, got {len(texts)}")

source = "\n".join(texts) + "\n" + narration
plan = EditPlan(
    template_id=template["id"],
    bindings=[Binding(slot=slot["id"], text=text, evidence=text)
              for slot, text in zip(manifest_slots, texts)],
    components=[
        ComponentEdit(element="e00036", background="#14293d", color="#f3f7ff", stroke="#65c8b5"),
        ComponentEdit(element="e00042", background="#183850", color="#f5fffd", stroke="#65c8b5"),
        ComponentEdit(element="e00044", background="#173b4b", color="#eafffb", stroke="#65c8b5"),
        ComponentEdit(element="e00048", background="#39415b", color="#fff8e8", stroke="#e8b95d"),
        ComponentEdit(element="e00054", background="#554123", color="#fff6dc", stroke="#e8b95d", font_size=14),
        ComponentEdit(element="e00057", background="#542d39", color="#fff2f4", stroke="#ef8391"),
        ComponentEdit(element="e00060", background="#174b42", color="#effff8", stroke="#67d8a4"),
        ComponentEdit(element="e00063", background="#373458", color="#f8f4ff", stroke="#b2a4ff"),
    ],
    cues=[],
)
adapted, values, timeline, report = apply_edit_plan(
    template, plan, source=source, narration=narration, duration=24)
captions = [
    {"at": 0, "text": "Imagine a small museum app with two roles."},
    {"at": 4, "text": "Visitors can view artifacts, while curators can view and archive them."},
    {"at": 10, "text": "The app checks each requested action against a permission list."},
    {"at": 15, "text": "Maya is a visitor, so her archive request is refused."},
    {"at": 19, "text": "Leo is a curator, so the same request is allowed."},
]
html = render_template_document(
    adapted, values, captions=captions, focus_schedule=[
        {"at": 1, "ids": ["one"], "action": "reveal", "phrase": "one allowed action"},
        {"at": 5, "ids": ["mem", "mod"], "action": "highlight", "phrase": "the two role permissions"},
        {"at": 13, "ids": ["no"], "action": "reveal", "phrase": "Maya's request is refused"},
        {"at": 17, "ids": ["yes"], "action": "reveal", "phrase": "Leo's request is allowed"},
        {"at": 21, "ids": ["ex"], "action": "highlight", "phrase": "the permission rule"},
    ], duration=24,
    document_title="L073-S06 redesign - fictional museum permissions",
    scene_id="L073-S06-museum-permissions-demo",
)
(OUT / "museum_permissions.html").write_text(html, encoding="utf-8")
(OUT / "edit_plan.json").write_text(plan.model_dump_json(indent=2), encoding="utf-8")
(OUT / "edit_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
(OUT / "preview_notes.txt").write_text(
    "Fictional museum app adaptation of L073-S06. This is an engine template edit/render preview, "
    "not evidence of autonomous design planning.\n", encoding="utf-8")
(OUT / "original_scene.json").unlink(missing_ok=True)
(OUT / "original_texts.json").unlink(missing_ok=True)
print(json.dumps({"output": str(OUT), "slots": len(values), "cues": len(timeline), "report": report}, indent=2))
