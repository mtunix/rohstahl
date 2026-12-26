"""Metals and horn for guards and pommels.

The picture runs along the bar: its middle is at the blade and its ends at the ends of the guard.
"""

import numpy as np

from .brushes import Canvas, Relief, blur, fill, line, mix, repeat, round_bar, smooth_step

# --- building blocks ---------------------------------------------------------------------------


def metal(canvas: Canvas, tone: str, brushed: float = 0.5, dents: float = 0.5, gloss: float = 0.75) -> Relief:
    """Forged metal with dents, scratches and cloudy reflections."""
    dent = canvas.noise(7, 6)
    scratches = canvas.noise(14, 0.45)
    clouds = canvas.noise(24, 7)
    paint = (
        fill(canvas, tone) * (1 + 0.24 * clouds + 0.1 * brushed * scratches + 0.06 * canvas.noise(1))[..., None]
    )
    paint = mix(paint, paint * 1.55, 0.55 * smooth_step(clouds + 0.4 * dent, 0.35, 1.3))
    return Relief(paint, 0.9 * dents * dent + 0.2 * brushed * scratches, gloss)


def spots(canvas: Canvas, base: Relief, tone: str, amount: float, size: float = 5, deep: float = 0.7) -> Relief:
    """Rust or tarnish that eats into the metal."""
    pattern = canvas.noise(size, size * 0.8) + 0.6 * canvas.noise(size / 3.5) + 0.25 * canvas.noise(0.6)
    here = smooth_step(pattern, 0.95 - 1.3 * amount, 1.45 - 1.3 * amount)
    paint = fill(canvas, tone) * (1 + 0.35 * canvas.noise(1.3) + 0.2 * canvas.noise(4))[..., None]
    height = base.height - deep * here + 0.45 * here * canvas.noise(0.8)
    return Relief(mix(base.colour, paint, 0.9 * here), height, np.asarray(base.gloss) * (1 - 0.9 * here))


def bevelled(canvas: Canvas, base: Relief, size: float = 7, raised: float = 2.4) -> Relief:
    """Slanted long edges."""
    from_edge = np.minimum(canvas.y, canvas.height - canvas.y)
    slope = np.clip(from_edge / size, 0, 1)
    crease = line(from_edge - size, 0.5)
    return Relief(base.colour * (1 - 0.25 * crease)[..., None], base.height + raised * slope, base.gloss)


def framed(canvas: Canvas, base: Relief, tone: str, width: float = 5) -> Relief:
    """A raised rim along both long edges."""
    from_edge = np.minimum(canvas.y, canvas.height - canvas.y)
    on_rim = line(from_edge - width / 2, width / 2)
    paint = fill(canvas, tone) * (1 + 0.15 * canvas.noise(4))[..., None]
    height = base.height * (1 - on_rim) + on_rim * (1.6 + 1.2 * round_bar(from_edge - width / 2, width / 2))
    shadow = 1 - 0.4 * line(from_edge - width - 1, 1, 1.6)
    return Relief(mix(base.colour * shadow[..., None], paint, on_rim), height, base.gloss)


def block(canvas: Canvas, base: Relief, position: float, half_width: float, raised: float = 2.0) -> Relief:
    """A raised collar across the bar. `position` runs from 0 to 1."""
    distance = canvas.x - position * canvas.width
    here = line(distance, half_width, 1.6)
    groove = line(np.abs(distance) - half_width - 1.2, 0.9, 1.4)
    height = base.height + here * raised * (0.6 + 0.4 * round_bar(distance, half_width * 1.1)) - 1.4 * groove
    return Relief(base.colour * (1 - 0.45 * groove)[..., None], height, base.gloss)


