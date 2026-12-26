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
import { connectDialogs, connectMenus, say } from "./panels.js";
import { MOD_NAME, collectPlayerFiles } from "./player_mod.js";
import { writeZip } from "./zip_file.js";
import { pixelsOf, writeTextureFile } from "./texture_file.js";
import { loadClassicImages, loadHighResImages } from "./textures.js";
import { Viewer } from "./viewer.js";

const GRIP_LENGTH_LABELS = { "one-hand": "One hand", "hand-and-a-half": "Hand and a half", "two-hand": "Two hands" };
const PART_LABELS = { details: "Name and stats", blade: "Blade", guard: "Guard", grip: "Grip", pommel: "Pommel" };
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
const SMALLEST_CARD = 330; // pixels; the gallery starts with as many swords in a row as fit
const CARD_GAP = 12; // as in style.css
const GALLERY_PICTURE_SIZES = [480, 960, 1600]; // pixels
const GALLERY_ADDRESS = "#tab=swords"; // anything without a sword in it opens the gallery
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
// Pictures of shapes and finished swords: { image, take, sizes, drawnWith, size }. The last two say with which textures
// and how wide a picture was taken. Those with `sizes` are taken again when they are shown larger.
const pictures = [];
let collection;
let opened = null; // the sword of the collection that is being changed, as it is there
let swordPictures = new Map(); // by link, so that every sword of the collection has its picture taken only once
let view = "gallery"; // or "work"
let galleryScroll = 0; // how far down the visitor was in the gallery
let openPart = "blade"; // a key of PART_LABELS
let partTriangles = {}; // the triangles of the sword by part
let offered = null; // { swords, title }: what the dialog for downloads is open for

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
  connectMenus(); // first, so that the language can be changed whatever happens later
  connectLanguage();
  try {
    await prepareBuilder();
  } catch (problem) {
    say(translate("The builder could not start: {problem}", { problem: problem.message }), { stays: true });
  }
  loading.finish();
}

async function prepareBuilder() {
  images = await loadClassicImages((share) => loading.show(0.6 + 0.12 * share));
  acceleration = checkAcceleration(document.createElement("canvas"));
  viewer = createViewer($("picture"));
  camera = createViewer(document.createElement("canvas"));
  await loading.reach(0.75);
  const link = new URLSearchParams(location.hash.slice(1)); // read first, because later a new link is written
  sword = startFrom(FIRST_SWORD, DATA, currentLanguage());
  collection = openCollection();
  drawChoices();
  drawParts();
  drawFinished();
  drawFilter();
  connectControls();
  choosePart(link.get("tab") in PART_LABELS ? link.get("tab") : "blade");
  followAddress();
  await drawPictures({ isQuick: true, showProgress: (share) => loading.show(0.75 + 0.25 * share) });
  const wantsHighRes = (link.get("textures") ?? readSetting(storage, "textures")) !== "classic";
  if (wantsHighRes) useHighRes(true); // goes on in the background
  else drawPictures();
}

function createViewer(canvas) {
  return new Viewer(canvas, images, createPainter(canvas, acceleration));
}

// --- gallery and workbench ---------------------------------------------------------------------

/** The gallery with the finished swords is the start. The workbench is where a sword is changed. */
function showView(wanted) {
  if (view === "gallery" && wanted === "work") galleryScroll = window.scrollY;
  const isNew = view !== wanted;
  view = wanted;
  document.body.dataset.view = view;
  if (view === "work") {
    fitPicture();
    update();
  }
  if (isNew) {
    window.scrollTo(0, view === "gallery" ? galleryScroll : 0);
    $(view === "gallery" ? "gallery-title" : "current-name").focus({ preventScroll: true });
    if (images) drawPictures();
  }
}

/** Every change between the two is a step for the back button of the browser, so nothing built gets lost. */
function goToGallery() {
  history.pushState(null, "", GALLERY_ADDRESS);
  showView("gallery");
}

