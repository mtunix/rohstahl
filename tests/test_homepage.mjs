// Checks the homepage. Run from the main folder:  node --test tests/test_homepage.mjs
// HOMEPAGE=<file> checks another one than index.html, BUILDER_PAGE=<file> compares it with another builder.

import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { GERMAN } from "../builder/source/german.js";
import { GERMAN_NAMES } from "../builder/source/german_names.js";
import { readLink } from "../builder/source/link.js";
import "../homepage/source/german.js"; // adds its texts to GERMAN

const inRepository = (path) => fileURLToPath(new URL(`../${path}`, import.meta.url));
const homepagePath = resolve(process.env.HOMEPAGE ?? inRepository("index.html"));
const homepage = readFileSync(homepagePath, "utf-8");
const builder = readFileSync(process.env.BUILDER_PAGE ?? inRepository("builder/index.html"), "utf-8");
const page = JSON.parse(homepage.match(/^const PAGE = (.*);$/m)[1]);
const data = JSON.parse(builder.match(/^const DATA = (.*);$/m)[1]);
const isThere = (address) => existsSync(resolve(dirname(homepagePath), address.split("#")[0]));

test("all finished swords of the builder are shown as they are", () => {
  assert.deepEqual(page.swords.map(({ name }) => name), data.swords.map(({ name }) => name), "build the homepage again");
  for (const [i, sword] of page.swords.entries()) {
    const { design, gothic1, gothic2, styles } = data.swords[i];
    assert.deepEqual([sword.design, sword.gothic1, sword.gothic2, sword.styles], [design, gothic1, gothic2, styles], sword.name);
  }
});

test("the links open the same sword in the builder", () => {
  for (const entry of [...page.swords, ...page.variants]) {
    for (const [language, name] of [["en", entry.name], ["de", entry.german]]) {
      const opened = readLink(`${entry.links[language]}&lang=${language}`, data, "Viper's Bite");
      assert.equal(opened.name, name);
      for (const [key, value] of Object.entries(entry.design)) {
        if (key === "bladeLength") assert.ok(Math.abs(opened.design[key] - value) < 0.01, name);
        else assert.equal(opened.design[key], value, `${name}: ${key}`);
      }
    }
  }
});

test("all pictures and pages are there", () => {
  for (const { file } of [...page.swords, ...page.variants]) {
    for (const view of ["wall", "side"]) assert.ok(isThere(`${page.pictures}/${file}-${view}.webp`), `${file}-${view}`);
  }
  const html = homepage.replace(/<(style|script)>.*?<\/\1>/gs, "");
  const addresses = [...html.matchAll(/(?:src|href)="([^"#][^"]*)"/g)].map((match) => match[1]);
  assert.ok(addresses.length > 5);
  const isElsewhere = (address) => /^(https|data):/.test(address); // online, or part of the page like the icon
  assert.deepEqual(addresses.filter((address) => !isElsewhere(address) && !isThere(address)), []);
  assert.ok(existsSync(inRepository("homepage/preview.jpg")), "the picture for links to the page");
});

test("every text has a German one", () => {
  const html = homepage.replace(/<(style|script)>.*?<\/\1>/gs, "").replace(/<!--.*?-->/gs, "");
  const code = readFileSync(inRepository("homepage/source/main.js"), "utf-8");
  const texts = [...html.matchAll(/>([^<>]+)</g)].map((match) => match[1].trim()).filter((text) => /[A-Za-z]/.test(text));
  texts.push(...[...html.matchAll(/ aria-label="([^"]*)"/g)].map((match) => match[1]));
  texts.push(...[...code.matchAll(/translate\(\s*"([^"]+)"/g)].map((match) => match[1]));
  texts.push(...[...code.matchAll(/(?:label|""|temple|wild|dark|ornate|worn|plain): "([^"]+)"/g)].map((match) => match[1]));
  texts.push(...["One hand", "Hand and a half", "Two hands", "Damage", "Strength needed", "Value"]);
  const missing = [...new Set(texts)].filter((text) => text !== "Rohstahl" && !(text in GERMAN));
  assert.deepEqual(missing, []);

  const names = [...page.swords, ...page.variants].flatMap(({ design }) => [design.blade, design.guard, design.pommel, design.wrapping === "own" ? design.gripShape : design.wrapping.replace("original ", "")]);
  assert.deepEqual(names.filter((name) => !(name in GERMAN_NAMES)), []);
});

test("nothing of the games is in the public pictures", { skip: Boolean(process.env.HOMEPAGE) }, () => {
  assert.ok(!data.sheets.includes("ITMELEEREST"));
  assert.ok(!homepage.includes("Taken from the games</span>"));
});
