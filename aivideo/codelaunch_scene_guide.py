"""Compatibility entry point for legacy CodeLaunch lesson-guide imports.

Uploaded manuscripts are the source of truth for the lesson pipeline.  The
retired fixed guide library is intentionally not used for newly attached
lesson documents, so callers can fall back to the manuscript scene builder.
"""


def build_guide_plan(lesson_id: str):
    """Return no fixed plan; build this lesson from its supplied manuscript."""
    return None
