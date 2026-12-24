# Mayoba CodeLaunch — AI Video Generation Engine

An automated video production engine that turns lesson manuscripts (`.docx`) into fully narrated, animated `.mp4` lesson videos for the Mayoba CodeLaunch 130-lesson coding curriculum.

---

## Quick start

```bash
pip install -r requirements.txt
playwright install chromium
# copy .env.example to .env and fill in your settings

python -m uvicorn app:app --host 127.0.0.1 --port 8080
# open http://127.0.0.1:8080
```

---

## How the engine works — end to end

You give it a `.docx` lesson manuscript. It does this:

```
.docx manuscript
      │
      ▼
1. INGEST (manuscript_ingest.py)
   Parse DOCX into a lesson_pack dict:
   lesson_id, title, learning_outcomes, teaching_script
   (hook, concepts, demo commands, guided steps, debug scenarios, recap)
      │
      ▼
2. SCENE BUILDER (manuscript_scene_builder.py)
   Convert lesson_pack → ScenePlan: an ordered list of Scene objects.
   21 scenes for a standard lesson:
     S01 hook/title → S02-S05 explain concepts → S06-S10 command demos
     → S11-S15 guided practice → S16-S18 debug → S19 recap → S20 task
   Each Scene has: title, teaching_role, narration, visual dict
      │
      ▼
3. OPENING BUILDER (lesson_with_intro.py)
   Prepend 3 reusable scenes: welcome card → learning objectives → deliverable
   These pull from the general design library (not lesson-specific art).
      │
      ▼
4. DESIGN RESOLUTION (design_orchestrator.py + source_design_bridge.py)
   For each scene, find the best matching visual design:
     → Exact v118 authored scene for this lesson/scene ID?  Use it.
     → Subject-matched general scene?  Use it.
     → Basic general scene?  Use it.
     → No match?  Fall back to v28 animated renderer.
   Stamp a PresentationContract onto every scene recording:
   source_layer, visual_density, illustration_level, animation_profile,
   narration_variant, pace_scale, hold_scale
      │
      ▼
5. STEP GENERATION (desktop_lesson.py)
   Convert each scene's teaching_role + content into a step list:
   [ {card: "def", title: "...", body: "..."}, {run: "mkdir my-site"}, ... ]
   This is the JSON that lesson_studio.html executes in Chromium.
      │
      ▼
6. ADAPTIVE PASS (adaptive/scene_adapter.py)
   If a learner profile is set, adjust scenes:
   - visual learner → richer diagrams, more animated reveals
   - auditory → extend narration, reduce motion
   - kinesthetic → add pause-and-try prompts, prefer live code
   - reading/writing → annotated text, dense labels, slower pace
   Also applies difficulty scaling per lesson_id.
      │
      ▼
7. NARRATION DIRECTOR (adaptive_presentation.py)
   For each scene: select visual route, compile VisualContract,
   shape narration with teacher-persona cues.
   Routes: source_native · tool_surface · worked_sequence · diagnostic_board
           process_flow · comparison · diagram · timeline · equation_board
           graph · fact_grid · practice · recap · orientation · text_board
      │
      ▼
8. TTS (tts.py)  — per scene, interleaved with render
   Send narration text → Microsoft Edge TTS → .wav audio file
   Fallback chain: Edge TTS → Kokoro (offline) → eSpeak → mock
      │
      ▼
9. CHROMIUM RENDER (pack_capture.cjs via Playwright)
   Open lesson_studio.html in headless Chromium.
   Load the scene's step JSON.
   Rehearsal pass: measure total animation time per beat.
   Capture pass: record frames at the correct rate → .mp4 clip per scene.
      │
      ▼
10. CONCAT (video.py)
    Join all scene clips → lesson.mp4
    Apply loudness normalisation (-16.5 LUFS)
    Generate captions (.srt / .vtt)
    Write quality report (silence %, motion continuity, concept coverage)
```

---

## All settings explained

### Teaching format

Controls the overall lesson structure — how long, how deep, and how visual.

