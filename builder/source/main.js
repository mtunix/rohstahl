// The page: shows the choices, keeps the current design and downloads the sword.
/* global DATA, HIGH_RES_SHEET_IMAGES, loading */

import {
  OWN, buildBlade, buildGrip, buildGuard, buildPommel, buildSword, findByName, gripPart, lengthOf, surfacesFor,
} from "./sword.js";
import { Collection } from "./collection.js";
import { checkAcceleration, createPainter } from "./acceleration.js";
import { GAMES, toItemName } from "./item_script.js";
import {
  LANGUAGES, currentLanguage, preferredLanguage, readSetting, saveSetting, switchLanguage, translate, translateName, translatePage, useLanguage,
} from "./language.js";
import { clamp, firstWrapping, readLink, startFrom, toLink } from "./link.js";
import { collectFiles } from "./package.js";
import { MOD_NAME, collectPlayerFiles } from "./player_mod.js";
import { writeZip } from "./zip_file.js";
import { pixelsOf, writeTextureFile } from "./texture_file.js";
import { loadClassicImages, loadHighResImages } from "./textures.js";
import { Viewer } from "./viewer.js";

const GRIP_LENGTH_LABELS = { "one-hand": "One hand", "hand-and-a-half": "Hand and a half", "two-hand": "Two hands" };
const STAT_LABELS = { damage: "Damage", strength: "Strength needed", value: "Value", range: "Range" };
const GRIP_SHAPE_LABELS = { straight: "Straight", bottle: "Bottle", waisted: "Waisted", stick: "Stick" };
const STYLE_LABELS = {
  worn: "Worn", plain: "Plain", ornate: "Ornate", dark: "Dark", temple: "Jharkendar", wild: "Horn and marsh",
};
const HANDS = {
  one: { label: "One-handed", fitsBlade: ({ length }) => length < 85, gripLengths: ["one-hand"] },
  long: { label: "Long and two-handed", fitsBlade: ({ length }) => length >= 80, gripLengths: ["hand-and-a-half", "two-hand"] },
};
const FIRST_SWORD = "Viper's Bite";
const NINJA_ADDRESS = "https://github.com/szapp/Ninja/releases/latest";
const OWN_LABEL = "Its own texture";
const SURFACE_GROUPS = [
  { title: "Made for this shape", contains: (surface) => surface.name === OWN },
  { title: "As on the 25 swords", contains: (surface) => surface.group === "settled" },
  { title: "From the new swords", contains: (surface) => surface.new },
  { title: "More materials", contains: () => true },
];

const $ = (id) => document.getElementById(id);
const surfacesOfKind = (kind) => DATA.surfaces.filter((surface) => surface.kind === kind);

const filter = { hand: null, style: null }; // null shows everything
let storage = null; // where the browser keeps the collection and settings, if it does

let sword; // { name, design, stats: { 1: {...}, 2: {...} } }
let viewer;
let images; // the sheets in use, by name
let acceleration; // "full", "slow" or "none", see acceleration.js
let isHighRes = false; // the classic textures arrive first
let textureChange = Promise.resolve(); // the last change between them
let isTurning = false; // while somebody turns the sword
let camera; // takes the pictures of single parts
const shapePictures = []; // { image, take }: the pictures on the shape buttons and how to take them
let collection;
let opened = null; // the sword of the collection that is being changed
let swordPictures = new Map(); // by link, so that every sword has its picture taken only once

const MOST_PIXELS = 9e6; // of the 3D view, so that large screens stay quick

async function start() {
  try {
    storage = window.localStorage;
  } catch {
    // Switched off in this browser. Everything works without it, but nothing is remembered.
  }
  useLanguage(preferredLanguage(location.hash.slice(1), storage, navigator.language));
  document.title = translate(document.title);
  translatePage(document.documentElement);
  connectLanguage(); // first, so that it works whatever happens later
  try {
    await prepareBuilder();
  } catch (problem) {
    $("message").textContent = translate("The builder could not start: {problem}", { problem: problem.message });
  }
  loading.finish();
}

async function prepareBuilder() {
  images = await loadClassicImages((share) => loading.show(0.6 + 0.12 * share));
  acceleration = checkAcceleration(document.createElement("canvas"));
  viewer = createViewer($("picture"));
  showAccelerationNotice();
  await loading.reach(0.75);
  fillStartingPoints();
  const link = new URLSearchParams(location.hash.slice(1)); // read first, because update writes a new link
  sword = readAddress() ?? startFrom(FIRST_SWORD, DATA, currentLanguage());
  collection = openCollection();
  await drawChoices();
  drawFilter();
  connectControls(link.get("tab") ?? "blade");
  const wantsHighRes = (link.get("textures") ?? readSetting(storage, "textures")) !== "classic";
  if (wantsHighRes) useHighRes(true); // goes on in the background
  update();
}

