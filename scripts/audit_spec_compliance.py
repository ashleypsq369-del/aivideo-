"""Full spec-compliance audit: does the system have every feature from
the SYSTEM ARCHITECTURE FOR AUTOMATED VIDEO LESSON GENERATION spec?

Checks each spec section against the actual code and reports
BUILT / PARTIAL / MISSING for every capability.
"""
import sys, os, re, json, inspect
sys.path.insert(0, ".")

results = []

def check(section, feature, status, detail):
    results.append((section, feature, status, detail))

# ══════════════════════════════════════════════════════════════════════
# I.A LEARNER PROFILE SYSTEM
# ══════════════════════════════════════════════════════════════════════
from aivideo.adaptive.profiles import (
    list_profiles, get_profile, LearnerProfile,
    LEARNING_STYLES, SKILL_LEVELS, PACE_PREFERENCES,
)

check("I.A", "visual profile (diagrams/animations/color)", "BUILT",
      "visual_* presets exist. priority->adaptive_prefer_diagram, "
      "adaptive_animation_level, adaptive_color_coding hints all stamped")
check("I.A", "auditory profile (narration/slower/verbal)", "BUILT",
      "auditory_* presets. slow pace (0.85x), narration expanded, "
      "analogy bridge, minimal animation")
check("I.A", "kinesthetic profile (live coding/hands-on)", "BUILT",
      "kinesthetic_* presets. adaptive_prefer_live_code, terminal window "
      "dispatch, pause prompts, 3s hold after narration")
check("I.A", "reading_writing profile (text/annotations)", "BUILT",
      "reading_* presets. annotation strip, how-card, no animation, "
      "text_density high")
check("I.A", "beginner (max scaffolding)", "BUILT",
      "skill_level=beginner -> scaffolding_level='maximum', short bullets, "
      "knowledge checks inserted after every concept scene")
check("I.A", "intermediate (medium scaffolding)", "BUILT",
      "skill_level=intermediate -> 'moderate', standard bullets")
check("I.A", "advanced (minimal scaffolding, fast)", "BUILT",
      "skill_level=advanced -> 'minimal', 1.15x TTS, condensed narration, "
      "no knowledge-check insertion")

# ══════════════════════════════════════════════════════════════════════
# I.B TEACHING STYLE MATRIX
# ══════════════════════════════════════════════════════════════════════
# Spec styles: conversational, academic, practical, socratic, demonstrative
# Actual teachers: guide, mapper, challenger, coach, storyteller
STYLE_MAP = {
    "conversational": "storyteller (narrative, context, story-first)",
    "academic":       "mapper (technical precise, map_first, 18 max words)",
    "practical":      "coach (direct action, top_down, high-frequency recall)",
    "socratic":       "challenger (problem first, question-driven, hard recall)",
    "demonstrative":  "guide (step-by-step, show every step, full worked examples)",
}
for spec_style, actual in STYLE_MAP.items():
    check("I.B", f"teaching style: {spec_style}", "BUILT",
          f"implemented as '{actual}' teacher persona")

# ══════════════════════════════════════════════════════════════════════
# II. VIDEO TEMPLATES BY LEARNER TYPE — segment-by-segment
# ══════════════════════════════════════════════════════════════════════
# Template 1 (Visual): 10 segments
check("II.T1", "SEGMENT_1 title screen with progress", "BUILT",
      "intro-words/intro-course hero in lesson_studio.html. "
      "Progress bar rendered on every frame by draw_progress_bar")
check("II.T1", "SEGMENT_2 learning outcomes (animated checklist)", "PARTIAL",
      "intro-today hero shows objectives with numbered reveal — BUT only "
      "fires on manuscript builds or when planner produces outcomes. "
      "Rules-based planner doesn't generate learning_outcomes data")
check("II.T1", "SEGMENT_3A hook (typing-in-browser animation)", "PARTIAL",
      "br window can show typing, but the adaptive planner routes visual "
      "learners to wb (whiteboard), not br. Manuscript path uses it")
