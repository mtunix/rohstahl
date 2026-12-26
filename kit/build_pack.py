"""Builds the models, the item scripts and the Blender files in `pack`.

Run it with Blender. The add-on KrxImpExp must be switched on, it writes the .3DS files.

    blender --background --python kit/build_pack.py

Without the add-on, `-- --keep-models` at the end leaves the .3DS files as they are and builds the rest.
The .3DS files of the newer swords and of those with a painted blade come from convert_pack.mjs.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True

from rohstahl import blender_scene as scene
from rohstahl import paths
from rohstahl.forged_swords import load_all_swords, written_by_the_converter
from rohstahl.item_scripts import GAMES, script_name, write_script
from rohstahl.mesh import Mesh
from rohstahl.parts import BLADES, GRIPS, GUARDS, POMMELS
from rohstahl.shapes.grip import GRIP_LENGTHS
from rohstahl.shapes.guard import KnuckleBowGuard
from rohstahl.swords import TIERS, Sword


def main():
    swords = load_all_swords()
    write_item_scripts(swords)
    build_swords_file(swords, keep_models="--keep-models" in sys.argv)
    build_parts_file()
    print(f"Done: {len(swords)} swords in {paths.PACK}")


def write_item_scripts(swords: list[Sword]):
    paths.SCRIPTS.mkdir(parents=True, exist_ok=True)
    for game in GAMES:
        for language in ("DE", "EN"):
            file = paths.SCRIPTS / script_name(game, language)
            # The games read Windows-1252 with Windows line endings.
            file.write_text(write_script(swords, game, language), encoding="cp1252", newline="\r\n")


def build_swords_file(swords: list[Sword], keep_models: bool):
    """Swords.blend: all swords, with one column for each tier. Also exports the models."""
    paths.MESHES.mkdir(parents=True, exist_ok=True)
    not_from_here = {sword.item_name for sword in swords if written_by_the_converter(sword)}
    if not keep_models:
        for old_file in paths.MESHES.glob("*.3DS"):
            if old_file.stem not in not_from_here:
                old_file.unlink()

    scene.clear()
    for column, tier in enumerate(TIERS):
        x = 2.5 * column
        collection = scene.add_collection(tier.capitalize())
        scene.add_label(tier.capitalize(), x - 1.2, 0.35, size=0.15)
        for row, sword in enumerate(sword for sword in swords if sword.tier == tier):
            y = -0.4 * row
            mesh = sword.build()
            sword_object = scene.add_object(sword.item_name, mesh, collection)
            if not keep_models and sword.item_name not in not_from_here:
                scene.export_3ds(sword_object, paths.MESHES / f"{sword.item_name}.3DS")
            sword_object.location = (x, y, 0)
            scene.add_label(sword.name, x + 0.4, y + 0.04, size=0.08)
            scene.add_label(f"{sword.german_name}, {mesh.length:.0f} cm", x + 0.4, y - 0.05, size=0.06)
    save("Swords")


def build_parts_file():
    """Parts.blend: every part on its own. At location 0, 0, 0 all parts fit together."""
    scene.clear()
    add_blades(x=0)
    add_guards(x=2.8)
    add_grips(x=5.4)
    add_pommels(x=7.2)
    save("Parts")


def add_blades(x: float):
    rows_per_column = 15
    collection = scene.add_collection("Blades")
    scene.add_label("Blades", x - 1.2, 0.3, size=0.15)
    for number, (name, blade) in enumerate(BLADES.items()):
        column, row = divmod(number, rows_per_column)
        mesh = Mesh()
        blade.add_to(mesh)
        position = (x + 2 * column, -0.26 * row, 0)
        scene.add_object(f"Blade: {name}", mesh, collection).location = position
        scene.add_label(name, position[0] + 0.04, position[1])


def add_guards(x: float):
    rows_per_column = 13
    collection = scene.add_collection("Guards")
    scene.add_label("Guards", x, 0.3, size=0.15)

    # A knuckle bow reaches to the pommel, so it comes in all three lengths.
    variants = []
    for name, guard in GUARDS.items():
        if isinstance(guard, KnuckleBowGuard):
            for length_name, length in GRIP_LENGTHS.items():
                variants.append((f"{name} ({length_name})", guard, length))
        else:
            variants.append((name, guard, GRIP_LENGTHS["one-hand"]))

    for number, (name, guard, length) in enumerate(variants):
        column, row = divmod(number, rows_per_column)
        mesh = Mesh()
        guard.add_to(mesh, length)
        position = (x + 0.1 + 1.2 * column, -0.31 * row, 0)
        scene.add_object(f"Guard: {name}", mesh, collection).location = position
        scene.add_label(name, position[0] + 0.32, position[1])


def add_grips(x: float):
    collection = scene.add_collection("Grips")
    scene.add_label("Grips", x, 0.3, size=0.15)
    for column, length_name in enumerate(GRIP_LENGTHS):
        sub_collection = scene.add_collection(f"Grips {length_name}", collection)
        column_x = x + 0.3 * column
        scene.add_label(length_name, column_x, 0.12, size=0.035)
        for row, (name, grip) in enumerate(GRIPS.items()):
            mesh = Mesh()
            grip.add_to(mesh, length_name)
            position = (column_x, -0.17 * row, 0)
            scene.add_object(f"Grip: {name} ({length_name})", mesh, sub_collection).location = position
    for row, name in enumerate(GRIPS):
        scene.add_label(name, x + 0.92, -0.17 * row)


def add_pommels(x: float):
    collection = scene.add_collection("Pommels")
    scene.add_label("Pommels", x, 0.3, size=0.15)
    for column, (length_name, length) in enumerate(GRIP_LENGTHS.items()):
        sub_collection = scene.add_collection(f"Pommels {length_name}", collection)
        column_x = x + 0.3 * column
        scene.add_label(length_name, column_x, 0.12, size=0.035)
        for row, (name, pommel) in enumerate(POMMELS.items()):
            mesh = Mesh()
            pommel.add_to(mesh, length)
            # The pommel is modelled at the end of its grip, so move it back by that length.
            position = (column_x - length * scene.CM, -0.19 * row, 0)
            scene.add_object(f"Pommel: {name} ({length_name})", mesh, sub_collection).location = position
    for row, name in enumerate(POMMELS):
        scene.add_label(name, x + 0.8, -0.19 * row)


def save(name: str):
    paths.BLENDER_FILES.mkdir(parents=True, exist_ok=True)
    scene.save(paths.BLENDER_FILES / f"{name}.blend")


if __name__ == "__main__":
    main()
