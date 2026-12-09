"""Offline art direction and illustration for lesson openings and teaching scenes."""
import hashlib
from math import cos, sin, tau
from pathlib import Path
import os
import random
import re
import threading

from PIL import Image, ImageDraw, ImageOps

from .teaching_visuals import font
from .local_teaching import cue_from_narration

MOTIFS = (
    ("responsive_layout", r"\b(responsive|breakpoint|media quer(?:y|ies)|viewport)\b"),
    ("browser", r"\b(html|css|javascript|website|web page|browser|dom)\b"),
    ("plant", r"\b(plant|photosynthesis|leaf|roots|cassava|soil)\b"),
    ("water", r"\b(water|rain|precipitation|evaporation|ocean|river)\b"),
    ("orbit", r"\b(planet|solar|orbit|moon|astronomy|satellite)\b"),
    ("mechanical", r"\b(gear|gears|mechanism|bicycle|machine|engine)\b"),
    ("folklore", r"\b(gnomes?|folklore|fairies|fairy tales?)\b"),
)
PALETTES = (
    ("#0d2234", "#183b50", "#80e3cc", "#f6ab86", "#f8ead6"),
    ("#1a203b", "#343758", "#a8b7fc", "#f2ae99", "#f3e4db"),
    ("#122c29", "#1c483c", "#b5df9d", "#f6b77a", "#f1e6cf"),
)
_DIFFUSION_LOCK = threading.Lock()
_diffusion = None


def motif_for(text):
    return next((name for name, rule in MOTIFS if re.search(rule, text, re.I)), "concept_cards")


def cover_spec(topic, source):
    motif = motif_for(topic)
    if motif == "concept_cards":
        motif = motif_for(source)
    return {
        "type": "local_cover",
        "motif": motif,
        "motion": "art_push_and_title_reveal",
        "presenter": True,
        "prompt": (
            f"Editorial paper-cut illustration about {topic[:160]}. "
            f"Visual subject: {motif.replace('_', ' ')}. "
            "Place the composition on the right, with a dark navy background on the left. "
            "Clear shapes, subtle shadows, no text, no lettering, no logos."
        ),
        "seed": int(hashlib.sha256(f"{topic}\n{source}".encode()).hexdigest()[:8], 16),
    }


