#!/usr/bin/env python3
"""Makes sharper versions of the textures that come from the games. Needs numpy, Pillow and your own copy of both.

    pip install numpy pillow
    python3 kit/build_upscaled_textures.py ITMELEEBLADES.TGA ITMELEEREST.TGA --output <folder>

writes the high-res version of our blade texture (2048 x 2048 pixels) to builder/textures/upscaled, and an
ITMELEEREST.TGA with 2048 x 2048 pixels to the folder. That one belongs to the games, so the folder must not be in this repository.
Take ITMELEEBLADES from Gothic 1, like the blade texture of the pack, and ITMELEEREST from Gothic II: it has
everything of the one from Gothic 1 and a little more.
"""

import argparse
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

sys.dont_write_bytecode = True

import build_blade_texture as blade_texture
from rohstahl import paths
from rohstahl.painting.grit import OVERSIZE, draw_with_grit, wear_down
from rohstahl.painting.upscale import upscale
from rohstahl.pictures import save_tga, save_webp
from rohstahl.textures import BLADES_SHEET, FITTING_REGIONS, FITTINGS_SHEET, ORIGINAL_BLADE_REGIONS


SIZE = 2 * blade_texture.SIZE  # width and height of the high-res blade sheet
STRIP = 2 * blade_texture.STRIP

# Rows at the tip and at the guard that show scraps of the neighbouring surface.
STRAY_ROWS = {"light ornament": (0, 3), "gold rings": (2, 0), "grey leaf": (2, 0), "steel plate": (1, 3)}

FITTINGS_SCALE = 4  # how much larger the sheet with grips, guards and pommels gets
METALS = (
    "beast chrome", "engraved wings", "black gold", "spotted iron", "rusted copper", "polished steel",
    "copper scrollwork", "carved copper", "dark plate", "gold disc", "black disc", "bronze disc", "silver disc",
)  # fmt: skip
WEAR_OF_OTHERS = 0.3  # cloth, leather, wood and horn have fewer pits and scratches than metal
DULLED = {"beast chrome": 0.62, "black gold": 0.7, "polished steel": 0.75}  # mirrors lose some of their contrast
BLURRED_BORDERS = {"dark plate": 5}  # pixels at the border that fade into the background


def main():
    parser = argparse.ArgumentParser(description="Makes sharper versions of the textures from the games.")
    parser.add_argument("blades", type=Path, help="ITMELEEBLADES.TGA from your own game")
    parser.add_argument("fittings", type=Path, help="ITMELEEREST.TGA from your own game")
    parser.add_argument("--output", type=Path, required=True, help="folder for the new ITMELEEREST.TGA")
    options = parser.parse_args()
    folder = options.output.resolve()
    if paths.REPOSITORY == folder or paths.REPOSITORY in folder.parents:
        parser.error("the new ITMELEEREST.TGA must not be in this repository, please choose another --output")

    blades, fittings = load(options.blades), load(options.fittings)
    with ProcessPoolExecutor(6) as pool:
        strips = [pool.submit(draw_strip, blades, i, name) for i, name in enumerate(ORIGINAL_BLADE_REGIONS)]
        surfaces = [pool.submit(draw_fitting, fittings, i, name) for i, name in enumerate(FITTING_REGIONS)]

        paths.BUILDER_UPSCALED_TEXTURES.mkdir(exist_ok=True)
        blade_sheet = blade_texture.lay_out([strip.result() for strip in strips])
        save(blade_sheet, paths.BUILDER_UPSCALED_TEXTURES / f"{BLADES_SHEET}.webp", save_webp)

        sheet = resize(fittings, FITTINGS_SCALE)
        for (left, top, _, _), picture in zip(FITTING_REGIONS.values(), surfaces, strict=True):
            left, top = FITTINGS_SCALE * round(left), FITTINGS_SCALE * round(top)
            picture = picture.result()
            sheet[top : top + picture.shape[0], left : left + picture.shape[1]] = picture
    folder.mkdir(parents=True, exist_ok=True)
    save(sheet, folder / f"{FITTINGS_SHEET}.TGA", save_tga)


