// Shows the wall of swords, the closer look at one of them and the examples from the builder.
//
// PAGE is put in by kit/build_homepage.mjs: { swords, variants, partCounts, pictures, builder }

import { drawSword } from "./drawing.js";
import { LANGUAGES, currentLanguage, preferredLanguage, switchLanguage, translate, translateName, translatePage, useLanguage } from "../../builder/source/language.js";

const $ = (id) => document.getElementById(id);
const WALL_SCALE = 0.42; // of the pictures, which have 7 pixels per cm

const STYLES = {
  temple: "Jharkendar", wild: "Horn and marsh", dark: "Dark", ornate: "Ornate", worn: "Worn", plain: "Plain",
};
const HANDS = {
  one: { label: "One-handed", gripLengths: ["one-hand"] },
  long: { label: "Long and two-handed", gripLengths: ["hand-and-a-half", "two-hand"] },
};
const GRIP_LENGTHS = { "one-hand": "One hand", "hand-and-a-half": "Hand and a half", "two-hand": "Two hands" };

const filter = { hand: "", style: "" }; // empty shows everything
let storage = null;
let shown = null; // the sword in the closer look

function start() {
  try {
    storage = window.localStorage;
  } catch {
    // Switched off in this browser. The language is then not remembered.
  }
  useLanguage(preferredLanguage(location.hash.slice(1), storage, navigator.language));
  document.title = translate(document.title);
  translatePage(document.documentElement);

  $("intro").textContent = translate(
    "{count} new swords for Gothic 1 and Gothic II. Take them as they are, or change them until they are yours.",
    { count: PAGE.swords.length },
  );
  $("parts").textContent = translate(
    "The builder has {blades} blades, {guards} guards, {grips} grips and {pommels} pommels, and every part fits every other. Click one of these to change it further.",
    PAGE.partCounts,
  );
  $("new-designs").textContent = translate(
    "{names}: painted from scratch, one sheet for each sword. Nothing in them comes from the games.",
    { names: PAGE.swords.filter((sword) => sword.isNew).map(nameOf).join(", ") },
  );
  drawFilter("hand-filter", "hand", { "": "All", one: HANDS.one.label, long: HANDS.long.label });
  drawFilter("style-filter", "style", { "": "All styles", ...STYLES });
  drawWall();
  drawVariants();
  connectLinks();
  connectDetails();
}

function nameOf(entry) {
  return currentLanguage() === "de" ? entry.german : entry.name;
}

function element(tag, properties = {}, ...children) {
  const made = Object.assign(document.createElement(tag), properties);
  made.append(...children);
  return made;
}

/** The width and height keep the place free until the picture is there. */
function pictureOf(entry, view, scale) {
  const { width, height } = entry.sizes[view];
  return Object.assign(new Image(), {
    loading: "lazy",
    width: Math.round(width * scale),
    height: Math.round(height * scale),
    src: `${PAGE.pictures}/${entry.file}-${view}.webp`,
    alt: "",
  });
}

// --- wall --------------------------------------------------------------------------------------

function drawFilter(place, key, labels) {
  for (const [value, label] of Object.entries(labels)) {
    const button = element("button", { textContent: translate(label) });
    button.setAttribute("aria-pressed", filter[key] === value);
    button.addEventListener("click", () => {
      filter[key] = value;
      for (const other of $(place).children) other.setAttribute("aria-pressed", other === button);
      drawWall();
    });
    $(place).append(button);
  }
}

/** One rack for each style. A sword that has several styles hangs in the first one, unless another one was chosen. */
function drawWall() {
  const racks = [];
  for (const [style, label] of Object.entries(STYLES)) {
    if (filter.style && filter.style !== style) continue;
    const swords = PAGE.swords.filter((sword) => fitsFilter(sword) && (filter.style || mainStyleOf(sword) === style));
    if (!swords.length) continue;
    const row = element("div", {}, ...swords.map(hangingSword));
    racks.push(element("section", { className: "rack" }, element("h3", { textContent: translate(label) }), row));
  }
  $("wall").replaceChildren(...racks);
  $("nothing").hidden = racks.length > 0;
}

function mainStyleOf(sword) {
  return Object.keys(STYLES).find((style) => sword.styles.includes(style));
}

function fitsFilter(sword) {
  const hasHand = !filter.hand || HANDS[filter.hand].gripLengths.includes(sword.design.gripLength);
  return hasHand && (!filter.style || sword.styles.includes(filter.style));
}

function hangingSword(sword) {
  const button = element("button", { className: "sword" }, pictureOf(sword, "wall", WALL_SCALE), element("b", { textContent: nameOf(sword) }));
  button.addEventListener("click", () => showDetails(sword));
  return button;
}