| Setting | What it does |
|---|---|
| **Quick Explanation** | Short brief-style lesson. Minimal scenes, 5–8 minutes. Good for concept overviews. Uses basic visual design (no authored illustrations). |
| **Detailed Text Lesson** | Full deep-dive lesson with extended narration. Text-first presentation. No animated custom illustrations — uses text boards and subject designs. |
| **Visual Summary** | Short visual lesson. Brief narration, diagram-heavy. Uses the general subject design player. Good for recap or overview videos. |
| **Animated Explainer** | Full production lesson (default for manuscripts). Long, deep narration. Uses authored v118 illustrations, animated diagrams, full five-pass design compiler. This is the main mode for CodeLaunch lessons. |

---

### Teacher persona

Controls how the narration is written and delivered — the voice, tone, and teaching approach.

| Persona | Narration style | When to use |
|---|---|---|
| **Guide** (default) | Step-by-step, "we" language, simple metaphors. Checks in between steps. | Most lessons, beginners. |
| **Mapper** | Shows the full picture first, then zooms in. Connects every concept back to the wider curriculum ("you'll see this again in L034…"). | When learners need context, overview-first teaching. |
| **Challenger** | Poses a question before revealing the answer. Narration includes `[PAUSE]` beats — the learner is prompted to predict before seeing the result. | Active recall, intermediate learners who benefit from being challenged. |
| **Coach** | One tight point followed by an immediate quiz or recall question. Fast-paced. | Drilling, knowledge checks, advanced learners. |
| **Storyteller** | Opens with a real-world situation, names the concept, returns to the situation. Uses analogies (restaurant for HTTP, gift box for box model, building site for Git). | Concepts that feel abstract without grounding in a familiar context. |

The persona does not change the lesson facts — only the narration shape, pace, and cues.

---

### Learner style (adaptive layer)

When a learner profile is set, the adaptive pass reshapes scenes before rendering.

| Style | What changes in the video |
|---|---|
| **Visual** | Richer diagrams, more animated reveals, higher visual density. Icons and diagrams are prioritised over text boards. |
| **Auditory** | Extended narration with more explanation per concept. Animation is slowed or reduced so it doesn't compete with the voice. Analogies injected. |
| **Kinesthetic** | Live code typing preferred over static code slides. Pause-and-try prompts added after demonstrations. Quiz scenes inserted. |
| **Reading/Writing** | Dense annotated text. Code and definitions shown as labelled text surfaces. Animations quieter. Pacing slower to allow reading. |

---

### Skill level

Adjusts scaffolding — how much the engine assumes the learner already knows.

| Level | Effect |
|---|---|
| **Beginner** | Maximum scaffolding. High repetition (key concepts restated). Moderate pausing. Quiz scenes included. Full narration on every step. |
| **Intermediate** | Moderate scaffolding. Normal repetition and pacing. |
| **Advanced** | Minimal scaffolding. Low repetition. Fast pace. Pause prompts reduced. Assumes prior context. |

---

### Pace preference

Controls TTS speaking rate and scene duration.

| Pace | TTS speed | Scene length |
|---|---|---|
| **Slow** | 0.85× | 1.3× longer |
| **Moderate** (default) | 1.0× | 1.0× |
| **Fast** | 1.15× | 0.75× shorter |

---

### Visual detail

Controls which design layer is used.

| Setting | What it does |
|---|---|
| **Basic** | Uses the basic general scene player only. No authored v118 illustrations. Faster to render. Good for drafts or text-only lessons. |
| **Detailed** (default) | Uses authored v118 scenes when an exact match exists, falls back to subject-general player, then v28. Enables the full five-pass design compiler. Required for Animated Explainer production. |

---

### Theme

Controls the visual colour scheme of all scenes.

| Theme | Effect |
|---|---|
| **Auto** (default) | Respects the learner's OS dark/light preference. |
| **Light** | White backgrounds, dark text. Good for projected presentations. |
| **Dark** | Dark backgrounds, light text. Better for screen viewing. |

---

### Output format (what gets generated)

You can select one or more outputs per job. Selecting multiple outputs at once is supported — for example video + flashcards + quiz in a single run.

**Important:** selecting any output *without* video still runs the full scene plan, adaptive pass, and narration director — it just skips TTS and Chromium rendering. The structured content in every output is properly adapted to teacher persona and learner style.

