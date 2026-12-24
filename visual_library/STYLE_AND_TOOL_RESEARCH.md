# Visual style and rendering tools

This is the engine's verified local design-tool note. Rendering style is kept
separate from source analysis: a style changes presentation, while lesson
claims, labels, and narration remain tied to the supplied source.

## Local capabilities

- HTML and native SVG scene authoring builds editable shapes, diagrams,
  labels, windows, and stable animation targets. Locally bundled Rough.js adds
  sketch-stroke geometry to marker-board scenes; Anime.js animates SVG and DOM
  targets against the narration cue timeline.
- Pillow, Matplotlib, and the local animation primitives render raster scenes,
  charts, and timed motion.
- Existing Lucide, Bootstrap, Tabler, Material Design, and Devicon packs supply
  subject and software icons. Their upstream notices remain with the packs.
- The generated `assets/catalog.json` indexes those icons with subject tags,
  source, and license provenance. A local Twemoji subset adds color illustrations
  for science, animals, plants, weather, school, tools, devices, and space.
  Detailed generated HTML scenes can embed relevant illustrations locally and
  include the Twemoji attribution. See `ASSET_CATALOG.md` for the verified
  inventory and limits.
- The local Twemoji computing subset is credited in
  `twemoji-computing/ATTRIBUTION.txt` and its CC BY 4.0 graphics license is
  included in that folder. The new emoji preview preset uses a short
  source-keyword map and browser emoji glyphs; it does not inject decorative
  emoji unrelated to the source.
- The video style selector supports Automatic, Classic, Whiteboard marker,
  Kawaii, and Anime inspired palettes. The design playground additionally
  previews Editorial and source-matched Emoji treatments. The Anime preset is
  a general cel-shaded graphic treatment, not an imitation of a named artist,
  studio, or franchise.
- Whiteboard HTML bundles Caveat and Kalam Latin WOFF2 files, with system font
  fallbacks for unsupported glyphs.
- The browser authoring runtime, selected fonts, and license notices occupy
  about 228 KB in each job that generates HTML scenes. They are copied once per
  job, then shared by that job's scene files. They are served locally and do
  not call a CDN.

## Research and integration decisions

| Tool or asset | License checked | Decision |
|---|---|---|
| Rough.js 4.6.6 | MIT | Bundled. Draws SVG marker outlines around source-grounded scene components. |
| Anime.js 4.5.0 | MIT | Bundled. Runs narration-cued SVG line reveals, element reveals, and focus pulses in generated HTML scenes. |
| SVG.js | MIT | Studied, not added. The compiler already authors editable native SVG and CSS animation, so the runtime would add code without unlocking a current missing capability. |
| Manim Community | MIT | Studied, not added as a dependency. The engine already uses Matplotlib and subject-specific math, geometry, and animation renderers. Manim is a good future specialist renderer for dense mathematical derivations, but it is a Python dependency stack, not a general any-subject design model. Manim examples and character assets can have separate copyrights. |
| Rive runtimes | MIT | Studied, not added. Rive files still require authored assets and a compatible runtime; its editor and community files have separate terms. It does not infer a scene from source text. |
| Caveat and Kalam fonts | SIL Open Font License 1.1 | Bundled as WOFF2 Latin subsets with the required license files. Unsupported glyphs fall back to installed fonts. |
| Twemoji artwork | CC BY 4.0 | Existing computing icons retain attribution. New preview labels use system emoji glyphs rather than copying extra Twemoji files. |
| FLUX.1 schnell weights | Apache 2.0, according to its model card | Not downloaded. Its 12B weights are a large separate image-generation model and would substantially increase engine storage and hardware requirements. The license alone does not make it a built-in image engine. |

## Practical limits

These controls select visual treatments for supported scene layouts. They do
not make the deterministic layout compiler understand every possible subject,
produce arbitrary detailed illustrations, or generate new image assets by
themselves. Source understanding, subject-specific composition, asset
retrieval, and validation remain separate compiler steps. Use the design
playground with representative sources to inspect each treatment before
production.

## v68 composition behavior

The v68 HTML player remains the exact source for lessons with registered v68
scenes. For uncovered source text, the generated HTML renderer now reuses its
visual grammar for browser/server exchanges: a blue desktop stage, separate
browser and server windows, a page/file structure, and amber request and green
response paths. The paths, file lookup, and returned page reveal on
source-matched narration cues. Scene text, icons, colors, and targets stay
editable HTML/SVG. The renderer does not invent filenames, URLs, command output,
or page copy when the supplied source does not provide them.

The browser/server scene was rendered from a source paragraph and checked in
Chrome. The generated page loaded with no JavaScript errors; request, resource,
response, and page elements appeared on their matched narration beats. A
captured preview is stored at
`output/previews/style_research/v68_browser_server_return.png`.

## Local image selection

The generated HTML path can select one of five locally indexed NASA or USGS
images when the source names its subject. The USGS water-cycle diagram requires
the source to mention evaporation, condensation, and precipitation. Matching
assets are converted to WebP in memory, embedded in the scene, and credited in
the figure. The compact Twemoji subset remains available for individual named
objects such as flowers, bees, devices, and tools. Basic and text-only teaching
formats do not auto-select these detailed illustrations.

`python scripts/verify_visual_engine_readiness.py` checks the subject catalog,
verified local licenses, representative retrieval, layout routes, narration
targets, duplicate IDs, contrast, and the USGS grounding gate. The checks cover
the listed examples and do not certify arbitrary source material.

## Primary sources

- SVG.js MIT: https://github.com/svgdotjs/svg.js
- Rough.js MIT and SVG drawing API: https://roughjs.com/
- Anime.js package and license: https://github.com/juliangarnier/anime
- Manim Community license and asset notes: https://docs.manim.community/en/stable/
- Rive runtime license: https://github.com/rive-app/rive-runtime
- Caveat OFL metadata: https://github.com/google/fonts/blob/main/ofl/caveat/METADATA.pb
- Kalam OFL text: https://github.com/google/fonts/blob/main/ofl/kalam/OFL.txt
- Twemoji artwork license: https://github.com/twitter/twemoji
- FLUX.1 schnell model card: https://huggingface.co/black-forest-labs/FLUX.1-schnell
