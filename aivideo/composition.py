"""Composition recipes and a local illustration library for Studio."""
from functools import lru_cache
from io import BytesIO
from pathlib import Path
import math
import re
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps

from .teaching_visuals import W, H, draw_icon, fitting_label, font, label

PACK = Path(__file__).resolve().parents[1] / "visual_library" / "lucide-0.468.0.zip"
BOOTSTRAP_PACK = PACK.with_name("bootstrap-icons-1.11.3.zip")
ICON_PACKS = {"":PACK, "bootstrap/":BOOTSTRAP_PACK, "tabler/":PACK.with_name("tabler-icons-3.46.0.zip"),
              "material/":PACK.with_name("material-design-icons-7.4.47.zip"),
              "devicon/":PACK.with_name("devicon-2.17.0.zip")}
ICON_STOPWORDS = {"a", "an", "the", "and", "or", "of", "to", "for", "from", "with", "its", "this", "that", "then", "than", "in", "on", "at", "by", "as", "is", "are", "be", "how", "what", "when", "where", "why", "it", "their", "into"}
NUMERIC = re.compile(r"(\d{1,9}(?:\.\d{1,6})?)\s*([a-zA-Z%°][a-zA-Z0-9%°/ -]{0,14})?")
SUBJECT_ICONS = (
    (r"\b(?:javascript|ecmascript)\b", "devicon/javascript"),
    (r"\btypescript\b", "devicon/typescript"),
    (r"\bpython\b", "devicon/python"),
    (r"\b(?:html|html5)\b", "devicon/html5"),
    (r"\b(?:css|css3)\b", "devicon/css3"),
    (r"\b(?:vs code|visual studio code)\b", "devicon/vscode"),
    (r"\breact\b", "devicon/react"),
    (r"\bnext\.?js\b", "devicon/nextjs"),
    (r"\bfastapi\b", "devicon/fastapi"),
    (r"\bpostgres(?:ql)?\b", "devicon/postgresql"),
    (r"\b(?:docker|dockerfile)\b", "devicon/docker"),
    (r"\bkubernetes\b", "devicon/kubernetes"),
    (r"\b(?:linux|ubuntu)\b", "devicon/linux"),
    (r"\b(?:algorithm|pseudocode|flowchart)\b", "tabler/flow-chart"),
    (r"\b(?:binary|bitwise)\b", "tabler/binary"),
    (r"\b(?:stack|stack frame|call stack)\b", "tabler/stack"),
    (r"\b(?:network|ethernet|switch|router)\b", "tabler/network"),
    (r"\b(?:microscope|microscopy)\b", "tabler/microscope"),
    (r"\b(?:chemistry|laboratory|beaker)\b", "material/flask-outline"),
    (r"\b(?:geometry|geometry compass)\b", "material/math-compass"),
    (r"\b(?:astronomy|galaxy|solar system)\b", "tabler/planet"),
    (r"\b(?:archaeology|museum)\b", "material/pillar"),
    (r"\b(?:agriculture|farming|tractor)\b", "tabler/tractor"),
    (r"\b(?:smoking|tobacco|cigarettes?)\b", "cigarette"),
    (r"\b(?:lung|lungs|respiratory|respiration)\b", "tabler/lungs"),
    (r"\b(?:disease|clinic|medical|healthcare)\b", "heart-pulse"),
    (r"\b(?:anatomy|lungs|respiration)\b", "tabler/lungs"),
    (r"\b(?:music theory|musical notation)\b", "material/music-clef-treble"),
    (r"\b(?:supply chain|logistics|shipping)\b", "tabler/truck-delivery"),
    (r"\b(?:geology|volcano)\b", "tabler/volcano"),
    (r"\b(?:architecture|construction)\b", "tabler/building-arch"),
    (r"\b(?:linguistics|translation)\b", "material/translate"),
    (r"\bmicrophones?\b", "mic"),
    (r"\bsounds?\b", "volume-2"),
    (r"\b(?:signals?|waveforms?)\b", "audio-waveform"),
    (r"\btransmitters?\b", "radio-tower"),
    (r"\breceivers?\b", "radio-receiver"),
    (r"\b(?:syntax tree|parse tree|network topology|dependency graph)\b", "network"),
    (r"\bcharacter streams?\b", "text-cursor"),
    (r"\btokens?\b", "braces"),
    (r"\b(?:grammar|type checking|language rules?)\b", "list-checks"),
    (r"\b(?:machine instructions?|assembly|bytecode)\b", "cpu"),
    (r"\b(?:intermediate representation|IR)\b", "workflow"),
    (r"\b(?:dns|router|wi-fi|access point|gateway)\b", "router"),
    (r"\b(?:server|datacenter|data center)\b", "server"),
    (r"\b(?:database|schema|sql|foreign key)\b", "database"),
    (r"\b(?:git|branch|version control|commit)\b", "git-branch"),
    (r"\b(?:code editor|source code|syntax|programming)\b", "code-xml"),
    (r"\b(?:command line|terminal|shell|console)\b", "square-terminal"),
    (r"\b(?:diagnostics|debugger|debugging|bug)\b", "bug"),
    (r"\b(?:rain|water|rainfall|liquid|drops?)\b", "droplets"),
    (r"\b(?:animals?|wildlife|species|habitat|zoology|mammals?|birds?|insects?)\b", "tabler/paw"),
    (r"\b(?:theater|drama|stage|actor|playwright)\b", "tabler/theater"),
    (r"\b(?:soil science|soil horizon|sediment|erosion|strata)\b", "tabler/shovel"),
    (r"\b(?:preschool|early childhood|kindergarten|play-based learning)\b", "tabler/school"),
    (r"\b(?:plants?|trees?|soil|seed|garden|forest|leav[ef]s?)\b", "sprout"),
    (r"\b(?:geology|tectonic plates?|volcano(?:es)?|volcanic eruption|magma|lava|minerals?|fossils?)\b", "tabler/volcano"),
    (r"\b(?:finance|personal finance|saving|savings|budget|interest rate|compound interest|bank account)\b", "wallet"),
    (r"\b(?:music theory|musical notation|music notes?|chords?|melody|rhythm)\b", "music"),
    (r"\b(?:history|historical|centur(?:y|ies)|ancient|empire|chronology)\b", "scroll-text"),
    (r"\b(?:light|sun|warmth|temperature|heat)\b", "sun"),
    (r"\b(?:time|hours?|duration|days?)\b", "clock"),
    (r"\b(?:money|cost|budgets?|prices?)\b", "wallet"),
    (r"\b(?:rules?|boundaries|protection|safety)\b", "shield-check"),
    (r"\b(?:computer|software|program|code|script)\b", "square-terminal"),
    (r"\b(?:browser|html|css|website|web)\b", "panels-top-left"),
    (r"\b(?:cloud|clouds|weather|air)\b", "cloud"),
    (r"\b(?:compare|comparison|trend|chart|statistics)\b", "chart-no-axes-column-increasing"),
    (r"\b(?:measure\w*|data|values|amounts?)\b", "ruler"),
    (r"\b(?:stories|story|folklore|reader|notes)\b", "book-open"),
    (r"\b(?:movement|cycle|rotate|repeat)\b", "repeat-2"),
)


