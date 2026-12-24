"""Adaptive teaching layer for aivideo.

This package adds learner-profile-aware personalisation on top of the
existing pipeline.  It is entirely opt-in: nothing here is imported by
any existing aivideo module.  The original pipeline runs identically
when this package is not used.

Public surface
--------------
    from aivideo.adaptive import LearnerProfile, get_profile, list_profiles
    from aivideo.adaptive import ENABLED

Feature flag
------------
Set the environment variable  AIVIDEO_ADAPTIVE=1  to enable the adaptive
layer in the Studio endpoint.  Leaving it unset (or setting it to 0)
leaves every existing code-path completely unchanged.
"""

import os

# Single feature flag for the whole package.
# Nothing in the existing pipeline checks this – it only guards the
# new adaptive entry-points added in app.py (Phase 6).
ENABLED: bool = os.getenv("AIVIDEO_ADAPTIVE", "0").strip() == "1"

from .profiles import (          # noqa: E402  (import after flag)
    LearnerProfile,
    LearningStyle,
    SkillLevel,
    PacePreference,
    get_profile,
    list_profiles,
    PROFILE_PRESETS,
)
from .learner_state import LearnerStateStore  # noqa: E402

__all__ = [
    "ENABLED",
    "LearnerProfile",
    "LearningStyle",
    "SkillLevel",
    "PacePreference",
    "get_profile",
    "list_profiles",
    "PROFILE_PRESETS",
    "LearnerStateStore",
]