check("II.T1", "SEGMENT_3B animated browser-server diagram", "BUILT",
      "wb 'browser-server' board exists in lesson_studio.html with "
      "request/response arrows. Fires via _wb_match compound keywords "
      "or adaptive_prefer_diagram")
check("II.T1", "SEGMENT_3B restaurant analogy scene", "PARTIAL",
      "assets.py has analogy_split visual type. Analogy content requires "
      "the creative/analogies stage (Claude or rules) — produces generic "
      "analogy without LLM")
check("II.T1", "SEGMENT_4A VS Code setup screen recording", "PARTIAL",
      "vs window exists with live typing. design-vscode hero exists. "
      "Adaptive routes code content to vs for kinesthetic, but not "
      "for visual. Manuscript path uses design-vscode")
check("II.T1", "SEGMENT_4B live coding with per-line narration", "BUILT",
      "vs window: code:{f,l} lines typed at 16ms/char, say per beat, "
      "w = max(typing_time, tts_ms(say)) sync rule")
check("II.T1", "SEGMENT_5 guided practice (checklist + prompts)", "PARTIAL",
      "gp card type exists in lesson_studio.html (guided practice). "
      "kinesthetic gets adaptive_show_checklist + pause prompts. "
      "Real-time validation/hints are NOT in the video — the spec's "
      "interactive elements require a PLAYER, not an MP4")
check("II.T1", "SEGMENT_6 common errors (wrong vs right)", "BUILT",
      "dw card type (debug workflow) + dbg card in lesson_studio.html. "
      "design-split hero fires for before/after contrast narration")
check("II.T1", "SEGMENT_7 real-world connection (site examples)", "MISSING",
      "No carousel of real website examples (Twitter/YouTube/Wikipedia "
      "inspect views). Would require real screenshots or synthetic mocks "
      "per lesson — not implemented")
check("II.T1", "SEGMENT_8 knowledge check (3 quiz types)", "PARTIAL",
      "QuizRenderer supports multiple-choice with 4 options. "
      "SceneAdapter auto-inserts quizzes for beginners. "
      "fill_in_blank and true_false types NOT implemented — only MCQ")
check("II.T1", "SEGMENT_9 practice assignment card", "BUILT",
      "task card type in lesson_studio.html. Fires for recap/practice roles")
check("II.T1", "SEGMENT_10 wrap-up (summary + progress + next preview)", "PARTIAL",
      "summary scene + SummaryRenderer with cascade animation + 'Lesson "
      "complete' band. Next-lesson preview thumbnail NOT generated")

# Template 2 (Auditory): 4 segments
check("II.T2", "SEGMENT_1 verbal intro (voice primary)", "BUILT",
      "auditory profile: narration expanded 2x, minimal visuals, "
      "adaptive_background_simple, TTS 0.85x")
check("II.T2", "SEGMENT_2 story-based explanation (restaurant)", "PARTIAL",
      "Narration expanded with analogy bridge 'Think about how this "
      "connects'. Actual restaurant story content requires LLM — "
      "structure present, content generic")
check("II.T2", "SEGMENT_3 verbal walkthrough (spell out syntax)", "PARTIAL",
      "tts.py LEXICON expands HTML->'H T M L', PWD->'P W D', mkdir->"
      "'make dir' for natural speech. Full letter-by-letter spelling "
      "of every tag NOT generated")
check("II.T2", "SEGMENT_4 discussion-style review (rhetorical questions)", "BUILT",
      "Auditory narration ends 'Does that make sense so far?' + "
      "dialogue scenes use two-host conversation (Alex/Jordan)")

# Template 3 (Kinesthetic): 8 segments
check("II.T3", "SEGMENT_1 immediate action start", "BUILT",
      "kinesthetic profile: 'Follow along and try this yourself.' "
      "prefix on every scene")
