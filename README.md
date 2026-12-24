# Mayoba CodeLaunch — AI Video Generation Engine

An automated video production engine that turns lesson manuscripts (`.docx`) into fully narrated, animated `.mp4` lesson videos. Built for the Mayoba CodeLaunch 130-lesson coding curriculum.

---

## What it does

Feed it a lesson manuscript. It produces a narrated, animated lesson video with:

- Animated concept diagrams, code walkthroughs, browser demos, terminal sessions
- Voice narration via Microsoft Edge TTS (or offline Kokoro)
- Synchronized captions
- Adaptive visual design per teacher persona and learner style
- Quality report with silence %, motion continuity, and concept coverage checks

---

## System architecture

```
.docx manuscript
      │
      ▼
manuscript_ingest.py        ← parse DOCX into lesson_pack dict
      │
      ▼
manuscript_scene_builder.py ← build ScenePlan (21+ scenes: hook → explain → demo → practice → debug → recap)
      │
      ▼
design_orchestrator.py      ← stamp presentation contracts (source layer, teacher, learner, visual density)
      │
      ▼
desktop_lesson.py           ← generate step JSON for each scene (card types, terminal, VS Code, browser, whiteboard)
      │
      ▼
design_narration.py         ← shape narration to design beats, lock visual assignments
      │
      ▼
pipeline.py                 ← per-scene loop: TTS audio → pack_capture.cjs (Chromium render) → MP4 clip
      │
      ▼
video.py                    ← concat all clips → lesson.mp4
```

---

## Design system (five-pass compiler)

Every scene goes through `design_skills.py` + `adaptive_presentation.py`:

1. **Source understanding** — extract teaching role, evidence, visual route from scene text
2. **Design retrieval** — exact v118 scene → general subject player → v28 fallback
3. **Scene composition** — layout, density, surface per treatment (Basic / Detailed)
4. **Narration-motion sync** — animation beats tied to spoken explanation, pacing per learner style
5. **Quality gate** — grounding validation, placeholder detection, fallback warnings

### Source design layers (precedence order)

| Layer | File | When used |
|---|---|---|
| v118 | `visual_library/custom_designs/scene_visuals_v118.html` | Exact authored lesson/scene match |
| general_subject_v26 | `visual_library/custom_designs/general_scenes_subject_v26.html` | Subject-matched reusable scenes |
| general_basic_v26 | `visual_library/custom_designs/general_scenes_basic_v26.html` | Basic treatment fallback |
| v28 | `aivideo/designs_v28/studio_library.json` | Adaptive animated renderer |

---

## Studio UI

```bash
python -m uvicorn app:app --host 127.0.0.1 --port 8080
# open http://127.0.0.1:8080
```

The web UI lets you:
- Upload a `.docx` manuscript or paste lesson text
- Select teaching format, teacher persona, learner style, visual detail, theme
- Review the scene plan before rendering
- Watch the video and download quality report, scene plan, captions

---

## Requirements

- **Python 3.11** (64-bit)
- **FFmpeg** on PATH — `winget install Gyan.FFmpeg`
- **Google Chrome** — for Chromium frame capture via Playwright
- **Internet access** — for Edge TTS narration (Microsoft speech service)

```bash
pip install -r requirements.txt
playwright install chromium
```

---

## Configuration

Copy `.env.example` to `.env`:

```env
# TTS
AIVIDEO_TTS_ENGINE=edge_tts          # edge_tts | kokoro | espeak | mock
AIVIDEO_TTS_VOICE=en-US-AriaNeural   # any Microsoft Neural voice

# Optional: Claude-powered planning
ANTHROPIC_API_KEY=sk-ant-...

# Optional: local Qwen model planning (llama.cpp)
AIVIDEO_LOCAL_MODEL_PATH=models/Qwen3-0.6B-Q4_K_M.gguf

# Server
PORT=8080

# Limits
MAX_JOB_COST_USD=0.50
AIVIDEO_JOB_TIMEOUT_SECONDS=14400
AIVIDEO_JOB_MEMORY_MB=8192

# CI / offline testing
MOCK_LLM=0
```

