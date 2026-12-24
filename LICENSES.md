# Third-party Licenses

This file records the license of every third-party dependency used by aivideo.
Update this file whenever a new model, font, icon set, audio track or library is added.

---

## Python libraries

| Package | License | Notes |
|---|---|---|
| Pillow | HPND (MIT-compatible) | Image rendering |
| FastAPI | MIT | Web framework |
| Uvicorn | BSD-3-Clause | ASGI server |
| Pydantic | MIT | Data validation |
| anthropic | MIT | Anthropic API client |
| moviepy 2.x | MIT | Video composition |
| numpy | BSD-3-Clause | Array operations |
| opencv-python-headless | Apache 2.0 | Frame processing |
| matplotlib | PSF (BSD-compatible) | Charts |
| faster-whisper | MIT | Word-aligned transcription |
| trafilatura | Apache 2.0 | Web content extraction |
| pdfplumber | MIT | PDF text extraction |
| python-docx | MIT | DOCX extraction |
| SQLAlchemy | MIT | Database ORM |
| python-dotenv | BSD-3-Clause | .env loading |

---

## TTS models

| Model | License | Commercial use | Notes |
|---|---|---|---|
| Kokoro-82M | Apache 2.0 | Yes | Default voice engine. Voices: af_heart, af_sky, am_michael. pip install kokoro soundfile |
| eSpeak NG | GPL-3.0 | Yes (open source only) | Fallback TTS. Not for proprietary distribution. |

---

## Fonts

| Font | License | Source |
|---|---|---|
| Arial | Proprietary (bundled with Windows) | C:/Windows/Fonts — do not redistribute |
| DejaVu Sans | Bitstream Vera (free, permissive) | /usr/share/fonts/truetype/dejavu |

> **Note:** The Arial font is used only when running on Windows and is not redistributed.
> For cross-platform/server deployment, DejaVu Sans is the primary font.

---

## Icons / graphics

Studio includes rasterized artwork from Lucide Static v0.468.0. The local pack
at `visual_library/lucide-0.468.0.zip` preserves the upstream ISC and MIT
notices. Build tooling rasterizes the supplied SVGs into monochrome PNG masks.
Studio colors and animates them locally. Some diagrams also use original
programmatically drawn icons. [Lucide license](https://github.com/lucide-icons/lucide/blob/main/LICENSE)

The local image catalog carries per-image credits and source links. New
reference assets include [Earthrise](https://science.nasa.gov/resource/image-earthrise/)
(NASA / William Anders), [Black Marble 2016](https://svs.gsfc.nasa.gov/30876)
(NASA Goddard Space Flight Center / Joshua Stevens), and the
[Earthrise reconstruction](https://svs.gsfc.nasa.gov/4593/)
(NASA Scientific Visualization Studio / Ernie Wright). See
[NASA media usage guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/).

## Authored scene rendering

Generated HTML/SVG scenes use these locally bundled assets from
`visual_library/authoring_vendor/`. Each job copies them once into its
`authoring/vendor/` folder and includes the corresponding license notices.

| Asset | Version | License | Use |
|---|---:|---|---|
| Rough.js | 4.6.6 | MIT | Hand-drawn SVG outlines for marker-board compositions |
| Anime.js | 4.5.0 | MIT | Narration-cued DOM/SVG reveal, focus, and stroke motion |
| Caveat Latin WOFF2 | 5.2.8 | SIL Open Font License 1.1 | Handwritten scene labels |
| Kalam Latin WOFF2 | 5.2.8 | SIL Open Font License 1.1 | Handwritten scene labels |

The vendored source files and license notices are kept together in
`visual_library/authoring_vendor/`.

---

## Music / audio

No music tracks are currently included. Any future music must be licensed under CC0, CC-BY, or a commercial royalty-free license, and recorded here before use.

---

## Remotion

Remotion is licensed under the Remotion License. Free for companies with fewer than 3 employees or for open-source projects. For commercial use with 3+ employees, a license is required. See https://remotion.dev/license before enabling the Remotion renderer.

---

## FFmpeg

FFmpeg is licensed under LGPL-2.1 or GPL-2.0 depending on build options. The winget `Gyan.FFmpeg` build (used here) is a full GPL build. Ensure your use case is compatible with GPL-2.0+. See https://ffmpeg.org/legal.html

---

*Last updated: 2026-11-26*
## Additional offline visual packs

- Tabler Icons 3.46.0 outline icons use the upstream MIT license. Studio includes the license in the raster icon archive. [Tabler Icons](https://github.com/tabler/tabler-icons)
- Pictogrammers Material Design Icons 7.4.47 includes icons under Apache 2.0 and other terms described by the upstream license. Studio includes that license in the raster icon archive. [Pictogrammers Material Design Icons](https://github.com/Templarian/MaterialDesign)
