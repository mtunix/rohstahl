"""Blade steels. The tip is at the top, the guard at the bottom, the ridge runs down the middle."""

import numpy as np

from .brushes import Canvas, Relief, blur, fill, line, mix, round_bar, smooth_step
from .metals import knotwork, metal, scrolls, signs, spots

EDGE = 7  # width of the sharpened edge

# --- building blocks ---------------------------------------------------------------------------


def steel(canvas: Canvas, tone: str, gloss: float = 0.8, scratches: int = 50, contrast: float = 0.13) -> Relief:
    """Ground steel: one half in the light, one in the shade, and a bright sharpened edge."""
    streaks = canvas.noise(0.5, 26)
    clouds = canvas.noise(9, 70)
    grinding = canvas.noise(5, 0.5)
    half = np.where(canvas.x < canvas.width / 2, 1 + contrast, 1 - contrast)
    paint = fill(canvas, tone) * (half * (1 + 0.17 * clouds + 0.1 * streaks + 0.05 * grinding))[..., None]

    from_edge = np.minimum(canvas.x, canvas.width - canvas.x)
    sharpened = 1 - smooth_step(from_edge, EDGE - 0.8, EDGE + 0.8)
    paint = mix(paint, paint * 1.28 + 0.03, sharpened)
    from_ridge = canvas.x - canvas.width / 2
    ridge = line(from_ridge + 0.5, 0.7, 0.8)
    paint = mix(paint, paint * 1.4 + 0.05, 0.7 * ridge)
    height = 0.25 * streaks + 0.3 * canvas.noise(6, 12) - 0.9 * line(from_edge - EDGE, 0.6)
    base = Relief(paint, height, gloss)
    return scratched(canvas, base, scratches)


def scratched(canvas: Canvas, base: Relief, count: int) -> Relief:
    """Short scratches and small pits."""
    height = base.height.copy()
    random = canvas.random
    for _ in range(count):
        x, y = random.uniform(0, canvas.width), random.uniform(0, canvas.height)
        length, lean = random.uniform(6, 34), random.normal(0, 0.5)
        inside = (np.abs(canvas.y[:, 0] - y) < length / 2).nonzero()[0]
        if not len(inside):
            continue
        rows = slice(inside[0], inside[-1] + 1)
        along = (canvas.y[rows] - y) / (length / 2)
        distance = (canvas.x[rows] - x - lean * (canvas.y[rows] - y)) / np.hypot(1, lean)
        height[rows] -= random.uniform(0.4, 1.3) * line(distance, 0.35, 0.8) * (1 - along**2)
    pits = smooth_step(canvas.noise(0.8), 1.35, 1.8)
    return Relief(base.colour * (1 - 0.35 * pits)[..., None], height - 0.7 * pits, base.gloss)


def fuller(canvas: Canvas, base: Relief, middle: float, half_width: float, end: float) -> Relief:
    """A groove from the guard up to `end` (0 = tip, 1 = guard)."""
    distance = canvas.x - middle
    top = end * canvas.height
    here_width = half_width * np.sqrt(np.clip((canvas.y - top) / 26, 0, 1))
    inside = smooth_step(here_width - np.abs(distance), -0.6, 0.6)
    share = np.clip(distance / half_width, -1, 1)
    # The light comes from the left, so the right wall of the groove is lit.
    shade = 1 + inside * (0.34 * share - 0.26)
    rim = line(np.abs(distance) - here_width - 0.7, 0.6, 0.8) * (here_width > 0.5)
    paint = base.colour * (shade * (1 + 0.22 * rim))[..., None]
    height = base.height * (1 - 0.5 * inside) - 1.6 * inside * round_bar(distance, half_width * 1.02)
    return Relief(paint, height, base.gloss)


def panel(canvas: Canvas, start: float, pointed: float = 40) -> np.ndarray:
    """1 on an ornamented field next to the guard that ends in a point, 0 elsewhere."""
    distance = np.abs(canvas.x - canvas.width / 2)
    top = start * canvas.height + distance / (canvas.width / 2) * pointed
    return smooth_step(canvas.y, top - 0.8, top + 0.8) * line(distance, canvas.width / 2 - EDGE - 3, 1.0)


