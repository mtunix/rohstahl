// Collects the files of one or more swords for modders: models, textures, item scripts and a README.

import { toItemName, toWindowsText, writeItemScript } from "./item_script.js";
import { writeModelFile } from "./model_file.js";
import { writeModderReadme } from "./readme.js";
import { OWN, buildSword } from "./sword.js";

/**
 * Returns paths and contents (Uint8Array).
 *
 * `title` names the script files. `writeTexture` gives the .TGA file of a sheet. `sharperSheets` lists textures
 * of the games that there is in a sharper version. `address` is where the builder is on the web, if it is there.
 */
export function collectFiles(swords, { data, title, writeTexture, sharperSheets = [], address = null, language = "en" }) {
  const files = {};
  const sheets = new Set();
  for (const { name, design } of swords) {
    const itemName = toItemName(name);
    const triangles = buildSword(design, data);
    files[`Meshes/${itemName}.3DS`] = writeModelFile(itemName, triangles);
    for (const { sheet } of triangles) sheets.add(sheet);
  }

  const inTheGames = [...sheets].filter((sheet) => data.sheetsInTheGames.includes(sheet));
  const sharper = inTheGames.filter((sheet) => sharperSheets.includes(sheet));
  for (const sheet of sheets) {
    if (!inTheGames.includes(sheet)) files[`Textures/${sheet}.TGA`] = writeTexture(sheet);
  }
  for (const sheet of sharper) files[`Optional/Textures/${sheet}.TGA`] = writeTexture(sheet);

  for (const game of [1, 2]) {
    files[`Scripts/${title}_G${game}.d`] = toWindowsText(swords.map((sword) => writeSwordScript(sword, game)).join("\r\n"));
  }
  files["README.txt"] = writeModderReadme(swords, { sheetsInTheGames: inTheGames, sharperSheets: sharper, address, language });
  return files;
}

/** The item script of one sword. */
export function writeSwordScript({ name, design, stats }, game) {
  const itemName = toItemName(name);
  return writeItemScript({
    name: name || itemName,
    itemName,
    twoHanded: design.gripLength === "two-hand",
    stats: stats[game],
    parts: [design.blade, design.guard, design.wrapping === OWN ? design.gripShape : design.wrapping, design.pommel].join(" / "),
    game,
  });
}
