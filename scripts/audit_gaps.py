"""Audit actual gaps between what we promise and what fires."""
import sys, re
sys.path.insert(0, ".")

from aivideo.adaptive.profiles import get_profile
from aivideo.adaptive.scene_adapter import SceneAdapter
from aivideo.planner import plan
from aivideo.desktop_lesson import desktop_steps

# Test 5 different lesson types that cover the 130-lesson curriculum
LESSONS = {
    "web_basics": (
        "HTML is the language of the web. The browser sends an HTTP request. "
        "The server responds with HTML. Tags define structure. "
        "Every tag must be opened and closed.",
        "How the Web Works"
    ),
    "javascript": (
        "JavaScript is a programming language that runs in the browser. "
        "Variables store data using let and const. "
        "Functions group reusable code. "
        "The DOM lets JavaScript change the page. "
        "addEventListener attaches behaviour to elements.",
        "JavaScript Fundamentals"
    ),
    "css_layout": (
        "CSS controls the visual presentation of HTML. "
        "Flexbox arranges items in a row or column. "
        "Grid creates two-dimensional layouts. "
        "The box model defines margin border padding and content. "
        "Media queries change styles at different screen sizes.",
        "CSS Layout"
    ),
    "git_workflow": (
        "Git tracks changes to your code over time. "
        "git init creates a new repository. "
        "git add stages files for a commit. "
        "git commit saves a snapshot with a message. "
        "git push uploads commits to GitHub.",
        "Git and Version Control"
    ),
    "python_basics": (
        "Python is a general purpose programming language. "
        "Variables are assigned with the equals sign. "
        "Loops repeat code with for and while. "
        "Functions are defined with the def keyword. "
        "Lists store multiple values in one variable.",
        "Python Fundamentals"
    ),
}

PROFILES_TO_TEST = [
    "visual_beginner",
    "auditory_beginner",
    "kinesthetic_beginner",
    "reading_beginner",
]

print("=" * 70)
print("GAP AUDIT: What each profile actually produces per lesson type")
print("=" * 70)

for lesson_key, (text, topic) in LESSONS.items():
    print(f"\n--- LESSON: {topic} ---")
    base = plan(text, topic=topic, fmt="deep_dive")
    
    for pname in PROFILES_TO_TEST:
        p = get_profile(pname)
        adapted = SceneAdapter(p).adapt(base)
        
        # Collect what lesson_studio windows fire
        windows_used = []
        narration_total = 0
        for s in adapted.scenes:
            if s.kind in ("quiz", "flashcard"):
                continue
            narration_total += len(s.narration)
            try:
                steps = desktop_steps(s)
                for step in steps:
                    win = step.get("win")
                    if win:
                        windows_used.append(win)
            except Exception as e:
                windows_used.append(f"ERROR:{e}")
        
        win_counts = {}
        for w in windows_used:
            win_counts[w] = win_counts.get(w, 0) + 1
        
        print(f"  {pname}: narration={narration_total}ch "
              f"scenes={len(adapted.scenes)} "
              f"windows={win_counts}")

print("\n\n" + "=" * 70)
print("WHAT LESSON_STUDIO.HTML CAN SHOW (actual windows)")
print("=" * 70)
WINDOW_MEANINGS = {
    "lb": "Lesson board (def/ex/how/sum/gp/dw/rec cards)",
    "wb": "Whiteboard (concept diagrams: css box model, flexbox, DOM, git, etc)",
    "tm": "Terminal (bash/ps/cmd/python — live typing)",
    "vs": "VS Code editor (live code typing)",
    "br": "Browser preview (HTML renders live)",
    "dt": "DevTools (console/elements/network panels)",
    "xw": "Tool window (Lighthouse, W3C validator, GitHub)",
    "fl": "Flashcard flip (front/back reveal)",
    "sc": "Score screen",
    "cb": "Code-build stepper",
    "xb": "Extended browser",
}
for win, meaning in WINDOW_MEANINGS.items():
    print(f"  '{win}': {meaning}")

