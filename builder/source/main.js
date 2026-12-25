// The page: shows the choices, keeps the current design and downloads the sword.
/* global DATA, SHEET_IMAGES */

import {
  buildBlade, buildGrip, buildGuard, buildPommel, buildSword, findByName, lengthOf, surfacesFor,
} from "./sword.js";
import { writeModelFile } from "./model_file.js";
import { GAMES, toItemName, toWindowsText, writeItemScript } from "./item_script.js";
import { writeZip } from "./zip_file.js";
import { writeTextureFile } from "./texture_file.js";
import { Viewer } from "./viewer.js";

const GRIP_LENGTH_LABELS = { "one-hand": "One hand", "hand-and-a-half": "Hand and a half", "two-hand": "Two hands" };
const STAT_LABELS = { damage: "Damage", strength: "Strength needed", value: "Value", range: "Range" };
const GRIP_SHAPE_LABELS = { straight: "Straight", bottle: "Bottle", waisted: "Waisted", stick: "Stick" };
const FIRST_SWORD = "Red Leaf";

const $ = (id) => document.getElementById(id);
const isOneOf = (list) => (value) => list.some((entry) => entry.name === value);
const surfacesOfKind = (kind) => DATA.surfaces.filter((surface) => surface.kind === kind);

let sword; // { name, design, stats: { 1: {...}, 2: {...} } }
let viewer;
let images;
let sheetAddresses;

async function start() {
  try {
    images = await loadImages();
    viewer = new Viewer($("picture"), images);
  } catch (problem) {
    $("message").textContent = problem.message;
    return;
  }
  fillStartingPoints();
  sword = readLink() ?? startFrom(FIRST_SWORD);
  drawChoices();
  connectControls();
  update();
}

async function loadImages() {
  const loaded = {};
  sheetAddresses = {};
  for (const [name, address] of Object.entries(SHEET_IMAGES)) {
    const picture = new Image();
    picture.src = address;
    await picture.decode();
    loaded[name] = picture;
    sheetAddresses[name] = `url("${address}")`;
  }
  return loaded;
}

// --- the current sword -------------------------------------------------------------------------

function startFrom(name) {
  const { design, gothic1, gothic2 } = findByName(DATA.swords, name);
  return { name, design: { ...design }, stats: { 1: { ...gothic1 }, 2: { ...gothic2 } } };
}

function change(changes) {
  Object.assign(sword.design, changes);
  if ("bladeLength" in changes || "gripLength" in changes) suggestRange();
  update();
}

/** The games' own weapons reach about as far as they are long, in Gothic II a little less. */
function suggestRange() {
  const length = lengthOf(buildSword(sword.design, DATA));
  sword.stats[1].range = Math.round((length * 1.05) / 10) * 10;
  sword.stats[2].range = Math.round((length * 0.8) / 5) * 5;
}

function surprise() {
  const pick = (list) => list[Math.floor(Math.random() * list.length)];
  const blade = pick(DATA.blades);
  const guard = pick(DATA.guards);
  const pommel = pick(DATA.pommels);
  const wrappings = surfacesOfKind("wrapping");
  const gripLength = blade.length < 75 ? "one-hand" : blade.length < 92 ? pick(Object.keys(DATA.gripLengths)) : "two-hand";
  const wrapping = pick(wrappings).name;
  const inHalves = gripLength === "two-hand" || Math.random() < 0.3;
  // Guard and pommel usually keep the material they were designed with, so that most results look sensible.
  const surfaceOf = (part) => (Math.random() < 0.6 ? part.surface : pick(surfacesFor(part, DATA)).name);

  sword.design = {
    blade: blade.name,
    bladeLength: Math.round(blade.length),
    steel: Math.random() < 0.5 ? blade.surface : pick(surfacesOfKind("steel")).name,
    guard: guard.name,
    guardSurface: surfaceOf(guard),
    gripShape: pick(Object.keys(DATA.grips)),
    gripLength,
    wrapping,
    secondWrapping: inHalves ? (Math.random() < 0.5 ? wrapping : pick(wrappings).name) : null,
    ring: inHalves ? pick(surfacesOfKind("metal")).name : null,
    pommel: pommel.name,
    pommelSurface: surfaceOf(pommel),
  };
  suggestRange();
  update();
}