@lru_cache(maxsize=1)
def icon_names():
    names = set()
    for prefix, pack in ICON_PACKS.items():
        if pack.is_file():
            with ZipFile(pack) as library:
                names.update(prefix + Path(name).stem for name in library.namelist() if name.endswith(".png"))
    return frozenset(names)


def select_icon(text, used=(), *, fallback=None, subject_id=None):
    words = [word for word in re.findall(r"[a-z]+", text.casefold()) if word not in ICON_STOPWORDS]
    for pattern, icon in SUBJECT_ICONS:
        if re.search(pattern, text, re.I) and icon in icon_names() and icon not in used:
            return icon
    for length in (3, 2, 1):
        for start in range(len(words) - length + 1):
            key = "-".join(words[start:start + length])
            if key in icon_names() and key not in used and key not in {"a", "x", "in", "at", "type", "case"}:
                return key
            for prefix in ("devicon/", "tabler/", "material/", "bootstrap/"):
                candidate = prefix + key
                if len(key) >= 3 and candidate in icon_names() and candidate not in used:
                    return candidate
    # Search the indexed local pack catalog after high-confidence direct
    # matches. Subject tags break ties for broad words such as "cell" or
    # "field" without displacing exact icon-name matches above.
    try:
        from .visual_assets import search_icons

        choices = search_icons(text, subject_id=subject_id, used=tuple(used), limit=1)
        candidate = choices[0]["id"] if choices and choices[0].get("score", 0) >= 3 else None
        if candidate:
            if candidate.startswith("lucide/"):
                candidate = candidate.partition("/")[2]
            if candidate in icon_names():
                return candidate
    except (OSError, ValueError, KeyError, TypeError):
        pass
    if fallback and fallback in icon_names():
        return fallback
    return next((name for name in ("layers", "shapes", "circle-dot") if name not in used), "layers")


