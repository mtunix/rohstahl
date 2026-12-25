# The kit

This folder builds the swords in [`pack`](../pack). Swords are put together from four parts: a blade, a guard, a grip and a pommel. Every part fits every other.

## Where things are

| File or folder | What it is |
|---|---|
| `swords.toml` | **The swords:** name, parts and stats. Start here. |
| `newblades/parts/` | **The parts:** lists of all blades, guards, grips and pommels with their sizes |
| `newblades/shapes/` | How each kind of part is turned into triangles |
| `newblades/textures.py` | Named surfaces such as "red lattice", and where they are on the texture sheets |
| `newblades/own_textures.py` | The same for our own sheets, which the builder uses |
| `newblades/painting/` | Paints our own surfaces from scratch |
| `newblades/builder_data.py` | Collects parts, surfaces and swords for the builder |
| `newblades/swords.py` | Reads `swords.toml` |
| `newblades/mesh.py` | A simple triangle mesh |
| `newblades/item_scripts.py` | Writes the item scripts for the games |
| `newblades/blender_scene.py` | Everything that talks to Blender |
| `templates/` | The README files of the download |
| `build_pack.py` | Builds models, item scripts and Blender files |
| `build_release.py` | Checks the pack and zips it |
| `build_blade_texture.py` | Draws the blade texture of the pack. Only needed to change the texture itself. |
| `build_builder.py` | Puts the [sword builder](../builder) together |
| `build_own_textures.py` | Paints the textures of the builder |

## What you need

- Python 3.11 or newer
- Blender with the add-on [KrxImpExp](https://gitlab.com/Patrix9999/krximpexp) switched on (last used with Blender 5.3)

## Adding a sword

1. Pick the parts from [the picture of all parts](../docs/parts.jpg).
2. Copy a block in `swords.toml` and change it:

   ```toml
   [[sword]]
   name = "Red Leaf"
   german_name = "Rotlaub"
   tier = "fine"
   kind = "two-hander"
   blade = "Hollow leaf"
   blade_length = 106
   guard = "Heavy iron cross"
   grip = "Red lattice"
   grip_length = "two-hand"
   pommel = "Silver disc"
   gothic1 = { damage = 80, strength = 54, value = 2500, range = 150 }
   gothic2 = { damage = 115, strength = 110, value = 1450, range = 115 }
   ```

3. Build the pack and run the tests, from the main folder of the repository:

   ```
   blender --background --python kit/build_pack.py
   python3 -m unittest discover tests
   python3 kit/build_builder.py
   ```

If a name is misspelt, the error message lists the possible ones.

## Adding a part

Add an entry to one of the lists in `newblades/parts`. This is a simple blade, 76 cm long:

```python
"Broad round-tipped blade": Blade(
    surface="worn steel",
    texture_along=whole_strip(76),
    stations=[
        # distance from the guard, half width, half thickness
        symmetric(0, 2.95, 0.72),
        symmetric(34, 2.85, 0.66),
        symmetric(62, 2.6, 0.52),
        symmetric(71, 1.85, 0.42, texture=0.4),
    ],
    tip=(76, 0),
),
```

A blade is a row of cross-sections, called stations, that ends in a tip. Sizes are in centimetres. The guard is at the origin, the blade points to -x and the grip to +x.

To keep the original look, stay below 250 triangles for a whole sword and use the surfaces listed in `newblades/textures.py`.

## Making a release

1. Look at every new or changed sword once in each game. The game then converts it to `_work/Data/Meshes/_compiled/<NAME>.MRM`. Copy these files to `pack/Compiled/Gothic1` and `pack/Compiled/Gothic2`.
2. Raise the number in `VERSION` and describe the changes in `CHANGELOG.md`.
3. Run `python3 kit/build_release.py`. It checks that nothing is missing and writes the zip to `dist`.

File names must not change after a release, because other mods rely on them.