// --- link to a sword ---------------------------------------------------------------------------

function writeLink() {
  const parts = { name: sword.name, ...sword.design };
  for (const game of [1, 2]) parts[`gothic${game}`] = Object.keys(STAT_LABELS).map((key) => sword.stats[game][key]).join("-");
  const filled = Object.entries(parts).filter(([, value]) => value !== null);
  history.replaceState(null, "", `#${new URLSearchParams(filled)}`);
}

/** Reads the sword from the address of the page. Anything unknown is replaced by the first sword. */
function readLink() {
  const link = new URLSearchParams(location.hash.slice(1));
  if (!link.has("blade")) return null;
  const result = startFrom(FIRST_SWORD);
  const { design } = result;

  const allowed = {
    blade: isOneOf(DATA.blades),
    guard: isOneOf(DATA.guards),
    pommel: isOneOf(DATA.pommels),
    gripShape: (value) => Object.hasOwn(DATA.grips, value),
    gripLength: (value) => Object.hasOwn(DATA.gripLengths, value),
    steel: isOneOf(surfacesOfKind("steel")),
    wrapping: isOneOf(surfacesOfKind("wrapping")),
    secondWrapping: isOneOf(surfacesOfKind("wrapping")),
    ring: isOneOf(surfacesOfKind("metal")),
  };
  for (const [key, isAllowed] of Object.entries(allowed)) {
    if (isAllowed(link.get(key))) design[key] = link.get(key);
  }
  for (const [part, list] of [["guard", DATA.guards], ["pommel", DATA.pommels]]) {
    const chosen = findByName(list, design[part]);
    const surface = link.get(`${part}Surface`);
    design[`${part}Surface`] = isOneOf(surfacesFor(chosen, DATA))(surface) ? surface : chosen.surface;
  }
  for (const optional of ["secondWrapping", "ring"]) if (!link.has(optional)) design[optional] = null;
  design.bladeLength = clamp(link.get("bladeLength"), 35, 130, findByName(DATA.blades, design.blade).length);
  if (link.has("name")) result.name = link.get("name").slice(0, 40);

  for (const game of [1, 2]) {
    const numbers = (link.get(`gothic${game}`) ?? "").split("-");
    Object.keys(STAT_LABELS).forEach((key, i) => {
      result.stats[game][key] = clamp(numbers[i], 0, 99999, result.stats[game][key]);
    });
  }
  return result;
}

function clamp(value, low, high, fallback) {
  const number = Number.parseFloat(value);
  return Number.isFinite(number) ? Math.min(Math.max(number, low), high) : fallback;
}

// --- choices -----------------------------------------------------------------------------------

function fillStartingPoints() {
  const select = $("starting-point");
  select.append(new Option("Choose a sword", ""));
  for (const tier of new Set(DATA.swords.map((entry) => entry.tier))) {
    const group = document.createElement("optgroup");
    group.label = tier[0].toUpperCase() + tier.slice(1);
    for (const entry of DATA.swords.filter((other) => other.tier === tier)) group.append(new Option(entry.name));
    select.append(group);
  }
}