| Output | What you get | Files produced |
|---|---|---|
| **Video** | Full narrated `.mp4` with animated scenes, captions, and quality report. | `lesson.mp4`, `lesson.srt`, `lesson.vtt`, `qa_report.json` |
| **Audio explanation** | Complete narration audio stitched from all scenes, plus a plain text script. | `audio_overview.wav`, `audio_script.txt` |
| **Study guide** | Structured lesson summary per concept — explanation, key points, takeaway. Editable directly in the browser. | `study_guide.html`, `study_guide.md` |
| **Flashcards** | Flip-card Q&A per concept, generated from scene questions and takeaways. Editable in the browser. | `flashcards.html`, `flashcards.json` |
| **Quiz** | Multiple-choice and short-answer questions, one per concept scene. Editable in the browser. | `quiz.html`, `quiz.json` |
| **Visual summary** | Concept map of all lesson nodes and their connections, plus a rendered mindmap image. | `visual_summary.json`, `visual_summary.png` |
| **Slides** | Editable HTML slide deck, one slide per scene. Editable in the browser. | `slides.html` |
| **Infographic** | High-density single-frame overview image of the full lesson. | `infographic.png` |

The HTML outputs (`study_guide.html`, `flashcards.html`, `quiz.html`, `slides.html`) are all editable in the browser — click any text to change it, then click **Save edited copy** to download the modified file.

The JSON outputs (`flashcards.json`, `quiz.json`) follow a stable schema so they can be imported into other tools (Anki, LMS platforms, etc.).

---

### TTS voice

Which voice reads the narration. All are Microsoft Neural voices (require internet).

| Voice | Character |
|---|---|
| `en-US-AriaNeural` | Warm American female (default) |
| `en-US-JennyNeural` | Friendly American female |
| `en-US-GuyNeural` | Natural American male |
| `en-GB-SoniaNeural` | British female |
| `en-GB-RyanNeural` | British male |
| `en-AU-NatashaNeural` | Australian female |
| `en-IN-NeerjaNeural` | Indian female |

For offline narration: install Kokoro (`pip install kokoro soundfile misaki[en]`), place model files in `output/kokoro/`, and set `AIVIDEO_TTS_ENGINE=kokoro`.

---

### Planning mode

Controls how the scene plan is built.

| Mode | What it does |
|---|---|
| **Manuscript** (default for `.docx` uploads) | Reads the structured lesson manuscript directly. Deterministic — produces the same scene plan from the same manuscript every time. No AI model needed. |
| **Basic** | Rule-based local planner. Groups source text into scenes by structure (headings, bullets, etc.). Works offline. |
| **Local AI** | Uses the bundled Qwen3-0.6B GGUF through llama.cpp (loopback only). Proposes a bounded edit plan. Requires the model file in `models/`. Slow on CPU — plan to run on a faster machine. |
| **Cloud (Claude)** | Uses Anthropic Claude for scene planning. Requires `ANTHROPIC_API_KEY`. Sends source text to Anthropic's API. Most capable but costs money. |

---

## Manuscript structure

The engine reads `.docx` files with a strict heading structure. Every section must be present with the exact heading name shown. The ingestor (`manuscript_ingest.py`) walks every paragraph and assigns it to a section by heading style.

```
Lesson ID:          L001
Title:              How the Web Works, VS Code, Files & Terminal
Lesson purpose:     (1–3 sentences — why this lesson matters)
Learning outcomes:  (bulleted list — what the learner can do after)
Lesson deliverable: (one sentence — the hands-on task they complete)

PART A — HOOK
  Hook content and lesson entry point

PART B — CONCEPTS
  Concept 1: (name)
    Definition:
    Example:
    Why it matters:
  Concept 2: ...

PART C — DEMONSTRATION
  Commands or worked examples with expected output

PART D — GUIDED PRACTICE
  Step 1: (instruction)
  Step 2: ...

PART E — DEBUG SCENARIO
  Scenario: (what goes wrong)
  Evidence: (what the learner sees)
  Fix: (what to do)
  Retest: (how to confirm it's fixed)

PART F — KNOWLEDGE CHECK
  Question: (multiple-choice question)
  Options: A) ... B) ... C) ... D) ...
  Answer: (correct option)

PART G — RECAP
  (Summary sentences)

Glossary:
  term: definition
  ...
```