function createViewer(canvas) {
  return new Viewer(canvas, images, createPainter(canvas, acceleration));
}

/** Tells people who draw without a graphics card how to change that. They can hide it for good. */
function showAccelerationNotice() {
  $("acceleration").hidden = acceleration === "full" || readSetting(storage, "acceleration-notice") === "hidden";
  $("hide-acceleration").addEventListener("click", () => {
    $("acceleration").hidden = true;
    saveSetting(storage, "acceleration-notice", "hidden");
  });
}

// --- textures ----------------------------------------------------------------------------------

/** Changes between the classic textures, which match the games, and the high-res ones. The button shows that it works. */
function useHighRes(wanted) {
  isHighRes = wanted;
  textureChange = textureChange.then(() => changeTextures(wanted)); // one after the other
  return textureChange;
}

async function changeTextures(wantsHighRes) {
  const button = $("high-res");
  button.setAttribute("aria-pressed", wantsHighRes);
  button.setAttribute("aria-busy", "true");
  button.disabled = true;
  writeAddress();
  await rest();
  try {
    images = await (wantsHighRes ? loadHighResImages() : loadClassicImages());
    viewer.useImages(images);
    viewer.draw();
    await redrawPictures();
  } catch (problem) {
    isHighRes = !wantsHighRes;
    button.setAttribute("aria-pressed", isHighRes);
    $("message").textContent = translate("The textures could not be loaded: {problem}", { problem: problem.message });
  }
  button.disabled = false;
  button.removeAttribute("aria-busy");
}

/** All small pictures of parts, materials and swords, with breaks so that the page can still be used. */
async function redrawPictures() {
  camera.useImages(images);
  for (const [i, { image, take }] of shapePictures.entries()) {
    if (i % 10 === 0) await rest();
    image.src = take();
  }
  drawFixedSurfaces();
  shownParts = {}; // so that update draws all other materials again
  swordPictures = new Map();
  update();
  showCollection();
}

// --- the current sword -------------------------------------------------------------------------

function change(changes) {
  Object.assign(sword.design, changes);
  if ("bladeLength" in changes || "gripLength" in changes) suggestRange();
  update();
}

/** Grips with their own texture are in one piece. Other shapes take over the material that looks like it. */
function changeGripShape(gripShape) {
  const { own } = DATA.grips[gripShape];
  if (own) {
    change({ gripShape, wrapping: OWN, secondWrapping: null, ring: null });
    return;
  }
  const { wrapping } = sword.design;
  change({ gripShape, wrapping: wrapping === OWN ? DATA.grips[sword.design.gripShape].similar : wrapping });
}

/** The games' own weapons reach about as far as they are long, in Gothic II a little less. */
function suggestRange() {
  const length = lengthOf(buildSword(sword.design, DATA));
  sword.stats[1].range = Math.round((length * 1.05) / 10) * 10;
  sword.stats[2].range = Math.round((length * 0.8) / 5) * 5;
}

/** A new sword by chance, but in one style. It keeps to the filter. */
function surprise() {
  const pick = (list) => list[Math.floor(Math.random() * list.length)];
  const style = filter.style ?? pick(DATA.styles);
  const hand = filter.hand ?? pick(Object.keys(HANDS));
  const inStyle = (list) => list.filter((entry) => entry.styles.includes(style));
  /** Usually the material that a part was designed with, sometimes another one of the style. */
  const surfaceOf = (part) => {
    const others = inStyle(surfacesFor(part, DATA).filter((surface) => surface.name !== OWN));
    return others.length && Math.random() < 0.25 ? pick(others).name : part.surface;
  };

  const blades = inStyle(DATA.blades);
  const blade = pick(blades.filter(HANDS[hand].fitsBlade)) ?? pick(blades);
  const bladeLength = HANDS[hand].fitsBlade(blade) ? blade.length : hand === "long" ? 90 : 75;
  const guard = pick(inStyle(DATA.guards));
  const pommel = pick(inStyle(DATA.pommels));
  const gripShape = pick(Object.keys(DATA.grips).filter((shape) => DATA.grips[shape].styles.includes(style)));
  const hasOwnTexture = Boolean(DATA.grips[gripShape].own);
  const wrapping = hasOwnTexture ? OWN : pick(inStyle(surfacesOfKind("wrapping"))).name;
  const isTwoHanded = hand === "long" && bladeLength >= 100;

  sword = structuredClone(sword);
  sword.design = {
    blade: blade.name,
    bladeLength: Math.round(bladeLength),
    steel: surfaceOf(blade),
    guard: guard.name,
    guardSurface: surfaceOf(guard),
    gripShape,
    gripLength: isTwoHanded ? "two-hand" : hand === "long" ? "hand-and-a-half" : "one-hand",
    wrapping,
    secondWrapping: isTwoHanded && !hasOwnTexture ? wrapping : null,
    ring: isTwoHanded && !hasOwnTexture ? pick(inStyle(surfacesOfKind("metal"))).name : null,
    pommel: pommel.name,
    pommelSurface: surfaceOf(pommel),
  };
  suggestRange();
  sword.name = translate("New sword"); // it has nothing to do with the sword before
  opened = null;
  update();
}

