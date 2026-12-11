"""Check which designs still need narration scripts."""
import sys
sys.path.insert(0, ".")
from aivideo.dz_designs import DZ_REGISTRY
from aivideo.dz_narration import SCRIPTS

covered = set(SCRIPTS.keys())
all_designs = [d for d in DZ_REGISTRY if d != "dNN"]
missing = [d for d in all_designs if d not in covered]
print(f"Covered: {len(covered)}/64")
print(f"Missing: {len(missing)}")
for d in missing:
    info = DZ_REGISTRY[d]
    print(f"  {d}: {info['name']} (lessons: {info['lessons'][:3]})")
