# The sword builder

`index.html` is a web page for building swords in the browser. It works without a server: open the file, choose the parts and download the sword as a zip. It starts with a gallery of all finished swords. A click on one opens it on the workbench, where its parts, their materials, the name and the stats can be changed. Several swords, your own or finished ones, can be collected and downloaded together. There are two kinds of download:

- **For playing:** a `.vdf` file for the `Data` folder of each game. It is a patch for the mod loader [Ninja](https://github.com/szapp/Ninja): Fisk (Gothic 1) or Hakon (Gothic II) gets every sword once and sells it. The file has finished models and textures, so the game converts nothing. It is made for the original games; mods that lack these traders cannot use it.
- **For making mods:** models, textures and item scripts for both games.

Do not edit `index.html` by hand. It is put together from these files:

| File or folder | What it is |
|---|---|
| `source/page.html`, `source/style.css` | The page and its look |
| `source/main.js` | Choices, controls and the download |
| `source/sword.js` | Puts a sword together from the parts |
| `source/panels.js` | Menus, dialogs and short messages |
| `source/viewer.js` | The 3D view |
| `source/webgl_painter.js`, `source/software_painter.js` | Paint it with or without the graphics card |
| `source/acceleration.js` | Finds out which of the two works |
| `source/loading.js`, `source/loading.webp` | The loading screen |
| `source/model_file.js` | Writes the model as `.3DS` |
| `source/texture_file.js` | Writes the textures as `.TGA` |
| `source/item_script.js` | Writes the item scripts |
| `source/link.js` | Turns a sword into a link and back |
| `source/collection.js` | The swords to download together, remembered by the browser |
| `source/package.js` | Collects the files of the download for modders |
| `source/player_mod.js` | Collects the files of the download for players, and writes the script for the trader |
| `source/converted_model.js`, `source/converted_texture.js` | Write models and textures the way the games convert them (`.MRM`, `-C.TEX`) |
| `source/game_archive.js` | Packs them into a `.vdf` archive |
| `source/bytes.js` | Numbers and texts as bytes, for all of these files |
| `source/readme.js` | The README of both downloads |
| `source/language.js`, `source/german.js`, `source/german_names.js` | The German version. The English texts are the keys. |
| `styles.toml` | The style of every shape and surface, for the filter and "Surprise me" |
| `source/textures.js` | Loads the classic and the high-res textures |
| `source/zip_file.js` | Packs everything into a zip |
| `source/icon.png` | The picture in the tab of the browser, also for the homepage |
| `source/font` | The heading font: Cinzel by Natanael Gama, reduced to the letters that are needed ([licence](source/font/OFL.txt)) |
| `textures` | My own texture sheets in high resolution |
| `textures/classic` | The same sheets with less detail, like the textures of the games. They arrive first, and downloads use them. |
| `textures/upscaled` | The blade texture of the pack with twice the resolution, sharp strokes and rough steel, for the high-res mode |
| `forged/parts.json` | The new swords that have a texture painted just for them, already as finished shapes |

The first 25 swords of the pack and their parts come straight from the [kit](../kit), so a new part or sword appears in the builder by itself. Most of the newer parts come from `forged/parts.json` and are not in the kit or the pack. Only the hilts with a hook and the blade of Gate Iron are.

## Changing something

After a change in `source` or in the kit's parts and swords:

```
python3 kit/build_builder.py
node --test tests/test_builder.mjs tests/test_player_mod.mjs tests/test_texts.mjs
```

The tests compare the swords from the builder with the models in `pack`, and the finished files for players with those that the games converted themselves. They need Node.js 22 or newer.

## Showing the hilts as in the pack

The guards, grips and pommels of the pack use `ITMELEEREST.TGA` from the games. It is not in this repository, so `index.html` shows painted materials that come close. With the texture from your own game you can build a page that shows the original look:

```
python3 kit/build_builder.py --game-texture ITMELEEREST.TGA --output ../my_builder.html
```

To make the hilts sharper in high-res mode, too, upscale the texture first (this needs `pip install numpy pillow`):

```
python3 kit/build_upscaled_textures.py ITMELEEBLADES.TGA ITMELEEREST.TGA --output ../upscaled
python3 kit/build_builder.py --game-texture ITMELEEREST.TGA --high-res-game-texture ../upscaled/ITMELEEREST.TGA --output ../my_builder.html
```

The new `ITMELEEREST.TGA` also works in a mod. It replaces the one of the game, so all weapons that use it get sharper. It has four times the width and height of the original.

Keep the page and the texture to yourself: they contain work that belongs to THQ Nordic.

## The textures

There are two versions of every texture. The high-res one is what the page shows. The classic one is about as coarse as the textures of the games, so that a sword does not stand out among their weapons; "High-res textures" in the menu at the top (three dots) switches to it. Downloads have the classic textures unless you choose the others in the dialog for the download. The file names are the same.

The blade texture of the pack, `pack/Textures/ROHSTAHL_BLADES.TGA`, is based on one from the games. Everything else in the page is my own: `ROHSTAHL_FITTINGS.webp` and `ROHSTAHL_STEELS.webp` are painted by the code in `kit/rohstahl/painting`. `ROHSTAHL_HILTS.webp` has the hilts with a hooked end, one picture for each; their shape is in `kit/rohstahl/shapes/hooked_hilt.py`, and the pack uses them, too. The other sheets belong to `forged/parts.json`. To add a surface to the first two:

1. Write a function in `wrappings.py`, `metals.py`, `discs.py` or `blades.py` and add it to the list at the end of the file.
2. Add its name to the matching list in `kit/rohstahl/own_textures.py`. Add new names at the end: swords that people have already made rely on the positions.
3. Paint the sheets and build the page. This needs `pip install numpy pillow`:

```
python3 kit/build_own_textures.py
python3 kit/build_classic_textures.py
python3 kit/build_builder.py
```