// --- link to a sword ---------------------------------------------------------------------------

function writeAddress() {
  history.replaceState(null, "", `#${toLink(sword)}${isHighRes ? "" : "&textures=classic"}`);
}

function readAddress() {
  return readLink(location.hash.slice(1), DATA, FIRST_SWORD);
}

// --- choices -----------------------------------------------------------------------------------

function fillStartingPoints() {
  const select = $("starting-point");
  select.append(new Option(translate("Choose a sword"), ""));
  for (const tier of new Set(DATA.swords.map((entry) => entry.tier))) {
    const group = document.createElement("optgroup");
    group.label = translate(capitalised(tier));
    for (const entry of DATA.swords.filter((other) => other.tier === tier)) group.append(new Option(nameInLanguage(entry), entry.name));
    select.append(group);
  }
}

function nameInLanguage(entry) {
  return currentLanguage() === "de" ? entry.german : entry.name;
}

function capitalised(text) {
  return text[0].toUpperCase() + text.slice(1);
}

/** Draws a small picture of every shape. The loading screen shows how far it is. */
async function drawChoices() {
  camera = createViewer(document.createElement("canvas"));
  const example = startFrom(FIRST_SWORD, DATA).design;

  for (const blade of DATA.blades) {
    const design = { ...example, blade: blade.name, bladeLength: blade.length, steel: blade.surface };
    addShape("blade-shapes", "blade", blade.name, () => takePicture(buildBlade(design, DATA), 380, 92), () =>
      change({ blade: blade.name, bladeLength: Math.round(blade.length), steel: blade.surface }),
      translateName(blade.name), blade.new,
    );
  }
  await loading.reach(0.82);
  for (const guard of DATA.guards) {
    const design = { ...example, guard: guard.name, guardSurface: guard.surface, gripLength: "one-hand" };
    addShape("guard-shapes", "guard", guard.name, () => takePicture(buildGuard(design, DATA), 220, 176), () =>
      change({ guard: guard.name, guardSurface: guard.surface }),
      translateName(guard.name), guard.new,
    );
  }
  await loading.reach(0.88);
  for (const [shape, grip] of Object.entries(DATA.grips)) {
    const design = { ...example, gripShape: shape, gripLength: "one-hand", wrapping: firstWrapping(shape, DATA), secondWrapping: null };
    addShape("grip-shapes", "gripShape", shape, () => takePicture(buildGrip(design, DATA), 380, 92), () =>
      changeGripShape(shape), gripLabel(shape), grip.new,
    );
  }
  await loading.reach(0.92);
  for (const pommel of DATA.pommels) {
    const design = { ...example, pommel: pommel.name, pommelSurface: pommel.surface };
    addShape("pommel-shapes", "pommel", pommel.name, () => takePicture(buildPommel(design, DATA), 220, 176, 0.72), () =>
      change({ pommel: pommel.name, pommelSurface: pommel.surface }),
      translateName(pommel.name), pommel.new,
    );
  }

  await loading.reach(0.96);
  drawFixedSurfaces();
  for (const [length, label] of Object.entries(GRIP_LENGTH_LABELS)) {
    addChoice("grip-lengths", "gripLength", length, translate(label), () => change({ gripLength: length }));
  }
  addChoice("grip-halves", "inHalves", "false", translate("Grip in one piece"), () =>
    change({ secondWrapping: null, ring: null }),
  );
  addChoice("grip-halves", "inHalves", "true", translate("Two halves with a ring"), () =>
    change({ secondWrapping: sword.design.wrapping, ring: DATA.firstRing }),
  );
  addChoice("no-ring", "ring", "none", translate("No ring"), () => change({ ring: null }));
  drawStats();
}

