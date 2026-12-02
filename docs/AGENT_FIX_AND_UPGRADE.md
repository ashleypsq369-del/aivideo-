AGENT_FIX_AND_UPGRADE.md

Teacher requirements alignment: see [TEACHERS.md](TEACHERS.md) for the current teacher integration, video settings behavior and open evaluation work. Keep interactive retrieval separate from the MP4 export except for optional narrated prediction and reveal scenes. Treat self-assessed recall and scored assessments as separate evidence.

Task for a coding agent: take the aivideo generator from "static slides with broken text" to "narrated, animated, diagram-rich explainer video". Revision 2 added the analysis of the second generated video (Water Cycle), a verified and pinned toolchain with a setup script, and a visual-richness playbook. Revision 3 (sections 12 to 17) adds the architecture diagnosis of the current AIVideo workspace, a teaching-method contract (how a lesson must be designed, narrated and shown), the required architecture changes, and a consolidated catalogue of every visual to add. This file lists what is broken (with measured evidence), exactly how to fix each defect, which new scene types and animations to build, and how to prove the result is better.

Read AGENT_BUILD_GUIDE.md too: it defines the full architecture, the LLM wrapper and the QA philosophy. This file is the focused repair-and-upgrade plan. Where the two overlap, this file wins for the work described here.

Revision log

Rev	What it added
1	Evidence from lesson 1 vs two NotebookLM videos; defects B1 to B13; Phase 0 analyzer; scene library; animation system; QA gates; worked malaria example
2	Lesson 3 (Water Cycle) analysis, defects B14 to B20; pinned toolchain (2B) with scripts/setup_tools.sh and tools/doctor.py; visual richness playbook (6B); water-cycle example (7.2)
3	Sections 12 to 17: diagnosis of the current workspace, lesson design contract, teaching rubric, architecture changes T1 to T10, consolidated visual catalogue, human decisions
4	Section 18: teacher personas (unique voice, narration, teaching method, visual identity, interactive delivery), the interactive lesson player, distinctness tests, tasks P1 to P9
5	Section 19: teacher agents whose duty is to teach through the videos they generate: teaching loop, tools, decision rights, outcome metrics, series and review videos, learner memory, scenario tests, tasks A1 to A8

How to read this file now: section 19 defines what a teacher is (an agent responsible for a learning outcome) and section 18 describes the teacher-persona feature and builds on the lesson specification in section 13. Sections 1 to 11 are the original repair plan and remain valid for the visual and defect work. Sections 12 to 17 say what is structurally wrong in the current workspace and what teaching quality requires. Where an item in 12 to 17 conflicts with 1 to 11, sections 12 to 17 win.

0. Ground rules
One file per commit, push after each commit. If git push fails, stop and report the error. Do not batch files.
Run before you claim. Every fix needs a test or a measurement. Write "not run" for anything you did not run.
Reproduce first. Do Phase 0 before changing any code, so improvements are measured, not assumed.
No invented facts. Narration, bullets, flashcards, quiz options and diagrams may only contain information from the source text. If the source has no statistic, do not add one.
No secrets in the repo. API keys live in environment variables; document them in .env.example.
Do not run LLM-written code outside a sandbox. Prefer a JSON spec rendered by your own trusted components.
Record decisions in DECISIONS.md (what, why, alternatives).
1. Evidence: what the analysis of lesson 1 found

The baseline video (lesson__1_.mp4, 34.6 s, 1080p) was compared with two NotebookLM videos (Evolution_of_Software.mp4, 348 s; History_of_Software.mp4, 456 s, both 720p).

1.1 Measured numbers (the targets come from the references)
Metric	lesson 1 (baseline)	Evolution (ref)	History (ref)	Target
Integrated loudness	-38.8 LUFS	-19.0	-19.4	-19 to -16 LUFS
Loudness range	0.6 LU	3.7	4.0	2 to 6 LU
Audio content	220 Hz test tone	speech	speech	real speech
Hard cuts per minute	1.7	2.9	1.6	at least 2
Visual change events per minute (low threshold 0.005)	31 (decorative)	22	3	at least 15 meaningful
Longest stretch with no visible change (threshold 0.02, measured)	8.5 s	34.0 s	43.5 s	at most 8 s (a teaching-design target, stricter than the references, which hold slides for long stretches; small highlight sweeps fall below this threshold)
Scenes that are real visuals (not bullets)	0	most	about half	at least 60 percent
Silence share	0	5.5 percent	6.1 percent	4 to 10 percent (natural pauses)
1.2 Defects in the baseline (each gets a fix in Phase 1)
ID	Defect observed	Priority
B1	Audio is a 220 Hz test tone, not speech (the mock TTS engine ran)	P0
B2	Audio is about 20 dB too quiet	P0
B3	Title "Malaria Is Disease Spread Bite Infected" (keywords chopped out of a sentence)	P0
B4	Subtitle "In this lesson we explore Lesson." (topic fallback bug)	P0
B5	Placeholder bullets: "Malaria", "A key idea from the source: malaria."	P0
B6	Summary slide shows a single word, "Infected"	P0
B7	Flashcard front "Malaria is a disease spread by", back "sub-Saharan" (cut mid-sentence; back does not answer front)	P0
B8	Quiz options: one real sentence, "None of the above", "It is unrelated to Malaria Disease" (no real distractors)	P0
B9	Icons render as empty boxes (missing emoji font)	P0
B10	"Concept map" is three dots with unreadable text	P1
B11	Title overlaps icon badge in transition; empty panel visible; black bar at the bottom of one slide	P1
B12	End confetti is meaningless decoration; "KEY INSIGHT" banner clipped	P1
B13	The analysed file comes from an HTML-based renderer, but the repo's pipeline is Pillow + FFmpeg. Two renderers exist	P1
1.3 Update: second generated video (lesson__3_.mp4, topic "Water Cycle", 43.1 s, 1080p)
Metric	lesson 1	lesson 3	Target
Integrated loudness	-38.8 LUFS	-20.2 LUFS	-19 to -16
Loudness range	0.6 LU	3.0 LU	2 to 6 LU
Audio	220 Hz tone (no energy above 1 kHz)	broadband, 18 to 30 percent of energy at 1 to 4 kHz (speech-like)	confirmed speech (Whisper check)
Silence share	0	30 percent (10 gaps alternating about 1.0 s and 1.75 s)	4 to 12 percent
Hard cuts	1	1 (at 26.5 s)	at least 2 per minute
Longest stretch without visible change	8.5 s	10.0 s	at most 8 s
Visual change events per minute (threshold 0.005)	31	26	at least 15 meaningful

