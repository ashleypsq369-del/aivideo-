# AIVideo Engine — Technical Reference

> How the engine reads a `.docx` manuscript and produces an animated lesson video.  
> Every file, every step, every current complication.

---

## 1. Overview: What the Engine Does

A `.docx` lesson manuscript goes in. A rendered `.mp4` video comes out.  
Between those two endpoints, the engine runs seven sequential stages:

```
.docx ──► ingest ──► scene_builder ──► design_narration ──► desktop_lesson
            ↓                                                        ↓
       lesson_pack                                           step JSON list
                                                                     ↓
                              pipeline ──► TTS audio ──► pack_capture/Chromium
                                                                     ↓
                                                            .mp4 clip per scene
                                                                     ↓
                                                          concat ──► lesson.mp4
```

---

## 2. Stage-by-Stage Walkthrough

### Stage 1 — Ingest (`aivideo/manuscript_ingest.py`)

**What it does:** Reads the `.docx` file and extracts all manuscript sections into a Python dict called `lesson_pack`.

**Key function:** `parse_manuscript_bytes(data) -> dict`

The manuscript has a strict structure with named headings. The ingestor walks every paragraph, identifies the section by its heading style, and fills the pack:

```python
lesson_pack = {
    "lesson_id":        "L001",
    "title":            "How the Web Works, VS Code, Files & Terminal",
    "lesson_purpose":   "...",
    "learning_outcomes": ["Explain...", "Create...", "Use..."],
    "teaching_script": {
        "part_a_hook":      {...},
        "part_b_concepts":  [{name, definition, examples, ...}, ...],
        "part_c_demo":      {commands, context, ...},
        "part_d_guided":    {steps: [...], ...},
        "part_e_debug":     {scenario, evidence, fix, ...},
        "part_f_kc":        {question, answer, ...},
        "part_g_recap":     {...}
    }
}
```

**Boilerplate stripping:** Sentences matching `_INSTRUCTOR_PATTERNS` (e.g. "ask the learner", "expected output:", "predict before") are stripped. `_REWRITE_MAP` converts second-person instructions to learner voice.

**Current complication:** Some manuscripts have inconsistent heading styles or missing sections. When a section is absent, the builder uses fallback content — this is correct, but can produce generic narration if the manuscript is sparse.

---

### Stage 2 — Scene Builder (`aivideo/manuscript_scene_builder.py`)

**What it does:** Converts `lesson_pack` into a `ScenePlan` — an ordered list of `Scene` objects, each with a `teaching_role`, `title`, `narration`, and `visual` dict.

**Key function:** `build_full_scene_plan(pack) -> ScenePlan`

```python
scenes = []
scenes.extend(_build_hook(pack))          # S01: hook/intro
scenes.extend(_build_concept_scenes(pack)) # S02-S05: explain (4-6 concepts)
scenes.extend(_build_demo_scenes(pack))    # S06-S10: worked_example (commands)
scenes.extend(_build_guided_scenes(pack))  # S11-S15: guided_practice (5 steps)
scenes.extend(_build_debug_scenes(pack))   # S16-S18: misconception (3 debug)
scenes.extend(_build_recap_scenes(pack))   # S19-S20: recap + task
scenes = _lint_scene_plan(scenes)          # remove repetitive sentences
```

**Narration rules:**
- Each scene narration has minimum word counts (`MIN_WORDS`) set at ~25-50s of speech
- `_pad()` adds teaching filler sentences when narration is too short
- `_filter_narration()` removes instructor-speak from every narration string
- Prediction questions are injected: "What will appear in the terminal after mkdir?"

**Special case — L002:** Uses `portfolio_scenes()` (the HTML workshop path) instead of the standard builder. This is why L002 only has 10 scenes.

**Current complication:** The `dw` (debug workflow) card rows are built from narration sentences extracted by keyword. The same sentence can match multiple fields (Failure, Evidence, Fix) because the narration often describes all three in sequence. This causes duplicate rows in the debug card.

---

### Stage 3 — Design Narration Coordinator (`aivideo/design_narration.py`)

**What it does:** After the scene plan is built, this stage:
1. Detects which studio design each scene will use
2. Rewrites `scene.narration` into per-beat strings that match the design's animation beats
3. Locks the design so the dispatcher can't change it at render time
4. Rotates intro types across lessons

