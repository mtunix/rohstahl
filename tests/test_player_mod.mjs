// Checks the download for players against files that the games converted themselves.
// Run from the main folder:  node --test tests/test_player_mod.mjs

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { writeConvertedModel } from "../builder/source/converted_model.js";
import { writeConvertedTexture } from "../builder/source/converted_texture.js";
import { toItemName } from "../builder/source/item_script.js";
import { startFrom } from "../builder/source/link.js";
import { MOD_NAME, collectPlayerFiles } from "../builder/source/player_mod.js";
import { buildSword } from "../builder/source/sword.js";
import { convert, itemNameInPack, ownTextures } from "../kit/convert_pack.mjs";

const page = readFileSync(process.env.BUILDER_PAGE ?? new URL("../builder/index.html", import.meta.url), "utf-8");
const data = JSON.parse(page.match(/^const DATA = (.*);$/m)[1]);
const pack = (path) => readFileSync(new URL(`../pack/${path}`, import.meta.url));

/** These files are older than the name Rohstahl, so they have other names. */
const convertedByTheGames = (sword, game) => {
  const name = `ITMW_NB_${sword.replace(/[^A-Za-z]/g, "")}`.toUpperCase();
  return readFileSync(new URL(`converted_by_the_games/Gothic${game}/${name}.MRM`, import.meta.url));
};
// These got another blade, another grip or another rim on the pommel after the games had converted them.
const CHANGED = [
  "Eagle's Oath", "Stonecleft", "Poacher's Bend", "Tollman's Sabre", "Lakeside Longsword", "Night Watch", "Black Briar",
  "Gate Iron",
];

/** Reads the triangles back from a .MRM: material number and three corners of position, texture and direction. */
function readConvertedModel(file) {
  assert.equal(file.readUInt16LE(0), 0xb100);
  assert.equal(file.readUInt32LE(2) + 6 + 6, file.length, "the end follows right after the model");
  const start = 12;
  let at = start + file.readUInt32LE(8);
  const pieces = file[at];
  const positions = start + file.readUInt32LE(at + 1);
  at += 17;
  const triangles = [];
  for (let piece = 0; piece < pieces; piece++, at += 80) {
    const [faces, faceCount, corners] = [0, 4, 8].map((offset) => file.readUInt32LE(at + offset));
    for (let i = 0; i < faceCount * 3; i++) {
      const corner = start + corners + file.readUInt16LE(start + faces + i * 2) * 24;
      const numbers = (from, count) => Array.from({ length: count }, (_, k) => file.readFloatLE(from + k * 4));
      const position = numbers(positions + file.readUInt16LE(corner + 20) * 12, 3);
      if (i % 3 === 0) triangles.push([]);
      triangles.at(-1).push({ position, texture: numbers(corner + 12, 2), direction: numbers(corner, 3) });
    }
  }
  return triangles;
}

const factsFor = (triangles) =>
  Object.fromEntries(triangles.map(({ sheet }) => [sheet, { width: 512, height: 512, colour: [120, 110, 100] }]));

/** Compares two .MRM files: all triangles with their positions and shading. */
function assertSameModel(actual, expected, name) {
  const isNear = (a, b, limit) => a.every((value, i) => Math.abs(value - b[i]) < limit);
  const isSame = (a, b) =>
    [0, 1, 2].some((shift) =>
      a.every((corner, i) => {
        const other = b[(i + shift) % 3];
        return isNear(corner.position, other.position, 0.002) && isNear(corner.direction, other.direction, 0.02);
      }),
    );
  const triangles = readConvertedModel(actual);
  const others = readConvertedModel(expected);
  assert.equal(triangles.length, others.length, name);
  assert.equal(triangles.filter((triangle) => !others.some((other) => isSame(triangle, other))).length, 0, name);
}

test("models are the same as those converted by the games", () => {
  for (const sword of data.swords.filter((entry) => !entry.new && !CHANGED.includes(entry.name))) {
    const triangles = buildSword(sword.design, data);
    for (const game of [1, 2]) {
      const written = Buffer.from(writeConvertedModel(triangles, factsFor(triangles), game));
      assertSameModel(written, convertedByTheGames(sword.name, game), `${sword.name} in Gothic ${game}`);
    }
  }
});

test("the converted models in the pack are up to date", () => {
  for (const { name, new: isNew } of data.swords) {
    const itemName = itemNameInPack(name);
    for (const game of [1, 2]) {
      const inPack = pack(`Compiled/Gothic${game}/${itemName.toUpperCase()}.MRM`);
      assert.deepEqual(inPack, Buffer.from(convert(pack(`Meshes/${itemName}.3DS`), game)), `run kit/convert_pack.mjs: ${name}`);
      if (!isNew && !CHANGED.includes(name)) assertSameModel(inPack, convertedByTheGames(name, game), `${name} in Gothic ${game}`);
    }
  }
});

test("the converted textures in the pack are up to date", () => {
  assert.equal(Object.keys(ownTextures).length, 1 + data.blades.filter((blade) => blade.own).length); // 1 for the hooked hilts
  for (const [sheet, picture] of Object.entries(ownTextures)) {
    const expected = Buffer.from(writeConvertedTexture(picture));
    for (const game of [1, 2]) assert.deepEqual(pack(`Compiled/Gothic${game}/${sheet}-C.TEX`), expected, `run kit/convert_pack.mjs: ${sheet}`);
  }
});