def _paper_layers(spec):
    """Draw original cut-paper shapes from the selected motif and lesson seed."""
    if spec.get("web_concept"):
        from .web_visuals import BG, render_web_visual

        art = Image.new("RGB", (1920, 1080), BG)
        diagram = render_web_visual("", spec["web_concept"], 1)
        diagram = diagram.crop((48, 247, 1872, 926)).resize((1010, 376), Image.Resampling.LANCZOS)
        foreground = Image.new("RGBA", art.size)
        foreground.paste(diagram, (888, 354))
        return art, foreground
    rng = random.Random(spec["seed"])
    dark, shade, main, accent, paper = PALETTES[rng.randrange(len(PALETTES))]
    if spec.get("art_palette"):
        paper, shade, accent = spec["art_palette"]
    elif spec.get("teacher_palette"):
        paper, shade, accent = spec["teacher_palette"]
        main = paper
    art = Image.new("RGB", (1920, 1080), dark)
    draw = ImageDraw.Draw(art)
    draw.ellipse((908, -275, 2206, 1035), fill=shade)
    draw.ellipse((1160, 715, 2090, 1540), fill="#101b2f")
    for _ in range(520):
        x, y = rng.randrange(930, 1920), rng.randrange(1080)
        draw.point((x, y), fill=main if rng.random() < .10 else "#476277")
    foreground = Image.new("RGBA", art.size)
    draw = ImageDraw.Draw(foreground)

    def card(bounds, color, radius=24):
        x, y, right, bottom = bounds
        draw.rounded_rectangle((x + 12, y + 16, right + 12, bottom + 16), radius, fill="#10202a")
        draw.rounded_rectangle(bounds, radius, fill=color)

    def browser(x, y, width, height, columns):
        card((x, y, x + width, y + height), paper, 30)
        for index, color in enumerate((accent, main, shade)):
            cx = x + 28 + index * 28
            draw.ellipse((cx, y + 20, cx + 13, y + 33), fill=color)
        gap = 18
        tile_width = (width - 60 - gap * (columns - 1)) // columns
        rows = 2 if columns == 1 else 1
        tile_height = (height - 92 - (rows - 1) * gap) // rows
        for i in range(rows * columns):
            left = x + 30 + i % columns * (tile_width + gap)
            top = y + 58 + i // columns * (tile_height + gap)
            draw.rounded_rectangle((left, top, left + tile_width, top + tile_height), 13, fill=shade)
            horizon = top + tile_height // 2
            draw.polygon((left + 14, horizon, left + tile_width // 3, top + 14,
                          left + tile_width - 14, horizon), fill=main)
            draw.rounded_rectangle((left + 14, horizon + 11, left + tile_width - 18,
                                    horizon + 21), 5, fill=paper)

    motif = spec["motif"]
    if motif == "responsive_layout":
        browser(1310, 106, 275, 330, 1)
        draw.arc((1200, 318, 1490, 629), 117, 245, fill=accent, width=13)
        draw.polygon((1204, 468, 1242, 492, 1198, 510), fill=accent)
        browser(988, 522, 744, 371, 2)
    elif motif == "browser":
        browser(1080, 220, 682, 522, 2)
        card((1010, 693, 1610, 913), main)
        for i, width in enumerate((326, 256, 382)):
            draw.rounded_rectangle((1070, 745 + 42 * i, 1070 + width, 762 + 42 * i), 8, fill=shade)
    elif motif == "plant":
        card((1115, 185, 1675, 865), paper, 54)
        draw.line((1400, 708, 1400, 330), fill=shade, width=28)
        for x, y, color in ((1210, 400, main), (1390, 334, accent), (1210, 525, accent), (1390, 460, main)):
            draw.ellipse((x, y, x + 190, y + 101), fill=color, outline=shade, width=6)
        draw.rounded_rectangle((1300, 685, 1510, 811), 20, fill=shade)
    elif motif in ("orbit", "mechanical"):
        for i, radius in enumerate((292, 233, 170)):
            draw.ellipse((1410-radius, 540-radius, 1410+radius, 540+radius),
                         outline=paper if i == 0 else main, width=7 + i * 3)
        draw.ellipse((1300, 430, 1520, 650), fill=accent)
        for x, y, r in ((1612, 413, 63), (1220, 752, 47), (1486, 270, 36)):
            draw.ellipse((x-r, y-r, x+r, y+r), fill=main)
        if motif == "mechanical":
            for index in range(12):
                angle = index * tau / 12
                x, y = 1410 + 305*cos(angle), 540 + 305*sin(angle)
                draw.rounded_rectangle((x-20, y-20, x+20, y+20), 4, fill=paper)
    elif motif == "folklore":
        draw.ellipse((1080, 720, 1760, 900), fill=shade)
        draw.rounded_rectangle((1220, 570, 1620, 830), 88, fill=main)
        draw.ellipse((1275, 408, 1565, 690), fill=accent)
        draw.polygon([(1290, 552), (1550, 552), (1520, 690), (1420, 796),
                      (1320, 690)], fill=paper)
        draw.ellipse((1376, 477, 1468, 555), fill=accent)
        draw.polygon([(1180, 447), (1650, 447), (1445, 173), (1330, 237)], fill="#bc6155")
        draw.rounded_rectangle((1208, 411, 1623, 468), 22, fill="#d77e66")
    elif motif == "water":
        for i in range(4):
            y = 440 + i * 104
            for x in range(995 + i * 44, 1700, 170):
                draw.arc((x, y, x + 182, y + 124), 182, 354, fill=main if i % 2 else paper, width=20)
        draw.ellipse((1366, 181, 1520, 335), fill=accent)
    else:
        for i, (x, y, fill) in enumerate(((1120, 207, paper), (1260, 403, main), (1050, 612, accent))):
            card((x, y, x + 465, y + 222), fill)
            draw.ellipse((x + 38, y + 44, x + 113, y + 119), fill=shade)
            for k in range(2):
                left = x + 142
                draw.rounded_rectangle((left, y + 60 + k * 48, left + 225 - 42*k,
                                        y + 77 + k * 48), 8, fill=shade)
    return art, foreground


