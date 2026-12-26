ROHSTAHL - swords for modders
Version {VERSION}, for Gothic 1 and Gothic II: Night of the Raven
By: mtunix
https://github.com/mtunix/rohstahl

42 melee weapons in the style of the original games, from rusty scrap to
master blades. This is not a playable mod but a pack of models for your own
projects.


CONTENTS

  Meshes\      42 models as .3DS
  Textures\    ROHSTAHL_BLADES.TGA, the blades (1024 x 1024)
               ROHSTAHL_HILTS.TGA, the hooked hilts (512 x 256)
               17 more, one for each of the newer swords, and one for the
               blade of Gate Iron (512 x 64 to 512 x 256)
  Scripts\     ready-made item instances for Gothic 1 (G1) and Gothic II (G2),
               with German (DE) or English (EN) names
  Compiled\    the same models and textures as converted by the games
               (.MRM and -C.TEX), separate for Gothic 1 and Gothic II
  Blender\     Swords.blend: all 42 swords, sorted by quality
               Parts.blend: every blade, guard, grip and pommel of the first
               25 on its own, with names, for building your own swords


HOW TO GET THE SWORDS INTO YOUR MOD

  1. Copy Meshes\*.3DS to _work\Data\Meshes\ (subfolders are fine).
  2. Copy Textures\*.TGA to _work\Data\Textures\.
  3. Put ONE matching file from Scripts\ next to your items, for example
     Rohstahl_G2_EN.d, and list it in Gothic.src. It has to come after the
     constants and classes, best next to the other weapons.
  4. Parse the scripts again. The game converts models and textures the first
     time it shows them.
  5. To test, type in the console:  insert ItMw_RS_RedLeaf

If you do not want the game to convert anything, use the files from Compiled\
instead: .MRM go to _work\Data\Meshes\_compiled\ and .TEX to
_work\Data\Textures\_compiled\.


GOOD TO KNOW

  - All other grips, guards and pommels of the first 25 swords (down to
    Whisper in the list) use the original texture
    ITMELEEREST.TGA. Both games already have it, so it is not included. To
    see it in Blender as well, put it into the Textures\ folder of this pack.
  - Damage, strength and value follow the original weapons of each game. They
    are suggestions and have not been tested in fights. Adjust them to your
    mod.
  - The origin of each model is at the guard, as with the original weapons.
    On single-edged blades the edge faces forward.
  - In Parts.blend the parts are only moved apart for a better view. Set their
    location to 0, 0, 0 and they fit together. Red Leaf, Grave Find and
    Lakeside Longsword have lengthened blades found only in Swords.blend.
  - The Blender files were saved with Blender 5.2 and 5.3. The first 25
    .3DS files except Gate Iron were exported with the KrxImpExp add-on, the
    others written by my own script.


THE SWORDS

{TABLE}


USE

  Free to use in non-commercial Gothic mods. You may change, take apart and
  recombine everything. Please mention the pack in your credits.

  The blade texture is based on original Gothic textures, which belong to
  THQ Nordic. The terms of the Mod Development Kit rule out any commercial
  use.

  Models, textures and scripts were made with the help of AI (Claude): built by
  script from separate parts and picked by hand.
