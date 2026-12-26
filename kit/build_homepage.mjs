// Puts the homepage together. Run from the main folder, after build_builder.py and build_pictures.py:
//
//   node kit/build_homepage.mjs
//
// For a private page with the hilts as in the games, see homepage/README.md.

import { copyFileSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";
import { toLink } from "../builder/source/link.js";
import { findByName } from "../builder/source/sword.js";
import { measure } from "./measure.mjs";

const REPOSITORY = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const SOURCE = join(REPOSITORY, "homepage/source");
const MODULES = ["builder/source/german.js", "homepage/source/german.js", "builder/source/german_names.js", "builder/source/language.js", "homepage/source/drawing.js", "homepage/source/main.js"];

const { values: options } = parseArgs({
  options: {
    builder: { type: "string", default: join(REPOSITORY, "builder/index.html") }, // the page to take the swords from
    "builder-address": { type: "string", default: "builder/index.html" }, // as seen from the homepage
    pictures: { type: "string", default: "homepage/pictures" }, // as seen from the homepage
    private: { type: "boolean", default: false }, // the hilts show the texture of the games
    output: { type: "string", default: join(REPOSITORY, "index.html") },
  },
});
const read = (path) => readFileSync(path, "utf-8");
const pictureFolder = join(dirname(resolve(options.output)), options.pictures);

/** Width and height from the start of a WebP picture with transparency. */
function sizeOf(path) {
  const start = readFileSync(path).subarray(0, 30);
  if (start.toString("latin1", 12, 16) !== "VP8X") throw new Error(`${path} is not a WebP picture with transparency`);
  return { width: start.readUIntLE(24, 3) + 1, height: start.readUIntLE(27, 3) + 1 };
}

const toFileName = (name) => name.toLowerCase().replaceAll("'", "").replaceAll(" ", "-");

function describe(entry, stats, data) {
  const { name, german, design } = entry;
  const file = toFileName(name);
  const measures = measure(design, data);
  return {
    name, german, design, file,
    measures,
    length: Math.round(measures.end + measures.tip),
    links: { en: toLink({ name, design, stats }), de: toLink({ name: german, design, stats }) },
    sizes: Object.fromEntries(["wall", "side"].map((view) => [view, sizeOf(join(pictureFolder, `${file}-${view}.webp`))])),
  };
}

function collect() {
  const data = JSON.parse(read(options.builder).match(/^const DATA = (.*);$/m)[1]);
  const swords = data.swords.map((sword) => ({
    ...describe(sword, { 1: sword.gothic1, 2: sword.gothic2 }, data),
    isNew: Boolean(sword.new),
    styles: sword.styles,
    gothic1: sword.gothic1,
    gothic2: sword.gothic2,
  }));
  const { gothic1, gothic2 } = findByName(data.swords, "Lakeside Longsword"); // about as long as the examples
  const variants = JSON.parse(read(join(REPOSITORY, "homepage/variants.json")));
  return {
    swords,
    variants: variants.map((variant) => describe(variant, { 1: gothic1, 2: gothic2 }, data)),
    partCounts: {
      blades: data.blades.length, guards: data.guards.length, grips: Object.keys(data.grips).length, pommels: data.pommels.length,
    },
    pictures: options.pictures,
    builder: options["builder-address"],
  };
}

/** All modules share one script in the page, so `import` and `export` are not needed. */
const withoutModules = (code) => code.replace(/^import [^;]*;\n/gm, "").replace(/^export /gm, "");

const page = JSON.stringify(collect()).replaceAll("<", "\\u003c");
const script = [`const PAGE = ${page};`, ...MODULES.map((path) => withoutModules(read(join(REPOSITORY, path))))].join("\n");
const font = readFileSync(join(REPOSITORY, "builder/source/font/heading.woff2")).toString("base64");
const icon = readFileSync(join(REPOSITORY, "builder/source/icon.png")).toString("base64");
const style = read(join(SOURCE, "style.css")).replace("FONT", `data:font/woff2;base64,${font}`);

for (const picture of ["gothic1.jpg", "gothic2.jpg"]) {
  copyFileSync(join(REPOSITORY, "docs", picture), join(pictureFolder, picture));
}
const html = read(join(SOURCE, "page.html"))
  .replaceAll("BUILDER", options["builder-address"])
  .replaceAll("PICTURES", options.pictures)
  .replace("<!-- HILTS -->", () => read(join(SOURCE, options.private ? "hilts_private.html" : "hilts_public.html")).trim())
  .replace("ICON", `data:image/png;base64,${icon}`)
  .replace("/* STYLE */", () => style)
  .replace("/* SCRIPT */", () => script);
writeFileSync(options.output, html);
console.log(`Done: ${options.output} (${Math.round(html.length / 1024)} KB)`);