function gripLabel(shape) {
  return shape in GRIP_SHAPE_LABELS ? translate(GRIP_SHAPE_LABELS[shape]) : translateName(shape);
}

/** The materials that suit every sword. The others depend on the shape, see update. */
function drawFixedSurfaces() {
  addSurfaces("second-surfaces", "secondWrapping", surfacesOfKind("wrapping"));
  addSurfaces("ring-surfaces", "ring", surfacesOfKind("metal"));
}

/** Takes a picture of a single part. */
function takePicture(triangles, width, height, margin = 0.94) {
  Object.assign(camera.canvas, { width, height });
  Object.assign(camera.view, { tilt: 0.35, turn: 0.25, margin });
  camera.show(triangles);
  return camera.canvas.toDataURL();
}

function addChoice(place, setting, value, label, onClick) {
  const button = document.createElement("button");
  button.dataset.setting = setting;
  button.dataset.value = value;
  button.append(label);
  button.addEventListener("click", onClick);
  $(place).append(button);
  return button;
}

function addShape(place, setting, value, take, onClick, label = value, isNew = false) {
  const image = new Image();
  image.src = take();
  image.alt = "";
  shapePictures.push({ image, take });
  const button = addChoice(place, setting, value, label, onClick);
  button.prepend(image);
  if (isNew) markAsNew(button);
}

function markAsNew(button) {
  const mark = document.createElement("small");
  mark.textContent = translate("New");
  button.append(mark);
}

/** Shows the surfaces in groups, each one in the first group that it belongs to. */
function addSurfaces(place, setting, surfaces) {
  $(place).replaceChildren();
  let remaining = surfaces;
  for (const { title, contains } of SURFACE_GROUPS) {
    const group = remaining.filter(contains);
    remaining = remaining.filter((surface) => !contains(surface));
    if (!group.length) continue;
    const heading = document.createElement("h3");
    heading.textContent = translate(title);
    $(place).append(heading);
    for (const surface of group) addSurface(place, setting, surface);
  }
}

function addSurface(place, setting, surface) {
  const label = surface.name === OWN ? translate(OWN_LABEL) : translateName(surface.label ?? surface.name);
  const swatch = document.createElement("i");
  showSurface(swatch, surface);
  addChoice(place, setting, surface.name, capitalised(label), () => change({ [setting]: surface.name })).prepend(swatch);
}

/** Shows a piece of a texture sheet as large as it is on the sheet, or a little smaller. */
function showSurface(swatch, surface) {
  const image = images[surface.sheet];
  // Positions are given for sheets of this width; classic sheets and the one from the games are smaller.
  const scale = DATA.sheetSize / image.naturalWidth;
  const [left, top, width, height] = surface.box;
  const canvas = document.createElement("canvas");
  // Steels and wrappings stand upright on the sheet, so they are shown lying down.
  const upright = height > width;
  canvas.width = upright ? Math.min(height, 150) : width;
  canvas.height = upright ? width : height;
  const context = canvas.getContext("2d");
  if (upright) {
    context.rotate(-Math.PI / 2);
    const bottom = surface.kind === "steel" ? top + height * 0.62 : top;
    context.drawImage(image, left / scale, bottom / scale, width / scale, canvas.width / scale, -width, 0, width, canvas.width);
  } else {
    context.drawImage(image, left / scale, top / scale, width / scale, height / scale, 0, 0, width, height);
  }
  swatch.style.backgroundImage = `url(${canvas.toDataURL()})`;
  swatch.style.backgroundSize = surface.kind === "disc" ? "contain" : "cover";
  swatch.style.backgroundPosition = "center";
}

function drawStats() {
  for (const [game, title] of Object.entries(GAMES)) {
    const row = document.createElement("tr");
    const heading = document.createElement("th");
    heading.scope = "row";
    heading.textContent = title;
    row.append(heading);
    for (const [key, english] of Object.entries(STAT_LABELS)) {
      const label = translate(english);
      const input = Object.assign(document.createElement("input"), { type: "number", min: 0, max: 99999, id: `stat-${game}-${key}` });
      input.setAttribute("aria-label", `${label}, ${title}`);
      input.addEventListener("input", () => {
        sword.stats[game][key] = Math.round(clamp(input.value, 0, 99999, 0));
        writeAddress();
      });
      const cell = document.createElement("td");
      cell.dataset.label = label;
      cell.append(input);
      row.append(cell);
    }
    $("stats").append(row);
  }
}

