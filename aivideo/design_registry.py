"""Canonical visual-design registry used by the lesson renderer.

The HTML modules are named by meaning rather than by the historical ``d-XX``
labels.  The old labels are accepted as aliases so existing lesson manifests
continue to work while new scenes use explicit ``design_id`` metadata.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


REGISTRY_PATH = Path(__file__).with_name("designs_v22") / "registry.json"


def _load() -> dict[str, Any]:
    try:
        return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"designs": [], "aliases": {}}


REGISTRY = _load()
DESIGNS: dict[str, dict[str, Any]] = {
    item["id"]: item for item in REGISTRY.get("designs", []) if item.get("id")
}
ALIASES: dict[str, str] = {
    str(legacy): str(canonical)
    for legacy, canonical in REGISTRY.get("aliases", {}).items()
}
for design_id in DESIGNS:
    ALIASES.setdefault(design_id, design_id)


def canonical_design_id(value: str | None) -> str | None:
    """Return the named design ID, accepting a legacy ID as input."""
    if not value:
        return None
    return ALIASES.get(str(value), str(value))


def legacy_design_id(value: str | None) -> str | None:
    """Return the historical d-XX ID for a canonical or legacy value."""
    canonical = canonical_design_id(value)
    if not canonical:
        return None
    for legacy, named in ALIASES.items():
        if named == canonical and legacy.startswith("d-"):
            return legacy
    return canonical


def design_metadata(value: str | None) -> dict[str, Any] | None:
    design_id = canonical_design_id(value)
    return DESIGNS.get(design_id) if design_id else None


def template_id(value: str | None) -> str | None:
    metadata = design_metadata(value)
    return metadata.get("template_id") if metadata else None


def validate_design(
    value: str | None,
    *,
    course_id: str = "",
    visual_family: str = "",
    role: str = "",
) -> tuple[bool, str]:
    """Validate a design against scene routing metadata.

    A failed validation should use the normal role renderer instead of showing
    a design from another subject area.
    """
    design_id = canonical_design_id(value)
    if not design_id:
        return False, "missing design_id"
    metadata = DESIGNS.get(design_id)
    if not metadata:
        return False, f"unknown design_id: {value}"
    if course_id and course_id not in metadata.get("courses", []):
        return False, f"{design_id} is not registered for {course_id}"
    if visual_family and visual_family != metadata.get("family"):
        return False, f"{design_id} belongs to {metadata.get('family')}, not {visual_family}"
    if role and role not in metadata.get("roles", []):
        return False, f"{design_id} is not allowed for role {role}"
    return True, "ok"


def resolve_scene_design(scene: Any) -> tuple[str | None, str]:
    """Resolve explicit scene metadata without guessing from narration."""
    visual = getattr(scene, "visual", {}) or {}
    requested = visual.get("design_id") or visual.get("dz_design")
    course_id = str(visual.get("course_id") or visual.get("course") or "")
    family = str(visual.get("visual_family") or visual.get("design_family") or "")
    role = str(getattr(scene, "teaching_role", "") or visual.get("role") or "")
    design_id = canonical_design_id(requested)
    if not design_id:
        return None, "no explicit design_id"
    valid, reason = validate_design(
        design_id, course_id=course_id, visual_family=family, role=role
    )
    return (design_id, reason) if valid else (None, reason)