**Key function:** `coordinate_plan(plan) -> (intro_type, locked_ok, drifted)`

**Intro rotation:** Lessons cycle through 4 intro types:
```
L001 → intro-today  (objectives list)
L002 → intro-words  (big concept words)
L003 → intro-picture (icon journey)
L004 → intro-course  (branded opener)
L005 → intro-today  (cycle repeats)
...
```

**Beat narration shaping:** Each rich design gets its own shaper:
- `_shape_vscode()` — one sentence per VS Code region (Explorer, Editor, Terminal…)
- `_shape_paths()` — 5 beats: tree → here → route → pieces → write path
- `_shape_split()` — hook → left panel sentences → right panel sentences
- `_shape_countdown()` — intro → hints → clock → answer
- `_shape_browser_server()` — ask → send request → server works → response

**Current complication:** When `scene.narration` is too short or the manuscript had thin content, the shapers fall back to generic sentences. The beat extraction also sometimes picks the wrong sentence for a beat (e.g. the "route" beat in `_shape_paths` doesn't find a sentence matching "up/down/navigate" in the narration so it uses a fallback string instead of the actual explanation from the doc).

---

### Stage 4 — Design Dispatcher (`aivideo/desktop_lesson.py`)

**What it does:** Takes a `Scene` and returns a list of step dicts that `lesson_studio.html` can render.

**Key function:** `desktop_steps(scene) -> list`

**Priority chain in `_steps_explain` (15 levels):**

| Priority | Trigger | Design |
|----------|---------|--------|
| 0 | "Quick recall:" prefix | def card |
| 0.1 | "VS Code" + regions | `design-vscode` hero |
| 0a | Title = validator/lighthouse/git/etc | tool window (xw:) |
| 0.5 | Pipe-delimited rows in narration | form-card |
| 0.6 | 3-5 enumerable icon-matching sentences | icon-list |
| 0b | "browser.*server", "request.*response", "HTTP" | browser-server board |
| 4 | File paths + src=/href= | `design-paths` hero |
| 5 | "pwd" AND "ls" | terminal |
| 6 | `_wb_match()` keyword lookup | whiteboard diagram |
| 6.5 | "on the left"/"before…after" contrast | `design-split` hero |
| 7 | Formula: `=`, `×`, `÷` | fm card |
| 8 | Pipe characters in narration | tb card |
| 9 | Starts with "for example" | ex card |
| 9.5 | "pause and try"/"your turn" | `design-countdown` hero |
| 10 | Default | def card |

**`_wb_match()` — keyword matching:**
- Uses `\b` word boundaries so "graph" doesn't match "typography"
- Keywords with `.*`, `|`, `(` are treated as raw regex patterns
- The `net` diagram requires compound keywords: "browser.*server", "request.*response", "sends a request" — not just "browser" alone (which appears in every web dev lesson)

**`_repair_blank_wb()` — pre-built step repair:**
When the manuscript builder pre-assigns a whiteboard board name (e.g. "Board: line graph" for CSS selectors — a known bad assignment from the manuscript), `_repair_blank_wb` detects the wrong primitive and replaces it using:
1. The board name → primitive lookup table (`_CLR_TO_BOARD`)
2. The scene narration → content-based fallback (`_CONTENT_BOARD_FALLBACK`)
3. Wrong `net` primitive for non-network concepts → `_WRONG_NET_REPLACEMENTS`

**Word-reveal speed:** `wps = WPS_TTS = 2.6` so card rows appear at exactly the pace TTS speaks them.

**Current complications:**

1. **`_wb_match` false matches:** Even with word boundaries, compound phrases in narration can accidentally match. E.g. "cascade" in "re**cascade**" (doesn't happen but similar edge cases exist).

2. **Pre-built `desktop_steps`:** Some scenes from the manuscript builder have `scene.visual["desktop_steps"]` pre-set with old-format `op:` steps. These bypass the dispatcher entirely and go through `pack_lesson`'s old translation path, which sometimes produces wrong designs. The `_repair_blank_wb` function handles most cases but not all.

3. **Debug row truncation:** `_rows()` wraps at `max_chars=120` but the `dw` card rows contain long sentences that get cut mid-sentence. The `|` separator is used to split label from content (e.g. `"Failure|sentence text"`) but the content after `|` can still be long.

4. **Same sentence in multiple debug fields:** `_steps_debug()` extracts Failure/Evidence/Fix sentences from narration using keyword patterns. When the narration doesn't have distinct sentences for each field, the same sentence gets assigned to multiple fields (visible in the debug card screenshots).

---

### Stage 5 — TTS + Animation (`aivideo/pipeline.py`)

**What it does:** Interleaved loop — for each scene: synthesise audio, then render the animated clip.

```python
for i, ((scene_index, scene), img) in enumerate(zip(video_scenes, images)):
    # 1. TTS: tts.synthesize(narration, wav, engine, voice)
    #    - Kokoro (local CPU neural voice, af_heart default)
    #    - word_timings list populated if Whisper is available
    # 2. Build steps: scene.visual["desktop_steps"] = desktop_steps(scene)
    # 3. Render: render_portfolio(scene, wav, clip, word_timings, reduced_motion)
```

**Word timing:** Without Whisper, `captions.py` uses `_even_words()` — distributes words evenly across audio duration. This is an estimate. With Whisper (not currently installed), it would use real transcript timestamps.

**Current complication:** Because word timings are estimated (not from Whisper), the `action_schedule()` function that syncs visual beats to spoken words is working from even distribution. This causes visual beats to sometimes advance a fraction before or after the matching words are spoken.

---

### Stage 6 — Chromium Capture (`aivideo/pack_capture.cjs` + `aivideo/desktop_stage.py`)

**What it does:** Launches a headless Chromium browser, loads `lesson_studio.html`, sends the lesson JSON, and captures JPEG frames timed to the audio word positions.

**Flow:**

```
Python: pack_lesson(scene, steps) → lesson JSON
        ↓ stdin
Node.js: config = JSON.parse(stdin)
         1. Launch browser 1280×720 (deviceScaleFactor 1.5)
         2. Block all HTTP routes (fully offline)
         3. Install fake clock at 2025-01-01T00:00:00Z
         4. Rehearsal page:
              - Runs all beats silently (say:'')
              - budgets[i] = max(anim_ms, sum_of_w_fields)
         5. Main page:
              - setL(lesson) loads the lesson
              - hero beats activate #hero div directly
              - mk() patched to use captureRate-scaled setTimeout
              - capture frame at each (beat, elapsed_ms, word_index) state
         ↓ stdout
Python: JPEG frames → ffmpeg → .mp4 clip
```

**`captureRate`:** Controls time compression. `captureRate = (beat_w - 80) / budget`. When `w` matches the actual animation duration (they're equal after the wTotal fix), `captureRate ≈ 1.0` — real-time playback, animation is captured mid-motion.

**Current complication:** The `budgets[i]` calculation in the rehearsal uses `max(anim_ms, wTotal)`. If `wTotal` is very large (e.g. a 25-second terminal beat) relative to `anim_ms` (1.5s typing), `captureRate` approaches 1.0 and the terminal types in real time within the 25-second window. The sampler should catch it mid-typing. However if the sampler's 6 sample points happen to all land in the post-animation portion (after typing finishes), all frames look identical.

---

### Stage 7 — Composition (`aivideo/pipeline.py` Stage 6)

```python
video.concat(clips, final_video)
video.normalize_mix(final_video, title=plan.topic)
# Optional: captions.srt, captions.vtt, transcript.txt
```

---

## 3. The Lesson Board HTML (`lesson_studio.html`)

The 1280×720 screen contains these "windows" (only one visible at a time):

| ID | Type | Used for |
|----|------|---------|
| `#vs` | Code editor | JavaScript, HTML, CSS demos |
| `#tm` | Terminal | Command-line scenes |
| `#br` | Browser | Live preview / static page |
| `#lb` | Lesson board | Cards (def, how, gp, dw, rec…) |
| `#wb` | Whiteboard | SVG diagrams (wb: primitives) |
| `#dt` | DevTools | Console/Elements/Network demos |
| `#xw` | Tool window | Validator, Lighthouse, GitHub… |
| `#hero` | Hero overlay | Intro slides, VS Code tour, paths, split, countdown |

**Card types on `#lb`:** `def` `ex` `demo` `how` `sum` `fm` `tb` `cmp` `q` `dw` `gp` `rec` `task` `dbg` `out` `form`

**`H.show(n)`:** Reveals card rows. After the character-by-character typing was removed (it was too slow), rows now appear instantly with CSS transition (`.r.on` → `opacity:1; transform:none`). `wps` controls the _per-word_ reveal speed for the word-highlight animation in `narrate()`, not the row appearance.

---

## 4. Narration System

### How narration is created

1. **Manuscript source** (`manuscript_scene_builder.py`): Each scene's narration is assembled from the relevant manuscript sections. The `_filter_narration()` function removes instructor-speak. `_pad()` adds filler up to `MIN_WORDS` minimum.

2. **Design shaping** (`design_narration.py`): `coordinate_plan()` runs shapers that rewrite `scene.narration` into per-beat strings stored in `scene.visual["_beat_narration"]`. The joined beats replace the original narration.

3. **`_assign_beat_says(scene, steps)`**: After steps are built, distributes the beat narration list to each step's `say:` field. Prefers the shaped beat list; falls back to even chunking.

4. **TTS** (`tts.py`): Kokoro local neural TTS synthesises the final `scene.narration` to WAV. The voice reads the joined beat narration verbatim.

### Current narration complications

| Issue | Root cause | Status |
|-------|-----------|--------|
| Sentence mid-cut in cards | `_rows(max_chars=100)` wraps at word boundary | **Fixed** — reduced to 100 chars; `dw` rows truncate at 90 chars with `…` |
| Generic beat fallback | Shaper doesn't find matching sentence in thin narration | Known — shapers use content patterns that may not match all manuscripts |
| Same sentence in multiple dw fields | `_steps_debug` keyword extraction finds same sentence for all 3 fields | **Fixed** — sequential extraction: each sentence marked used after assignment |
| Intro shows wrong type / empty objectives | `learning_outcomes` not found in visual dict | **Fixed** — 5-level fallback: pack outcomes → intro_words → action-verb scan → first sents → title split |
| Beat narration too short | KC removed; shaped beats may be fewer than steps | Known — `_assign_beat_says` falls back to even chunking |

---

## 5. Design System: 23 Available Designs

### Hero designs (full-screen, before any window)
| Design | Trigger | Animation |
|--------|---------|-----------|
| `intro-today` | Hook scene with learning outcomes | Numbered list reveals word-by-word |
| `intro-words` | Hook scene, 2-4 concept words in title | Each word drops in with spring |
| `intro-picture` | Hook scene with 3+ icon-able nouns | Icons + arrows flow left-to-right |
| `intro-course` | Default hook | Brand + code chip + title stagger |
| `intro-predict` | Question hook | Question words reveal + instruction |
| `design-vscode` | "VS Code" + region keywords in title | VS Code mock + highlight callouts reveal one-by-one |
| `design-paths` | File path / src= / relative path | Folder tree rows animate in + path pieces slide |
| `design-split` | "on the left/right" / before/after | Left panel slides from left, right from right |
| `design-countdown` | "pause and try" / "your turn" | Challenge card + countdown ring + answer reveal |

### Window designs
| Design | Window | Animation |
|--------|--------|-----------|
| `browser-server` | Whiteboard | 4-beat: nodes pop → request arrow → server work → response arrow |
| `whiteboard` | `#wb` | Items slide up + fade in; paths draw via stroke-dashoffset |
| `terminal` | `#tm` | Characters type at 55ms/char; output lines appear with 260ms gap |
| `code-editor` | `#vs` | Lines type at 16ms/char |
| `tool-window` | `#xw` | Panel fades in; tool-specific rows animate |
| `browser` | `#br` | Page renders; optional responsive resize |
| `devtools` | `#dt` | Tabs and lines reveal at 400ms/line |
| Card designs | `#lb` | Rows appear instantly via CSS; badge + title animate in |

---

## 6. Known Complications Summary

### 1. Intro slide objectives empty
**What:** `intro-today` shows the branded `intro-course` layout instead of the objectives list.  
**Why:** `_build_intro_slide()` extracts objectives from `learning_outcomes` or by scanning for outcome-shaped sentences. Some manuscripts have outcomes in an unusual format.  
**Status:** ✅ **Fixed** — 5-level fallback chain: pack `learning_outcomes` → `intro_words` from coordinate_plan → action-verb sentence scan → first 4 narration sentences → title split into phrases.

### 2. Debug workflow duplicate/wrong rows
**What:** Evidence row = Fix row, or Failure row contains the Fix sentence.  
**Why:** `_steps_debug()` used `next()` with keyword matching — the same sentence matched all three patterns.  
**Status:** ✅ **Fixed** — sequential extraction with a `used` set: each sentence is claimed by the first field whose pattern matches, then excluded from subsequent fields.

### 3. Card text truncated
**What:** Debug workflow rows end mid-sentence: "...you forget to cd into".  
**Why:** `dw` row text after `|` could be 100+ chars. Card container uses `overflow:hidden`.  
**Status:** ✅ **Fixed** — `_dw_text()` truncates at 90 chars at a word boundary with `…`. General `_rows()` reduced from 120 to 100 chars.

### 4. Terminal blank pre-beat
**What:** Terminal scenes showed empty prompt-only screen for 150ms at scene start.  
**Why:** E9 pre-beat opened the window 150ms before `run:` populated it.  
**Status:** ✅ **Fixed** — terminal gets no pre-beat. Opens and starts typing in the same beat.

### 5. Wrong whiteboard primitives
**What:** "selectors" → line graph. "form" scenes → browser/server diagram.  
**Why:** `_wb_match()` used substring matching; "typography" contains "graph"; "browser" is in every web narration.  
**Status:** ✅ **Fixed** — `\b` word boundaries; `net` requires compound keywords; `_repair_blank_wb()` replaces wrong primitives.

### 6. `design_lock` drift
**What:** After narration shaping, dispatcher picks a different design than locked.  
**Why:** Shaped narration may contain new keywords that trigger a different priority.  
**Status:** ⚠️ Partially fixed — `coordinate_plan()` verifies and reports drift. Edge cases remain when concept names are ambiguous.

### 7. L002 (HTML workshop) always 10 scenes
**What:** L002 has fewer scenes than other lessons.  
**Why:** L002 uses `portfolio_scenes()` — the HTML workshop path with 10 hand-crafted scenes.  
**Status:** ✅ By design — L002 is an interactive HTML editing lesson, not a command-line lesson.

---

## 7. File Map

```
aivideo/
├── manuscript_ingest.py      — DOCX → lesson_pack dict
├── manuscript_scene_builder.py — lesson_pack → ScenePlan (Scene list)
├── design_narration.py       — ScenePlan narration shaping + design locking
├── desktop_lesson.py         — Scene → step JSON list (the dispatcher)
│   └── design_stage.py       — v2 hero design HTML builders
├── desktop_stage.py          — step list → lesson JSON (pack_lesson)
├── pipeline.py               — orchestrates TTS + render loop
├── portfolio_demo.py         — render_portfolio() — Chromium capture wrapper
├── action_clock.py           — syncs step schedule to word timestamps
├── captions.py               — word timestamps (even distribution or Whisper)
├── tts.py                    — Kokoro / edge_tts / espeak / mock TTS
├── pack_capture.cjs          — Node.js Playwright frame capture
├── intro_stage.py            — intro_today/course/words/picture/predict builders
└── scene_validator.py        — validates lesson JSON before Chromium
lesson_studio.html            — the full player + all 74 designs
output/jobs/                  — per-job output directories
output/jobs.db                — SQLite job queue
```

---

## 8. The 3-Step Rule for Clean Video from Any Manuscript

For any lesson manuscript to produce a clean video:

1. **The manuscript must have all 7 sections** (hook, concepts, demo, guided, debug, KC/recap). Missing sections trigger generic fallback content.

2. **Concept names must be short and clear** (3-5 words max). Long concept names cause `_wb_match` to find incidental keyword matches.

3. **Debug narration must describe Failure, Evidence, and Fix as separate sentences** so `_steps_debug()` can assign them to distinct fields without duplication.

---

*Last updated: Reflects current engine state after all major fixes:*  
*v2 template integration · word-boundary `_wb_match` · E9 pre-beat removal for terminal/lb · `H.show()` instant-reveal · KC scene removed · sequential debug field extraction · `_dw_text()` 90-char truncation · intro objectives 5-level fallback · `_rows()` max_chars=100 · `_repair_blank_wb()` wrong-primitive replacement · `wTotal` budget fix for terminal animation capture.*
