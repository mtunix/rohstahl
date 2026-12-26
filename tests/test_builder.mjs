// Checks the model files of the sword builder. Run from the main folder:  node --test tests/test_builder.mjs

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { buildBlade, buildGrip, buildGuard, buildPommel, buildSword, gripPart, surfacesFor } from "../builder/source/sword.js";
import { writeModelFile } from "../builder/source/model_file.js";
import { Collection } from "../builder/source/collection.js";
import { readLink, startFrom, toLink } from "../builder/source/link.js";
import { collectFiles } from "../builder/source/package.js";
import { toItemName, toWindowsText, writeItemScript } from "../builder/source/item_script.js";
import { itemNameInPack } from "../kit/convert_pack.mjs";
import { readModel } from "../kit/read_model.mjs";

// Another page can be checked with:  BUILDER_PAGE=/path/to/page.html node --test tests/test_builder.mjs
const page = readFileSync(process.env.BUILDER_PAGE ?? new URL("../builder/index.html", import.meta.url), "utf-8");
const data = JSON.parse(page.match(/^const DATA = (.*);$/m)[1]);
const imagesIn = (name) => Object.fromEntries([...page.matchAll(new RegExp(`^${name}\\["(\\w+)"\\] = "(.*)";$`, "gm"))].map((match) => match.slice(1)));
const pack = (path) => readFileSync(new URL(`../pack/${path}`, import.meta.url));

/**
 * Number of triangles in `model` that have no partner in `other` with the same corners in the same direction.
 * With `sheet`, only the triangles on this texture count, and their positions on it must be the same, too.
 */
function countMissing(model, other, sheet) {
  const cornerOf = ({ corners, texture }) => (number) =>
    sheet ? [...corners[number], ...texture[number].map((value) => value * 20)] : corners[number];
  const triangles = (from) =>
    from.faces.filter((_, i) => !sheet || from.sheets[i] === sheet).map((face) => face.map(cornerOf(from)));
  const isNear = (a, b) => a.every((value, axis) => Math.abs(value - b[axis]) < 0.001); // cm
  const isSame = (a, b) => [0, 1, 2].some((shift) => a.every((corner, i) => isNear(corner, b[(i + shift) % 3])));
  const candidates = triangles(other);
  return triangles(model).filter((triangle) => !candidates.some((candidate) => isSame(triangle, candidate))).length;
}

for (const sword of data.swords) {
  test(`${sword.name} looks the same as in the pack`, () => {
    const itemName = itemNameInPack(sword.name);
    const built = readModel(Buffer.from(writeModelFile(itemName, buildSword(sword.design, data))));
    const expected = readModel(pack(`Meshes/${itemName}.3DS`));
    assert.equal(built.faces.length, expected.faces.length);
    assert.equal(countMissing(built, expected), 0);
    assert.equal(countMissing(expected, built), 0);

    const settledSheets = [...new Set(expected.sheets)].filter((sheet) => data.sheets.includes(sheet));
    assert.ok(settledSheets.length);
    for (const sheet of settledSheets) {
      assert.equal(countMissing(built, expected, sheet), 0, `different texture on ${sheet}`);
      assert.equal(countMissing(expected, built, sheet), 0, `different texture on ${sheet}`);
    }
  });
}

test("item scripts are the same as in the pack", () => {
  for (const game of [1, 2]) {
    const script = pack(`Scripts/Rohstahl_G${game}_EN.d`).toString("latin1");
    for (const sword of data.swords) {
      const itemName = itemNameInPack(sword.name);
      const twoHanded = sword.design.gripLength === "two-hand";
      const stats = sword[`gothic${game}`];
      const written = writeItemScript({ name: sword.name, itemName, twoHanded, stats, parts: "", game });
      const code = (text) => text.replace(/\r/g, "").split("\n").filter((line) => !line.startsWith("//")).join("\n").trim();
      assert.ok(code(script).includes(code(written)), sword.name);
    }
  }
});

// These have a blade of their own and a hilt made of parts of other new swords.
const BORROWED_HILT = ["Wolf Fang"];

test("the new swords can be built with their own textures", () => {
  const swords = data.swords.filter((sword) => sword.new);
  assert.ok(swords.length >= 6);
  for (const sword of swords) {
    checkTexture(sword.design);
    const sheets = new Set(buildSword(sword.design, data).map((triangle) => triangle.sheet));
    if (!BORROWED_HILT.includes(sword.name)) assert.equal(sheets.size, 1, `${sword.name} needs only one texture`);
    for (const sheet of sheets) assert.ok(data.sheets.includes(sheet), `${sheet} of ${sword.name}`);
  }
});

