#!/usr/bin/env python3
"""Makes the classic versions of our own textures, which look like those of the games. Needs numpy and Pillow.

    pip install numpy pillow
    python3 kit/build_classic_textures.py

reads the high-res sheets in builder/textures and writes smaller ones with the same names to
builder/textures/classic. Run it whenever a high-res sheet has changed. The one with the hooked hilts also
goes into the pack, as .TGA.
"""

import json
import sys

import numpy as np
from PIL import Image

sys.dont_write_bytecode = True

from rohstahl import paths
from rohstahl.own_textures import GROUPS
from rohstahl.painting.classic import make_classic
from rohstahl.pictures import save_tga, save_webp
from rohstahl.textures import HILTS_SHEET


def main():
    boxes = surface_boxes()
    paths.BUILDER_CLASSIC_TEXTURES.mkdir(exist_ok=True)
    for file in sorted(paths.BUILDER_TEXTURES.glob("*.webp")):
        sheet = np.asarray(Image.open(file).convert("RGB"), float) / 255
        whole_sheet = (0, 0, sheet.shape[1], sheet.shape[0])
        classic = make_classic(sheet, boxes.get(file.stem, [whole_sheet]))

        target = paths.BUILDER_CLASSIC_TEXTURES / file.name
        pixels = (classic * 255 + 0.5).astype(np.uint8)
        save_webp(pixels, target)
        if file.stem == HILTS_SHEET:
            save_tga(pixels, paths.TEXTURES / f"{HILTS_SHEET}.TGA")
        print(f"Done: {target} ({target.stat().st_size // 1024} KB)")


def surface_boxes() -> dict[str, list[tuple[int, int, int, int]]]:
    """Left, top, width and height of all surfaces, by sheet. The sheets of single swords are not listed."""
    boxes = {}
    for group in GROUPS.values():
        for name in group.names:
            boxes.setdefault(group.sheet, []).append((*group.place(name), group.width, group.height))
    forged = json.loads(paths.BUILDER_FORGED.read_text(encoding="utf-8"))
    for surface in forged["surfaces"]:
        boxes.setdefault(surface["sheet"], []).append(tuple(surface["box"]))
    return boxes


if __name__ == "__main__":
    main()