test("the start and the materials of a model have the form the games write", () => {
  const { design } = data.swords.find((sword) => sword.name === "Sellsword");
  const triangles = buildSword(design, data);
  for (const game of [1, 2]) {
    const written = Buffer.from(writeConvertedModel(triangles, factsFor(triangles), game));
    const expected = convertedByTheGames("Sellsword", game);
    assert.equal(written.readUInt16LE(6), expected.readUInt16LE(6), "version");
    /** What follows the texture size of the first material, without the direction of a still texture. */
    const restOf = (file) => {
      const rest = file.subarray(file.indexOf("zCMaterial")).toString("latin1");
      return rest.slice(rest.search(/\d+ \d+\0/)).replace(/^\d+ \d+\0/, "").replace("9.9999997e-005 0", "0 0").slice(0, game === 1 ? 21 : 43);
    };
    assert.equal(restOf(written), restOf(expected));
  }
});

test("textures keep their colours", () => {
  const [width, height] = [64, 32];
  const pixels = new Uint8ClampedArray(width * height * 4);
  for (let i = 0; i < width * height; i++) pixels.set([(i % width) * 4, 90 + (i >> 6) * 2, 200 - (i % width) * 2, 255], i * 4);
  const file = Buffer.from(writeConvertedTexture({ width, height, data: pixels }));

  const heading = pack("Compiled/Gothic2/ROHSTAHL_BLADES-C.TEX");
  assert.deepEqual(file.subarray(0, 12), heading.subarray(0, 12), "name, version and format");
  assert.deepEqual([12, 16, 20].map((at) => file.readUInt32LE(at)), [64, 32, 3]);
  assert.equal(file.length, 36 + (64 * 32 + 32 * 16 + 16 * 8) / 2);

  // The largest picture comes last.
  const start = file.length - (width * height) / 2;
  const toColour = (value) => [(value >> 11) * (255 / 31), ((value >> 5) & 63) * (255 / 63), (value & 31) * (255 / 31)];
  let largest = 0;
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const block = start + ((y >> 2) * (width / 4) + (x >> 2)) * 8;
      const [from, to] = [file.readUInt16LE(block), file.readUInt16LE(block + 2)];
      assert.ok(from >= to, "no see-through pixels");
      const step = (file[block + 4 + (y & 3)] >> ((x & 3) * 2)) & 3;
      const share = [1, 0, 2 / 3, 1 / 3][step];
      toColour(from).forEach((value, part) => {
        const shown = value * share + toColour(to)[part] * (1 - share);
        largest = Math.max(largest, Math.abs(shown - pixels[(y * width + x) * 4 + part]));
      });
    }
  }
  assert.ok(largest < 12, `differs by ${largest}`);
});

/** Reads all files of an archive: path -> bytes. */
function readArchive(file) {
  assert.equal(file.toString("latin1", 256, 268), "PSVDSC_V2.00");
  const files = {};
  const readFolder = (number, path) => {
    for (let isLast = false; !isLast; number++) {
      const at = file.readUInt32LE(288) + number * 80;
      const name = file.toString("latin1", at, at + 64).trimEnd();
      const [place, size, type] = [64, 68, 72].map((offset) => file.readUInt32LE(at + offset));
      if (type >= 0x80000000) readFolder(place, `${path}${name}/`);
      else files[path + name] = file.subarray(place, place + size);
      isLast = (type & 0x40000000) !== 0;
    }
  };
  readFolder(0, "");
  assert.equal(Object.keys(files).length, file.readUInt32LE(276));
  return files;
}

test("the archives have everything the swords need", async () => {
  const swords = data.swords.map((sword) => startFrom(sword.name, data, "de"));
  const picture = { width: 16, height: 16, data: new Uint8ClampedArray(16 * 16 * 4).fill(99) };
  const download = await collectPlayerFiles(swords, { data, pictureOf: () => picture, language: "de" });
  assert.deepEqual(Object.keys(download), [1, 2].map((game) => `Gothic ${game}/Data/${MOD_NAME}.vdf`).concat("README.txt"));
  assert.match(MOD_NAME, /^[A-Za-z][A-Za-z0-9]*$/, "Ninja allows no other names");

  for (const game of [1, 2]) {
    const files = readArchive(Buffer.from(download[`Gothic ${game}/Data/${MOD_NAME}.vdf`]));
    const scripts = `NINJA/${MOD_NAME.toUpperCase()}`;
    const listed = files[`${scripts}/CONTENT_G${game}.SRC`].toString().trim().split("\r\n");
    const script = listed.map((name) => files[`${scripts}/${name.toUpperCase()}`].toString("latin1")).join("");
    for (const sword of swords) {
      const itemName = toItemName(sword.name);
      assert.ok(script.includes(`instance ${itemName} (C_Item)`), itemName);
      assert.ok(script.includes(`CreateInvItem(self, ${itemName});`), itemName);
      assert.ok(`_WORK/DATA/MESHES/_COMPILED/${itemName.toUpperCase()}.MRM` in files, itemName);
      for (const { sheet } of buildSword(sword.design, data)) {
        assert.ok(data.sheetsInTheGames.includes(sheet) || `_WORK/DATA/TEXTURES/_COMPILED/${sheet}-C.TEX` in files, sheet);
      }
    }
    // Texts in German must arrive in the Windows encoding.
    assert.ok(script.includes('"Salzsäbel"'));
  }
});