def rivets(canvas: Canvas, base: Relief, positions: list[tuple[float, float]], radius: float = 3.4) -> Relief:
    height, paint = base.height, base.colour
    for across, along in positions:
        distance = np.hypot(canvas.x - across * canvas.width, canvas.y - along * canvas.height)
        here = line(distance, radius)
        paint = paint * (1 - 0.45 * line(distance - radius - 0.7, 0.9, 1.5))[..., None]
        height = height * (1 - here) + here * (height + 2.3 * round_bar(distance, radius * 1.05))
    return Relief(paint, height, base.gloss)


def engraved(
    canvas: Canvas, base: Relief, pattern: np.ndarray, depth: float = 1.8, tone: str = "#15110d"
) -> Relief:
    """Cuts a pattern (0 to 1) into the surface and darkens it."""
    return Relief(
        mix(base.colour, tone, 0.72 * pattern), base.height - depth * pattern, base.gloss * (1 - 0.8 * pattern)
    )


def embossed(canvas: Canvas, base: Relief, pattern: np.ndarray, raised: float, ground: str) -> Relief:
    """Keeps the pattern high and lowers and darkens everything around it."""
    round_pattern = 0.6 * pattern + 0.4 * blur(pattern, 1.0)
    height = base.height + raised * round_pattern
    return Relief(mix(ground, base.colour, 0.15 + 0.85 * pattern), height, base.gloss * (0.3 + 0.7 * pattern))


# --- patterns ----------------------------------------------------------------------------------


def knotwork(across, along, step: float, size: float, half_width: float) -> tuple[np.ndarray, np.ndarray]:
    """A plait of two cords that cross over and under. Returns the pattern and its height."""
    phase = 2 * np.pi * along / step
    pattern, height = np.zeros_like(across), np.zeros_like(across)
    for sign in (1, -1):
        middle = sign * size * np.sin(phase)
        slope = size * 2 * np.pi / step * np.cos(phase)
        distance = (across - middle) / np.sqrt(1 + slope**2)
        on_top = 0.5 + 0.5 * sign * np.cos(phase / 1.0)
        cord = line(distance, half_width, 0.8)
        cord_height = cord * (0.55 + 0.45 * round_bar(distance, half_width * 1.1) + 0.7 * on_top)
        gap = line(distance, half_width + 1.0, 0.8) * (on_top > 0.5)
        pattern = np.where(gap > 0.5, cord, np.maximum(pattern, cord))
        height = np.where(gap > 0.5, cord_height, np.maximum(height, cord_height))
    return pattern, height


def scrolls(canvas: Canvas, step: float, size: float) -> np.ndarray:
    """A row of spirals that turn left and right by turns."""
    cell = np.floor(canvas.x / step).astype(int)
    side = np.where(cell % 2 == 0, 1, -1)
    dx, dy = repeat(canvas.x, step), (canvas.y - canvas.height / 2) * side
    radius, angle = np.hypot(dx, dy), np.arctan2(dy, dx)
    turns = repeat(radius - angle / (2 * np.pi) * size, size)
    spiral = line(turns, size * 0.24, 1.0) * (1 - smooth_step(radius, step * 0.5 - 1.5, step * 0.5))
    leaves = line(np.hypot(np.abs(dx) - step / 2, np.abs(dy) - canvas.height * 0.27) - 2.6, 1.4, 1.0)
    return np.clip(np.maximum(spiral, leaves) + line(radius, 2.0), 0, 1)


# An invented script, so that nobody reads a meaning into it. Strokes on a grid 2 wide and 4 high.
SIGNS = [
    [(1, 0, 1, 4), (0, 0.8, 2, 0.8), (1, 2.4, 2, 3.4)],
    [(0, 0, 0, 2.6), (0, 2.6, 2, 2.6), (2, 1.2, 2, 4)],
    [(0, 4, 1, 0), (1, 0, 2, 4), (1, 2.2, 1, 4)],
    [(0, 0, 2, 0), (2, 0, 0, 2), (0, 2, 0, 4), (1, 3, 2, 4)],
    [(0, 0, 0, 4), (0, 0, 2, 0), (1, 2, 2, 2), (2, 2, 2, 4)],
    [(0, 0, 0, 4), (0, 4, 2, 3), (2, 3, 2, 1.4)],
    [(0, 1.3, 2, 1.3), (0, 2.7, 2, 2.7), (1, 0, 1, 1.3), (1, 2.7, 1, 4)],
    [(0, 0, 1, 1.6), (2, 0, 1, 1.6), (1, 1.6, 0, 4)],
    [(0, 0, 2, 0), (1, 0, 1, 2), (0, 2, 2, 2), (0, 2, 0, 4), (2, 2, 2, 4)],
]


