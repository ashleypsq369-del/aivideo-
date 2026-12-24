# Visual design engine memory

This document records the intended design contract so future engine work and
future custom design additions follow the same rules.

## The five runtime passes

The runtime implementation is aivideo/design_skills.py. These are deterministic
code stages, not downloaded agents or a foundation model. The passes are:

1. source-understanding: identify the teaching role, subject context, source
   evidence, and safe visual route.
2. design-retrieval: prefer an exact compatible lesson design. A cross-lesson
   match may provide a layout family only. It must never contribute facts,
   labels, examples, or images to a different source.
3. scene-composition: choose a layout from source meaning and the selected
   Basic or Detailed treatment. Use the chosen Auto, Light, or Dark theme.
4. narration-motion-sync: keep visual beats tied to the spoken explanation,
   with slower holds for auditory and reading/writing preferences and action
   cues for kinesthetic preferences.
5. design-quality-gate: record grounding, setting compliance, and fallback
   warnings. Unsupported details must not be invented to fill a scene.

For source-led lesson and non-lesson text, the runtime can compose distinct
equation, data graph, chronology, relationship, cause/effect, process,
comparison, practice, software-window, and editorial text scenes. These routes
use authored HTML, CSS, SVG, local subject icon packs, Rough.js for marker
outlines, and anime.js plus CSS fallbacks for path drawing and narration-timed
reveals. Relationship edges are emitted only for explicit source verbs such as
contains, causes, produces, transforms, depends on, and connects. Unsupported
relationships are not added to fill a diagram. Source design retrieval checks
registered v28 subject designs before falling back to generated layouts and
records the selected design ID. Process scenes use a connected open diagram;
comparisons use open text fields; timelines use a source-labeled chronology;
equations show the explicitly stated transformations; text-only scenes use a
typographic reading surface. These are a growing set of bounded composition
recipes, not open-ended illustration for every subject.

The generated per-scene contract is stored in scene_plan.json and
visual_authoring_report.json under design_skill_contract.

The local Scene Design Playground is served at `/design-playground`. Its
`/api/design-playground/design` endpoint accepts source sentences and compiles
one preview scene. It reports the detected subject, confidence/evidence, route,
source-backed design choice, warnings, and compiler errors. Automatic routing
is cue-based and bounded. Low confidence and renderer limitations should be
shown to the user; do not describe this as arbitrary open-ended design
intelligence. The page has examples for mathematics, process, comparison,
biology, and software, plus controls for teaching format, explanation depth,
teacher persona, learner presentation, visual detail, theme, and layout. The
playground displays pasted text verbatim; the production narrator applies the
selected teacher and explanation depth when it generates a lesson script. The
playground has separate Engine authored and Library guided composition modes.
Engine authored mode keeps the semantic surface chosen for the source while
composing new HTML and SVG. It uses library grammar, colors, component shapes,
and motion timing, without copying a donor scene's DOM or lesson content.

Design grammar is read from the registered HTML files. It extracts CSS palette
and scene-background rules, window/application surfaces, component signatures,
and animation anchors. A new HTML composition uses those patterns and colors
while rendering only the current source's evidence. Automatic color mode adds
a subject palette for biology and health, mathematics and physical sciences,
and humanities; users can instead select the learned library palette or a
specific palette. In engine-only previews,
the engine still selects the surface implied by the source, such as a browser
exchange or process diagram. It excludes donor scene DOM and donor lesson text.
This is deterministic retrieval and composition, not model training or
arbitrary DOM cloning. Exact authored scenes still use their original player.
Cross-lesson references do not copy their lesson text or scene DOM.

Editable DOM fragments are indexed from v68 and the general players, but
automatic filling is conditional. A fragment with many ambiguous text slots
can fail grounded coverage and fall back to an engine composition. The audit
report must show that fallback. A selected library grammar reference does not
mean the original fragment was filled or rendered.

The editor can export v68 and general-player changes as JSON. Import those
files in the Playground to save them under visual_library/custom_designs/edits.
Video capture loads the saved edit pack into its isolated browser profile.
The import endpoint validates the JSON and clears source/profile caches.

Generated editable HTML scenes support subject-adaptive, learned-library,
`v41_blue`, `warm`, `forest`, `violet`, and `paper` palettes independently of
Auto/Light/Dark theme. Their motion uses drawn SVG paths, stable scene context,
and phrase-aligned reveals driven by narration sentence timing and stable DOM
targets. For new detailed compositions, the active HTML design grammar supplies
source palette and motion tempo. This is
still simpler than authored v68 scene timelines. Exact v68 matches retain
their original design and motion; cross-scene references supply structure and
visual grammar, not copied lesson DOM or content. New compositions use stable
HTML IDs, SVG paths, and sentence-aligned animation targets. The runtime has
fewer motion patterns than a fully hand-authored v68 timeline, so the two are
not equivalent.

## Design source policy

- Basic: basic general scenes, then the existing v28 renderer.
- Detailed text and visual summary: subject-general and basic general scenes,
  with v68 custom illustrations excluded.
- Detailed animated explainer: exact v68 scenes for custom illustration slots,
  general scenes for reusable roles, then v28 and the adaptive HTML/SVG
  composer where no source design fits.
- Exact source matches use lesson and scene identity. Cross-lesson similarity
  is a layout reference, never a native scene substitution.
- Non-lesson sources use the same source analysis and composition logic, then
  adapt only source-backed labels and evidence into a generated layout.
- Keep narration depth, teacher persona, learner preference, visual detail, and
  theme as separate inputs. Learner preference changes delivery and visual
  density, not source facts.

## Adding custom designs later

Put an HTML file under visual_library/custom_designs/, then register it in
visual_library/design_sources.json with one supported layer:
v68, general_subject_v26, general_basic_v26, or general_v26.1. v41 remains a
legacy compatibility layer and is not the active library.
The file needs scene IDs in L###-S## form and the corresponding public scene
contract. Restart the app after changing the manifest so the cached catalog is
reloaded. Preserve the user's original design file and its own license.

## Downloaded upstream material

Six relevant official Anthropic skill packs are preserved under
skills/upstream/anthropics/, pinned to the commit in
visual_library/anthropic_skills_manifest.json. Their original license files
are kept in each folder. They are specialist references, not a universal
subject library. The video engine applies only the portions that fit
source-grounded teaching; it does not run their unrelated artifact scripts.
