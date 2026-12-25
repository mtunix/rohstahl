"""Round faces for disc pommels, seen from the front."""

import numpy as np

from .brushes import Canvas, Relief, fill, line, mix, repeat, round_bar, smooth_step
from .metals import knotwork, metal, signs, spots


def polar(canvas: Canvas):
    """Distance from the middle (1 = edge of the picture) and angle."""
    dx = (canvas.x - canvas.width / 2) / (canvas.width / 2)
    dy = (canvas.y - canvas.height / 2) / (canvas.height / 2)
    return np.hypot(dx, dy), np.arctan2(dy, dx)


def turned(canvas: Canvas, tone: str, boss: float = 0.24, gloss: float = 0.85, field: str | None = None) -> Relief:
    """A disc turned on a lathe: rim, sunken field, ring and a round boss."""
    radius, angle = polar(canvas)
    base = metal(canvas, tone, 0.0, 0.3, gloss)
    height = 3.4 * smooth_step(radius, 0.72, 0.8) * (1 - 0.35 * smooth_step(radius, 0.9, 1.0))
    height = height + 2.2 * round_bar(radius - boss * 1.75, 0.07)
    height = height + 5.5 * round_bar(radius, boss)
    turning = 0.16 * np.sin(radius * 95) + 0.12 * canvas.noise(0.5)
    sunken = smooth_step(radius, boss * 1.9, boss * 2.0) * (1 - smooth_step(radius, 0.7, 0.76))
    paint = mix(base.colour, field or base.colour * 0.62, sunken)
    shimmer = 1 + 0.22 * np.cos(angle * 2 - 0.9) * (1 - 0.6 * (radius < boss))
    return Relief(paint * shimmer[..., None], base.height * 0.6 + height + turning, base.gloss)


def rays(canvas: Canvas, tone: str, count: int) -> Relief:
    """A sun with pointed rays around the boss."""
    radius, angle = polar(canvas)
    base = turned(canvas, tone, 0.2)
    from_ray = np.abs(repeat(angle, 2 * np.pi / count)) * radius
    half_width = 0.1 * np.clip((0.74 - radius) / 0.45, 0, 1)
    here = smooth_step(half_width - from_ray, -0.01, 0.02) * (radius > 0.26)
    bright = metal(canvas, tone, 0, 0.2).colour
    height = base.height + 2.4 * here * (1 - from_ray / 0.12)
    return Relief(mix(base.colour * 0.75, bright, here), height, 0.85)


def gem(canvas: Canvas, tone: str, setting: str) -> Relief:
    """A cut stone with six facets in a metal setting."""
    radius, angle = polar(canvas)
    sector = repeat(angle, np.pi / 3)
    flat_radius = radius * np.cos(sector)
    table = 0.34
    in_stone = 1 - smooth_step(flat_radius, 0.62, 0.65)
    facet = np.floor((angle + np.pi) / (np.pi / 6)).astype(int) % 12
    glow = np.array([1.5, 0.75, 1.1, 0.5, 0.8, 0.45, 0.6, 0.95, 0.7, 1.25, 0.9, 1.7])[facet]
    glow = np.where(flat_radius < table, 1.05 + 0.6 * smooth_step(canvas.noise(5), 0, 1), glow)
    edges = np.maximum(
        line(flat_radius - table, 0.018, 0.02), line(sector * radius, 0.012, 0.02) * (flat_radius > table)
    )
    stone = mix(fill(canvas, tone) * glow[..., None], "#f0dcf0", 0.4 * edges)
    metal_base = metal(canvas, setting, 0.2, 0.4)
    claws = line(np.abs(sector) * radius, 0.09, 0.03) * (flat_radius > 0.5)
    on_metal = np.maximum(1 - in_stone, claws)
    height = 2.5 * (1 - in_stone) + 3.2 * claws + 3.0 * in_stone * np.clip(1 - flat_radius, 0, 0.66)
    return Relief(mix(stone, metal_base.colour, on_metal), height, 0.9)


def gold_disc(canvas):
    return turned(canvas, "#b98d34", 0.27)


def black_disc(canvas):
    return turned(canvas, "#4a4c4f", 0.25, 0.7)


def bronze_disc(canvas):
    return turned(canvas, "#8a6048", 0.27, 0.6)


def silver_disc(canvas):
    return turned(canvas, "#9b9ea1", 0.22)


def rusted_disc(canvas):
    return spots(canvas, turned(canvas, "#77695f", 0.25, 0.5), "#6e3518", 0.6, 5)


def sun_disc(canvas):
    return rays(canvas, "#b88f40", 12)


def steel_star(canvas):
    return rays(canvas, "#8f949b", 8)


def inscribed_disc(canvas):
    radius, _ = polar(canvas)
    base = turned(canvas, "#6f747b", 0.2, 0.7)
    around = [2 * np.pi * i / 7 for i in range(7)]
    centre, distance = canvas.width / 2, canvas.width * 0.275
    places = [(centre + distance * np.sin(a), centre - distance * np.cos(a)) for a in around]
    pattern = signs(canvas.x, canvas.y, places, 3.2, canvas.random, 0.8)
    return Relief(mix(base.colour * 1.25, "#17130f", 0.85 * pattern), base.height - 1.6 * pattern, 0.6)


def knot_disc(canvas):
    radius, angle = polar(canvas)
    pattern, height = knotwork((radius - 0.5) * 40, angle, 2 * np.pi / 6, 6.2, 1.9)
    base = turned(canvas, "#9c9a90", 0.2, 0.7, "#26231f")
    ring = pattern * (radius < 0.74) * (radius > 0.26)
    bright = metal(canvas, "#a5a398", 0, 0.2).colour
    return Relief(mix(base.colour, bright, ring), base.height + 2.0 * height * ring, 0.7)


def quatrefoil_disc(canvas):
    """Four round leaves, inlaid in brass."""
    x = (canvas.x - canvas.width / 2) / (canvas.width / 2)
    y = (canvas.y - canvas.height / 2) / (canvas.height / 2)
    leaves = np.minimum(np.hypot(np.abs(x) - 0.3, y), np.hypot(x, np.abs(y) - 0.3))
    here = line(leaves, 0.26, 0.03)
    veins = line(leaves - 0.15, 0.025, 0.03)
    base = turned(canvas, "#62666c", 0.12, 0.7)
    inlay = metal(canvas, "#b08a42", 0.2, 0.3).colour
    height = base.height * (1 - 0.8 * here) + here * (2.0 - 1.2 * veins)
    return Relief(mix(base.colour, inlay * (1 - 0.4 * veins)[..., None], here), height, 0.8)


def violet_gem(canvas):
    return gem(canvas, "#7a3a86", "#b08a35")


def red_gem(canvas):
    return gem(canvas, "#8e1f22", "#8f9399")


def green_gem(canvas):
    return gem(canvas, "#2c7048", "#a07a3a")


def blue_gem(canvas):
    return gem(canvas, "#2f5c9c", "#8f9399")


SURFACES = {
    "gold disc": gold_disc,
    "black disc": black_disc,
    "bronze disc": bronze_disc,
    "silver disc": silver_disc,
    "rusted disc": rusted_disc,
    "sun disc": sun_disc,
    "steel star": steel_star,
    "inscribed disc": inscribed_disc,
    "knot disc": knot_disc,
    "quatrefoil disc": quatrefoil_disc,
    "violet gem": violet_gem,
    "red gem": red_gem,
    "green gem": green_gem,
    "blue gem": blue_gem,
}
