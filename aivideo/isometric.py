"""Lightweight orthographic 3D stage for an ordered supply or process route."""
import math

from PIL import ImageDraw

from .teaching_visuals import arrow, font

FACES = (
    ((0, 3, 2, 1), "#40677c"), ((4, 5, 6, 7), "#b2eadf"),
    ((0, 1, 5, 4), "#508e98"), ((1, 2, 6, 5), "#33707c"),
    ((2, 3, 7, 6), "#64a59f"), ((3, 0, 4, 7), "#357482"),
)


def _cuboid(cx, depth, base, width, length, height):
    return [(cx + u * width / 2, depth + v * length / 2, base + z * height)
            for z in (0, 1) for u, v in ((-1,-1), (1,-1), (1,1), (-1,1))]


def draw_isometric_route(image, spec, progress):
    draw = ImageDraw.Draw(image)
    names = spec["labels"]
    eased = 1 - (1 - max(0, min(1, progress))) ** 3
    angle = .48 - .20 * eased
    cosine, sine = math.cos(angle), math.sin(angle)
    pitch = .57
    positions = [(i - (len(names) - 1) / 2) * (10 / len(names)) for i in range(len(names))]
    scale = 138

    def camera(x, y, z):
        rotate_x, rotate_y = cosine * x - sine * y, sine * x + cosine * y
        return ((960 + scale * rotate_x, 605 + scale * (rotate_y * pitch - z)),
                rotate_y + z * pitch)

    ground = [camera(x, y, 0)[0] for x, y in ((-5.6,-1.95), (5.6,-1.95), (5.6,1.95), (-5.6,1.95))]
    draw.polygon(ground, fill="#c7e2e2", outline="#9ebfc6", width=3)
    faces = []
    for i, x in enumerate(positions):
        if i < len(positions) - 1:
            a = camera(x + .61, -.87, 0)[0]
            b = camera(positions[i + 1] - .61, -.87, 0)[0]
            arrow(draw, a, b, "#648d9e", max(0, min(1, eased * 2 - i * .22)))
        heights = (1.4, 1.0, 1.25, .9, 1.1)
        height = heights[i % len(heights)] * max(.1, min(1, .25 + eased * 2 - .12 * i))
        blocks = [_cuboid(x, .25, 0, 1.1, 1.0, height),
                  _cuboid(x, .28, height, .64, .62, .23)]
        for block in blocks:
            transformed = [camera(*vertex) for vertex in block]
            for face, color in FACES:
                depth = sum(transformed[j][1] for j in face) / len(face)
                screen = [transformed[j][0] for j in face]
                faces.append((depth, color, screen))
    for _, color, screen in sorted(faces, key=lambda face: face[0]):
        draw.polygon(screen, fill=color, outline="#2b6470", width=2)
    for i, (x, name) in enumerate(zip(positions, names)):
        cx, cy = camera(x, 1.45, 0)[0]
        size = 29
        while size > 16 and draw.textlength(name, font=font(size, True)) > 1400 / len(names):
            size -= 1
        draw.text((cx, cy + 46), name, fill="#173342", font=font(size, True), anchor="mt")
    draw.text((960, 945), "Schematic route · each building represents a stage",
              fill="#48635c", font=font(29), anchor="mt")
