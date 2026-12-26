# The kit

This folder builds the swords in [`pack`](../pack). Swords are put together from four parts: a blade, a guard, a grip and a pommel. Every part fits every other.

## Where things are

| File or folder | What it is |
|---|---|
| `swords.toml` | **The swords:** name, parts and stats. Start here. |
| `rohstahl/parts/` | **The parts:** lists of all blades, guards, grips and pommels with their sizes |
| `rohstahl/shapes/` | How each kind of part is turned into triangles |
| `rohstahl/textures.py` | Named surfaces such as "red lattice", and where they are on the texture sheets |
| `rohstahl/own_textures.py` | The same for my own sheets, which the builder uses |
| `rohstahl/painting/` | Paints my own surfaces from scratch |
| `rohstahl/pictures.py` | Reads and writes `.TGA`, `.PNG` and `.WebP` for the pack and the builder |
| `rohstahl/builder_data.py` | Collects parts, surfaces and swords for the builder |
| `rohstahl/swords.py` | Reads `swords.toml` |
| `rohstahl/forged_swords.py` | Reads the 17 newer swords from `builder/forged/parts.json`. They are finished shapes with a texture each. Wolf Fang has a hilt made of parts of the others. |
| `rohstahl/mesh.py` | A simple triangle mesh |
| `rohstahl/item_scripts.py` | Writes the item scripts for the games |
| `rohstahl/blender_scene.py` | Everything that talks to Blender |
| `templates/` | The README files of the download |
| `build_pack.py` | Builds models, item scripts and Blender files |
| `build_pack_textures.py` | Writes the textures of the hooked hilts, the newer swords and the painted blades into the pack |
| `convert_pack.mjs` | Writes the models of the newer swords and of Gate Iron, whose blade is painted, too. Then it converts everything for both games, so that the games do not have to do it (`pack/Compiled`). Run it after `build_pack.py` and `build_builder.py` |
| `read_model.mjs` | Reads a `.3DS` file, for `convert_pack.mjs` and the tests |
| `build_release.py` | Checks the pack and zips it |
| `build_blade_texture.py` | Draws the blade texture of the pack. Only needed to change the texture itself. |
| `build_builder.py` | Puts the [sword builder](../builder) together |
| `build_homepage.mjs`, `measure.mjs` | Puts the [homepage](../homepage) together and measures the swords for it |
| `export_models.mjs`, `build_pictures.py` | Makes the pictures of the homepage |
| `build_own_textures.py` | Paints the high-res textures of the builder |
| `build_upscaled_textures.py` | Makes sharper versions of the textures from the games. Needs your own copy of them. |
| `build_classic_textures.py` | Makes the classic versions of them, which look like the textures of the games |

## What you need

- Python 3.11 or newer
- Blender with the add-on [KrxImpExp](https://gitlab.com/Patrix9999/krximpexp) switched on (last used with Blender 5.3). Without the add-on, `build_pack.py -- --keep-models` builds everything but the `.3DS` files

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
   gothic1 = { damage = 78, strength = 53, value = 2420, range = 150 }
   gothic2 = { damage = 110, strength = 100, value = 1250, range = 115 }
   ```

3. Build the pack and run the tests, from the main folder of the repository:

   ```
   blender --background --python kit/build_pack.py
   python3 kit/build_builder.py
   node kit/convert_pack.mjs
   python3 -m unittest discover tests
   ```

   Then add the new names to `builder/source/german_names.js` and, for a new part, to `builder/styles.toml`. The tests tell you what is missing. The [homepage](../homepage/README.md) needs new pictures, too.

If a name is misspelt, the error message lists the possible ones.

## Choosing the stats

Every sword has a place among the original weapons, so that it neither beats them nor lies around unused. The tests check these rules:

- **Gothic 1:** a sword needs as much strength, and costs as much, as an original one with the same damage. The best ordinary one-hander of the game does 66 damage, and no one-hander here does more.

  | Damage | Original one-handers: strength, value | | Damage | Original two-handers: strength, value |
  |---|---|---|---|---|
  | 20 | 10, 160 | | 61 | 30, 1480 |
  | 30 | 12, 97 | | 70 | 42, 1900 |
  | 40 | 17, 640 | | 76 | 50, 2320 |
  | 55 | 26, 1240 | | 81 | 58, 2600 |
  | 66 | 35, 1760 | | 92 | 70, 3440 |

  Plain swords around 30 damage are cheap, like those of the guards.
- **Gothic II:** the tier says how much less strength than damage a sword needs.

  | Tier | Strength needed | Value | Like the original |
  |---|---|---|---|
  | common | as much as damage | 10 x damage | Langschwert (85 / 85) |
  | fine | 10 less | a little more | Edles Langschwert (80 / 70) |
  | master | 20 less | 20 x damage | ore blades (100 / 80), with the price of a Rapier |

  Short swords need half as much strength as damage, like the originals. Those end at 50 damage; the best one here has 65.
- **Scrap** is cheap and needs a lot of strength for its damage, like the rusty and crude swords of both games.

## Adding a part

Add an entry to one of the lists in `rohstahl/parts`. This is a simple blade, 76 cm long:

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

To keep the original look, stay below 250 triangles for a whole sword and use the surfaces listed in `rohstahl/textures.py`.

## Making a release

1. Run `python3 kit/build_pack_textures.py` and `node kit/convert_pack.mjs`, and look at every new or changed sword once in each game.
2. Raise the number in `VERSION` and describe the changes in `CHANGELOG.md`.
3. Run `python3 kit/build_release.py`. It checks that nothing is missing and writes the zip to `dist`.

File names must not change after a release, because other mods rely on them.
