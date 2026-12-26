// Measures a finished sword for the drawing on the homepage. All results are in cm.

import { buildBlade, buildGrip, buildGuard, buildPommel } from "../builder/source/sword.js";

/**
 * In the drawing the pommel is on the left and the blade points to the right. `along` runs from the end of the
 * pommel to the right, `across` from the middle of the sword down.
 */
export function measure(design, data) {
  const parts = { blade: buildBlade, guard: buildGuard, grip: buildGrip, pommel: buildPommel };
  const triangles = Object.fromEntries(Object.entries(parts).map(([part, build]) => [part, build(design, data)]));
  const all = Object.values(triangles).flat();
  const end = largest(all, ([x]) => x);
  const tip = largest(all, ([x]) => -x);
  const gripLength = data.gripLengths[design.gripLength];
  const pommelEnd = largest(triangles.pommel, ([x]) => x);

  const places = {
    blade: { x: -tip * 0.55, isAbove: true },
    guard: { x: 0, isAbove: false },
    grip: { x: gripLength / 2, isAbove: true },
    pommel: { x: (gripLength + pommelEnd) / 2, isAbove: false },
  };
  const labels = {};
  for (const [part, { x, isAbove }] of Object.entries(places)) {
    const across = edgeAt(part === "pommel" ? triangles.pommel : all, x, isAbove);
    labels[part] = { along: round(end - x), across: round(across) };
  }
  return { end: round(end), tip: round(tip), above: round(largest(all, ([, y]) => -y)), below: round(largest(all, ([, y]) => y)), labels };
}

function largest(triangles, valueOf) {
  return Math.max(...triangles.flatMap((triangle) => triangle.points.map(valueOf)));
}

/** Where the outline of the sword is at x: the highest or the lowest point. */
function edgeAt(triangles, x, isAbove) {
  const found = [];
  for (const { points } of triangles) {
    points.forEach((from, i) => {
      const to = points[(i + 1) % 3];
      const share = (x - from[0]) / (to[0] - from[0]);
      if (share >= 0 && share <= 1) found.push(from[1] + (to[1] - from[1]) * share);
    });
  }
  if (!found.length) return isAbove ? -1 : 1;
  return isAbove ? Math.min(...found) : Math.max(...found);
}

function round(value) {
  return Math.round(value * 100) / 100;
}
