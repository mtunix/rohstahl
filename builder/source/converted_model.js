// Writes a model the way the games store it after converting a .3DS: as .MRM.
//
// With this file in a mod, the game has nothing to convert. The file has three parts: a list of blocks with
// corners and triangles, a table that says where each block is, and the materials.
// The games can leave out triangles of far away models. Swords are small enough to be always drawn in full.

import { floats, integers, plainText, shorts, text } from "./bytes.js";
import { toGameDirection } from "./model_file.js";

const MODEL = 0xb100;
const END_OF_MODEL = 0xb1ff;
const VERSIONS = { 1: 0x0305, 2: 0x0905 };
const MATERIAL_VERSIONS = { 1: 0x4400, 2: 0x9c03 };
const SMOOTH_BELOW = Math.cos((60 * Math.PI) / 180); // edges that are sharper than 60 degrees stay sharp
const NEVER_LEFT_OUT = 0xffff;
const EMPTY = { bytes: [], count: 0 };

/**
 * `triangles` as returned by buildSword. `sheetFacts` has { width, height, colour: [red, green, blue] } by sheet,
 * `game` is 1 or 2. Returns the bytes of the file.
 */
export function writeConvertedModel(triangles, sheetFacts, game) {
  const sheets = [...new Set(triangles.map((triangle) => triangle.sheet))].sort();
  const { positions, faces } = sharePositions(triangles);
  shade(faces, positions);

  const blocks = [];
  let size = 0;
  /** Appends a block and returns its entry for the table: place and number of things in it. */
  const append = ({ bytes, count }) => {
    const entry = [size, count];
    blocks.push(bytes);
    size += bytes.length;
    return entry;
  };
  const positionEntries = [...append({ bytes: floats(positions.flat()), count: positions.length }), ...append(EMPTY)];
  const pieces = sheets.map((sheet) => {
    const facesOfSheet = faces.filter((face) => face.sheet === sheet);
    return describePiece(facesOfSheet, positions.length).flatMap(append);
  });

  const content = [
    ...shorts([VERSIONS[game]]),
    ...integers([size]),
    ...blocks.flat(),
    sheets.length,
    ...integers(positionEntries),
    ...pieces.flatMap(integers),
    ...describeMaterials(sheets, sheetFacts, game),
    ...(game === 2 ? [0] : []), // nothing on the model is see-through
    ...describeBox(positions),
  ];
  return new Uint8Array([
    ...shorts([MODEL]), ...integers([content.length]), ...content,
    ...shorts([END_OF_MODEL]), ...integers([0]),
  ]);
}

/** The axes of the games are x along the sword, y up and z across; the .3DS import swaps the last two. */
function toGamePoint(point) {
  const [x, y, z] = toGameDirection(point);
  return [x, z, y];
}

function sharePositions(triangles) {
  const numbers = new Map();
  const positions = [];
  const numberOf = (point) => {
    const key = point.map((value) => value.toFixed(4)).join(" ");
    if (!numbers.has(key)) {
      numbers.set(key, positions.length);
      positions.push(point);
    }
    return numbers.get(key);
  };
  const faces = triangles.map(({ sheet, points, texture }) => ({
    sheet,
    texture,
    corners: points.map((point) => numberOf(toGamePoint(point))),
  }));
  // A triangle without an area cannot be seen and has no direction.
  return { positions, faces: faces.filter(({ corners }) => new Set(corners).size === 3) };
}

/** Gives every face its direction and every corner the average direction of the faces that meet there smoothly. */
function shade(faces, positions) {
  const facesAt = positions.map(() => []);
  for (const face of faces) {
    const points = face.corners.map((number) => positions[number]);
    face.direction = directionOf(points);
    [face.pointOnPlane] = points;
    for (const number of face.corners) facesAt[number].push(face);
  }
  for (const face of faces) {
    face.normals = face.corners.map((number) => {
      const smooth = facesAt[number].filter((other) => dot(face.direction, other.direction) >= SMOOTH_BELOW - 1e-6);
      return toUnitLength([0, 1, 2].map((axis) => smooth.reduce((sum, { direction }) => sum + direction[axis], 0)));
    });
  }
}

