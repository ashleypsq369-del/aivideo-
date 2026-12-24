# Editable design template index

`index.json` is generated from the local source players. It contains blankable
scene fragments, renderer metadata, app surfaces, and animation target hints.
The extractor refreshes the index when a source file changes.

Current inventory:

- v68: 300 rendered scene fragments.
- Subject general v26: 1,970 rendered scene fragments.
- Basic general v26: 1,970 rendered scene fragments.
- v28: 198 registered templates and their editable field definitions.
- General renderers: shared component profiles for the 32 renderer types.

For v68 and both general players, `html_template` preserves the window and
component structure while replacing text and accessible labels with `slot`
tokens. The source player's stylesheet is stored once in `player_runtimes`.
`instantiate_template()` fills HTML slots with escaped values, and
`render_template_document()` creates a standalone design preview without the
source player's taskbar or playback controls. General renderer records also
include stable motion-step times and selector hints.

The video authoring planner resolves a detailed scene to a library template
reference. The compiler checks that template's app surface against the scene
role, fills content-bearing slots only with the title or source-derived phrases,
and validates that every visible content slot is filled. It re-times the
template's extracted motion targets across the narration and syncs full-sentence
captions. If role matching or slot coverage fails, it uses the source-grounded
semantic composition renderer instead of exporting an incomplete template.
Exact matched scenes continue through their original source player. The v28
registry is indexed with editable field metadata; its runtime modules remain
the renderers for those registered templates.

Refresh the index with:

```powershell
python -c "from aivideo.design_template_library import extract_library; extract_library()"
```
# Importing authored canvas edits

The v124 visual canvas can export a `design_template.json` containing per-scene
commands. To make those authored edits available to the HTML scene renderer,
set `AIVIDEO_CANVAS_EDITS_FILE` to the saved JSON file before starting the
Studio server. The bridge applies commands for the selected source scene to a
copy of its template, so the original v118/v124 scene remains unchanged. Scene
keys in the export are the original IDs such as `L073-S06`.

Supported imported edits are text/HTML replacements, safe inline style and
position changes, hide/show/remove, and added text, box, circle, arrow, button,
icon, and window elements. HTML is sanitized and external URLs and executable
content are removed or rejected. Save/export from the canvas first; pointing
the engine at the canvas HTML alone does not import browser local storage.

The canvas does not supply semantic source-to-slot planning. The normal authoring
path still has to bind the lesson's source facts and narration to the template.