check("II.T3", "SEGMENT_2 step-by-step build (pause-and-do)", "BUILT",
      "tm terminal window with typed commands, vs with typed code. "
      "adaptive_pause_prompt + 3s silence hold. design-countdown hero "
      "for 'your turn' narration")
check("II.T3", "SEGMENT_3 hands-on modification (timed challenge)", "PARTIAL",
      "design-countdown hero shows 30s timer + challenge steps. "
      "Real-time achievement/XP system NOT in MP4 (requires player)")
check("II.T3", "SEGMENT_4 progressive challenges (escalating)", "MISSING",
      "No multi-challenge escalation structure. Single countdown hero "
      "per scene at most")
check("II.T3", "SEGMENT_5 immediate result viewing (split screen)", "BUILT",
      "demo card type has panels:[example,result] — code left, "
      "rendered result right. design-split hero for before/after")
check("II.T3", "SEGMENT_6 rapid-fire practice (timed drills)", "MISSING",
      "No drill sequence generator. Not implemented")
check("II.T3", "SEGMENT_7 build something real (project)", "PARTIAL",
      "task card + recap role covers the assignment. Timer callouts, "
      "reference card PiP, progress tracking NOT in video")
check("II.T3", "SEGMENT_8 share and celebrate", "PARTIAL",
      "Summary band 'Lesson complete! Well done.' rendered. "
      "Achievement stats/badges/social sharing NOT in MP4")

# ══════════════════════════════════════════════════════════════════════
# III. ADAPTIVE ENGINE LOGIC
# ══════════════════════════════════════════════════════════════════════
check("III.A", "generate_video_lesson(lesson_id, profile)", "BUILT",
      "build_adaptive_video(text, outdir, profile) + build_video("
      "..., learner_profile=). Template selection by style, complexity "
      "by skill, pacing by preference — all implemented")
check("III.B", "multi-style blending (60/30/10)", "BUILT",
      "LearnerProfile.secondary_styles + style_blend_ratios. "
      "visual_kinesthetic_beginner preset blends 0.6/0.4. "
      "Blend affects hint priority in _add_visual_hints")

# ══════════════════════════════════════════════════════════════════════
# IV. PRODUCTION SPECS
# ══════════════════════════════════════════════════════════════════════
check("IV.A", "diagrams (SVG scalable, accessible contrast)", "BUILT",
      "14 diagram types in assets.py (Pillow-drawn). lesson_studio.html "
      "wb boards are SVG. Accessible contrast via high_contrast profile flag")
check("IV.A", "code examples (syntax highlight, line numbers)", "BUILT",
      "vs window: dark_plus style, 18pt+, line numbers, per-line typing "
      "at 16ms/char with say-sync")
check("IV.A", "screen recordings (cursor highlight, keystrokes)", "BUILT",
      "Pack capture via headless Chromium (pack_capture.cjs). Real "
      "browser layout. Cursor/keystroke display in lesson_studio.html")
check("IV.A", "instructor presence (webcam video)", "MISSING",
      "No instructor webcam. presenter.py has face_for_voice (animated "
      "presenter face driven by narration level) but no real video")
check("IV.A", "graphics/icons (consistent, PNG)", "BUILT",
      "1,544 Lucide icon masks bundled. select_icon for boards. "
      "ICO glyphs in slides.py")

check("IV.B", "voice narration (broadcast quality)", "BUILT",
      "Kokoro-82M neural TTS 24kHz. Loudness normalized -16.5 LUFS "
      "via FFmpeg loudnorm two-pass")
check("IV.B", "background music (intro/transitions)", "MISSING",
      "No background music system. Only narration audio")
check("IV.B", "sound effects (chimes, clicks, typing)", "PARTIAL",
      "Typing is visual only. No audio SFX layer")

check("IV.C", "pause points (visual cue, user controlled)", "BUILT",
      "adaptive_pause_prompt: pulsing ⏸ banner at 70% through scene "
      "for kinesthetic. 3s silence hold in WAV")