/** All blocks for the triangles with one texture, in the order of the table. */
function describePiece(faces, positionCount) {
  const corners = shareEqual(
    faces.flatMap((face) =>
      face.corners.map((number, i) => [...floats([...face.normals[i], ...face.texture[i]]), ...shorts([number, 0])]),
    ),
  );
  const planes = shareEqual(
    faces.map((face) => floats([dot(face.direction, face.pointOnPlane), ...face.direction])),
  );
  const allSteps = Array.from({ length: positionCount + 1 }, () => [faces.length, corners.list.length]);
  return [
    { bytes: shorts(corners.numbers), count: faces.length },
    { bytes: corners.list.flat(), count: corners.list.length },
    EMPTY, // colours
    { bytes: shorts(planes.numbers), count: faces.length },
    { bytes: planes.list.flat(), count: planes.list.length },
    { bytes: shorts(corners.list.map(() => NEVER_LEFT_OUT)), count: corners.list.length },
    { bytes: shorts(allSteps.flat()), count: allSteps.length },
    EMPTY, // edges of the triangles
    EMPTY, // edges
    EMPTY, // weights of the edges
  ];
}

/** Keeps every entry only once. `numbers` says which one belongs at each place. */
function shareEqual(entries) {
  const known = new Map();
  const list = [];
  const numbers = entries.map((entry) => {
    const key = entry.join();
    if (!known.has(key)) {
      known.set(key, list.length);
      list.push(entry);
    }
    return known.get(key);
  });
  return { list, numbers };
}

function describeMaterials(sheets, sheetFacts, game) {
  const heading = [
    "ZenGin Archive", "ver 1", "zCArchiverGeneric", "BINARY", "saveGame 0", "END",
    `objects ${String(sheets.length).padEnd(9)}`, "END", "", "",
  ].join("\n");
  const materials = sheets.map((sheet, number) => {
    const { width, height, colour: [red, green, blue] } = sheetFacts[sheet];
    const fields = [
      ...shorts([MATERIAL_VERSIONS[game]]), ...integers([number]), ...text("%"), ...text("zCMaterial"),
      ...text(sheet),
      0, // sort of material; the item script says what it sounds like
      blue, green, red, 255,
      ...floats([60]), // smooth up to this angle
      ...text(`${sheet}.TGA`),
      ...text(`${width} ${height}`),
      ...floats([0]), 0, ...text("0 0"), // a texture that does not move
      0, 0, 0, // collides, takes light, may be simplified
      ...text(""), // no second texture for details
      ...(game === 2 ? MORE_IN_GOTHIC_2 : []),
      ...floats([2.34375, 2.34375]),
    ];
    return [...text(sheet), ...integers([fields.length + 4]), ...fields];
  });
  return [...plainText(heading), ...materials.flat()];
}

const MORE_IN_GOTHIC_2 = [
  ...floats([1]), // size of the details
  0, 0, ...floats([1]), // hides nothing, no reflections
  0, 2, ...floats([30, 100]), // no waves
  0, 1, // takes sunlight, not see-through
];

/** The space that the model takes up: once as two corners, once as centre, axes and half the size. */
function describeBox(positions) {
  const low = [0, 1, 2].map((axis) => Math.min(...positions.map((point) => point[axis])));
  const high = [0, 1, 2].map((axis) => Math.max(...positions.map((point) => point[axis])));
  const centre = low.map((value, axis) => (value + high[axis]) / 2);
  const halfSize = low.map((value, axis) => (high[axis] - value) / 2);
  const axes = [1, 0, 0, 0, 1, 0, 0, 0, 1];
  const smallerBoxes = 0;
  return [...floats([...low, ...high, ...centre, ...axes, ...halfSize]), ...shorts([smallerBoxes])];
}

function directionOf([a, b, c]) {
  const u = b.map((value, axis) => value - a[axis]);
  const v = c.map((value, axis) => value - a[axis]);
  return toUnitLength([v[1] * u[2] - v[2] * u[1], v[2] * u[0] - v[0] * u[2], v[0] * u[1] - v[1] * u[0]]);
}

function toUnitLength(vector) {
  const length = Math.hypot(...vector) || 1;
  return vector.map((value) => value / length);
}

function dot(a, b) {
  return a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
}