@lru_cache(maxsize=128)
def icon_mask(name):
    if name not in icon_names():
        return None
    prefix, _, entry = name.rpartition("/")
    pack = ICON_PACKS[prefix+"/" if prefix else ""]
    with ZipFile(pack) as library:
        with Image.open(BytesIO(library.read(entry + ".png"))) as image:
            return image.convert("RGBA").getchannel("A") if prefix in ("tabler","material","devicon") else image.copy()


def extract_tables(source):
    """Separate well-formed, small Markdown tables without changing their values."""
    def cells(line):
        return [value.strip() for value in line.strip().strip("|").split("|")]

    prose, tables = [], []
    lines = source.splitlines()
    index = 0
    while index < len(lines):
        if (len(tables) >= 3 or index + 2 >= len(lines) or "|" not in lines[index]
                or "|" not in lines[index + 1]):
            prose.append(lines[index])
            index += 1
            continue
        headers, divider = cells(lines[index]), cells(lines[index + 1])
        if (not 2 <= len(headers) <= 4 or len(divider) != len(headers) or not all(headers)
                or not all(re.fullmatch(r":?-{3,}:?", token) for token in divider)):
            prose.append(lines[index])
            index += 1
            continue
        end = index + 2
        rows = []
        while end < len(lines) and "|" in lines[end]:
            row = cells(lines[end])
            if len(row) != len(headers) or not all(row):
                break
            rows.append(row)
            end += 1
        if not 1 <= len(rows) <= 24 or any(len(value) > 54 for row in [headers, *rows] for value in row):
            prose.append(lines[index])
            index += 1
            continue
        tables.append((headers, rows))
        index = end
    return "\n".join(prose).strip(), tables


def table_scene_specs(tables):
    for headers, rows in tables:
        for start in range(0, len(rows), 6):
            group = rows[start:start + 6]
            spec = {"type": "data_table", "headers": headers, "rows": group}
            for column in range(1, len(headers)):
                parsed = [NUMERIC.fullmatch(row[column]) for row in group]
                if len(group) >= 2 and all(parsed) and len({(item[2] or "").casefold() for item in parsed}) == 1:
                    values = [float(item[1]) for item in parsed]
                    spec["chart"] = {"column": column, "values": values, "unit": parsed[0][2] or ""}
                    break
            yield spec


def table_narration(spec):
    headers, rows = spec["headers"], spec["rows"]
    chart = spec.get("chart")
    if not chart:
        return ("Scan the column headings first. Compare " + ", ".join(headers) + ". "
                + " ".join(f"{row[0]}: {', '.join(row[1:])}." for row in rows))
    column = chart["column"]
    values = chart["values"]
    lo, hi = min(values), max(values)
    guide = f"Use the bars to compare {headers[column]} by {headers[0]}. "
    if values.count(lo) == values.count(hi) == 1:
        low, high = rows[values.index(lo)], rows[values.index(hi)]
        return (guide + f"Find the longest bar. It belongs to {high[0]}, at {high[column]}. "
                f"Now find the shortest. {low[0]} is at {low[column]}. "
                "Use the table when you need the exact values.")
    return guide + "Look for bars of the same length. The table gives the exact value for each row."


def _ease(value):
    return 1 - (1 - max(0, min(value, 1))) ** 3


@lru_cache(maxsize=2)
def background(paper):
    ramp = Image.radial_gradient("L").resize((W, H), Image.Resampling.BILINEAR)
    colors = ("#f7eedc", "#c99564") if paper else ("#204f67", "#091725")
    return ImageOps.colorize(ramp, *colors)