// --- filter ------------------------------------------------------------------------------------

function drawFilter() {
  const choices = {
    "hand-filter": { key: "hand", labels: { ...labelsOf(HANDS) }, all: "All" },
    "style-filter": { key: "style", labels: STYLE_LABELS, all: "All styles" },
  };
  for (const [place, { key, labels, all }] of Object.entries(choices)) {
    for (const [value, label] of [["", all], ...Object.entries(labels)]) {
      const button = document.createElement("button");
      button.textContent = translate(label);
      button.dataset.filter = key;
      button.dataset.value = value;
      button.addEventListener("click", () => {
        filter[key] = value || null;
        applyFilter();
      });
      $(place).append(button);
    }
  }
  applyFilter();
}

function labelsOf(hands) {
  return Object.fromEntries(Object.entries(hands).map(([hand, { label }]) => [hand, label]));
}

/** Hides the shapes and finished swords that do not fit the filter. */
function applyFilter() {
  for (const button of document.querySelectorAll("[data-filter]")) {
    button.setAttribute("aria-pressed", (filter[button.dataset.filter] ?? "") === button.dataset.value);
  }
  const isInStyle = ({ styles }) => !filter.style || styles.includes(filter.style);
  const isInHand = (blade) => !filter.hand || HANDS[filter.hand].fitsBlade(blade);
  const hasGripFor = ({ design }) => !filter.hand || HANDS[filter.hand].gripLengths.includes(design.gripLength);

  showOnly("blade-shapes", (name) => {
    const blade = findByName(DATA.blades, name);
    return isInStyle(blade) && isInHand(blade);
  });
  showOnly("guard-shapes", (name) => isInStyle(findByName(DATA.guards, name)));
  showOnly("grip-shapes", (name) => isInStyle(DATA.grips[name]));
  showOnly("pommel-shapes", (name) => isInStyle(findByName(DATA.pommels, name)));
  showOnly("finished", (name) => {
    const finished = findByName(DATA.swords, name);
    return isInStyle(finished) && hasGripFor(finished);
  });
}

function showOnly(place, fits) {
  const entries = [...$(place).children];
  for (const entry of entries) entry.hidden = !fits(entry.dataset.value);
  $(place).nextElementSibling.hidden = entries.length === 0 || entries.some((entry) => !entry.hidden);
}

// --- showing the current sword -----------------------------------------------------------------

let shownParts = {};

function update() {
  const { design } = sword;
  const triangles = buildSword(design, DATA);
  viewer.show(triangles);
  const facts = { length: Math.round(lengthOf(triangles)), count: triangles.length };
  $("facts").textContent = translate("{length} cm, {count} triangles", facts);

  // Which materials suit a part depends on its shape.
  if (shownParts.blade !== design.blade) {
    addSurfaces("blade-surfaces", "steel", surfacesFor(findByName(DATA.blades, design.blade), DATA));
  }
  if (shownParts.gripShape !== design.gripShape) {
    addSurfaces("grip-surfaces", "wrapping", surfacesFor(gripPart(design.gripShape, DATA), DATA));
    $("halves").hidden = Boolean(DATA.grips[design.gripShape].own);
  }
  if (shownParts.guard !== design.guard) {
    addSurfaces("guard-surfaces", "guardSurface", surfacesFor(findByName(DATA.guards, design.guard), DATA));
  }
  if (shownParts.pommel !== design.pommel) {
    addSurfaces("pommel-surfaces", "pommelSurface", surfacesFor(findByName(DATA.pommels, design.pommel), DATA));
  }
  shownParts = { blade: design.blade, guard: design.guard, gripShape: design.gripShape, pommel: design.pommel };

  const values = { ...design, inHalves: String(design.secondWrapping !== null), ring: design.ring ?? "none" };
  for (const button of document.querySelectorAll("[data-setting]")) {
    button.setAttribute("aria-pressed", values[button.dataset.setting] === button.dataset.value);
  }
  $("lower-half").hidden = design.secondWrapping === null;
  $("blade-length").value = design.bladeLength;
  $("blade-length-value").textContent = `${Math.round(design.bladeLength)} cm`;
  if (document.activeElement !== $("sword-name")) $("sword-name").value = sword.name;
  $("item-name").textContent = toItemName(sword.name);
  $("add").textContent = translate(opened ? "Save changes in collection" : "Add to collection");
  for (const game of [1, 2]) {
    for (const key of Object.keys(STAT_LABELS)) $(`stat-${game}-${key}`).value = sword.stats[game][key];
  }
  writeAddress();
}