def load(file: Path) -> np.ndarray:
    return np.asarray(Image.open(file).convert("RGB"), float) / 255


def save(sheet: np.ndarray, file: Path, write):
    write((np.clip(sheet, 0, 1) * 255 + 0.5).astype(np.uint8), file)
    print(f"Done: {file}")


def draw_strip(original: np.ndarray, number: int, surface: str) -> np.ndarray:
    """The same surface as on the normal blade sheet, with sharp strokes and rough steel."""
    coarse = blade_texture.cut_out(original.astype(np.float32), surface)
    coarse = without_stray_colours(without_stray_rows(coarse, *STRAY_ROWS.get(surface, (0, 0))))
    height, width = OVERSIZE * SIZE, OVERSIZE * STRIP
    enlarged = blade_texture.fit_height(coarse, surface, height)
    enlarged = np.clip(blade_texture.fit_width(enlarged, width), 0, 1)

    pixel_width = width / coarse.shape[1]
    if surface in blade_texture.REPEATED_PANELS:
        pixel_height = pixel_width
    else:
        pixel_height = height / len(coarse)  # these strips are stretched
    return draw_with_grit(enlarged, (pixel_height, pixel_width), np.random.default_rng(number + 70))


def without_stray_rows(strip: np.ndarray, at_tip: int, at_guard: int) -> np.ndarray:
    """The rows at both ends become copies of the next clean one."""
    rows = np.clip(np.arange(len(strip)), at_tip, len(strip) - 1 - at_guard)
    return strip[rows]


def without_stray_colours(strip: np.ndarray) -> np.ndarray:
    """A few pixels with a wrong hue come from the compression of the games. Their brightness stays."""
    brightness = strip.mean(2, keepdims=True)
    hue = strip - brightness
    padded = np.pad(hue, ((3, 3), (3, 3), (0, 0)), mode="edge")
    height, width = strip.shape[:2]
    neighbours = [padded[y : y + height, x : x + width] for y in range(7) for x in range(7)]
    usual = np.median(neighbours, axis=0)
    wrong = np.abs(hue - usual).max(2, keepdims=True) > 0.07
    return np.clip(brightness + np.where(wrong, usual, hue), 0, 1).astype(np.float32)


def draw_fitting(sheet: np.ndarray, number: int, surface: str) -> np.ndarray:
    """A wrapping, guard or pommel on its own, so that it does not take over detail from its neighbours."""
    left, top, right, bottom = (round(value) for value in FITTING_REGIONS[surface])
    coarse = without_blurred_border(sheet[top:bottom, left:right], BLURRED_BORDERS.get(surface, 0))
    contrast = DULLED.get(surface, 1)
    coarse = coarse.mean() + contrast * (coarse - coarse.mean())

    is_metal = surface in METALS
    enlarged = resize(upscale(coarse), OVERSIZE * FITTINGS_SCALE // 2)
    if is_metal:  # scratches run along the guard
        enlarged = enlarged.transpose(1, 0, 2)
    random = np.random.default_rng(number + 170)
    drawn = wear_down(enlarged, random, wear=1 if is_metal else WEAR_OF_OTHERS)
    return drawn.transpose(1, 0, 2) if is_metal else drawn


def without_blurred_border(picture: np.ndarray, border: int) -> np.ndarray:
    """The pixels at the border become copies of the next clean ones."""
    rows = np.clip(np.arange(picture.shape[0]), border, picture.shape[0] - 1 - border)
    columns = np.clip(np.arange(picture.shape[1]), border, picture.shape[1] - 1 - border)
    return picture[rows][:, columns]


def resize(picture: np.ndarray, factor: int) -> np.ndarray:
    size = (factor * picture.shape[1], factor * picture.shape[0])
    channels = [Image.fromarray(picture[:, :, i].astype(np.float32)) for i in range(3)]
    larger = [np.asarray(channel.resize(size, Image.Resampling.BICUBIC)) for channel in channels]
    return np.clip(np.stack(larger, -1), 0, 1)


if __name__ == "__main__":
    main()