What improved: audio is no longer a tone (B1 probably fixed, but nobody has transcribed it, so Phase 0's Whisper check must confirm) and loudness rose about 18.6 dB (B2 mostly fixed, still 1 to 4 dB under target).

What did not change: every text, quiz, flashcard, icon and diagram defect from 1.2 is still present, and these new ones appeared or were confirmed:

ID	Defect observed in lesson 3	Priority
B14	Text cut at fixed character counts: title "The Water Cycle Describes How Water" (mid-sentence), subtitle "In this lesson we explore L" (cut to one letter), quiz option "...through Earth's env"	P0
B15	Placeholder bullets and summary survive: "Water", "A key idea from the source: water.", summary "Moves" / "A key idea from the source: moves."	P0
B16	Quiz and flashcards unchanged: "None of the above", "It is unrelated to Water Cycle"; card front "The water cycle describes how", back "evaporates"	P0
B17	The "cycle diagram" is a ring with 2 nodes labelled "Water" and "A key idea from the source..." in tiny text. The cycle's actual stages are never drawn	P0
B18	Icons still render as empty boxes	P0
B19	Layout glitches: title clipped off the left edge at the first transition; a quiz option bar slides past the right edge	P1
B20	Pacing: about 9 s of an identical title frame with a faint subtitle; 30 percent of the video is silence	P1
2. Phase 0: reproduce and baseline

Goal: a script that measures any video, so every later change is judged by numbers.

Create tools/analyze_video.py (CLI: python tools/analyze_video.py path.mp4 --json out.json). It must report:

duration, resolution, fps, video/audio bitrate
loudness: integrated LUFS, LRA, true peak      -> ffmpeg -af ebur128=peak=true -f null -
silence share                                  -> ffmpeg -af silencedetect=n=-45dB:d=0.7
hard cuts per minute                           -> ffmpeg -vf "select='gt(scene,0.25)',showinfo"
visual change events per minute                -> same, threshold 0.02, fps=2
longest stretch with no change (seconds)       -> from the change timestamps
audio is speech?                               -> see below

Speech check (two layers):

Cheap: take the FFT of a 4 s window. If more than 30 percent of the energy lies within plus or minus 10 Hz of one frequency, the audio is a tone, not speech. Fail.
Strong: transcribe with faster-whisper and compare the word count with the script. Fail if the recognised words are under 80 percent of the script words.

Acceptance for Phase 0: run it on lesson__1_.mp4 and confirm it reproduces the table in 1.1 (loudness near -38.8 LUFS, tone detected). Commit the JSON report to eval/baseline/lesson1.json. Run it on both reference videos and store those reports too (eval/reference/). Do not commit the reference videos themselves.

Add tests that feed the analyzer a generated 220 Hz tone (must be flagged) and a generated speech clip (must pass).

2B. Toolchain upgrade (do this before Phase 1)
2B.1 Install and verify
bash
bash scripts/setup_tools.sh --models       # add --with-manim and/or --with-whisperx if needed
source .venv/bin/activate
python tools/doctor.py                     # must print RESULT: ready
scripts/setup_tools.sh installs system packages (ffmpeg, graphviz, espeak-ng, fonts, Node), a Python virtual environment, the pinned Remotion project in remotion/, Mermaid CLI, and (with --models) the Whisper and Kokoro models.
tools/doctor.py reports every required and optional tool and checks that the installed Remotion version equals the pinned one.
After the first npm install, commit remotion/package-lock.json. All @remotion/* packages must share one exact version (currently 4.0.547); never mix versions.
Tested in the preparation sandbox: the npm install of the pinned toolchain (all packages resolved to 4.0.547), the light pip packages, and doctor.py. Not tested there: the Chrome Headless Shell download (npx remotion browser ensure; the sandbox blocks that host), any real Remotion render, Kokoro, Whisper model download, Manim. The agent must run and verify those on a machine with internet access and report the results.
2B.2 Tool table (versions verified from the npm and PyPI registries on 28 Nov 2026; pin them and upgrade deliberately)
Tool	Version	Licence (as read)	Role
Remotion (remotion, @remotion/cli, transitions, lottie)	4.0.547	Remotion licence (see 2B.3)	Animated scene renderer, React
@remotion/captions, shapes, paths, media-utils, google-fonts	4.0.547	MIT	Captions, SVG shapes, path draw-on, audio helpers, fonts
Motion Canvas (@motion-canvas/core)	3.17.2	MIT	Fallback if the Remotion licence is a blocker; evaluate headless rendering in a one-day spike before committing
Manim Community (manim)	0.22.1	MIT (confirm with pip show manim)	Equations, geometry, maths and physics animation; needs Cairo and Pango
roughjs	4.6.6	MIT	Hand-drawn sketch look for diagrams, circles, underlines, arrows
lucide-react	1.82.0	ISC	Icon set (replaces emoji, fixes B9)
recharts, d3	3.11.2, 7.9.2	MIT, ISC	Animated charts
@mermaid-js/mermaid-cli	12.2.0	MIT	Flowcharts from text
Graphviz (dot)	system	EPL (confirm)	Hierarchies and concept maps
cairosvg	2.9.1	check pip show	Parse and rasterise SVG for validation
faster-whisper	1.2.1	MIT (confirm)	Speech recognition with word timestamps
whisperx	3.8.6	confirm	Optional forced alignment (heavy, needs PyTorch)
kokoro	0.9.4	model weights Apache 2.0 (model card)	Natural English voice, 24 kHz
anthropic, pydantic	2.14.4 (pydantic) / 2.14.0 (anthropic)	confirm	LLM calls, schema validation
pdfplumber, trafilatura, pypdf	see PyPI	confirm	Source ingestion

The agent must fill any "confirm" licence cell in LICENSES.md by reading the package's own licence file. Do not assume.

2B.3 Licensing decisions that need a human (put them in DECISIONS.md as OPEN until answered)
Remotion. At the time of writing, Remotion's pages say it is free for individuals, teams of up to 3 people and non-profit organisations; larger for-profit organisations need a Company License. Their FAQ says organisations building prompt-to-video tools or automated video pipelines fall under "Remotion for Automators", listed at $0.01 per render with a $100 per month minimum, versus $25 per month per person for manual creation ("Remotion for Creators"). The agent must not choose; ask the owner to confirm the organisation's tier at remotion.dev before shipping a product built on it. If it is a blocker, run the Motion Canvas spike.
Kokoro. The model card states Apache 2.0 weights and that the model can be deployed in production. The espeak-ng system package it relies on for some phonemes is GPLv3: keep it a separately installed system dependency and have the owner review it before bundling it into a closed product.
Illustrations and sound. Every generated image, SVG pack, icon and sound effect needs a recorded licence (LICENSES.md). Candidate libraries (OpenMoji, Noto emoji, Twemoji, CC0 sound packs) have different terms (some require attribution or share-alike); read each licence before bundling.
3. Phase 1: fix the defects

For each fix: write a failing test first, then fix, then confirm the test passes, then commit.

B1 and B2: audio
Never ship the mock engine. In tts.py, mock is allowed only when AIVIDEO_ENV=test. In any other environment raise a clear error if it is selected.
Real voice: Kokoro (pip install kokoro soundfile, apt install espeak-ng), voice af_heart or another; fallback eSpeak; if neither works, fail with an actionable message. Never fall back silently to tones.
After joining all clips, normalise the final mix: ffmpeg -i in.mp4 -af loudnorm=I=-16:TP=-1.5:LRA=11 -c:v copy out.mp4 (use two-pass: measure first, then apply the measured values). Output stereo or mono at 44.1 kHz AAC 128 kbps.
Insert 0.3 to 0.5 s of silence between scenes so the pauses are natural.
Test: output of the sample lesson must be in -19 to -16 LUFS and pass the speech check.
B3, B4, B5, B6: text quality

Root cause: the rule-based planner takes the most frequent words as the title and copies fragments as bullets.

Make the Claude planner the default (use_claude=True when a key exists). Ask for: a title of at most 8 words that reads as a phrase, 2 to 4 complete bullets of at most 12 words, and separate spoken narration that does not repeat the bullets word for word.
The rule-based fallback must still be sane: title = the first sentence trimmed to 8 words (never joined keywords); bullets = whole sentences shortened at a clause boundary; subtitle only when a real topic exists.
Add a text validator (qa/text_checks.py) that rejects a plan containing any of:
a title that is not a contiguous phrase from the source or written by the LLM (check that every title word in the same order appears within a 12-word window of the source, unless LLM-written);
banned patterns: "A key idea from the source", "In this lesson we explore" followed by a single capitalised word, bullets of one word, a summary with fewer than 3 items;
any bullet or caption ending in a dangling word (of, by, the, a, and, to, is);
narration identical to the on-screen bullets.
On validation failure, regenerate once with the error list in the prompt; after that fall back to the sane rule-based path and log it.
B7: flashcards
Generate each flashcard as a question-and-answer pair by the LLM, grounded in the source: the front is a short question ("How is malaria spread?"), the back is a short complete answer ("By the bite of infected mosquitoes.").
Validator: back must not be a fragment; front must end in a question mark; back must be a substring-supported claim (a fact id from the analysis).
Layout: front and back are the same card flipped (animation in Phase 3), not two side-by-side boxes.
B8: quiz
Generate one correct answer and three plausible distractors that are wrong but believable (for example mix up transmission route, who is affected, or what prevents infection). Forbidden option texts: "None of the above", "All of the above", "It is unrelated to ...".
Add a one-sentence explanation shown after the answer, using a source fact.
Validator: exactly 1 correct answer, options of similar length (within a factor of 2), no option duplicates another.
B9: icons
Remove emoji and font-dependent glyphs. Bundle an SVG icon set with a permissive license (for example Lucide, ISC license; record it in LICENSES.md) and render icons as SVG or inline paths.
Map concept to icon with a small table plus an LLM fallback that must choose from the bundled icon names only.
Test: render every icon used and assert no missing-glyph boxes (render to PNG and check the icon area is not blank).
B10: diagrams
Replace the fake concept map with real diagrams (Phase 2). Rule: if a diagram would have fewer than 3 nodes with real labels, do not render a diagram; choose another scene type.
Minimum text size on screen: 28 px at 1080p; nothing smaller.
B11 and B12: layout and decoration
Use a layout system with a safe margin of 5 percent. Title, icon and body regions are defined by the template and cannot overlap.
Never render an empty container: a panel with no content is not drawn.
Delete confetti and the "KEY INSIGHT" banner. Re-introduce motion only where it teaches (Phase 3).
Add a check: sample one frame per scene at 30 percent, 60 percent and 90 percent of its duration, and fail the build if the frame contains text outside the safe area or an element overlap (bounding-box test in the Remotion layer; image-based check as a second pass).
B13: one renderer

Decide on Remotion as the primary renderer and the existing Pillow + FFmpeg path as a labelled fallback (quality: "basic"). Remove or archive any other HTML renderer so there is a single source of truth. Record the decision in DECISIONS.md. Check Remotion's license terms for your organisation size before relying on it.

B14 to B20: text fitting, cycle diagrams, motion glitches and pacing (added after lesson 3)
B14 (truncation). Search the renderer for string slicing on display text ([:80], .slice(0, n), ellipsis hacks) and delete it. Implement fit_text(text, box_w, box_h, font, min_px=28): wrap, then shrink the font down to the minimum, then raise TextDoesNotFit. On that exception the planner asks the LLM to rewrite the text shorter (target word count in the prompt). Never cut mid-word or mid-sentence. Test: for every text element on every scene, the string drawn equals the string intended (expose it as a data-text attribute in Remotion and compare in tests).
Opening scene. The subtitle is a complete sentence, at least 36 px, high contrast (not faint grey), and the scene lasts at most 4 s.
B15 and B16. Covered by the banned-pattern validator and the quiz and flashcard rules above; add the new strings seen in lesson 3 ("Moves", "Water", "evaporates" as a lone flashcard back, "through Earth's env") as regression fixtures.
B17 (cycle topics). The planner must detect cyclical content (words such as cycle, loop, repeats, returns, lifecycle) and then must produce a cycle or animated_scene scene. The stages come from the source: extract the named stages with the LLM, then validate that every stage name appears in the source text. A cycle with fewer than 3 stages named in the source is not drawn; use a process_flow instead. Each stage node shows an icon, a 1 to 3 word label (at least 28 px) and gets revealed when its word is spoken.
B18. Same fix as B9 (bundled SVG icons); add a render test for every icon name used.
B19 (motion glitches). Entrance animations use opacity plus a translate of at most 24 px. No slide-in from outside the frame. Every animated container has overflow: hidden inside the safe area. Test frames at animation start, middle and end for every scene type; fail if any element's bounding box leaves the 5 percent safe area.
B20 (pacing). Silence budget: 0.35 s between scenes and 0.15 s between sentences. Pad once after the narration, never both before and after. Resulting silence share must be 4 to 12 percent. Title scene at most 4 s.
4. Phase 2: the scene library

The NotebookLM references use a small set of repeatable scene types. Build these. Each is a Remotion component that takes a validated JSON spec and renders itself, so the LLM chooses and fills scenes but never writes rendering code.

Scene type	Use when	Spec fields	What is drawn
hook	First scene; a question that creates curiosity	question, emphasis_words[]	Big question text on a large faint "?" mark; emphasised words highlighted
agenda	After the hook, for 3 to 6 sections	items[] (title)	Numbered cards that appear one after another
section_title	Each new section	number, title, subtitle	Huge numeral, title and subtitle; slides in
definition	One important term	term, definition, icon	A card with icon, term and one-sentence definition
timeline	Ordered dates or stages	events[{label, caption}] (3 to 6)	Horizontal line, label chips appear in order, captions below
process_flow	Steps, cause and effect	steps[{title, caption, icon}] (2 to 5)	Boxes joined by arrows; each step reveals on its narrated phrase
cycle	Loops, lifecycles	steps[] (3 to 6)	Circle with nodes and curved arrows revealed in sequence
comparison_pair	Two things side by side	left{title, points[]}, right{...}	Two cards; highlights alternate as each is described
big_number	A key statistic that exists in the source	value, label, source_ref	One large number counting up; label below. Skip the scene if the source has no number
table	Small structured comparison	columns[], rows[][]	Rows appear one at a time
chart	Numbers over time or categories	type, series, unit	Animated bars or lines; axes and units always present
illustration_focus	One concept shown in a picture	image_ref, caption, highlight_phrases[]	Picture with slow zoom and a caption
analogy_split	Abstract idea explained by analogy	familiar{image, label}, target{image, label}, mappings[]	Two panels; lines connect matching parts one by one; shows where the analogy stops
flashcards	Review	cards[{q, a}]	Card flips from question to answer
quiz	Check understanding	question, options[], answer_index, explanation	Options appear; after a pause the right one highlights with the explanation
recap	Last content scene	points[] (3 to 5)	Checklist items appear; then a closing question or call to action

Selection rules (implement in creative/visual_chooser.py, from the NotebookLM pattern):

Start with hook, then agenda (if 3 or more sections), end with recap plus a forward-looking question.
Each section starts with section_title.
No more than 25 percent of scenes may be plain bullet lists. Aim for at least 60 percent non-bullet scenes overall.
No 3 consecutive scenes of the same type (except quiz).
Never produce a table, timeline or chart unless the data is in the source.
5. Phase 3: the animation system

Animation must explain, not decorate. Use a small, consistent vocabulary at 30 fps.

5.1 Vocabulary
Motion	Duration	Use
Fade in	12 frames	Text blocks, captions
Slide in (24 px, ease-out)	12 to 15 frames	Cards, list items
Scale-pop (spring, damping about 14)	about 18 frames	A chip or number appearing
Draw-on line (strokeDashoffset)	20 to 30 frames	Arrows, timeline, connectors
Highlight sweep (background wipe left to right)	8 to 10 frames	Narrated key phrase
Slow zoom on pictures (100 to 106 percent over the scene)	scene length	Illustrations, avoids dead stills
Scene transition (cross-fade or slide)	10 to 15 frames	Between scenes
Card flip (rotateY)	18 frames	Flashcards
Count-up	24 to 36 frames	big_number

Rules: stagger items 6 to 10 frames apart; one orchestrated reveal per narrated beat; no looping decorative motion; nothing moves while the viewer is reading a key sentence.

5.2 Syncing to speech (the most important piece)
Synthesise narration per scene (Kokoro). Run faster-whisper with word_timestamps=True and align to the script, not the recognised text. Write words.json: [{"w": "weaving", "start": 12.40, "end": 12.78}, ...].
Each scene's storyboard has beats[]: {"at_phrase": "punched cards", "action": "highlight|reveal|draw", "target": "<element id>"}. at_phrase must appear verbatim in the narration (validator).
Convert each beat to a frame: find the first word of at_phrase in words.json; frame = round(start_seconds * 30). If not found, log a warning and place the beat at the start of its sentence.
Scene duration = last word end time + 0.4 s.

Sketch (Remotion, TypeScript):

tsx
import {useCurrentFrame, interpolate, spring, useVideoConfig} from "remotion";

export const Reveal: React.FC<{atFrame: number; children: React.ReactNode}> = ({atFrame, children}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame: frame - atFrame, fps, config: {damping: 14}});
  const opacity = interpolate(frame - atFrame, [0, 12], [0, 1], {extrapolateLeft: "clamp", extrapolateRight: "clamp"});
  return <div style={{opacity, transform: `translateY(${(1 - p) * 24}px)`}}>{children}</div>;
};

export const Highlight: React.FC<{atFrame: number; text: string}> = ({atFrame, text}) => {
  const frame = useCurrentFrame();
  const w = interpolate(frame - atFrame, [0, 9], [0, 100], {extrapolateLeft: "clamp", extrapolateRight: "clamp"});
  return (
    <span style={{backgroundImage: "linear-gradient(#FFE08A,#FFE08A)", backgroundRepeat: "no-repeat",
                  backgroundSize: `${w}% 100%`}}>{text}</span>
  );
};

Use calculateMetadata so the composition length comes from the props (audio length), not a constant.

5.3 Captions

Render captions from words.json with the current word emphasised. Export captions.srt and captions.vtt as well. Keep caption text at least 36 px at 1080p and inside the safe area.

6. Phase 4: visuals and diagrams

Use this ladder: go to the next rung only if the previous cannot express the idea.

Code-drawn SVG and icons (always available, free, consistent). Process flows, cycles, timelines, comparison cards, annotated diagrams drawn with SVG groups (each group has an id the beats can reveal).
Graphviz / Mermaid for concept maps and hierarchies (dot -Tsvg, mmdc). Apply the theme colours; fail if any label is under 28 px after scaling.
Charts (Recharts or D3 inside Remotion) only from numbers in the source.
Generated illustrations (optional, behind ENABLE_IMAGE_GEN=1), for hero images like the watercolour pictures in the Evolution reference. Rules: one fixed style prompt for the whole video; never real people or logos; cache by prompt hash; always keep a vector fallback; record the provider's terms in LICENSES.md. Provide generate_image(prompt, style, size) -> path behind an interface so the provider can change.

Anything an LLM writes as SVG must be sanitised before rendering: allow only svg, g, path, rect, circle, ellipse, line, polyline, polygon, text, tspan, defs, linearGradient, stop, title; strip every on* attribute, <script>, <foreignObject>, and external href. Verify it parses (cairosvg) before use. Run a visual critic loop (max 3 attempts): render to PNG, send to Claude with the question "labels readable, no overlaps, matches the narration, no wrong facts?", fix, re-render; then fall back to a simpler template.

Themes (tokens in one theme.ts; text contrast at least 4.5:1):

clean: white or light grey grid background, one strong accent (for example orange), big numerals, plain sans-serif (similar in spirit to the History reference).
illustrated: soft paper background, pastel cards, illustrations as the hero (similar in spirit to the Evolution reference; needs rung 4 to look right).

Pick the theme per video from the topic and audience; store the choice in the storyboard.

6B. Visual richness playbook (added in revision 2)

The goal is that every scene has something to look at that explains the idea, and that something moves in step with the narration. NotebookLM reaches this with generated illustrations; the plan here reaches most of it with a reusable library of vector assets plus a few strong motion techniques, which is cheaper, consistent and fully controllable. Generated illustrations remain an optional upgrade.

6B.1 Build an asset library (remotion/src/assets/)
Create 40 to 60 simple, flat-style SVG "actors", one file each, in a single colour palette and stroke weight, so they combine into scenes. Start with: sun, moon, cloud (3 sizes), raindrop, rain shower, sea waves, river, mountain, hill, tree, plant, seed, house, school, clinic building, road, mosquito, bed net, water drop, thermometer, test tube, microscope, book, lightbulb, gears, computer, arrow styles (straight, curved, dashed), people (3 neutral figures, varied heights), question mark, tick, cross.
Each file must have a header comment: source, licence, author. Draw them yourself or use sources with a licence you have recorded. Add a test that every file parses with cairosvg and has the header.
Each actor is an SVG with named groups (<g id="body">, <g id="wing">) so animation code can move parts.
Expose a scene composer: compose({background, actors:[{asset, x, y, scale, layer, enterAtBeat}]}). The LLM fills this JSON; trusted code renders it.
6B.2 Four motion techniques to implement first
Path draw-on. Arrows, cycles and timelines draw themselves with strokeDashoffset (use @remotion/paths, evolvePath). The arrow starts to draw on the first word of its beat and finishes on the last word of the phrase.
Camera moves. Put a large diagram on a canvas bigger than the screen and animate a pan and zoom to each part as it is discussed (scale 1.0 to 1.4, 20 to 30 frames, ease in-out). This replaces cutting to a new slide and keeps the viewer oriented.
Annotation layer. roughjs draws hand-drawn circles, underlines, boxes and arrows over any element when its phrase is spoken (a "teacher with a marker" effect). Implement as <Annotate target="..." kind="circle|underline|arrow" atFrame={n}/>.
Layered parallax scene. Place actors on 3 layers (background, mid, foreground) and drift each layer a different small distance over the scene (for example 0.5, 1.0 and 1.5 percent of the width). Combined with actors that enter on beats, this makes a still scene feel alive.
6B.3 Additional scene types (add to the scene library in Phase 2)
Scene type	Use when	Spec fields	What is drawn and how it moves
animated_scene	A process happening in a place (water cycle, how a disease spreads in a village)	background, actors[], labels[], flows[], beats[]	Composed from the asset library; arrows (flows) draw on between actors as stages are spoken; labels pop in
step_through_diagram	A complex diagram with many parts	diagram_svg, stops[{target, phrase}]	Camera pans and zooms to each part while the rest dims
before_after	A change or an intervention	before{scene}, after{scene}, label	A draggable-style wipe revealing the second state
callout_zoom	A detail inside a bigger picture	base, region, label	Zoom into a region with a hand-drawn circle and label
number_line	Scale, order, size or percentage	min, max, markers[]	Markers drop onto the line in spoken order
myth_vs_fact	A misconception from the analysis	myth, fact, explanation	Myth card appears, gets crossed out by a drawn line, fact card appears
story_scene	An example about a person or place	setting, characters[], captionLines[]	Layered scene with two or three characters and a speech or thought bubble

Rule: at least 40 percent of scenes in a video must be one of the "motion-heavy" types: animated_scene, step_through_diagram, cycle, process_flow, before_after, callout_zoom or story_scene.

6B.4 Visual recipes by subject (the planner must pick from these before falling back to bullets)
Subject pattern	Recipe
Natural cycle (water, carbon, life cycle)	animated_scene with landscape background; stages named in the source appear as labelled arrows around the scene; the final arrow returns to the start
Disease spread and prevention	process_flow for the chain of events, animated_scene for a village or home, myth_vs_fact for misconceptions, before_after for an intervention such as bed nets
Historical sequence	timeline with an illustration per stop; callout_zoom on a key artefact
Maths and logic	step_through_diagram or Manim equation; reveal one step per spoken phrase; never show the answer before the question
Systems and software	process_flow with icons; step_through_diagram for an architecture diagram
Comparison of options	comparison_pair or table, with a highlight that follows the narration
Statistics in the source	chart or big_number (only with source numbers)
6B.5 Sound design
Voice at -19 to -16 LUFS; optional licensed music bed 20 dB under the voice, ducked while speaking (use ffmpeg sidechaincompress).
A soft, short "pop" sound on each reveal beat from a licensed or self-made pack, at most one per beat and never over a spoken key term. Record the licence.
A 6-frame crossfade at every scene boundary so audio never clicks.
6B.6 Visual quality checks (added to QA)
Motion quota: at least 40 percent of scenes use a motion-heavy type; no scene is a static image for more than 8 s without an animated highlight or camera move.
Contact sheet: after every render, produce eval/contact_sheet.png (one frame per scene at 60 percent of its duration, 4 columns) and send it to the visual critic with the question "which scenes are plain text on a plain background, and why?".
Dead-frame detector: fail the build if any 3 s window has a frame difference below 0.005 and no highlight, caption or camera move is active.
7. Worked example: the malaria sample lesson

Source (samples/lesson.txt) facts available: malaria is spread by the bite of infected mosquitoes; it affects many children in Ghana; early testing and treatment save lives; insecticide-treated bed nets reduce infection; clinics can test quickly with a rapid blood test; communities with health education see fewer severe cases; clean surroundings reduce places where mosquitoes breed. There are no statistics, so do not make a big_number or chart scene.

Target storyboard (the agent should produce something like this, with narration written for the ear):

#	Scene type	Content	Animation
1	hook	"How can one mosquito bite make a child seriously ill?"	Question appears; "mosquito bite" highlighted when spoken
2	agenda	How it spreads, How it is found, How we prevent it	Three cards in sequence
3	section_title	1 How it spreads	Numeral slides in
4	process_flow	Infected mosquito bites a person, Person becomes infected, Child can become seriously ill	Arrows draw on as each step is spoken (only use steps supported by the text)
5	definition	"Malaria: a disease spread by the bite of infected mosquitoes"	Card scale-pops; term highlighted
6	section_title	2 Finding it early	
7	process_flow	Clinic visit, Rapid blood test, Early treatment	Steps reveal with the narration; "save lives" highlighted
8	section_title	3 Preventing it	
9	comparison_pair	Protect the home (bed nets, clean surroundings) vs Protect the community (health education)	Highlights alternate
10	quiz	One question with 3 plausible wrong answers (for example mixing up what spreads malaria) plus an explanation	Options appear; answer highlights after a pause
11	flashcards	3 question-and-answer cards	Card flips
12	recap	3 to 4 complete points, then a closing question ("What could your community do first?")	Checklist reveals

Add the end card "For education, not a substitute for professional medical care" because the topic is medical.

Make this storyboard a test fixture (tests/fixtures/malaria_storyboard.json) and render it end to end.

7.2 Second worked example: the water cycle (the topic of lesson 3)

The agent must read the actual lesson text used for lesson 3. If it is not in the repo, ask for it; do not invent it. Only for testing may the agent create samples/water_cycle_test.txt (clearly labelled as a test fixture) that names the stages the scene below uses.

Target storyboard (stage names must come from the lesson text):

#	Scene type	Content	Motion
1	hook	"Where does rain come from, and where does it go?"	"rain" highlighted on the word
2	definition	"The water cycle: how water moves continuously through Earth's environment" (use the source wording, shortened)	Card pops in; term highlighted
3	animated_scene	Landscape (sun, sea, mountain, clouds, river). The stages named in the source appear one by one as labelled arrows: water rising from the sea, clouds forming, rain falling, water returning to the sea	Arrows draw on as each stage is spoken; the camera drifts across the landscape
4	step_through_diagram	The same cycle as a clean loop diagram; the camera zooms into each stage while the others dim	One stop per narrated phrase
5	myth_vs_fact (only if the source states a misconception) or callout_zoom on one stage		
6	quiz	One question about the order or role of a stage, three believable wrong answers, explanation	Options appear; answer highlights after a pause
7	flashcards	3 cards: "What happens to water when the sun heats it?" and similar, each answered by the lesson	Card flip
8	recap	The stages as a short checklist, then a closing question ("What would happen if the cycle stopped?" only if the source supports an answer)	Checklist reveals

Acceptance: the cycle appears as a labelled picture in scenes 3 and 4 with every stage named in the source and none invented; the video has no placeholder strings and no truncated text.

8. Phase 5: QA gates and the before/after report

Automatic checks (qa/checks.py, writes qa_report.json). The build is "ready" only if all required checks pass:

Check	Threshold
Audio is speech (Whisper word recovery)	at least 80 percent of script words
Integrated loudness	-19 to -16 LUFS
True peak	at most -1.0 dB
Longest stretch with no visible change	at most 8 s
Share of non-bullet scenes	at least 60 percent
No 3 consecutive scenes of the same type	required
Text banned-pattern check (B3 to B8)	zero hits
Quiz distractor check	passes
Text size on screen	at least 28 px at 1080p
Text inside safe area, no overlaps	zero violations in sampled frames
Caption sync (median offset)	under 120 ms
Every factual sentence tied to a source fact id	100 percent

Additional checks added in revision 2:

Check	Threshold
No truncated display text (drawn string equals intended string)	100 percent
Silence share	4 to 12 percent
Title scene duration	at most 4 s
Motion-heavy scenes	at least 40 percent
Dead-frame detector	zero violations
Every cycle stage appears in the source	100 percent
Every asset file has a recorded licence	100 percent
tools/doctor.py	prints RESULT: ready

Then produce eval/report.md: run analyze_video.py on the new video and show a table of baseline vs new vs the two references for the metrics in 1.1, plus 6 sampled frames of the new video (one per scene type used). The report must state plainly which targets were missed.

9. Order of work (each step ends with a commit and a push)

Revision 3 adds tasks T1 to T10 (section 14). Do T10 first (find the real source of truth), then steps 0 to 1 below, then T1 to T4 (they change what the whole pipeline produces) before the visual work in steps 7 to 12.

Run bash scripts/setup_tools.sh --models and python tools/doctor.py; commit remotion/package-lock.json; fill LICENSES.md; record the open licensing questions in DECISIONS.md (2B.3). Run npx remotion browser ensure and render a one-frame test still to prove Remotion works on this machine.
tools/analyze_video.py + tests; baseline reports for lesson 1 and lesson 3, plus the two references (Phase 0).
tts.py guard against mock in production; loudness normalisation; speech check in QA (B1, B2).
Text validator and banned patterns; Claude planner default; sane fallback (B3 to B6).
Flashcard and quiz generation with validators (B7, B8).
Bundled SVG icons (B9).
Layout and safe-area system; remove confetti and empty panels (B10 to B12).
Remotion project, theme tokens, Reveal / Highlight components, caption renderer.
Whisper alignment and the beat-to-frame converter.
Scene components in this order: hook, section_title, process_flow, definition, comparison_pair, quiz, flashcards, recap, agenda, then timeline, cycle, table, chart, big_number, illustration_focus, analogy_split.
Visual chooser rules and storyboard prompt using the scene library.
Diagram sanitiser and critic loop; the asset library and scene composer (6B.1); the four motion techniques (6B.2); the additional scene types (6B.3); optional image generation behind a flag.
Render the malaria example; run QA; write eval/report.md.

After each step, post: what changed, what was run, the output, and what is still unverified.

10. Definition of done
[ ] python tools/analyze_video.py shows the new malaria video within every target in 1.1.
[ ] Every defect B1 to B20 has a test that fails on the old behaviour and passes on the new.
[ ] At least 8 different scene types are implemented and used in the sample video, including at least 2 from 6B.3.
[ ] Both sample lessons (malaria and water cycle) render with a labelled, animated diagram of their own subject.
[ ] python tools/doctor.py prints RESULT: ready on the agent's machine and the report states which tools could not be tested.
[ ] Animations are synced to word timestamps (beats land on the right words in a spot check of 5 beats).
[ ] eval/report.md shows the before/after table and sample frames.
[ ] README updated with exactly what was built and what was not.
[ ] LICENSES.md lists every font, icon set, model and tool used, and its terms.
[ ] The teaching rubric (section 13.3) averages at least 4.0 out of 5 on the evaluation set, with no accuracy score below 4.
[ ] A job whose planning stage failed is never reported as "done" without a visible degraded warning (T3).
[ ] The two hand-authored lessons live in eval/gold/ and the production planner contains no topic-specific branches (T1).
11. Never do
Never ship the test-tone engine or let any failure fall back to it silently.
Never add facts, numbers or quotes that are not in the source.
Never render an empty panel, an overlapping element or text under 28 px.
Never add decoration (confetti, looping motion) that does not teach.
Never execute unsandboxed LLM-written code or inject unsanitised SVG.
Never commit keys, .env, generated media, model weights or the reference videos.
Never delete a failing test to make the build pass.
Never let a failed or skipped stage pass silently: a degraded job is labelled degraded everywhere it is shown.
Never add a topic-specific branch to the production planner (no "if the lesson is about water").
Never use a keyword-matched photo as the explanation of a concept or a procedure.
12. Diagnosis of the current AIVIDEO workspace (revision 3)

Source: the maintainers' own description "How AIVideo generates a lesson video" (Studio, FastAPI worker, SQLite, ingestion, analysis, analogies, storyboard, scene planner, Pillow and browser renderers, Kokoro, loudness normalisation, captions, QA report, DOCX course mode, CL01 lesson). This diagnosis is based on that document only. The agent must confirm each finding in the code and with a fresh video before changing anything, and record "confirmed" or "not confirmed" in DECISIONS.md.

12.1 What is already good (preserve it)
Source ingestion into addressable chunks with IDs, and quote verification against the source.
Narration engines (Kokoro, Edge TTS, eSpeak, Windows Speech) with the test-tone engine gated behind AIVIDEO_ENV=test.
Two-pass loudness normalisation to -16.5 LUFS and caption files (.srt, .vtt, words.json).
Teaching roles, worked examples, a recall pause and takeaways in the planner; mind map, infographic, transcript, HTML report.
A media analyzer (tools/analyze_video.py), a DOCX course mode, and the CL01 browser-rendered lesson, which shows real layout, animation and per-frame state are possible.
12.2 Findings (each becomes a task in section 14)
#	Finding	Evidence in the description	Why it hurts teaching	Task
F1	Analysis, analogies and storyboard are produced but do not drive the video: the builder calls a separate scene planner with the raw lesson text	"The builder separately calls the scene planner with the lesson text to get the plan that actually drives narration and rendering"	Misconceptions, analogy maps and grounding work are wasted; the script is whatever the second planner produces	T1
F2	The default mode skips the intelligence stages: Studio enables Independent mode for new submissions, and that mode "goes directly to scene planning without running the three preliminary stages"	Section 1 and section 3	The common path is ingest, template rules or a small local model, then render	T2
F3	Best results are hand-authored: a dedicated water-cycle plan evaluated first, and the whole CL01 lesson written by hand	Planner selection table; section 9	Gives a false impression of general quality; arbitrary sources get the weak path	T1
F4	Visuals can be decorative: photos chosen by subject-phrase match from a catalog; Pillow motifs; themes (Kawaii, Whiteboard) are cosmetic; Draft quality holds a still slide	Section 4 and section 5	A matching photo does not explain how anything works and can mislead	T5, T7
F5	Timing is estimated unless Kokoro supplies token timings; Whisper alignment is disabled in the main pipeline	Section 6, item 3	Reveals and highlights cannot land on the right word	T4
F6	"Cinematic" is not cinematic: the join helper accepts a transition duration that is unused; clips are joined end to end	Section 5	The label overpromises; no smooth transitions	T5
F7	QA measures structure, not teaching: scene length, share of non-bullet scenes, files exist. "Ready" at 0.80, and Studio can mark a lower score as done. The media analyzer is a separate manual step	Section 7	Truncated titles, placeholder bullets, wrong visuals and a missing analogy all pass	T6
F8	Failures are quiet: preliminary stages "can log an error and continue"; planners fall back to rules	Section 3	The user gets a video that looks finished but skipped the step that makes it good	T3
F9	Quiz and flashcards are filtered out of the main timeline (kept for Studio tabs), so retrieval practice depends on the animated recall pause	Section 4, item 4	Practice should happen inside the video, at spaced points	T1, T5
F10	Rendering is slow and fragile: Python frame drawing for Standard and Cinematic; per-frame DevTools screenshots for CL01; one-off authored scene template	Sections 5 and 9	The browser approach is right, but it exists only for one lesson	T5
F11	The workspace described is far ahead of the public GitHub repo (which holds the early version) and the setup is Windows and PowerShell based	Startup script and PowerShell commands; GitHub shows the early file list	Two code bases will drift; agents may edit the wrong one	T10
12.3 Status of earlier defects in the current workspace

Defects B1 to B20 were measured on earlier videos. The description suggests several are addressed (test-tone gating, loudness target, captions, icon and layout work may have changed). Unknown. Re-run the Phase 0 analyzer and the Phase 5 checks on a freshly generated video from the current workspace for both sample lessons and record which of B1 to B20 still reproduce, before assuming anything is fixed.

13. Teaching-method contract (how a lesson must be designed)

The system must stop thinking in "slides" and start thinking in teaching moves. The principles below come from well-established research on multimedia learning and cognitive load (for example Mayer and Sweller's work); the agent should implement them as checkable rules, not vague style advice.

13.1 The lesson specification (lesson_spec.json), the single source of truth

One strong model call writes this file from the analysis (01_analysis.json). Every later stage reads it. Nothing else is allowed to invent scenes, narration or visuals.

json
{
  "title": "How the water cycle works",
  "audience": {"who": "secondary students", "level": "beginner", "context": ["rain on a tin roof", "a pot on a stove", "a puddle drying in the sun"]},
  "objective": "After this video you can trace one drop of water from the sea, to a cloud, and back.",
  "hook_question": "Where does a puddle go when the sun comes out?",
  "prerequisites": [],
  "misconceptions": [{"wrong": "Clouds make new water.", "why_wrong": "Clouds only collect water that already evaporated.", "source_ref": "s1_p1_c2"}],
  "analogy": {
    "familiar": "a pot of water on a stove",
    "mappings": [{"from": "stove flame", "to": "the sun"}, {"from": "steam", "to": "water vapour"}, {"from": "lid droplets", "to": "cloud droplets"}],
    "breaks_at": "A pot loses its water; the water cycle never does."
  },
  "chunks": [{
    "id": "c1",
    "role": "hook|concrete|concept|analogy|worked_example|faded_practice|misconception|recall|transfer|recap",
    "narration": "Written for the ear. Does not read the screen text aloud.",
    "visual": {"type": "animated_scene", "spec": {}},
    "beats": [{"at_phrase": "puddle disappears", "action": "reveal", "target": "puddle"}],
    "facts_used": ["f3"],
    "illustrative_examples": ["a puddle drying in the sun"],
    "target_seconds": 45
  }],
  "practice": {
    "recall": [{"question": "What happens to water when the sun heats the sea?", "answer": "It rises as vapour.", "pause_seconds": 6, "after_chunk": "c3"}],
    "transfer_question": "Where else do you see this cycle at work?"
  }
}

Rules:

Facts versus illustrations. Anything asserted as true must be in facts_used and in the source. Relatable examples that come from audience.context go in illustrative_examples, are phrased as "for example" or "imagine", and must not state statistics, dates or claims that are not in the source.
scene_plan.json is generated deterministically from this spec (no second model guess). Every scene carries its chunk_id.
If the spec cannot be produced or fails validation after the allowed retry, the job is degraded (T3). It does not quietly switch to a different planner.
13.2 Delivery methods the planner must apply
#	Method	What the video does	Visual that supports it
1	Objective and curiosity first	States one outcome in the first 20 s and asks a question the learner wants answered	hook
2	Concrete before abstract	A familiar situation or picture appears before the term is defined	animated_scene, story_scene
3	Analogy with a map and a limit	Names what corresponds to what, then says where the analogy breaks	analogy_map (13.5)
4	Chunking and signalling	One idea per chunk of 30 to 90 s; the current part is highlighted, the rest dimmed	step_through_diagram
5	Narration differs from screen text	The voice explains; the screen shows the picture and 1 to 4 keywords	all scenes
6	Worked example, then faded practice	Shows every step with the reason; then repeats with one step hidden for the learner to predict; then a fresh problem	procedure_stepper, predict_then_reveal
7	State after every step (procedures)	A live panel shows the result after each step (diagram, code output, interface)	procedure_stepper
8	Retrieval practice inside the video	A pause of 5 to 8 s on a question, then the answer, at least once every 3 chunks, plus a spaced return to key ideas in the recap	recall
9	Confront the misconception	Says the wrong belief, shows why it fails, then the correct one	myth_vs_fact
10	Relatable context	Uses at least 2 examples from audience.context, clearly marked as examples	story_scene, callout_zoom
11	Transfer	Ends with a question that applies the idea somewhere new	recap plus a question card

Procedure lessons (how to do something) use this template instead of a concept arc: goal and starting state, numbered steps (each with action, reason, state_after), a "common mistake" step, a try-it step with one step hidden, recap. The video must always show the numbered list with the current step highlighted and the state after that step.

Sample opening for the water cycle (use as a gold exemplar in eval/exemplars/): "Have you ever left a puddle in the sun and come back to find it gone? Where did it go? By the end of this video you will be able to trace one drop from the sea to a cloud and back. Think of the sun as a stove and the sea as a huge pot: heat makes water rise as vapour, just like steam. The pot picture breaks in one place: a real pot loses its water, but the water cycle never does. Pause for a moment: what do you think happens to that steam once it cools?"

13.3 Teaching rubric (automatic checks plus an LLM judge)

Each check is pass or fail in code where possible; the judge scores 1 to 5 where judgement is needed. Output to 07_teaching_report.json.

Check	How it is measured	Threshold
Objective stated early	A chunk with role hook or concept containing the objective sentence within the first 20 s	pass
Concrete before abstract	The first example or picture precedes the first definition	pass
Analogy quality	At least 3 mappings, a stated limit, and the limit is narrated	pass (when the concept has abstractness 3 or more)
Narration differs from screen	3-gram overlap between narration and on-screen text	under 30 percent per scene
Chunk length	target_seconds and actual duration	30 to 90 s
Recall frequency	A recall pause of 5 to 8 s at least every 3 chunks	pass
Worked example shows state	Each step has state_after and a visual that changes	pass (procedure lessons)
Misconception addressed	A misconception chunk for each listed misconception (up to 2)	pass
Relatable context	At least 2 illustrative_examples drawn from audience.context	pass
Transfer question	The last chunk ends with transfer_question	pass
Facts grounded	Every factual sentence has a valid facts_used	100 percent
Clarity, accuracy, order, intuition	LLM judge on the spec and transcript	average at least 4.0, accuracy at least 4

Revise loop: if any check fails, give the failures back to the designer once ("fix only these"); then re-check. After two failed attempts the job is degraded and shows which checks failed.

13.4 Audience profile

Add Studio fields: audience (who), level (beginner, intermediate, advanced), context examples (a few local, familiar things such as a market, a mobile phone, a clinic) and language level. The designer must use them. Default context examples may not be hard-coded to one place; if the user supplies none, the designer asks the model to propose neutral everyday examples and marks them as defaults.

13.5 New teaching visuals required by the contract

Details in section 16; summary here: analogy_map, procedure_stepper, predict_then_reveal, worked_example_fade, misconception_flip (a myth_vs_fact variant), relatable_context_card.

14. Architecture changes (tasks T1 to T10)

Each task: write the failing test first, implement, run, commit one file at a time, push.

T1. One lesson designer, no topic-specific branches.

Create aivideo/design/lesson_designer.py that calls the strongest configured model (cloud or local) with 01_analysis.json and the audience profile and writes lesson_spec.json (13.1), validated by Pydantic.
Change the planner so it only converts the spec into scene_plan.json (deterministic code, each scene carries chunk_id). Remove or archive the parallel scene-planning path.
Move the water-cycle plan and the CL01 lesson to eval/gold/ as reference lessons. The production planner must not branch on topic. Test: grep the planner and teaching modules for topic words ("water", "responsive") and fail the build if found.
Acceptance: deleting the analogy from a spec makes the rubric fail; every scene in scene_plan.json maps to a spec chunk; the analogy appears in narration and visuals.

T2. Fix what "Independent mode" means.

Replace the single flag with a planner mode: cloud (strong hosted model), local (Ollama or llama.cpp), basic (rules only).
All three run the analysis and the lesson designer; basic runs a reduced rules version and the UI labels the result "Basic: lower quality" with a visible banner.
Studio default: cloud if a key is present, else local if configured, else basic with a warning. Local model failure never silently becomes basic.
Job record stores planner_mode, model, and degraded (true or false).
Acceptance: with no model configured, Studio shows the banner and the job report says basic.

T3. No silent fallbacks.

Every stage returns ok, degraded or failed with a reason, stored in job_stages (SQLite). A caught exception that is swallowed becomes degraded with the message.
QA ready is false if any stage is degraded or failed. Studio shows "Needs review" and the reasons, never plain "done", unless the user chose strict-off and accepted the warning explicitly.
Add a strict setting (AIVIDEO_STRICT=1) that fails the job on any degraded stage; use it in CI.
Acceptance: kill the analysis stage in a test; the job is degraded, not done.

T4. Real word timing everywhere.

Always align the script to the audio with faster-whisper word timestamps (or Kokoro token timings once verified against Whisper on a sample). Write timing_source into words.json: kokoro, whisper or estimated.
Beat-driven scenes require kokoro or whisper. If only estimated exists, mark the scene degraded.
Acceptance: median word offset under 120 ms against a Whisper reference; each at_phrase beat resolves to a frame.

T5. One renderer and honest quality levels.

Decide and record in DECISIONS.md: Option A, generalise the existing headless-browser renderer (Chrome DevTools Protocol, drawFrame(t) contract, FFmpeg pipe) already used for CL01, which needs no Remotion licence; or Option B, Remotion (see 2B.3 on licensing). Either way the scene types in sections 4, 6B and 16 are components driven by JSON from lesson_spec.json.
Option A tasks: make drawFrame(t) deterministic, capture at 24 or 30 fps, render scenes in parallel workers, cache scenes by content hash, add transitions inside the page (cross-fade, slide), support audio-synced beats from words.json. Measure frames per second of capture and report it.
Quality levels: rename or implement. Draft must still show reveals (not a held slide) or be called "Fast preview". Cinematic must implement real transitions or be renamed. Remove unused parameters.
Pillow stays only for thumbnails and exports.
Acceptance: the same JSON renders a process_flow, a cycle, an analogy_map and a procedure_stepper with beats landing on the right words.

T6. Blocking, teaching-aware QA.

Run automatically at the end of every job, not as a manual step: structure checks (existing), media analyzer (analyze_video.py: loudness, silence, cuts, tone detection, --script speech check), text checks (truncation, placeholders, 28 px minimum, safe area), the teaching rubric (13.3), and a visual critic over a contact sheet (one frame per chunk, at 60 percent of its duration).
"Ready" requires all required checks. Studio never shows plain "done" for a failed run (T3).
Acceptance: a video with a placeholder bullet, a truncated title or a missing analogy is reported "Needs review".

T7. Photos only where they help.

Photo or catalog images are allowed only for hero and context roles. For concept, procedure and analogy chunks use drawn, labelled, structured visuals. The visual director must output a justification ("what this picture teaches"), and the critic rejects a picture whose caption does not relate to the narration.
Always display credits for catalog photos.
Acceptance: no concept scene in the evaluation set uses a keyword-matched photo as its main visual.

T8. Evaluation against NotebookLM.

Create eval/lessons/ with 10 lessons across subjects (include one procedure lesson, one with numbers, one very abstract). Generate with this tool and with NotebookLM; store the NotebookLM reference videos outside Git.
Score each with the same rubric (13.3), plus blind human review: clarity, order, accuracy, visual explanation, engagement.
Write eval/report.md with a table (this tool vs NotebookLM per criterion) and sample frames. Rerun after each prompt, model or template change.
Acceptance: average rubric 4.0 or more; no accuracy score below 4.

T9. Windows-first setup and licences.

Add scripts/setup_tools.ps1 (PowerShell equivalent of setup_tools.sh: ffmpeg, Python venv, requirements, Node, npm install, model downloads, then python tools/doctor.py). Keep both scripts working.
Fill LICENSES.md for every font, model, icon set, photo catalog and sound; the photo catalog especially needs per-photo credit and licence.

T10. Find the single source of truth (do this first).

The workspace described in section 12 has files that the public repo does not (database module, research client, local planners, authored lessons, startup script). Compare the local workspace with https://github.com/ashleypsq369-del/aivideo-, decide which is canonical, and push the canonical workspace to the repository (the owner pushes; agents without credentials report the commands needed).
After that, work in one tree only. Update docs/HOW_IT_WORKS.md (the description in section 12) at the end of each task so it matches the code.
15. Evaluation and acceptance for revision 3

Run after T1 to T6:

Generate five lessons (not the two gold lessons) through the default Studio path.
For each, record planner_mode, stage statuses, the teaching report and the media analyzer report.
A lesson passes only if: no degraded stage, teaching rubric average at least 4.0, analyzer targets met (loudness -19 to -16 LUFS, speech confirmed, silence 4 to 12 percent, no truncated text), and at least 40 percent motion-heavy scenes.
Publish eval/report.md with the table, contact sheets and a plain statement of what still fails.
16. Consolidated catalogue of visuals to add

Everything the earlier sections ask for, in one place, with the new teaching visuals. Status is what the agent should do; Data needed is what the lesson spec must supply.

16.1 Scene types
Scene type	Teaches	Data needed	Motion tied to narration	Section
hook	Curiosity and objective	question, emphasis words	question text, key word highlight	4
agenda	Roadmap	3 to 6 items	cards appear in order	4
section_title	Chapter break	number, title, subtitle	numeral slides in	4
definition	A key term	term, one sentence, icon	card pops, term highlights	4
timeline	Order in time	3 to 6 events from the source	chips and captions appear in order	4
process_flow	Steps and cause and effect	2 to 5 steps	arrows draw on per step	4
cycle	Loops, lifecycles	3 to 6 stages named in the source	arrows draw; each stage lights up when spoken	4
comparison_pair	Contrast	two items with points	highlights alternate	4
big_number	One key statistic	value, label, source ref	count-up	4
table	Small structured data	columns, rows	rows appear in turn	4
chart	Numbers over time	series, unit (from source only)	animated bars and lines	4
illustration_focus	One concept shown	image ref, caption	slow zoom, highlight	4
analogy_split	An idea by analogy	familiar and target pictures	mapping lines drawn one by one	4
flashcards	Review	question and answer pairs	card flip	4
quiz	Check understanding	question, 3 believable distractors, explanation	pause, then reveal	4
recap	Consolidation and transfer	3 to 5 points, transfer question	checklist reveals	4
animated_scene	A process in a place	background, actors, flows	flows draw as stages are spoken	6B
step_through_diagram	A complex diagram	diagram, stops with phrases	camera zooms to each part, others dim	6B
before_after	Effect of a change	two states	wipe from one to the other	6B
callout_zoom	A detail in a bigger picture	base, region, label	zoom with hand-drawn circle	6B
number_line	Scale and order	min, max, markers	markers drop in spoken order	6B
myth_vs_fact	A misconception	myth, fact, explanation	myth card crossed out by a drawn line	6B
story_scene	A relatable example	setting, characters, lines	layered scene, speech bubble	6B
analogy_map (new)	What corresponds to what, and where it breaks	familiar parts, target parts, mappings, breaks_at	each mapping line draws as its pair is spoken; the final line turns red and is labelled "where the analogy stops"	13.5
procedure_stepper (new)	A method, step by step	steps with action, reason, state after	numbered list highlights the current step; the state panel (diagram, interface or code result) updates after each step	13.5
predict_then_reveal (new)	Active prediction	prompt, hidden answer, pause seconds	countdown ring for the pause, then the answer fades in	13.5
worked_example_fade (new)	Moving from guided to independent	full example, then the same with step N hidden	the hidden step shows a question mark until revealed	13.5
relatable_context_card (new)	Connecting to the learner's life	context example, link to concept	the familiar object appears, then a line to the concept label	13.5

Selection rules from earlier sections still apply (hook first, agenda for 3 or more sections, no more than 25 percent plain bullets, no 3 consecutive scenes of one type, at least 60 percent non-bullet scenes, at least 40 percent motion-heavy scenes). New: no scene may use a keyword-matched photo as its explanation (T7).

16.2 Motion techniques (from 6B.2, plus one)

Path draw-on for arrows and cycles; camera pan and zoom between parts; hand-drawn annotation layer (circles, underlines, arrows); layered parallax scenes; word-synced highlight (the key phrase's background wipes in as it is spoken); dim-the-rest focus (all but the current part drops to 30 percent opacity).

16.3 Asset library (from 6B.1)

40 to 60 flat vector actors with a recorded licence and named groups (sun, cloud, raindrop, sea, mountain, river, tree, house, school, clinic, mosquito, bed net, thermometer, test tube, microscope, book, lightbulb, gears, computer, arrows, neutral people, tick, cross, question mark). Add the ones needed by the evaluation set's subjects; each new asset needs a licence header and a parse test.

16.4 Visual recipes by subject

See 6B.4; add: Procedure or skill uses procedure_stepper plus predict_then_reveal; Concept with an analogy uses analogy_map and a story_scene; Concept with a common misunderstanding uses myth_vs_fact.

16.5 Sound

See 6B.5: voice at -19 to -16 LUFS (the workspace targets -16.5, which is within range), optional ducked music, soft reveal sounds with recorded licences, 6-frame crossfades.

17. Decisions the owner must make (record as OPEN in DECISIONS.md)
Planning model. Cloud model for the lesson designer (best quality, costs money, needs internet) versus local only (private, free, lower ceiling). The guide recommends cloud as the default with local as a switchable option; the owner decides.
Renderer. Generalise the existing headless-browser renderer (no Remotion licence, more engineering) or adopt Remotion (faster to build, licence terms in 2B.3). Decide before T5.
Photos. Whether to keep the local photo catalog at all, and if so who verifies licences and credits.
Hand-authored lessons. Confirm that the water-cycle plan and CL01 move to eval/gold/ as reference examples.
Audience defaults. Who the default audience is and where the context examples come from.
Strict mode. Whether production runs strict (fail on any degraded stage) or lenient (warn and allow download).
18. Teacher personas: unique voice, teaching method, visuals and interactivity (revision 4)
18.0 Principle

Each teacher is a complete delivery system, not just a different voice: how they talk, how they teach, how their pictures look and move, and how the learner interacts with them. Three rules hold for every persona:

Same facts, different delivery. Every persona teaches the same must-teach core (the objective and facts marked core in the analysis). Personas may add or skip enrichment, but never change a fact. The same fact-grounding checks run on all of them.
Personas are built on evidence-backed needs, not "learning styles". Matching teaching to a self-reported visual, auditory or kinesthetic style is not supported by good evidence. Personas differ by prior knowledge, goal and time, confidence, language level and accessibility needs. The strongest-supported adaptation is prior knowledge (scaffolding that helps beginners can slow experts down).
Whether matching helps is a hypothesis to test (18.8), not a claim to market.
18.1 Character sheets (the five defaults; each is a preset over the settings in 18.3)
	The Guide	The Mapper	The Challenger	The Coach	The Storyteller
Learner situation	New to the subject, or nervous	Knows pieces, has gaps	Knows the basics, wants depth	Deadline, exam or job	Curious, learns through meaning
Voice and narration	Slow, warm, short sentences, "we", names each small win	Calm and organised, "you already know... now add...", signposts links	Direct, questions first, shorter explanations, invites disagreement	Brisk, crisp, "key point", "exam tip", short imperatives	Vivid, scene-setting, past or present tense narrative, suspense
How they teach	Small steps, definition then example, worked examples, frequent easy recall	Quick diagnostic, links new ideas to known ones, fills the gaps found	Problem first, fewer worked steps, edge cases, "why" and "what if"	High-yield points, heavy self-testing, memory aids, review schedule	Story or analogy first, big picture, then the detail, then recap the story
Visual signature	Soft rounded shapes, large type, generous space, one idea per screen, literal labelled pictures, step counter	Diagram-first: growing concept maps, colour-coded categories, zoom in and out, "known to new" bridges	Minimal, dense grid, one accent colour, graphs, equations and code, counter-examples	High contrast, checklists, countdown rings, question cards, "high-yield" badges	Illustrated layered scenes, characters, parallax, a clear narrative arc
Motion style	Gentle ease-out, nothing sudden, long holds	Smooth pans and zooms between parts	Quick cuts, instant reveals, hidden answers	Brisk wipes, timers	Cinematic drifts, scene transitions
Interactions	"Got it" and "Show me again" buttons, easy picks with hints, tiny predictions	Click a node to expand, drag to connect, diagnostic that colours the map known or unknown	Predict first, three-level hint ladder, sliders for "what if", "try to break it"	Timed quiz, confidence rating, mistakes list, spaced review cards	Tap objects in the scene to reveal an explanation, choose-your-path "what would happen if"
Typical scene mix	hook, process_flow, procedure_stepper, recap	step_through_diagram, analogy_map, callout_zoom	predict_then_reveal, before_after, chart, myth_vs_fact	definition, flashcards, quiz, recap	story_scene, animated_scene, analogy_split, hook

Labels shown to the learner must be respectful ("Small steps", not "baby steps") and must not tell a learner what type they are. Show the teacher's description and let the learner override it.

18.2 Same fact, five deliveries (use as a test fixture, tests/fixtures/persona_samples.json)

Fact: water evaporates when the sun heats it (true at temperatures well below boiling).

Guide: "Let's take this one small step at a time. Picture a puddle in the sun. The sun warms the water, and the water slowly turns into an invisible gas called vapour. That is called evaporation. Say it with me: evaporation. Great, that is step one done."
Mapper: "You already know that heat makes a kettle steam. Evaporation is the same idea, just bigger: sun in, vapour out. Keep the kettle in mind, because every new stage we meet will attach to it."
Challenger: "A puddle vanishes at 20 degrees, far below boiling. How? Pause and guess. Evaporation is not boiling: surface molecules with enough energy escape at any temperature, which is why wind and humidity change the speed. What changes if the air is already full of vapour?"
Coach: "Key term: evaporation, liquid to gas, driven by the sun's heat. Likely exam question: what drives evaporation? Answer: the sun's heat. Cover the screen and say the definition now."
Storyteller: "It is noon, and the puddle outside the school gate begins to shrink. Where is it going? Up, quietly, as invisible vapour, lifted by the sun's warmth. That journey has a name, evaporation, and it is the first chapter of a story that never ends."

Each sample is illustrative script quality, not final copy. The agent must keep the facts identical when generating real lessons.

18.3 Teacher profile schema (personas/<id>.json, validated by Pydantic)
json
{
  "id": "guide",
  "display_name": "The Guide",
  "description_for_learner": "I go in small steps, check you are with me, and never rush.",
  "voice": {"tts_voice": "af_heart", "speed": 0.92, "pause_scale": 1.3},
  "narration": {
    "sentence_max_words": 14, "person": "we", "vocabulary": "plain", "readability_max_grade": 7,
    "question_rate": "low", "encouragement": "high", "humor": "light",
    "signature_moves": ["names each small win", "asks the learner to say the new word"],
    "never": ["jargon before it is defined", "more than one new idea per chunk"]
  },
  "teaching": {
    "step_size": "small", "scaffolding": "full_then_fade", "structure": "bottom_up",
    "recall_every_chunks": 2, "recall_difficulty": "easy", "chunk_seconds": [20, 45],
    "examples_per_concept": 2, "diagnostic": "optional"
  },
  "visual": {
    "tokens": {"palette": ["#F7F1E5", "#2F5D50", "#E9A23B"], "font": "rounded-sans", "corner_radius": 16,
               "stroke": "smooth", "roughness": 0, "density": "low", "min_text_px": 36},
    "scene_weights": {"hook": 1, "process_flow": 3, "procedure_stepper": 3, "animated_scene": 2, "recap": 1},
    "motion": {"easing": "ease-out", "speed_scale": 0.8, "hold_scale": 1.3},
    "image_policy": {"labelled_diagrams": "code_drawn", "illustrations": "asset_library", "generative": "hero_only"}
  },
  "interaction": {
    "types": ["got_it", "show_again", "easy_choice_with_hint", "tiny_prediction"],
    "hint_levels": 1, "feedback_tone": "warm", "adaptive": {"wrong_twice": "insert_small_steps_review"}
  }
}

Defaults for the other four follow the sheet in 18.1. Pace is stored as words per minute targets and a pause scale; treat values as starting points to tune from listening tests, not research-derived constants.

18.4 Visual identity system (how each teacher generates and shows visuals)
Style tokens drive the renderer. Palette, font, corner radius, stroke style, roughness (hand-drawn look via roughjs), density, minimum text size, motion easing and speed come from visual.tokens and visual.motion. The same JSON scene renders in all five identities.
Re-skin the asset library, do not regenerate it. Vector assets (section 6B.1) are drawn with token colours and strokes, so each persona gets a consistent look at near-zero cost and with accurate shapes.
Scene weights pick the visuals. The designer biases scene types by scene_weights, but the must-teach core scenes always appear (for example every persona gets a diagram of the cycle).
Labelled diagrams are always code-drawn. Anything containing text, arrows, labels, numbers or steps is drawn from structured data (SVG, Mermaid, Graphviz, Remotion or the browser renderer), never from a text-to-image model, because generated images misspell text and misplace parts.
Generated illustrations are optional and fenced. Allowed only for hero and context pictures, behind a flag, with: one persona style prompt, a fixed reference or seed where the provider supports it, no text inside the image (labels are overlaid by code), no real people or logos, a visual critic pass that checks the picture matches the narration, caching by (lesson, persona, prompt hash), and a licence note for the provider's terms.
Motion presets per persona (section 5.1 vocabulary scaled by speed_scale and hold_scale).
Visual critic checks identity: a rubric question "does this frame match the Guide's visual signature?" on the contact sheet.
18.5 Interactive lesson player (a video file cannot be interactive)

An MP4 plays straight through. Interactivity needs a web lesson player that renders the lesson spec live, with the MP4 as a fallback export.

One codebase, two outputs. The same scene components (browser renderer or Remotion) run in the player in real time, and are captured frame by frame to produce the MP4 export. Persona tokens and interactions are part of the spec.
Player features: play and pause, chapter list, speed control, captions, progress saving, keyboard and touch support, and buttons "slower", "faster", "explain differently", "show an example", "skip".
Interaction types (each is an interaction object on a chunk):
Type	What the learner does	Used mainly by
got_it	Taps to continue; "show me again" replays the chunk	Guide
predict_then_reveal	Chooses or types a guess, then sees the answer	Challenger, Guide (easy)
choice_with_feedback	Picks an answer; feedback explains why	all
hint_ladder	Reveals hints one at a time (3 levels)	Challenger, Coach
reorder_steps	Drags steps into order	Guide, Coach
hotspot_reveal	Taps parts of a picture to open explanations	Storyteller, Mapper
slider_what_if	Moves a slider and watches the result change	Challenger
expand_node / drag_connect	Opens or links nodes in a concept map	Mapper
choose_path	Picks "what would happen if..." and sees a branch	Storyteller
confidence_rating	Rates how sure they are before seeing the answer	Coach, Challenger
flashcard_flip	Flips a card; result feeds the review schedule	Coach, Guide
Interaction object (abridged): {"type": "choice_with_feedback", "prompt": "...", "options": [...], "correct": 1, "feedback": {"correct": "...", "wrong": "..."}, "on_wrong": "chunk_id_of_remediation", "pause_seconds": 6}. Feedback wording comes from the persona's narration style.
Events recorded (anonymous): {lesson_id, persona, chunk_id, interaction, response, correct, latency_ms, replays, speed_changes}.
Adaptation rules (hypotheses to test, off by default): two wrong answers in a row on a concept inserts a short small-steps explanation for that concept; a run of fast correct answers offers a skip or an extension; "too fast" lowers the pace scale and lengthens pauses.
Accessibility: everything works by keyboard, captions on by default, reduced-motion setting, high-contrast option, dyslexia-friendly font option, screen-reader labels for controls.
Privacy: anonymous learner IDs, store the minimum, show what is stored, ask consent (extra care for minors), and check the applicable data protection law before collecting learner data.
Licensing note: if the player uses Remotion's Player component, the "Remotion for Automators" terms in 2B.3 apply to the organisation; a custom player on the existing browser renderer avoids that.
18.6 Distinctness and fidelity checks (automatic, in qa/persona_checks.py)
Check	How	Threshold
Facts identical	Every must-teach fact appears in each persona's version; no persona adds a claim outside the source	100 percent
Narration style in range	Average sentence length, question rate, readability grade, second-person share per persona	inside that persona's schema range
Pace in range	Narration words per minute and pause lengths	inside range
Visual tokens applied	Rendered palette, font and minimum text size match the persona tokens	100 percent
Scene mix	Share of preferred scene types for the persona	at least 50 percent of its scene_weights types used
Distinctness	A blind LLM judge reads transcripts and sample frames of five versions of the same lesson and names the persona	at least 80 percent correct
Rubric parity	Teaching rubric (13.3) score for each persona	at least 4.0, none below 4 on accuracy
Interaction coverage	Each persona uses at least 3 of its interaction types in a lesson	pass
18.7 Learner intake and matching
Intake form: 6 to 8 behaviour questions, one free-text box, a short diagnostic quiz on the subject.
learner_profile.json: prior knowledge level (from the diagnostic, not self-report alone), goal, time per session, confidence, language level, accessibility needs, device and bandwidth, context examples.
An LLM turns the free text into profile fields with confidence values and shows the result back for correction. The matcher recommends a teacher with a one-line reason, and the learner can choose any teacher.
Teachers open with a short "how we will learn" statement of up to 15 seconds. They only promise reminders when reminder delivery is enabled. Learners who use spaced repetition get flashcard export (Anki CSV), a review schedule and reminders; spacing needs follow-up reviews that a single video cannot supply.
18.8 Tasks (write the failing test first, one file per commit)

P1. personas/ folder with teacher_profile schema, validator and the five default profiles. Accept: all five validate; missing fields fail. P2. Lesson designer takes teacher_profile and learner_profile and writes lesson_spec.json with persona-specific pace, step size, scaffolding, tone and interactions, with a shared must-teach core. Accept: five specs from one analysis share identical core facts. P3. Narration style: persona prompt plus a stylometric validator; TTS voice and speed mapping; pause scaling. Accept: style metrics inside ranges; assign voices from those installed, and where fewer voices exist than personas, differentiate by speed and style and say so. P4. Visual identity: token-driven theme engine, asset re-skinning, motion presets, scene weights. Accept: one JSON scene renders in five visible identities. P5. Optional generative image pipeline with the policy in 18.4 (flagged, cached, critic). Accept: no generated image contains text; labelled diagrams are never generated images. P6. Interactive web player with the interaction types above, events, adaptation rules and MP4 export from the same components. Accept: the same lesson plays interactively and exports an MP4 with identical scenes and timing. P7. Learner intake, diagnostic, matcher, teacher self-description opening, flashcard export and review schedule. Accept: free text becomes a validated profile shown back to the learner. P8. Persona checks (18.6) and the evaluation study below. P9. Privacy and consent for learner data, retention limits, and an opt-out; record in DECISIONS.md.

Pilot first: evaluate the Guide and the Challenger with real learners against a strong default before expanding the study to the other three. All five profiles can be available to learners who choose them. Availability is separate from evidence of effectiveness.

Evaluation study (for the product owner and any researcher involved): randomly assign learners to the matched teacher or a single strong default; give a short test straight after and again after a week; compare scores, completion, and learners' rating of clarity. Record the hypotheses beforehand, obtain consent, and report results even if matching shows no benefit.

18.9 Decisions for the owner (record as OPEN)
Pilot with two personas or build all five at once (recommended: two).
Whether the interactive player replaces the MP4 as the main product, or the MP4 stays primary with the player as an add-on.
Custom player on the existing browser renderer or Remotion's Player (licence).
Whether to allow generated illustrations at all, and which provider and licence terms are acceptable.
How learner data is stored, for how long, and who may see it.
Voice availability: how many distinct voices can be licensed and installed.
19. Teacher agents: the duty to teach through the videos they generate (revision 5)

Two different "agents" appear in this file. The coding agent is whoever builds the repository by following this guide. A teacher agent is a feature inside the product: each of the five teachers in section 18 runs as an agent that produces videos for a learner. This section is about the second kind.

19.0 Definition

A teacher is a software agent that owns a learning outcome for a learner (or a class) and uses generated video as its way of teaching. Its work is judged by what the learner can do afterwards (checked immediately and again later), not by whether a video was produced or watched. It is software, not a person: it must never claim feelings, qualifications or certainty it does not have.

19.1 Duties
Understand the learner: read the learner profile and run a short diagnostic when prior knowledge is unclear.
Set an objective and a success criterion for each video (for example: the learner answers at least 80 percent of the core retrieval questions now and after a delay; the threshold is a starting value to tune).
Design the lesson with the delivery methods in 13.2 and its own persona (18.1).
Produce the video by calling the pipeline tools (19.3), choosing visuals, analogies, examples and pace within its persona.
Review its own work before release, as a teacher would (19.8).
Deliver with checks: interactions and recall questions inside the lesson.
Assess: read the results (answers, hints used, replays, confidence).
Adapt: make a remediation video, an extension, or change approach when the evidence says the lesson did not work.
Schedule spaced reviews and make short review videos.
Report to the learner (what was covered, what is secure, what to do next) and, if there is one, to the instructor.
Stay truthful: never change a fact, say so when the source does not cover a question, and show where facts come from.

Not duties: medical or legal advice beyond the source, awarding official grades or certificates, or collecting data that the teaching does not need.

19.2 The teaching loop (one state machine per learner and topic)
State	Input	Output (artifact)	Exit when	If it fails
INTAKE	learner form, topic, sources	learner_profile.json	profile validated and shown back to the learner	ask the learner; do not guess silently
DIAGNOSE	profile, source analysis	diagnostic result in learner_state.json	prior-knowledge level recorded with evidence	fall back to the stated level and mark it unverified
PLAN	objective, analysis, persona	teacher_plan.json (objectives, series plan, success criteria, review dates)	plan passes schema and covers the must-teach core	revise once, then report
PRODUCE	plan	lesson_spec.json, assets, narration, video	all pipeline stages ok	mark degraded, never present as ready
SELF-REVIEW	video, transcript, contact sheet	self_review.json	rubric passes (13.3 plus persona checks 18.6)	fix and re-render, at most twice
DELIVER	approved video or player lesson	learner session	learner finishes or leaves	save position
CHECK	interaction events, quiz answers	learner_state.json updated (mastery per concept with evidence)	core questions answered	record "not completed" honestly
ADAPT	learner state	remediation or extension plan, change of approach	next step chosen with a written reason	default to a review of the weakest concept
REVIEW	schedule	short review video or cards	delayed check recorded	reschedule
19.3 Tools the teacher agent may call (all deterministic, validated, logged)

read_learner_state, write_learner_state, ask_learner, ingest_source, analyze_source, design_lesson, generate_diagram, generate_illustration (flagged, 18.4), synthesize_narration, render_video, run_qa, create_questions, schedule_review, search_references (optional, source-cited).

The agent never writes the final video or any text directly into a published lesson. Everything it produces passes through lesson_spec.json validation, the grounding checks, and the QA gates, so a persuasive agent cannot bypass them.

19.4 Decision rights and guardrails
The teacher may decide	The teacher may not
Analogies and examples (from the source or marked as illustrative)	Change, add or hide a fact, or assert anything outside the source
Scene types within its persona weights, pace, step size	Skip QA, or publish a degraded video as ready
When to add a review, remediation or extension	Exceed the budget, tool-call limit or time limit
How to word feedback in its persona	Run arbitrary code, or call tools not on the list
What to ask the learner next	Store extra personal data, or contact the learner outside the agreed channel

Limits: at most 2 revise cycles per video, a maximum number of tool calls per lesson, and a cost cap per lesson. On reaching a limit the agent stops and reports exactly what is incomplete.

19.5 Artifacts per teaching session
teacher_plan.json: objectives, success criteria, the series plan (videos with prerequisites and review dates).
teacher_notes.md: why it chose this analogy, pace and visuals (for instructors and reviewers; not shown to the learner unless asked).
learner_state.json: per concept, mastery level with the evidence behind it, last seen, next review.
lesson_spec.json, the video or player lesson, self_review.json, 07_qa_report.json, outcome_report.json.
19.6 Outcome measures (what "the teacher did its job" means)

Immediate check score on core questions; delayed check score after about a week (the most meaningful measure); mastery per concept; time to mastery; completion; replays and hint use; confidence compared with correctness (calibration); learner rating of clarity. Do not report views or watch time as success. Report results honestly, including when a teacher's lessons did not work, and do not claim that a teacher caused an improvement without a controlled comparison (18.8).

19.7 Series and review planning
For a broad topic the teacher splits the material into a sequence of 3 to 8 minute videos, each with one objective and a prerequisite order.
A placement quiz lets learners skip what they already know.
Short review videos (around 1 to 2 minutes) and flashcards follow at growing intervals (for example 1, 3, 7 and 21 days as a starting schedule to test).
Remediation videos are made on demand for the specific concept a learner missed, in the same persona.
19.8 Self-review step (before any video reaches a learner)

Run the persona as reviewer: "You are the Guide. Read the transcript and look at the contact sheet. Does this video teach the stated objective to this learner? List the three most confusing moments, any place where narration repeats the screen, and any place that does not match your teaching style." The findings plus the automatic QA decide whether to revise. Keep the review output in self_review.json. At most two revisions, then report.

19.9 Learner memory and privacy

Per-learner state uses an anonymous ID, stores only what teaching needs, shows the learner what is stored, can be deleted on request, and treats minors with extra care (consent, minimal data). Check applicable data protection law before launch. Teachers must not infer or record sensitive traits (health, religion and so on) from learner behaviour.

19.10 Tests (the agent must add these)
Simulated learner scenarios: a beginner who fails recall twice must receive a small-steps remediation; an advanced learner who answers fast must be offered an extension; a learner who says "too fast" must get a slower pace. These test the logic; they do not prove real learning.
Fact integrity: all five teachers produce identical must-teach facts for the same source.
Failure injection: disable a pipeline stage; the teacher must report a degraded result and must not say it succeeded.
Limit enforcement: a run that would exceed the cost or revise limit stops and reports.
Persona fidelity: the persona checks in 18.6.
Real evidence: the randomised study in 18.8 is the only way to show that a teacher actually helps; do not claim it beforehand.
19.11 Tasks (failing test first, one file per commit)

A1. Teacher state machine (teacher/loop.py) with the states in 19.2 and persisted state per learner. Accept: each state writes its artifact; failures follow the table. A2. Tool wrappers (teacher/tools.py) around the existing pipeline stages with schemas and logs. Accept: the agent cannot publish except through run_qa passing. A3. Teacher system prompts from the persona profiles (18.3), including the self-description opening. Accept: the five prompts produce distinct style metrics (18.6). A4. Diagnostic and learner_state.json mastery tracking with evidence. Accept: mastery changes only from recorded answers. A5. Series planner and review scheduler (teacher/series.py), cards export. Accept: a broad topic becomes an ordered set of videos with review dates. A6. Adapt rules and remediation generation. Accept: the simulated-learner scenarios in 19.10 pass. A7. Self-review and outcome report. Accept: a lesson with a seeded flaw fails self-review and is revised or reported. A8. Limits, cost cap, logging, privacy controls and deletion. Accept: limit and deletion tests pass.

Pilot: run the Guide and the Challenger through A1 to A8 on one topic with a handful of real learners before building the other three, and compare delayed check scores with a single default teacher (18.8).

19.12 Decisions for the owner (record as OPEN)
How much autonomy teachers get at first (recommended: the agent proposes the plan and a human approves it during the pilot).
Whether one learner can have more than one teacher over time.
Who sees teacher_notes.md and outcome_report.json (learner, instructor, both).
Whether the product reports outcomes to institutions, and what consent that requires.
Cost per learner per lesson that the business can sustain, which sets the cost cap.