def stroke(x, y, x1, y1, x2, y2) -> np.ndarray:
    """Distance from a straight stroke."""
    length = (x2 - x1) ** 2 + (y2 - y1) ** 2
    t = np.clip(((x - x1) * (x2 - x1) + (y - y1) * (y2 - y1)) / length, 0, 1)
    return np.hypot(x - x1 - t * (x2 - x1), y - y1 - t * (y2 - y1))


def signs(x, y, positions: list[tuple[float, float]], size: float, random, half_width: float = 0.9) -> np.ndarray:
    """A row of made-up signs. `size` is a quarter of their height; each position is a centre."""
    pattern = np.zeros_like(x)
    previous = -1
    for centre_x, centre_y in positions:
        number = int(random.integers(len(SIGNS)))
        if number == previous:
            number = (number + 1) % len(SIGNS)
        previous = number
        for x1, y1, x2, y2 in SIGNS[number]:
            distance = stroke(
                x,
                y,
                centre_x + (x1 - 1) * size,
                centre_y + (y1 - 2) * size,
                centre_x + (x2 - 1) * size,
                centre_y + (y2 - 2) * size,
            )
            pattern = np.maximum(pattern, line(distance, half_width, 0.9))
    return pattern


def feathers(canvas: Canvas) -> np.ndarray:
    """Two spread wings that start in the middle. Returns the height."""
    from_middle = np.abs(canvas.x - canvas.width / 2)
    y = canvas.y / canvas.height
    reach = from_middle / (canvas.width / 2)
    height = np.zeros_like(y)
    for row, (top, step) in enumerate(((0.62, 13), (0.36, 11), (0.12, 9))):
        slanted = from_middle + (y - top) * 26
        across = repeat(slanted + row * 4, step)
        lower_edge = top + 0.34 - 0.07 * (across / step * 2) ** 2 - 0.12 * reach
        inside = (y > top - 0.05) & (y < lower_edge) & (from_middle > 14) & (reach < 0.97)
        feather = 1.0 + 1.2 * round_bar(across, step * 0.54) - 0.8 * line(across, 0.5) + 0.5 * row
        height = np.where(inside, feather, height)
    return height


# --- bars --------------------------------------------------------------------------------------


def polished_steel(canvas):
    base = bevelled(canvas, metal(canvas, "#8d9197", 0.7, 0.35, 0.95))
    base = block(canvas, base, 0.5, 21)
    return rivets(canvas, base, [(0.06, 0.5), (0.94, 0.5)])


def spotted_iron(canvas):
    base = bevelled(canvas, metal(canvas, "#6f737a", 0.6, 1.0, 0.6), 6)
    base = spots(canvas, base, "#6b3a22", 0.36)
    return block(canvas, block(canvas, base, 0.07, 6, 1.6), 0.93, 6, 1.6)


def rusted_copper(canvas):
    base = framed(canvas, metal(canvas, "#9a5a3c", 0.4, 0.9, 0.5), "#7d4730")
    base = block(canvas, base, 0.5, 24, 1.6)
    return spots(canvas, spots(canvas, base, "#5a2412", 0.5, 6), "#1f120c", 0.28, 3)


def verdigris(canvas):
    base = framed(canvas, metal(canvas, "#87643c", 0.4, 0.8, 0.5), "#7a5a35")
    base = block(canvas, base, 0.5, 20, 1.6)
    return spots(canvas, base, "#4f7f6c", 0.55, 7, 0.2)