def with_panel(
    canvas: Canvas, base: Relief, where, pattern, height, bright: str, ground: str, gloss=0.8
) -> Relief:
    outline = np.clip(blur(where, 1.4) * (1 - where) * 3.5, 0, 1)
    ornament = metal(canvas, bright, 0.2, 0.3).colour
    paint = mix(fill(canvas, ground) * (1 + 0.2 * canvas.noise(3))[..., None], ornament, pattern)
    return Relief(
        mix(base.colour * (1 - 0.5 * outline)[..., None], paint, where),
        base.height * (1 - where) + where * (height - 1.2) - outline,
        np.asarray(base.gloss) * (1 - where) + where * (0.2 + gloss * pattern),
    )


# --- the surfaces ------------------------------------------------------------------------------


def plain_steel(canvas):
    return steel(canvas, "#8d9298", contrast=0.17)


def fullered_steel(canvas):
    return fuller(canvas, steel(canvas, "#959a9f"), canvas.width / 2, 8, 0.24)


def twin_fullered_steel(canvas):
    base = steel(canvas, "#8b8f92", contrast=0.08)
    for shift in (-9.5, 9.5):
        base = fuller(canvas, base, canvas.width / 2 + shift, 4.6, 0.36)
    return base


def worn_steel(canvas):
    base = steel(canvas, "#7f7f7c", 0.55, 210)
    return spots(canvas, base, "#4a3f36", 0.24, 6, 0.4)


def rusted_steel(canvas):
    base = fuller(canvas, steel(canvas, "#7a7570", 0.45, 120), canvas.width / 2, 7, 0.3)
    base = spots(canvas, base, "#7a4526", 0.5, 8, 0.6)
    return spots(canvas, base, "#3b2013", 0.27, 4, 0.9)


def black_iron(canvas):
    marks = canvas.flat()
    for _ in range(230):
        x, y = canvas.random.uniform(0, canvas.width), canvas.random.uniform(0, canvas.height)
        size = canvas.random.uniform(6, 11)
        rows = np.abs(canvas.y[:, 0] - y) < size
        distance = np.hypot(canvas.x[rows] - x, canvas.y[rows] - y) / size
        marks[rows] = np.minimum(marks[rows], 1.7 * (np.clip(distance, 0, 1) ** 2 - 1))
    base = steel(canvas, "#4c4b4b", 0.4, 60)
    return spots(canvas, Relief(base.colour, base.height + marks, 0.45), "#54331f", 0.2, 6, 0.3)


def folded_steel(canvas):
    """Pattern-welded steel: light and dark layers in flowing lines."""
    base = steel(canvas, "#85888b", 0.7, 30, 0.1)
    from_ridge = canvas.x - canvas.width / 2
    flow = 5.5 * canvas.noise(7, 22) + 1.2 * canvas.noise(2.5, 6)
    layers = 0.5 + 0.5 * np.sin((np.abs(from_ridge) * 0.55 + flow) * 1.7 + canvas.y * 0.09)
    core = line(from_ridge, canvas.width / 2 - EDGE - 1, 1.5)
    dark = smooth_step(layers, 0.35, 0.7) * core
    return Relief(mix(base.colour * 1.12, base.colour * 0.5, dark), base.height - 0.5 * dark, base.gloss)


def tempered_steel(canvas):
    """A dark back and a pale, wavy hardened edge."""
    base = steel(canvas, "#7a828a", 0.9, 40, 0.06)
    from_edge = np.minimum(canvas.x, canvas.width - canvas.x)
    wave = 13 + 2.6 * np.sin(canvas.y / 9.5) + 1.5 * np.sin(canvas.y / 23) + 1.2 * canvas.noise(3, 5)
    hard = 1 - smooth_step(from_edge, wave - 2.2, wave + 1.2)
    paint = mix(base.colour * 0.72, base.colour * 1.32 + 0.04, hard)
    return Relief(paint, base.height, base.gloss)


