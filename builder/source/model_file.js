// Writes a model as .3DS, the format that Gothic 1 and Gothic II import.
//
// A .3DS file is made of nested blocks: a number that says what it is, its length, its content.

const MAIN = 0x4d4d;
const FILE_VERSION = 0x0002;
const EDITOR = 0x3d3d;
const MESH_VERSION = 0x3d3e;
const MATERIAL = 0xafff;
const MATERIAL_NAME = 0xa000;
const MATERIAL_COLOUR = 0xa020;
const COLOUR = 0x0011;
const MATERIAL_TEXTURE = 0xa200;
const TEXTURE_FILE = 0xa300;
const UNIT_SIZE = 0x0100;
const OBJECT = 0x4000;
const TRIANGLE_MESH = 0x4100;
const CORNERS = 0x4110;
const TEXTURE_POSITIONS = 0x4140;
const FACES = 0x4120;
const FACE_MATERIAL = 0x4130;

const ALL_EDGES_VISIBLE = 7;

/** `triangles` as returned by buildSword. Returns the bytes of the file. */
export function writeModelFile(name, triangles) {
  const sheets = [...new Set(triangles.map((triangle) => triangle.sheet))].sort();
  const { corners, faces } = shareCorners(triangles);

  const materials = sheets.map((sheet) =>
    block(
      MATERIAL,
      block(MATERIAL_NAME, text(sheet)),
      block(MATERIAL_COLOUR, block(COLOUR, [127, 127, 127])),
      block(MATERIAL_TEXTURE, block(TEXTURE_FILE, text(`${sheet}.TGA`))),
    ),
  );
  const faceMaterials = sheets.map((sheet) => {
    const numbers = triangles.flatMap((triangle, number) => (triangle.sheet === sheet ? [number] : []));
    return block(FACE_MATERIAL, text(sheet), shorts([numbers.length, ...numbers]));
  });

  return new Uint8Array(
    block(
      MAIN,
      block(FILE_VERSION, integer(3)),
      block(
        EDITOR,
        block(MESH_VERSION, integer(3)),
        ...materials,
        block(UNIT_SIZE, floats([1])),
        block(
          OBJECT,
          text(name),
          block(
            TRIANGLE_MESH,
            block(CORNERS, shorts([corners.length]), floats(corners.flatMap((corner) => corner.point))),
            block(TEXTURE_POSITIONS, shorts([corners.length]), floats(corners.flatMap((corner) => corner.texture))),
            block(
              FACES,
              shorts([faces.length, ...faces.flatMap((face) => [...face, ALL_EDGES_VISIBLE])]),
              ...faceMaterials,
            ),
          ),
        ),
      ),
    ),
  );
}

/** Half a turn around x: the games want the cutting edge on the other side than the kit. */
export function toGameDirection([x, y, z]) {
  return [x, -y, -z];
}

function shareCorners(triangles) {
  const numbers = new Map();
  const corners = [];
  const faces = triangles.map((triangle) =>
    triangle.points.map((point, i) => {
      const [u, v] = triangle.texture[i];
      const corner = { point: toGameDirection(point), texture: [u, 1 - v] };
      const key = [...corner.point, ...corner.texture].map((value) => value.toFixed(5)).join(" ");
      if (!numbers.has(key)) {
        numbers.set(key, corners.length);
        corners.push(corner);
      }
      return numbers.get(key);
    }),
  );
  return { corners, faces };
}

function block(type, ...contents) {
  const content = contents.flat();
  return [...shorts([type]), ...integer(content.length + 6), ...content];
}

function text(value) {
  return [...value].map((letter) => letter.charCodeAt(0)).concat(0);
}

function shorts(values) {
  return [...new Uint8Array(new Uint16Array(values).buffer)];
}

function integer(value) {
  return [...new Uint8Array(new Uint32Array([value]).buffer)];
}

function floats(values) {
  return [...new Uint8Array(new Float32Array(values).buffer)];
}
