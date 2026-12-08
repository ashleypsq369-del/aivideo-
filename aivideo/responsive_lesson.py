"""Render the CL01 responsive design demonstration in a real browser."""
import json
import os
from pathlib import Path
from urllib.parse import quote
import shutil
from zipfile import ZipFile

from . import tts, video
from .captions import generate_captions
from .models import Scene, ScenePlan
from .local_visuals import cover_spec, generate_cover
from .responsive_storyboard import CHAPTERS

TITLE = "Responsive Design & Mobile-first CSS"
BASE_CSS = """* { box-sizing: border-box; }
body { margin: 0; padding: 24px;
  font: 17px system-ui; color: #142137;
  background: #eef4f4; }
header { padding: 20px 0; }
h1 { font-size: 34px; margin: 0; }
p { line-height: 1.5; margin: 8px 0; }
.projects { display: grid; gap: 16px;
  grid-template-columns: minmax(0, 1fr); }
article { background: white;
  border-top: 5px solid #0c8a77;
  border-radius: 8px; padding: 16px; }
h2 { font-size: 20px; margin: 0; }
img { max-width: 100%; height: auto; }
"""
BREAKPOINT = """@media (min-width: 720px) {
  .projects {
    grid-template-columns:
      repeat(2, minmax(0, 1fr));
  }
}"""
MARKUP = """<header><h1>Maya Chen</h1><p>Designer &amp; developer</p></header>
<main class="projects" aria-label="Featured projects">
  <article><h2>Field Notes</h2><p>A journal for the outdoors.</p></article>
  <article><h2>Open Studio</h2><p>A space for local artists.</p></article>
</main>"""
VIEWPORT = '<meta name="viewport" content="width=device-width, initial-scale=1">'
LANDSCAPE = """<svg xmlns="http://www.w3.org/2000/svg" width="900" height="300" viewBox="0 0 900 300">
<rect width="900" height="300" fill="#b5e9de"/>
<circle cx="690" cy="79" r="39" fill="#fbcc7b"/>
<path d="M0 300L214 77L397 244L549 123L782 300Z" fill="#23786d"/>
<path d="M340 300L576 210L727 243L900 127V300Z" fill="#1a514e"/>
</svg>"""


def _demo(css, stylesheet=None, image=None):
    styles = f'<link rel="stylesheet" href="{stylesheet}">' if stylesheet else f"<style>{css}</style>"
    markup = MARKUP
    if image:
        picture = f'<img src="{image}" width="900" height="300" alt="Illustration of mountain peaks">'
        markup = markup.replace("<article><h2>Field", f"<article>{picture}<h2>Field", 1)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
{VIEWPORT}<title>Maya Chen | Portfolio</title>{styles}<style id="media"></style></head>
<body>{markup}</body></html>"""


def _browser():
    for name in ("msedge", "chromium", "google-chrome", "chrome"):
        found = shutil.which(name)
        if found:
            return found
    for variable in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA"):
        directory = os.environ.get(variable)
        if directory:
            for relative in ("Microsoft/Edge/Application/msedge.exe",
                             "Google/Chrome/Application/chrome.exe"):
                browser = Path(directory) / relative
                if browser.is_file():
                    return str(browser)
    raise RuntimeError("Install Microsoft Edge or Chrome to render the browser demonstration.")


def _practice_assets(outdir):
    exercise = """# Responsive Design & Mobile-first CSS

Open starter/index.html. Resize using the browser's responsive viewport tool.

1. Add a third project card. Check for horizontal scrolling at 390 CSS px.
2. Add a minimum-width media query. Pick a width where two cards fit together.
3. Test one pixel below, exactly at, and one pixel above your chosen breakpoint.
4. Change min-width to max-width and predict what will happen before you resize.
5. Restore the rule. Record your test widths, observed columns and reasoning.
6. Inspect the project image at phone width. Temporarily remove its max-width
   rule, observe the overflow, then restore it and verify the image stays inside
   the card without stretching.

