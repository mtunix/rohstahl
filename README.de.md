# Rohstahl: 42 Schwerter für Gothic-Modder

**[English version](README.md)** · **[Startseite und Schwertbauer](https://mtunix.github.io/rohstahl/)** · **[Download](https://github.com/mtunix/rohstahl/releases/latest)**

Schwerter im Stil der Originalspiele, für **Gothic 1** und **Gothic II: Die Nacht des Raben**:

- **Zum Ansehen und Spielen:** Die [Startseite](https://mtunix.github.io/rohstahl/) zeigt alle 42 Schwerter. Der [Schwertbauer](https://mtunix.github.io/rohstahl/builder/) ändert sie und gibt euch eine Datei für den `Data`-Ordner eures Spiels; ein Händler verkauft die Schwerter dann. Dafür braucht ihr den kostenlosen Mod-Lader [Ninja](https://github.com/szapp/Ninja/releases/latest).
- **Für eure eigene Mod:** das Paket unten mit allen 42 Schwertern und der Baukasten, aus dem sie entstanden sind.

![Die ersten 25 Schwerter](pack/Overview.png)

![Die 17 neueren Schwerter](pack/Overview_New.png)

| Gothic 1 | Gothic II |
|---|---|
| ![Dornenranke in Gothic 1](docs/gothic1.jpg) | ![Dornenranke in Gothic II](docs/gothic2.jpg) |

## Das ist drin

| Ordner im Download | Inhalt |
|---|---|
| `Meshes` | 42 Modelle als `.3DS`: 25 mit 106 bis 242 Dreiecken, 17 feinere mit 196 bis 482 |
| `Textures` | die Klingen (1024 x 1024), die Hakengriffe, je eine Textur für die 17 neueren Schwerter und eine für die Klinge von Toreisen (512 x 64 bis 512 x 256) |
| `Scripts` | fertige Item-Instanzen für beide Spiele, deutsch und englisch |
| `Compiled` | Modelle und Texturen, fertig umgewandelt für jedes Spiel (`.MRM`, `-C.TEX`) |
| `Blender` | alle Schwerter, dazu jede Klinge, jede Parierstange, jeder Griff und jeder Knauf der ersten 25 einzeln |

Alle anderen Griffe, Parierstangen und Knäufe der ersten 25 Schwerter benutzen die Originaltextur `ITMELEEREST.TGA`. Sie ist in beiden Spielen vorhanden und liegt deshalb nicht bei.

## So kommen die Schwerter in eure Mod

1. `Meshes/*.3DS` nach `_work/Data/Meshes/` und `Textures/*.TGA` nach `_work/Data/Textures/` kopieren.
2. **Eine** passende Datei aus `Scripts` zu euren Items legen, zum Beispiel `Rohstahl_G2_DE.d`, und in der `Gothic.src` bei den anderen Waffen eintragen.
3. Scripte neu parsen. Das Spiel wandelt Modelle und Texturen um, sobald es sie das erste Mal zeigt.
4. Zum Testen in der Konsole `insert ItMw_RS_RedLeaf` eingeben.

Wer nichts umwandeln lassen will, nimmt stattdessen die Dateien aus `Compiled`. Einzelheiten und eine Liste aller Schwerter stehen in der README im Download.

Schaden, Stärke und Wert richten sich nach den Originalwaffen des jeweiligen Spiels ([so](kit/README.md#choosing-the-stats), englisch). Sie sind Vorschläge und nicht im Kampf getestet.

## Eigene Schwerter bauen

![Der Schwertbauer](docs/builder.jpg)

**Im Browser:** den [Schwertbauer](https://mtunix.github.io/rohstahl/builder/) öffnen. Er läuft auch offline: dieses Repository herunterladen und `builder/index.html` öffnen. Kombiniert 46 Klingen, 39 Parierstangen, 26 Griffe und 41 Knäufe mit 115 Oberflächen und ladet ein Schwert oder eine ganze Sammlung herunter: fertig zum Spielen oder als Modelle, Texturen und Item-Scripte für eine Mod. Die Seite gibt es auf Deutsch und Englisch. Die Klingen haben dieselbe Textur wie im Paket. Die Griffe haben eigene gemalte Texturen, weil die Originaltextur nicht enthalten ist; wie man sie anzeigt, steht in [builder/README.md](builder/README.md).

![Alle Teile des Baukastens](docs/parts.jpg)

**Von Hand, in Blender:** `Blender/Parts.blend` öffnen, Klinge, Parierstange, Griff und Knauf aussuchen und ihre Position auf 0, 0, 0 setzen. Dann passen sie zusammen. Verbinden und mit [KrxImpExp](https://gitlab.com/Patrix9999/krximpexp) exportieren.

**Mit dem Baukasten:** das Schwert in [`kit/swords.toml`](kit/swords.toml) beschreiben. Modell, Item-Scripte und Blender-Dateien baut dann der Baukasten. Die [Anleitung zum Baukasten](kit/README.md) (englisch) zeigt, wie das geht und wie man neue Teile hinzufügt.

Damit die Griffe in Blender eine Textur haben, legt eure eigene Kopie von `ITMELEEREST.TGA` in `pack/Textures`. Git ignoriert sie.

Neue Teile, neue Schwerter und Korrekturen sind willkommen, als Issue oder Pull Request. Bitte keine Dateien aus den Originalspielen beifügen.

## Aufbau dieses Repositorys

| Ordner | Inhalt |
|---|---|
| [`pack`](pack) | genau das, was im Download ist |
| [`index.html`](index.html), [`homepage`](homepage) | die Startseite mit allen Schwertern |
| [`builder`](builder) | der Schwertbauer für den Browser |
| [`kit`](kit) | der Baukasten, aus dem Paket, Schwertbauer und Startseite entstehen |
| [`tests`](tests) | Prüfungen für alles |
| [`docs`](docs) | Bilder für diese Seite |

## Nutzung

- **Code in `kit`, `builder`, `homepage` und `tests`:** [MIT-Lizenz](LICENSE).
- **Alles in `pack`, die Bilder, die Texturen des Schwertbauers und damit gebaute Schwerter:** frei für nichtkommerzielle Gothic-Mods, bitte nennt das Paket in den Credits. Siehe [LICENSE-ASSETS.md](LICENSE-ASSETS.md). Die Klingentextur des Pakets beruht auf Originaltexturen von Gothic, die Rechte daran liegen bei THQ Nordic.

Modelle, Texturen und Scripte sind mit Hilfe von KI (Claude) entstanden: Sie wurden per Script aus Einzelteilen gebaut und von Hand ausgewählt.

Das ist ein Fanprojekt ohne Verbindung zu THQ Nordic oder Piranha Bytes.
