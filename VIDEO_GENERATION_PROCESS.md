# How AIVideo generates a lesson video

This guide describes the current AIVideo workspace. It follows the general lesson pipeline, the DOCX course workflow, and the authored CL01 Responsive Design lesson from source material to a playable MP4. The source links point to the implementation of each stage.

## 1. Start a job

From the repository root in PowerShell, install the Python dependencies and check that both FFmpeg executables are available. An existing Python environment can be used.

```powershell
python -m pip install -r requirements.txt
ffmpeg -version
ffprobe -version
python -m uvicorn app:app --host 127.0.0.1 --port 8080
```

Open `http://127.0.0.1:8080`. Studio accepts pasted lesson text and controls for topic, format, length, focus, theme, voice, and render quality. Formats are Deep Dive, Brief, Critique, and Debate. Length is short, default, or long. Themes include Auto, Classic, Whiteboard, and Kawaii. Quality is Draft, Standard, or Cinematic. Studio enables Independent mode for new form submissions. For a first run, supply a lesson with a clear objective, an explanation, a concrete example, and a short recap. Dated events, numbered steps, or labeled values give the planner structure it can turn into a diagram.

To generate from a UTF-8 text file outside Studio, use a dedicated output directory per run. The CLI accepts a file path or `-` for stdin, plus `--topic`, `--engine`, `--voice`, and `--claude`. The Studio form exposes the additional format, style, quality, and Independent mode controls.

```powershell
python -m aivideo samples/lesson.txt -o output/walkthrough --engine espeak
```

This example uses an installed eSpeak NG or eSpeak executable. Use `--engine auto` to let the CLI select a speech engine, or `--engine kokoro --voice af_heart` after staging the local Kokoro assets. Set any model and voice environment variables in the shell that launches the process, or use the configuration mechanism in your launcher. [CLI](aivideo/cli.py) · [Studio worker](app.py) · [Startup script](Start-AIVideo.ps1) · [Dependencies](requirements.txt)

## 2. Register the work and ingest the source

1. Studio sends the request to FastAPI. The worker validates the submission, generates a job ID, records its settings and source hash in SQLite, and starts a background thread. Each Studio job writes under `output/jobs/<job-id>/`. The CLI calls the builder directly and prints status messages.
2. The builder passes lesson text through the ingester. It splits it into addressable chunks and writes their contents, IDs, source information, and totals into `00_sources/chunks.json`. Later stages can refer to chunk IDs and verify quoted text against the source.
3. The ingestion module also has readers for TXT, PDF, DOCX, and URLs. Those readers are available through the ingestion API. The general CLI reads UTF-8 lesson text and the course endpoint handles structured DOCX uploads through its own reader.
4. Studio polls the job by ID. The worker stores progress messages and publishes each scene's MP4 URL as soon as that clip finishes. The UI can play those previews while the rest of the job runs. On an exception, the worker records an error status and traceback.

[Worker and job endpoints](app.py) · [SQLite storage](aivideo/db.py) · [Ingestion](aivideo/ingest/chunker.py)

## 3. Build the teaching plan

### Source analysis and creative planning

In the general pipeline outside Independent mode, three stages produce planning artifacts before the render plan:

1. **Understand the source.** Extract the topic, key concepts, facts, potential misconceptions, and a teaching sequence. Verify grounding references against the ingested chunks and record detected issues. The result is `01_analysis.json`. The analyzer can use rules or the configured model.
2. **Develop analogies.** Generate candidate analogies, map their parts to lesson concepts, score and filter candidates, and record where a chosen analogy breaks down. The result is `02_creative.json`.
3. **Build a structured storyboard.** Map teaching beats to scene types and visual specifications using the content and creative choices. Validate the resulting contract and save `03_storyboard.json`.

These stages can log an error and continue. The builder separately calls the scene planner with the lesson text to get the plan that actually drives narration and rendering. For a mismatch between a scene and an earlier storyboard, inspect `scene_plan.json` first. Independent mode still ingests the source and goes directly to scene planning without running the three preliminary stages. [Pipeline](aivideo/pipeline.py) · [Analysis](aivideo/understand/analyze.py) · [Analogies](aivideo/creative/analogies.py) · [Storyboard](aivideo/storyboard/planner.py)

### Planner selection

