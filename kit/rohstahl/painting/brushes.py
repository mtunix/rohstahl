"""Basic tools for painting: coordinates, noise, simple shapes and light.

Positions and sizes are in pixels of the finished texture. Everything is painted `DETAIL` times
larger and then made smaller, so that lines come out smooth.
"""

from dataclasses import dataclass

import numpy as np

DETAIL = 3


@dataclass
class Relief:
    colour: np.ndarray  # height x width x 3, from 0 to 1
    height: np.ndarray  # height x width, in pixels
    gloss: np.ndarray | float = 0.1  # 0 = dull like wool, 1 = polished metal


class Canvas:
    """Coordinates and random numbers for one surface."""

    def __init__(self, width: int, height: int, seed: int):
        self.width, self.height = width, height
        self.random = np.random.default_rng(seed)
        self.wear_random = np.random.default_rng(seed + 1_000_003)
        steps_x = (np.arange(width * DETAIL) + 0.5) / DETAIL
        steps_y = (np.arange(height * DETAIL) + 0.5) / DETAIL
        self.x, self.y = np.meshgrid(steps_x, steps_y)

    def flat(self, value: float = 0.0) -> np.ndarray:
        return np.full(self.x.shape, value)

    def noise(self, size_x: float, size_y: float | None = None) -> np.ndarray:
        """Soft random spots of about this size. The average is 0, most values lie between -1 and 1."""
        return self._spots(self.random, size_x, size_y)

    def wear(self, size_x: float, size_y: float | None = None) -> np.ndarray:
        """Like `noise`, for marks of age. It has its own random numbers, so everything else keeps its place."""
        return self._spots(self.wear_random, size_x, size_y)

    def _spots(self, random: np.random.Generator, size_x: float, size_y: float | None) -> np.ndarray:
        spots = blur(random.standard_normal(self.x.shape), size_x, size_y or size_x)
        return spots / (2 * spots.std())


def blur(values: np.ndarray, size_x: float, size_y: float | None = None) -> np.ndarray:
    """Gaussian blur. The picture repeats at its borders."""
    size_y = size_x if size_y is None else size_y
    rows = np.fft.fftfreq(values.shape[0])[:, None] * size_y * DETAIL
    columns = np.fft.rfftfreq(values.shape[1])[None, :] * size_x * DETAIL
    weaker = np.exp(-2 * np.pi**2 * (rows**2 + columns**2))
    return np.fft.irfft2(np.fft.rfft2(values) * weaker, values.shape)


def smooth_step(values, start: float, end: float) -> np.ndarray:
    """0 below `start`, 1 above `end`, with a soft change in between."""
    t = np.clip((values - start) / (end - start), 0, 1)
    return t * t * (3 - 2 * t)


def line(distance, half_width: float, softness: float = 0.6) -> np.ndarray:
    """1 on the line, 0 away from it. `distance` is the distance from its middle."""
    return 1 - smooth_step(np.abs(distance), half_width - softness / 2, half_width + softness / 2)


def round_bar(distance, half_width: float) -> np.ndarray:
    """Cross-section of a round cord: 1 in the middle, 0 at both sides."""
    return np.sqrt(np.clip(1 - (distance / half_width) ** 2, 0, 1))


def repeat(values, step: float) -> np.ndarray:
    """Distance from the middle of the nearest repetition, from -step/2 to step/2."""
    return (values % step) - step / 2


def colour(hex_code: str) -> np.ndarray:
    return np.array([int(hex_code[i : i + 2], 16) / 255 for i in (1, 3, 5)])


def fill(canvas: Canvas, hex_code: str) -> np.ndarray:
    return np.ones((*canvas.x.shape, 3)) * colour(hex_code)


def mix(below, above, share) -> np.ndarray:
    """Puts `above` over `below`. `share` is 0 to 1; colours may be hex codes."""
    below = colour(below) if isinstance(below, str) else below
    above = colour(above) if isinstance(above, str) else above
    share = np.asarray(share)
    if np.ndim(below) and np.shape(below)[-1] == 3 or np.ndim(above) and np.shape(above)[-1] == 3:
        share = share[..., None]
    return below * (1 - share) + above * share


def light(relief: Relief, strength: float = 1.0) -> np.ndarray:
    """Lights a relief from the upper left and returns the finished picture in its final size."""
    height = relief.height
    slope_y, slope_x = np.gradient(np.pad(height, 1, mode="edge"), 1 / DETAIL)
    slope_x, slope_y = slope_x[1:-1, 1:-1] * strength, slope_y[1:-1, 1:-1] * strength
    length = np.sqrt(slope_x**2 + slope_y**2 + 1)

    towards_light = (0.42 * slope_x + 0.62 * slope_y + 0.66) / length
    brightness = 0.32 + 1.03 * np.clip(towards_light, 0, None)
    shine = np.clip(towards_light, 0, 1) ** 14 - 0.66**14

    # Grooves are darker and raised parts lighter than their surroundings.
    grooves = height - blur(np.pad(height, 24, mode="edge"), 2.2)[24:-24, 24:-24]
    depth = np.clip(1 + 0.42 * strength * grooves, 0.25, 1.45)

    gloss = np.asarray(relief.gloss) * np.ones_like(height)
    picture = relief.colour * (brightness * depth)[..., None]
    picture = picture + (0.55 * gloss * shine * np.clip(depth, 0, 1.2))[..., None] * (0.55 + 0.45 * relief.colour)
    return smaller(np.clip(picture, 0, 1))


def weather(canvas: Canvas, relief: Relief, dirt: float = 0.5, faded: float = 0.22) -> Relief:
    """Makes a surface look used: faded colours, and dirt that collects in low places."""
    grey = relief.colour.mean(-1, keepdims=True)
    paint = relief.colour * (1 - faded) + grey * faded
    low = np.clip(0.5 - 0.35 * (relief.height - blur(relief.height, 5)), 0, 1)
    stains = smooth_step(canvas.noise(9, 13) + 0.5 * canvas.noise(2.5) + 0.9 * low, 0.2, 1.7)
    paint = mix(paint, paint * colour("#6b5a48"), dirt * stains)
    paint = paint * (0.93 + 0.09 * canvas.noise(0.5))[..., None]
    return Relief(
        paint, relief.height + 0.12 * canvas.noise(0.5), np.asarray(relief.gloss) * (1 - 0.6 * dirt * stains)
    )


def smaller(picture: np.ndarray) -> np.ndarray:
    """From painting size to final size, by averaging."""
    height, width = picture.shape[0] // DETAIL, picture.shape[1] // DETAIL
    return picture.reshape(height, DETAIL, width, DETAIL, -1).mean((1, 3))