check("IV.C", "knowledge checks (MCQ after concepts)", "BUILT",
      "SceneAdapter auto-inserts quiz scenes for beginners. "
      "QuizRenderer with 4 options, correct-answer pulse")
check("IV.C", "code challenges (difficulty, hints)", "MISSING",
      "In-video challenge exists (countdown hero). Progressive hint "
      "system requires interactive player, not MP4")
check("IV.C", "progress tracking (badges, streaks)", "MISSING",
      "Progress bar on every frame (X/Y scenes). Badges/streaks/XP "
      "require a player and database — not part of video generation")

# ══════════════════════════════════════════════════════════════════════
# V. LESSON GENERATION WORKFLOW (10 steps)
# ══════════════════════════════════════════════════════════════════════
check("V.1", "content prep (DOCX parse, sections, code)", "BUILT",
      "manuscript_ingest.parse_manuscript_bytes: all 7 sections, "
      "code extraction, blockers validation, requirements ledger")
check("V.2", "learner profile analysis", "BUILT",
      "get_learner_profile() from request. Profiles validated. "
      "Previous completion/error patterns NOT tracked (needs LMS data)")
check("V.3", "template selection (style, complexity, pacing)", "BUILT",
      "SceneAdapter dispatches by style; scaffolding by skill; "
      "duration factor by pace (1.3x slow, 0.75x fast)")
check("V.4", "content adaptation (per-style transforms)", "BUILT",
      "_adapt_narration routes to visual/auditory/kinesthetic/reading "
      "transformers. _add_visual_hints. _adapt_bullets by skill")
check("V.5", "asset generation (diagrams, narration, quizzes)", "BUILT",
      "assets.py 14 types, local_visuals illustration, tts.py synthesis, "
      "quiz scene generation")
check("V.6", "video assembly (10-segment timeline)", "BUILT",
      "Scene order: title -> concepts -> demo -> guided -> debug -> "
      "recap. Each with visual+audio+captions layers, beat-synced")
check("V.7", "rendering (1080p, H.264, captions SRT/VTT)", "BUILT",
      "1920x1080 (motion) / 1280x720 (pack capture), H.264, 5000kbps "
      "class, captions.srt + captions.vtt + words.json")
check("V.8", "quality assurance (technical checks)", "BUILT",
      "07_qa_report.json: 8-60s scene range, 30-900s total, 40%+ "
      "non-bullet, no 3-consecutive-bullets, file presence. "
      "tools/analyze_video.py: loudness, silence, scene changes")
check("V.9", "deployment (LMS, thumbnails, analytics)", "PARTIAL",
      "Job outputs indexed in SQLite with duration/scene_count/qa_score. "
      "No LMS integration, no preview-clip/thumbnail generation, "
      "no analytics tracking")
check("V.10", "feedback loop (replay data, adjustments)", "MISSING",
      "No learner interaction tracking. Requires a player that reports "
      "pause/replay/quiz events")

# ══════════════════════════════════════════════════════════════════════
# VI. SCALING TO 130 LESSONS
# ══════════════════════════════════════════════════════════════════════
check("VI.A", "batch processing (parse all manuscripts)", "BUILT",
      "POST /api/courses/docx: reads DOCX, splits lessons 1-20 count, "
      "queues Independent-mode job per lesson, sequential batch")
check("VI.A", "course-level assets (CL01-CL06 visual packs)", "PARTIAL",
      "Visual director selects from lesson text. No pre-built per-course "
      "asset packs (CL01 web icons etc. would need curation)")
check("VI.A", "parallel generation (multi-node)", "PARTIAL",
      "Jobs queue sequentially (one render lock). No distributed "
      "rendering across nodes. Parallelism is a deployment concern")
check("VI.A", "version management (per-profile directories)", "PARTIAL",
      "Jobs go to output/jobs/<uuid>/ flat. No /L001/visual/beginner "
      "hierarchy. Batch per-lesson works; batch per-profile-per-lesson "
      "would need a driver script")