def _paper_art(spec):
    background, foreground = _paper_layers(spec)
    background.paste(foreground, mask=foreground.getchannel("A"))
    return background


def save_illustration(spec, path):
    """Save a still preview and, for drawn art, the compositing layers."""
    path = Path(path)
    image, backend = generate_cover(spec)
    image.save(path)
    spec["generator"] = backend
    if backend == "procedural":
        background, foreground = _paper_layers(spec)
        background.save(path.with_name(path.stem + "_background.png"))
        foreground.save(path.with_name(path.stem + "_foreground.png"))
        spec["motion"] = "layered_parallax"


def load_illustration(path, layered=False):
    path = Path(path)
    paths = [path]
    if layered:
        layers = [path.with_name(path.stem + suffix + ".png")
                  for suffix in ("_background", "_foreground")]
        if all(layer.is_file() for layer in layers):
            paths += layers
    images = []
    for candidate in paths:
        with Image.open(candidate) as image:
            images.append(image.copy())
    return images


def generate_cover(spec):
    """Create an image in process. A supplied diffusion model is loaded from disk only."""
    if spec.get("picture"):
        from .visual_library import load_catalog, prepare_picture

        asset = load_catalog().get(spec["picture"])
        if asset:
            art = Image.new("RGB", (1920, 1080), "#101d32")
            picture = prepare_picture(asset)
            art.paste(picture, (1390 - picture.width // 2, 514 - picture.height // 2))
            draw = ImageDraw.Draw(art)
            draw.text((1390, 875), "Image: " + asset["credit"], fill="#f3f7ff",
                      font=font(26), anchor="mm")
            return art, "visual_library"
    global _diffusion
    model = os.environ.get("AIVIDEO_LOCAL_IMAGE_MODEL")
    if not model or not spec.get("allow_generated_art", True):
        return _paper_art(spec), "procedural"
    path = Path(model).expanduser().resolve()
    if not (path / "model_index.json").is_file():
        raise ValueError("AIVIDEO_LOCAL_IMAGE_MODEL must point to a local Diffusers model directory.")
    try:
        import torch
        from diffusers import DiffusionPipeline
    except ImportError as error:
        raise RuntimeError("Install the optional torch and diffusers packages to use the local image model.") from error
    device = "cuda" if torch.cuda.is_available() else "cpu"
    with _DIFFUSION_LOCK:
        if _diffusion is None or _diffusion[0] != path:
            dtype = torch.float16 if device == "cuda" else torch.float32
            pipeline = DiffusionPipeline.from_pretrained(
                str(path), local_files_only=True, use_safetensors=True, torch_dtype=dtype,
            ).to(device)
            _diffusion = (path, pipeline)
        image = _diffusion[1](spec["prompt"], generator=torch.Generator(device=device).manual_seed(spec["seed"])).images[0]
    prepared = ImageOps.fit(image.convert("RGB"), (1920, 1080))
    fade = Image.new("L", (1920, 1))
    fade.putdata([round(255 * min(1, x / 1050)) for x in range(1920)])
    fade = fade.resize(prepared.size)
    return Image.composite(prepared, Image.new("RGB", prepared.size, "#0d2234"), fade), "local_diffusion"


def illustration_frame(art, title, progress, labels=(), layers=(), speech=None, cutaway=None, *, face="female", mouth=None, blink=False):
    """Add readable kinetic title typography over the generated illustration."""
    eased = 1 - (1 - min(1, max(0, progress))) ** 3
    crop = 1 + .035 * eased
    width, height = art.size
    if layers:
        background, foreground = layers
        overscan = 1 + .018 * eased
        frame = background.resize((round(width * overscan), round(height * overscan)),
                                  Image.Resampling.BILINEAR).crop((0, 0, width, height))
        frame.paste(foreground, (-round(58 * eased), round(17 * eased)), foreground)
    else:
        enlarged = art.resize((round(width * crop), round(height * crop)), Image.Resampling.BILINEAR)
        frame = enlarged.crop((0, 0, width, height))
    if cutaway is not None:
        insert = ImageOps.fit(cutaway, (960, 540))
        frame.paste(insert, (870, 253))
    draw = ImageDraw.Draw(frame)
    if cutaway is not None:
        draw.rounded_rectangle((879, 264, 1220, 313), 12, fill="#132539")
        draw.text((896, 274), "Illustrative cutaway", fill="#effff9", font=font(23))
    draw.text((102, 184), "KEY IDEAS" if labels else "LESSON", fill="#96e7d9", font=font(26, True))
    title_font = font(76, True)
    lines = []
    for word in title.split():
        if lines and draw.textlength(f"{lines[-1]} {word}", font=title_font) < 760:
            lines[-1] += f" {word}"
        else:
            lines.append(word)
    y = 263 + round((1 - eased) * 34)
    color = tuple(round(a + (b-a)*eased) for a,b in zip((67, 108, 116), (246, 255, 255)))
    for line in lines[:4]:
        if draw.textlength(line, font=title_font) > 760:
            size = max(18, round(76 * 760 / draw.textlength(line, font=title_font)))
        else:
            size = 76
        draw.text((100, y), line, font=font(size, True), fill=color)
        y += 88
    draw.rounded_rectangle((104, y + 21, 104 + round(250*eased), y + 28), 3, fill="#96e7d9")
    for index, value in enumerate(labels[:3]):
        if progress < .25 + .17 * index:
            break
        y += 64
        label_size = 32
        label_width = draw.textlength(value, font=font(label_size))
        if label_width > 695:
            label_size = max(19, int(label_size * 695 / label_width))
        draw.ellipse((105, y + 13, 116, y + 24), fill="#96e7d9")
        draw.text((132, y), value, fill="#effff9", font=font(label_size))
    if speech is not None:
        from .presenter import portrait
        shape = mouth or ("X" if speech<.10 else "C" if speech<.55 else "D")
        inset = portrait(face,shape,blink).resize((238,238),Image.Resampling.LANCZOS)
        mask = Image.new("L",inset.size)
        ImageDraw.Draw(mask).rounded_rectangle((0,0,237,237),radius=20,fill=255)
        frame.paste(inset,(1632,790),mask)
    return frame


def _short(phrase):
    words = " ".join(phrase.strip(" .!?").split()[:8])
    if len(words) <= 55:
        return words
    return words[:55].rsplit(" ", 1)[0] or words[:55]


def _concept_labels(scene):
    """Extract short source phrases, without drawing conclusions between unrelated points."""
    labels = []
    for text in scene.bullets or [scene.title]:
        phrase = re.sub(r"^[^\w]+", "", str(text)).strip()
        phrase = re.split(r"[:;•]", phrase, maxsplit=1)[0]
        phrase = re.sub(
            r"^(?:(?:this|these|those|it|they) (?:is|are)|.+?\b(?:appear in|show them|measured)|compare the)\s+",
            "", phrase, flags=re.I,
        )
        phrase = re.sub(r"^the (?:amount of )?", "", phrase, flags=re.I)
        for part in re.split(r"\s+or\s+|,\s*(?:and\s+)?", phrase, flags=re.I):
            part = re.split(r"\s+(?:is|are|means|symbolizes|describes|occurs|forms|uses|includes|can|will)\b",
                            part, maxsplit=1, flags=re.I)[0]
            label = " ".join(re.findall(r"[\w'-]+", part)[:4])
            if (len(label) >= 3 and label.casefold() not in {"this", "these", "those", "they", "that"}
                    and label.casefold() not in {item.casefold() for item in labels}):
                labels.append(label)
            if len(labels) == 3:
                break
        if len(labels) == 3:
            break
    return labels or [" ".join(re.findall(r"[\w'-]+", scene.title)[:4]) or "Key idea"]


def _concept_icon(text):
    rules = (
        ("light", r"\b(?:light|sun|heat|temperature)\b"),
        ("water", r"\b(?:water|rain|evaporation|rainfall|moisture)\b"),
        ("clock", r"\b(?:time|history|past|duration|slow|fast)\b"),
        ("plant", r"\b(?:soil|plant|garden|roots?|growth|forest|earth)\b"),
        ("person", r"\b(?:person|people|feelings?|mood|help|gnomes?|habit|work)\b"),
        ("building", r"\b(?:setting|space|home|boundary|boundaries|protection|place)\b"),
        ("machine", r"\b(?:engine|machine|movement|pressure|energy|software|browser)\b"),
    )
    return next((icon for icon, pattern in rules if re.search(pattern, text, re.I)), "box")


def _direct_concepts(scene, has_image_model, pictured):
    labels = _concept_labels(scene)
    if scene.kind == "summary" and not scene.teaching_role:
        scene.teaching_role = "recap"
    if scene.kind == "bullets" and (
        len(scene.title.split()) > 6 or scene.title.casefold() in {"this", "these", "those", "they", "that"}
        or bool(re.search(r"\b(?:measured|showed|collected)$", scene.title, re.I))
    ):
        scene.title = labels[0]
    illustration = cover_spec(scene.title, scene.narration or " ".join(scene.bullets))
    motif = illustration["motif"]
    if (motif != "concept_cards" and motif not in pictured) or has_image_model:
        illustration["prompt"] += " Depict these source concepts: " + ", ".join(labels) + "."
        scene.visual = {**illustration, "type": "local_illustration", "labels": labels}
        pictured.add(motif)
    else:
        from .composition import select_icon

        assets = []
        for label in labels:
            assets.append(select_icon(label, used=assets))
        scene.visual = {"type": "sketch_collage", "labels": labels,
                        "assets": assets,
                        "fallback_icons": [_concept_icon(label) for label in labels]}
    scene.kind = "teaching"


def direct_visuals(plan, source):
    """Choose diagrams from explicit relationships and preserve validated planner visuals."""
    if not plan.scenes:
        return plan
    first = plan.scenes[0]
    if first.visual.get("type") != "metric_groups":
        if first.teaching_role == "hook":
            first.kind = "title"
        elif first.kind != "title":
            from .models import Scene

            first = Scene("title", plan.topic, narration=f"Let's explore {plan.topic}.", teaching_role="hook")
            plan.scenes.insert(0, first)
        first.visual = cover_spec(plan.topic, source)
    pictured = {first.visual.get("motif")}
    from .web_visuals import concept_for
    from .visual_library import find_picture, load_catalog

    catalog = load_catalog()
    used = set()
    concept = concept_for(plan.topic)
    if concept:
        first.visual["web_concept"] = concept
        explanation = next((scene for scene in plan.scenes[1:]
                            if scene.teaching_role == "explain" and scene.visual.get("type") != "demo"
                            and not (scene.visual.get("explains_concepts") or scene.visual.get("preserve_visual"))), None)
        if explanation is not None:
            explanation.kind = "teaching"
            explanation.visual = {"type": "web_concept", "concept": concept}
    else:
        picture = find_picture(catalog, plan.topic)
        if picture:
            first.visual["picture"] = picture["id"]
            first.citations.append({"url": picture.get("source", ""), "title": picture["credit"]})
            used.add(picture["id"])

    has_image_model = bool(os.environ.get("AIVIDEO_LOCAL_IMAGE_MODEL"))
    for scene in plan.scenes[1:]:
        if scene.visual.get("type") == "illustration":
            labels = scene.visual.get("labels")
            if not labels:
                continue
            illustration = cover_spec(scene.title, scene.narration)
            picture = find_picture(catalog, " ".join([scene.title, *labels, scene.narration]), used)
            if picture:
                illustration["picture"] = picture["id"]
                scene.citations.append({"url": picture["source"], "title": picture["credit"]})
                used.add(picture["id"])
            motif = illustration["motif"]
            if picture or (motif != "concept_cards" and motif not in pictured) or has_image_model:
                illustration["prompt"] += " Depict these lesson concepts visually: " + ", ".join(labels) + "."
                scene.visual = {**illustration, "type": "local_illustration", "labels": labels}
                pictured.add(motif)
            else:
                from .composition import select_icon

                assets = []
                for label in labels:
                    assets.append(select_icon(label, used=assets))
                scene.visual["assets"] = assets
            continue
        if scene.visual or scene.kind not in ("bullets", "summary"):
            continue
        narration = scene.narration or ""
        from .country_maps import SOURCE, map_targets

        targets = map_targets(narration)
        if targets:
            scene.kind = "teaching"
            scene.visual = {"type": "country_map", "countries": targets}
            scene.citations.append({"url": SOURCE, "title": "Natural Earth country boundaries"})
            continue
        states = re.search(r"\bbefore\s*:\s*(.+?)[.;]?\s+after\s*:\s*([^.!?]+)",
                           narration, re.I)
        if states:
            scene.kind = "teaching"
            scene.visual = {"type": "before_after", "labels": [_short(value) for value in states.groups()]}
            continue
        pair = re.search(r"([^.!?]+?)\s+because\s+([^.!?]+)", narration, re.I)
        ratio = re.search(r"\b([1-9]\d?|0)\s+out of\s+([1-9]\d?)\s+([^.!?]{1,70})",
                          narration, re.I)
        for pattern, visual_type in (
            (r"\blayers? (?:from )?top to bottom\s*:\s*([^.!?]+)", "exploded_stack"),
            (r"\b(?:3d|isometric) route\s*:\s*([^.!?]+)", "isometric_route"),
            (r"\bcycle\s*:\s*([^.!?]+)", "cycle"),
        ):
            stages = re.search(pattern, narration, re.I)
            if not stages:
                continue
            names = [_short(value) for value in stages[1].split(",")]
            minimum = 3 if visual_type == "cycle" else 2
            if minimum <= len(names) <= 5 and all(names) and len(set(names)) == len(names):
                scene.kind = "teaching"
                scene.visual = {"type": visual_type, "labels": names}
                break
        if scene.visual:
            continue
        if ratio and int(ratio[1]) <= int(ratio[2]) <= 40:
            scene.kind = "teaching"
            scene.visual = {"type": "pictograph", "filled": int(ratio[1]),
                            "total": int(ratio[2]), "caption": _short(ratio[3])}
            continue
        if pair:
            labels = [_short(pair[2]), _short(pair[1])]
            kind = "cause_effect"
        else:
            bullets = [str(value).strip() for value in scene.bullets if str(value).strip()]
            counts = [re.fullmatch(r"([^:]{1,32}):\s*(\d+(?:\.\d+)?)(?:\s*([a-z%]+))?", line, re.I)
                      for line in bullets]
            if 2 <= len(counts) <= 5 and all(counts) and len({row[3] for row in counts}) == 1:
                labels = [f"{row[1]}{' (' + row[3] + ')' if row[3] else ''} | {row[2]}" for row in counts]
                years = [int(row[1]) for row in counts if re.fullmatch(r"(?:1[5-9]|20)\d{2}", row[1])]
                if len(years) == len(counts) and years == sorted(set(years)):
                    scene.kind = "teaching"
                    scene.visual = {"type": "line_chart", "labels": labels, "years": years,
                                    "unit": counts[0][3] or ""}
                    continue
                kind = "bar_chart"
            elif len(bullets) >= 2 and all(re.match(r"^(?:step\s+)?\d+[.):]\s*", line, re.I) for line in bullets):
                labels = [_short(re.sub(r"^(?:step\s+)?\d+[.):]\s*", "", line, flags=re.I))
                          for line in bullets[:5]]
                kind = "sequence"
            else:
                _direct_concepts(scene, has_image_model, pictured)
                continue
        if len(set(labels)) < 2 or any(not label for label in labels):
            _direct_concepts(scene, has_image_model, pictured)
            continue
        scene.kind = "teaching"
        scene.visual = {"type": kind, "labels": labels}
        cues = cue_from_narration(labels, narration)
        if cues:
            scene.visual["reveal_fractions"] = cues
    return plan