---

## Generating a lesson video

### From the Studio UI

1. Start the server: `python -m uvicorn app:app --host 127.0.0.1 --port 8080`
2. Open `http://127.0.0.1:8080`
3. Go to **Create**, upload your `.docx` manuscript
4. Choose treatment (Detailed animated explainer), teacher persona, theme
5. Click **Review** to see the scene plan, then **Generate**
6. Monitor progress in **Jobs** — download the `.mp4` when complete

### From the CLI

```bash
python -m aivideo samples/lesson.txt -o output/my_lesson
```

### Manuscript video (direct API)

```bash
curl -X POST http://127.0.0.1:8080/api/manuscript/video \
  -F "file=@curriculum/manuscripts/L001.docx" \
  -F "voice=en-US-AriaNeural"
```

---

## Curriculum

Lesson manuscripts live in `curriculum/manuscripts/`. Metadata in `curriculum/CodeLaunch/`:

- `10_lesson_metadata.json` — lesson IDs, titles, deliverables for all 130 lessons
- `09_course_metadata.json` — course structure (CL01–CL09 + CAP)
- `CL01_*.docx` through `CL09_*.docx` — course documents

The engine reads manuscripts, validates them against metadata, and generates scene plans automatically.

---

## Teacher personas

| ID | Style |
|---|---|
| `guide` | Step-by-step, "we" language, simple metaphors |
| `mapper` | Complete map first, cross-lesson connections |
| `challenger` | Question before reveal, `[PAUSE]` prompts |
| `coach` | One point then immediate recall question |
| `storyteller` | Situation → concept → back to situation |

Each persona has distinct narration patterns, visual density, and motion pacing.

---

## Learner styles

The adaptive layer (`aivideo/adaptive/`) adjusts visual density, animation speed, narration cues, and diagram complexity for:

- `visual` — diagram-heavy, animated reveals
- `auditory` — extended narration, minimal motion
- `kinesthetic` — live coding, pause-and-try prompts
- `reading_writing` — annotated text, dense labels

---

## Visual routes

The scene compiler selects one of these routes per scene based on source content:

`source_native` · `tool_surface` · `worked_sequence` · `diagnostic_board` · `process_flow` · `comparison` · `diagram` · `timeline` · `equation_board` · `graph` · `fact_grid` · `practice` · `recap` · `orientation` · `text_board`

---

## Key modules

| File | Purpose |
|---|---|
| `aivideo/pipeline.py` | End-to-end build: ingest → plan → adapt → TTS → render → concat |
| `aivideo/manuscript_scene_builder.py` | `.docx` → ScenePlan with 21 scenes |
| `aivideo/desktop_lesson.py` | Scene role → step JSON for lesson_studio.html |
| `aivideo/design_skills.py` | Five-pass design compiler |
| `aivideo/adaptive_presentation.py` | Visual route selection, narration director |
| `aivideo/design_orchestrator.py` | Presentation contract stamping |
| `aivideo/source_design_bridge.py` | v118/general/v28 source resolution |
| `aivideo/visual_authoring.py` | HTML/SVG scene generation with stable IDs |
| `aivideo/design_template_library.py` | Template slot blanking + grounded fill |
| `aivideo/teaching_treatment.py` | Teaching format resolver |
| `aivideo/subject_library.py` | Subject profile + visual grammar detection |
| `aivideo/lesson_with_intro.py` | Opening sequence: title → objectives → deliverable |
| `aivideo/lesson_closing.py` | Recap + task closing scenes |
| `aivideo/tts.py` | TTS engine: Edge TTS → Kokoro → eSpeak → mock |
| `aivideo/pack_capture.cjs` | Chromium frame capture via Playwright |
| `aivideo/captions.py` | SRT/VTT caption generation |
| `aivideo/adaptive/scene_adapter.py` | Learner-profile scene transformation |
| `aivideo/local_design_model.py` | Local Qwen/llama.cpp structured planning |
| `aivideo/curriculum.py` | Curriculum library loader (manuscripts + metadata) |

