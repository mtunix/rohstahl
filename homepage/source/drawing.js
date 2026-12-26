// Draws a sword like a plan: a ruler below it and lines from the names to the parts.
//
// The sizes in `measures` are in cm. They are made by kit/measure.mjs: `end`, `tip`, `above` and `below` say how far
// the sword reaches from the middle of the guard, `labels` where the line of each name meets the sword.

const WIDTH = 1160;
const LARGEST_SCALE = 10; // pixels per cm, so that short swords are not blown up
const MARGIN = 0.6; // cm around the sword in the picture, as in kit/build_pictures.py
const SPACE_FOR_NAMES = 58;

/** `names` has the title and the text for each part: { blade: ["Blade", "Hollow leaf"], ... } */
export function drawSword(measures, picture, names, description) {
  const { end, tip, above, below, labels } = measures;
  const length = end + tip;
  const scale = Math.min(WIDTH / length, LARGEST_SCALE);
  const left = (WIDTH - length * scale) / 2;
  const middle = SPACE_FOR_NAMES + Math.max(above, 6) * scale;
  const lowest = middle + Math.max(below, 6) * scale;
  const ruler = lowest + SPACE_FOR_NAMES + 14;

  const drawing = svg("svg", { viewBox: `0 0 ${WIDTH} ${Math.ceil(ruler + 44)}`, role: "img", "aria-label": description });
  drawing.append(
    svg("image", {
      href: picture,
      x: left - MARGIN * scale,
      y: middle - (above + MARGIN) * scale,
      width: (length + 2 * MARGIN) * scale,
      height: (above + below + 2 * MARGIN) * scale,
      preserveAspectRatio: "xMinYMin meet",
    }),
  );
  for (const [part, { along, across }] of Object.entries(labels)) {
    const x = left + along * scale;
    const isAbove = across < 0;
    const start = isAbove ? SPACE_FOR_NAMES - 16 : lowest + 40;
    const stop = middle + across * scale + (isAbove ? -5 : 5);
    drawing.append(svg("path", { class: "name", d: `M${x} ${start}V${stop}` }), ...nameOfPart(names[part], x, sideOf(part, isAbove, x), lowest));
  }
  drawing.append(...drawRuler(left, ruler, length, scale));
  return drawing;
}

/** Names above stand over their line, names below next to it. The pommel's goes to the left if there is room. */
function sideOf(part, isAbove, x) {
  if (isAbove) return "above";
  return part === "pommel" && x > 165 ? "left" : "right";
}

function nameOfPart([title, name], x, side, lowest) {
  const anchor = { above: "middle", left: "end", right: "start" }[side];
  const textX = x + { above: 0, left: -7, right: 7 }[side];
  const top = side === "above" ? 13 : lowest + 22;
  return [
    svg("text", { class: "name title", x: textX, y: top, "text-anchor": anchor }, title),
    svg("text", { class: "name", x: textX, y: top + 18, "text-anchor": anchor }, name),
  ];
}

/** A line every 5 cm, a longer one every 10 cm and a number every 20 cm. */
function drawRuler(left, top, length, scale) {
  let lines = `M${left} ${top}H${left + length * scale}`;
  const numbers = [];
  for (let cm = 0; cm <= length; cm += 5) {
    const x = left + cm * scale;
    lines += `M${x} ${top}v${cm % 10 ? 5 : 10}`;
    if (cm % 20 === 0) numbers.push(svg("text", { class: "number", x, y: top + 16, "text-anchor": "middle" }, cm ? cm : "0 cm"));
  }
  return [svg("path", { class: "ruler", d: lines }), ...numbers];
}

function svg(tag, attributes, text = "") {
  const made = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [name, value] of Object.entries(attributes)) made.setAttribute(name, value);
  made.append(text);
  return made;
}