The solution demonstrates a 720px breakpoint. Your breakpoint can differ if
you can justify it using the rendered content.
"""
    with ZipFile(outdir / "practice.zip", "w") as assets:
        assets.writestr("README.md", exercise)
        for folder, css in (("starter", BASE_CSS), ("solution", BASE_CSS + BREAKPOINT)):
            page = _demo("", "style.css", "landscape.svg")
            assets.writestr(f"{folder}/landscape.svg", LANDSCAPE)
            practice_card = '<article><h2>Paper Trail</h2><p>A reading archive.</p></article>'
            if folder == "solution":
                page = page.replace("</main>", f"  {practice_card}\n</main>")
            assets.writestr(f"{folder}/index.html", page)
            assets.writestr(f"{folder}/style.css", css)


def build_responsive_lesson(outdir, progress, *, scene_ready=None):
    """Build the CL01 pilot from browser-verified examples and authored narration."""
    outdir = Path(outdir).resolve()
    for folder in ("audio", "clips"):
        (outdir / folder).mkdir(parents=True, exist_ok=True)
    timeline, clips, scenes = [], [], []
    start = 0.0
    voice = "windows" if os.name == "nt" else "espeak"
    progress("Drawing the opening illustration locally...")
    opening = cover_spec(TITLE, "\n".join(chapter.narration for chapter in CHAPTERS))
    art, opening["generator"] = generate_cover(opening)
    opening["asset"] = "cover.png"
    cover = outdir / "cover.png"
    art.save(cover)
    from .portfolio_demo import render_portfolio
    from .teaching_speech import prepare_teaching_speech
    for index, chapter in enumerate(CHAPTERS):
        progress(f"Rendering Studio chapter {index + 1}/{len(CHAPTERS)}...")
        rule = BREAKPOINT.replace("min-width", "max-width") if chapter.rule == "wrong" else BREAKPOINT
        css = BASE_CSS + rule + "img {max-width:100%;height:auto}"
        image = "data:image/svg+xml," + quote(LANDSCAPE) if chapter.visual == "image" else None
        page = _demo(css, image=image)
        steps = [{"win":"br", "br":{"u":"file:///portfolio/index.html", "ti":"Responsive preview",
                                    "w":chapter.start_width, "live":1, "h":page},
                  "vw":[chapter.end_width], "say":chapter.narration}]
        if chapter.visual == "illustration":
            from .intro_stage import intro_course
            steps = [intro_course("CodeLaunch", "CL01", TITLE, "", "", chapter.narration)]
        elif chapter.visual == "tools":
            steps[0]["dt"] = {"tab":"Elements", "l":["<main class=\"projects\">"]}
        scene = Scene("teaching", chapter.title, narration=chapter.narration,
                      visual={"type":chapter.visual, "desktop_steps":steps})
        wav = outdir / "audio" / f"a_{index:02}.wav"
        prepare_teaching_speech(scene)
        tts.synthesize(scene.narration, str(wav), voice)
        clip = outdir / "clips" / f"c_{index:02}.mp4"
        duration = render_portfolio(scene, wav, clip, [], pause=chapter.pause)
        clips.append(str(clip))
        scenes.append(scene)
        timeline.append({"scene": index, "kind": "teaching", "title": chapter.title,
                         "visual_type": scenes[-1].visual["type"],
                             "narration": scene.narration, "start": round(start, 2),
                         "duration": round(duration, 2)})
        start += duration
        if scene_ready:
            scene_ready(index, len(CHAPTERS), chapter.title)
    progress("Assembling video, captions and practice files...")
    final_video = str(outdir / "lesson.mp4")
    video.concat(clips, final_video)
    video.normalize_mix(final_video)
    video.add_lesson_music(final_video, final_video, timeline)
    generate_captions(timeline, str(outdir / "audio"), str(outdir), use_whisper=False)
    _practice_assets(outdir)
    (outdir / "transcript.txt").write_text(
        "\n\n".join(f"{scene.title}\n{scene.narration}" for scene in scenes),
        encoding="utf-8",
    )
    scenes.append(Scene("flashcard", "Review", flashcards=[
        {"front": "When does a minimum-width rule at 720px apply?",
         "back": "At 720 CSS pixels and at any wider viewport."},
        {"front": "What changes in the two-column layout?",
         "back": "The grid defines two equal-width tracks. The HTML stays the same."},
        {"front": "How do you choose a useful breakpoint?",
         "back": "Resize until the content needs a different layout, then test around that width."},
    ]))
    scenes.extend([
        Scene("quiz", "Breakpoint boundary", question="When does the 720px min-width rule start applying?",
              options=["At 719px", "At 720px", "At 721px", "Only at exactly 720px"], answer_index=1),
        Scene("quiz", "Mobile-first CSS", question="Which layout goes in the base rule in this example?",
              options=["Two columns", "Three columns", "One column", "No layout"], answer_index=2),
        Scene("quiz", "Debugging", question="Which change would apply two columns at narrower widths?",
              options=["Adding a gap", "Changing min-width to max-width",
                       "Adding a third card", "Keeping min-width"], answer_index=1),
    ])
    plan = ScenePlan(TITLE, scenes).to_dict()
    (outdir / "scene_plan.json").write_text(json.dumps(plan, indent=2), encoding="utf-8")
    (outdir / "timeline.json").write_text(json.dumps(timeline, indent=2), encoding="utf-8")
    return {"plan": plan, "timeline": timeline, "total_seconds": round(start, 2),
            "quality": "cinematic", "lesson": "cl01-responsive"}
