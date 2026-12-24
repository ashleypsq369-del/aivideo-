# Add custom scene players

The active authored lesson source is `scene_visuals_v68.html`. Its exact-ID
scenes take priority for detailed illustrated lesson moments. The two general
players supply reusable scene roles, and v28 is the editable fallback.

To add another compatible authored player, copy its complete HTML file into
this folder, then add a source entry to the sibling `design_sources.json` file.
Example:

    {
      "layer": "v68",
      "path": "visual_library/custom_designs/my_new_scenes.html"
    }

Supported layers are v68, general_subject_v26, general_basic_v26, and
general_v26.1. An authored player must expose the `SC` scene list and
`window.engine.scenes/load/play` control API. Scene IDs use the form
`L###-S##`. The engine uses exact IDs or exact titles for native lesson
designs. Cross-lesson matches are layout references only; only style, layout,
component, and motion patterns transfer to newly composed scenes.

For detailed scenes that match an existing lesson slot, the engine loads the
real authored HTML and keeps its app surfaces and animation steps. For an
unmatched scene, the design skills classify the teaching intent, retrieve a
layout family from the source catalog, extract its visual and motion tokens,
and compose within the engine's supported HTML/SVG routes. This is a
deterministic compiler, not a model trained on the source file. It does not
yet recreate every arbitrary interactive UI from scratch.

Restart the app after adding a file or editing the manifest because the design
catalog is cached while the process runs. Keep source attribution and license
information with the file.