test("no side of a new part shows only a stretched line of its texture", () => {
  const areaOf = ([a, b, c]) => {
    const [u, v] = [b, c].map((point) => point.map((value, axis) => value - a[axis]));
    const [x, y, z] = [u[1] * (v[2] ?? 0) - (u[2] ?? 0) * v[1], (u[2] ?? 0) * v[0] - u[0] * (v[2] ?? 0), u[0] * v[1] - u[1] * v[0]];
    return Math.hypot(x, y, z) / 2;
  };
  const parts = {
    guards: (design) => buildGuard(design, data),
    pommels: (design) => buildPommel(design, data),
    blades: (design) => buildBlade(design, data).filter(({ points }) => points.every(([x]) => x < 0)), // the rest is in the guard
  };
  const hooks = data.pommels.filter((pommel) => pommel.own?.sheet === "ROHSTAHL_HILTS");
  const withHooks = hooks.map(({ name }) => ({ name, design: { ...data.swords[0].design, pommel: name, pommelSurface: "own" } }));
  for (const { name, design } of [...data.swords.filter((sword) => sword.new || sword.design.steel === "own"), ...withHooks]) {
    for (const [part, build] of Object.entries(parts)) {
      const stretched = build(design).filter(({ points, texture }) => areaOf(points) > 0.05 && areaOf(texture) < 1e-7);
      assert.equal(stretched.length, 0, `${part} of ${name}`);
    }
  }
});

test("the hooked hilts look the same in one piece and on every grip length", () => {
  const { design } = data.swords.find((sword) => sword.name === "Poacher's Bend");
  assert.deepEqual([design.gripShape, design.pommel], ["Wound antler", "Antler hook"]);
  const hooked = Object.entries(data.grips).filter(([, grip]) => grip.own?.sheet === "ROHSTAHL_HILTS");
  assert.equal(hooked.length, 6);
  for (const [gripShape, grip] of hooked) {
    assert.ok(data.surfaces.some((surface) => surface.name === grip.similar && surface.kind === "wrapping"), grip.similar);
    for (const [gripLength, end] of Object.entries(data.gripLengths)) {
      const triangles = buildGrip({ ...design, gripShape, gripLength }, data);
      assert.ok(triangles.every(({ sheet }) => sheet === "ROHSTAHL_HILTS"));
      const farthest = Math.max(...triangles.flatMap(({ points }) => points.map(([x]) => x)));
      assert.ok(Math.abs(farthest - end) < 0.001, `${gripShape} reaches the pommel (${gripLength})`);
    }
  }
});

test("all textures are there in high-res, twice as large as the classic ones", () => {
  const sizeOf = (address) => {
    const picture = Buffer.from(address.split(",")[1], "base64");
    if (address.startsWith("data:image/png")) return [picture.readUInt32BE(16), picture.readUInt32BE(20)];
    assert.equal(picture.toString("latin1", 12, 16), "VP8L", "a WebP picture without loss");
    const lengths = picture.readUInt32LE(21); // 14 bits each, one less than the real length
    return [(lengths & 0x3fff) + 1, ((lengths >> 14) & 0x3fff) + 1];
  };
  const classic = imagesIn("SHEET_IMAGES");
  const highRes = imagesIn("HIGH_RES_SHEET_IMAGES");
  const own = data.sheets.filter((sheet) => !data.sheetsInTheGames.includes(sheet));
  assert.deepEqual(Object.keys(classic).sort(), [...data.sheets].sort());
  const mayBeMissing = data.sheetsInTheGames;
  assert.deepEqual(data.sheets.filter((sheet) => !(sheet in highRes) && !mayBeMissing.includes(sheet)), []);
  for (const sheet of own) {
    assert.deepEqual(sizeOf(classic[sheet]).map((length) => length * 2), sizeOf(highRes[sheet]), sheet);
  }
});

test("every name belongs to one thing only", () => {
  for (const list of ["surfaces", "blades", "guards", "pommels", "swords"]) {
    const names = data[list].map((entry) => entry.name);
    assert.deepEqual(names.filter((name, i) => names.indexOf(name) !== i), [], list);
  }
});

test("all parts face outwards", () => {
  for (const sword of data.swords) {
    const volume = buildSword(sword.design, data).reduce((sum, { points: [a, b, c] }) => {
      const cross = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
      return sum + cross[0] * c[0] + cross[1] * c[1] + cross[2] * c[2];
    }, 0);
    assert.ok(volume > 0, sword.name);
  }
});

