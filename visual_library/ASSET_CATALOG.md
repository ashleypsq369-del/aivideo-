# Local subject and visual asset catalog

This catalog is generated from files actually bundled in `visual_library`.
Run `python scripts/build_visual_asset_catalog.py` after adding an icon pack or
source illustration. The runtime search code is `aivideo/visual_assets.py`.

## What is indexed

- 146 subject profiles in `aivideo/subject_library.py`. Each profile records
  searchable terms, recommended scene grammars, tool families, icon family,
  capability flags, and any safety context.
- 16,001 monochrome or software-brand icon files in five local packs: Lucide,
  Bootstrap Icons, Tabler, Material Design Icons, and Devicon.
- 117 named, full-color Twemoji illustrations for science, living things,
  weather, school, tools, devices, and space topics.
- Five separately credited science and earth images in `visual_library`:
  NASA Blue Marble, Hubble Pillars of Creation, NASA Earthrise, NASA Earth at
  Night, and the USGS water-cycle diagram.

The generated machine-readable index is `visual_library/assets/catalog.json`.
It records local file or archive member, subject tags, source, credit, and
license. Icon packs keep their upstream license text inside their own archive.
The Twemoji graphics and code licenses are copied to
`twemoji-graphics-CC-BY-4.0.txt` and `twemoji-code-MIT.txt`.

The local Studio API exposes this inventory at `GET /api/visual-assets`. Pass
`q` and `subject_id` to inspect matching local icons and illustrations.

## Runtime use

`composition.select_icon` checks explicit concept rules and exact icon names,
then searches the local indexed pack catalog. Subject IDs can improve ranking.
Generated detailed HTML scenes can use a matching color illustration for a
source-labeled object. The PNG is embedded locally, and the generated scene
records Twemoji attribution. No CDN is required.

The five NASA and USGS image files are also searchable and can be embedded in
a detailed scene when the source names the same subject. The USGS water-cycle
diagram has an additional grounding gate: the source must name evaporation,
condensation, and precipitation before the detailed infographic is selected.
Image bytes are resized and converted to WebP in memory before embedding, so
the original credited asset remains unchanged and the generated scene stays
smaller. Image credit and license are shown beneath the figure.

The selection stays source-led. A subject match alone does not add an object
that the narration or visual plan did not mention. If no specific illustration
fits, the engine uses a licensed icon or its authored SVG primitives.

## License records

| Pack | License recorded from local notice | Local source |
|---|---|---|
| Lucide | ISC | `lucide-0.468.0.zip` |
| Bootstrap Icons | MIT | `bootstrap-icons-1.11.3.zip` |
| Tabler Icons | MIT | `tabler-icons-3.46.0.zip` |
| Material Design Icons | Apache 2.0 | `material-design-icons-7.4.47.zip` |
| Devicon | MIT | `devicon-2.17.0.zip` |
| Twemoji graphics | CC BY 4.0 | `twemoji-illustrations-14.0.2.zip` plus attribution text |

The image catalog contains per-image credits and source links. Review those
records before redistributing any image outside the engine.

## Coverage limits

The 146 profiles are a broad routing vocabulary, not a complete encyclopedia
or a guarantee that every phrase is classified correctly. The icon packs
contain symbols and icons, not a detailed photographic asset for every tool,
organism, location, or scientific process. Detailed scene composition still
uses the engine's HTML/SVG primitives and must be reviewed against its source.
