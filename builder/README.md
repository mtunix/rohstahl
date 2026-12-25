# The sword builder

`index.html` is a web page for building swords in the browser. It works without a server: open the file, choose the parts and download the sword as a zip with model, textures and item scripts for Gothic 1 and Gothic II.

Do not edit `index.html` by hand. It is put together from these files:

| File or folder | What it is |
|---|---|
| `source/page.html`, `source/style.css` | The page and its look |
| `source/main.js` | Choices, controls and the download |
| `source/sword.js` | Puts a sword together from the parts |
| `source/viewer.js` | The 3D view |
| `source/model_file.js` | Writes the model as `.3DS` |
| `source/texture_file.js` | Writes the textures as `.TGA` |
| `source/item_script.js` | Writes the item scripts |
| `source/zip_file.js` | Packs everything into a zip |
| `source/font` | The heading font: Metamorphous by Sorkin Type, reduced to the letters we need ([licence](source/font/OFL.txt)) |
| `textures` | Our own texture sheets |

The part shapes and the 25 finished swords come straight from the [kit](../kit), so a new part or sword appears in the builder by itself.

## Changing something

After a change in `source` or in the kit's parts and swords:

```
python3 kit/build_builder.py
node --test tests/test_builder.mjs
```

The tests compare all 25 swords from the builder with the models in `pack`. They need Node.js 22 or newer.

## The textures

All surfaces are painted by the code in `kit/newblades/painting`. Nothing comes from the games. To add one:

1. Write a function in `wrappings.py`, `metals.py`, `discs.py` or `blades.py` and add it to the list at the end of the file.
2. Add its name to the matching list in `kit/newblades/own_textures.py`. Add new names at the end: swords that people have already made rely on the positions.
3. Paint the sheets and build the page. This needs `pip install numpy pillow`:

```
python3 kit/build_own_textures.py
python3 kit/build_builder.py
```