/** `collected` is the sword as it is in the collection, if it comes from there. */
function openSword(chosen, collected = null) {
  sword = structuredClone(chosen);
  opened = collected;
  if (view === "gallery") history.pushState(null, "", addressOfSword());
  showView("work");
}

/** Shows what the address says: a sword or the gallery. */
function followAddress() {
  const found = readAddress();
  if (found) {
    sword = found;
    const link = history.state?.opened; // see writeAddress
    opened = collection.links.includes(link) ? readLink(link, DATA, FIRST_SWORD) : null;
  }
  showView(found ? "work" : "gallery");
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
  if (view === "work") writeAddress();
  await rest();
  try {
    images = await (wantsHighRes ? loadHighResImages() : loadClassicImages());
    for (const each of [viewer, camera]) each.useImages(images);
    redraw();
    drawFixedSurfaces();
    shownParts = {}; // so that update draws all other materials again
    swordPictures = new Map();
    update();
    showCollection();
    await drawPictures();
  } catch (problem) {
    isHighRes = !wantsHighRes;
    button.setAttribute("aria-pressed", isHighRes);
    say(translate("The textures could not be loaded: {problem}", { problem: problem.message }));
  }
  button.disabled = false;
  button.removeAttribute("aria-busy");
}

/**
 * Takes the pictures of parts and finished swords that are missing, too coarse or show other textures. Those that can be
 * seen come first. With `isQuick`, only pictures of the open view are taken, and in their smallest size.
 * There are breaks, so that the page can still be used, and a newer call takes over from an older one.
 */
