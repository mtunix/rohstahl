ROHSTAHL - Schwerter für Modder
Version 1.2, für Gothic 1 und Gothic II: Die Nacht des Raben
Von: mtunix
https://github.com/mtunix/rohstahl

42 Nahkampfwaffen im Stil der Originalspiele, von rostigem Schrott bis zu
Meisterklingen. Das ist keine spielbare Mod, sondern ein Paket mit Modellen
für eure eigenen Projekte.


INHALT

  Meshes\      42 Modelle als .3DS
  Textures\    ROHSTAHL_BLADES.TGA, die Klingen (1024 x 1024)
               ROHSTAHL_HILTS.TGA, die Hakengriffe (512 x 256)
               17 weitere, je eine für die neueren Schwerter, und eine
               für die Klinge von Toreisen (512 x 64 bis 512 x 256)
  Scripts\     fertige Item-Instanzen für Gothic 1 (G1) und Gothic II (G2),
               mit deutschen (DE) oder englischen (EN) Namen
  Compiled\    dieselben Modelle und Texturen, von den Spielen umgewandelt
               (.MRM und -C.TEX), getrennt nach Gothic 1 und Gothic II
  Blender\     Swords.blend: alle 42 Schwerter, nach Qualität sortiert
               Parts.blend: alle Klingen, Parierstangen, Griffe und Knäufe
               der ersten 25 einzeln und beschriftet, zum Selberbauen


SO KOMMEN DIE SCHWERTER IN EURE MOD

  1. Meshes\*.3DS nach _work\Data\Meshes\ kopieren (Unterordner sind erlaubt).
  2. Textures\*.TGA nach _work\Data\Textures\ kopieren.
  3. EINE passende Datei aus Scripts\ zu euren Items legen, zum Beispiel
     Rohstahl_G2_DE.d, und in der Gothic.src eintragen. Sie muss nach den
     Konstanten und Klassen stehen, am besten bei den anderen Waffen.
  4. Scripte neu parsen. Das Spiel wandelt Modelle und Texturen um, sobald es
     sie das erste Mal zeigt.
  5. Zum Testen in der Konsole:  insert ItMw_RS_RedLeaf

Wer nichts umwandeln lassen will, nimmt stattdessen die Dateien aus Compiled\:
.MRM nach _work\Data\Meshes\_compiled\ und .TEX nach
_work\Data\Textures\_compiled\.


GUT ZU WISSEN

  - Alle anderen Griffe, Parierstangen und Knäufe der ersten 25 Schwerter (in
    der Liste bis Flüstern) benutzen die Originaltextur ITMELEEREST.TGA. Sie
    ist in beiden Spielen vorhanden und liegt deshalb nicht bei. Damit sie
    auch in Blender zu sehen ist, legt sie in den Ordner Textures\ dieses
    Pakets.
  - Schaden, Stärke und Wert richten sich nach den Originalwaffen des
    jeweiligen Spiels. Sie sind Vorschläge und nicht im Kampf getestet. Passt
    sie an eure Mod an.
  - Der Ursprung der Modelle liegt an der Parierstange, wie bei den
    Originalwaffen. Bei einschneidigen Klingen zeigt die Schneide nach vorn.
  - In Parts.blend sind die Teile nur zur Übersicht verschoben. Setzt man ihre
    Position auf 0, 0, 0, passen sie zusammen. Rotlaub, Grabfund und
    Uferklinge haben verlängerte Klingen, die es nur in Swords.blend gibt.
  - Die Blender-Dateien wurden mit Blender 5.2 und 5.3 gespeichert. Die
    ersten 25 .3DS außer Toreisen wurden mit dem Add-on KrxImpExp exportiert,
    die anderen schreibt mein eigenes Script.


DIE SCHWERTER

