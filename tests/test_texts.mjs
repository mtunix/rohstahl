// Checks that everything has a German text and a style. Run from the main folder:  node --test tests/test_texts.mjs

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { GERMAN } from "../builder/source/german.js";
import { GERMAN_NAMES } from "../builder/source/german_names.js";
import { preferredLanguage, translate, translateName, useLanguage } from "../builder/source/language.js";

const page = readFileSync(process.env.BUILDER_PAGE ?? new URL("../builder/index.html", import.meta.url), "utf-8");
const data = JSON.parse(page.match(/^const DATA = (.*);$/m)[1]);
const source = (name) => readFileSync(new URL(`../builder/source/${name}`, import.meta.url), "utf-8");

test("every text of the page has a German one", () => {
  const html = source("page.html").replace(/<(style|script)>.*?<\/\1>/gs, "");
  const texts = [...html.matchAll(/>([^<>]+)</g)].map((match) => match[1].trim()).filter(Boolean);
  for (const attribute of ["aria-label", "title", "placeholder"]) {
    texts.push(...[...html.matchAll(new RegExp(` ${attribute}="([^"]*)"`, "g"))].map((match) => match[1]));
  }
  const code = source("main.js");
  texts.push(...[...code.matchAll(/translate\("([^"]+)"/g)].map((match) => match[1]));
  texts.push(...[...code.matchAll(/(?:label|title|all): "([^"]+)"/g)].map((match) => match[1]));
  for (const [, labels] of code.matchAll(/^const \w+_LABELS = \{([^}]+)\}/gm)) {
    texts.push(...[...labels.matchAll(/: "([^"]+)"/g)].map((match) => match[1]));
  }
  assert.ok(texts.length > 80);
  assert.deepEqual([...new Set(texts)].filter((text) => text !== "Rohstahl" && !(text in GERMAN)), []);

  const unused = Object.keys(GERMAN).filter((text) => !texts.includes(text) && !code.includes(`"${text}"`) && !source("viewer.js").includes(text));
  assert.deepEqual(unused, []);
});

test("German texts keep the places for values", () => {
  const placesIn = (text) => (text.match(/\{\w+\}/g) ?? []).sort();
  for (const [english, german] of Object.entries(GERMAN)) assert.deepEqual(placesIn(german), placesIn(english), english);
});

test("every shape, surface and sword has a German name", () => {
  const names = ["blades", "guards", "pommels", "surfaces"].flatMap((kind) => data[kind].map((entry) => entry.label ?? entry.name));
  assert.deepEqual([...names, ...Object.keys(data.grips)].filter((name) => !(name in GERMAN_NAMES)), []);
  assert.deepEqual(data.swords.filter((sword) => !sword.german), []);
});

test("the language can be chosen", () => {
  const storage = { getItem: () => "de" };
  assert.equal(preferredLanguage("lang=en&blade=x", storage, "de-DE"), "en");
  assert.equal(preferredLanguage("", storage, "en-GB"), "de");
  assert.equal(preferredLanguage("lang=toString", null, "de-AT"), "de");
  assert.equal(preferredLanguage("", null, "fr"), "en");
  useLanguage("de");
  assert.equal(translate("Download all {count}", { count: 41 }), "Alle 41 herunterladen");
  assert.equal(translateName("Sabre"), "Säbel");
  useLanguage("en");
  assert.equal(translate("Download all {count}", { count: 41 }), "Download all 41");
});

test("every shape has a style, and every style has enough to build a sword", () => {
  const grips = Object.entries(data.grips).map(([name, grip]) => ({ name, ...grip }));
  for (const [kind, shapes] of Object.entries({ blades: data.blades, guards: data.guards, pommels: data.pommels, grips })) {
    assert.deepEqual(shapes.filter(({ styles }) => !styles.length).map(({ name }) => name), [], kind);
    for (const style of data.styles) assert.ok(shapes.some(({ styles }) => styles.includes(style)), `${kind} for ${style}`);
  }
  for (const style of data.styles) {
    for (const kind of ["wrapping", "metal"]) {
      assert.ok(data.surfaces.some((surface) => surface.kind === kind && surface.styles.includes(style)), `${kind} for ${style}`);
    }
  }
});

test("the list of styles has no misspelt names", () => {
  const known = new Set([
    ...["blades", "guards", "pommels", "surfaces"].flatMap((kind) => data[kind].flatMap(({ name, label }) => [name, label])),
    ...Object.keys(data.grips),
  ]);
  const styles = readFileSync(new URL("../builder/styles.toml", import.meta.url), "utf-8").replace(/^#.*$/gm, "");
  assert.deepEqual([...styles.matchAll(/"([^"]+)"/g)].map((match) => match[1]).filter((name) => !known.has(name)), []);
});

test("the script only uses elements that are in the page", () => {
  const html = source("page.html");
  const ids = [...html.matchAll(/ id="([^"]+)"/g)].map((match) => match[1]);
  assert.equal(new Set(ids).size, ids.length, "every id is there only once");
  const used = [...source("main.js").matchAll(/\$\("([^"]+)"\)/g)].map((match) => match[1]);
  assert.ok(used.length > 50);
  assert.deepEqual([...new Set(used)].filter((id) => !ids.includes(id)), []);
  const lists = [...html.matchAll(/data-list="([^"]+)"/g)].map((match) => match[1]);
  assert.deepEqual(lists.filter((id) => !ids.includes(id)), []);
});
