"""Animated local project workspace for the first CodeLaunch opening."""
import os
import tempfile
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

from .technical_visuals import board_background
from .teaching_visuals import fitting_label, label, arrow


def _chromium_flags():
    """Return headless flags compatible with Chrome 112+ (--headless=new)."""
    return ["--headless=new", "--disable-gpu", "--disable-background-networking",
            "--disable-component-update", "--disable-sync", "--no-first-run",
            "--force-device-scale-factor=1"]


def capture_foundation_evidence(plan, outdir):
    """Capture real command results and the starter page in the local browser.

    Runs with a hard 25-second timeout. On any failure, marks the scene as
    degraded and continues – a missing screenshot never blocks a render.
    """
    from .responsive_lesson import _browser

    scene = next((item for item in plan.scenes
                  if item.visual.get("type") == "foundation_workspace"), None)
    if scene is None:
        return False

    project = Path(__file__).resolve().parents[1] / "curriculum" / "assets" / "L001_starter"
    if not all((project / name).is_file() for name in ("index.html", "style.css", "script.js")):
        raise FileNotFoundError("L001 starter project is incomplete")

    # ── 1. Real terminal results ──────────────────────────────────────────────
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command",
         "(Get-Location).Path; Get-ChildItem -Name"],
        cwd=project, text=True, capture_output=True, timeout=15, check=True,
    )
    lines = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    if len(lines) < 4 or not all(name in lines
                                  for name in ("index.html", "style.css", "script.js")):
        raise RuntimeError("L001 terminal results did not match the starter project")
    scene.visual.update(terminal_path=lines[0], terminal_files=lines[1:],
                        real_terminal_result=True)

    # ── 2. Browser screenshot ─────────────────────────────────────────────────
    image_path = Path(outdir).resolve() / "l001-real-browser.png"
    chrome = Path(os.environ.get("ProgramFiles", "")) / "Google/Chrome/Application/chrome.exe"
    browser = str(chrome) if chrome.is_file() else _browser()

    with tempfile.TemporaryDirectory(prefix="studio-project-",
                                     ignore_cleanup_errors=True) as directory:
        capture = Path(directory) / "capture.png"
        try:
            subprocess.run(
                [browser, *_chromium_flags(),
                 f"--user-data-dir={directory}",
                 "--window-size=820,520",
                 f"--screenshot={capture}",
                 (project / "index.html").as_uri()],
                capture_output=True, check=True, timeout=25,
            )
            if not capture.exists() or capture.stat().st_size < 1000:
                raise RuntimeError("Browser returned no screenshot or an empty file.")
            with Image.open(capture) as shot:
                shot.load()
                rgb = shot.convert("RGB")
                if rgb.getbbox() is None or len(rgb.getcolors(256) or []) < 3:
                    raise RuntimeError("Browser returned a blank screenshot.")
                rgb.save(image_path)
            scene.visual.update(browser_capture=str(image_path), real_project_capture=True)
        except (subprocess.SubprocessError, RuntimeError, OSError) as err:
            # Degrade gracefully – the workspace visual still draws without a screenshot
            scene.visual.update(real_project_capture=False,
                                _capture_error=str(err))

    return True


def draw_foundation_workspace(scene, progress, style):
    frame = board_background(False).copy()
    draw = ImageDraw.Draw(frame)
    ink, mint, amber = "#ecf8ff", "#79e3cf", "#ffca8e"
    cues = scene.visual.get("guide_reveal_fractions") or (.10, .38, .65)
    step = sum(progress >= cue for cue in cues)
    fitting_label(draw, scene.title, 960, 70, 1700, ink, 70)
    # One continuous desktop with overlapping editor, terminal, and browser windows.
    draw.rounded_rectangle((100,230,1250,895),30,fill="#10283c",outline="#587e91",width=3)
    draw.rounded_rectangle((100,230,1250,310),30,fill="#25445a")
    label(draw,160,248,"VS Code · project",37,ink,True)
    draw.rectangle((128,323,510,864),fill="#173349")
    label(draw,155,344,"EXPLORER",30,mint,True)
    label(draw,170,420,"▾  codelaunch-site",34,ink,True)
    for index, filename in enumerate(("index.html", "style.css", "script.js")):
        if progress >= cues[0] + index*.055:
            y=492+index*78
            draw.rounded_rectangle((180,y-9,462,y+55),11,fill="#214a63" if index==0 else "#173349")
            label(draw,196,y,filename,35,amber if index==0 else ink)
    label(draw,555,355,"index.html",32,mint,True)
    if step:
        label(draw,590,495,"<h1>My first site</h1>",42,"#a9c8ff")
        draw.line((590,555,1060,555),fill="#38667e",width=4)
    draw.rounded_rectangle((570,670,1220,865),20,fill="#0a1e2d",outline="#4e788d",width=2)
    label(draw,600,695,"TERMINAL",28,mint,True)
    if step>=2:
        label(draw,600,744,"PS> pwd",31,amber)
        folder = Path(scene.visual.get("terminal_path", "codelaunch-site")).name
        fitting_label(draw,"…\\" + folder,900,784,590,ink,27)
        files = scene.visual.get("terminal_files", ["index.html", "style.css", "script.js"])
        fitting_label(draw,"PS> ls  " + "  ".join(files),900,824,590,mint,25)
    draw.rounded_rectangle((1280,335,1850,825),25,fill="#0c2539",outline="#60889b",width=3)
    draw.rounded_rectangle((1280,335,1850,409),25,fill="#2a4e62")
    label(draw,1325,350,"BROWSER",31,ink,True)
    draw.rounded_rectangle((1310,430,1820,775),15,fill="#eff9f8")
    capture = scene.visual.get("browser_capture")
    if capture and Path(capture).is_file() and step >= 3:
        with Image.open(capture) as screenshot:
            fitted = ImageOps.contain(screenshot.convert("RGB"),(510,345),Image.Resampling.LANCZOS)
            frame.paste(fitted,(1310,430))
    else:
        label(draw,1342,455,"file:///…/index.html",28,"#24556b")
    if step>=3:
        if not capture:
            fitting_label(draw,"My first site",1564,585,440,"#183f4f",49)
        arrow(draw,(1175,566),(1270,566),mint,min(1,(progress-cues[2])*9))
    return frame
