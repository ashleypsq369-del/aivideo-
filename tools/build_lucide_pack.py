"""Build the Lucide Static or Bootstrap Icons mask pack from a pinned npm tarball."""
import argparse
from base64 import b64decode
from io import BytesIO
from pathlib import Path
import re
import sys
from tarfile import open as open_tar
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from aivideo.motion_video import chromium_page
from aivideo.responsive_lesson import _browser

SIZE = 112
COLUMNS = 17
BATCH = COLUMNS * 9


def build(archive, target):
    with open_tar(archive, "r:gz") as package:
        icons = {Path(member.name).stem: package.extractfile(member).read().decode("utf-8")
                 for member in package.getmembers() if member.isfile()
                 and re.fullmatch(r"package/icons/[a-z0-9-]+\.svg", member.name)}
        license_text = package.extractfile("package/LICENSE").read()
    if len(icons) < 1000:
        raise ValueError("Expected a complete SVG icon collection under package/icons/.")
    with TemporaryDirectory(dir=target.parent) as work:
        temporary = Path(work) / target.name
        rasterize(icons, license_text, temporary)
        temporary.replace(target)
    print(f"Built {len(icons)} icons in {target}")


def rasterize(icons, license_text, target):
    with chromium_page(_browser()) as page, ZipFile(target, "w", ZIP_DEFLATED) as result:
        page.call("Emulation.setDefaultBackgroundColorOverride", color={"r":0,"g":0,"b":0,"a":0})
        result.writestr("LICENSE", license_text)
        keys = sorted(icons)
        for i in range(0, len(keys), BATCH):
            group = keys[i:i + BATCH]
            markup = "<!doctype html><style>body{margin:0}" \
                     "div{position:absolute;width:112px;height:112px;display:grid;place-items:center;" \
                     "overflow:hidden}svg{width:94px;height:94px;display:block}</style>"
            page.load(markup + "".join(
                f'<div style="left:{j % COLUMNS * SIZE}px;top:{j // COLUMNS * SIZE}px">'
                + icons[name] + "</div>" for j, name in enumerate(group))
                      + "<script>window.drawFrame=()=>true;</script>")
            capture = page.call("Page.captureScreenshot", format="png")
            atlas = Image.open(BytesIO(b64decode(capture["data"]))).convert("RGBA").getchannel("A")
            for j, name in enumerate(group):
                left, top = j % COLUMNS * SIZE, j // COLUMNS * SIZE
                cell = atlas.crop((left, top, left + SIZE, top + SIZE))
                bounds = cell.getbbox()
                if not bounds or min(bounds[0], bounds[1], SIZE - bounds[2], SIZE - bounds[3]) < 3:
                    raise ValueError(f"Empty or clipped capture for {name}: {bounds}")
                out = BytesIO()
                cell.save(out, format="PNG")
                result.writestr(name + ".png", out.getvalue())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--bootstrap", action="store_true", help="Build the Bootstrap Icons 1.11.3 pack")
    args = parser.parse_args()
    name = "bootstrap-icons-1.11.3.zip" if args.bootstrap else "lucide-0.468.0.zip"
    build(args.archive, ROOT / "visual_library" / name)
