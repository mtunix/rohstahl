"""Checks the kit without Blender. Run from the main folder:  python3 -m unittest discover tests"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
sys.dont_write_bytecode = True

from rohstahl import paths
from rohstahl.forged_swords import load_all_swords
from rohstahl.item_scripts import GAMES, script_name, write_script
from rohstahl.mesh import Mesh
from rohstahl.parts import BLADES, GRIPS, GUARDS, POMMELS
from rohstahl.shapes.grip import GRIP_LENGTHS
from rohstahl.swords import load_swords

MOST_TRIANGLES = 250  # the original weapons have about 100

# Damage of original swords in Gothic 1 and the strength they need, from the weakest to the strongest.
GOTHIC1_ONE_HANDED = [(12, 6), (16, 8), (20, 10), (30, 12), (34, 14), (40, 17), (44, 18), (48, 21), (55, 26), (59, 29), (64, 32), (66, 35)]
GOTHIC1_TWO_HANDED = [(61, 30), (67, 36), (70, 42), (76, 50), (81, 58), (86, 64), (92, 70), (94, 72), (100, 78)]
# How much less strength than damage a sword needs in Gothic II: as much as for a trader's sword, a noble one or an ore blade.
GOTHIC2_ADVANTAGE = {"common": 0, "fine": 10, "master": 20}


class PartsTest(unittest.TestCase):
    def test_every_part_can_be_built_in_every_length(self):
        for length_name, length in GRIP_LENGTHS.items():
            for catalogue, argument in ((GUARDS, length), (GRIPS, length_name), (POMMELS, length)):
                for name, part in catalogue.items():
                    with self.subTest(part=name, length=length_name):
                        self.check(part, argument)

    def test_every_blade_can_be_built_and_resized(self):
        for name, blade in BLADES.items():
            with self.subTest(blade=name):
                self.check(blade)
                self.assertAlmostEqual(blade.resized(100).length, 100)

    def check(self, part, *arguments):
        mesh = Mesh()
        part.add_to(mesh, *arguments)
        self.assertTrue(mesh.triangles)
        for triangle in mesh.triangles:
            for position in triangle.texture_points:
                self.assertTrue(all(0 <= value <= 1 for value in position), "texture position outside the sheet")


class SwordsTest(unittest.TestCase):
    def setUp(self):
        self.swords = load_swords()

    def test_names_are_unique(self):
        for names in ([s.item_name for s in self.swords], [s.german_name for s in self.swords]):
            self.assertEqual(len(names), len(set(names)))
            self.assertTrue(all(names))

    def test_models_are_light_enough(self):
        for sword in self.swords:
            with self.subTest(sword=sword.name):
                self.assertLessEqual(len(sword.build().triangles), MOST_TRIANGLES)

    def test_pack_is_up_to_date(self):
        """If this fails, run kit/build_pack.py and kit/convert_pack.mjs."""
        self.swords = load_all_swords()
        self.assertEqual(
            {file.stem for file in paths.MESHES.glob("*.3DS")}, {sword.item_name for sword in self.swords}
        )
        for game in GAMES:
            for language in ("DE", "EN"):
                written = (paths.SCRIPTS / script_name(game, language)).read_text(encoding="cp1252")
                self.assertEqual(written, write_script(self.swords, game, language))


class StatsTest(unittest.TestCase):
    """The swords have a place among the original weapons, see "Choosing the stats" in kit/README.md."""

    def setUp(self):
        self.swords = [sword for sword in load_all_swords() if sword.tier != "scrap"]

    def test_gothic1_asks_for_as_much_strength_as_the_originals(self):
        for sword in self.swords:
            originals = GOTHIC1_TWO_HANDED if sword.is_two_handed else GOTHIC1_ONE_HANDED
            with self.subTest(sword=sword.name):
                self.assertLessEqual(sword.gothic1.damage, originals[-1][0])
                self.assertAlmostEqual(sword.gothic1.strength, between(originals, sword.gothic1.damage), delta=1)

    def test_gothic2_asks_for_as_much_strength_as_the_originals(self):
        for sword in self.swords:
            damage, strength = sword.gothic2.damage, sword.gothic2.strength
            with self.subTest(sword=sword.name):
                if sword.kind == "short sword":
                    self.assertAlmostEqual(strength, damage / 2, delta=2.5)
                else:
                    self.assertEqual(strength, damage - GOTHIC2_ADVANTAGE[sword.tier])

    def test_more_damage_costs_more(self):
        for game in ("gothic1", "gothic2"):
            for tier in ("common", "fine", "master"):
                for group in (("short sword",), ("one-hander", "long sword"), ("two-hander",)):
                    stats = [getattr(s, game) for s in self.swords if s.tier == tier and s.kind in group]
                    stats.sort(key=lambda s: s.damage)
                    self.assertEqual([s.value for s in stats], sorted(s.value for s in stats), (game, tier))


def between(points, x):
    """The value at x on the line through the points."""
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        if x1 <= x <= x2:
            return y1 + (y2 - y1) * (x - x1) / (x2 - x1)
    raise ValueError(f"{x} is outside")


if __name__ == "__main__":
    unittest.main()