| Planner | How the application uses it |
| --- | --- |
| Authored water-cycle plan | A matching Deep Dive with an empty focus can use a dedicated water-cycle plan when the source qualifies. This branch is evaluated first. |
| Local teaching rules | Deep Dive tries structured teaching patterns such as dated timelines and labeled sequences. Format-specific rules handle the general case and build titles, narration, takeaways, and study material. |
| Claude through the Anthropic SDK | With a key and Claude planning enabled outside Independent mode, the app requests a structured scene plan from the lesson and any eligible references. It parses and validates the plan. If this scene-planning call fails, it falls back to rules. The preliminary analysis has its own model-selection logic. |
| Ollama | In Independent mode with `AIVIDEO_LOCAL_MODEL` set, the planner can send the lesson to Ollama on loopback port 11434. It requests JSON and validates the returned teaching plan. |
| llama.cpp | Launch a local `llama-server` with an instruction-tuned GGUF model on loopback port 11435. Set `AIVIDEO_LOCAL_RUNTIME=llama.cpp` and `AIVIDEO_LOCAL_MODEL` to its name or alias. The planner requests a lesson outline and structured teaching scenes, checks roles, source excerpts, and visual fields, and retries invalid responses within the planner's limits. |

A configured local planner can fail the job if the local server is unreachable or the result fails validation. Without a configured local model, Independent mode uses the local rules. The final scene plan carries the scene kind, title, narration, visual instructions, teaching role, and any references or study material available for that scene. [Render planner](aivideo/planner.py) · [Teaching rules](aivideo/teaching.py) · [CPU planner](aivideo/local_teaching.py) · [Scene models](aivideo/models.py)

### Optional topic research

Enter a public query in the separate **Web research topic** field. The research client sends that query to Tavily when `TAVILY_API_KEY` is configured, otherwise to Wikipedia's MediaWiki API. Tavily snippets can be supplied to the Claude scene planner as evidence. Wikipedia hits are listed as supplemental reading. The pipeline merges and deduplicates retrieved links and scene citations into `references.json` and the HTML report when available. A failed search surfaces as a job error, so rerun with a corrected query or an empty field. Independent mode bypasses this search. [Research client](aivideo/research.py) · [Reference handling](aivideo/pipeline.py)

## 4. Choose visuals and render previews

1. **Choose a visual that matches the explanation.** A dated account can become a timeline, a repeating process can become a cycle, and a contrast can become a side-by-side layout. Teaching scenes also support worked examples, cause and effect, analogy mappings, and recall. Some chart choices require explicit numerical data.
2. **Source the artwork.** Independent mode runs a visual director over the scene titles, narration, and lesson text. It can draw an opening cover and original motif illustrations locally with Pillow, use symbolic layouts, or select a credited photo from the local catalog. The catalog uses subject phrases to match scenes and tracks known photos to avoid repeating them in a lesson. Set `AIVIDEO_VISUAL_LIBRARY` to a directory with a compatible `catalog.json` to use a different collection.
3. **Optionally use a neural image model.** Install `torch` and `diffusers` in the worker environment and point `AIVIDEO_LOCAL_IMAGE_MODEL` at a local Diffusers model directory with its config and weights. The worker passes the scene's illustration prompt into the local image pipeline. It selects CUDA when available and can use CPU otherwise. The renderer adds text labels separately. The scene specification records the asset and generator. Opening art is saved as `cover.png` and other generated scene art as `illustration_XX.png` when used.
4. **Render slide PNGs.** Pillow builds the 1920 × 1080 scene previews using the theme, text layout, diagram, and artwork. The pipeline keeps quiz and flashcard entries in the scene plan for Studio study tabs and leaves them out of the main rendered timeline. An animated teaching scene can still pause for recall and reveal an answer in the video.
5. **Export supporting materials.** Write the narration to `transcript.txt`, generate the mind map as PNG and JSON, create the infographic, and write an HTML report with teaching material and available references. Independent mode also renders `visual-guide.png` from the slide previews.

[Visual director and local image generation](aivideo/local_visuals.py) · [Visual library](aivideo/visual_library.py) · [Slide layout](aivideo/slides.py) · [Diagram drawing](aivideo/assets.py) · [Teaching visuals](aivideo/teaching_visuals.py) · [HTML report](aivideo/report.py)

## 5. Synthesize narration and render scene clips

The pipeline renders one scene at a time. It gives the speech engine the scene narration or uses the title when narration is empty. Each speech result is written to a numbered mono WAV under `audio/`. FFprobe measures the audio duration, which drives the clip length and the available time for visual beats.