def black_iron(canvas):
    """Straight from the forge, with hammer marks."""
    marks = canvas.flat()
    for _ in range(70):
        centre_x, centre_y = canvas.random.uniform(0, canvas.width), canvas.random.uniform(0, canvas.height)
        distance = np.hypot(canvas.x - centre_x, (canvas.y - centre_y) * 1.2)
        marks = np.minimum(marks, 1.6 * (np.clip(distance / canvas.random.uniform(6, 10), 0, 1) ** 2 - 1))
    base = metal(canvas, "#45464a", 0.3, 0.2, 0.55)
    return bevelled(canvas, Relief(base.colour, base.height + marks, 0.55), 5)


def dark_plate(canvas):
    base = metal(canvas, "#4d5254", 0.8, 0.5, 0.4)
    return bevelled(canvas, spots(canvas, base, "#2a2622", 0.35, 6, 0.3), 4)


def blued_iron(canvas):
    """Iron turned dark blue in the fire, with bare patches."""
    base = metal(canvas, "#323d4c", 0.5, 0.6, 0.8)
    base = bevelled(canvas, spots(canvas, base, "#737a80", 0.24, 7, 0.2))
    base = block(canvas, base, 0.5, 16)
    return block(canvas, block(canvas, base, 0.1, 4, 1.4), 0.9, 4, 1.4)


def brass(canvas):
    base = bevelled(canvas, metal(canvas, "#8a6c37", 0.6, 0.6, 0.75))
    for position in (0.12, 0.17, 0.83, 0.88):
        base = block(canvas, base, position, 2.4, 1.4)
    return spots(canvas, block(canvas, base, 0.5, 18), "#4b3515", 0.2, 5, 0.2)


def black_gold(canvas):
    """Blackened metal with golden scrolls."""
    pattern = scrolls(canvas, canvas.width / 8, 8)
    base = embossed(canvas, metal(canvas, "#b98d3a", 0.4, 0.3, 0.9), pattern, 2.2, "#1b1712")
    return framed(canvas, base, "#a87f34")


def beast_chrome(canvas):
    """Bright steel whose ends are cut into teeth, around a band of claws."""
    base = metal(canvas, "#9ea2a8", 0.4, 0.5, 1.0)
    from_middle = np.abs(canvas.x - canvas.width / 2)
    claw = repeat(from_middle + 0.55 * canvas.y, 16)
    half_width = 5.8 * np.clip(1 - canvas.y / canvas.height, 0, 1)
    pattern = smooth_step(half_width - np.abs(claw), -0.6, 0.9)
    pattern = pattern * smooth_step(from_middle, 24, 26)
    base = embossed(canvas, base, np.maximum(pattern, line(from_middle, 20)), 2.4, "#24262a")
    return framed(canvas, base, "#a8acb2", 6)


def engraved_wings(canvas):
    wings = feathers(canvas)
    base = metal(canvas, "#a5aaae", 0.8, 0.2, 0.9)
    pattern = smooth_step(wings, 0.2, 0.9)
    height = base.height + 1.3 * wings
    result = Relief(mix(base.colour * 0.62, base.colour, pattern), height, 0.8)
    from_middle = np.hypot((canvas.x - canvas.width / 2) * 1.1, canvas.y - canvas.height / 2)
    eye = line(from_middle, 13)
    height = result.height * (1 - eye) + eye * (
        2.5 + 1.6 * round_bar(from_middle, 14) - 1.2 * line(from_middle - 8, 1)
    )
    return framed(canvas, Relief(result.colour, height, 0.9), "#9ba0a5", 4)


def copper_scrollwork(canvas):
    pattern = scrolls(canvas, canvas.width / 7, 7)
    base = embossed(canvas, metal(canvas, "#a9775a", 0.3, 0.5, 0.6), pattern, 2.3, "#33201a")
    return framed(canvas, base, "#8a5b43")