function drawChoices() {
  const camera = createCamera();
  const example = startFrom(FIRST_SWORD).design;

  for (const blade of DATA.blades) {
    const design = { ...example, blade: blade.name, bladeLength: blade.length, steel: blade.surface };
    addShape("blade-shapes", "blade", blade.name, camera(buildBlade(design, DATA), 380, 92), () =>
      change({ blade: blade.name, bladeLength: Math.round(blade.length), steel: blade.surface }),
    );
  }
  for (const guard of DATA.guards) {
    const design = { ...example, guard: guard.name, guardSurface: guard.surface, gripLength: "one-hand" };
    addShape("guard-shapes", "guard", guard.name, camera(buildGuard(design, DATA), 220, 176), () =>
      change({ guard: guard.name, guardSurface: guard.surface }),
    );
  }
  for (const [shape, label] of Object.entries(GRIP_SHAPE_LABELS)) {
    const design = { ...example, gripShape: shape, gripLength: "one-hand", wrapping: "brown leather", secondWrapping: null };
    addShape("grip-shapes", "gripShape", shape, camera(buildGrip(design, DATA), 380, 92), () =>
      change({ gripShape: shape }), label,
    );
  }
  for (const pommel of DATA.pommels) {
    const design = { ...example, pommel: pommel.name, pommelSurface: pommel.surface };
    addShape("pommel-shapes", "pommel", pommel.name, camera(buildPommel(design, DATA), 220, 176, 0.72), () =>
      change({ pommel: pommel.name, pommelSurface: pommel.surface }),
    );
  }

  addSurfaces("blade-surfaces", "steel", surfacesOfKind("steel"));
  addSurfaces("grip-surfaces", "wrapping", surfacesOfKind("wrapping"));
  addSurfaces("second-surfaces", "secondWrapping", surfacesOfKind("wrapping"));
  addSurfaces("ring-surfaces", "ring", surfacesOfKind("metal"));

  for (const [length, label] of Object.entries(GRIP_LENGTH_LABELS)) {
    addChoice("grip-lengths", "gripLength", length, label, () => change({ gripLength: length }));
  }
  addChoice("grip-halves", "inHalves", "false", "Grip in one piece", () =>
    change({ secondWrapping: null, ring: null }),
  );
  addChoice("grip-halves", "inHalves", "true", "Two halves with a ring", () =>
    change({ secondWrapping: sword.design.wrapping, ring: "polished steel" }),
  );
  addChoice("no-ring", "ring", "none", "No ring", () => change({ ring: null }));
  drawStats();
}

