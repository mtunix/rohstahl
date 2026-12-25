// Packs files into a zip archive.

/** `files` maps paths to bytes (Uint8Array). Returns a Blob. */
export async function writeZip(files) {
  const body = [];
  const directory = [];
  let position = 0;

  for (const [path, content] of Object.entries(files)) {
    const name = new TextEncoder().encode(path);
    const packed = await compress(content);
    const facts = [
      ...short(20), // version needed to unpack
      ...short(0),
      ...short(8), // compressed with "deflate"
      ...short(0), // time
      ...short(0x21), // date: 1 January 1980
      ...long(checksum(content)),
      ...long(packed.length),
      ...long(content.length),
      ...short(name.length),
      ...short(0),
    ];
    const header = Uint8Array.from([...long(0x04034b50), ...facts]);
    body.push(header, name, packed);

    const inDirectory = [
      ...long(0x02014b50), ...short(20), ...facts,
      ...short(0), ...short(0), ...short(0), ...long(0), ...long(position),
    ];
    directory.push(Uint8Array.from(inDirectory), name);
    position += header.length + name.length + packed.length;
  }

  const count = Object.keys(files).length;
  const directorySize = directory.reduce((sum, part) => sum + part.length, 0);
  const end = Uint8Array.from([
    ...long(0x06054b50), ...short(0), ...short(0), ...short(count), ...short(count),
    ...long(directorySize), ...long(position), ...short(0),
  ]);
  return new Blob([...body, ...directory, end], { type: "application/zip" });
}

async function compress(content) {
  const stream = new Blob([content]).stream().pipeThrough(new CompressionStream("deflate-raw"));
  return new Uint8Array(await new Response(stream).arrayBuffer());
}

const CHECKSUM_TABLE = Uint32Array.from({ length: 256 }, (_, number) => {
  let value = number;
  for (let i = 0; i < 8; i++) value = value & 1 ? 0xedb88320 ^ (value >>> 1) : value >>> 1;
  return value;
});

function checksum(content) {
  let value = 0xffffffff;
  for (const byte of content) value = CHECKSUM_TABLE[(value ^ byte) & 255] ^ (value >>> 8);
  return (value ^ 0xffffffff) >>> 0;
}

function short(value) {
  return [value & 255, (value >> 8) & 255];
}

function long(value) {
  return [value & 255, (value >>> 8) & 255, (value >>> 16) & 255, (value >>> 24) & 255];
}