/**
 * The 3D view is drawn twice as large as it is shown. The browser makes it smaller again, and that smooths the
 * edges and the fine patterns. Without 3D acceleration this would be slow, so there it waits until the sword is still.
 */
function fitPicture() {
  const canvas = $("picture");
  const { clientWidth, clientHeight } = canvas;
  const screenPixels = window.devicePixelRatio || 1;
  const isQuick = acceleration === "full" || !isTurning;
  const mostPixels = Math.sqrt(MOST_PIXELS / (clientWidth * clientHeight));
  const sharpness = isQuick ? Math.min(screenPixels * 2, mostPixels) : Math.min(screenPixels, 1);
  canvas.width = Math.round(clientWidth * sharpness);
  canvas.height = Math.round(clientHeight * sharpness);
  viewer.draw();
}

function look(view) {
  Object.assign(viewer.view, view);
  viewer.draw();
}

const SIDE_VIEW = { turn: 0, tilt: 0.3, zoom: 1, shift: [0, 0] };
const HILT_VIEW = { turn: 0.35, tilt: 0.35, zoom: 3.2, shift: [2.05, 0] };

// --- controls ----------------------------------------------------------------------------------

function connectControls(firstTab) {
  look(SIDE_VIEW);
  new ResizeObserver(fitPicture).observe($("picture"));
  $("side-view").addEventListener("click", () => look(SIDE_VIEW));
  $("hilt-view").addEventListener("click", () => look(HILT_VIEW));
  $("high-res").addEventListener("click", () => {
    saveSetting(storage, "textures", isHighRes ? "classic" : "high-res");
    useHighRes(!isHighRes);
  });
  connectMouse($("picture"));
  connectTabs(firstTab);
  connectPurpose();

  $("blade-length").addEventListener("input", (event) => change({ bladeLength: Number(event.target.value) }));
  $("original-length").addEventListener("click", () =>
    change({ bladeLength: Math.round(findByName(DATA.blades, sword.design.blade).length) }),
  );
  $("sword-name").addEventListener("input", (event) => {
    sword.name = event.target.value;
    update();
  });
  $("starting-point").addEventListener("change", (event) => {
    const name = event.target.value;
    event.target.value = ""; // so that the same sword can be chosen again
    openSword(startFrom(name, DATA, currentLanguage()));
  });
  $("surprise").addEventListener("click", surprise);
  $("copy-link").addEventListener("click", copyLink);
  $("add").addEventListener("click", addToCollection);
  $("download").addEventListener("click", () => download([sword], toItemName(sword.name)));
  $("download-collection").addEventListener("click", () => download(collection.swords, "MySwords"));
  $("download-all").addEventListener("click", () => download(finishedSwords(), "AllSwords"));
  $("add-all").addEventListener("click", addAll);
  $("clear").addEventListener("click", clearCollection);
  window.addEventListener("hashchange", () => {
    const textures = new URLSearchParams(location.hash.slice(1)).get("textures");
    sword = readAddress() ?? sword;
    opened = null;
    if (textures && (textures !== "classic") !== isHighRes) useHighRes(!isHighRes);
    update();
  });
}

function connectMouse(canvas) {
  let last = null;
  canvas.addEventListener("pointerdown", (event) => {
    last = [event.clientX, event.clientY];
    canvas.setPointerCapture(event.pointerId);
    setTurning(true);
  });
  canvas.addEventListener("pointermove", (event) => {
    if (!last) return;
    const { turn, tilt } = viewer.view;
    look({ turn: turn + (event.clientX - last[0]) * 0.008, tilt: tilt + (event.clientY - last[1]) * 0.01 });
    last = [event.clientX, event.clientY];
  });
  for (const ending of ["pointerup", "pointercancel"]) {
    canvas.addEventListener(ending, () => {
      last = null;
      setTurning(false);
    });
  }
}

function setTurning(turning) {
  isTurning = turning;
  if (acceleration !== "full") fitPicture(); // coarser while it turns
}