print("\n\n" + "=" * 70)
print("WHAT ASSETS.PY CAN DRAW (slide panel diagrams)")
print("=" * 70)
ASSET_MEANINGS = {
    "process_flow":   "Steps in a sequence (numbered flow)",
    "cycle":          "Repeating loop (request-response, dev cycle)",
    "comparison":     "Side-by-side two options",
    "chart_bar":      "Bar chart from numeric data",
    "chart_line":     "Line chart from numeric data",
    "timeline":       "Events with dates",
    "concept_map":    "Central idea with connected concepts",
    "analogy_split":  "Familiar thing vs new thing (restaurant vs HTTP)",
    "statement":      "Bold single quote or key fact",
    "checklist":      "Tick list of items",
    "cause_effect":   "Causal chain (A leads to B leads to C)",
    "tree":           "Hierarchy (HTML DOM tree)",
    "annotated_body": "Diagram with labeled regions",
    "atom_orbital":   "Atom diagram for science topics",
}
for vtype, meaning in ASSET_MEANINGS.items():
    print(f"  {vtype}: {meaning}")

print("\n\n" + "=" * 70)
print("TEACHER STYLES — HOW THEY DIFFER")
print("=" * 70)
TEACHER_SUMMARY = {
    "guide": {
        "voice": "af_heart (warm female) speed=0.9x",
        "person": "we (collaborative)",
        "vocab": "plain language, max 14 words/sentence",
        "opening": "Hi, I am your Guide. We will go one small step at a time.",
        "structure": "bottom_up (build from foundations)",
        "scaffolding": "full_then_fade (maximum support, gradually removed)",
        "step_size": "small",
        "recall_every": "every 2 chunks",
        "recall_difficulty": "easy",
        "preferred_visuals": "process_flow, procedure_stepper, animated_scene",
        "review_days": [1, 3, 7, 21],
        "best_for": "Complete beginners. Never assumes prior knowledge.",
    },
    "mapper": {
        "voice": "bf_emma (British female) speed=1.0x",
        "person": "you (direct)",
        "vocab": "standard, max 18 words/sentence",
        "opening": "I am your Mapper. First we will look at what you know, then connect each new idea.",
        "structure": "map_first (see the whole, then zoom in)",
        "scaffolding": "partial",
        "step_size": "normal",
        "recall_every": "every 3 chunks",
        "recall_difficulty": "medium",
        "preferred_visuals": "step_through_diagram, analogy_map, cycle, comparison",
        "review_days": [1, 3, 7, 21],
        "best_for": "Learners who need to see how everything connects before details.",
    },
    "challenger": {
        "voice": "am_michael (American male) speed=1.08x",
        "person": "you (direct)",
        "vocab": "technical precise, max 20 words/sentence",
        "opening": "I am your Challenger. I will ask before I explain, so you think first.",
        "structure": "top_down (problem first, explanation after)",
        "scaffolding": "problem_first (no hints until attempt)",
        "step_size": "large",
        "recall_every": "every 3 chunks",
        "recall_difficulty": "hard",
        "preferred_visuals": "predict_then_reveal, before_after, myth_vs_fact, chart",
        "review_days": [2, 5, 12, 30],
        "best_for": "Learners who learn by being challenged. Predict-then-reveal.",
    },
    "coach": {
        "voice": "bm_george (British male) speed=1.12x",
        "person": "you (direct)",
        "vocab": "standard, max 14 words/sentence",
        "opening": "I am your Coach. We will focus on what matters most.",
        "structure": "top_down (most important first)",
        "scaffolding": "partial",
        "step_size": "normal",
        "recall_every": "every chunk (highest frequency)",
        "recall_difficulty": "medium",
        "preferred_visuals": "definition, flashcards, quiz, recap, table",
        "review_days": [1, 3, 7, 14],
        "best_for": "Deadline-driven learners. Highest recall frequency.",
    },
    "storyteller": {
        "voice": "bf_emma (British female) speed=0.97x",
        "person": "neutral (story narration)",
        "vocab": "standard, max 20 words/sentence",
        "opening": "I am your Storyteller. We will start with a story and a question.",
        "structure": "story_first (situation, then concept name)",
        "scaffolding": "partial",
        "step_size": "normal",
        "recall_every": "every 3 chunks",
        "recall_difficulty": "easy",
        "preferred_visuals": "story_scene, animated_scene, analogy_split, hook, callout_zoom",
        "review_days": [1, 3, 7, 21],
        "best_for": "Learners who connect through narrative and context.",
    },
}
for tid, info in TEACHER_SUMMARY.items():
    print(f"\n{tid.upper()}")
    for k, v in info.items():
        print(f"  {k}: {v}")

