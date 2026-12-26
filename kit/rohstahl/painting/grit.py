"""Draws a coarse texture at a much higher resolution, as worn and rough as the metal it shows.

Enlarging a picture makes its strokes wide and soft. Here they get narrow edges again, but not smooth ones:
the outlines are ragged, the strokes have fibres along their direction, and the steel has pits, scratches and
dirt. Every stroke comes from the coarse texture. Nothing is added to a pattern, and colour and shading stay
as they were.
"""

import numpy as np

OVERSIZE = 2  # everything is drawn this much larger than the result

GRIT = 0.9  # 0 is clean, 1 is very rough
RAGGEDNESS = 0.3  # how far outlines are shifted, in pixels of the coarse texture
SHARPNESS = 0.7
RELIEF = 1.5  # light from one side on raised shapes
LEAST_CONTRAST = 0.02  # weaker differences are shades of plain steel, not strokes
HEADROOM = 0.03  # how much brighter or darker than its surroundings in the coarse texture a stroke may get
BRIGHTEST = 0.8  # lighter tones are held back, so that polished steel does not turn white

# Local contrast compared with the brightness.
CARVED_FROM, CARVED_FULLY = 0.10, 0.26

HARDNESS = 1.7  # of the edges of a stroke
SHARE_ON_PLAIN_STEEL = 0.12  # how much of the hard edges plain steel gets
SHARE_ON_CARVINGS = 0.85


def draw_with_grit(enlarged: np.ndarray, pixel: tuple[float, float], random: np.random.Generator) -> np.ndarray:
    """`enlarged` is OVERSIZE times as large as the result. `pixel` is the height and width that one
    pixel of the coarse texture has in it."""
    grain = Noise(enlarged.shape[:2], random)
    enlarged = enlarged.astype(np.float32)
    straight = _long_edges(enlarged.mean(2), pixel)
    picture = _make_outlines_ragged(enlarged, pixel, straight, grain)

    brightness = picture.mean(2)
    surroundings = _average_nearby(brightness, pixel)
    strokes, roughness = _sharpen_strokes(brightness, surroundings, pixel, straight, grain)
    worn = _add_wear(strokes, surroundings, roughness, 1, grain)

    change = np.clip(worn / (brightness + 0.02), 0, 2.6)
    result = _reduce(np.clip(picture * change[:, :, None], 0, 1))
    result = result + SHARPNESS * (result - blur_both(result, 0.8))
    return _hold_back_highlights(_keep_shading(result, _reduce(picture)))


def wear_down(enlarged: np.ndarray, random: np.random.Generator, wear: float = 1) -> np.ndarray:
    """Only pits, scratches and stains, for surfaces whose strokes are fine as they are. Without `wear` there are none."""
    grain = Noise(enlarged.shape[:2], random)
    enlarged = enlarged.astype(np.float32)
    brightness = enlarged.mean(2)
    roughness = 0.6 * grain(3, 1.2) + 0.5 * grain(0.7)
    worn = _add_wear(brightness, blur_both(brightness, 6), roughness, wear, grain)
    change = np.clip(worn / (brightness + 0.02), 0, 1.6)
    result = _reduce(np.clip(enlarged * change[:, :, None], 0, 1))
    result = result + SHARPNESS * (result - blur_both(result, 0.8))
    return _hold_back_highlights(_keep_shading(result, _reduce(enlarged)))


class Noise:
    """Random patterns of the size of the picture, with an average of 0 and a spread of 1."""

    def __init__(self, shape: tuple[int, int], random: np.random.Generator):
        self.shape = shape
        self.random = random

    def __call__(self, height: float, width: float | None = None) -> np.ndarray:
        """`height` and `width` say how large the spots are."""
        values = self.random.standard_normal(self.shape).astype(np.float32)
        values = blur_both(values, height, width)
        return values / values.std()


# --- strokes -----------------------------------------------------------------------------------


def _long_edges(brightness: np.ndarray, pixel: tuple[float, float]) -> np.ndarray:
    """1 on the edges of grooves, which run straight along the blade, 0 on ornaments."""
    width = pixel[1]
    slope = np.gradient(blur_both(brightness, 0.4 * width), axis=1)
    same_way = np.abs(blur(slope, 7 * width, axis=0))
    any_way = blur(np.abs(slope), 7 * width, axis=0) + 1e-4
    return np.clip((blur(same_way / any_way, 0.5 * width, axis=1) - 0.6) / 0.3, 0, 1)