/** Takes pictures of single parts. */
function createCamera() {
  const canvas = document.createElement("canvas");
  const camera = new Viewer(canvas, images);
  return (triangles, width, height, margin = 0.94) => {
    canvas.width = width;
    canvas.height = height;
    Object.assign(camera.view, { tilt: 0.35, turn: 0.25, margin });
    camera.show(triangles);
    return canvas.toDataURL();
  };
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

function addShape(place, setting, value, picture, onClick, label = value) {
  const image = new Image();
  image.src = picture;
  image.alt = "";
  addChoice(place, setting, value, label, onClick).prepend(image);
}

function addSurfaces(place, setting, surfaces) {
  $(place).replaceChildren();
  for (const surface of surfaces) {
    const label = surface.name[0].toUpperCase() + surface.name.slice(1);
    const swatch = document.createElement("i");
    showSurface(swatch, surface);
    addChoice(place, setting, surface.name, label, () => change({ [setting]: surface.name })).prepend(swatch);
  }
}

/** Shows a piece of a texture sheet as large as it is on the sheet, or a little smaller. */
function showSurface(swatch, surface) {
  const [left, top, width, height] = surface.box;
  const image = images[surface.sheet];
  const canvas = document.createElement("canvas");
  // Steels and wrappings stand upright on the sheet, so they are shown lying down.
  const upright = height > width;
  canvas.width = upright ? Math.min(height, 150) : width;
  canvas.height = upright ? width : height;
  const context = canvas.getContext("2d");
  if (upright) {
    context.rotate(-Math.PI / 2);
    const bottom = surface.kind === "steel" ? top + height * 0.62 : top;
    context.drawImage(image, left, bottom, width, canvas.width, -width, 0, width, canvas.width);
  } else {
    context.drawImage(image, left, top, width, height, 0, 0, width, height);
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
    for (const [key, label] of Object.entries(STAT_LABELS)) {
      const input = Object.assign(document.createElement("input"), { type: "number", min: 0, max: 99999, id: `stat-${game}-${key}` });
      input.setAttribute("aria-label", `${label}, ${title}`);
      input.addEventListener("input", () => {
        sword.stats[game][key] = Math.round(clamp(input.value, 0, 99999, 0));
        writeLink();
      });
      const cell = document.createElement("td");
      cell.dataset.label = label;
      cell.append(input);
      row.append(cell);
    }
    $("stats").append(row);
  }
}

// --- showing the current sword -----------------------------------------------------------------

let shownParts = {};

function update() {
  const { design } = sword;
  const triangles = buildSword(design, DATA);
  viewer.show(triangles);
  $("facts").textContent = `${Math.round(lengthOf(triangles))} cm, ${triangles.length} triangles`;

  // Which materials suit a guard or pommel depends on its shape.
  if (shownParts.guard !== design.guard) {
    addSurfaces("guard-surfaces", "guardSurface", surfacesFor(findByName(DATA.guards, design.guard), DATA));
  }
  if (shownParts.pommel !== design.pommel) {
    addSurfaces("pommel-surfaces", "pommelSurface", surfacesFor(findByName(DATA.pommels, design.pommel), DATA));
  }
  shownParts = { guard: design.guard, pommel: design.pommel };

  const values = { ...design, inHalves: String(design.secondWrapping !== null), ring: design.ring ?? "none" };
  for (const button of document.querySelectorAll("[data-setting]")) {
    button.setAttribute("aria-pressed", values[button.dataset.setting] === button.dataset.value);
  }
  $("lower-half").hidden = design.secondWrapping === null;
  $("blade-length").value = design.bladeLength;
  $("blade-length-value").textContent = `${Math.round(design.bladeLength)} cm`;
  if (document.activeElement !== $("sword-name")) $("sword-name").value = sword.name;
  $("item-name").textContent = toItemName(sword.name);
  for (const game of [1, 2]) {
    for (const key of Object.keys(STAT_LABELS)) $(`stat-${game}-${key}`).value = sword.stats[game][key];
  }
  writeLink();
}

function fitPicture() {
  const canvas = $("picture");
  const sharpness = Math.min(window.devicePixelRatio || 1, 2);
  canvas.width = Math.round(canvas.clientWidth * sharpness);
  canvas.height = Math.round(canvas.clientHeight * sharpness);
  viewer.draw();
}

function look(view) {
  Object.assign(viewer.view, view);
  viewer.draw();
}

const SIDE_VIEW = { turn: 0, tilt: 0.3, zoom: 1, shift: [0, 0] };
const HILT_VIEW = { turn: 0.35, tilt: 0.35, zoom: 3.2, shift: [2.05, 0] };

// --- controls ----------------------------------------------------------------------------------

function connectControls() {
  look(SIDE_VIEW);
  new ResizeObserver(fitPicture).observe($("picture"));
  $("side-view").addEventListener("click", () => look(SIDE_VIEW));
  $("hilt-view").addEventListener("click", () => look(HILT_VIEW));
  connectMouse($("picture"));
  connectTabs();

  $("blade-length").addEventListener("input", (event) => change({ bladeLength: Number(event.target.value) }));
  $("original-length").addEventListener("click", () =>
    change({ bladeLength: Math.round(findByName(DATA.blades, sword.design.blade).length) }),
  );
  $("sword-name").addEventListener("input", (event) => {
    sword.name = event.target.value;
    update();
  });
  $("starting-point").addEventListener("change", (event) => {
    sword = startFrom(event.target.value);
    event.target.value = ""; // so that the same sword can be chosen again
    update();
  });
  $("surprise").addEventListener("click", surprise);
  $("copy-link").addEventListener("click", copyLink);
  $("download").addEventListener("click", download);
  window.addEventListener("hashchange", () => {
    sword = readLink() ?? sword;
    update();
  });
}

function connectMouse(canvas) {
  let last = null;
  canvas.addEventListener("pointerdown", (event) => {
    last = [event.clientX, event.clientY];
    canvas.setPointerCapture(event.pointerId);
  });
  canvas.addEventListener("pointermove", (event) => {
    if (!last) return;
    const { turn, tilt } = viewer.view;
    look({ turn: turn + (event.clientX - last[0]) * 0.008, tilt: tilt + (event.clientY - last[1]) * 0.01 });
    last = [event.clientX, event.clientY];
  });
  for (const ending of ["pointerup", "pointercancel"]) canvas.addEventListener(ending, () => (last = null));
}

function connectTabs() {
  const tabs = [...document.querySelectorAll("[role=tab]")];
  const open = (chosen) => {
    for (const tab of tabs) {
      tab.setAttribute("aria-selected", tab === chosen);
      tab.tabIndex = tab === chosen ? 0 : -1;
      $(tab.getAttribute("aria-controls")).hidden = tab !== chosen;
    }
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
  open(tabs[0]);
}

async function copyLink() {
  try {
    await navigator.clipboard.writeText(location.href);
    $("message").textContent = "Link copied.";
  } catch {
    $("message").textContent = "The browser did not allow copying. The link is in the address bar.";
  }
}

// --- download ----------------------------------------------------------------------------------

async function download() {
  const button = $("download");
  button.disabled = true;
  try {
    const itemName = toItemName(sword.name);
    const link = document.createElement("a");
    link.href = URL.createObjectURL(await writeZip(collectFiles(itemName)));
    link.download = `${itemName}.zip`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 60000);
    $("message").textContent = `${itemName}.zip is ready. README.txt inside explains how to use it.`;
  } catch (problem) {
    $("message").textContent = `The download did not work: ${problem.message}`;
  } finally {
    button.disabled = false;
  }
}

function collectFiles(itemName) {
  const { name, design, stats } = sword;
  const triangles = buildSword(design, DATA);
  const files = { [`Meshes/${itemName}.3DS`]: writeModelFile(itemName, triangles) };

  for (const sheet of new Set(triangles.map((triangle) => triangle.sheet))) {
    files[`Textures/${sheet}.TGA`] = writeTextureFile(images[sheet]);
  }
  for (const game of [1, 2]) {
    const script = writeItemScript({
      name: name || itemName,
      itemName,
      twoHanded: design.gripLength === "two-hand",
      stats: stats[game],
      parts: [design.blade, design.guard, design.wrapping, design.pommel].join(" / "),
      game,
    });
    files[`Scripts/${itemName}_G${game}.d`] = toWindowsText(script);
  }
  files["README.txt"] = new TextEncoder().encode(writeReadme(itemName));
  return files;
}

function writeReadme(itemName) {
  // A page opened from the hard disk has an address with private folder names in it.
  const isOnline = location.protocol.startsWith("http");
  const backToBuilder = isOnline
    ? ["To change the sword, open this link:", location.href]
    : ["To change the sword, open the builder and add this to its address:", location.hash];
  return [
    `${sword.name || itemName}, made with the New Blades sword builder`,
    "",
    "HOW TO GET THE SWORD INTO YOUR MOD",
    "",
    "  1. Copy the file from Meshes to _work\\Data\\Meshes\\.",
    "  2. Copy the files from Textures to _work\\Data\\Textures\\. All swords from the",
    "     builder share them, so you need them only once.",
    "  3. Put the script for your game next to your items and list it in Gothic.src,",
    "     after the constants and classes. G1 is Gothic 1, G2 is Gothic II.",
    "  4. Parse the scripts again. The game converts model and textures the first",
    "     time it shows them.",
    `  5. To test, type in the console:  insert ${itemName}`,
    "",
    ...backToBuilder,
    "",
  ].join("\r\n");
}

start();
