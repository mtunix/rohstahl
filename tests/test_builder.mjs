// Checks the model files of the sword builder. Run from the main folder:  node --test tests/test_builder.mjs

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { buildSword, surfacesFor } from "../builder/source/sword.js";
import { writeModelFile } from "../builder/source/model_file.js";
import { toItemName, toWindowsText, writeItemScript } from "../builder/source/item_script.js";

const page = readFileSync(new URL("../builder/index.html", import.meta.url), "utf-8");
const data = JSON.parse(page.match(/^const DATA = (.*);$/m)[1]);
const pack = (path) => readFileSync(new URL(`../pack/${path}`, import.meta.url));
const itemNameInPack = (name) => "ItMw_NB_" + name.replace(/[^A-Za-z]/g, "");

/** Reads corners and faces back from a .3DS file. */
function readModel(file) {
  const model = {};
  const nested = new Set([0x4d4d, 0x3d3d, 0x4100]);
  const read = (from, to) => {
    for (let at = from; at < to; ) {
      const type = file.readUInt16LE(at);
      const end = at + file.readUInt32LE(at + 2);
      const start = at + 6;
      if (nested.has(type)) read(start, end);
      if (type === 0x4000) read(file.indexOf(0, start) + 1, end);
      if (type === 0x4110) {
        model.corners = Array.from({ length: file.readUInt16LE(start) }, (_, i) =>
          [0, 4, 8].map((offset) => file.readFloatLE(start + 2 + i * 12 + offset)),
        );
      }
      if (type === 0x4120) {
        model.faces = Array.from({ length: file.readUInt16LE(start) }, (_, i) =>
          [0, 2, 4].map((offset) => file.readUInt16LE(start + 2 + i * 8 + offset)),
        );
      }
      assert.ok(end > at && end <= to, "blocks must lie inside each other");
      at = end;
    }
  };
  read(0, file.length);
  return model;
}

/** Number of triangles in `model` that have no partner in `other` with the same corners in the same direction. */
function countMissing(model, other) {
  const triangles = ({ corners, faces }) => faces.map((face) => face.map((number) => corners[number]));
  const isNear = (a, b) => a.every((value, axis) => Math.abs(value - b[axis]) < 0.001); // cm
  const isSame = (a, b) => [0, 1, 2].some((shift) => a.every((corner, i) => isNear(corner, b[(i + shift) % 3])));
  const candidates = triangles(other);
  return triangles(model).filter((triangle) => !candidates.some((candidate) => isSame(triangle, candidate))).length;
}

for (const sword of data.swords) {
  test(`${sword.name} has the same shape as in the pack`, () => {
    const itemName = itemNameInPack(sword.name);
    const built = readModel(Buffer.from(writeModelFile(itemName, buildSword(sword.design, data))));
    const expected = readModel(pack(`Meshes/${itemName}.3DS`));
    assert.equal(built.faces.length, expected.faces.length);
    assert.equal(countMissing(built, expected), 0);
    assert.equal(countMissing(expected, built), 0);
  });
}

test("item scripts are the same as in the pack", () => {
  for (const game of [1, 2]) {
    const script = pack(`Scripts/NB_Swords_G${game}_EN.d`).toString("latin1");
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

test("every part takes every surface offered for it", () => {
  const start = data.swords[0].design;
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
