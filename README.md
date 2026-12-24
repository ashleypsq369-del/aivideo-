# aivideo Studio

## Review before generation

The **Review, then generate** button first builds the narration and visual route for the selected source and settings. The review dialog shows each scene's narration, selected design route, and captured gallery image when available. It displays still design images only; no audio or animation is rendered during review. Choose **Keep editing** to return to settings, or **Generate this production** to start rendering. The reviewed plan is attached to the job when generation begins.


An intelligent video generator that turns lesson text into a narrated explainer video with animated diagrams, charts, mind maps, flashcards, quizzes and a full HTML report.

## What is built

### Intelligent pipeline (M0–M3)

| Stage | File | What it does |
|---|---|---|
| Ingest | `aivideo/ingest/chunker.py` | Splits txt/pdf/docx/url into stable chunks with IDs |
| Understand | `aivideo/understand/analyze.py` | Extracts concepts, facts, misconceptions, teaching arc |
| Creative | `aivideo/creative/analogies.py` | Generates analogies (diverge→map→score→converge→critique) |
| Visual choice | `aivideo/creative/visual_chooser.py` | Maps content to 1 of 14 visual types by rules |
| Storyboard | `aivideo/storyboard/planner.py` | Builds validated scene plan with beats and grounding |

### Visual engine (14 diagram types)

`aivideo/assets.py` — all drawn with Pillow, no external dependencies:

`process_flow` · `cycle` · `comparison` · `chart_bar` · `chart_line` · `timeline` · `concept_map` · `analogy_split` · `statement` · `checklist` · `cause_effect` · `tree` · `annotated_body` · `atom_orbital`

### Slide renderer

`aivideo/slides.py` — two-column layout (text left 0–1005px, diagram right 1020–1900px), 4 visual styles (auto/dark, classic/light, whiteboard, kawaii), 1920×1080 PNG.

### Animation

`aivideo/animator.py` — MoviePy animated clips per scene type (title slides in, bullets stagger, quiz options fly, summary confetti, flashcard flip). Falls back to static FFmpeg path if MoviePy unavailable.

### Voice (natural speech)

`aivideo/tts.py` — priority chain:
1. **edge-tts** (Microsoft Neural — default, no model download, requires internet)
2. **Kokoro-82M** (offline, `pip install kokoro soundfile misaki[en]`)
3. **eSpeak** (robotic fallback)
4. **mock** (silent tones — test only)

### Studio UI

`app.py` + `static/index.html` — FastAPI backend, 3-panel UI with:
- Customise modal (format, length, visual style, animation quality, voice selector, focus prompt)
- Video player with clickable timeline
- Scenes, Flashcards, Quiz, Mind Map, Infographic, Report tabs
- Download panel

### Database

`aivideo/db.py` — SQLite job store (upgradeable to Postgres). Every generated video is indexed for history and analysis.

## Run it

```bash
# Install
pip install -r requirements.txt
# also needs ffmpeg on PATH: winget install Gyan.FFmpeg

# Studio (port 8080 — port 8000 may be in use)
uvicorn app:app --port 8080
# open http://localhost:8080

# CLI
python -m aivideo samples/lesson.txt -o output

# Tests (all pass with MOCK_LLM=1, no API key needed)
MOCK_LLM=1 python -m pytest tests/ -v
```

## Configuration

Copy `.env.example` to `.env` and fill in:

```
ANTHROPIC_API_KEY=sk-ant-...   # optional: Claude-powered planning
AIVIDEO_TTS_ENGINE=edge_tts    # edge_tts | kokoro | espeak
AIVIDEO_TTS_VOICE=en-US-AriaNeural  # Microsoft Neural voice
MAX_JOB_COST_USD=0.50          # per-job cost cap
AIVIDEO_LLM_TIMEOUT_SECONDS=90 # per hosted LLM request, 5 to 300 seconds
AIVIDEO_JOB_TIMEOUT_SECONDS=14400 # total render wall clock; 0 disables
AIVIDEO_JOB_MEMORY_MB=8192     # Studio process RSS checked at render checkpoints; 0 disables
MOCK_LLM=0                     # set to 1 for CI
PORT=8080
```

