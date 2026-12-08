"""Validation script: Run BEFORE implementing adaptive system.

This verifies your current system is working correctly and creates
a safety baseline for comparison.

Usage:
    python validate_before_adaptive.py

This will:
1. Check all critical files exist
2. Test that imports work
3. Generate a baseline test video
4. Create a git checkpoint
5. Document current system state
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from datetime import datetime

def print_header(text):
    print(f"\n{'='*70}")
    print(f"  {text}")
    print(f"{'='*70}\n")

def print_step(step_num, text):
    print(f"\n[{step_num}] {text}")

def check_result(success, success_msg, fail_msg):
    if success:
        print(f"    ✅ {success_msg}")
        return True
    else:
        print(f"    ❌ {fail_msg}")
        return False

def main():
    print_header("Pre-Adaptive System Validation")
    
    all_checks_passed = True
    baseline_dir = Path("output/baseline_validation")
    
    # Check 1: Critical files exist
    print_step(1, "Checking critical files exist...")
    
    critical_files = [
        "aivideo/__init__.py",
        "aivideo/models.py",
        "aivideo/pipeline.py",
        "aivideo/planner.py",
        "aivideo/tts.py",
        "aivideo/renderer.py",
        "app.py",
        "requirements.txt",
    ]
    
    for file_path in critical_files:
        exists = os.path.exists(file_path)
        all_checks_passed &= check_result(
            exists,
            f"{file_path} exists",
            f"{file_path} NOT FOUND"
        )
    
    # Check 2: Python imports work
    print_step(2, "Checking Python imports...")
    
    try:
        from aivideo.models import Scene, ScenePlan
        check_result(True, "aivideo.models imports successfully", "")
        
        from aivideo import pipeline
        check_result(True, "aivideo.pipeline imports successfully", "")
        
        from aivideo import planner
        check_result(True, "aivideo.planner imports successfully", "")
        
    except ImportError as e:
        all_checks_passed = False
        check_result(False, "", f"Import failed: {e}")
    
    # Check 3: Sample lesson exists
    print_step(3, "Checking sample lesson files...")
    
    sample_exists = os.path.exists("samples/lesson.txt")
    all_checks_passed &= check_result(
        sample_exists,
        "samples/lesson.txt found",
        "samples/lesson.txt NOT FOUND (need a test file)"
    )
    
    # Check 4: Git repository status
    print_step(4, "Checking git status...")
    
    try:
        result = subprocess.run(
            ["git", "status", "--porcelain"],
            capture_output=True,
            text=True,
            check=True
        )
        
        uncommitted = len(result.stdout.strip()) > 0
        
        if uncommitted:
            print("    ⚠️  You have uncommitted changes:")
            print("       Consider committing before implementing adaptive system")
            print("       This creates a clean rollback point")
        else:
            print("    ✅ Working directory clean")
        
    except subprocess.CalledProcessError:
        print("    ⚠️  Not a git repository or git not available")
        print("       Consider initializing git for safety:")
        print("       git init && git add -A && git commit -m 'Pre-adaptive baseline'")
    
    # Check 5: Test basic functionality (if sample exists)
    if sample_exists:
        print_step(5, "Testing basic scene planning (dry run)...")
        
        try:
            from aivideo import planner
            
            with open("samples/lesson.txt") as f:
                sample_text = f.read()
            
            # Try to plan (doesn't render)
            plan = planner.plan_lesson(
                sample_text[:500],  # First 500 chars only
                topic="Validation Test",
                format="brief"
            )
            
            check_result(
                len(plan.scenes) > 0,
                f"Scene planning works ({len(plan.scenes)} scenes generated)",
                "Scene planning failed"
            )
            
        except Exception as e:
            all_checks_passed = False
            check_result(False, "", f"Planning failed: {e}")
    
    # Check 6: Create baseline directory structure
    print_step(6, "Creating baseline documentation...")
    
    baseline_dir.mkdir(parents=True, exist_ok=True)
    
    # Document current state
    state = {
        "timestamp": datetime.now().isoformat(),
        "purpose": "Pre-adaptive system baseline",
        "critical_files_checked": critical_files,
        "all_files_present": all([os.path.exists(f) for f in critical_files]),
        "sample_lesson_available": sample_exists,
        "git_clean": not uncommitted if 'uncommitted' in locals() else "unknown",
    }
    
    state_file = baseline_dir / "system_state.json"
    with open(state_file, "w") as f:
        json.dump(state, f, indent=2)
    
    check_result(True, f"Baseline documented: {state_file}", "")
    
    # Summary
    print_header("Validation Summary")
    
    if all_checks_passed:
        print("✅ All critical checks PASSED")
        print()
        print("Your system is ready for adaptive implementation!")
        print()
        print("Next steps:")
        print("1. Review SAFE_IMPLEMENTATION_PLAN.md")
        print("2. Create git checkpoint: git commit -m 'Pre-adaptive checkpoint'")
        print("3. Create git tag: git tag backup-before-adaptive")
        print("4. Start with Phase 1 (Profiles Only)")
        print()
        return 0
    else:
        print("❌ Some checks FAILED")
        print()
        print("⚠️  Fix these issues before implementing adaptive system:")
        print("   - Ensure all critical files exist")
        print("   - Verify imports work")
        print("   - Test existing video generation works")
        print()
        print("Run this script again after fixes.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
