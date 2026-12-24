"""Canonical public bridge for named visual design modules.

The historical ``dz_designs`` module remains as a compatibility layer for
older lesson scripts. New renderer code should import from this module and use
canonical IDs such as ``http-request-and-response``.
"""

from .design_registry import (
    ALIASES,
    DESIGNS,
    canonical_design_id,
    design_metadata,
    resolve_scene_design,
    template_id,
    validate_design,
)
from .dz_designs import (
    DZ_REGISTRY,
    canonical_design_for_scene,
    design_for_scene,
    designs_for_lesson,
    steps_for_design,
)

__all__ = [
    "ALIASES",
    "DESIGNS",
    "DZ_REGISTRY",
    "canonical_design_for_scene",
    "canonical_design_id",
    "design_for_scene",
    "design_metadata",
    "designs_for_lesson",
    "resolve_scene_design",
    "steps_for_design",
    "template_id",
    "validate_design",
]
