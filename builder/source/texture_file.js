// Turns a texture sheet into an uncompressed .TGA, the format that the games import.

export function writeTextureFile(image) {
  const { width, height, data: pixels } = pixelsOf(image);

  const header = [0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, width & 255, width >> 8, height & 255, height >> 8, 24, 0];
  const file = new Uint8Array(header.length + width * height * 3);
  file.set(header);
  let position = header.length;
  for (let y = height - 1; y >= 0; y--) { // bottom row first
    for (let x = 0; x < width; x++) {
      const pixel = (y * width + x) * 4;
      file[position++] = pixels[pixel + 2]; // blue, green, red
      file[position++] = pixels[pixel + 1];
      file[position++] = pixels[pixel];
    }
  }
  return file;
}

/** The pixels of a loaded image: { width, height, data } with red, green, blue and opacity of each. */
export function pixelsOf(image) {
  const { naturalWidth: width, naturalHeight: height } = image;
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  const context = canvas.getContext("2d", { willReadFrequently: true });
  context.drawImage(image, 0, 0);
  return context.getImageData(0, 0, width, height);
}
