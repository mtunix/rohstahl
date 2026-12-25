NEUE KLINGEN - Schwerter für Modder
Version 1.0, für Gothic 1 und Gothic II: Die Nacht des Raben
Von: mtunix
https://github.com/mtunix/gothic-new-blades

25 Nahkampfwaffen im Stil der Originalspiele, von rostigem Schrott bis zu
Meisterklingen. Das ist keine spielbare Mod, sondern ein Paket mit Modellen
für eure eigenen Projekte.


INHALT

  Meshes\      25 Modelle als .3DS
  Textures\    NEWBLADES_BLADES.TGA, die Klingentextur (1024 x 1024)
  Scripts\     fertige Item-Instanzen für Gothic 1 (G1) und Gothic II (G2),
               mit deutschen (DE) oder englischen (EN) Namen
  Compiled\    dieselben Modelle und die Textur, von den Spielen umgewandelt
               (.MRM und -C.TEX), getrennt nach Gothic 1 und Gothic II
  Blender\     Swords.blend: alle 25 Schwerter, nach Qualität sortiert
               Parts.blend: alle Klingen, Parierstangen, Griffe und Knäufe
               einzeln und beschriftet, zum Selberbauen


SO KOMMEN DIE SCHWERTER IN EURE MOD

  1. Meshes\*.3DS nach _work\Data\Meshes\ kopieren (Unterordner sind erlaubt).
  2. Textures\NEWBLADES_BLADES.TGA nach _work\Data\Textures\ kopieren.
  3. EINE passende Datei aus Scripts\ zu euren Items legen, zum Beispiel
     NB_Swords_G2_DE.d, und in der Gothic.src eintragen. Sie muss nach den
     Konstanten und Klassen stehen, am besten bei den anderen Waffen.
  4. Scripte neu parsen. Das Spiel wandelt Modelle und Textur um, sobald es
     sie das erste Mal zeigt.
  5. Zum Testen in der Konsole:  insert ItMw_NB_RedLeaf

Wer nichts umwandeln lassen will, nimmt stattdessen die Dateien aus Compiled\:
.MRM nach _work\Data\Meshes\_compiled\ und .TEX nach
_work\Data\Textures\_compiled\.


GUT ZU WISSEN

  - Griffe, Parierstangen und Knäufe benutzen die Originaltextur
    ITMELEEREST.TGA. Sie ist in beiden Spielen vorhanden und liegt deshalb
    nicht bei. Damit sie auch in Blender zu sehen ist, legt sie in den Ordner
    Textures\ dieses Pakets.
  - Schaden, Stärke, Wert und Reichweite sind nur Vorschläge und nicht im
    Kampf getestet. Passt sie an eure Mod an.
  - Der Ursprung der Modelle liegt an der Parierstange, wie bei den
    Originalwaffen. Bei einschneidigen Klingen zeigt die Schneide nach vorn.
  - In Parts.blend sind die Teile nur zur Übersicht verschoben. Setzt man ihre
    Position auf 0, 0, 0, passen sie zusammen. Rotlaub, Grabfund und
    Uferklinge haben verlängerte Klingen, die es nur in Swords.blend gibt.
  - Die Blender-Dateien wurden mit Blender 5.3 gespeichert, die .3DS mit dem
    Add-on KrxImpExp exportiert.


DIE SCHWERTER

Name (DE)            Name (EN)           Datei                       cm  Dreiecke
Mietklinge           Sellsword           ItMw_NB_Sellsword           96       122
Abgebrochene Klinge  Snapped Blade       ItMw_NB_SnappedBlade        63       164
Rostzunge            Rust Tongue         ItMw_NB_RustTongue         112       198
Toreisen             Gate Iron           ItMw_NB_GateIron           132       144
Abdeckerklinge       Skinner's Blade     ItMw_NB_SkinnersBlade       73       138
Buddlerhauer         Digger's Falchion   ItMw_NB_DiggersFalchion     92       142
Sumpfklinge          Marsh Longsword     ItMw_NB_MarshLongsword     119       130
Blattklinge          Leafblade           ItMw_NB_Leafblade           73       158
Baronsäbel           Baron's Sabre       ItMw_NB_BaronsSabre         98       186
Adlerschwur          Eagle's Oath        ItMw_NB_EaglesOath         122       158
Runenflamme          Rune Flame          ItMw_NB_RuneFlame          152       242
Schwarzdorn          Blackthorn          ItMw_NB_Blackthorn         130       182
Rotlaub              Red Leaf            ItMw_NB_RedLeaf            137       178
Alte Scharte         Notched Veteran     ItMw_NB_NotchedVeteran      89       222
Grabfund             Grave Find          ItMw_NB_GraveFind          137       206
Wegehüter            Road Warden         ItMw_NB_RoadWarden         148       174
Steinspalter         Stonecleft          ItMw_NB_Stonecleft          94       106
Wildererklinge       Poacher's Bend      ItMw_NB_PoachersBend        77       130
Uferklinge           Lakeside Longsword  ItMw_NB_LakesideLongsword  114       146
Zöllnersäbel         Tollman's Sabre     ItMw_NB_TollmansSabre      102       202
Nachtwache           Night Watch         ItMw_NB_NightWatch          73       186
Erntezins            Harvest Due         ItMw_NB_HarvestDue         140       202
Altes Blut           Old Blood           ItMw_NB_OldBlood           100       130
Dornenranke          Black Briar         ItMw_NB_BlackBriar         154       198
Flüstern             Whisper             ItMw_NB_Whisper             75       158


NUTZUNG

  Für nichtkommerzielle Gothic-Mods frei verwendbar. Ihr dürft alles
  verändern, zerlegen und neu kombinieren. Nennt bitte das Paket in euren
  Credits.

  Die Klingentextur beruht auf Originaltexturen von Gothic. Die Rechte daran
  liegen bei THQ Nordic. Nach den Nutzungsbedingungen des Mod Development Kits
  ist jede kommerzielle Nutzung ausgeschlossen.

  Modelle, Textur und Scripte sind mit Hilfe von KI (Claude) entstanden: Sie
  wurden per Script aus Einzelteilen gebaut und von Hand ausgewählt.
