"""Makes a texture of the games twice as large, with sharp detail that is taken from the texture itself.

Enlarging a picture makes it blurry. For every small patch of the blurry picture the code looks for patches of the
original that look the same when blurred, and add the fine detail that those have. So weaves, rivets and
scratches get sharper, but nothing appears that the texture does not already contain.
"""

import numpy as np
from PIL import Image

PATCH = 5  # width and height of a patch in pixels
MATCHES = 6  # how many similar patches are mixed
MOST_CANDIDATES = 4000  # a random choice of patches is enough, and much faster than all
AT_ONCE = 1024  # patches compared in one step, to save memory

DETAIL_STRENGTH = 1.2
NOISE = 0.05  # differences up to about this size count as noise of the texture compression
BLUR = 0.85  # about what enlarging to twice the size does


def upscale(picture: np.ndarray) -> np.ndarray:
    """`picture` has the shape (height, width, 3) with values from 0 to 1."""
    height, width = picture.shape[:2]
    clean = 0.6 * _without_noise(picture) + 0.4 * picture
    soft = _blur(clean)
    enlarged = np.clip(_resize(clean, 2 * height, 2 * width), 0, 1)

    result = enlarged + DETAIL_STRENGTH * _find_detail(enlarged, soft, clean - soft)
    for _ in range(3):  # made smaller again, the result must look like the original
        smaller = result.reshape(height, 2, width, 2, 3).mean((1, 3))
        result = result + _resize(clean - smaller, 2 * height, 2 * width)
    return np.clip(result, 0, 1)


def _without_noise(picture: np.ndarray) -> np.ndarray:
    """Every pixel becomes the average of the pixels with similar surroundings."""
    border = PATCH // 2
    padded = np.pad(picture, ((border, border), (border, border), (0, 0)), mode="reflect")
    patches = _patches(padded)
    pixels = picture.reshape(-1, 3)
    chosen = _choose(len(patches), seed=1)
    result = np.empty_like(pixels)
    for start in range(0, len(patches), AT_ONCE):
        part = slice(start, start + AT_ONCE)
        distances = _distances(patches[part], patches[chosen]) / patches.shape[1]
        weights = np.exp(-distances / NOISE**2)
        total = weights.sum(1, keepdims=True) + 1  # the pixel itself always counts
        result[part] = (weights @ pixels[chosen] + pixels[part]) / total
    return result.reshape(picture.shape)


def _find_detail(enlarged: np.ndarray, soft: np.ndarray, detail: np.ndarray) -> np.ndarray:
    candidates = _patches(soft)
    chosen = _choose(len(candidates), seed=2)
    candidates = _less_brightness(candidates[chosen])
    details = _patches(detail)[chosen]

    padded = np.pad(enlarged, ((PATCH, PATCH), (PATCH, PATCH), (0, 0)), mode="reflect")
    rows = len(range(0, padded.shape[0] - PATCH + 1, 2))
    columns = len(range(0, padded.shape[1] - PATCH + 1, 2))
    wanted = _less_brightness(_patches(padded, step=2))

    found = np.empty((len(wanted), details.shape[1]))
    for start in range(0, len(wanted), AT_ONCE):
        part = slice(start, start + AT_ONCE)
        distances = _distances(wanted[part], candidates)
        nearest = np.argpartition(distances, MATCHES, 1)[:, :MATCHES]
        distances = np.take_along_axis(distances, nearest, 1)
        best = distances.min(1, keepdims=True)
        weights = np.exp(-(distances - best) / (best / 2 + 1e-3))
        weights /= weights.sum(1, keepdims=True)
        found[part] = (details[nearest] * weights[:, :, None]).sum(1)

    mixed = _lay_out(found.reshape(rows, columns, 3, PATCH, PATCH), padded.shape)
    return mixed[PATCH:-PATCH, PATCH:-PATCH]


def _lay_out(patches: np.ndarray, shape: tuple[int, int, int]) -> np.ndarray:
    """Lays the patches next to each other, two pixels apart. Where they overlap, their middle counts most."""
    rows, columns = patches.shape[:2]
    total, weight = np.zeros(shape), np.zeros((*shape[:2], 1))
    importance = np.exp(-0.5 * (np.arange(PATCH) - PATCH // 2) ** 2)
    for y in range(PATCH):
        for x in range(PATCH):
            places = slice(y, y + 2 * rows, 2), slice(x, x + 2 * columns, 2)
            total[places] += patches[:, :, :, y, x] * importance[y] * importance[x]
            weight[places] += importance[y] * importance[x]
    return total / np.maximum(weight, 1e-9)


def _patches(picture: np.ndarray, step: int = 1) -> np.ndarray:
    """All patches of a picture, one per row: first all red values, then green, then blue."""
    windows = np.lib.stride_tricks.sliding_window_view(picture, (PATCH, PATCH), (0, 1))[::step, ::step]
    return windows.reshape(-1, 3 * PATCH * PATCH).astype(np.float32)


def _choose(count: int, seed: int) -> np.ndarray:
    if count <= MOST_CANDIDATES:
        return np.arange(count)
    return np.random.default_rng(seed).choice(count, MOST_CANDIDATES, replace=False)


def _less_brightness(patches: np.ndarray) -> np.ndarray:
    """The pattern should matter more than how bright a patch is."""
    return patches - 0.7 * patches.mean(1, keepdims=True)


def _distances(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    squares = (a**2).sum(1)[:, None] + (b**2).sum(1)[None] - 2 * a @ b.T
    return np.maximum(squares, 0)


def _resize(picture: np.ndarray, height: int, width: int) -> np.ndarray:
    channels = [Image.fromarray(picture[:, :, i].astype(np.float32)) for i in range(3)]
    return np.stack([np.asarray(c.resize((width, height), Image.Resampling.BICUBIC), float) for c in channels], -1)


def _blur(picture: np.ndarray) -> np.ndarray:
    radius = int(3 * BLUR) + 1
    kernel = np.exp(-0.5 * (np.arange(-radius, radius + 1) / BLUR) ** 2)
    kernel /= kernel.sum()
    for axis in (0, 1):
        border = [(radius, radius) if i == axis else (0, 0) for i in range(3)]
        padded = np.pad(picture, border, mode="reflect")
        picture = np.apply_along_axis(np.convolve, axis, padded, kernel, "valid")
    return picture
