#!/usr/bin/env python3
"""Writes our own textures into the pack, as .TGA. Needs numpy and Pillow.

    pip install numpy pillow
    python3 kit/build_pack_textures.py

takes the classic versions from builder/textures/classic: the sheet with the hooked hilts and one for each of the
newer swords. Run it after build_classic_textures.py. The blade texture is drawn by build_blade_texture.py.
"""

import sys

import numpy as np
from PIL import Image

sys.dont_write_bytecode = True

from rohstahl import paths
from rohstahl.forged_swords import load_forged_swords
from rohstahl.pictures import save_tga
from rohstahl.textures import HILTS_SHEET


def main():
    sheets = [HILTS_SHEET, *(sword.sheet for sword in load_forged_swords())]
    for sheet in sheets:
        picture = Image.open(paths.BUILDER_CLASSIC_TEXTURES / f"{sheet}.webp").convert("RGB")
        save_tga(np.asarray(picture), paths.TEXTURES / f"{sheet}.TGA")
    print(f"Done: {len(sheets)} textures in {paths.TEXTURES}")


if __name__ == "__main__":
    main()
