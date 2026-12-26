// Paints triangles without the graphics card, for browsers in which WebGL is missing or switched off.
// The result looks like that of webgl_painter.js. Swords have few triangles, so this is fast enough.

import { pixelsOf } from "./texture_file.js";
import { NUMBERS_PER_CORNER } from "./viewer.js";

const NOTHING_THERE = -Infinity;
const FROM_FRONT = unit([-0.35, 0.55, 0.85]);
const FROM_BEHIND = unit([0.7, -0.4, 0.3]);

export class SoftwarePainter {
  constructor(canvas) {
    this.canvas = canvas;
    this.context = canvas.getContext("2d");
    this.images = {};
    this.textures = {}; // by sheet: the picture in full size, half size, quarter size ...
    this.numbers = new Float32Array();
    this.batches = [];
  }

  useImages(images) {
    this.images = images;
    this.textures = {};
  }

  useTriangles(numbers, batches) {
    this.numbers = numbers;
    this.batches = batches;
  }

  paint(view) {
    const { width, height } = this.canvas;
    if (this.picture?.width !== width || this.picture?.height !== height) {
      this.picture = this.context.createImageData(width, height);
      this.depths = new Float32Array(width * height);
    }
    this.picture.data.fill(0);
    this.depths.fill(NOTHING_THERE);
    for (const { sheet, start, count } of this.batches) {
      this.textures[sheet] ??= withSmallerVersions(pixelsOf(this.images[sheet]));
      for (let corner = start; corner < start + count; corner += 3) this.paintTriangle(corner, this.textures[sheet], view);
    }
    this.context.putImageData(this.picture, 0, 0);
  }

  paintTriangle(first, versions, view) {
    const { width, height, data } = this.picture;
    const { depths } = this;
    const [a, b, c] = [0, 1, 2].map((i) => this.placeCorner(first + i, view));
    const area = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
    if (Math.abs(area) < 1e-6) return;

    // How a value changes from pixel to pixel, to the right and down.
    const slopesOf = (key) => [
      ((b[key] - a[key]) * (c.y - a.y) - (c[key] - a[key]) * (b.y - a.y)) / area,
      ((c[key] - a[key]) * (b.x - a.x) - (b[key] - a[key]) * (c.x - a.x)) / area,
    ];
    const depth = slopesOf("depth");
    const u = slopesOf("u");
    const v = slopesOf("v");
    const texture = chooseVersion(versions, u, v);
    const light = this.lightOn(first, view);

    const lowest = Math.min(height - 1, Math.ceil(Math.max(a.y, b.y, c.y) - 0.5) - 1);
    for (let row = Math.max(0, Math.ceil(Math.min(a.y, b.y, c.y) - 0.5)); row <= lowest; row++) {
      const y = row + 0.5;
      const [left, right] = spanAt(y, a, b, c);
      const end = Math.min(width - 1, Math.ceil(right - 0.5) - 1);
      for (let column = Math.max(0, Math.ceil(left - 0.5)); column <= end; column++) {
        const [right, down] = [column + 0.5 - a.x, y - a.y];
        const pixel = row * width + column;
        const pixelDepth = a.depth + depth[0] * right + depth[1] * down;
        if (pixelDepth <= depths[pixel]) continue;
        depths[pixel] = pixelDepth;
        copyColour(texture, a.u + u[0] * right + u[1] * down, a.v + v[0] * right + v[1] * down, light, data, pixel * 4);
      }
    }
  }

  /** Where a corner is in the picture, in pixels. A larger depth is closer to the eye. */
  placeCorner(corner, { centre, rotation, scale, shift }) {
    const at = corner * NUMBERS_PER_CORNER;
    const { numbers } = this;
    const [x, y, z] = turn(rotation, numbers[at] - centre[0], numbers[at + 1] - centre[1], numbers[at + 2] - centre[2]);
    return {
      x: ((x * scale[0] + shift[0] + 1) / 2) * this.canvas.width,
      y: ((1 - y * scale[1] - shift[1]) / 2) * this.canvas.height,
      depth: z,
      u: numbers[at + 6],
      v: numbers[at + 7],
    };
  }

  /** The same light as in the shader of webgl_painter.js. */
  lightOn(corner, { rotation }) {
    const at = corner * NUMBERS_PER_CORNER + 3;
    const facing = turn(rotation, this.numbers[at], this.numbers[at + 1], this.numbers[at + 2]);
    return 0.55 + 0.75 * Math.max(0, product(facing, FROM_FRONT)) + 0.18 * Math.max(0, product(facing, FROM_BEHIND));
  }
}

/** Left and right end of a triangle at the height y. */
function spanAt(y, a, b, c) {
  let left = Infinity;
  let right = -Infinity;
  for (const [from, to] of [[a, b], [b, c], [c, a]]) {
    if (from.y <= y === to.y <= y) continue; // this side does not cross the row
    const x = from.x + ((y - from.y) / (to.y - from.y)) * (to.x - from.x);
    left = Math.min(left, x);
    right = Math.max(right, x);
  }
  return [left, right];
}

/** Mixes the four nearest pixels of the texture. */
function copyColour({ width, height, data }, u, v, light, target, to) {
  const x = Math.max(0, Math.min(width - 1.001, u * width - 0.5));
  const y = Math.max(0, Math.min(height - 1.001, v * height - 0.5));
  const [column, row] = [Math.floor(x), Math.floor(y)];
  const [right, down] = [x - column, y - row];
  const above = (row * width + column) * 4;
  const below = above + width * 4;
  for (let part = 0; part < 3; part++) {
    const top = data[above + part] * (1 - right) + data[above + 4 + part] * right;
    const bottom = data[below + part] * (1 - right) + data[below + 4 + part] * right;
    target[to + part] = (top * (1 - down) + bottom * down) * light;
  }
  target[to + 3] = 255;
}

/** A small picture of a sword needs a small version of its texture, or it would flicker. */
function chooseVersion(versions, u, v) {
  const [{ width, height }] = versions;
  const texturePixelsPerPixel = Math.sqrt(Math.abs(u[0] * v[1] - u[1] * v[0]) * width * height);
  const wanted = Math.round(Math.log2(Math.max(1, texturePixelsPerPixel)));
  return versions[Math.min(wanted, versions.length - 1)];
}

function withSmallerVersions(picture) {
  const versions = [picture];
  while (Math.min(versions.at(-1).width, versions.at(-1).height) > 8) versions.push(halve(versions.at(-1)));
  return versions;
}

function halve({ width, height, data }) {
  const half = { width: width >> 1, height: height >> 1 };
  half.data = new Uint8ClampedArray(half.width * half.height * 4);
  for (let y = 0; y < half.height; y++) {
    for (let x = 0; x < half.width; x++) {
      const from = (y * 2 * width + x * 2) * 4;
      for (let part = 0; part < 4; part++) {
        const sum = data[from + part] + data[from + 4 + part] + data[from + width * 4 + part] + data[from + width * 4 + 4 + part];
        half.data[(y * half.width + x) * 4 + part] = sum / 4;
      }
    }
  }
  return half;
}

/** `rotation` has its numbers column by column, as WebGL wants them. */
function turn(rotation, x, y, z) {
  return [0, 1, 2].map((row) => rotation[row] * x + rotation[row + 3] * y + rotation[row + 6] * z);
}

function product(a, b) {
  return a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
}

function unit(direction) {
  const length = Math.hypot(...direction);
  return direction.map((value) => value / length);
}
