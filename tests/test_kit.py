"""Checks the kit without Blender. Run from the main folder:  python3 -m unittest discover tests"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
sys.dont_write_bytecode = True

from newblades import paths
from newblades.item_scripts import GAMES, script_name, write_script
from newblades.mesh import Mesh
from newblades.parts import BLADES, GRIPS, GUARDS, POMMELS
from newblades.shapes.grip import GRIP_LENGTHS
from newblades.swords import load_swords

MOST_TRIANGLES = 250  # the original weapons have about 100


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
        """If this fails, run kit/build_pack.py."""
        self.assertEqual(
            {file.stem for file in paths.MESHES.glob("*.3DS")}, {sword.item_name for sword in self.swords}
        )
        for game in GAMES:
            for language in ("DE", "EN"):
                written = (paths.SCRIPTS / script_name(game, language)).read_text(encoding="cp1252")
                self.assertEqual(written, write_script(self.swords, game, language))


if __name__ == "__main__":
    unittest.main()