test("every part takes every surface offered for it", () => {
  const start = data.swords[0].design;
  for (const blade of data.blades) {
    for (const surface of surfacesFor(blade, data)) {
      checkTexture({ ...start, blade: blade.name, bladeLength: blade.length, steel: surface.name });
    }
  }
  for (const gripShape of Object.keys(data.grips)) {
    for (const surface of surfacesFor(gripPart(gripShape, data), data)) {
      for (const gripLength of Object.keys(data.gripLengths)) {
        checkTexture({ ...start, gripShape, gripLength, wrapping: surface.name });
      }
    }
  }
  for (const guard of data.guards) {
    for (const surface of surfacesFor(guard, data)) {
      for (const gripLength of Object.keys(data.gripLengths)) {
        checkTexture({ ...start, gripLength, guard: guard.name, guardSurface: surface.name });
      }
    }
  }
  for (const pommel of data.pommels) {
    for (const surface of surfacesFor(pommel, data)) {
      checkTexture({ ...start, pommel: pommel.name, pommelSurface: surface.name });
    }
  }
});

function checkTexture(design) {
  for (const triangle of buildSword(design, data)) {
    assert.ok(triangle.texture.flat().every((value) => value >= 0 && value <= 1));
    assert.ok(triangle.points.flat().every(Number.isFinite));
  }
}

test("names become safe file names", () => {
  assert.equal(toItemName("Baronsäbel"), "ItMw_Baronsaebel");
  assert.equal(toItemName("  Old   blood! "), "ItMw_OldBlood");
  assert.equal(toItemName("../../x\"; y"), "ItMw_XY");
  assert.equal(toItemName("Меч"), "ItMw_MySword");
  assert.deepEqual([...toWindowsText("ä€")], [228, 63]);
});

const finishedSwords = data.swords.map((sword) => startFrom(sword.name, data));

test("a sword survives being turned into a link and back", () => {
  for (const sword of finishedSwords) assert.deepEqual(readLink(toLink(sword), data, "Sellsword"), sword);
  assert.equal(readLink("textures=high-res", data, "Sellsword"), null);
  const broken = readLink("blade=Nonsense&steel=x&bladeLength=9999&gothic1=a-b", data, "Sellsword");
  assert.equal(broken.design.blade, startFrom("Sellsword", data).design.blade);
  assert.equal(broken.design.bladeLength, 130);
});

test("all swords fit into one download", () => {
  const written = [];
  const writeTexture = (sheet) => {
    written.push(sheet);
    return new Uint8Array(1);
  };
  const files = collectFiles(finishedSwords, { data, title: "AllSwords", writeTexture });
  const paths = Object.keys(files);
  assert.equal(paths.filter((path) => path.startsWith("Meshes/")).length, finishedSwords.length);
  assert.equal(new Set(paths.map((path) => path.toUpperCase())).size, paths.length, "Windows would mix up two files");
  assert.equal(new Set(written).size, written.length, "every texture only once");

  // Every texture that a model asks for is there or in the games.
  for (const path of paths.filter((name) => name.startsWith("Meshes/"))) {
    for (const sheet of new Set(readModel(Buffer.from(files[path])).sheets)) {
      assert.ok(written.includes(sheet) || data.sheetsInTheGames.includes(sheet), `${sheet} for ${path}`);
    }
  }
  for (const game of [1, 2]) {
    const script = Buffer.from(files[`Scripts/AllSwords_G${game}.d`]).toString("latin1");
    const instances = [...script.matchAll(/^instance (\w+) \(C_Item\)/gm)].map((match) => match[1]);
    assert.deepEqual(instances, finishedSwords.map((sword) => toItemName(sword.name)));
    for (const name of instances) assert.ok(script.includes(`"${name}.3DS"`) && `Meshes/${name}.3DS` in files);
  }
});

test("the collection keeps swords apart and remembers them", () => {
  const saved = new Map();
  const storage = { getItem: (key) => saved.get(key) ?? null, setItem: (key, value) => saved.set(key, value) };
  const open = () => new Collection(data, "Sellsword", storage, "test");
  const collection = open();
  const first = collection.add(startFrom("Hewer", data));
  const changed = startFrom("Hewer", data);
  changed.design.bladeLength = 70;
  assert.equal(collection.add(changed).name, "Hewer 2");
  assert.equal(collection.add({ ...changed, name: "HEWER 2" }).name, "HEWER 3");
  assert.ok(collection.has(first));

  const other = open(); // a second window
  other.remove(first);
  assert.equal(collection.add(startFrom("Whisper", data)).name, "Whisper");
  assert.deepEqual(open().swords.map((sword) => sword.name), ["Hewer 2", "HEWER 3", "Whisper"]);

  const [second] = collection.swords;
  collection.add({ ...second, name: "Butcher" }, second);
  assert.deepEqual(open().swords.map((sword) => sword.name), ["Butcher", "HEWER 3", "Whisper"]);

  const unsaved = new Collection(data, "Sellsword", null, "test"); // saving is switched off
  unsaved.add(first);
  unsaved.add(second);
  assert.equal(unsaved.swords.length, 2);
});