def _make_outlines_ragged(picture, pixel: tuple[float, float], straight: np.ndarray, grain: Noise) -> np.ndarray:
    """Shifts the picture a little, differently everywhere. Long straight edges move less than carvings."""
    width = pixel[1]
    brightness = picture.mean(2)
    contrast = np.sqrt(_average_nearby((brightness - blur_both(brightness, width)) ** 2, pixel))
    freedom = (0.45 + 0.55 * np.clip((contrast - 0.05) / 0.1, 0, 1)) * (1 - 0.7 * straight)

    distance = RAGGEDNESS * GRIT * width
    across = 0.65 * grain(1.6 * width, 0.6 * width) + 0.35 * grain(0.5 * width, 0.25 * width)
    along = 0.6 * grain(0.55 * width) + 0.4 * grain(0.22 * width)
    rows, columns = _positions(brightness.shape)
    return _look_up(picture, rows + 1.3 * distance * along, columns + distance * freedom * across)


def _sharpen_strokes(brightness, surroundings, pixel, straight, grain) -> tuple[np.ndarray, np.ndarray]:
    """Returns the brightness with narrow, chipped edges, and the roughness that chipped them."""
    width = pixel[1]
    detail = brightness - surroundings
    contrast = np.sqrt(_average_nearby(detail**2, pixel)) + LEAST_CONTRAST
    carved = np.clip((contrast / (surroundings + 0.06) - CARVED_FROM) / (CARVED_FULLY - CARVED_FROM), 0, 1)

    direction = _direction_of_strokes(brightness, 0.55 * width)
    fibres = _smear_along(grain(0.9), direction, 1.1 * width, steps=8)
    fibres = fibres / fibres.std()
    chips = grain(0.30 * width, 0.20 * width)
    steel = 0.40 * grain(0.32 * width, 0.16 * width) + 0.50 * grain(0.9 * width, 0.13 * width) + 0.22 * grain(0.7)
    carving = 0.62 * fibres + 0.55 * chips + 0.30 * grain(0.7)
    roughness = steel * (1 - carved) + carving * carved

    # Smearing a stroke along its own direction gives it pointed ends.
    pointed = 1.25 * _smear_along(detail, direction, width, steps=5)
    detail = detail + carved * (pointed - detail)

    level = detail / contrast + GRIT * roughness * (0.42 + 0.10 * carved) * (1 - 0.6 * straight)
    hard = surroundings + 1.25 * contrast * np.tanh(HARDNESS * level) * (1 + 0.24 * carved * fibres)
    share = SHARE_ON_PLAIN_STEEL + (SHARE_ON_CARVINGS - SHARE_ON_PLAIN_STEEL) * carved
    strokes = brightness + (hard - brightness) * share
    darkest, brightest = _range_nearby(brightness, pixel)
    return np.clip(strokes, darkest - HEADROOM, brightest + HEADROOM), roughness


def _range_nearby(values: np.ndarray, pixel: tuple[float, float]) -> tuple[np.ndarray, np.ndarray]:
    """The lowest and the highest value within about one pixel of the coarse texture."""
    lowest = highest = values
    for axis, size in enumerate(pixel):
        steps = [round(share * size) for share in (-0.9, -0.45, 0.45, 0.9)]
        lowest = np.minimum.reduce([lowest] + [_shift(lowest, step, axis) for step in steps])
        highest = np.maximum.reduce([highest] + [_shift(highest, step, axis) for step in steps])
    return blur_both(lowest, 1.5), blur_both(highest, 1.5)


def _shift(values: np.ndarray, step: int, axis: int) -> np.ndarray:
    places = np.clip(np.arange(values.shape[axis]) + step, 0, values.shape[axis] - 1)
    return np.take(values, places, axis)


def _direction_of_strokes(brightness: np.ndarray, size: float) -> tuple[np.ndarray, np.ndarray]:
    """For every pixel the direction in which the brightness changes least, as steps in rows and columns."""
    down, right = np.gradient(blur_both(brightness, 0.35 * size))
    across = blur_both(right * right, size)
    along = blur_both(down * down, size)
    both = blur_both(right * down, size)
    angle = 0.5 * np.arctan2(2 * both, across - along) + np.pi / 2
    return np.sin(angle).astype(np.float32), np.cos(angle).astype(np.float32)


def _smear_along(values: np.ndarray, direction: tuple[np.ndarray, np.ndarray], length: float, steps: int) -> np.ndarray:
    """Averages the values along the strokes, up to `length` away on both sides."""
    down, right = direction
    last_row, last_column = values.shape[0] - 1, values.shape[1] - 1
    total = values.copy()
    total_weight = 1.0
    for side in (1, -1):
        rows, columns = _positions(values.shape)
        step_down, step_right = side * down, side * right
        for step in range(1, steps + 1):
            rows = rows + step_down * length / steps
            columns = columns + step_right * length / steps
            weight = np.exp(-2 * (step / steps) ** 2)
            total += weight * _look_up(values[:, :, None], rows, columns)[:, :, 0]
            total_weight += weight

            # Follow the stroke, and never turn back.
            nearest = (
                np.clip(rows + 0.5, 0, last_row).astype(int),
                np.clip(columns + 0.5, 0, last_column).astype(int),
            )
            turned = np.where(down[nearest] * step_down + right[nearest] * step_right < 0, -1, 1)
            step_down, step_right = down[nearest] * turned, right[nearest] * turned
    return total / total_weight