Document uploads are capped at 8 MB and ZIP-based documents are checked for
unsafe paths and excessive expansion. Hosted planning is opt-in; choosing the
Cloud planner sends source content to the configured provider. Selecting the
Edge TTS engine sends narration text to Microsoft's speech service. See
[`docs/PRODUCTION_GUARDS.md`](docs/PRODUCTION_GUARDS.md) for the full local-data,
runtime, compatibility, and evaluation behavior.

## Voices (edge-tts)

| Voice | Character |
|---|---|
| `en-US-AriaNeural` | Warm American female (default) |
| `en-US-JennyNeural` | Friendly American female |
| `en-US-GuyNeural` | Natural American male |
| `en-GB-SoniaNeural` | British female |
| `en-GB-RyanNeural` | British male |
| `en-AU-NatashaNeural` | Australian female |
| `en-IN-NeerjaNeural` | Indian female |

## What is not yet built

- Remotion animated renderer (M5) — currently uses MoviePy + FFmpeg
- Whisper caption alignment (M4) — captions not yet word-synced
- Loudness normalisation (M4) — FFmpeg `loudnorm` not yet applied
- LLM visual critic loop (M6) — diagram generation is rules-based only
- Evaluation set + rubric scoring (M7)
- Studio edit/regenerate-scene endpoints (M8)
- Manim equation scenes (M9)

## Decisions

See `DECISIONS.md` for every architectural choice and its reasoning.

## Licenses

See `LICENSES.md` for every model, font, library and their licenses.

### Check a rendered video

Run `python tools/analyze_video.py path/to/lesson.mp4 --json report.json` to
measure loudness, silence, scene changes, and whether the first four seconds
contain a dominant tone. Add `--script narration.txt` when faster-whisper and
its model are available to compare the recognized and expected word counts.

The CLI defaults to automatic speech synthesis. Explicit mock narration
requires `AIVIDEO_ENV=test`. The final MP4 is normalized after joining the
clips. The current comparison and outstanding renderer work are recorded in
[the evaluation report](eval/report.md).

### Teaching scenes and research

The standard generation path validates `lesson_spec.json` before rendering.
The specification records the audience, planned visuals, presentation cues,
and source passages matched by exact text. Studio derives the scene plan from
that specification and carries the teaching chunk IDs into the video timeline.
Open **Downloads** to inspect the lesson specification, teaching report, and
quality report. A video marked **Needs review** can still be watched.

#### CL01 motion lesson

In Studio, choose **Generate CL01 lesson · Responsive Design** to build the
local motion lesson. It uses installed Edge or Chrome for frame capture,
Windows Speech or eSpeak for narration, and FFmpeg for the final MP4.
The motion renderer opens a temporary Chromium profile and communicates over
loopback. Studio generates the opening illustration from the lesson on every
run and saves it beside the MP4 as `cover.png`.

The authored storyboard combines an illustrated hook, a blueprint diagram,
animated annotations, and real browser views. Chromium checks the viewport,
computed grid tracks, and overflow as it renders the resize and repair.
The lesson also produces captions, a transcript, a starter and solution
project, and separate flashcard and quiz tabs.