Missing sections fall back to generated content. The ingestor strips instructor-speak patterns ("ask the learner", "expected output:", "predict before") automatically.

---

## Scene card types

Each scene is rendered as one of these card types inside `lesson_studio.html`:

| Card key | What it shows | Used for |
|---|---|---|
| `def` | Definition card — term + explanation | Concept introduction |
| `how` | Numbered steps | Procedures, setup instructions |
| `ex` | Worked example with code or output | Demonstrations |
| `demo` | Demo walkthrough rows | Command sequences |
| `rec` | Recap running summary | End-of-lesson summary |
| `task` | Independent task card | Lesson deliverable |
| `gp` | Guided practice checklist | Step-by-step practising |
| `dw` | Debug workflow — Failure, Evidence, Fix, Retest rows | Debug scenarios |
| `dbg` | Numbered debug record | Debug tracking |
| `q` | Multiple-choice question with countdown timer | Knowledge check |
| `out` | Learning outcomes list | Lesson objectives |
| `hook` | Lesson hook + deliverable preview | Opening |
| `cmp` | Comparison / wrong-vs-right | Misconception correction |
| `tb` | Table | Reference data |
| `fm` | Formula card | Equations |
| `sum` | Summary with checkmarks | Section summaries |

In addition to cards, scenes can render live windows:

| Window | What it shows |
|---|---|
| `win:"vs"` | VS Code editor with syntax-highlighted code |
| `win:"tm"` | Terminal (bash / PowerShell / Python / cmd) with typed commands |
| `win:"br"` | Browser window (static or live responsive) |
| `win:"wb"` | Whiteboard with animated diagrams |
| `win:"dt"` | Chrome DevTools (Elements / Console / Network tabs) |
| `win:"xw"` | Tool windows (Explorer, Git, GitHub, Lighthouse, Validator) |

---

## Learner profile presets

12 named presets can be passed directly by name. Each combines learning style + skill level + pace:

| Preset name | Style | Skill | Pace |
|---|---|---|---|
| `visual_beginner` | Visual | Beginner | Moderate |
| `visual_intermediate` | Visual | Intermediate | Moderate |
| `visual_advanced` | Visual | Advanced | Fast |
| `auditory_beginner` | Auditory | Beginner | Slow |
| `auditory_intermediate` | Auditory | Intermediate | Moderate |
| `auditory_advanced` | Auditory | Advanced | Moderate |
| `kinesthetic_beginner` | Kinesthetic | Beginner | Moderate |
| `kinesthetic_intermediate` | Kinesthetic | Intermediate | Moderate |
| `kinesthetic_advanced` | Kinesthetic | Advanced | Fast |
| `reading_beginner` | Reading/Writing | Beginner | Slow |
| `reading_intermediate` | Reading/Writing | Intermediate | Moderate |
| `reading_advanced` | Reading/Writing | Advanced | Fast |
| `visual_kinesthetic_beginner` | Visual 60% + Kinesthetic 40% | Beginner | Moderate |

Blended profiles mix two styles with explicit ratios. You can also build a custom profile:

```python
from aivideo.adaptive.profiles import LearnerProfile
profile = LearnerProfile(
    learning_style="visual",
    skill_level="intermediate",
    pace_preference="fast",
    prefer_animations=True,
    prefer_quizzes=False,
    pause_frequency="minimal",
    repetition_level="low",
)
```

---

## Review before generating

Before committing to a full render, you can request a preview-only pass. The engine runs the full scene plan, adaptive pass, and narration director — but stops before TTS and Chromium. It returns:

- The complete scene plan with titles, narration, and visual routes
- The teaching treatment (format, visual detail, theme)
- The selected teacher persona
- Gallery images where available

In the Studio UI, click **Review** to see this before clicking **Generate**. The reviewed plan is attached to the job so rendering uses exactly the same plan you approved.

---

## Quality report

Every video job writes `qa_report.json`. It checks:

