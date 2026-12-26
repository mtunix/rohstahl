// Turns numbers and texts into bytes, the way the files of the games store them.

/** Text with a zero at the end. */
export function text(value) {
  return [...plainText(value), 0];
}

/** Text without a sign for its end. */
export function plainText(value) {
  return [...value].map((letter) => letter.charCodeAt(0));
}

/** Whole numbers from 0 to 65535, two bytes each. */
export function shorts(values) {
  return [...new Uint8Array(new Uint16Array(values).buffer)];
}

/** Whole numbers with four bytes each. */
export function integers(values) {
  return [...new Uint8Array(new Uint32Array(values).buffer)];
}

export function floats(values) {
  return [...new Uint8Array(new Float32Array(values).buffer)];
}