/** The button names the other language. Changing it loads the page again. */
function connectLanguage() {
  const other = Object.keys(LANGUAGES).find((language) => language !== currentLanguage());
  $("language").textContent = LANGUAGES[other];
  $("language").lang = other;
  $("language").addEventListener("click", () => switchLanguage(other, storage));
  $("home").href += `#lang=${currentLanguage()}`;
}

function connectPurpose() {
  $("purpose").value = readSetting(storage, "purpose") === "mod" ? "mod" : "play";
  $("purpose").addEventListener("change", () => saveSetting(storage, "purpose", $("purpose").value));
  $("download-textures").value = readSetting(storage, "download-textures") === "high-res" ? "high-res" : "classic";
  $("download-textures").addEventListener("change", () => saveSetting(storage, "download-textures", $("download-textures").value));
}

function connectTabs(firstTab) {
  const tabs = [...document.querySelectorAll("[role=tab]")];
  const open = (chosen) => {
    for (const tab of tabs) {
      tab.setAttribute("aria-selected", tab === chosen);
      tab.tabIndex = tab === chosen ? 0 : -1;
      $(tab.getAttribute("aria-controls")).hidden = tab !== chosen;
    }
    // Name and stats has nothing to filter. The number of hands matters for blades and whole swords.
    $("filter").hidden = chosen.id === "tab-details";
    $("hand-filter").hidden = !["tab-blade", "tab-collection"].includes(chosen.id);
    showCollection();
  };
  tabs.forEach((tab, i) => {
    tab.addEventListener("click", () => open(tab));
    tab.addEventListener("keydown", (event) => {
      const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
      if (!step) return;
      const next = tabs[(i + step + tabs.length) % tabs.length];
      open(next);
      next.focus();
    });
  });
  open(tabs.find((tab) => tab.id === `tab-${firstTab}`) ?? tabs[0]);
}

async function copyLink() {
  try {
    await navigator.clipboard.writeText(location.href);
    $("message").textContent = translate("Link copied.");
  } catch {
    $("message").textContent = translate("The browser did not allow copying. The link is in the address bar.");
  }
}

// --- collection --------------------------------------------------------------------------------

function openCollection() {
  // The version with the texture of the games knows more materials, so it keeps its own collection.
  const knowsMore = DATA.sheets.some((sheet) => DATA.sheetsInTheGames.includes(sheet));
  return new Collection(DATA, FIRST_SWORD, storage, knowsMore ? "new-blades-collection-full" : "new-blades-collection"); // see readSetting
}

function finishedSwords(language = currentLanguage()) {
  return DATA.swords.map((entry) => startFrom(entry.name, DATA, language));
}

/** A finished sword may have been collected under its English or its German name. */
function findCollected(name) {
  const versions = Object.keys(LANGUAGES).map((language) => startFrom(name, DATA, language));
  return versions.find((version) => collection.has(version)) ?? null;
}

function openSword(chosen, isFromCollection = false) {
  sword = structuredClone(chosen);
  opened = isFromCollection ? chosen : null;
  update();
}

function addToCollection() {
  if (!opened && collection.has(sword)) {
    $("message").textContent = translate("{name} is already in the collection.", { name: sword.name });
    return;
  }
  const added = collection.add(sword, opened);
  const names = { name: sword.name || toItemName(sword.name), newName: added.name };
  const hasNewName = added.name !== sword.name;
  if (opened) {
    const text = hasNewName ? "Changes saved as {newName}, because the name was taken." : "Changes saved.";
    $("message").textContent = translate(text, names);
  } else {
    const text = hasNewName ? "{name} is in the collection as {newName}, because the name was taken." : "{name} is in the collection.";
    $("message").textContent = translate(text, names);
  }
  sword.name = added.name;
  opened = null;
  update();
  showCollection();
}

function addAll() {
  for (const { name } of DATA.swords) if (!findCollected(name)) collection.add(startFrom(name, DATA, currentLanguage()));
  showCollection();
}

function clearCollection() {
  if (!confirm(translate("Remove all swords from the collection? Swords you built yourself will be gone."))) return;
  collection.clear();
  opened = null;
  update();
  showCollection();
}

