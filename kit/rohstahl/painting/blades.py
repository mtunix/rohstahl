"""Blade steels. The tip is at the top, the guard at the bottom, the ridge runs down the middle."""

import numpy as np

from .brushes import Canvas, Relief, blur, colour, fill, line, mix, round_bar, smooth_step
from .metals import knotwork, metal, scrolls, signs, spots

EDGE = 7  # width of the sharpened edge

# --- building blocks ---------------------------------------------------------------------------


def steel(canvas: Canvas, tone: str, gloss: float = 0.8, scratches: int = 50, contrast: float = 0.13) -> Relief:
    """Ground steel, dull with age: one half in the light, one in the shade, and a sharpened edge."""
    streaks = canvas.noise(0.5, 26)
    clouds = canvas.noise(9, 70)
    grinding = canvas.noise(5, 0.5)
    side = smooth_step(canvas.x, canvas.width / 2 - 2, canvas.width / 2 + 2)
    half = 1 + contrast * (1 - 2 * side)
    paint = fill(canvas, tone) * (half * (1 + 0.17 * clouds + 0.08 * streaks + 0.04 * grinding))[..., None]
    paint, pitted = patina(canvas, paint)

    # Ground by hand: the border of the edge wanders, and the grindstone left marks across it.
    from_edge = np.minimum(canvas.x, canvas.width - canvas.x)
    border = from_edge + 1.1 * canvas.wear(5, 16) + 0.4 * canvas.wear(2.5)
    sharpened = 1 - smooth_step(border, EDGE - 2.5, EDGE + 2)
    marks = 0.13 * canvas.wear(2.4, 0.4) + 0.07 * canvas.wear(3, 1.2)
    paint = mix(paint, paint * 1.22 + 0.03, sharpened * np.clip(0.75 + 0.45 * canvas.wear(3, 12), 0, 1))
    paint = paint * (1 + sharpened * marks)[..., None]

    from_ridge = canvas.x - canvas.width / 2 + 0.5 * canvas.wear(9, 30)
    ridge = line(from_ridge + 0.5, 0.7, 1.4) * np.clip(0.4 + 0.7 * canvas.wear(4, 14), 0, 1)
    paint = mix(paint, paint * 1.3 + 0.03, 0.6 * ridge)
    groove = line(border - EDGE, 0.5, 1.2) * np.clip(0.5 + 0.6 * canvas.wear(4, 10), 0, 1)
    height = 0.2 * streaks + 0.3 * canvas.noise(6, 12) - 0.5 * groove - 0.5 * pitted
    dull = 0.65 * gloss * np.clip(0.75 + 0.5 * canvas.wear(4, 14), 0, 1)
    return scratched(canvas, Relief(paint, height, dull), scratches)