def composition_surface(spec, style, paper=False):
    tokens = spec.get("teacher_tokens") if style == "auto" else None
    if tokens:
        return Image.new("RGB", (W, H), tokens["background"]), tokens["text"]
    if style in ("classic", "whiteboard", "kawaii", "anime"):
        surface = {"classic": "#eff2f6", "whiteboard": "#fbfaf4", "kawaii": "#fff0f5", "anime": "#f6f4ff"}[style]
        return Image.new("RGB", (W, H), surface), "#192934"
    return background(paper).copy(), "#273b45" if paper else "#effaff"


def draw_table(title, spec, progress, style="auto"):
    frame, ink = composition_surface(spec, style)
    draw = ImageDraw.Draw(frame)
    fitting_label(draw, title, W // 2, 106, 1640, ink, 66)
    chart = spec.get("chart")
    table_x, top, table_width = 116, 287, 980 if chart else 1688
    columns = len(spec["headers"])
    width = table_width // columns
    height = 86
    draw.rounded_rectangle((table_x + 12, top + 17, table_x + table_width + 12,
                            top + (len(spec["rows"]) + 1) * height + 17), 29, fill="#091d2b")
    for row_index, row in enumerate([spec["headers"], *spec["rows"]]):
        y = top + row_index * height
        if row_index and progress < (row_index - 1) * .70 / max(1, len(spec["rows"])):
            continue
        draw.rectangle((table_x, y, table_x + table_width, y + height - 3),
                       fill="#31617a" if row_index == 0 else "#e5f2f2" if row_index % 2 else "#f8fcfa")
        for column, value in enumerate(row):
            fitting_label(draw, value, table_x + column * width + width // 2, y + 18,
                          width - 22, "#f2fffd" if row_index == 0 else "#143343", 28)
    if chart:
        x, right = 1165, 1775
        draw.rounded_rectangle((1128, 260, 1825, 874), 27, fill="#112a3a", outline="#4d8190", width=3)
        fitting_label(draw, spec["headers"][chart["column"]], 1470, 290, 570, "#e5faf7", 37)
        maximum = max(chart["values"]) or 1
        for i, (row, value) in enumerate(zip(spec["rows"], chart["values"])):
            y = 420 + i * 69
            enter = _ease((progress - i * .6 / len(spec["rows"])) * 3)
            label(draw, x, y - 28, row[0][:26], 19, "#d7edf0")
            width_px = round((right - x - 115) * value / maximum * enter)
            if width_px > 1:
                draw.rounded_rectangle((x, y, x + width_px, y + 23), 8, fill="#6ee5bd")
            if enter >= .98:
                label(draw, x + width_px + 14, y, row[chart["column"]], 20, "#effcfa", True)
    return frame


def draw_collage(title, spec, progress, style="auto"):
    frame, ink = composition_surface(spec, style, paper=True)
    draw = ImageDraw.Draw(frame)
    fitting_label(draw, title, W // 2, 111, 1600, ink, 67)
    labels = spec["labels"]
    card_width = min(545, 1540 // len(labels))
    gap = 24
    total = card_width * len(labels) + gap * (len(labels) - 1)
    for i, (value, icon) in enumerate(zip(labels, spec["assets"])):
        enter = _ease((progress - i * .56 / len(labels)) * 4)
        if enter <= 0:
            continue
        x = (W - total) // 2 + i * (card_width + gap)
        y = 345 + round((1 - enter) * 45) + 24 * (i % 2)
        paper = ("#fff8df", "#e2eee6", "#f8dcbd")[i % 3]
        accent = ("#255263", "#315e4d", "#723d32")[i % 3]
        draw.rounded_rectangle((x+12, y+18, x+card_width+12, y+487), 24, fill="#957a63")
        draw.rounded_rectangle((x, y, x+card_width, y+466), 24, fill=paper)
        draw.polygon([(x+card_width//2-64,y-16),(x+card_width//2+69,y-22),
                      (x+card_width//2+72,y+18),(x+card_width//2-59,y+24)], fill="#e5b372")
        center = x + card_width // 2
        for stroke in range(2):
            draw.arc((center-112+stroke, y+61-stroke, center+112+stroke, y+282),
                     218, 218 + round(323 * enter), fill=accent, width=2)
        mask = icon_mask(icon)
        if mask is not None:
            stamp = mask.resize((156,156), Image.Resampling.LANCZOS)
            frame.paste(accent, (center-78, y+95), stamp)
        else:
            draw_icon(draw, spec.get("fallback_icons", ["box"] * len(labels))[i], center, y+171, accent)
        fitting_label(draw, value, center, y + 321, card_width - 57, "#26383a", 43)
    return frame


def draw_audio_trace(frame, levels, frame_index):
    if not levels:
        return
    draw = ImageDraw.Draw(frame)
    draw.rounded_rectangle((104, 938, 490, 1006), 24, fill="#163548")
    for i in range(31):
        position = frame_index + i - 30
        level = levels[position] if 0 <= position < len(levels) else 0
        height = 3 + round(level * 24)
        x = 127 + i * 11
        draw.rounded_rectangle((x, 971-height, x+5, 971+height), 2,
                               fill="#86e2c6" if i >= 23 else "#4d8a87")


def draw_grouped_pipeline(title, spec, progress, style="auto"):
    from .teaching_visuals import arrow

    frame, ink = composition_surface(spec, style)
    draw = ImageDraw.Draw(frame)
    fitting_label(draw, title, W // 2, 99, 1640, ink, 66)
    groups = spec["groups"]
    phase = spec.get("phase")
    if phase is not None and any(stage.get("roles") for stage in groups[phase]["stages"]):
        stages = groups[phase]["stages"]
        cues = spec.get("reveal_fractions") or [i / len(stages) for i in range(len(stages))]
        index = max(0, min(len(stages) - 1, sum(progress >= cue for cue in cues) - 1))
        stage = stages[index]
        fitting_label(draw, stage["label"], W // 2, 242, 1570, ink, 58)
        roles = stage.get("roles", [])
        if not roles:
            fitting_label(draw, stage["detail"] if len(stage["detail"]) <= 145 else groups[phase]["name"],
                          W // 2, 512, 1550, ink, 42)
        width = 1650 // max(1, len(roles))
        for i, (role, value) in enumerate(roles):
            center = 135 + width * i + width // 2
            mask = icon_mask(stage["assets"][i])
            if mask is not None:
                frame.paste(ink, (center - 72, 395), mask.resize((144, 144)))
            fitting_label(draw, role, center, 587, width - 60, ink, 32)
            fitting_label(draw, value, center, 656, width - 70, ink, 44)
        for i in range(len(stages)):
            x = W // 2 + (i - (len(stages) - 1) / 2) * 59
            draw.ellipse((x-12, 889, x+12, 913), outline=ink, width=3, fill=ink if i == index else None)
        return frame
    gap = 68
    width = (1664 - gap * (len(groups) - 1)) // len(groups)
    accents = ("#75e4bd", "#ffce8b", "#89c6ec", "#d2b9ff")
    for index, group in enumerate(groups):
        left = 128 + index * (width + gap)
        right = left + width
        current = phase is None or phase == index
        tint = accents[index] if current else "#85a6b4"
        draw.rounded_rectangle((left, 269, right, 908), 27, fill="#112b3a",
                               outline=tint, width=3)
        fitting_label(draw, group["name"], left + width // 2, 301,
                      width - 52, tint, 37)
        if index:
            arrow(draw, (left - gap + 10, 343), (left - 10, 343), accents[index - 1],
                  min(1, progress * 3))
        stages = group["stages"]
        spacing = min(105, 490 // len(stages))
        cues = spec.get("reveal_fractions") if phase == index else None
        if phase is None:
            visible = min(len(stages), int(progress * (len(stages) + 1)))
        elif not current:
            visible = len(stages)
        elif cues:
            visible = sum(progress >= cue for cue in cues)
        else:
            visible = min(len(stages), 1 + int(progress * len(stages)))
        for ordinal, stage in enumerate(stages):
            y = 405 + ordinal * spacing
            visible_stage = ordinal < visible
            selected = current and ordinal == visible - 1
            draw.rounded_rectangle((left + 25, y, right - 25, y + spacing - 12), 13,
                                   fill="#285968" if selected else "#193b4a")
            if visible_stage:
                label(draw, left + 45, y + 13, f"{ordinal + 1:02d}", 25, tint, True)
                fitting_label(draw, stage["label"], left + width // 2 + 17,
                              y + 13, width - 120, "#f3fefc" if current else "#b3ccd5", 29)
    return frame