/** Draws the lists of swords, but only while they can be seen. */
function showCollection() {
  const { swords } = collection;
  const count = swords.length;
  $("tab-collection").textContent = count ? translate("Collection ({count})", { count }) : translate("Collection");
  if ($("collection").hidden) return;

  $("collected").replaceChildren(...swords.map((entry) => swordCard(entry, entry, true)));
  $("empty").hidden = count > 0;
  $("collection-actions").hidden = count === 0;
  $("download-collection").textContent = translate("Download collection ({count})", { count });
  $("finished").replaceChildren(
    ...DATA.swords.map(({ name }) => {
      const card = swordCard(startFrom(name, DATA, currentLanguage()), findCollected(name), false);
      card.dataset.value = name;
      return card;
    }),
  );
  $("download-all").textContent = translate("Download all {count}", { count: DATA.swords.length });
  applyFilter();
}

/**
 * A picture that opens the sword, and a button that adds or removes it.
 * `collected` is the sword as it is in the collection, or null.
 */
function swordCard(entry, collected, opensForChanges) {
  const card = document.createElement("div");
  const open = document.createElement("button");
  const image = new Image();
  image.src = pictureOf(entry);
  image.alt = "";
  open.append(image, entry.name || toItemName(entry.name));
  open.title = translate(opensForChanges ? "Open and change it" : "Look at it and use it as a start");
  open.addEventListener("click", () => openSword(entry, opensForChanges));

  const toggle = document.createElement("button");
  toggle.className = "toggle";
  toggle.textContent = translate(collected ? "Remove" : "Add");
  toggle.setAttribute("aria-label", `${entry.name}: ${toggle.textContent}`);
  toggle.addEventListener("click", () => {
    if (collected) collection.remove(collected);
    else collection.add(entry);
    if (collected && opened && toLink(opened) === toLink(collected)) {
      opened = null;
      update();
    }
    showCollection();
  });
  card.classList.toggle("collected", Boolean(collected));
  card.append(open, toggle);
  return card;
}

function pictureOf(entry) {
  const link = toLink(entry);
  if (!swordPictures.has(link)) swordPictures.set(link, takePicture(buildSword(entry.design, DATA), 480, 120));
  return swordPictures.get(link);
}

// --- download ----------------------------------------------------------------------------------

/** `title` names the zip and the scripts for modders. The mod for players always has the same name. */
async function download(swords, title) {
  const isForPlaying = $("purpose").value === "play";
  const file = `${isForPlaying ? MOD_NAME : title}.zip`;
  const buttons = ["download", "download-collection", "download-all"].map($);
  for (const button of buttons) button.disabled = true;
  $("message").textContent = translate("Packing the files ...");
  await rest(); // so that the message can be seen
  try {
    const inHighRes = $("download-textures").value === "high-res";
    const sheets = await (inHighRes ? loadHighResImages() : loadClassicImages());
    const files = isForPlaying ? await playerFilesFor(swords, sheets) : filesFor(swords, title, sheets, inHighRes);
    const link = document.createElement("a");
    link.href = URL.createObjectURL(await writeZip(files));
    link.download = file;
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 60000);
    if (isForPlaying) {
      const text = "{file} is ready. To play with it you also need the free mod loader Ninja. README.txt inside explains everything.";
      const ninja = Object.assign(document.createElement("a"), { href: NINJA_ADDRESS, target: "_blank", rel: "noopener" });
      ninja.textContent = translate("Get Ninja");
      $("message").replaceChildren(translate(text, { file }), " ", ninja);
    } else {
      $("message").textContent = translate("{file} is ready. README.txt inside explains how to use it.", { file });
    }
  } catch (problem) {
    $("message").textContent = translate("The download did not work: {problem}", { problem: problem.message });
  } finally {
    for (const button of buttons) button.disabled = false;
  }
}

/** Gives the browser time to draw. */
function rest() {
  return new Promise((resolve) => setTimeout(resolve, 20));
}

/** `sheets` are the images of the textures. */
function filesFor(swords, title, sheets, inHighRes) {
  return collectFiles(swords, {
    data: DATA,
    title,
    writeTexture: (sheet) => writeTextureFile(sheets[sheet]),
    sharperSheets: inHighRes ? Object.keys(HIGH_RES_SHEET_IMAGES) : [],
    address: ownAddress(),
    language: currentLanguage(),
  });
}

function playerFilesFor(swords, sheets) {
  const pictureOfSheet = (sheet) => pixelsOf(sheets[sheet]);
  return collectPlayerFiles(swords, {
    data: DATA, pictureOf: pictureOfSheet, address: ownAddress(), language: currentLanguage(), rest,
  });
}

/** A page opened from the hard disk has an address with private folder names in it, so that one is left out. */
function ownAddress() {
  return location.protocol.startsWith("http") ? location.href.split("#")[0] : null;
}

start();