def patina(canvas: Canvas, paint: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """What years do to bare steel: brown and cold stains, grain along the blade, fields of tiny pits.
    Returns the new colours and the pits."""
    stains = smooth_step(canvas.wear(9, 26) + 0.6 * canvas.wear(4, 6) + 0.35 * canvas.wear(1.5), -0.1, 1.3)
    paint = mix(paint, paint * np.array([0.72, 0.66, 0.58]), 0.5 * stains)
    cold = smooth_step(canvas.wear(14, 40), 0, 1)
    paint = mix(paint, paint * np.array([0.92, 1.0, 1.07]), 0.35 * cold)
    grain = 0.08 * canvas.wear(0.5, 45) + 0.08 * canvas.wear(0.45, 10) + 0.07 * canvas.wear(0.6, 2.5)
    paint = paint * (1 + grain + 0.10 * canvas.wear(0.4))[..., None]

    fields = smooth_step(canvas.wear(8, 18), 0.1, 0.9)
    pitted = smooth_step(canvas.wear(0.9) + 0.35 * canvas.wear(3), 0.75, 1.35) * (0.25 + 0.75 * fields)
    return paint * (1 - 0.38 * pitted)[..., None], pitted


def nicked(canvas: Canvas, base: Relief, count: int) -> Relief:
    """Nicks and corroded pits along the blade. None is round, and most are shallow."""
    nicks = canvas.flat()
    uneven = 0.5 * canvas.wear(2.2) + 0.4 * canvas.wear(0.8)
    random = canvas.random
    for _ in range(count):
        x, y = random.uniform(0, canvas.width), random.uniform(0, canvas.height)
        half_width, half_length, lean = random.uniform(0.8, 1.7), random.uniform(1.5, 5), random.normal(0, 0.3)
        depth = canvas.wear_random.uniform(0.25, 1)
        rows = np.abs(canvas.y[:, 0] - y) < 2 * half_length
        across = canvas.x[rows] - x - lean * (canvas.y[rows] - y)
        distance = np.hypot(across / half_width, (canvas.y[rows] - y) / half_length) + uneven[rows]
        nicks[rows] = np.maximum(nicks[rows], depth * (1 - smooth_step(distance, 0.1, 1.15)))
    stained = np.clip(1.6 * blur(nicks, 2.2), 0, 1)
    paint = mix(base.colour, base.colour * colour("#8a6a50"), 0.3 * stained)
    return Relief(paint * (1 - 0.5 * nicks)[..., None], base.height - 1.4 * nicks, base.gloss)


def rusty(canvas: Canvas, base: Relief, tone: str, amount: float, size: float) -> Relief:
    """Old rust: ragged spots in the middle of a wide brown stain."""
    pattern = canvas.noise(size, size * 0.8) + 0.6 * canvas.noise(size / 3.5) + 0.25 * canvas.noise(0.6)
    pattern = pattern + 0.35 * canvas.wear(1.1) + 0.2 * canvas.wear(0.5)
    here = smooth_step(pattern, 0.9 - 1.3 * amount, 1.7 - 1.3 * amount)
    stain = np.clip(1.5 * blur(here, 4, 6) + 0.6 * blur(here, 1.6), 0, 1)
    paint = mix(base.colour, base.colour * colour("#7d5238"), 0.55 * stain)
    rust = fill(canvas, tone) * (1 + 0.45 * canvas.noise(1.3) + 0.3 * canvas.noise(4))[..., None]
    height = base.height - 0.5 * here + 0.4 * here * canvas.noise(0.8)
    return Relief(mix(paint, rust, 0.88 * here), height, np.asarray(base.gloss) * (1 - 0.9 * here))


def worn_through(canvas: Canvas, base: Relief, bare: str, amount: float) -> Relief:
    """A coloured skin that has worn off at the edges, on the ridge and in patches, down to the bare steel."""
    from_edge = np.minimum(canvas.x, canvas.width - canvas.x)
    from_ridge = np.abs(canvas.x - canvas.width / 2)
    rubbed = 1.5 * (1 - smooth_step(from_edge, EDGE - 2, EDGE + 5)) + 0.35 * (1 - smooth_step(from_ridge, 0, 3))
    share = rubbed + 0.55 * canvas.noise(4, 26) + 0.3 * canvas.noise(1.2, 5)
    share = smooth_step(share, 1.15 - amount, 1.9 - amount)
    grain = fill(canvas, bare) * (1 + 0.15 * canvas.noise(1, 14))[..., None]
    return Relief(mix(base.colour, grain, 0.85 * share), base.height - 0.3 * share, base.gloss)


def scratched(canvas: Canvas, base: Relief, count: int) -> Relief:
    """A few deep scratches, most of them shallow, and many hairlines, some of them bright."""
    result = Relief(base.colour.copy(), base.height.copy(), base.gloss)
    broken = np.clip(0.55 + 0.6 * canvas.wear(2, 4) + 0.3 * canvas.wear(0.8), 0, 1)
    random, wear = canvas.random, canvas.wear_random
    for _ in range(count):
        x, y = random.uniform(0, canvas.width), random.uniform(0, canvas.height)
        length, lean = random.uniform(6, 34), random.normal(0, 0.5)
        depth = random.uniform(0.4, 1.3) * wear.choice([0.8, 0.4, 0.2], p=[0.25, 0.4, 0.35])
        add_scratch(canvas, result, (x, y), length, lean, depth, broken)
    for _ in range(4 * count):
        place = wear.uniform(0, canvas.width), wear.uniform(0, canvas.height)
        add_scratch(canvas, result, place, 6 + wear.exponential(16), wear.normal(0, 0.45), 0.16, broken)
    pits = smooth_step(canvas.noise(0.8) + 0.3 * canvas.wear(0.6), 1.3, 2.0)
    return Relief(result.colour * (1 - 0.35 * pits)[..., None], result.height - 0.6 * pits, base.gloss)


def add_scratch(canvas: Canvas, base: Relief, place, length: float, lean: float, depth: float, broken) -> None:
    x, y = place
    inside = (np.abs(canvas.y[:, 0] - y) < length / 2).nonzero()[0]
    if not len(inside):
        return
    rows = slice(inside[0], inside[-1] + 1)
    along = (canvas.y[rows] - y) / (length / 2)
    bow = canvas.wear_random.normal(0, 0.6)
    distance = (canvas.x[rows] - x - lean * (canvas.y[rows] - y) - bow * along**2) / np.hypot(1, lean)
    share = line(distance, canvas.wear_random.uniform(0.15, 0.4), 0.8) * (1 - along**2) * broken[rows]
    base.height[rows] -= depth * share
    brighter = canvas.wear_random.uniform(-0.45, 0.4) * min(1, 2.5 * depth)
    base.colour[rows] *= (1 + brighter * share)[..., None]


def fuller(canvas: Canvas, base: Relief, middle: float, half_width: float, end: float) -> Relief:
    """A groove from the guard up to `end` (0 = tip, 1 = guard)."""
    distance = canvas.x - middle
    top = end * canvas.height
    here_width = half_width * np.sqrt(np.clip((canvas.y - top) / 26, 0, 1))
    inside = smooth_step(here_width - np.abs(distance) + 0.4 * canvas.wear(3, 14), -1.1, 1.1)
    share = np.clip(distance / half_width, -1, 1)
    # The light comes from the left, so the right wall of the groove is lit.
    shade = 1 + inside * (0.34 * share - 0.26)
    rim = line(np.abs(distance) - here_width - 0.7, 0.6, 1.2) * (here_width > 0.5)
    rim = rim * np.clip(0.3 + 0.8 * canvas.wear(3, 12), 0, 1)  # worn bright in places only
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
    # The ornament is old: rubbed flat in some places, full of dirt in others.
    pattern = pattern * (1 - 0.75 * smooth_step(canvas.noise(5, 16) + 0.5 * canvas.noise(1.5), 0.0, 1.0))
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
    return rusty(canvas, base, "#43382f", 0.24, 6)


def rusted_steel(canvas):
    base = fuller(canvas, steel(canvas, "#7a7570", 0.45, 120), canvas.width / 2, 7, 0.3)
    base = rusty(canvas, base, "#5e3923", 0.5, 8)
    return rusty(canvas, base, "#2c1911", 0.27, 4)


def blackened_steel(canvas):
    marks = canvas.flat()
    for _ in range(230):
        x, y = canvas.random.uniform(0, canvas.width), canvas.random.uniform(0, canvas.height)
        size = canvas.random.uniform(6, 11)
        rows = np.abs(canvas.y[:, 0] - y) < size
        distance = np.hypot(canvas.x[rows] - x, canvas.y[rows] - y) / size
        marks[rows] = np.minimum(marks[rows], 1.7 * (np.clip(distance, 0, 1) ** 2 - 1))
    base = steel(canvas, "#4c4b4b", 0.4, 60)
    return rusty(canvas, Relief(base.colour, base.height + 0.8 * marks, 0.35), "#46291a", 0.2, 6)


def folded_steel(canvas):
    """Pattern-welded steel: light and dark layers in flowing lines, almost polished away."""
    base = nicked(canvas, steel(canvas, "#80858a", 0.7, 40, 0.14), 45)
    from_ridge = canvas.x - canvas.width / 2
    flow = 4.5 * canvas.noise(6, 34) + 0.9 * canvas.noise(2, 8)
    layers = 0.5 + 0.5 * np.sin((np.abs(from_ridge) * 0.8 + flow) * 1.9)
    core = line(from_ridge, canvas.width / 2 - EDGE - 1, 1.5)
    dark = smooth_step(layers, 0.3, 0.9) * core * (0.75 + 0.25 * canvas.noise(8, 40))
    return Relief(base.colour * (1 - 0.38 * dark)[..., None], base.height - 0.35 * dark, base.gloss)


def tempered_steel(canvas):
    """A dark back and a pale hardened edge with an uneven border."""
    base = nicked(canvas, steel(canvas, "#747c84", 0.9, 60, 0.12), 50)
    from_edge = np.minimum(canvas.x, canvas.width - canvas.x)
    border = 12.5 + 1.6 * canvas.noise(40, 14) + 0.9 * canvas.noise(40, 4)
    hard = 1 - smooth_step(from_edge, border - 2.6, border + 2.6)
    return Relief(mix(base.colour * 0.74, base.colour * 1.22 + 0.03, hard), base.height, base.gloss)


def blued_steel(canvas):
    """Steel turned dark blue in the fire. Use has rubbed the colour off the edges."""
    base = fuller(canvas, steel(canvas, "#2f3947", 0.8, 70, 0.2), canvas.width / 2, 6.5, 0.42)
    base = worn_through(canvas, base, "#7d848a", 0.3)
    return nicked(canvas, base, 55)


def knotwork_steel(canvas):
    pattern, height = knotwork(canvas.x - canvas.width / 2, canvas.y, 58, 13, 3.1)
    base = steel(canvas, "#8f959a")
    return with_panel(canvas, base, panel(canvas, 0.4), pattern, 2.2 * height, "#83888c", "#1f2123")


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
    return with_panel(canvas, base, panel(canvas, 0.52), pattern, 1.9 * pattern, "#8d6d35", "#221d18")


def engraved_gold(canvas):
    lying = Canvas(canvas.height, canvas.width, 1)
    pattern = scrolls(lying, canvas.height / 24, 9).T
    base = nicked(canvas, steel(canvas, "#7a6234", 0.7, 60), 45)
    return with_panel(canvas, base, panel(canvas, 0.12, 70), pattern, 2.0 * pattern, "#94743c", "#2f2212")


def blood_stained_steel(canvas):
    base = fuller(canvas, steel(canvas, "#7f8082", 0.6, 130), canvas.width / 2, 7.5, 0.3)
    drops = canvas.noise(6, 26) + 0.6 * canvas.noise(2, 9) + 0.25 * canvas.noise(0.7)
    share = drops - 0.9 * smooth_step(canvas.y / canvas.height, 0.35, 0.8)
    stain = smooth_step(share, -0.05, 0.7)
    return Relief(
        mix(base.colour, "#33100d", 0.8 * stain), base.height + 0.3 * stain, base.gloss * (1 - 0.5 * stain)
    )


def bronze(canvas):
    base = fuller(canvas, steel(canvas, "#6b5234", 0.6, 80, 0.18), canvas.width / 2, 9, 0.2)
    base = worn_through(canvas, base, "#a08350", 0.25)
    return spots(canvas, nicked(canvas, base, 55), "#46574a", 0.16, 6, 0.2)


def ore_steel(canvas):
    """Steel forged with magic ore: a cold blue shimmer and a few thin veins."""
    base = nicked(canvas, steel(canvas, "#66788a", 0.95, 45, 0.18), 45)
    veins = np.abs(canvas.noise(5, 40) + 0.4 * canvas.noise(2, 9))
    present = smooth_step(canvas.noise(14, 60), -0.1, 0.7)
    vein = (1 - smooth_step(veins, 0.01, 0.08)) * present
    glow = (1 - smooth_step(veins, 0.0, 0.45)) * present
    paint = mix(base.colour * 0.9, "#5f94b8", 0.35 * glow)
    return Relief(mix(paint, "#a9cfe2", 0.6 * vein), base.height - 0.5 * vein, base.gloss)


SURFACES = {
    "plain steel": plain_steel,
    "fullered steel": fullered_steel,
    "twin-fullered steel": twin_fullered_steel,
    "worn steel": worn_steel,
    "rusted steel": rusted_steel,
    "blackened steel": blackened_steel,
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
