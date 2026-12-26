// Writes the README.txt of the downloads, in English or German.

import { toItemName } from "./item_script.js";
import { toLink } from "./link.js";

const NINJA = "https://github.com/szapp/Ninja/releases/latest";

/** For players. `modName` is the name of the archive in the download. */
export function writePlayerReadme(swords, { modName, address, language }) {
  const text = PLAYER_TEXTS[language];
  const heading = text.heading(swords.length === 1 ? nameOf(swords[0]) : text.swords(swords.length));
  return asFile([heading, "", ...text.steps(modName), "", ...listSwords(swords, language), "", ...listLinks(swords, address, language)]);
}

/** For modders. `sheetsInTheGames` are not in the download, `sharperSheets` are in the folder Optional. */
export function writeModderReadme(swords, { sheetsInTheGames, sharperSheets, address, language }) {
  const text = MODDER_TEXTS[language];
  const heading = text.heading(swords.length === 1 ? nameOf(swords[0]) : text.swords(swords.length));
  const steps = text.steps({ sheetsInTheGames, sharperSheets, example: toItemName(swords[0].name) });
  return asFile([heading, "", ...steps, "", ...listSwords(swords, language), "", ...listLinks(swords, address, language)]);
}

function listSwords(swords, language) {
  const names = swords.map(nameOf);
  const longest = Math.max(...names.map((name) => name.length));
  const title = { en: "THE SWORDS AND THEIR CODES", de: "DIE SCHWERTER UND IHRE CODES" }[language];
  return [title, "", ...swords.map((sword, i) => `  ${names[i].padEnd(longest)}  ${toItemName(sword.name)}`)];
}

function listLinks(swords, address, language) {
  const [title, online, offline] = {
    en: ["TO CHANGE A SWORD", "Open its link:", "Open the builder and add this to its address:"],
    de: ["EIN SCHWERT ÄNDERN", "Öffne den Link des Schwerts:", "Öffne den Schwertbauer und hänge das an seine Adresse an:"],
  }[language];
  return [
    title,
    "",
    `  ${address ? online : offline}`,
    ...swords.flatMap((sword) => ["", `  ${nameOf(sword)}`, `  ${address ?? ""}#${toLink(sword)}`]),
    "",
  ];
}

function nameOf(sword) {
  return sword.name || toItemName(sword.name);
}

/** With a mark at the start, so that old Windows editors show umlauts, too. */
function asFile(lines) {
  return new TextEncoder().encode(`\ufeff${lines.join("\r\n")}`);
}

const PLAYER_TEXTS = {
  en: {
    heading: (content) => `${content} for playing, made with the Rohstahl sword builder`,
    swords: (count) => `${count} swords`,
    steps: (modName) => [
      "HOW TO GET THE SWORDS INTO YOUR GAME",
      "",
      "  1. Install Ninja by szapp, if you do not have it yet. It is free and lets the",
      "     game load small mods like this one. Without it nothing happens.",
      `     ${NINJA}`,
      '  2. Open the folder "Gothic 1" or "Gothic 2" here and copy the folder "Data"',
      `     into the folder of your game. ${modName}.vdf must end up in the`,
      "     Data folder of the game, next to the other .vdf files.",
      "  3. Start the game and talk to a weapon trader. He sells the swords:",
      "       Gothic 1:   Fisk, at the market place of the Old Camp",
      "       Gothic II:  Hakon, at the market place of Khorinis",
      "     This works in a new game and with your savegames.",
      "",
      "GOOD TO KNOW",
      "",
      "  - Gothic II needs the add-on Night of the Raven.",
      "  - To add or change swords, download again and replace the file. The trader",
      "    then gets the swords that he has not had before.",
      "  - Swords that are no longer in the file, or have another name, disappear from",
      "    your savegames. So keep those that you use when you download again, and in",
      "    the same language. Make a copy of important savegames first.",
      "  - It is made for the original games. Big mods often lack these traders, and",
      "    then the game reports an error when it starts. Just remove the file.",
      "  - Damage, strength and prices are only suggestions.",
    ],
  },
  de: {
    heading: (content) => `${content} zum Spielen, gemacht mit dem Rohstahl-Schwertbauer`,
    swords: (count) => `${count} Schwerter`,
    steps: (modName) => [
      "SO KOMMEN DIE SCHWERTER INS SPIEL",
      "",
      "  1. Installiere Ninja von szapp, falls du es noch nicht hast. Es ist kostenlos",
      "     und lässt das Spiel kleine Mods wie diese laden. Ohne Ninja passiert nichts.",
      `     ${NINJA}`,
      '  2. Öffne hier den Ordner "Gothic 1" oder "Gothic 2" und kopiere den Ordner',
      `     "Data" in den Ordner deines Spiels. ${modName}.vdf muss danach im`,
      "     Data-Ordner des Spiels liegen, neben den anderen .vdf-Dateien.",
      "  3. Starte das Spiel und sprich mit einem Waffenhändler. Er verkauft die",
      "     Schwerter:",
      "       Gothic 1:   Fisk, am Marktplatz im Alten Lager",
      "       Gothic II:  Hakon, am Marktplatz von Khorinis",
      "     Das geht in einem neuen Spiel und mit deinen Spielständen.",
      "",
      "GUT ZU WISSEN",
      "",
      "  - Gothic II braucht das Add-on Die Nacht des Raben.",
      "  - Um Schwerter hinzuzufügen oder zu ändern, lade sie neu herunter und ersetze",
      "    die Datei. Der Händler bekommt dann alle, die er noch nicht hatte.",
      "  - Schwerter, die nicht mehr in der Datei sind oder anders heißen, verschwinden",
      "    aus deinen Spielständen. Behalte beim neuen Herunterladen also die, die du",
      "    benutzt, und bleib bei derselben Sprache. Mach vorher eine Kopie von",
      "    wichtigen Spielständen.",
      "  - Die Datei ist für die Originalspiele gemacht. In großen Mods fehlen diese",
      "    Händler oft, dann meldet das Spiel beim Start einen Fehler. Entferne in dem",
      "    Fall einfach die Datei.",
      "  - Schaden, Stärke und Preise sind nur Vorschläge.",
    ],
  },
};

