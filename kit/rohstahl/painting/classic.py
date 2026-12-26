"""Takes our high-res textures back to the look of the games: fewer pixels, fewer colours, a little grain.

The high-res sheets have about 13 pixels per cm. The games have about 9 on grips and 1 to 4.5 on blades.
Classic sheets keep the detail of about 6 pixels per cm, on a sheet half as wide and half as high.
"""

import numpy as np
from PIL import Image

DETAIL = 7 / 16  # how much of the original detail is left
SIZE = 1 / 2  # width and height compared to the high-res sheet
SHARPNESS = 0.8
BLOCK = 4  # the games compress textures in blocks of 4 x 4 pixels
COLOUR_STEPS = np.array([31, 63, 31])  # red, green and blue have this many steps in the games


def make_classic(sheet: np.ndarray, boxes: list[tuple[int, int, int, int]]) -> np.ndarray:
    """Every box (left, top, width, height) is made smaller on its own, so that neighbours do not mix."""
    height, width = (round(length * SIZE) for length in sheet.shape[:2])
    classic = np.zeros((height, width, 3))
    for box in boxes:
        left, top, box_width, box_height = box
        surface = sheet[top : top + box_height, left : left + box_width]
        small = _compress(_sharpen(_reduce(surface)))
        x, y = round(left * SIZE), round(top * SIZE)
        classic[y : y + small.shape[0], x : x + small.shape[1]] = small
    return classic


def _reduce(surface: np.ndarray) -> np.ndarray:
    height, width = surface.shape[:2]
    picture = Image.fromarray((surface * 255 + 0.5).astype(np.uint8))
    picture = picture.resize((round(width * DETAIL), round(height * DETAIL)), Image.Resampling.BOX)
    picture = picture.resize((round(width * SIZE), round(height * SIZE)), Image.Resampling.BICUBIC)
    return np.asarray(picture, float) / 255


def _sharpen(surface: np.ndarray) -> np.ndarray:
    padded = np.pad(surface, ((1, 1), (1, 1), (0, 0)), mode="edge")
    soft = (padded[:-2] + 2 * padded[1:-1] + padded[2:]) / 4
    soft = (soft[:, :-2] + 2 * soft[:, 1:-1] + soft[:, 2:]) / 4
    return np.clip(surface + SHARPNESS * (surface - soft), 0, 1)


def _compress(surface: np.ndarray) -> np.ndarray:
    """Like the DXT1 format of the games: each block has only four colours, on a line between two of them."""
    height, width = surface.shape[:2]
    rows, columns = height // BLOCK, width // BLOCK
    blocks = surface.reshape(rows, BLOCK, columns, BLOCK, 3).swapaxes(1, 2).reshape(-1, BLOCK * BLOCK, 3)

    middle = blocks.mean(1, keepdims=True)
    offsets = blocks - middle
    spread = np.einsum("bpi,bpj->bij", offsets, offsets)
    direction = np.linalg.eigh(spread)[1][:, :, -1]  # the direction in which the colours differ most
    along = np.einsum("bpi,bi->bp", offsets, direction)

    first = _round_colour(middle[:, 0] + along.min(1)[:, None] * direction)
    last = _round_colour(middle[:, 0] + along.max(1)[:, None] * direction)
    colours = np.stack([first, (2 * first + last) / 3, (first + 2 * last) / 3, last], 1)

    distances = ((blocks[:, :, None] - colours[:, None]) ** 2).sum(-1)
    nearest = distances.argmin(-1)
    result = np.take_along_axis(colours, nearest[:, :, None], 1)
    return result.reshape(rows, columns, BLOCK, BLOCK, 3).swapaxes(1, 2).reshape(height, width, 3)


def _round_colour(colour: np.ndarray) -> np.ndarray:
    return np.round(np.clip(colour, 0, 1) * COLOUR_STEPS) / COLOUR_STEPS
