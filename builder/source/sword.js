// Puts a sword together from the part shapes in the builder data.
//
// A design is a plain object, for example:
//   { blade: "Hollow leaf", bladeLength: 106, steel: "fullered steel",
//     guard: "Heavy iron cross", guardSurface: "spotted iron",
//     gripShape: "waisted", gripLength: "two-hand", wrapping: "red lattice",
//     secondWrapping: "red lattice" (or null for a grip in one piece), ring: "beast chrome" (or null),
//     pommel: "Silver disc", pommelSurface: "silver disc" }
//
// Sizes are in cm. The guard is at the origin, the blade points to -x.

export function findByName(list, name) {
  const found = list.find((entry) => entry.name === name);
  if (!found) throw new Error(`Unknown name: ${name}`);
  return found;
}

/** Returns triangles: { sheet, points: 3 x [x, y, z], texture: 3 x [u, v] } with v running down. */
export function buildSword(design, data) {
  return [
    ...buildBlade(design, data),
    ...buildGuard(design, data),
    ...buildGrip(design, data),
    ...buildPommel(design, data),
  ];
}

export function buildBlade(design, data) {
  const blade = findByName(data.blades, design.blade);
  // A longer blade gets a little wider and thicker, but less than it gets longer.
  const scale = design.bladeLength / blade.length;
  const stretch = [scale, scale ** 0.5, scale ** 0.25];
  const move = (point) => point.map((value, axis) => value * stretch[axis]);
  return toTriangles(blade.mesh.all, design.steel, data, move);
}

export function buildGuard(design, data) {
  const guard = findByName(data.guards, design.guard);
  const mesh = guard.meshes.any ?? guard.meshes[design.gripLength];
  const turned = kindOf(guard.surface, data) !== kindOf(design.guardSurface, data);
  return toTriangles(mesh.all, design.guardSurface, data, undefined, turned);
}

export function buildGrip(design, data) {
  const shapes = data.grips[design.gripShape][design.gripLength];
  if (!design.secondWrapping) return toTriangles(shapes.whole.wrapping, design.wrapping, data);

  // Two different wrappings share one length of the picture on shorter grips. If both halves are
  // the same, that looks like one wrapping with a ring around it.
  return [
    ...toTriangles(shapes.halves.wrapping, design.wrapping, data),
    ...toTriangles(shapes.halves.second, design.secondWrapping, data),
    ...(design.ring ? toTriangles(shapes.halves.ring, design.ring, data) : []),
  ];
}

export function buildPommel(design, data) {
  const pommel = findByName(data.pommels, design.pommel);
  const start = data.gripLengths[design.gripLength];
  const move = ([x, y, z]) => [x + start, y, z];
  return toTriangles(pommel.mesh.all, design.pommelSurface, data, move);
}

export function lengthOf(triangles) {
  const positions = triangles.flatMap((triangle) => triangle.points.map((point) => point[0]));
  return Math.max(...positions) - Math.min(...positions);
}

export function kindOf(surfaceName, data) {
  return findByName(data.surfaces, surfaceName).kind;
}

/** Surfaces that suit a part: discs only fit disc pommels, everything else can be metal, horn or wood. */
export function surfacesFor(part, data) {
  const kind = kindOf(part.surface, data);
  if (kind === "disc") return data.surfaces.filter((surface) => surface.kind === "disc");
  const woods = ["dark wood", "red wood", "pale wood"];
  return data.surfaces.filter((surface) => surface.kind === "metal" || woods.includes(surface.name));
}

function toTriangles(mesh, surfaceName, data, move = (point) => point, turned = false) {
  const surface = findByName(data.surfaces, surfaceName);
  const corner = (number) => mesh.corners.slice(number * 5, number * 5 + 5);
  const triangles = [];
  for (let i = 0; i < mesh.faces.length; i += 3) {
    const corners = mesh.faces.slice(i, i + 3).map(corner);
    triangles.push({
      sheet: surface.sheet,
      points: corners.map(([x, y, z]) => move([x, y, z])),
      texture: corners.map(([, , , across, along]) =>
        turned ? onSheet(surface, along, across, data) : onSheet(surface, across, along, data),
      ),
    });
  }
  return triangles;
}

/** From a position on a surface (0 to 1) to one on the sheet, two pixels off the border. */
function onSheet(surface, across, along, data) {
  const [left, top, width, height] = surface.box;
  const margin = 2;
  const limit = (value) => Math.min(Math.max(value, 0), 1);
  return [
    (left + margin + limit(across) * (width - 2 * margin)) / data.sheetSize,
    (top + margin + limit(along) * (height - 2 * margin)) / data.sheetSize,
  ];
}
