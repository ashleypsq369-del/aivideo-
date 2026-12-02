"""Build editable lesson examples and animated drafts into an offline resource pack."""
import argparse
from io import BytesIO
import json
from pathlib import Path
import sys
import tarfile
from tempfile import TemporaryDirectory
import wave
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from aivideo.composition import draw_audio_trace, extract_tables, table_scene_specs
from aivideo.local_visuals import _paper_art, cover_spec, illustration_frame
from aivideo.models import Scene
from aivideo.teaching_visuals import render_teaching_frame
from aivideo.visual_director import RECIPES, preview_visuals
from aivideo.visual_library import ROOT as LIBRARY

DATA_SOURCE = """# Compare collected water

A class compared the amount of water in three containers.

| Container | Water collected |
|---|---|
| Jar | 120 mL |
| Cup | 80 mL |
| Bowl | 160 mL |
"""

TEMPLATES = (
    ("table-chart", "Compare collected water", DATA_SOURCE,
     next(table_scene_specs(extract_tables(DATA_SOURCE)[1]))),
    ("line-graph", "Observe change over time",
     "2020: 2 cm. 2022: 6 cm. 2025: 8 cm.",
     {"type":"line_chart","labels":["2020 | 2","2022 | 6","2025 | 8"],"years":[2020,2022,2025],"unit":"cm"}),
    ("bar-chart", "Compare collection amounts", "Jar: 120 mL. Cup: 80 mL. Bowl: 160 mL.",
     {"type":"bar_chart","labels":["Jar (mL) | 120","Cup (mL) | 80","Bowl (mL) | 160"]}),
    ("process-diagram", "Check a measurement",
     "Follow these steps.\n\nPrepare: Check that the cup is empty.\nMeasure: Fill it to the reference line.\nRecord: Note the value and its unit.",
     {"type":"sequence","labels":["Prepare the cup","Measure","Record the value"]}),
    ("cycle-diagram", "Follow a repeated routine", "Cycle: Plan, Do, Review.",
     {"type":"cycle","labels":["Plan","Do","Review"]}),
    ("before-after", "Compare before and after", "Before: Notes in separate files. After: One shared outline.",
     {"type":"before_after","labels":["Separate notes","Shared outline"]}),
    ("timeline", "Put milestones in order", "2020: First prototype.\n2022: Classroom trial.\n2025: Revised design.",
     {"type":"timeline","labels":["2020 | First prototype","2022 | Classroom trial","2025 | Revised design"]}),
    ("pictograph", "Read the survey result", "8 out of 10 learners used the practice file.",
     {"type":"pictograph","filled":8,"total":10,"caption":"Used the practice file"}),
    ("country-map", "Locate two countries", "Map: Iceland, Ghana.",
     {"type":"country_map","countries":["Iceland","Ghana"]}),
    ("exploded-figure", "Show the layers", "Layers top to bottom: surface, insulation, base.",
     {"type":"exploded_stack","labels":["Surface","Insulation","Base"]}),
    ("isometric-route", "Follow the delivery route", "3D route: factory, warehouse, store.",
     {"type":"isometric_route","labels":["Factory","Warehouse","Store"]}),
    ("sketch-collage", "Prepare a garden bed", "Water the soil. Check that the plants have enough light.",
     {"type":"sketch_collage","labels":["Water","Plants","Light"],"assets":["droplets","sprout","sun"]}),
    ("illustrated-poster", "Grow a garden", "Plants use water and light.",
     cover_spec("Grow a garden", "Plants use water and light.")),
    ("audio-visual", "Compare collected water", DATA_SOURCE,
     next(table_scene_specs(extract_tables(DATA_SOURCE)[1]))),
    ("code-editor", "Run a small Python example", "A loop prints each name once.",
     {"type":"demo","panels":["names = ['Ada', 'Grace']\nfor name in names:\n    print(name)", "Ada\nGrace"]}),
    ("terminal", "Inspect a Git working tree", "git status reports which files have changed.",
     {"type":"demo","panels":["$ git status --short", " M README.md\n?? notes.md"]}),
    ("compiler", "Follow a compiler pipeline", "Source is tokenized, parsed, checked and translated.",
     {"type":"sequence","labels":["Source characters","Tokens","Syntax tree","Intermediate code","Target instructions"]}),
    ("network-topology", "Trace a home network connection", "A laptop sends traffic through an access point and router.",
     {"type":"sequence","labels":["Laptop","Wireless access point","Router","Internet"]}),
    ("dns", "Resolve a website name", "The resolver obtains an address before the client connects.",
     {"type":"sequence","labels":["Client asks resolver","Resolver obtains address","Client connects"]}),
    ("it-incident", "Investigate a service interruption", "Check impact, isolate the cause, restore, then verify.",
     {"type":"sequence","labels":["Check impact","Isolate cause","Restore service","Verify recovery"]}),
    ("database", "Keep related records connected", "An order references a customer ID.",
     {"type":"mapping","labels":["Customers: id","Orders: customer_id"]}),
    ("engineering", "Explain a layered assembly", "Layers top to bottom: panel, insulation, frame.",
     {"type":"exploded_stack","labels":["Panel","Insulation","Frame"]}),
    ("biology", "Follow energy through a food chain", "An example food chain runs from grass to rabbit to fox.",
     {"type":"sequence","labels":["Grass","Rabbit","Fox"]}),
    ("medicine", "Compare pulse measurements", "Fictional practice data: resting pulse 70 and walking pulse 98 beats per minute.",
     {"type":"bar_chart","labels":["Resting (bpm) | 70","Walking (bpm) | 98"]}),
    ("history", "Sequence the first crewed lunar missions", "1968: Apollo 8 orbited the Moon. 1969: Apollo 11 landed on the Moon.",
     {"type":"timeline","labels":["1968 | Apollo 8 orbits the Moon","1969 | Apollo 11 lands"]}),
    ("mathematics", "Solve a one-step equation", "To solve x + 4 = 9, subtract 4 from both sides.",
     {"type":"worked_example","labels":["x + 4 = 9","Subtract 4 from both sides","x = 5"]}),
    ("finance", "Read a sample monthly budget", "Fictional budget in dollars.",
     next(table_scene_specs(extract_tables("| Category | USD |\n|---|---|\n| Food | 250 |\n| Transit | 85 |")[1]))),
    ("language", "Compare past and present wording", "I walk to school today. I walked to school yesterday.",
     {"type":"comparison","labels":["Present: I walk","Past: I walked"]}),
    ("art", "Explore an illustration palette", "Try a palette with a light color, a warm color and a cool color.",
     {"type":"sketch_collage","labels":["Light","Warm","Cool"],"assets":["sun","flame","snowflake"]}),
    ("logistics", "Follow goods from source to store", "3D route: farm, distribution center, store.",
     {"type":"isometric_route","labels":["Farm","Distribution center","Store"]}),
)


