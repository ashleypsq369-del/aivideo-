"""Extract a compact, named Twemoji illustration subset from the official archive."""

from __future__ import annotations

from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "visual_library" / "twemoji-v14.0.2-source.zip"
TARGET = ROOT / "visual_library" / "twemoji-illustrations-14.0.2.zip"
LICENSE_GRAPHICS = ROOT / "visual_library" / "twemoji-graphics-CC-BY-4.0.txt"
LICENSE_CODE = ROOT / "visual_library" / "twemoji-code-MIT.txt"

# Name, Unicode codepoint(s). The local filenames make these assets searchable
# and usable without a runtime emoji font or a network request.
ASSETS = {
    "atom": "269b", "microscope": "1f52c", "test-tube": "1f9ea", "petri-dish": "1f9eb",
    "dna": "1f9ec", "brain": "1f9e0", "syringe": "1f489", "pill": "1f48a", "tooth": "1f9b7",
    "bone": "1f9b4", "lungs": "1fac1", "heart-anatomy": "1fac0", "microbe": "1f9a0",
    "seedling": "1f331", "evergreen-tree": "1f332", "deciduous-tree": "1f333", "palm-tree": "1f334",
    "cactus": "1f335", "herb": "1f33f", "four-leaf-clover": "1f340", "maple-leaf": "1f341",
    "fallen-leaf": "1f342", "flower": "1f33c", "cherry-blossom": "1f338", "rose": "1f339",
    "sunflower": "1f33b", "tulip": "1f337", "mushroom": "1f344", "grapes": "1f347",
    "apple": "1f34e", "corn": "1f33d", "wheat": "1f33e", "caterpillar": "1f41b",
    "butterfly": "1f98b", "bee": "1f41d", "lady-beetle": "1f41e", "spider": "1f577",
    "turtle": "1f422", "snake": "1f40d", "lizard": "1f98e", "frog": "1f438", "fish": "1f41f",
    "tropical-fish": "1f420", "octopus": "1f419", "whale": "1f40b", "dolphin": "1f42c",
    "shark": "1f988", "elephant": "1f418", "giraffe": "1f992", "lion": "1f981", "tiger": "1f405",
    "panda": "1f43c", "monkey": "1f412", "bird": "1f426", "penguin": "1f427", "owl": "1f989",
    "fox": "1f98a", "horse": "1f40e", "cow": "1f404", "dog": "1f415", "cat": "1f408",
    "sun": "2600", "cloud": "2601", "rain-cloud": "1f327", "thunder-cloud": "26c8",
    "snow-cloud": "1f328", "fog": "1f32b", "tornado": "1f32a", "rainbow": "1f308",
    "thermometer": "1f321", "wind-face": "1f32c", "water-wave": "1f30a", "droplet": "1f4a7",
    "school": "1f3eb", "graduation-cap": "1f393", "books": "1f4da", "book": "1f4d6",
    "notebook": "1f4d3", "pencil": "270f", "pencil-and-paper": "1f4dd", "ruler": "1f4cf",
    "scissors": "2702", "backpack": "1f392", "abacus": "1f9ee", "globe": "1f310",
    "hammer": "1f528", "wrench": "1f527", "gear": "2699", "toolbox": "1f9f0",
    "screwdriver": "1fa9b", "magnet": "1f9f2", "flashlight": "1f526", "ladder": "1fa9c",
    "saw": "1fa9a", "brick": "1f9f1", "electric-plug": "1f50c", "battery": "1f50b",
    "light-bulb": "1f4a1", "satellite": "1f6f0", "satellite-antenna": "1f4e1", "robot": "1f916",
    "laptop": "1f4bb", "desktop-computer": "1f5a5", "keyboard": "2328", "printer": "1f5a8",
    "mobile-phone": "1f4f1", "camera": "1f4f7", "telescope": "1f52d", "rocket": "1f680",
    "planet": "1fa90", "moon": "1f319", "milky-way": "1f30c", "comet": "2604",
    "water-drop": "1f4a7", "recycling": "267b", "construction-site": "1f3d7", "factory": "1f3ed",
}

def main() -> None:
    if not SOURCE.is_file():
        raise FileNotFoundError(SOURCE)
    written = []
    with ZipFile(SOURCE) as upstream, ZipFile(TARGET, "w", ZIP_DEFLATED, compresslevel=8) as output:
        prefix = "twemoji-14.0.2/assets/72x72/"
        members = set(upstream.namelist())
        for name, code in ASSETS.items():
            member = prefix + code + ".png"
            if member not in members:
                continue
            output.writestr(name + ".png", upstream.read(member))
            written.append(name)
        graphics_license = "twemoji-14.0.2/LICENSE-GRAPHICS"
        code_license = "twemoji-14.0.2/LICENSE"
        if graphics_license in members:
            LICENSE_GRAPHICS.write_bytes(upstream.read(graphics_license))
        if code_license in members:
            LICENSE_CODE.write_bytes(upstream.read(code_license))
    missing = sorted(set(ASSETS) - set(written))
    print(f"Extracted {len(written)} named color illustrations to {TARGET}")
    print(f"Included graphics and code licenses at {LICENSE_GRAPHICS} and {LICENSE_CODE}")
    if missing:
        print("Not present in this upstream version:", ", ".join(missing))

if __name__ == "__main__":
    main()
