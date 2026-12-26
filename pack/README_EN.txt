ROHSTAHL - swords for modders
Version 1.0, for Gothic 1 and Gothic II: Night of the Raven
By: mtunix
https://github.com/mtunix/rohstahl

25 melee weapons in the style of the original games, from rusty scrap to
master blades. This is not a playable mod but a pack of models for your own
projects.


CONTENTS

  Meshes\      25 models as .3DS
  Textures\    ROHSTAHL_BLADES.TGA, the blades (1024 x 1024)
               ROHSTAHL_HILTS.TGA, the hooked hilts (512 x 256)
  Scripts\     ready-made item instances for Gothic 1 (G1) and Gothic II (G2),
               with German (DE) or English (EN) names
  Compiled\    the same models and textures as converted by the games
               (.MRM and -C.TEX), separate for Gothic 1 and Gothic II
  Blender\     Swords.blend: all 25 swords, sorted by quality
               Parts.blend: every blade, guard, grip and pommel on its own,
               with names, for building your own swords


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

  - All other grips, guards and pommels use the original texture
    ITMELEEREST.TGA. Both games already have it, so it is not included. To
    see it in Blender as well, put it into the Textures\ folder of this pack.
  - Damage, strength, value and range are only suggestions and have not been
    tested in fights. Adjust them to your mod.
  - The origin of each model is at the guard, as with the original weapons.
    On single-edged blades the edge faces forward.
  - In Parts.blend the parts are only moved apart for a better view. Set their
    location to 0, 0, 0 and they fit together. Red Leaf, Grave Find and
    Lakeside Longsword have lengthened blades found only in Swords.blend.
  - The Blender files were saved with Blender 5.3, the .3DS files exported
    with the KrxImpExp add-on.


THE SWORDS

Name (EN)           Name (DE)            File                        cm  Triangles
Sellsword           Mietklinge           ItMw_RS_Sellsword           96        122
Snapped Blade       Abgebrochene Klinge  ItMw_RS_SnappedBlade        63        164
Rust Tongue         Rostzunge            ItMw_RS_RustTongue         112        198
Gate Iron           Toreisen             ItMw_RS_GateIron           132        144
Skinner's Blade     Abdeckerklinge       ItMw_RS_SkinnersBlade       73        138
Digger's Falchion   Buddlerhauer         ItMw_RS_DiggersFalchion     92        142
Marsh Longsword     Sumpfklinge          ItMw_RS_MarshLongsword     119        130
Leafblade           Blattklinge          ItMw_RS_Leafblade           73        158
Baron's Sabre       Baronsäbel           ItMw_RS_BaronsSabre         98        186
Eagle's Oath        Adlerschwur          ItMw_RS_EaglesOath         122        158
Rune Flame          Runenflamme          ItMw_RS_RuneFlame          152        242
Blackthorn          Schwarzdorn          ItMw_RS_Blackthorn         130        182
Red Leaf            Rotlaub              ItMw_RS_RedLeaf            137        178
Notched Veteran     Alte Scharte         ItMw_RS_NotchedVeteran      89        222
Grave Find          Grabfund             ItMw_RS_GraveFind          137        206
Road Warden         Wegehüter            ItMw_RS_RoadWarden         148        174
Stonecleft          Steinspalter         ItMw_RS_Stonecleft          94        106
Poacher's Bend      Wildererklinge       ItMw_RS_PoachersBend        77        188
Lakeside Longsword  Uferklinge           ItMw_RS_LakesideLongsword  114        122
Tollman's Sabre     Zöllnersäbel         ItMw_RS_TollmansSabre      102        154
Night Watch         Nachtwache           ItMw_RS_NightWatch          73        150
Harvest Due         Erntezins            ItMw_RS_HarvestDue         140        202
Old Blood           Altes Blut           ItMw_RS_OldBlood           100        130
Black Briar         Dornenranke          ItMw_RS_BlackBriar         154        186
Whisper             Flüstern             ItMw_RS_Whisper             75        158


USE

  Free to use in non-commercial Gothic mods. You may change, take apart and
  recombine everything. Please mention the pack in your credits.

  The blade texture is based on original Gothic textures, which belong to
  THQ Nordic. The terms of the Mod Development Kit rule out any commercial
  use.

  Models, textures and scripts were made with the help of AI (Claude): built by
  script from separate parts and picked by hand.