| Speech tool | How to use it and what the worker does |
| --- | --- |
| Microsoft Edge TTS via `edge-tts` | Select `edge_tts` and a neural voice such as `en-US-AriaNeural`. The worker sends the narration to the online service and converts the returned audio to the project's WAV format. On synthesis failure this path can try Kokoro and then eSpeak. |
| Kokoro-82M | Install with `python -m pip install kokoro soundfile 'misaki[en]'`. Put `config.json`, `kokoro-v1_0.pth`, and the chosen voice's `.pt` file in the local model directory documented in the README. Use `output/kokoro` by default or set `AIVIDEO_KOKORO_DIR`. Choose a supported artist such as `af_heart`, `am_michael`, `bf_emma`, or `bm_george`. The project can vary speaking speed by teaching role and collect token timing for visual and caption cues. Explicit Kokoro failures surface as errors. |
| eSpeak NG or eSpeak | Install either executable and put it on PATH. The worker invokes it locally and converts its speech output to the project's format. It can be selected explicitly or serve as a fallback. |
| Windows Speech | The authored lesson defaults to this on Windows. Python invokes PowerShell and .NET's installed SpeechSynthesizer, then FFmpeg resamples the WAV. |
| Mock audio | The test-only engine generates a tone and requires `AIVIDEO_ENV=test`. Studio rejects it for ordinary jobs. This setting is separate from `MOCK_LLM=1`, which controls model fixtures. |

In general CLI automatic mode, the engine setting in `AIVIDEO_TTS_ENGINE` takes priority, followed by detection of Edge TTS, Kokoro, and eSpeak. Independent mode picks local Kokoro for an automatic engine request and rejects Edge TTS. For animated recall, the speech code can synthesize the prompt and answer separately, insert a one-second pause, and return a cue for the answer reveal. For visual labels that match available Kokoro timing, the caption helper can compute reveal fractions from the spoken phrases.

- **Draft** uses FFmpeg to hold the rendered PNG for the narration plus a short pad, attach the WAV, and encode a 24 fps H.264/AAC clip.
- **Standard** runs the Python animation renderer. A scene-specific frame function uses the visual specification and elapsed time to draw movements such as title reveals, diagram steps, highlighted labels, and animated artwork. MoviePy drives frame generation and audio attachment, and FFmpeg encodes the MP4. The renderer has a still-frame fallback for failures in its animated path.
- **Cinematic** uses the animation renderer and tries MoviePy composition for the final join. The current helper joins clips end to end. It accepts a transition duration parameter that is unused. It falls back to ordinary FFmpeg concatenation when MoviePy composition is unavailable or fails.

The worker saves the clips as `clips/c_XX.mp4` and tracks their source scene, title, duration, and cumulative start time. A clip's sequential filename index can differ from the scene ID when a quiz or flashcard was filtered out. [Speech engines](aivideo/tts.py) · [Animation renderer](aivideo/renderer.py) · [Clip encoding](aivideo/video.py) · [Transitions](aivideo/animator.py)

## 6. Assemble, normalize, and caption the MP4

1. **Join the clips in order.** The ordinary path writes an FFmpeg concat list and joins compatible streams using stream copy. The pipeline outputs `lesson.mp4` and saves `timeline.json` for the player's scene navigation. The timeline uses cumulative clip durations.
2. **Normalize the final narration.** FFmpeg measures the joined audio with `loudnorm`. A second pass uses the measured loudness, true peak, range, threshold, and offset with targets of −16.5 LUFS integrated and −1.5 dBTP. It copies the video stream, re-encodes AAC audio, and writes the MP4 with fast-start metadata. A mix with no measurable narration raises an error.
3. **Write caption files.** The caption generator uses scene narration, audio duration, and per-scene timing. It uses available synthesis word timings and otherwise estimates word positions from duration. It offsets them to the full lesson timeline, groups words into readable cues, and writes `captions.srt`, `captions.vtt`, and `words.json`. Studio uses the VTT as a player track. The main pipeline calls caption generation with Whisper disabled. If general caption generation fails, the job can still finish with its MP4.
4. **Publish the result.** Studio exposes the final video and supporting downloads from the job directory, stores a completed result for the job ID, and indexes the video for history with metadata such as duration, scene count, and the general pipeline's quality score.

[MP4 assembly and loudness normalization](aivideo/video.py) · [Caption generation](aivideo/captions.py) · [Final job response](app.py)

## 7. Check the result

The general pipeline writes `07_qa_report.json`. Its automated checks include an 8–60 second range per scene, 30–900 seconds total, at least 40% non-bullet scenes, no three consecutive bullet scenes, reported grounding or storyboard issues, and expected files. The score is the fraction of checks passed. A score of 0.80 or higher sets the report's `ready` flag. Studio can still mark a completed render as done with a lower score.

