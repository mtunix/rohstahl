// Writes the models of the newer swords, then converts all models and our own textures of the pack for both games,
// so that the games do not have to do it. Run from the main folder, after build_pack.py, build_pack_textures.py
// and build_builder.py:  node kit/convert_pack.mjs
//
// It uses the same code as the sword builder. The tests compare it with files that the games converted themselves.

import { mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { writeConvertedModel } from "../builder/source/converted_model.js";
import { averageColour, writeConvertedTexture } from "../builder/source/converted_texture.js";
import { toGameDirection, writeModelFile } from "../builder/source/model_file.js";
import { buildSword } from "../builder/source/sword.js";
import { readModel } from "./read_model.mjs";
import { readTexture } from "./read_texture.mjs";

const TEXTURES = new URL("../pack/Textures/", import.meta.url);
const MESHES = new URL("../pack/Meshes/", import.meta.url);

/** Our own textures. The converted blade texture comes from the games themselves. */
export const ownTextures = Object.fromEntries(
  readdirSync(TEXTURES)
    .filter((name) => /^ROHSTAHL_.*\.TGA$/.test(name) && name !== "ROHSTAHL_BLADES.TGA")
    .map((name) => [name.replace(".TGA", ""), readTexture(readFileSync(new URL(name, TEXTURES)))]),
);

/** What the games write into the models about the textures: the size and the average colour. */
const SHEET_FACTS = {
  ROHSTAHL_BLADES: { width: 1024, height: 1024, colour: [124, 127, 125] },
  ...Object.fromEntries(
    Object.entries(ownTextures).map(([sheet, picture]) => [sheet, { width: picture.width, height: picture.height, colour: averageColour(picture) }]),
  ),
  ITMELEEREST: { width: 512, height: 512, colour: [65, 56, 49] }, // all other hilts, in both games
};

/** Triangles as the builder makes them: with the directions of the kit and v running down. */
export function trianglesOf({ corners, texture, faces, sheets }) {
  return faces.map((face, i) => ({
    sheet: sheets[i].replace(/\.TGA$/i, ""),
    points: face.map((corner) => toGameDirection(corners[corner])), // the same step leads back
    texture: face.map((corner) => [texture[corner][0], 1 - texture[corner][1]]),
  }));
}

export function convert(modelFile, game) {
  return writeConvertedModel(trianglesOf(readModel(modelFile)), SHEET_FACTS, game);
}

/** The same name as in the item scripts of the kit, for example ItMw_RS_VipersBite. */
export const itemNameInPack = (name) => "ItMw_RS_" + name.replace(/[^A-Za-z]/g, "");

/** The newer swords are finished shapes, so their models do not need Blender. */
function writeNewerModels() {
  const page = readFileSync(new URL("../builder/index.html", import.meta.url), "utf-8");
  const data = JSON.parse(page.match(/^const DATA = (.*);$/m)[1]);
  for (const { name, design } of data.swords.filter((sword) => sword.new)) {
    const itemName = itemNameInPack(name);
    writeFileSync(new URL(`${itemName}.3DS`, MESHES), writeModelFile(itemName, buildSword(design, data)));
  }
}

function convertPack() {
  writeNewerModels();
  const names = readdirSync(MESHES).filter((name) => name.endsWith(".3DS"));
  for (const game of [1, 2]) {
    const folder = new URL(`../pack/Compiled/Gothic${game}/`, import.meta.url);
    mkdirSync(folder, { recursive: true });
    for (const old of readdirSync(folder)) if (old !== "ROHSTAHL_BLADES-C.TEX") rmSync(new URL(old, folder));
    for (const name of names) {
      writeFileSync(new URL(name.toUpperCase().replace(/3DS$/, "MRM"), folder), convert(readFileSync(new URL(name, MESHES)), game));
    }
    for (const [sheet, picture] of Object.entries(ownTextures)) {
      writeFileSync(new URL(`${sheet}-C.TEX`, folder), writeConvertedTexture(picture));
    }
  }
  console.log(`Done: ${names.length} models and ${Object.keys(ownTextures).length} textures for both games`);
}

if (process.argv[1]?.endsWith("convert_pack.mjs")) convertPack();