Name (DE)            Name (EN)           Datei                       cm  Dreiecke
Mietklinge           Sellsword           ItMw_RS_Sellsword           96       122
Abgebrochene Klinge  Snapped Blade       ItMw_RS_SnappedBlade        63       164
Rostzunge            Rust Tongue         ItMw_RS_RustTongue         112       198
Toreisen             Gate Iron           ItMw_RS_GateIron           132       142
Abdeckerklinge       Skinner's Blade     ItMw_RS_SkinnersBlade       73       138
Buddlerhauer         Digger's Falchion   ItMw_RS_DiggersFalchion     92       142
Sumpfklinge          Marsh Longsword     ItMw_RS_MarshLongsword     119       130
Blattklinge          Leafblade           ItMw_RS_Leafblade           73       158
Baronsäbel           Baron's Sabre       ItMw_RS_BaronsSabre         98       186
Adlerschwur          Eagle's Oath        ItMw_RS_EaglesOath         122       158
Runenflamme          Rune Flame          ItMw_RS_RuneFlame          152       242
Schwarzdorn          Blackthorn          ItMw_RS_Blackthorn         130       182
Rotlaub              Red Leaf            ItMw_RS_RedLeaf            137       178
Alte Scharte         Notched Veteran     ItMw_RS_NotchedVeteran      89       222
Grabfund             Grave Find          ItMw_RS_GraveFind          137       206
Wegehüter            Road Warden         ItMw_RS_RoadWarden         148       174
Steinspalter         Stonecleft          ItMw_RS_Stonecleft          94       106
Wildererklinge       Poacher's Bend      ItMw_RS_PoachersBend        77       188
Uferklinge           Lakeside Longsword  ItMw_RS_LakesideLongsword  114       122
Zöllnersäbel         Tollman's Sabre     ItMw_RS_TollmansSabre      102       154
Nachtwache           Night Watch         ItMw_RS_NightWatch          73       150
Erntezins            Harvest Due         ItMw_RS_HarvestDue         140       202
Altes Blut           Old Blood           ItMw_RS_OldBlood           100       130
Dornenranke          Black Briar         ItMw_RS_BlackBriar         154       186
Flüstern             Whisper             ItMw_RS_Whisper             75       158
Vipernbiss           Viper's Bite        ItMw_RS_VipersBite          91       296
Steinschlange        Stone Serpent       ItMw_RS_StoneSerpent        88       350
Obsidianzahn         Obsidian Tooth      ItMw_RS_ObsidianTooth       82       416
Totenhand            Dead Man's Hand     ItMw_RS_DeadMansHand       114       482
Moorranke            Marsh Tendril       ItMw_RS_MarshTendril       101       404
Crawlerbiss          Crawler's Bite      ItMw_RS_CrawlersBite        93       370
Kalte Schlacke       Cold Slag           ItMw_RS_ColdSlag            86       262
Schattenhorn         Shadow Horn         ItMw_RS_ShadowHorn          82       256
Wolfsfang            Wolf Fang           ItMw_RS_WolfFang           104       228
Lurkerkralle         Lurker Claw         ItMw_RS_LurkerClaw          69       254
Strandgut            Wreckage            ItMw_RS_Wreckage           109       334
Salzsäbel            Salt Sabre          ItMw_RS_SaltSabre           83       240
Hauklinge            Hewer               ItMw_RS_Hewer               76       196
Altes Gelübde        Old Vow             ItMw_RS_OldVow             115       226
Zweites Gelübde      Second Vow          ItMw_RS_SecondVow          104       246
Schweres Gelübde     Heavy Vow           ItMw_RS_HeavyVow           131       260
Geflickte Klinge     Mended Blade        ItMw_RS_MendedBlade         87       214


NUTZUNG

  Für nichtkommerzielle Gothic-Mods frei verwendbar. Ihr dürft alles
  verändern, zerlegen und neu kombinieren. Nennt bitte das Paket in euren
  Credits.

  Die Klingentextur beruht auf Originaltexturen von Gothic. Die Rechte daran
  liegen bei THQ Nordic. Nach den Nutzungsbedingungen des Mod Development Kits
  ist jede kommerzielle Nutzung ausgeschlossen.

  Modelle, Textur und Scripte sind mit Hilfe von KI (Claude) entstanden: Sie
  wurden per Script aus Einzelteilen gebaut und von Hand ausgewählt.