For media-level checks, run the separate analyzer on the MP4. It uses FFprobe for stream details and FFmpeg for loudness, silence, cut detection, and sampled visual changes. NumPy measures concentrated tone energy in the opening audio. The optional `--script` argument uses faster-whisper and an available model to compare recognized and expected speech.

```powershell
python tools/analyze_video.py output/walkthrough/lesson.mp4 --json output/walkthrough/media-qa.json
python tools/analyze_video.py output/walkthrough/lesson.mp4 --script output/walkthrough/transcript.txt
```

For editorial review, open the MP4 and sample the opening, every scene boundary, the worked example, and the final recap. Check that the voice is intelligible, visuals change when the narration introduces a new idea, labels are readable, captions align, and the explanation stays grounded in the source. Use the scene plan and transcript to trace a content problem, the scene WAV to check speech, and the individual clip to locate a render or timing problem.

[Automated checks](aivideo/pipeline.py) · [Media analyzer](tools/analyze_video.py) · [Recorded evaluation](eval/report.md)

## 8. Generate a DOCX course

1. Give each lesson a numbered heading such as `Lesson 1: HTML Structure`, followed by its full brief. Select the desired number of lessons, Kokoro voice, and quality in Studio.
2. Studio uploads the file to `POST /api/courses/docx`. Python reads the DOCX package and parses the Word XML into numbered lesson sections. The endpoint limits uploads to 8 MB, accepts a requested count of 1–20, checks the length of each selected lesson, and requires a configured local planner.
3. The worker registers a separate long, Independent-mode job for each selected lesson and runs the batch in sequence. Each job uses its own lesson text as the source and goes through the general pipeline with local planning and Kokoro narration.
4. Studio shows the per-lesson job results. Each completed job has its own video, transcript, scene plan, and visual guide.

[DOCX lesson extraction](aivideo/course.py) · [Course endpoint and queue](app.py)

## 9. Generate CL01 Responsive Design with browser motion

1. Select **Generate CL01 lesson · Responsive Design**. Studio calls the dedicated lesson endpoint. The worker loads the authored chapter sequence, scripts, example CSS, and time-based frame instructions.
2. Generate the opening cover locally and embed it into the scene document. Synthesize each chapter's audio first, using Windows Speech on Windows and eSpeak elsewhere.
3. Launch installed Edge or Chrome headlessly with a temporary Chromium profile. HTTPX discovers the page's loopback DevTools endpoint. The `websocket-client` connection sends Chrome DevTools Protocol commands to set a 1920 × 1080 viewport, inject the HTML, and wait for the scene and fonts to finish loading.
4. For each time sample, call the scene's JavaScript `drawFrame` function with the frame state. The demo uses a real browser layout, including computed grid tracks and overflow checks as the preview width changes. Capture JPEG screenshots through DevTools when the state changes and reuse the previous bitmap during holds. The worker samples at 24 fps and pipes the frames to FFmpeg with narration and chapter padding.
5. Publish each completed chapter clip, concatenate the chapters, normalize the narration, and export captions, transcript, scene plan, and timeline. The lesson also packages the starter and solution files into `practice.zip` and includes review flashcards and quiz questions in the Studio tabs.

[Lesson builder and practice export](aivideo/responsive_lesson.py) · [Authored chapters](aivideo/responsive_storyboard.py) · [Browser scene template](aivideo/responsive_motion.html) · [DevTools capture and FFmpeg pipe](aivideo/motion_video.py)

## Output reference

Paths are relative to one job directory. Availability depends on the workflow and enabled options.

| File or folder | What it contains |
| --- | --- |
| `00_sources/chunks.json` | Addressable source chunks for the general pipeline |
| `01_analysis.json`, `02_creative.json`, `03_storyboard.json` | Preliminary analysis, analogy choices, and storyboard when those stages run |
| `scene_plan.json` | Narration, visual specs, citations, and study entries used by the job |
| `slides/`, `cover.png`, `illustration_XX.png` | Preview frames and applicable generated artwork |
| `audio/`, `clips/` | Speech WAVs and individually playable MP4 scene clips |
| `lesson.mp4`, `timeline.json` | Final video and per-scene navigation metadata |
| `transcript.txt`, `captions.srt`, `captions.vtt`, `words.json` | Narration text, subtitle tracks, and word timing data |
| `mindmap.png`, `mindmap.json`, `infographic.png`, `visual-guide.png` | Study graphics from the general workflow |
| `references.json`, `report.html` | Research links when present and the general lesson report |
| `07_qa_report.json` | Automated checks from the general pipeline |
| `practice.zip` | Starter and solution project for the authored CL01 lesson |
