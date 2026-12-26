#!/usr/bin/env python3
"""Paints our own texture sheets for the builder. Needs numpy and Pillow.

    pip install numpy pillow
    python3 kit/build_own_textures.py

writes the high-res sheets to builder/textures. Takes about a minute.
Then run build_classic_textures.py.
"""

import sys

import numpy as np

sys.dont_write_bytecode = True

from rohstahl import paths
from rohstahl.own_textures import GROUPS, SHEET_SIZE
from rohstahl.painting import blades, discs, metals, wrappings
from rohstahl.painting.brushes import Canvas, light, weather
from rohstahl.pictures import save_webp

PAINTERS = {"wrapping": wrappings, "metal": metals, "disc": discs, "steel": blades}


def main():
    sheets = {}
    for kind, group in GROUPS.items():
        painters = PAINTERS[kind].SURFACES
        if set(painters) != set(group.names):
            sys.exit(f"own_textures.py and painting disagree about: {set(painters) ^ set(group.names)}")

        sheet = sheets.setdefault(group.sheet, np.zeros((SHEET_SIZE, SHEET_SIZE, 3)))
        for name in group.names:
            left, top = group.place(name)
            sheet[top : top + group.height, left : left + group.width] = paint(name, painters[name], group)

    paths.BUILDER_TEXTURES.mkdir(parents=True, exist_ok=True)
    for name, sheet in sheets.items():
        file = paths.BUILDER_TEXTURES / f"{name}.webp"
        save_webp((sheet * 255 + 0.5).astype(np.uint8), file)
        print(f"Done: {file} ({file.stat().st_size // 1024} KB)")


def paint(name: str, painter, group) -> np.ndarray:
    # The random numbers depend on the name, so a new surface does not change the others.
    canvas = Canvas(
        group.width, group.height, seed=sum(ord(letter) * 31**i for i, letter in enumerate(name)) % 2**32
    )
    return light(weather(canvas, painter(canvas)))


if __name__ == "__main__":
    main()
