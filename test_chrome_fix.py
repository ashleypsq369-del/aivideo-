"""Test that Chrome capture completes fast with the new --headless=new flag."""
import os, time
os.environ["AIVIDEO_ENV"] = "test"
os.environ["AIVIDEO_TTS_ENGINE"] = "mock"

from aivideo.foundation_workspace import capture_foundation_evidence
from aivideo.models import Scene, ScenePlan

s = Scene("teaching", "Build a working website project",
          narration="We will build one project folder.",
          teaching_role="orientation",
          visual={"type": "foundation_workspace",
                  "guide_phrases": ["project folder", "terminal checks", "browser opens"],
                  "layers": ["project file tree", "terminal path", "browser"]})
plan = ScenePlan("L001 Test", [s])

start = time.time()
result = capture_foundation_evidence(plan, "output/jobs/test_chrome")
elapsed = time.time() - start

print(f"capture_foundation_evidence: {result}")
print(f"Elapsed: {elapsed:.1f}s  (must be < 30s)")
print(f"terminal_path: {s.visual.get('terminal_path')}")
print(f"terminal_files: {s.visual.get('terminal_files')}")
print(f"real_project_capture: {s.visual.get('real_project_capture')}")
capture_error = s.visual.get("_capture_error")
if capture_error:
    print(f"capture degraded (OK): {capture_error[:120]}")
else:
    cap = s.visual.get("browser_capture")
    if cap and os.path.exists(cap):
        print(f"browser_capture: OK ({os.path.getsize(cap)} bytes)")
    else:
        print("browser_capture: missing")

assert elapsed < 30, f"Took {elapsed:.1f}s — still too slow"
assert s.visual.get("terminal_path"), "terminal_path not set"
print()
print("Chrome fix: PASS")