def blued_steel(canvas):
    base = steel(canvas, "#3e5473", 0.95, 45, 0.18)
    from_edge = np.minimum(canvas.x, canvas.width - canvas.x)
    bare = 1 - smooth_step(from_edge, EDGE - 0.8, EDGE + 0.8)
    base = Relief(mix(base.colour, fill(canvas, "#a9b0b6"), 0.85 * bare), base.height, base.gloss)
    return fuller(canvas, base, canvas.width / 2, 6.5, 0.42)


def knotwork_steel(canvas):
    pattern, height = knotwork(canvas.x - canvas.width / 2, canvas.y, 58, 13, 3.1)
    base = steel(canvas, "#8f959a")
    return with_panel(canvas, base, panel(canvas, 0.4), pattern, 2.2 * height, "#a9adb0", "#25272a")


def inscribed_steel(canvas):
    base = fuller(canvas, steel(canvas, "#858b92"), canvas.width / 2, 10, 0.27)
    places = [(canvas.width / 2, y) for y in np.arange(0.33, 0.98, 0.031) * canvas.height]
    pattern = signs(canvas.x, canvas.y, places, 5.2, canvas.random, 1.0)
    return Relief(mix(base.colour, "#14110f", 0.85 * pattern), base.height - 1.6 * pattern, base.gloss)


def gold_inlaid_steel(canvas):
    # The scrolls are drawn lying down, as on a guard, and then turned upright.
    lying = Canvas(canvas.height, canvas.width, 1)
    pattern = scrolls(lying, canvas.height / 26, 8).T
    base = steel(canvas, "#666c75", 0.85)
    return with_panel(canvas, base, panel(canvas, 0.52), pattern, 1.9 * pattern, "#c0953f", "#2a241e")


def engraved_gold(canvas):
    lying = Canvas(canvas.height, canvas.width, 1)
    pattern = scrolls(lying, canvas.height / 24, 9).T
    base = steel(canvas, "#a68543", 0.85, 40)
    return with_panel(canvas, base, panel(canvas, 0.12, 70), pattern, 2.0 * pattern, "#c9a04d", "#4a3216")


def blood_stained_steel(canvas):
    base = fuller(canvas, steel(canvas, "#7f8082", 0.6, 130), canvas.width / 2, 7.5, 0.3)
    drops = canvas.noise(6, 26) + 0.6 * canvas.noise(2, 9) + 0.25 * canvas.noise(0.7)
    share = drops - 0.9 * smooth_step(canvas.y / canvas.height, 0.35, 0.8)
    stain = smooth_step(share, -0.05, 0.7)
    return Relief(
        mix(base.colour, "#4a0f0c", 0.82 * stain), base.height + 0.3 * stain, base.gloss * (1 - 0.5 * stain)
    )


def bronze(canvas):
    base = fuller(canvas, steel(canvas, "#93693c", 0.7, 90), canvas.width / 2, 9, 0.2)
    return spots(canvas, base, "#4f6e58", 0.2, 6, 0.2)


def ore_steel(canvas):
    """Steel forged with magic ore: pale blue veins under the surface."""
    base = steel(canvas, "#6f8fa8", 0.95, 25, 0.16)
    veins = np.abs(canvas.noise(5, 20) + 0.5 * canvas.noise(2, 5))
    vein = 1 - smooth_step(veins, 0.02, 0.14)
    glow = 1 - smooth_step(veins, 0.0, 0.5)
    paint = mix(base.colour * 0.85, "#7fb7d6", 0.4 * glow)
    return Relief(mix(paint, "#d8f0fa", 0.8 * vein), base.height - 0.4 * vein, base.gloss)


SURFACES = {
    "plain steel": plain_steel,
    "fullered steel": fullered_steel,
    "twin-fullered steel": twin_fullered_steel,
    "worn steel": worn_steel,
    "rusted steel": rusted_steel,
    "black iron": black_iron,
    "folded steel": folded_steel,
    "tempered steel": tempered_steel,
    "blued steel": blued_steel,
    "knotwork steel": knotwork_steel,
    "inscribed steel": inscribed_steel,
    "gold-inlaid steel": gold_inlaid_steel,
    "engraved gold": engraved_gold,
    "blood-stained steel": blood_stained_steel,
    "bronze": bronze,
    "ore steel": ore_steel,
}