def image_bytes(image, kind):
    stream = BytesIO()
    image.save(stream, format=kind)
    return stream.getvalue()


def make_drafts(archive, name, scene, audio_levels):
    art = _paper_art(scene.visual) if scene.visual["type"] == "local_cover" else None
    def frame(progress):
        image = (illustration_frame(art, scene.title, progress) if art is not None
                 else render_teaching_frame(scene, progress))
        if name == "audio-visual" and audio_levels:
            draw_audio_trace(image, audio_levels, round(progress * (len(audio_levels) - 1)))
        return image

    archive.writestr(f"drafts/{name}.png", image_bytes(frame(1), "PNG"))
    frames = [frame(i / 11).resize((576, 324), Image.Resampling.LANCZOS) for i in range(12)]
    stream = BytesIO()
    frames[0].save(stream, format="GIF", save_all=True, append_images=frames[1:],
                   duration=[120] * 11 + [720], loop=0)
    archive.writestr(f"animations/{name}.gif", stream.getvalue())


def audio_track(path):
    with wave.open(str(path), "rb") as track:
        if track.getsampwidth() != 2:
            raise ValueError("The sound example needs 16-bit PCM.")
        pcm = np.frombuffer(track.readframes(track.getnframes()), "<i2").astype(np.float32)
        pcm = pcm.reshape(-1, track.getnchannels()).mean(axis=1)
        samples = max(1, track.getframerate() // 12)
    return [min(1., float(np.sqrt(np.mean(part * part))) / 4200)
            for index in range(0, len(pcm), samples) if len(part := pcm[index:index+samples])]


def add_bootstrap_icons(archive, package):
    """Copy only original icons and their upstream license from the pinned package."""
    with tarfile.open(package, "r:gz") as source:
        license_file = source.extractfile("package/LICENSE")
        archive.writestr("artwork/bootstrap-icons/LICENSE", license_file.read())
        for member in source:
            if (member.isfile() and member.name.startswith("package/icons/")
                    and member.name.endswith(".svg")):
                archive.writestr(f"artwork/bootstrap-icons/{Path(member.name).name}",
                                 source.extractfile(member).read())
    archive.writestr("artwork/bootstrap-icons/SOURCE.txt",
                     "Bootstrap Icons 1.11.3\nhttps://icons.getbootstrap.com/\n")


def build(target, demo, bootstrap_package=None):
    target.parent.mkdir(parents=True, exist_ok=True)
    narration = demo / "audio" / "a_00.wav"
    levels = audio_track(narration) if narration.is_file() else []
    with TemporaryDirectory(dir=target.parent) as work:
        temporary = Path(work) / target.name
        with ZipFile(temporary, "w", ZIP_DEFLATED) as archive:
            archive.writestr("README.md", """# Studio offline visual resources

- Paste a file from samples into Studio and use Preview visual choices.
- Edit the JSON in templates and render it with Studio's renderer:
   python tools/build_visual_pack.py --template edited.json --output draft.zip
- Draft PNGs show final composition. GIFs preview each motion recipe.
- Artwork contains the original credited reference files and local icon pack.
- The narrated example is a Studio export for visual inspection.
- Keep the supplied credit and license notices with the reference artwork.
""")
            archive.write(ROOT / "LICENSES.md", "LICENSES.md")
            if bootstrap_package:
                add_bootstrap_icons(archive, bootstrap_package)
            for name, title, source, spec in TEMPLATES:
                archive.writestr(f"samples/{name}.md", source + "\n")
                scene = Scene("title" if spec["type"] == "local_cover" else "teaching",
                              title, visual=spec)
                archive.writestr(f"templates/{name}.json", json.dumps(scene.to_dict(), indent=2))
                make_drafts(archive, name, scene, levels)
            manifest = [{"id": name, "title": title, "recipe": spec["type"],
                         "purpose": RECIPES[spec["type"]][1]}
                        for name, title, _, spec in TEMPLATES]
            archive.writestr("catalog.json", json.dumps(manifest, indent=2))
            for name in ("catalog.json", "blue-marble.jpg", "earthrise.jpg", "earth-at-night.jpg",
                         "pillars-of-creation.png", "water-cycle.png", "lucide-0.468.0.zip",
                         "nasa-earthrise-animation.mp4"):
                archive.write(LIBRARY / name, f"artwork/{name}")
            archive.writestr("artwork/nasa-earthrise-animation-credit.md",
                             "Earthrise reconstruction by NASA Scientific Visualization Studio / Ernie Wright. "
                             "Reference asset from https://svs.gsfc.nasa.gov/4593/ . "
                             "NASA media guidelines: https://www.nasa.gov/nasa-brand-center/images-and-media/\n")
            for name in ("lesson.mp4", "poster.png", "visual-guide.png", "captions.vtt"):
                if (demo / name).is_file():
                    archive.write(demo / name, f"demo/{name}")
            if narration.is_file():
                archive.write(narration, "demo/narration.wav")
            archive.writestr("demo/visual-plan.json",
                             json.dumps(preview_visuals(DATA_SOURCE, "Compare collected water"), indent=2))
        temporary.replace(target)
    print(f"Saved {len(TEMPLATES)} visual recipes to {target}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--demo", type=Path, default=ROOT / "output" / "studio-local-visuals")
    parser.add_argument("--template", type=Path, help="Render one editable JSON template into a draft ZIP")
    parser.add_argument("--bootstrap-package", type=Path, help="Official Bootstrap Icons npm archive")
    args = parser.parse_args()
    if args.template:
        if args.output is None:
            parser.error("--template requires --output draft.zip")
        scene = Scene(**json.loads(args.template.read_text(encoding="utf-8")))
        if scene.visual.get("type") not in RECIPES:
            parser.error("The template specifies an unsupported visual recipe.")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with ZipFile(args.output, "w", ZIP_DEFLATED) as archive:
            make_drafts(archive, "preview", scene, [])
    else:
        build((args.output or LIBRARY / "studio-visual-pack.zip").resolve(),
              args.demo.resolve(), args.bootstrap_package)
