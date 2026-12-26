// Reads the pixels of an uncompressed .TGA with 24 bits per pixel, such as the textures of the pack.

/** Returns { width, height, data } with four bytes for each pixel: red, green, blue, opacity. The top row comes first. */
export function readTexture(file) {
  const [nameLength, kind, width, height, depth] = [file[0], file[2], file.readUInt16LE(12), file.readUInt16LE(14), file[16]];
  if (kind !== 2 || depth !== 24) throw new Error("not an uncompressed .TGA with 24 bits per pixel");
  const topRowFirst = (file[17] & 0x20) !== 0;
  const data = new Uint8ClampedArray(width * height * 4);
  for (let y = 0; y < height; y++) {
    const row = 18 + nameLength + (topRowFirst ? y : height - 1 - y) * width * 3;
    for (let x = 0; x < width; x++) {
      const [blue, green, red] = file.subarray(row + x * 3, row + x * 3 + 3);
      data.set([red, green, blue, 255], (y * width + x) * 4);
    }
  }
  return { width, height, data };
}
