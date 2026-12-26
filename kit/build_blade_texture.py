"""Draws the blade texture ROHSTAHL_BLADES.TGA from the original blade sheet of the games.

Only needed to change the texture itself. The original ITMELEEBLADES.TGA (512 x 512) belongs
to the games and is not part of this repository, so you have to pass your own copy.

Every surface gets a strip of its own over the full height of the new sheet. That gives about
10 pixels per cm on a long sword, close to the 9 of the grips. Carved panels are repeated
instead of stretched, and steel gets fine scratches and pits.

    blender --background --factory-startup --python kit/build_blade_texture.py -- <ITMELEEBLADES.TGA>
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True

from rohstahl import paths
from rohstahl.pictures import save_tga
from rohstahl.textures import BLADES_SHEET, ORIGINAL_BLADE_REGIONS

ORIGINAL_SIZE = 512
SIZE = 1024  # width and height of the new sheet
STRIP = 60  # width of one strip

# Rows of the original strip (0 = tip) that are repeated, and how often.
# Odd numbers, so that mirrored copies end where they should.
REPEATED_PANELS = {
    "blue ornament": (138, 246, 3),
    "blood-stained ornament": (138, 246, 3),
    "knotwork": (36, 248, 3),
    "gothic carving": (93, 246, 3),
    "rusty plate": (4, 122, 3),
    "steel plate": (4, 118, 5),
}
NOT_MIRRORED = "gothic carving"  # its pattern has a direction

RUST = {  # extra roughness, from 0 to 1
    "rusted wave": 1,
    "rusty inscription": 0.8,
    "blood-stained ornament": 0.5,
    "rusty plate": 1,
    "worn steel": 0.3,
}


def main():
    original = load_original(Path(sys.argv[sys.argv.index("--") + 1]))
    strips = [
        draw_strip(original, surface, np.random.default_rng(i + 1))
        for i, surface in enumerate(ORIGINAL_BLADE_REGIONS)
    ]
    sheet = lay_out(strips)

    file = paths.TEXTURES / f"{BLADES_SHEET}.TGA"
    save_tga((np.clip(sheet, 0, 1) * 255 + 0.5).astype(np.uint8), file)
    print(f"Done: {file}")


def lay_out(strips: list[np.ndarray]) -> np.ndarray:
    """All strips next to each other on a square sheet."""
    size, width = strips[0].shape[:2]
    sheet = np.zeros((size, size, 3), np.float32)
    for i, strip in enumerate(strips):
        sheet[:, i * width : (i + 1) * width] = strip
    used = len(strips) * width
    sheet[:, used:] = sheet[:, used - 1 : used]  # the rest repeats the last column
    return sheet


def load_original(file: Path) -> np.ndarray:
    import bpy  # only here, because build_upscaled_textures.py uses this file without Blender

    image = bpy.data.images.load(str(file.resolve()))
    image.colorspace_settings.name = "Non-Color"
    pixels = np.array(image.pixels[:], np.float32).reshape(ORIGINAL_SIZE, ORIGINAL_SIZE, 4)
    return pixels[::-1, :, :3]  # first row at the top, without transparency


def draw_strip(original: np.ndarray, surface: str, random: np.random.Generator) -> np.ndarray:
    strip = fit_width(fit_height(cut_out(original, surface), surface))
    stretched = surface not in REPEATED_PANELS
    strip = sharpen(blur(strip, 1.6 if stretched else 0.5, axis=0))

    wear = draw_wear(RUST.get(surface, 0), random)
    if stretched:
        wear = wear * 1.45  # stretched strips are smoother, so they need more
    return add_wear(strip, wear)


def cut_out(original: np.ndarray, surface: str) -> np.ndarray:
    left, top, right, bottom = ORIGINAL_BLADE_REGIONS[surface]
    # Leave out the border of the region, and one more row where two rows of strips meet.
    top = round(top) + (1 if top % 256 == 0 else 0)
    return original[top : round(bottom) - 1, round(left) + 1 : round(right) - 1]


def add_wear(strip: np.ndarray, wear: np.ndarray) -> np.ndarray:
    brightness = strip.mean(2)
    strength = np.clip(brightness * 2.2, 0.35, 1)  # less in dark places
    return strip * (1 + wear * strength)[:, :, None]


def fit_height(strip: np.ndarray, surface: str, size: int = SIZE) -> np.ndarray:
    """Makes the strip as high as the sheet (`size`). Panels repeat, shoulders and tips keep their place."""
    height = len(strip)
    rows = np.arange(size) + 0.5
    if surface not in REPEATED_PANELS:
        return sample_rows(strip, rows * height / size - 0.5)

    start, end, times = REPEATED_PANELS[surface]
    if surface == NOT_MIRRORED:
        start, end = find_best_seam(strip, start, end)
        panels = repeat_with_blended_seams(strip, start, end, times)
    else:
        panel = strip[start:end]
        panels = np.concatenate([panel if i % 2 == 0 else panel[::-1] for i in range(times)])
    longer = np.concatenate([strip[:start], panels, strip[end:]])

    y = rows * height / size
    in_panel = start + (y - start) * times
    after_panel = y + (times - 1) * (end - start)
    return sample_rows(longer, np.where(y < start, y, np.where(y < end, in_panel, after_panel)) - 0.5)


def find_best_seam(strip: np.ndarray, start: int, end: int) -> tuple[int, int]:
    """Looks near `start` and `end` for the two rows whose surroundings are most alike."""

    def difference(rows):
        a, b = rows
        return ((strip[a - 3 : a + 4] - strip[b - 3 : b + 4]) ** 2).mean()

    last = min(end + 7, len(strip) - 4)
    return min(((a, b) for a in range(start, start + 7) for b in range(end - 6, last)), key=difference)


def repeat_with_blended_seams(strip: np.ndarray, start: int, end: int, times: int) -> np.ndarray:
    length = end - start
    panels = np.concatenate([strip[start:end]] * times)
    for i in range(1, times):
        for offset in range(-3, 3):
            share = (offset + 3.5) / 6
            panels[i * length + offset] = (1 - share) * strip[end + offset] + share * strip[start + offset]
    return panels


def fit_width(strip: np.ndarray, new_width: int = STRIP) -> np.ndarray:
    width = strip.shape[1]
    if width <= new_width:
        columns = (np.arange(new_width) + 0.5) * width / new_width - 0.5
        return sample_rows(strip.transpose(1, 0, 2), columns).transpose(1, 0, 2)

    averaged = []
    for i in range(new_width):
        first, last = int(i * width / new_width), int((i + 1) * width / new_width)
        averaged.append(strip[:, first : max(last, first + 1)].mean(1))
    return np.stack(averaged, 1)


def sample_rows(strip: np.ndarray, positions: np.ndarray) -> np.ndarray:
    """Rows at positions between the existing ones, with smooth (cubic) transitions."""
    whole = np.floor(positions).astype(int)
    f = (positions - whole)[:, None, None]
    p, q, r, s = (strip[np.clip(whole + k, 0, len(strip) - 1)] for k in (-1, 0, 1, 2))
    return q + 0.5 * f * (r - p + f * (2 * p - 5 * q + 4 * r - s + f * (3 * (q - r) + s - p)))


def blur(values: np.ndarray, amount: float, axis: int) -> np.ndarray:
    """Gaussian blur in one direction."""
    if amount <= 0:
        return values
    radius = int(3 * amount) + 1
    kernel = np.exp(-0.5 * (np.arange(-radius, radius + 1) / amount) ** 2)
    kernel /= kernel.sum()
    border = [(radius, radius) if i == axis else (0, 0) for i in range(values.ndim)]
    padded = np.pad(values, border, mode="reflect" if values.shape[axis] > radius else "edge")
    return np.apply_along_axis(lambda line: np.convolve(line, kernel, "valid"), axis, padded)


def sharpen(strip: np.ndarray) -> np.ndarray:
    """Makes edges steeper. Values stay within those of their neighbours, so there are no halos."""
    height, width = strip.shape[:2]
    for _ in range(2):
        detail = strip - blur(blur(strip, 1.3, axis=0), 1.0, axis=1)
        padded = np.pad(strip, ((2, 2), (1, 1), (0, 0)), mode="edge")
        neighbours = np.stack([padded[y : y + height, x : x + width] for y in range(5) for x in range(3)])
        strip = np.clip(strip + 0.55 * detail, neighbours.min(0), neighbours.max(0))
    return strip


def draw_wear(rust: float, random: np.random.Generator) -> np.ndarray:
    """Brushed steel, scratches and pits, as a change in brightness (0 = none)."""

    def noise(length, width):
        grain = blur(blur(random.standard_normal((SIZE, STRIP)), length, axis=0), width, axis=1)
        return grain / grain.std()

    wear = 0.030 * noise(9, 0.35) + 0.026 * noise(1.6, 0.4) + 0.022 * noise(0, 0)
    wear = wear + rust * (0.035 * noise(2.2, 1.6) + 0.02 * noise(0.8, 0.7))
    for _ in range(46):
        add_scratch(wear, random)
    for _ in range(int(34 + 90 * rust)):
        add_pit(wear, random)
    return wear


def add_scratch(wear: np.ndarray, random: np.random.Generator):
    """A dark line with a lit rim."""
    top, left = random.uniform(0, SIZE), random.uniform(1, STRIP - 2)
    length, slope, depth = random.uniform(8, 42), random.normal(0, 0.35), random.uniform(0.05, 0.17)
    for t in np.linspace(0, 1, int(length * 1.5)):
        y, x = int(top + length * t), int(round(left + length * slope * t))
        fading = depth * min(1, 4 * t, 4 * (1 - t))  # softer at both ends
        if 0 <= y < SIZE and 0 <= x < STRIP - 1:
            wear[y, x] = min(wear[y, x], -fading)
            wear[y, x + 1] = max(wear[y, x + 1], fading * 0.7)


def add_pit(wear: np.ndarray, random: np.random.Generator):
    """A small dark hole with a lit lower edge."""
    y, x = random.integers(1, SIZE - 3), random.integers(1, STRIP - 3)
    depth, size = random.uniform(0.08, 0.26), random.integers(1, 3)
    wear[y : y + size, x : x + size] -= depth
    wear[y + size, x : x + size] += depth * 0.6


if __name__ == "__main__":
    main()