async function drawPictures({ isQuick = false, showProgress = () => {} } = {}) {
  const run = {};
  drawPictures.latest = run;
  const sizeFor = ({ image, sizes }) => {
    if (!sizes) return null;
    const pixels = isQuick ? 0 : image.clientWidth * (window.devicePixelRatio || 1);
    return sizes.find((size) => size >= pixels) ?? sizes.at(-1);
  };
  const isOpen = ({ image }) => image.offsetParent !== null;
  const isInSight = ({ image }) => {
    const { top, bottom } = image.getBoundingClientRect();
    return bottom > 0 && top < window.innerHeight;
  };
  const urgency = (picture) => (!isOpen(picture) ? 2 : isInSight(picture) ? 0 : 1);
  const waiting = pictures
    .map((picture) => ({ picture, size: sizeFor(picture), urgency: urgency(picture) }))
    .filter(({ picture, size, urgency }) => (picture.drawnWith !== images || picture.size < size) && !(isQuick && urgency === 2))
    .sort((a, b) => a.urgency - b.urgency);
  for (const [i, { picture, size }] of waiting.entries()) {
    if (i % 6 === 0) {
      showProgress(i / waiting.length);
      await rest();
      if (drawPictures.latest !== run) return;
    }
    picture.image.src = picture.take(size);
    Object.assign(picture, { drawnWith: images, size });
  }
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

/** A new sword by chance, but in one style. It keeps to the filter, which counts for the gallery and the parts. */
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

  const chosen = structuredClone(sword);
  chosen.name = translate("New sword"); // it has nothing to do with the sword before
  chosen.design = {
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
  openSword(chosen);
  suggestRange();
  update();
}

// --- link to a sword ---------------------------------------------------------------------------

/** The address always has the current sword. The browser also keeps which sword of the collection it was. */
function writeAddress() {
  history.replaceState({ opened: opened && toLink(opened) }, "", addressOfSword());
}

function addressOfSword() {
  return `#${toLink(sword)}${isHighRes ? "" : "&textures=classic"}`;
}

function readAddress() {
  return readLink(location.hash.slice(1), DATA, FIRST_SWORD);
}

// --- choices -----------------------------------------------------------------------------------

function nameInLanguage(entry) {
  return currentLanguage() === "de" ? entry.german : entry.name;
}

function capitalised(text) {
  return text[0].toUpperCase() + text.slice(1);
}

/** One button for every shape. Their pictures come later, see drawPictures. */
function drawChoices() {
  const example = startFrom(FIRST_SWORD, DATA).design;

  for (const blade of DATA.blades) {
    const design = { ...example, blade: blade.name, bladeLength: blade.length, steel: blade.surface };
    addShape("blade-shapes", "blade", blade.name, () => takePicture(buildBlade(design, DATA), 380, 92), () =>
      change({ blade: blade.name, bladeLength: Math.round(blade.length), steel: blade.surface }),
      translateName(blade.name),
    );
  }
  for (const guard of DATA.guards) {
    const design = { ...example, guard: guard.name, guardSurface: guard.surface, gripLength: "one-hand" };
    addShape("guard-shapes", "guard", guard.name, () => takePicture(buildGuard(design, DATA), 220, 176), () =>
      change({ guard: guard.name, guardSurface: guard.surface }),
      translateName(guard.name),
    );
  }
  for (const shape of Object.keys(DATA.grips)) {
    const design = { ...example, gripShape: shape, gripLength: "one-hand", wrapping: firstWrapping(shape, DATA), secondWrapping: null };
    addShape("grip-shapes", "gripShape", shape, () => takePicture(buildGrip(design, DATA), 380, 92), () =>
      changeGripShape(shape), gripLabel(shape),
    );
  }
  for (const pommel of DATA.pommels) {
    const design = { ...example, pommel: pommel.name, pommelSurface: pommel.surface };
    addShape("pommel-shapes", "pommel", pommel.name, () => takePicture(buildPommel(design, DATA), 220, 176, 0.72), () =>
      change({ pommel: pommel.name, pommelSurface: pommel.surface }),
      translateName(pommel.name),
    );
  }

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

function addShape(place, setting, value, take, onClick, label = value) {
  const image = new Image();
  image.alt = "";
  pictures.push({ image, take });
  addChoice(place, setting, value, label, onClick).prepend(image);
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
  const swatch = document.createElement("i");
  showSurface(swatch, surface);
  addChoice(place, setting, surface.name, surfaceLabel(surface), () => change({ [setting]: surface.name })).prepend(swatch);
}

function surfaceLabel(surface) {
  return capitalised(surface.name === OWN ? translate(OWN_LABEL) : translateName(surface.label ?? surface.name));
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
        showPartValues();
        showCollectionButtons();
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
  const choices = { hand: { labels: labelsOf(HANDS), all: "All" }, style: { labels: STYLE_LABELS, all: "All styles" } };
  for (const [key, { labels, all }] of Object.entries(choices)) {
    for (const place of document.querySelectorAll(`[data-filters=${key}]`)) {
      for (const [value, label] of [["", all], ...Object.entries(labels)]) {
        const button = document.createElement("button");
        button.textContent = translate(label);
        button.dataset.filter = key;
        button.dataset.value = value;
        button.addEventListener("click", () => {
          filter[key] = value || null;
          applyFilter();
        });
        place.append(button);
      }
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
  const inUse = [filter.hand && HANDS[filter.hand].label, filter.style && STYLE_LABELS[filter.style]].filter(Boolean);
  for (const summary of document.querySelectorAll(".filter summary")) {
    summary.textContent = inUse.length ? inUse.map((label) => translate(label)).join(", ") : translate("Filter");
    summary.classList.toggle("is-used", inUse.length > 0);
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
  partTriangles = {
    blade: buildBlade(design, DATA), guard: buildGuard(design, DATA), grip: buildGrip(design, DATA), pommel: buildPommel(design, DATA),
  };
  const triangles = Object.values(partTriangles).flat();
  viewer.show(triangles);
  placeLabels();
  const facts = { length: Math.round(lengthOf(triangles)), count: triangles.length };
  $("facts").textContent = translate("{length} cm, {count} triangles", facts);

  // Which materials suit a part depends on its shape.
  if (shownParts.blade !== design.blade) {
    addSurfaces("blade-surfaces", "steel", surfacesFor(findByName(DATA.blades, design.blade), DATA));
  }
  if (shownParts.gripShape !== design.gripShape) {
    addSurfaces("grip-surfaces", "wrapping", surfacesFor(gripPart(design.gripShape, DATA), DATA));
    const isInOnePiece = Boolean(DATA.grips[design.gripShape].own);
    $("open-halves").hidden = isInOnePiece;
    if (isInOnePiece && !$("halves").hidden) openList($("grip").querySelector("[data-list]"));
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
  const originalLength = Math.round(findByName(DATA.blades, design.blade).length);
  $("original-length").hidden = Math.round(design.bladeLength) === originalLength;
  $("current-name").textContent = sword.name || toItemName(sword.name);
  for (const game of [1, 2]) {
    for (const key of Object.keys(STAT_LABELS)) $(`stat-${game}-${key}`).value = sword.stats[game][key];
  }
  showPartValues();
  showCollectionButtons();
  if (view === "work") writeAddress();
}

/** What is chosen now stands beside the parts and on the buttons above the lists. */
function showPartValues() {
  const { design, stats } = sword;
  const nameOf = (surfaces, name) => {
    const surface = surfaces.find((entry) => entry.name === name);
    return surface ? surfaceLabel(surface) : "";
  };
  const shapes = {
    blade: translateName(design.blade), guard: translateName(design.guard), grip: gripLabel(design.gripShape), pommel: translateName(design.pommel),
  };
  const values = { ...shapes, details: translate("Damage {gothic1} / {gothic2}", { gothic1: stats[1].damage, gothic2: stats[2].damage }) };
  for (const [part, value] of Object.entries(values)) $("parts").querySelector(`[data-part=${part}] small`).textContent = value;

  const listValues = {
    "blade-surface-list": nameOf(surfacesFor(findByName(DATA.blades, design.blade), DATA), design.steel),
    "guard-surface-list": nameOf(surfacesFor(findByName(DATA.guards, design.guard), DATA), design.guardSurface),
    "grip-surface-list": nameOf(surfacesFor(gripPart(design.gripShape, DATA), DATA), design.wrapping),
    "pommel-surface-list": nameOf(surfacesFor(findByName(DATA.pommels, design.pommel), DATA), design.pommelSurface),
    halves: design.secondWrapping ? nameOf(surfacesOfKind("wrapping"), design.secondWrapping) : translate("As above"),
  };
  for (const [part, value] of Object.entries(shapes)) listValues[`${part}-shape-list`] = value;
  for (const [list, value] of Object.entries(listValues)) document.querySelector(`[data-list=${list}] span`).textContent = value;
}

/**
 * The 3D view is drawn twice as large as it is shown. The browser makes it smaller again, and that smooths the
 * edges and the fine patterns. Without 3D acceleration this would be slow, so there it waits until the sword is still.
 */
function fitPicture() {
  const canvas = $("picture");
  const { clientWidth, clientHeight } = canvas;
  if (!clientWidth) return; // the gallery is open
  const screenPixels = window.devicePixelRatio || 1;
  const isQuick = acceleration === "full" || !isTurning;
  const mostPixels = Math.sqrt(MOST_PIXELS / (clientWidth * clientHeight));
  const sharpness = isQuick ? Math.min(screenPixels * 2, mostPixels) : Math.min(screenPixels, 1);
  canvas.width = Math.round(clientWidth * sharpness);
  canvas.height = Math.round(clientHeight * sharpness);
  redraw();
}

function redraw() {
  viewer.draw();
  if (view === "work") placeLabels();
}

function look(changes) {
  Object.assign(viewer.view, changes);
  $("change-view").textContent = translate(isWholeSwordShown() ? "Enlarge the hilt" : "Whole sword");
  redraw();
}

const SIDE_VIEW = { turn: 0, tilt: 0.3, zoom: 1, along: 0, aside: -0.3 };

function hiltView() {
  const zoom = viewer.isUpright ? 2 : 3.2;
  return { turn: 0.35, tilt: 0.35, zoom, along: 0.64 * zoom };
}

function isWholeSwordShown() {
  return Object.entries(SIDE_VIEW).every(([key, value]) => viewer.view[key] === value);
}

// --- parts -------------------------------------------------------------------------------------

const SPACE_FOR_LABEL = 52; // pixels
const END_OF_LINES = 0.6; // of the width of the picture; the labels start there, see style.css

/** The parts beside the sword are the navigation. Each one also says what is chosen. */
function drawParts() {
  for (const [part, label] of Object.entries(PART_LABELS)) {
    const button = document.createElement("button");
    const value = document.createElement("small");
    button.dataset.part = part;
    button.append(translate(label), value);
    button.addEventListener("click", () => choosePart(part));
    $("parts").append(button);
    if (part === "details") continue; // no place on the sword
    const line = document.createElement("i");
    line.dataset.line = part;
    $("lines").append(line);
  }
}

function choosePart(part) {
  openPart = part;
  for (const element of document.querySelectorAll("[data-part]")) element.setAttribute("aria-pressed", element.dataset.part === part);
  for (const line of $("lines").children) line.classList.toggle("is-chosen", line.dataset.line === part);
  for (const name of Object.keys(PART_LABELS)) $(name).hidden = name !== part;
  $("part-title").textContent = translate(PART_LABELS[part]);
  // Name and stats has nothing to filter. The number of hands matters for blades and whole swords.
  $("part-filter").hidden = part === "details";
  $("part-filter").querySelector("[data-filters=hand]").hidden = part !== "blade";
  if (view !== "work") return;
  window.scrollTo(0, 0);
  if (!viewer.isUpright) $("parts").querySelector(`[data-part=${part}]`).scrollIntoView({ block: "nearest", inline: "center" });
  drawPictures();
}

/** Puts every label at the height of its part, but never one on top of another, and draws the lines to the sword. */
function placeLabels() {
  const canvas = $("picture");
  $("stage").classList.toggle("is-upright", viewer.isUpright);
  if (!viewer.isUpright) return;
  const { clientWidth: width, clientHeight: height } = canvas;
  const labels = Object.entries(partTriangles).map(([part, triangles]) => {
    const [x, y] = viewer.locate(middleOf(triangles));
    return { part, x: x * width, y: y * height };
  });
  labels.sort((a, b) => a.y - b.y);
  let lowest = SPACE_FOR_LABEL * 1.8; // below name and stats
  for (const label of labels) {
    label.top = Math.max(label.y, lowest);
    lowest = label.top + SPACE_FOR_LABEL;
  }
  let highest = height - SPACE_FOR_LABEL / 2;
  for (const label of [...labels].reverse()) {
    label.top = Math.min(label.top, highest);
    highest = label.top - SPACE_FOR_LABEL;
  }
  for (const { part, x, y, top } of labels) {
    $("parts").querySelector(`[data-part=${part}]`).style.top = `${top}px`;
    const [across, down] = [width * END_OF_LINES - x, top - y];
    const line = $("lines").querySelector(`[data-line=${part}]`);
    line.hidden = y < 0 || y > height; // the hilt view does not show everything
    Object.assign(line.style, { left: `${x}px`, top: `${y}px`, width: `${Math.hypot(across, down)}px`, rotate: `${Math.atan2(down, across)}rad` });
  }
}

function middleOf(triangles) {
  const points = triangles.flatMap((triangle) => triangle.points);
  return [0, 1, 2].map((axis) => {
    const values = points.map((point) => point[axis]);
    return (Math.min(...values) + Math.max(...values)) / 2;
  });
}

/** The part of the sword at a place in the picture. */
function findPartAt(x, y) {
  const isInside = (triangle) => {
    const corners = triangle.points.map((point) => viewer.locate(point));
    const sides = corners.map(([left, top], i) => {
      const [nextLeft, nextTop] = corners[(i + 1) % 3];
      return (nextLeft - left) * (y - top) - (nextTop - top) * (x - left);
    });
    return sides.every((side) => side >= 0) || sides.every((side) => side <= 0);
  };
  const order = ["guard", "pommel", "grip", "blade"]; // guards reach over the other parts
  return order.find((part) => partTriangles[part].some(isInside)) ?? null;
}

/** Every part has several lists, but only one of them is open. */
function openList(button) {
  for (const other of button.parentNode.children) {
    other.setAttribute("aria-pressed", other === button);
    $(other.dataset.list).hidden = other !== button;
  }
  if (view === "work") drawPictures();
}

// --- controls ----------------------------------------------------------------------------------

function connectControls() {
  look(SIDE_VIEW);
  new ResizeObserver(fitPicture).observe($("picture"));
  $("change-view").addEventListener("click", () => look(isWholeSwordShown() ? hiltView() : SIDE_VIEW));
  $("high-res").addEventListener("click", () => {
    saveSetting(storage, "textures", isHighRes ? "classic" : "high-res");
    useHighRes(!isHighRes);
  });
  connectMouse($("picture"));
  connectDialogs();
  connectAccelerationHelp();
  connectDownload();
  connectGallerySize();
  for (const lists of document.querySelectorAll(".lists")) {
    for (const button of lists.children) button.addEventListener("click", () => openList(button));
    openList(lists.children[0]);
  }

  $("blade-length").addEventListener("input", (event) => change({ bladeLength: Number(event.target.value) }));
  $("original-length").addEventListener("click", () =>
    change({ bladeLength: Math.round(findByName(DATA.blades, sword.design.blade).length) }),
  );
  $("sword-name").addEventListener("input", (event) => {
    sword.name = event.target.value;
    update();
  });
  $("to-gallery").addEventListener("click", goToGallery);
  for (const button of document.querySelectorAll(".surprise")) button.addEventListener("click", surprise);
  $("copy-link").addEventListener("click", copyLink);
  $("open-collection").addEventListener("click", () => {
    $("collection").showModal();
    showCollection();
  });
  $("save").addEventListener("click", () => addToCollection(opened));
  $("add").addEventListener("click", () => addToCollection());
  $("add-all").addEventListener("click", addAll);
  $("clear").addEventListener("click", clearCollection);
  // The buttons of the browser for back and forward, or another link in the address bar.
  window.addEventListener("hashchange", () => {
    const textures = new URLSearchParams(location.hash.slice(1)).get("textures");
    if (textures && (textures !== "classic") !== isHighRes) useHighRes(!isHighRes);
    for (const dialog of document.querySelectorAll("dialog[open]")) dialog.close();
    followAddress();
  });
}

/** People who draw without a graphics card can read how to change that, and hide the hint for good. */
function connectAccelerationHelp() {
  $("acceleration").hidden = acceleration === "full" || readSetting(storage, "acceleration-notice") === "hidden";
  $("acceleration").addEventListener("click", () => $("acceleration-help").showModal());
  $("hide-acceleration").addEventListener("click", () => {
    $("acceleration").hidden = true;
    saveSetting(storage, "acceleration-notice", "hidden");
    $("acceleration-help").close();
  });
}

/** Dragging turns the sword. A click without that chooses the part. */
function connectMouse(canvas) {
  let last = null;
  let wasMoved = false;
  canvas.addEventListener("pointerdown", (event) => {
    last = [event.clientX, event.clientY];
    wasMoved = false;
    canvas.setPointerCapture(event.pointerId);
  });
  canvas.addEventListener("pointermove", (event) => {
    if (!last) return;
    const [right, down] = [event.clientX - last[0], event.clientY - last[1]];
    if (!wasMoved && Math.hypot(right, down) < 4) return;
    if (!wasMoved) setTurning(true);
    wasMoved = true;
    const { turn, tilt } = viewer.view;
    if (viewer.isUpright) look({ turn: turn - down * 0.008, tilt: tilt + right * 0.01 });
    else look({ turn: turn + right * 0.008, tilt: tilt + down * 0.01 });
    last = [event.clientX, event.clientY];
  });
  canvas.addEventListener("pointerup", (event) => {
    if (!last || wasMoved) return;
    const part = findPartAt(event.offsetX / canvas.clientWidth, event.offsetY / canvas.clientHeight);
    if (part) choosePart(part);
  });
  for (const ending of ["pointerup", "pointercancel"]) {
    canvas.addEventListener(ending, () => {
      last = null;
      if (wasMoved) setTurning(false);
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

async function copyLink() {
  try {
    await navigator.clipboard.writeText(location.href);
    say(translate("Link copied."));
  } catch {
    say(translate("The browser did not allow copying. The link is in the address bar."));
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

/** With `replaced`, the sword takes the place of that one. Otherwise it is a new one. */
function addToCollection(replaced = null) {
  const added = collection.add(sword, replaced);
  const names = { name: sword.name || toItemName(sword.name), newName: added.name };
  const hasNewName = added.name !== sword.name;
  if (replaced) {
    say(translate(hasNewName ? "Changes saved as {newName}, because the name was taken." : "Changes saved.", names));
  } else {
    say(translate(hasNewName ? "{name} is in the collection as {newName}, because the name was taken." : "{name} is in the collection.", names));
  }
  sword.name = added.name;
  opened = structuredClone(added); // from now on, changes can be saved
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
  showCollection();
}

/** The buttons for the collection say what they would do with the current sword. */
function showCollectionButtons() {
  const count = collection.links.length;
  const isThere = collection.has(sword);
  $("open-collection").textContent = count ? translate("Collection ({count})", { count }) : translate("Collection");
  $("save").hidden = !opened || isThere;
  $("add").hidden = isThere;
  $("add").textContent = translate("Add {name}", { name: sword.name || toItemName(sword.name) });
  $("add-instead").hidden = isThere || offered?.swords[0] !== sword;
}

/** Shows what is in the collection: in its own panel and on the finished swords. */
function showCollection() {
  showCollectionButtons();
  for (const card of $("finished").children) showCollected(card, findCollected(card.dataset.value));

  const { swords } = collection;
  $("empty").hidden = swords.length > 0;
  $("collection-actions").hidden = swords.length === 0;
  $("download-collection").textContent = translate("Download collection");
  $("add-all").hidden = DATA.swords.every(({ name }) => findCollected(name));
  $("add-all").textContent = translate("Add all {count} finished swords", { count: DATA.swords.length });
  if ($("collection").open) $("collected").replaceChildren(...swords.map(collectedCard));
}

/** All finished swords, with a button on each that puts it into the collection. */
function drawFinished() {
  for (const entry of DATA.swords) {
    const finished = startFrom(entry.name, DATA, currentLanguage());
    const image = new Image();
    pictures.push({ image, take: (width) => takePicture(buildSword(finished.design, DATA), width, width / 4), sizes: GALLERY_PICTURE_SIZES });
    const styles = entry.styles.map((style) => translate(STYLE_LABELS[style])).join(", ");
    const card = swordCard(image, nameInLanguage(entry), styles, () => openSword(finished, findCollected(entry.name)));
    card.dataset.value = entry.name;
    card.lastChild.addEventListener("click", () => {
      const collected = findCollected(entry.name);
      if (collected) removeFromCollection(collected);
      else collection.add(finished);
      showCollection();
    });
    $("finished").append(card);
  }
  $("download-all").textContent = translate("Download all {count}", { count: DATA.swords.length });
  showCollection();
}

/** Every step of the slider puts one sword less in a row, down to one that takes the whole width. */
function connectGallerySize() {
  const slider = $("gallery-size");
  let wanted = clamp(readSetting(storage, "gallery-size"), 1, 9, 1); // may be more than this window allows
  let sharpening; // the timer that waits until the slider rests
  const resize = () => {
    const width = $("finished").clientWidth;
    if (!width) return; // the workbench is open
    const most = Math.max(1, Math.floor((width + CARD_GAP) / (SMALLEST_CARD + CARD_GAP)));
    slider.max = most;
    slider.value = Math.min(wanted, most);
    $("size").hidden = most === 1;
    $("finished").style.setProperty("--columns", most + 1 - slider.value);
    clearTimeout(sharpening);
    if (!document.body.classList.contains("is-loading")) sharpening = setTimeout(drawPictures, 200);
  };
  slider.addEventListener("input", () => {
    wanted = Number(slider.value);
    saveSetting(storage, "gallery-size", wanted);
    resize();
  });
  new ResizeObserver(resize).observe($("gallery"));
  resize();
}

function collectedCard(entry) {
  const image = new Image();
  image.src = pictureOf(entry);
  const card = swordCard(image, entry.name || toItemName(entry.name), "", () => {
    $("collection").close();
    openSword(entry, entry);
  });
  showCollected(card, entry);
  card.lastChild.addEventListener("click", () => {
    removeFromCollection(entry);
    showCollection();
  });
  return card;
}

function removeFromCollection(entry) {
  if (opened && toLink(opened) === toLink(entry)) opened = null;
  collection.remove(entry);
}

/** The small button of a sword adds it to the collection or takes it out. */
function showCollected(card, collected) {
  const isCollected = Boolean(collected);
  const label = translate(isCollected ? "Remove from the collection" : "Add to collection");
  card.classList.toggle("collected", isCollected);
  card.lastChild.title = label;
  card.lastChild.setAttribute("aria-label", `${card.querySelector("b").textContent}: ${label}`);
}

/** A picture that opens the sword, and after it the small button for the collection. */
function swordCard(image, name, text, onOpen) {
  const card = document.createElement("div");
  const open = document.createElement("button");
  const title = document.createElement("b");
  const toggle = document.createElement("button");
  image.alt = "";
  title.textContent = name;
  open.append(image, title, text);
  open.addEventListener("click", onOpen);
  toggle.className = "toggle quiet";
  card.append(open, toggle);
  return card;
}

function pictureOf(entry) {
  const link = toLink(entry);
  if (!swordPictures.has(link)) swordPictures.set(link, takePicture(buildSword(entry.design, DATA), 480, 120));
  return swordPictures.get(link);
}

// --- download ----------------------------------------------------------------------------------

function connectDownload() {
  const purposes = [...document.getElementsByName("purpose")];
  const saved = readSetting(storage, "purpose") === "mod" ? "mod" : "play";
  for (const choice of purposes) {
    choice.checked = choice.value === saved;
    choice.addEventListener("change", () => saveSetting(storage, "purpose", choice.value));
  }
  $("download-in-high-res").checked = readSetting(storage, "download-textures") === "high-res";
  $("download-in-high-res").addEventListener("change", (event) =>
    saveSetting(storage, "download-textures", event.target.checked ? "high-res" : "classic"),
  );

  $("open-download").addEventListener("click", () => {
    const name = sword.name || toItemName(sword.name);
    offerDownload([sword], toItemName(sword.name), translate("Download {name}", { name }));
  });
  $("download-collection").addEventListener("click", () => {
    const { swords } = collection;
    $("collection").close();
    offerDownload(swords, "MySwords", translate("Download collection ({count})", { count: swords.length }));
  });
  $("download-all").addEventListener("click", () =>
    offerDownload(finishedSwords(), "AllSwords", translate("Download all {count}", { count: DATA.swords.length })),
  );
  $("add-instead").addEventListener("click", () => {
    $("download-options").close();
    addToCollection();
  });
  $("download").addEventListener("click", () => download(offered));
}

/** `title` names the zip and the scripts for modders. The mod for players always has the same name. */
function offerDownload(swords, title, heading) {
  offered = { swords, title };
  $("download-title").textContent = heading;
  $("download-message").textContent = "";
  showCollectionButtons();
  $("download-options").showModal();
}

async function download({ swords, title }) {
  const isForPlaying = document.querySelector("[name=purpose]:checked").value === "play";
  const file = `${isForPlaying ? MOD_NAME : title}.zip`;
  const message = $("download-message");
  $("download").disabled = true;
  message.textContent = translate("Packing the files ...");
  await rest(); // so that the message can be seen
  try {
    const inHighRes = $("download-in-high-res").checked;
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
      message.replaceChildren(translate(text, { file }), " ", ninja);
    } else {
      message.textContent = translate("{file} is ready. README.txt inside explains how to use it.", { file });
    }
  } catch (problem) {
    message.textContent = translate("The download did not work: {problem}", { problem: problem.message });
  } finally {
    $("download").disabled = false;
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
