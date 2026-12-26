#!/usr/bin/env python3
"""Prints the swords whose .3DS files convert_pack.mjs writes, as triangles. That script calls this one."""

import json
import sys

sys.dont_write_bytecode = True

from rohstahl.forged_swords import load_all_swords, written_by_the_converter

models = {}
for sword in load_all_swords():
    if written_by_the_converter(sword):
        models[sword.item_name] = [
            {"sheet": triangle.sheet, "points": triangle.points, "texture": triangle.texture_points}
            for triangle in sword.build().triangles
        ]
print(json.dumps(models))