def carved_copper(canvas):
    """Rows of slanted leaves between steel end caps."""
    from_middle = np.abs(canvas.x - canvas.width / 2)
    from_axis = np.abs(canvas.y - canvas.height / 2)
    leaf = repeat(from_middle + 0.9 * from_axis, 13)
    pattern = smooth_step(5 * (1 - 0.5 * from_axis / canvas.height) - np.abs(leaf), -0.5, 1.0)
    pattern = pattern * (1 - line(from_axis, 1.6, 1.2)) * smooth_step(from_middle, 13, 15)
    base = metal(canvas, "#94603f", 0.3, 0.5, 0.55)
    carved = embossed(canvas, base, np.maximum(pattern, line(from_middle, 9)), 2.2, "#2c1a10")
    cap = smooth_step(from_middle, canvas.width * 0.4, canvas.width * 0.4 + 1.5)
    steel = metal(canvas, "#7d8792", 0.5, 0.6, 0.8)
    edge = line(from_middle - canvas.width * 0.4, 1.4, 1.5)
    height = carved.height * (1 - cap) + (steel.height + 2.4) * cap - 1.5 * edge
    return Relief(mix(carved.colour, steel.colour, cap) * (1 - 0.5 * edge)[..., None], height, 0.65)


def knotted_silver(canvas):
    pattern, height = knotwork(canvas.y - canvas.height / 2, canvas.x, canvas.width / 5, 15, 3.6)
    base = metal(canvas, "#a3a7aa", 0.4, 0.3, 0.9)
    paint = mix(fill(canvas, "#26272a"), base.colour, pattern)
    return framed(canvas, Relief(paint, 2.2 * height + 0.3 * base.height, 0.3 + 0.6 * pattern), "#94989c")


def knotted_gold(canvas):
    pattern, height = knotwork(canvas.y - canvas.height / 2, canvas.x, canvas.width / 6, 14, 3.2)
    base = metal(canvas, "#bb9141", 0.4, 0.3, 0.9)
    paint = mix(fill(canvas, "#2c1d0e"), base.colour, pattern)
    return framed(canvas, Relief(paint, 2.2 * height + 0.3 * base.height, 0.3 + 0.6 * pattern), "#a67e36")


def inscribed_iron(canvas):
    base = bevelled(canvas, metal(canvas, "#63686f", 0.7, 0.5, 0.7), 9)
    places = [((i + 0.5) / 11 * canvas.width, canvas.height / 2) for i in range(11)]
    return engraved(canvas, base, signs(canvas.x, canvas.y, places, 6.2, canvas.random, 1.2), 2.2)


def horn(canvas, tone, dark):
    layers = canvas.noise(40, 2.0)
    rings = smooth_step(canvas.noise(1.6, 26), 0.6, 1.3)
    paint = mix(
        fill(canvas, tone) * (1 + 0.2 * canvas.noise(18, 8))[..., None], dark, np.clip(0.35 + 0.5 * layers, 0, 1)
    )
    paint = mix(paint, dark, 0.45 * rings)
    return Relief(paint, 0.7 * layers - 1.1 * rings, 0.45)


def light_horn(canvas):
    return horn(canvas, "#c2b496", "#6d5a41")


def dark_horn(canvas):
    return horn(canvas, "#5d5a63", "#1e1b20")


SURFACES = {
    "polished steel": polished_steel,
    "spotted iron": spotted_iron,
    "rusted copper": rusted_copper,
    "verdigris": verdigris,
    "black iron": black_iron,
    "dark plate": dark_plate,
    "blued iron": blued_iron,
    "brass": brass,
    "black gold": black_gold,
    "beast chrome": beast_chrome,
    "engraved wings": engraved_wings,
    "copper scrollwork": copper_scrollwork,
    "carved copper": carved_copper,
    "knotted silver": knotted_silver,
    "knotted gold": knotted_gold,
    "inscribed iron": inscribed_iron,
    "light horn": light_horn,
    "dark horn": dark_horn,
}
