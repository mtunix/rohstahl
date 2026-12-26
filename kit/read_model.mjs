// Reads a model back from a .3DS file.

/** Returns { corners, texture, faces, sheets }: `sheets` has the texture of each face, `texture` a position for each corner. */
export function readModel(file) {
  const model = { sheets: [] };
  const nested = new Set([0x4d4d, 0x3d3d, 0x4100]);
  const read = (from, to) => {
    for (let at = from; at < to; ) {
      const type = file.readUInt16LE(at);
      const end = at + file.readUInt32LE(at + 2);
      const start = at + 6;
      if (nested.has(type)) read(start, end);
      if (type === 0x4000) read(file.indexOf(0, start) + 1, end);
      if (type === 0x4110) {
        model.corners = Array.from({ length: file.readUInt16LE(start) }, (_, i) =>
          [0, 4, 8].map((offset) => file.readFloatLE(start + 2 + i * 12 + offset)),
        );
      }
      if (type === 0x4140) {
        model.texture = Array.from({ length: file.readUInt16LE(start) }, (_, i) =>
          [0, 4].map((offset) => file.readFloatLE(start + 2 + i * 8 + offset)),
        );
      }
      if (type === 0x4120) {
        const count = file.readUInt16LE(start);
        model.faces = Array.from({ length: count }, (_, i) =>
          [0, 2, 4].map((offset) => file.readUInt16LE(start + 2 + i * 8 + offset)),
        );
        read(start + 2 + count * 8, end);
      }
      if (type === 0x4130) {
        const nameEnd = file.indexOf(0, start);
        const sheet = file.toString("latin1", start, nameEnd);
        for (let i = 0; i < file.readUInt16LE(nameEnd + 1); i++) model.sheets[file.readUInt16LE(nameEnd + 3 + i * 2)] = sheet;
      }
      if (end <= at || end > to) throw new Error("The model file is damaged: its blocks must lie inside each other");
      at = end;
    }
  };
  read(0, file.length);
  return model;
}
