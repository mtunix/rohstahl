// Writes the finished swords and the examples of the homepage as triangles, for build_pictures.py.
// Run from the main folder:  node kit/export_models.mjs <builder page> <folder>
//
// The models and textures come from the builder page, so the pictures show what people see there.

import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { buildSword } from "../builder/source/sword.js";

const [pagePath, folder] = process.argv.slice(2);
const page = readFileSync(pagePath, "utf-8");
const data = JSON.parse(page.match(/^const DATA = (.*);$/m)[1]);
const variants = JSON.parse(readFileSync(new URL("../homepage/variants.json", import.meta.url), "utf-8"));

mkdirSync(folder, { recursive: true });
const imagesIn = (name) =>
  Object.fromEntries([...page.matchAll(new RegExp(`^${name}\\["(\\w+)"\\] = "(.*)";$`, "gm"))].map((match) => match.slice(1)));
const images = { ...imagesIn("SHEET_IMAGES"), ...imagesIn("HIGH_RES_SHEET_IMAGES") }; // high-res where there is a version
const files = {};
for (const [sheet, address] of Object.entries(images)) {
  const [, kind, content] = address.match(/^data:image\/(\w+);base64,(.*)$/);
  files[sheet] = `${sheet}.${kind}`;
  writeFileSync(join(folder, files[sheet]), Buffer.from(content, "base64"));
}
writeFileSync(join(folder, "textures.json"), JSON.stringify(files));

/** "Viper's Bite" -> "vipers-bite" */
const toFileName = (name) => name.toLowerCase().replaceAll("'", "").replaceAll(" ", "-");
const models = {};
for (const { name, design } of [...data.swords, ...variants]) models[toFileName(name)] = buildSword(design, data);
writeFileSync(join(folder, "models.json"), JSON.stringify(models));
console.log(`Done: ${Object.keys(models).length} models in ${folder}`);