---

## Visual assets

| Location | Contents |
|---|---|
| `visual_library/custom_designs/` | v118, v68, v41, general_subject_v26, general_basic_v26 HTML players |
| `visual_library/design_sources.json` | Active source layer manifest |
| `visual_library/authoring_vendor/` | Rough.js, anime.js, Caveat + Kalam fonts |
| `visual_library/twemoji-computing/` | Extracted Twemoji icons for code subjects |
| `aivideo/assets/music/stock/` | 8 background music tracks |
| `aivideo/assets/music/lesson_stock/` | 6 lesson-specific lofi tracks |
| `aivideo/designs_v28/` | v28 animated template library |
| `aivideo/designs_v22/` | v22 legacy templates |

---

## Design specifications

Detailed visual specs for all 130 lessons live in `designs/`:

| File | Covers |
|---|---|
| `PART_1_SHARED_SYSTEM.md` | Stage geometry, design tokens, integration contract |
| `PART_2_WEB_FOUNDATIONS_I.md` | L001–L010 (HTML, terminal, paths, browser/server) |
| `PART_3_CSS.md` | L011–L015 (box model, flexbox, grid, responsive) |
| `PART_4_DOM_EVENTS_GIT.md` | L016–L020 (DOM, events, git, DevTools) |
| `PART_5_PROGRAMMING_CORE.md` | L021–L030 (variables, loops, functions, scope) |
| `PART_6_PYTHON.md` | L041–L055 (Python fundamentals) |
| `PART_7_BACKEND.md` | L061–L075 (SQL, APIs, auth, FastAPI) |
| `PART_8_REACT_FULLSTACK.md` | L082–L098 (React, Next.js, state, CSR/SSR) |
| `PART_9_PROFESSIONAL.md` | L107–L120 (CI/CD, Docker, observability) |
| `PART_10_ADDITIONS_AND_UPGRADES.md` | venv, JOIN Venn, animation upgrades |
| `DESIGN_LIBRARY_MASTER.md` | Full 43-slot visual gap audit |

---

## Running tests

```bash
# All tests (uses mock TTS, no internet needed)
MOCK_LLM=1 python -m pytest tests/ -v

# Specific area
python -m pytest tests/test_adaptive_presentation.py -v
python -m pytest tests/test_source_design_bridge.py -v
python -m pytest tests/test_visual_authoring.py -v
```

---

## Voices (Edge TTS)

| Voice | Character |
|---|---|
| `en-US-AriaNeural` | Warm American female (default) |
| `en-US-JennyNeural` | Friendly American female |
| `en-US-GuyNeural` | Natural American male |
| `en-GB-SoniaNeural` | British female |
| `en-GB-RyanNeural` | British male |
| `en-AU-NatashaNeural` | Australian female |
| `en-IN-NeerjaNeural` | Indian female |

For offline narration, install Kokoro: `pip install kokoro soundfile misaki[en]` and place model files in `output/kokoro/`.

---

## Architecture decisions

See `DECISIONS.md`. Key choices:

- **Interleaved render loop** — TTS then render per scene immediately (not batch), for visible progress and no black-frame issues
- **SQLite job store** — zero-infrastructure persistence, upgradeable to Postgres
- **Port 8080** — port 8000 is in use on the development machine
- **Edge TTS as default** — no model download, natural speech, requires internet
- **Source-grounded design** — the compiler never invents labels, diagrams, or code; every visual element comes from scene source text

---

## Licenses

See `LICENSES.md` for all models, fonts, icon packs, and music.

Notable:
- Music: Mixkit Stock Music (free license) + independent lofi artists (credited in `aivideo/assets/music/MIXKIT_STOCK_MUSIC_CREDITS.md`)
- Icons: Tabler (MIT), Lucide (ISC), Bootstrap Icons (MIT), Twemoji (CC BY 4.0 graphics, MIT code)
- Fonts: JetBrains Mono (OFL), Caveat (OFL), Kalam (OFL)
- Rough.js (MIT), anime.js (MIT)