| Check | Pass threshold |
|---|---|
| Silence % | 4–12% of total audio duration |
| Scene length | Each scene 5–120 seconds |
| Concept coverage | Every manuscript concept mentioned in at least one explain scene |
| Visual variety | No 3 consecutive scenes with the same visual type |
| Changed pixel share | > 0 per animated scene (confirms animation ran) |
| Continuous motion | True for all animated scenes |
| Source ledger complete | Every manuscript sentence accounted for |

A job marked **Needs review** still produces a watchable video — it means at least one check didn't pass threshold. Read the quality report and watch the video before using it.

---

## Job system

Jobs are stored in SQLite (`output/jobs.db`). Each job has:

- **Checkpoint file** (`render_checkpoint.json`) — saves each scene's clip, audio, and fingerprint as it completes. If a render crashes mid-way, restarting the same job skips already-rendered scenes.
- **Stage record** — every pipeline stage (ingest, planning, TTS, render, QA) is recorded with status `ok` / `degraded` / `failed`.
- **Cost log** (`cost_log.json`) — tracks cloud API spend per job, capped by `MAX_JOB_COST_USD`.
- **Queue** — jobs run one at a time to limit memory pressure. Additional submitted jobs wait in the queue.

Output files per job are written to `output/jobs/<job_id>/`:

```
lesson.mp4              final video
lesson.srt              captions
lesson.vtt              captions (WebVTT)
audio/                  per-scene .wav files
clips/                  per-scene .mp4 clips
slides/                 per-scene preview PNGs
learning_workspace/     study guide, flashcards, quiz, visual summary
transcript.txt          plain narration text
scene_plan.json         full scene plan
presentation_contracts.json  per-scene design contracts
source_design_report.json    design layer resolution results
curriculum_review.json  concept coverage report
qa_report.json          quality checks
cost_log.json           API spend
teaching_treatment.json  format/persona/theme used
```

---

## Design library — adding custom scenes

The engine resolves scenes through three HTML player files in `visual_library/custom_designs/`. To add your own designed scenes:

1. Create an HTML file following the v118 or general-player scene contract
2. Copy it to `visual_library/custom_designs/my_design.html`
3. Add an entry to `visual_library/design_sources.json`:
   ```json
   { "layer": "v68", "path": "visual_library/custom_designs/my_design.html", "active": true }
   ```
4. Scene IDs must follow the `L###-S##` format (e.g. `L001-S06`)
5. Restart the server — the source catalog is rebuilt automatically

The **Scene Design Playground** at `http://127.0.0.1:8080/design-playground` lets you preview how the design compiler routes any source text — paste a lesson sentence, and it shows the detected subject, visual route, design selection, and any warnings.

---

## Curriculum — batch generation

The 130-lesson curriculum is stored in `curriculum/CodeLaunch/`:

- `10_lesson_metadata.json` — lesson IDs, titles, deliverables for all 130 lessons
- `09_course_metadata.json` — course structure (CL01 Web Foundations → CL09 Capstone)
- `CL01_*.docx` through `CL09_*.docx` — course documents with all lesson briefs

To generate a batch from a multi-lesson DOCX:
1. Upload a DOCX with numbered headings (`Lesson 1: HTML Structure`, etc.) in the Studio UI
2. Set the lesson count
3. The engine queues one video per lesson and processes them sequentially

The curriculum API (`/api/curriculum/lesson`) returns the full lesson pack for any lesson ID, including the brief, learning outcomes, checkpoints, and worked examples drawn from the course documents.

---

## Environment variables

