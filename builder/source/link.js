// A sword as text, as it stands in the address of the page and in the saved collection.
//
// A sword is { name, design, stats: { 1: {...}, 2: {...} } }: the design as in sword.js, the stats by game.

import { OWN, findByName, gripPart, surfacesFor } from "./sword.js";

const STATS = ["damage", "strength", "value", "range"];
const LONGEST_NAME = 40;

/** A copy of a finished sword, with its English or German name. */
export function startFrom(name, data, language = "en") {
  const { german, design, gothic1, gothic2 } = findByName(data.swords, name);
  return { name: language === "de" ? german : name, design: { ...design }, stats: { 1: { ...gothic1 }, 2: { ...gothic2 } } };
}

export function toLink({ name, design, stats }) {
  const parts = { name, ...design };
  for (const game of [1, 2]) parts[`gothic${game}`] = STATS.map((key) => stats[game][key]).join("-");
  const filled = Object.entries(parts).filter(([, value]) => value !== null);
  return new URLSearchParams(filled).toString();
}

/** Returns null if there is no sword in the text. Anything unknown is replaced by that of the finished sword `fallback`. */
export function readLink(text, data, fallback) {
  const link = new URLSearchParams(text);
  if (!link.has("blade")) return null;
  const result = startFrom(fallback, data);
  const { design } = result;

  const isOneOf = (list) => (value) => list.some((entry) => entry.name === value);
  const surfacesOfKind = (kind) => data.surfaces.filter((surface) => surface.kind === kind);
  const allowed = {
    blade: isOneOf(data.blades),
    guard: isOneOf(data.guards),
    pommel: isOneOf(data.pommels),
    gripShape: (value) => Object.hasOwn(data.grips, value),
    gripLength: (value) => Object.hasOwn(data.gripLengths, value),
    secondWrapping: isOneOf(surfacesOfKind("wrapping")),
    ring: isOneOf(surfacesOfKind("metal")),
  };
  for (const [key, isAllowed] of Object.entries(allowed)) {
    if (isAllowed(link.get(key))) design[key] = link.get(key);
  }
  for (const [setting, part] of [
    ["steel", findByName(data.blades, design.blade)],
    ["guardSurface", findByName(data.guards, design.guard)],
    ["wrapping", { ...gripPart(design.gripShape, data), surface: firstWrapping(design.gripShape, data) }],
    ["pommelSurface", findByName(data.pommels, design.pommel)],
  ]) {
    const surface = link.get(setting);
    design[setting] = isOneOf(surfacesFor(part, data))(surface) ? surface : part.surface;
  }
  const isInOnePiece = Boolean(data.grips[design.gripShape].own);
  for (const optional of ["secondWrapping", "ring"]) if (isInOnePiece || !link.has(optional)) design[optional] = null;
  design.bladeLength = clamp(link.get("bladeLength"), 35, 130, findByName(data.blades, design.blade).length);
  if (link.has("name")) result.name = link.get("name").slice(0, LONGEST_NAME);

  for (const game of [1, 2]) {
    const numbers = (link.get(`gothic${game}`) ?? "").split("-");
    STATS.forEach((key, i) => {
      result.stats[game][key] = clamp(numbers[i], 0, 99999, result.stats[game][key]);
    });
  }
  return result;
}

/** The wrapping a grip shape starts with. */
export function firstWrapping(shape, data) {
  return data.grips[shape].own ? OWN : data.firstWrapping;
}

export function clamp(value, low, high, fallback) {
  const number = Number.parseFloat(value);
  return Number.isFinite(number) ? Math.min(Math.max(number, low), high) : fallback;
}
