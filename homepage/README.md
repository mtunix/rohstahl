# The homepage

`index.html` in the main folder shows all swords and leads on to the [sword builder](../builder). It works without a server, but needs the folder `homepage/pictures` next to it. Do not edit it by hand. It is put together from these files:

| File or folder | What it is |
|---|---|
| `source/page.html`, `source/style.css` | The page and its look |
| `source/main.js` | The wall of swords, the closer look and the filter |
| `source/drawing.js` | The closer look: the sword with a ruler and the names of its parts |
| `source/german.js` | The German texts |
| `variants.json` | The four examples of what the builder can do with one blade |
| `pictures` | Two pictures of every sword, made with Blender |
| `preview.jpg` | The picture that forums and chats show next to a link. Its address is in both `page.html` files. |

The swords, their numbers and their styles come from the builder page.

## Changing something

After a change in `source`:

```
node kit/build_homepage.mjs
node --test tests/test_homepage.mjs
```

After a change to the swords or to `variants.json`, build the builder first and make the pictures again. To save time, name the swords that need new ones at the end:

```
python3 kit/build_builder.py
node kit/export_models.mjs builder/index.html models
blender --background --factory-startup --python kit/build_pictures.py -- models homepage/pictures vipers-bite
```

`models` is a folder that you can delete afterwards.

## Showing the hilts as in the pack

The page and the builder show painted hilts, because the texture from the games is not in this repository. If you built [your own builder page](../builder/README.md#showing-the-hilts-as-in-the-pack) with it, make the pictures from that page and put the homepage next to it:

```
node kit/build_homepage.mjs --private --builder ../my_builder.html --builder-address my_builder.html --pictures my_pictures --output ../my_homepage.html
```

Keep that page and its pictures to yourself, too.