```env
# TTS engine
AIVIDEO_TTS_ENGINE=edge_tts        # edge_tts | kokoro | espeak | mock
AIVIDEO_TTS_VOICE=en-US-AriaNeural # any Microsoft Neural voice name

# Optional: Claude-powered planning
ANTHROPIC_API_KEY=sk-ant-...

# Optional: local Qwen model planning (llama.cpp)
AIVIDEO_LOCAL_MODEL_PATH=models/Qwen3-0.6B-Q4_K_M.gguf
AIVIDEO_LLAMA_SERVER=tools/llama.cpp/bin/llama-server.exe
AIVIDEO_LOCAL_MODEL_URL=http://127.0.0.1:11435  # loopback only

# Optional: Ollama local planning
AIVIDEO_LOCAL_RUNTIME=ollama
AIVIDEO_LOCAL_MODEL=qwen3-0.6b-q4_k_m

# Source design overrides (usually not needed)
AIVIDEO_V68_SOURCE=path/to/scene_visuals_v118.html
AIVIDEO_GENERAL_SUBJECT_SOURCE=path/to/general_scenes_subject_v26.html
AIVIDEO_GENERAL_BASIC_SOURCE=path/to/general_scenes_basic_v26.html

# Server
PORT=8080

# Safety limits
MAX_JOB_COST_USD=0.50          # cloud API cost cap per job
AIVIDEO_JOB_TIMEOUT_SECONDS=14400  # max render time (4 hours)
AIVIDEO_JOB_MEMORY_MB=8192     # RSS memory limit checked at render checkpoints

# Strict mode (stops on any degraded stage)
AIVIDEO_STRICT=1

# Testing/CI
MOCK_LLM=0                     # set 1 to skip real LLM calls in tests
AIVIDEO_ENV=test               # enables mock narration (silent tones)
```

---

## Project structure

```
aivideo/              Core engine package (145+ Python modules)
  pipeline.py         End-to-end build orchestrator
  manuscript_*.py     Manuscript ingestion and scene building
  desktop_lesson.py   Scene role → Chromium step JSON
  design_*.py         Design compiler, orchestrator, registry, grammar
  adaptive_*.py       Adaptive presentation compiler
  source_design_*.py  Source design layer resolution
  visual_authoring.py HTML/SVG scene generation
  teaching_*.py       Teacher persona, treatment, speech
  adaptive/           Learner profile, scene adapter, difficulty scaling
  teacher/            Teacher profile definitions and persona files
  ingest/             Source text chunking
  understand/         Content analysis
  storyboard/         Scene planning
  qa/                 Quality analysis
  pack_capture.cjs    Chromium frame capture (Node.js)

curriculum/           Lesson manuscripts and metadata
  CodeLaunch/         All 130 lesson metadata + course .docx files
  manuscripts/        Uploaded/active manuscripts

visual_library/       Design assets
  custom_designs/     HTML player files (v118, general_subject_v26, general_basic_v26)
  design_sources.json Active source layer manifest
  authoring_vendor/   Rough.js, anime.js, fonts
  twemoji-computing/  Code subject icons

aivideo/assets/music/ Background music tracks
aivideo/designs_v28/  v28 animated template library
designs/              Visual design specifications (PART_1 through PART_10)

static/               Web UI (index.html, curriculum.html)
app.py                FastAPI server
tests/                Test suite
scripts/              Audit and preview utilities
tools/                Build tools (visual pack, music plan)
```

---

## Running tests

```bash
# All tests (mock TTS, no internet needed)
MOCK_LLM=1 python -m pytest tests/ -v

# Key module tests
python -m pytest tests/test_adaptive_presentation.py -v
python -m pytest tests/test_source_design_bridge.py -v
python -m pytest tests/test_visual_authoring.py -v
python -m pytest tests/test_teaching_treatment.py -v
```

---

## Architecture decisions

See `DECISIONS.md`. Key choices:

| Decision | Why |
|---|---|
| Interleaved render loop (TTS then render per scene) | Visible progress; avoids black-frame issue from batch rendering |
| SQLite job store | Zero infrastructure on dev machine; SQLAlchemy means Postgres swap is one config line |
| Port 8080 | Port 8000 is in use by another service |
| Edge TTS as default | No model download, natural speech; internet required |
| Source-grounded design | The compiler never invents labels, diagrams, or code — every visual element comes from scene source text |
| Soft reset on junk files | node_modules, release ZIPs, binary tools excluded from git via .gitignore |

---

## Licenses

See `LICENSES.md`.

- **Music**: Mixkit Stock Music (free license) + independent lofi artists (`aivideo/assets/music/MIXKIT_STOCK_MUSIC_CREDITS.md`)
- **Icons**: Tabler (MIT), Lucide (ISC), Bootstrap Icons (MIT), Twemoji (CC BY 4.0 graphics, MIT code)
- **Fonts**: JetBrains Mono (OFL), Caveat (OFL), Kalam (OFL)
- **JS**: Rough.js (MIT), anime.js (MIT)
- **Maps**: Natural Earth 1:110m (public domain)
