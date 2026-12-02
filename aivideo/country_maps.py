"""Offline animated country maps using bundled Natural Earth boundaries."""
from functools import lru_cache
import gzip
import json
from pathlib import Path
import re
import unicodedata

from PIL import Image, ImageDraw

from .teaching_visuals import font

SOURCE = "https://www.naturalearthdata.com/downloads/110m-cultural-vectors/110m-admin-0-countries/"
WIDTH, HEIGHT = 1610, 660


@lru_cache(maxsize=1)
def countries():
    path = Path(__file__).with_name("data") / "natural-earth-countries.json.gz"
    with gzip.open(path, "rt", encoding="utf-8") as file:
        return json.load(file)


def _key(text):
    return "".join(ch for ch in unicodedata.normalize("NFKD", text.casefold()) if ch.isalnum())


def map_targets(narration):
    request = re.search(r"\b(?:country map|map)\s*:\s*([^.!?\n]+)", narration, re.I)
    if not request:
        return []
    aliases = {_key(alias): name for name, entry in countries().items() for alias in entry["aliases"]}
    requested = [_key(item.strip()) for item in request[1].split(",")]
    if not 1 <= len(requested) <= 5 or any(item not in aliases for item in requested):
        return []
    return list(dict.fromkeys(aliases[item] for item in requested))


@lru_cache(maxsize=177)
def _focus(name):
    rings = countries()[name]["rings"]
    main = max(rings, key=lambda ring: abs(sum(
        x1*y2-x2*y1 for (x1, y1), (x2, y2) in zip(ring, ring[1:])
    )))
    west, east = min(x for x, _ in main), max(x for x, _ in main)
    south, north = min(y for _, y in main), max(y for _, y in main)
    return ((west + east) / 2, (south + north) / 2, max(28, (east-west)*1.8, (north-south)*3.2))


def draw_country_map(frame, spec, progress):
    targets = spec["countries"]
    position = max(0, min(.99999, progress)) * len(targets)
    index, portion = int(position), position % 1
    previous = (0, 8, 360) if index == 0 else _focus(targets[index-1])
    focus = _focus(targets[index])
    eased = min(1, portion * 1.8)
    eased = eased * eased * (3 - 2 * eased)
    lon, lat, span = [start + (end-start)*eased for start, end in zip(previous, focus)]
    scale = min(WIDTH/span, HEIGHT/22)

    canvas = Image.new("RGB", (WIDTH, HEIGHT), "#173c55")
    draw = ImageDraw.Draw(canvas)
    def locate(x, y):
        return round(WIDTH / 2 + (x-lon)*scale), round(HEIGHT / 2 - (y-lat)*scale)

    for name, entry in countries().items():
        color = "#ffd18b" if name == targets[index] else "#719cae"
        for ring in entry["rings"]:
            draw.polygon([locate(x, y) for x, y in ring], fill=color, outline="#275568")
    frame.paste(canvas, (155, 233))
    draw = ImageDraw.Draw(frame)
    draw.text((172, 937), targets[index], font=font(39, True), fill="#193b52")
    draw.text((1746, 956), "Country boundaries · Natural Earth, 1:110m",
              font=font(25), fill="#48635c", anchor="rm")
