ROHSTAHL - Schwerter für Modder
Version {VERSION}, für Gothic 1 und Gothic II: Die Nacht des Raben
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

{TABLE}


NUTZUNG

  Für nichtkommerzielle Gothic-Mods frei verwendbar. Ihr dürft alles
  verändern, zerlegen und neu kombinieren. Nennt bitte das Paket in euren
  Credits.

  Die Klingentextur beruht auf Originaltexturen von Gothic. Die Rechte daran
  liegen bei THQ Nordic. Nach den Nutzungsbedingungen des Mod Development Kits
  ist jede kommerzielle Nutzung ausgeschlossen.

  Modelle, Textur und Scripte sind mit Hilfe von KI (Claude) entstanden: Sie
  wurden per Script aus Einzelteilen gebaut und von Hand ausgewählt.