For browser-based teaching, the renderer uses the
[Chrome DevTools Protocol](https://chromedevtools.github.io/devtools-protocol/tot/Page/)
for frame capture. [Playwright video](https://playwright.dev/docs/videos)
fits event-driven browser workflows, and [OBS](https://obsproject.com/kb/sources-guide)
fits instructor-recorded desktop applications. [D3](https://d3js.org/api) and
[Manim](https://docs.manim.community/en/stable/index.html) fit data-driven and
mathematical scenes. [Blender](https://docs.blender.org/manual/en/latest/render/cameras.html)
fits 3D cutaways. Those are production options for lessons with those needs.

#### General lesson planning

Studio's Deep Dive can select a timeline from dated notes or a sequence
from labeled process steps without an API key. The opt-in Claude planner
can also build a causal chain, cycle, comparison, worked example, analogy
mapping, or recall card from a lesson. Standard and Cinematic quality
animate these diagrams. Draft quality shows a representative frame.

Set ANTHROPIC_API_KEY in the Studio process environment, then enable Claude
in the job form for model-guided teaching plans. For related reading, enter a public topic in the Web research topic field.
Studio searches Wikipedia by default and uses broader Tavily search if
TAVILY_API_KEY is configured.
The search provider receives that field only. With Claude enabled, the
planner can cite retrieved snippets within scenes. The HTML report lists
retrieved links. Without Claude, linked search results are supplemental
reading and the offline planner uses the supplied lesson text.

The cassava lesson is a worked demonstration of a custom illustrated
cutaway. General lessons currently use the reusable diagram layouts.

### Independent mode

#### Vercel interface

Deploy only the `static` directory as a static Vercel project with
`npx vercel --prod --cwd static`. The hosted Studio connects to a running
AIVideo worker. Course documents, rendering jobs, and video files are exchanged
directly between the browser and the worker.
The Studio shows the worker's render stage and makes each completed scene
available for playback while the remaining scenes render.

Start the worker on the same computer as the browser and allow the production
Studio origin before launching it:

```powershell
$env:AIVIDEO_STUDIO_ORIGIN = 'https://your-project.vercel.app'
python -m uvicorn app:app --host 127.0.0.1 --port 8080
```

Open the Vercel site, connect to `http://127.0.0.1:8080`, and allow local
network access if your browser requests it. Use the local planner and voice
environment settings below when starting the worker.

Studio enables Independent mode for new form submissions. Select AF Heart,
AM Michael, BF Emma, or BM George for local Kokoro narration. Install
`kokoro soundfile misaki[en]` and place the Kokoro-82M `config.json`,
`kokoro-v1_0.pth`, and artist `.pt` files in `output/kokoro`. Set
`AIVIDEO_KOKORO_DIR` to use another directory. Independent mode disables
web research.

With no models configured, the visual director chooses motifs from lesson
text, draws original illustrations, and selects diagrams from structured
source material. The scene plan records the visual type, asset and generator.
Standard and Cinematic render kinetic titles, moving artwork and animated
diagrams. Draft renders still frames.

All planner modes use the visual director. If a source does not contain a
relationship suited to a specialized diagram, Studio draws short, source-based
concept cards or a relevant illustration and reveals the visual during
narration. It does not infer links between unrelated ideas. The timeline
records the selected visual and whether the scene actually animated.

Studio bundles 1,544 Lucide icon masks and selects among them by lesson terms.
The composer can animate a sketch collage or combine a Markdown table, a
matching-unit chart, and a narration-level trace in one frame. To teach with a
table, paste a Markdown table with two to four columns into the source box.
The director preserves the cells, separates long tables into pages, and
leaves incomparable measures in table form. A titled poster is available in
Downloads. All of these assets are generated on the machine.

Use **Preview visual choices** to see what the local rules select from a
subject or lesson notes. The preview shows the format, reason, and available
local assets. A selected model planner can propose a different lesson
structure, so the generated video includes its own `visual_plan.json`.

Basic planning can render notes with headings and labelled bullets as an
animated pipeline. These jobs record `source_structure` as the planning
source. The Local AI planner writes its own explanations and validates them
against the original notes, retrying if long copied passages dominate a
scene. Studio queues renders one at a time to limit local memory pressure.

**Download visual resources** bundles editable JSON scene templates, sample
lesson text, PNG drafts, GIF motion previews, credited images and animation,
and a narrated example. Samples cover programming, IT, engineering,
mathematics, biology, medicine, history, finance, language, art and logistics.
To remake the pack, run `python tools/build_visual_pack.py` and add
`--bootstrap-package PATH` with the official Bootstrap Icons npm archive to
include its original SVGs and license. To render a single edited template, run
`python tools/build_visual_pack.py --template edited.json --output draft.zip`.

The offline director distinguishes matching-unit values from unrelated
measurements. Ordered year-value pairs use a line graph with proportional year
spacing. Explicit counts such as “8 out of 10 learners” use a pictograph, and
an explicit “Layers top to bottom: surface, insulation, base” list uses an
animated exploded diagram. The labels and values come from the lesson text.

Use a sentence such as “Map: Iceland, Ghana.” to request a country map.
The map highlights and pans between recognized countries in source order.
It uses a bundled copy of the public-domain
[Natural Earth 1:110m country boundaries](https://www.naturalearthdata.com/downloads/110m-cultural-vectors/110m-admin-0-countries/)
(v5.1.2), simplified for rendering. The dataset shows de facto boundaries.
An explicit “3D route: factory, warehouse, store” renders an animated
orthographic scene with three-dimensional buildings and a moving camera.
Procedural illustrations export foreground and background layers for parallax.
An animated illustrated presenter appears in the corner of standalone lesson
openings, with mouth and indicator motion driven by the local narration level.

For neural B-roll, set `AIVIDEO_LOCAL_VIDEO_MODEL` to a complete local
[CogVideoX text-to-video model directory](https://huggingface.co/docs/diffusers/main/using-diffusers/cogvideox).
This optional path uses CUDA and installed Diffusers dependencies. Studio
loads the model from disk, directs a four-second illustrative cutaway using
the lesson prompt, and composes it into the opening of Standard or Cinematic
videos. The source clip is saved as `opening_cutaway.mp4`.

Upload a DOCX with numbered headings such as **Lesson 1: HTML Structure**
and select the lesson count. Studio sends each complete brief to the configured
local planner, queues one video per lesson, and adds completed videos to history.
For each lesson it exports a transcript and a visual guide alongside the MP4.
The CPU planner can direct animated worked examples and troubleshooting scenes.

The visual director can select credited local photos, illustrations, animated
procedures, comparisons, timelines, charts, and symbols. The photo library
matches subjects in scene titles and narration and avoids repeating the same
photo in a video. To add licensed pictures, set `AIVIDEO_VISUAL_LIBRARY` to a
directory containing a `catalog.json` like the bundled `visual_library` catalog.
Each entry supplies an ID, filename, subject phrases, creator credit, source,
and license. Adding pictures expands the material available to the visual
director immediately.

To use a local neural image generator, install the optional `torch` and
`diffusers` packages and set `AIVIDEO_LOCAL_IMAGE_MODEL` to an existing
[Diffusers model directory](https://huggingface.co/docs/diffusers/main/api/pipelines/overview)
containing `model_index.json` and safetensors weights. Studio only loads
weights from disk. CUDA is used when available. CPU inference can take
considerably longer. Studio generates images from the opening and scene prompts
and keeps instructional labels in the video renderer.

For local model planning, run Ollama on its loopback port (11434), install
a model there, and set AIVIDEO_LOCAL_MODEL to its installed name in the
Studio process environment. The planner validates the returned scene plan
before rendering.

#### Local template planner

The template-adaptation path uses the downloaded Qwen3-0.6B GGUF through the
bundled llama.cpp CPU server. It starts on demand, binds only to loopback port
11435, and does not require Ollama. Override `AIVIDEO_LOCAL_MODEL_PATH`,
`AIVIDEO_LLAMA_SERVER`, or `AIVIDEO_LOCAL_MODEL_URL` only when using another
local installation. The planner proposes a bounded edit plan; engine-side
source evidence, HTML safety, asset, and narration-cue checks must accept it
before rendering. The model is 397 MB on disk and this CPU is slow: a real
L073-S06 adaptation exceeded the 90-second request limit during integration
verification. Treat model-assisted planning as unavailable on this hardware
until a faster inference setup is configured. Existing deterministic planning
and authored scene routing remain available.