const MODDER_TEXTS = {
  en: {
    heading: (content) => `${content} for your mod, made with the Rohstahl sword builder`,
    swords: (count) => `${count} swords`,
    steps: ({ sheetsInTheGames, sharperSheets, example }) => [
      "HOW TO GET THE SWORDS INTO YOUR MOD",
      "",
      "  1. Copy the files from Meshes to _work\\Data\\Meshes\\.",
      "  2. Copy the files from Textures to _work\\Data\\Textures\\. Swords from the",
      "     builder share them, so you need each file only once.",
      ...sheetsInTheGames.map((sheet) => `     (${sheet}.TGA is not needed: both games already have it.)`),
      ...sharperSheets.flatMap((sheet) => [
        `     Optional: the ${sheet}.TGA in the folder Optional is a sharper version.`,
        "     It replaces the one of the game, so all weapons that use it get sharper.",
      ]),
      "  3. Put the script for your game next to your items and list it in Gothic.src,",
      "     after the constants and classes. G1 is Gothic 1, G2 is Gothic II.",
      "  4. Parse the scripts again. The game converts models and textures the first",
      "     time it shows them.",
      `  5. To test, type in the console:  insert ${example}`,
    ],
  },
  de: {
    heading: (content) => `${content} für deine Mod, gemacht mit dem Rohstahl-Schwertbauer`,
    swords: (count) => `${count} Schwerter`,
    steps: ({ sheetsInTheGames, sharperSheets, example }) => [
      "SO KOMMEN DIE SCHWERTER IN DEINE MOD",
      "",
      "  1. Kopiere die Dateien aus Meshes nach _work\\Data\\Meshes\\.",
      "  2. Kopiere die Dateien aus Textures nach _work\\Data\\Textures\\. Schwerter aus",
      "     dem Schwertbauer teilen sie sich, du brauchst jede Datei nur einmal.",
      ...sheetsInTheGames.map((sheet) => `     (${sheet}.TGA ist nicht nötig: Beide Spiele haben sie schon.)`),
      ...sharperSheets.flatMap((sheet) => [
        `     Optional: ${sheet}.TGA im Ordner Optional ist eine schärfere Fassung.`,
        "     Sie ersetzt die des Spiels, also werden alle Waffen damit schärfer.",
      ]),
      "  3. Lege das Skript für dein Spiel zu deinen Items und trage es in Gothic.src",
      "     ein, nach den Konstanten und Klassen. G1 ist Gothic 1, G2 ist Gothic II.",
      "  4. Parse die Skripte neu. Das Spiel konvertiert Modelle und Texturen, sobald",
      "     es sie zum ersten Mal zeigt.",
      `  5. Zum Testen in der Konsole eingeben:  insert ${example}`,
    ],
  },
};
