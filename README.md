# Rohstahl: 42 swords for Gothic modders

**[Deutsche Fassung](README.de.md)** · **[Homepage and sword builder](https://mtunix.github.io/rohstahl/)** · **[Download](https://github.com/mtunix/rohstahl/releases/latest)**

Swords in the style of the original games, for **Gothic 1** and **Gothic II: Night of the Raven**:

- **To look at and to play with:** the [homepage](https://mtunix.github.io/rohstahl/) shows all 42 swords. The [sword builder](https://mtunix.github.io/rohstahl/builder/) changes them and gives you a file for the `Data` folder of your game; a trader then sells the swords. This needs the free mod loader [Ninja](https://github.com/szapp/Ninja/releases/latest).
- **For your own mod:** the pack below with all 42 swords, plus the building kit they were made with.

![The first 25 swords](pack/Overview.png)

![The 17 newer swords](pack/Overview_New.png)

| Gothic 1 | Gothic II |
|---|---|
| ![Black Briar in Gothic 1](docs/gothic1.jpg) | ![Black Briar in Gothic II](docs/gothic2.jpg) |

## What you get

| Folder in the download | Contents |
|---|---|
| `Meshes` | 42 models as `.3DS`: 25 with 106 to 242 triangles, 17 more detailed ones with 196 to 482 |
| `Textures` | the blades (1024 x 1024), the hooked hilts, one texture for each of the 17 newer swords and one for the blade of Gate Iron (512 x 64 to 512 x 256) |
| `Scripts` | ready-made item instances for both games, German and English |
| `Compiled` | models and textures already converted for each game (`.MRM`, `-C.TEX`) |
| `Blender` | all swords, and every blade, guard, grip and pommel of the first 25 on its own |

All other grips, guards and pommels of the first 25 swords use the original texture `ITMELEEREST.TGA`. Both games already have it, so it is not included.

## Using the swords in your mod

1. Copy `Meshes/*.3DS` to `_work/Data/Meshes/` and `Textures/*.TGA` to `_work/Data/Textures/`.
2. Put **one** matching file from `Scripts` next to your items, for example `Rohstahl_G2_EN.d`, and list it in `Gothic.src` next to the other weapons.
3. Parse the scripts again. The game converts models and textures the first time it shows them.
4. To test, type `insert ItMw_RS_RedLeaf` in the console.

If you do not want the game to convert anything, use the files from `Compiled` instead. The README in the download has the details and a list of all swords.

Damage, strength and value follow the original weapons of each game ([how](kit/README.md#choosing-the-stats)). They are suggestions and have not been tested in fights.

## Building your own swords

![The sword builder](docs/builder.jpg)

**In the browser:** open the [sword builder](https://mtunix.github.io/rohstahl/builder/). It also works offline: download this repository and open `builder/index.html`. Combine 46 blades, 39 guards, 26 grips and 41 pommels with 115 surfaces, and download one sword or a whole collection: ready to play, or as models, textures and item scripts for a mod. It is in English and German. The blades have the same texture as in the pack. The hilts use painted textures of my own, because the original one is not included; [builder/README.md](builder/README.md) explains how to show it.

![All parts of the kit](docs/parts.jpg)

**By hand, in Blender:** open `Blender/Parts.blend`, pick a blade, guard, grip and pommel and set their location to 0, 0, 0. They fit together. Join them and export with [KrxImpExp](https://gitlab.com/Patrix9999/krximpexp).

**With the kit:** describe the sword in [`kit/swords.toml`](kit/swords.toml) and let the kit build the model, the item scripts and the Blender files. The [guide to the kit](kit/README.md) shows how, and how to add new parts.

To see the grips textured in Blender, put your own copy of `ITMELEEREST.TGA` into `pack/Textures`. Git ignores it.

New parts, new swords and corrections are welcome as an issue or pull request. Please do not add files from the original games.

## How this repository is organised

| Folder | Contents |
|---|---|
| [`pack`](pack) | exactly what is in the download |
| [`index.html`](index.html), [`homepage`](homepage) | the homepage with all swords |
| [`builder`](builder) | the sword builder for the browser |
| [`kit`](kit) | the building kit that makes the pack, the builder and the homepage |
| [`tests`](tests) | checks for all of them |
| [`docs`](docs) | pictures for this page |

## Terms

- **Code in `kit`, `builder`, `homepage` and `tests`:** [MIT](LICENSE).
- **Everything in `pack`, the pictures, the builder's textures and swords made with it:** free for non-commercial Gothic mods, please credit the pack. See [LICENSE-ASSETS.md](LICENSE-ASSETS.md). The blade texture of the pack is based on original Gothic textures, which belong to THQ Nordic.

The models, the textures and the scripts were made with the help of AI (Claude): built by script from separate parts and picked by hand.

This is a fan project and not connected to THQ Nordic or Piranha Bytes.
