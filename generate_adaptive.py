"""Generate adaptive lesson videos for different learner profiles.

Usage:
    # Generate for single profile
    python generate_adaptive.py samples/lesson.txt -o output/adaptive -p visual_beginner
    
    # Generate for all beginner profiles
    python generate_adaptive.py samples/lesson.txt -o output/adaptive --all-beginners
    
    # Generate for all profiles (9 versions)
    python generate_adaptive.py samples/lesson.txt -o output/adaptive --all-profiles
    
    # Generate from DOCX manuscript
    python generate_adaptive.py L001.docx -o output/L001 -p kinesthetic_beginner
"""

import argparse
import json
import os
import sys
from pathlib import Path

# Add aivideo to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from aivideo.learner_profiles import LearnerProfile, PROFILE_PRESETS, list_profiles


def main():
    parser = argparse.ArgumentParser(
        description="Generate adaptive lesson videos for different learner profiles"
    )
    parser.add_argument(
        "source",
        help="Lesson text file or DOCX manuscript"
    )
    parser.add_argument(
        "-o", "--output",
        required=True,
        help="Output directory"
    )
    parser.add_argument(
        "-p", "--profile",
        help=f"Learner profile preset: {', '.join(list_profiles())}"
    )
    parser.add_argument(
        "--all-beginners",
        action="store_true",
        help="Generate for all beginner profiles (visual, auditory, kinesthetic)"
    )
    parser.add_argument(
        "--all-profiles",
        action="store_true",
        help="Generate for all 9 profile presets"
    )
    parser.add_argument(
        "--topic",
        help="Lesson topic/title"
    )
    parser.add_argument(
        "--engine",
        default="kokoro",
        choices=["kokoro", "edge_tts", "espeak", "auto"],
        help="TTS engine"
    )
    parser.add_argument(
        "--voice",
        default="af_heart",
        help="TTS voice"
    )
    parser.add_argument(
        "--quality",
        default="standard",
        choices=["draft", "standard", "cinematic"],
        help="Render quality"
    )
    
    args = parser.parse_args()
    
    # Determine which profiles to generate
    if args.all_profiles:
        profiles_to_generate = list(PROFILE_PRESETS.keys())
    elif args.all_beginners:
        profiles_to_generate = [
            "visual_beginner",
            "auditory_beginner",
            "kinesthetic_beginner",
        ]
    elif args.profile:
        if args.profile not in PROFILE_PRESETS:
            print(f"❌ Unknown profile: {args.profile}")
            print(f"Available profiles: {', '.join(list_profiles())}")
            sys.exit(1)
        profiles_to_generate = [args.profile]
    else:
        print("❌ Must specify --profile, --all-beginners, or --all-profiles")
        sys.exit(1)
    
    # Read source
    source_path = Path(args.source)
    if not source_path.exists():
        print(f"❌ Source file not found: {source_path}")
        sys.exit(1)
    
    if source_path.suffix.lower() == ".docx":
        # Parse DOCX manuscript
        from aivideo.manuscript_ingest import parse_manuscript_bytes
        with open(source_path, "rb") as f:
            manuscript_data = f.read()
        lesson_pack = parse_manuscript_bytes(manuscript_data)
        source_text = json.dumps(lesson_pack)  # Convert to JSON for now
        lesson_id = lesson_pack.get("lesson_id", "L001")
    else:
        # Plain text lesson
        with open(source_path, "r", encoding="utf-8") as f:
            source_text = f.read()
        lesson_id = source_path.stem
    
    topic = args.topic or lesson_id
    
    # Generate for each profile
    results = []
    
    for profile_name in profiles_to_generate:
        print(f"\n{'='*70}")
        print(f"🎓 Generating: {lesson_id} - {profile_name}")
        print(f"{'='*70}\n")
        
        profile = PROFILE_PRESETS[profile_name]
        output_dir = os.path.join(args.output, profile_name)
        os.makedirs(output_dir, exist_ok=True)
        
        # Save profile to output
        profile_path = os.path.join(output_dir, "learner_profile.json")
        with open(profile_path, "w") as f:
            json.dump(profile.to_dict(), f, indent=2)
        
        print(f"📋 Profile: {profile_name}")
        print(f"   Learning style: {profile.learning_style.value}")
        print(f"   Skill level: {profile.skill_level.value}")
        print(f"   Pace: {profile.pace_preference.value}")
        print(f"   Output: {output_dir}")
        print()
        
        try:
            # NOTE: For now, we'll just document what WOULD be different
            # Full integration requires the adaptive_planner module
            
            # This is where we'd call:
            # from aivideo.pipeline import build_video
            # build_video(
            #     source=source_text,
            #     outdir=output_dir,
            #     learner_profile=profile,
            #     topic=topic,
            #     engine=args.engine,
            #     voice=args.voice,
            #     quality=args.quality,
            # )
            
            # For now, create a plan document
            plan_doc = {
                "lesson_id": lesson_id,
                "profile": profile_name,
                "profile_config": profile.to_dict(),
                "adaptations": get_adaptations_summary(profile),
                "output_dir": output_dir,
                "status": "ready_for_generation",
            }
            
            plan_path = os.path.join(output_dir, "adaptation_plan.json")
            with open(plan_path, "w") as f:
                json.dump(plan_doc, f, indent=2)
            
            print(f"✅ Adaptation plan created: {plan_path}")
            print(f"   Ready for generation once adaptive pipeline is integrated\n")
            
            results.append({
                "profile": profile_name,
                "status": "plan_created",
                "output": output_dir,
            })
            
        except Exception as e:
            print(f"❌ Failed: {e}\n")
            results.append({
                "profile": profile_name,
                "status": "failed",
                "error": str(e),
            })
    
    # Summary report
    print(f"\n{'='*70}")
    print("📊 GENERATION SUMMARY")
    print(f"{'='*70}\n")
    
    for result in results:
        status_icon = "✅" if result["status"] == "plan_created" else "❌"
        print(f"{status_icon} {result['profile']}: {result['status']}")
    
    # Save summary
    summary_path = os.path.join(args.output, "generation_summary.json")
    with open(summary_path, "w") as f:
        json.dump(results, f, indent=2)
    
    print(f"\n📄 Summary saved: {summary_path}")
    print(f"\n🎯 Next step: Integrate adaptive_planner.py to enable actual video generation")


