// Writes a texture the way the games store it after converting a .TGA: as -C.TEX.
//
// The picture is packed as DXT1: every block of 4 x 4 pixels has two colours, two steps between them and
// two bits for each pixel. The file holds the picture in several sizes, the smallest first.

import { integers, plainText } from "./bytes.js";

const DXT1 = 10;
const SMALLEST = 8; // pixels
const LARGEST = 1024; // more than the old games are made for

/** `picture` has { width, height, data } with four bytes for each pixel: red, green, blue, opacity. */
export function writeConvertedTexture(picture) {
  let current = picture;
  while (Math.max(current.width, current.height) > LARGEST) current = halfSize(current);
  const { width, height } = current;
  const [red, green, blue] = averageColour(current);

  const sizes = [pack(current)];
  while (Math.min(current.width, current.height) > SMALLEST) {
    current = halfSize(current);
    sizes.unshift(pack(current));
  }
  const heading = [
    ...plainText("ZTEX"),
    ...integers([0, DXT1, width, height, sizes.length, width, height]),
    blue, green, red, 255,
  ];
  const file = new Uint8Array(heading.length + sizes.reduce((sum, bytes) => sum + bytes.length, 0));
  file.set(heading);
  let position = heading.length;
  for (const bytes of sizes) {
    file.set(bytes, position);
    position += bytes.length;
  }
  return file;
}

export function averageColour({ data }) {
  const sums = [0, 0, 0];
  for (let i = 0; i < data.length; i += 4) for (let part = 0; part < 3; part++) sums[part] += data[i + part];
  return sums.map((sum) => Math.round(sum / (data.length / 4)));
}

function halfSize({ width, height, data }) {
  const half = { width: width / 2, height: height / 2, data: new Uint8ClampedArray(data.length / 4) };
  for (let y = 0; y < half.height; y++) {
    for (let x = 0; x < half.width; x++) {
      const from = (y * 2 * width + x * 2) * 4;
      for (let part = 0; part < 4; part++) {
        const below = from + width * 4;
        const sum = data[from + part] + data[from + 4 + part] + data[below + part] + data[below + 4 + part];
        half.data[(y * half.width + x) * 4 + part] = sum / 4;
      }
    }
  }
  return half;
}

function pack({ width, height, data }) {
  const packed = new Uint8Array((width * height) / 2);
  const pixels = Array.from({ length: 16 }, () => [0, 0, 0]);
  let position = 0;
  for (let top = 0; top < height; top += 4) {
    for (let left = 0; left < width; left += 4) {
      for (let i = 0; i < 16; i++) {
        const from = ((top + (i >> 2)) * width + left + (i & 3)) * 4;
        for (let part = 0; part < 3; part++) pixels[i][part] = data[from + part];
      }
      position = packBlock(pixels, packed, position);
    }
  }
  return packed;
}

/** Tries two pairs of colours for a block and writes the better one. */
function packBlock(pixels, packed, position) {
  const first = choosePixels(pixels, ...mostDifferent(pixels));
  const isGoodEnough = first.error < 100;
  const second = isGoodEnough ? first : choosePixels(pixels, ...bestEnds(pixels, first.steps));
  const { from, to, steps } = second.error < first.error ? second : first;
  packed[position] = from & 255;
  packed[position + 1] = from >> 8;
  packed[position + 2] = to & 255;
  packed[position + 3] = to >> 8;
  for (let i = 0; i < 16; i++) packed[position + 4 + (i >> 2)] |= steps[i] << ((i & 3) * 2);
  return position + 8;
}

/** The two pixels at the ends of the direction in which the colours differ most. */
function mostDifferent(pixels) {
  const middle = [0, 1, 2].map((part) => pixels.reduce((sum, pixel) => sum + pixel[part], 0) / 16);
  let direction = [1, 1, 1];
  for (let round = 0; round < 4; round++) {
    const next = [0, 0, 0];
    for (const pixel of pixels) {
      const along = distanceAlong(pixel, middle, direction);
      for (let part = 0; part < 3; part++) next[part] += along * (pixel[part] - middle[part]);
    }
    const length = Math.hypot(...next);
    if (length < 1e-6) break;
    direction = next.map((value) => value / length);
  }
  const places = pixels.map((pixel) => distanceAlong(pixel, middle, direction));
  return [pixels[places.indexOf(Math.max(...places))], pixels[places.indexOf(Math.min(...places))]];
}

function distanceAlong(pixel, middle, direction) {
  return pixel.reduce((sum, value, part) => sum + (value - middle[part]) * direction[part], 0);
}

const SHARE_OF_FIRST = [1, 0, 2 / 3, 1 / 3]; // how much of the first colour is in each of the four steps

/** The pair of colours that fits best if every pixel keeps its step (least squares). */
function bestEnds(pixels, steps) {
  let [aa, ab, bb] = [0, 0, 0];
  const [a, b] = [[0, 0, 0], [0, 0, 0]];
  pixels.forEach((pixel, i) => {
    const share = SHARE_OF_FIRST[steps[i]];
    aa += share * share;
    ab += share * (1 - share);
    bb += (1 - share) * (1 - share);
    for (let part = 0; part < 3; part++) {
      a[part] += share * pixel[part];
      b[part] += (1 - share) * pixel[part];
    }
  });
  const divisor = aa * bb - ab * ab;
  if (Math.abs(divisor) < 1e-6) return [pixels[0], pixels[0]];
  const limit = (value) => Math.min(Math.max(value, 0), 255);
  return [
    a.map((value, part) => limit((value * bb - b[part] * ab) / divisor)),
    b.map((value, part) => limit((value * aa - a[part] * ab) / divisor)),
  ];
}

/** Picks the closest of the four steps for every pixel. */
function choosePixels(pixels, one, other) {
  let from = toSixteenBits(one);
  let to = toSixteenBits(other);
  if (from < to) [from, to] = [to, from]; // the other way round would mean a block with see-through pixels
  const [start, end] = [fromSixteenBits(from), fromSixteenBits(to)];
  const colours = (from === to ? [1] : SHARE_OF_FIRST).map((share) =>
    start.map((value, part) => value * share + end[part] * (1 - share)),
  );
  let error = 0;
  const steps = pixels.map((pixel) => {
    let best = 0;
    let smallest = Infinity;
    colours.forEach((colour, step) => {
      const difference = (pixel[0] - colour[0]) ** 2 + (pixel[1] - colour[1]) ** 2 + (pixel[2] - colour[2]) ** 2;
      if (difference < smallest) [best, smallest] = [step, difference];
    });
    error += smallest;
    return best;
  });
  return { from, to, steps, error };
}

function toSixteenBits([red, green, blue]) {
  return (Math.round((red * 31) / 255) << 11) | (Math.round((green * 63) / 255) << 5) | Math.round((blue * 31) / 255);
}

function fromSixteenBits(value) {
  const [red, green, blue] = [value >> 11, (value >> 5) & 63, value & 31];
  return [(red << 3) | (red >> 2), (green << 2) | (green >> 4), (blue << 3) | (blue >> 2)];
}