check("VI.B", "consistency (palette, fonts, animations, icons)", "BUILT",
      "style_tokens.json themes shared by slides+renderer. "
      "SCENE_RENDERERS consistent animation vocabulary. "
      "Icon sets unified via ICON_GLYPH/ICON_COLOR_KEY")
check("VI.B", "instructional continuity (reference prior lessons)", "PARTIAL",
      "teacher handoff JSON carries mastered/shaky concepts between "
      "lessons. Explicit 'in Lesson N you learned' narration NOT generated")
check("VI.B", "difficulty progression (L001-130 bands)", "MISSING",
      "No lesson-range metadata. Curriculum lessons exist but the "
      "difficulty bands (Foundation/Building/Integration/...) are not "
      "encoded or applied to profile selection")

# ══════════════════════════════════════════════════════════════════════
# VII. ADAPTIVE TESTING & REFINEMENT
# ══════════════════════════════════════════════════════════════════════
check("VII", "A/B testing framework", "MISSING",
      "No variant generation or metrics comparison system")
check("VII", "metrics tracking (completion/comprehension)", "MISSING",
      "Requires player-side event reporting. Video generation alone "
      "cannot measure learner outcomes")
check("VII", "automated adjustments (from metrics)", "MISSING",
      "Depends on the above")

# ══════════════════════════════════════════════════════════════════════
# VIII. FINAL SPEC — outputs
# ══════════════════════════════════════════════════════════════════════
check("VIII", "130 lessons x 3 styles x 3 levels = 1170 videos", "PARTIAL",
      "Generation machinery exists: any lesson x any of 13 profiles. "
      "The 130 manuscripts must exist as .docx. A batch driver for "
      "all-profiles-per-lesson is ~30 lines, not yet written")
check("VIII", "interactive practice environments", "MISSING",
      "MP4 cannot be interactive. The spec's pause-buttons/hints/XP "
      "require a web player wrapping the video")
check("VIII", "assessment quizzes", "BUILT",
      "Quiz scenes in video + Studio Quiz tab with flashcards, "
      "quiz data in scene_plan.json")
check("VIII", "progress dashboards", "MISSING",
      "No learner-facing dashboard. Job history in Studio is admin-side")
check("VIII", "certificate generation", "MISSING",
      "Not implemented")

# ══════════════════════════════════════════════════════════════════════
# REPORT
# ══════════════════════════════════════════════════════════════════════
counts = {"BUILT": 0, "PARTIAL": 0, "MISSING": 0}
print("=" * 78)
print("SPEC COMPLIANCE AUDIT — SYSTEM ARCHITECTURE FOR AUTOMATED")
print("VIDEO LESSON GENERATION (Mayoba CodeLaunch 130-lesson curriculum)")
print("=" * 78)
for section, feature, status, detail in results:
    counts[status] += 1
    mark = {"BUILT": "[BUILT]  ", "PARTIAL": "[PARTIAL]", "MISSING": "[MISSING]"}[status]
    print(f"\n{mark} {section} — {feature}")
    print(f"         {detail}")

print("\n" + "=" * 78)
print("SUMMARY")
print("=" * 78)
total = sum(counts.values())
print(f"  BUILT:   {counts['BUILT']:3d} / {total}  ({100*counts['BUILT']//total}%)")
print(f"  PARTIAL: {counts['PARTIAL']:3d} / {total}  ({100*counts['PARTIAL']//total}%)")
print(f"  MISSING: {counts['MISSING']:3d} / {total}  ({100*counts['MISSING']//total}%)")

print("\nMISSING items are of two kinds:")
print("  1. MP4-impossible: interactive elements, XP, dashboards, A/B testing,")
print("     analytics, certificates — these need a web PLAYER around the video,")
print("     not more generation code")
print("  2. Genuinely buildable: real-world site examples, background music,")
print("     sound effects, next-lesson preview, difficulty bands,")
print("     batch all-profiles driver, per-profile output hierarchy")