def get_adaptations_summary(profile: LearnerProfile) -> dict:
    """Document what adaptations will be applied for this profile"""
    
    adaptations = {
        "narration": [],
        "visuals": [],
        "pacing": [],
        "interactions": [],
    }
    
    # Learning style adaptations
    if profile.learning_style.value == "visual":
        adaptations["narration"].append("Concise narration (visuals do the talking)")
        adaptations["visuals"].append("Maximum diagrams and animations")
        adaptations["visuals"].append("Color-coded elements")
        adaptations["visuals"].append("Rich visual metaphors")
    
    elif profile.learning_style.value == "auditory":
        adaptations["narration"].append("Extended detailed narration")
        adaptations["narration"].append("Real-world analogies and stories")
        adaptations["narration"].append("Strategic pauses for processing")
        adaptations["visuals"].append("Minimal visuals (non-distracting)")
        adaptations["visuals"].append("Show instructor for connection")
    
    elif profile.learning_style.value == "kinesthetic":
        adaptations["narration"].append("Action-oriented instructions")
        adaptations["narration"].append("'You try' prompts throughout")
        adaptations["visuals"].append("Live coding demonstrations")
        adaptations["visuals"].append("Step-by-step progress indicators")
        adaptations["interactions"].append("Frequent pause prompts")
        adaptations["interactions"].append("Build-along challenges")
    
    elif profile.learning_style.value == "reading_writing":
        adaptations["narration"].append("Text-heavy explanations")
        adaptations["visuals"].append("Detailed annotations")
        adaptations["visuals"].append("Code documentation style")
        adaptations["visuals"].append("Written examples and notes")
    
    # Skill level adaptations
    if profile.skill_level.value == "beginner":
        adaptations["narration"].append("Maximum scaffolding and encouragement")
        adaptations["narration"].append("Explain every step")
        adaptations["interactions"].append("Knowledge checks after concepts")
        adaptations["pacing"].append("Slower pace with repetition")
    
    elif profile.skill_level.value == "intermediate":
        adaptations["narration"].append("Moderate scaffolding")
        adaptations["narration"].append("Explain key concepts only")
        adaptations["pacing"].append("Moderate pace")
    
    elif profile.skill_level.value == "advanced":
        adaptations["narration"].append("Minimal scaffolding")
        adaptations["narration"].append("Brief reference-style explanations")
        adaptations["pacing"].append("Fast pace, skip basics")
    
    # Pace preference
    if profile.pace_preference.value == "slow":
        adaptations["pacing"].append("30% longer segments")
        adaptations["pacing"].append("Frequent pauses")
    elif profile.pace_preference.value == "fast":
        adaptations["pacing"].append("30% shorter segments")
        adaptations["pacing"].append("Minimal pauses")
    
    # Preferences
    if profile.prefer_quizzes:
        adaptations["interactions"].append("Include knowledge checks")
    if profile.prefer_analogies:
        adaptations["narration"].append("Include real-world analogies")
    if profile.prefer_animations:
        adaptations["visuals"].append("Animated diagrams")
    if profile.prefer_live_coding:
        adaptations["visuals"].append("Live coding sessions")
    
    return adaptations


if __name__ == "__main__":
    main()
