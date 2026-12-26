// Converts the models of the pack and the texture of the hooked hilts for both games, so that the games do not have to do it.
// Run from the main folder, after build_pack.py:  node kit/convert_pack.mjs
//
// It uses the same code as the sword builder. The tests compare it with files that the games converted themselves.

import { mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { writeConvertedModel } from "../builder/source/converted_model.js";
import { averageColour, writeConvertedTexture } from "../builder/source/converted_texture.js";
import { toGameDirection } from "../builder/source/model_file.js";
import { readModel } from "./read_model.mjs";
import { readTexture } from "./read_texture.mjs";

const hilts = readTexture(readFileSync(new URL("../pack/Textures/ROHSTAHL_HILTS.TGA", import.meta.url)));

/** What the games write into the models about the textures: the size and the average colour. */
const SHEET_FACTS = {
  ROHSTAHL_BLADES: { width: 1024, height: 1024, colour: [124, 127, 125] },
  ROHSTAHL_HILTS: { width: hilts.width, height: hilts.height, colour: averageColour(hilts) },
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

function convertPack() {
  const meshes = new URL("../pack/Meshes/", import.meta.url);
  const names = readdirSync(meshes).filter((name) => name.endsWith(".3DS"));
  for (const game of [1, 2]) {
    const folder = new URL(`../pack/Compiled/Gothic${game}/`, import.meta.url);
    mkdirSync(folder, { recursive: true });
    for (const old of readdirSync(folder)) if (old.endsWith(".MRM")) rmSync(new URL(old, folder));
    for (const name of names) {
      writeFileSync(new URL(name.toUpperCase().replace(/3DS$/, "MRM"), folder), convert(readFileSync(new URL(name, meshes)), game));
    }
    writeFileSync(new URL("ROHSTAHL_HILTS-C.TEX", folder), writeConvertedTexture(hilts));
  }
  console.log(`Done: ${names.length} models for both games`);
}

if (process.argv[1]?.endsWith("convert_pack.mjs")) convertPack();