# --- wear --------------------------------------------------------------------------------------


def _add_wear(strokes, surroundings, roughness, wear, grain) -> np.ndarray:
    """Pits, scratches and dirt, and light from one side on all of it."""
    pits = wear * _draw_pits(grain)
    scratches = 0.075 * grain(16, 0.55) + 0.05 * grain(70, 0.7) + 0.055 * grain(0.6) + 0.05 * roughness
    strength = 0.6 + 0.4 * np.clip(grain(40, 12), -1, 1.5)  # some places are more worn than others
    dirt = np.clip(grain(28, 9) + 0.6 * grain(7, 4) - 0.5, 0, 1.6)

    height = 1.9 * (strokes - surroundings) + GRIT * (0.10 * wear * roughness * strength - 1.1 * pits)
    height = blur_both(height, 0.7)
    slope = np.gradient(height, axis=1) + 0.45 * np.gradient(height, axis=0)
    light = 1 + np.clip(RELIEF * slope, -0.4, 0.25)

    worn = np.clip(strokes, 0, 1.2) * light
    worn = worn * (1 + GRIT * wear * strength * scratches)
    worn = worn * (1 - 0.20 * GRIT * wear * dirt)
    return worn * (1 - 0.42 * pits)


def _draw_pits(grain: Noise) -> np.ndarray:
    """Large and small holes that lie close together in some places. 1 is the ground of a hole."""
    crowded = grain(60, 18)
    large = np.clip((grain(4.2, 2.6) + 0.5 * crowded - 2.5) * 1.6, 0, 1)
    small = np.clip((grain(2.0, 1.4) + 0.6 * crowded - 2.8) * 1.6, 0, 1)
    return np.clip(blur_both(large + 0.6 * small, 0.5), 0, 1)


def _keep_shading(result: np.ndarray, before: np.ndarray) -> np.ndarray:
    """Larger areas get the colour and brightness back that they had before."""
    change = (blur_both(before, 24, 12) + 0.02) / (blur_both(result, 24, 12) + 0.02)
    return np.clip(result * np.clip(change, 0.6, 1.6), 0, 1)


def _hold_back_highlights(picture: np.ndarray) -> np.ndarray:
    brightness = picture.max(2, keepdims=True)
    room = 1 - BRIGHTEST
    held = BRIGHTEST + 0.75 * room * np.tanh((brightness - BRIGHTEST) / room)
    return np.where(brightness > BRIGHTEST, picture * held / np.maximum(brightness, 0.01), picture)


# --- tools -------------------------------------------------------------------------------------


def _average_nearby(values: np.ndarray, pixel: tuple[float, float]) -> np.ndarray:
    height, width = pixel
    return blur_both(values, 0.9 * height, 1.5 * width)


def _positions(shape: tuple[int, int]) -> tuple[np.ndarray, np.ndarray]:
    rows, columns = np.mgrid[0 : shape[0], 0 : shape[1]].astype(np.float32)
    return rows, columns


def _look_up(picture: np.ndarray, rows: np.ndarray, columns: np.ndarray) -> np.ndarray:
    """Colours at positions between the pixels."""
    height, width = picture.shape[:2]
    rows = np.clip(rows, 0, height - 1.001)
    columns = np.clip(columns, 0, width - 1.001)
    top, left = rows.astype(int), columns.astype(int)
    down = (rows - top)[:, :, None]
    right = (columns - left)[:, :, None]
    upper = picture[top, left] * (1 - right) + picture[top, left + 1] * right
    lower = picture[top + 1, left] * (1 - right) + picture[top + 1, left + 1] * right
    return upper * (1 - down) + lower * down


def _reduce(picture: np.ndarray) -> np.ndarray:
    height, width = picture.shape[0] // OVERSIZE, picture.shape[1] // OVERSIZE
    return picture.reshape(height, OVERSIZE, width, OVERSIZE, 3).mean((1, 3))


def blur_both(values: np.ndarray, height: float, width: float | None = None) -> np.ndarray:
    """Gaussian blur along both directions. Without `width` it is the same in both."""
    return blur(blur(values, height, axis=0), height if width is None else width, axis=1)


def blur(values: np.ndarray, amount: float, axis: int) -> np.ndarray:
    """Gaussian blur in one direction."""
    radius = int(2.5 * amount) + 1
    kernel = np.exp(-0.5 * (np.arange(-radius, radius + 1) / amount) ** 2).astype(np.float32)
    kernel /= kernel.sum()
    border = [(radius, radius) if i == axis else (0, 0) for i in range(values.ndim)]
    padded = np.moveaxis(np.pad(values, border, mode="reflect"), axis, 0)
    length = values.shape[axis]
    total = sum(weight * padded[i : i + length] for i, weight in enumerate(kernel))
    return np.moveaxis(total, 0, axis)