// --- closer look -------------------------------------------------------------------------------

function showDetails(sword) {
  shown = sword;
  const { design } = sword;
  $("sword-name").textContent = nameOf(sword);
  $("sword-facts").textContent = translate("{hands}, {length} cm", {
    hands: translate(GRIP_LENGTHS[design.gripLength]),
    length: sword.length,
  });

  const describePart = (title, name) => [translate(title), capitalised(translateName(name))];
  const parts = {
    blade: describePart("Blade", design.blade),
    guard: describePart("Guard", design.guard),
    grip: describePart("Grip", gripOf(design)),
    pommel: describePart("Pommel", design.pommel),
  };
  const picture = `${PAGE.pictures}/${sword.file}-side.webp`;
  $("sword-drawing").replaceChildren(drawSword(sword.measures, picture, parts, nameOf(sword)));
  // On small screens the names are in a list, because they would be too small in the drawing.
  $("sword-parts").replaceChildren(
    ...Object.values(parts).flatMap(([title, name]) => [element("dt", { textContent: title }), element("dd", { textContent: name })]),
  );
  $("sword-stats").replaceChildren(statsOf("Gothic 1", sword.gothic1), statsOf("Gothic II", sword.gothic2));
  $("change").href = builderLink(sword);
  history.replaceState(null, "", `#sword=${sword.file}`);
  if (!$("details").open) $("details").showModal();
}

/** Some grips are named after their shape, such as "straight". Their wrapping says more. */
function gripOf(design) {
  return design.wrapping === "own" ? design.gripShape : design.wrapping.replace(/^original /, "");
}

function capitalised(text) {
  return text[0].toUpperCase() + text.slice(1);
}

function statsOf(game, { damage, strength, value }) {
  const numbers = Object.entries({ "Damage": damage, "Strength needed": strength, "Value": value });
  const texts = numbers.map(([label, number]) => element("span", {}, `${translate(label)} `, element("i", { textContent: number })));
  return element("p", {}, element("b", { textContent: game }), ...texts);
}

/** In the order of the wall. */
function showNeighbour(step) {
  const inOrder = Object.keys(STYLES).flatMap((style) =>
    PAGE.swords.filter((sword) => fitsFilter(sword) && (filter.style ? style === filter.style : mainStyleOf(sword) === style)),
  );
  showDetails(inOrder[(inOrder.indexOf(shown) + step + inOrder.length) % inOrder.length]);
}

function connectDetails() {
  $("close").addEventListener("click", () => $("details").close());
  $("previous").addEventListener("click", () => showNeighbour(-1));
  $("next").addEventListener("click", () => showNeighbour(1));
  $("details").addEventListener("keydown", (event) => {
    if (event.key === "ArrowLeft") showNeighbour(-1);
    if (event.key === "ArrowRight") showNeighbour(1);
  });
  // A click on the dark area around the window hits the dialog itself.
  $("details").addEventListener("click", (event) => {
    const box = $("details").getBoundingClientRect();
    const isInside = event.clientX > box.left && event.clientX < box.right && event.clientY > box.top && event.clientY < box.bottom;
    if (event.target === $("details") && !isInside) $("details").close();
  });
  $("details").addEventListener("close", () => history.replaceState(null, "", location.pathname + location.search));

  const wanted = new URLSearchParams(location.hash.slice(1)).get("sword");
  const linked = PAGE.swords.find((sword) => sword.file === wanted);
  if (linked) showDetails(linked);
}

// --- builder -----------------------------------------------------------------------------------

function builderLink(entry) {
  return `${PAGE.builder}#${entry.links[currentLanguage()]}&lang=${currentLanguage()}`;
}

function drawVariants() {
  for (const variant of PAGE.variants) {
    const { steel, guard, wrapping, pommel } = variant.design;
    const parts = [steel, guard, wrapping, pommel].map((part) => capitalised(translateName(part))).join(", ");
    const text = element("span", { textContent: parts });
    const link = element("a", { href: builderLink(variant) }, pictureOf(variant, "side", 1), element("b", { textContent: nameOf(variant) }), text);
    $("variants").append(link);
  }
}

/** Links to the builder take the language along. The button names the other language. */
function connectLinks() {
  for (const link of document.querySelectorAll("[data-builder]")) {
    link.href += `${link.href.includes("#") ? "&" : "#"}lang=${currentLanguage()}`;
  }
  const other = Object.keys(LANGUAGES).find((language) => language !== currentLanguage());
  $("language").textContent = LANGUAGES[other];
  $("language").lang = other;
  $("language").addEventListener("click", () => switchLanguage(other, storage));
}

start();
