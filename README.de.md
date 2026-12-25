# Neue Klingen: 25 Schwerter für Gothic-Modder

**[English version](README.md)** · **[Download](https://github.com/mtunix/gothic-new-blades/releases/latest)**

25 Nahkampfwaffen im Stil der Originalspiele, für **Gothic 1** und **Gothic II: Die Nacht des Raben**. Das ist keine spielbare Mod, sondern ein Paket mit Modellen für eure eigenen Projekte. Der Baukasten, aus dem sie entstanden sind, ist auch dabei.

![Alle 25 Schwerter](pack/Overview.png)

| Gothic 1 | Gothic II |
|---|---|
| ![Dornenranke in Gothic 1](docs/gothic1.jpg) | ![Dornenranke in Gothic II](docs/gothic2.jpg) |

## Das ist drin

| Ordner im Download | Inhalt |
|---|---|
| `Meshes` | 25 Modelle als `.3DS`, 106 bis 242 Dreiecke |
| `Textures` | die Klingentextur, 1024 x 1024 |
| `Scripts` | fertige Item-Instanzen für beide Spiele, deutsch und englisch |
| `Compiled` | Modelle und Textur, vom jeweiligen Spiel umgewandelt (`.MRM`, `-C.TEX`) |
| `Blender` | alle Schwerter, dazu jede Klinge, jede Parierstange, jeder Griff und jeder Knauf einzeln |

Griffe, Parierstangen und Knäufe benutzen die Originaltextur `ITMELEEREST.TGA`. Sie ist in beiden Spielen vorhanden und liegt deshalb nicht bei.

## So kommen die Schwerter in eure Mod

1. `Meshes/*.3DS` nach `_work/Data/Meshes/` und `Textures/NEWBLADES_BLADES.TGA` nach `_work/Data/Textures/` kopieren.
2. **Eine** passende Datei aus `Scripts` zu euren Items legen, zum Beispiel `NB_Swords_G2_DE.d`, und in der `Gothic.src` bei den anderen Waffen eintragen.
3. Scripte neu parsen. Das Spiel wandelt Modelle und Textur um, sobald es sie das erste Mal zeigt.
4. Zum Testen in der Konsole `insert ItMw_NB_RedLeaf` eingeben.

Wer nichts umwandeln lassen will, nimmt stattdessen die Dateien aus `Compiled`. Einzelheiten und eine Liste aller Schwerter stehen in der README im Download.

Schaden, Stärke, Wert und Reichweite sind nur Vorschläge und nicht im Kampf getestet.

## Eigene Schwerter bauen

![Der Schwert-Builder](docs/builder.jpg)

**Im Browser:** dieses Repository herunterladen und [`builder/index.html`](builder) öffnen. Kombiniert 29 Klingen, 23 Parierstangen, 4 Griffformen und 20 Knäufe mit 77 Oberflächen und ladet das Schwert mit Texturen und Item-Scripten herunter. Der Builder (englisch) hat eigene Texturen und braucht nichts aus den Spielen.

![Alle Teile des Baukastens](docs/parts.jpg)

**Von Hand, in Blender:** `Blender/Parts.blend` öffnen, Klinge, Parierstange, Griff und Knauf aussuchen und ihre Position auf 0, 0, 0 setzen. Dann passen sie zusammen. Verbinden und mit [KrxImpExp](https://gitlab.com/Patrix9999/krximpexp) exportieren.

**Mit dem Baukasten:** das Schwert in [`kit/swords.toml`](kit/swords.toml) beschreiben. Modell, Item-Scripte und Blender-Dateien baut dann der Baukasten. Die [Anleitung zum Baukasten](kit/README.md) (englisch) zeigt, wie das geht und wie man neue Teile hinzufügt.

Damit die Griffe in Blender eine Textur haben, legt eure eigene Kopie von `ITMELEEREST.TGA` in `pack/Textures`. Git ignoriert sie.

Neue Teile, neue Schwerter und Korrekturen sind willkommen, als Issue oder Pull Request. Bitte keine Dateien aus den Originalspielen beifügen.

## Aufbau dieses Repositorys

| Ordner | Inhalt |
|---|---|
| [`pack`](pack) | genau das, was im Download ist |
| [`builder`](builder) | der Schwert-Builder für den Browser |
| [`kit`](kit) | der Baukasten, aus dem Paket und Builder entstehen |
| [`tests`](tests) | Prüfungen für Baukasten und Builder |
| [`docs`](docs) | Bilder für diese Seite |

## Nutzung

- **Code in `kit`, `builder` und `tests`:** [MIT-Lizenz](LICENSE).
- **Alles in `pack`, die Bilder, die Texturen des Builders und damit gebaute Schwerter:** frei für nichtkommerzielle Gothic-Mods, bitte nennt das Paket in den Credits. Siehe [LICENSE-ASSETS.md](LICENSE-ASSETS.md). Die Klingentextur des Pakets beruht auf Originaltexturen von Gothic, die Rechte daran liegen bei THQ Nordic.

Modelle, Texturen und Scripte sind mit Hilfe von KI (Claude) entstanden: Sie wurden per Script aus Einzelteilen gebaut und von Hand ausgewählt.

Das ist ein Fanprojekt ohne Verbindung zu THQ Nordic oder Piranha Bytes.