print("\n\n" + "=" * 70)
print("HONEST GAP ANALYSIS")
print("=" * 70)
gaps = [
    ("NARRATION CONTENT", "PARTIAL",
     "SceneAdapter expands/condenses narration but uses generic phrases "
     "('Think about how this connects', 'Follow along'). "
     "It does NOT rewrite content using Claude or the teacher persona. "
     "Auditory learners get longer narration but not richer analogies per topic."),

    ("TEACHER + ADAPTIVE PROFILE COMBINATION", "WORKING",
     "The pipeline stamps the selected teacher and the learner style onto "
     "each scene. The v18 design dispatcher then selects the matching "
     "teacher-by-learner beat script; a teacher-only job defaults to the "
     "visual script and an adaptive job defaults to the Guide persona."),

    ("LESSON_STUDIO HTML DESIGNS USED", "PARTIAL",
     "24 window types exist in lesson_studio.html. "
     "Adaptive dispatcher only directs to: wb (whiteboard), lb (lesson board), "
     "tm (terminal), vs (VS Code). "
     "It does NOT use: br (browser), dt (DevTools), xw (tool window), "
     "fl (flashcard flip), design-vscode hero, design-paths hero, "
     "countdown hero, design-split hero. "
     "These rich designs only fire via the manuscript/curriculum path, "
     "not through the adaptive planner."),

    ("ASSETS.PY DIAGRAM SELECTION", "PARTIAL",
     "choose_visual_spec picks from 14 types using keyword heuristics. "
     "Adaptive hints add 3 overrides: concept_map (visual), "
     "checklist (reading), process_flow (kinesthetic+code). "
     "11 types (chart_line, timeline, analogy_split, etc.) are never "
     "selected by the adaptive layer directly — they depend on the "
     "existing keyword heuristic firing first."),

    ("TTS SPEED", "WORKING",
     "adaptive_tts_speed is stamped on scenes and pipeline.py reads it. "
     "auditory_beginner gets 0.85x, kinesthetic_advanced gets 1.15x. "
     "Pause hold (3s silence) works for kinesthetic high-pause profiles."),

    ("ANIMATED FRAME OVERLAYS", "WORKING",
     "renderer.py fires _apply_adaptive_animated_overlays on every frame. "
     "Kinesthetic: pulsing pause banner at 70% through scene. "
     "All profiles: learner badge in top-right corner. "
     "These are real animated pixel changes in the final MP4."),

    ("SLIDE STATIC OVERLAYS", "WORKING",
     "slides.py fires _apply_adaptive_overlays on static preview frames. "
     "Kinesthetic: pause banner. Visual: colour-coded bullet numbers. "
     "Reading: annotation strip. All: learner badge."),

    ("130-LESSON COVERAGE", "DEPENDS ON MANUSCRIPT",
     "Without .docx manuscripts in aivideo/manuscripts/, the system uses "
     "the rules-based planner (plan_deep_dive etc.) which produces generic "
     "5-8 scene plans. The rich 20+ scene manuscript path with beat-matched "
     "visuals, browser captures, DevTools, and VS Code tours "
     "ONLY fires when a manuscript .docx is provided. "
     "With manuscripts: full coverage. Without: generic but functional."),

    ("KNOWLEDGE CHECKS (QUIZZES)", "WORKING BUT GENERIC",
     "SceneAdapter inserts quiz scenes after every bullets scene for beginners. "
     "Questions are auto-generated from scene.takeaway. "
     "They are real quiz scenes rendered by the existing QuizRenderer. "
     "Content quality depends on the planner's takeaway quality."),
]

for name, status, detail in gaps:
    print(f"\n[{status}] {name}")
    print(f"  {detail}")
