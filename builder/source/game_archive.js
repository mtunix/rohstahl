// Packs files into a .vdf, the archive that Gothic 1 and Gothic II read from their Data folder.
//
// It starts with a heading and a list of all folders and files. The entries of a folder stand next to each other;
// the entry of a folder says where they start.

import { integers, plainText } from "./bytes.js";

const HEADING_SIZE = 296;
const ENTRY_SIZE = 80;
const FORMAT_VERSION = 0x50;
const FOLDER = 0x80000000;
const LAST_IN_FOLDER = 0x40000000;
const NORMAL_FILE = 0x20;

/** `files` maps paths with / to bytes (Uint8Array). Newer archives win if two contain the same file. */
export function writeGameArchive(files, comment, date) {
  const entries = listEntries(files);
  const dataStart = HEADING_SIZE + entries.length * ENTRY_SIZE;
  const dataSize = Object.values(files).reduce((sum, bytes) => sum + bytes.length, 0);
  const archive = new Uint8Array(dataStart + dataSize);
  archive.set([
    ...plainText(comment.slice(0, 255).padEnd(256, "\x1a")),
    ...plainText("PSVDSC_V2.00\n\r\n\r"),
    ...integers([entries.length, Object.keys(files).length, toDosTime(date), dataSize, HEADING_SIZE, FORMAT_VERSION]),
  ]);

  let position = dataStart;
  entries.forEach(({ name, content, firstChild, isLast }, i) => {
    const last = isLast ? LAST_IN_FOLDER : 0;
    const facts = content ? [position, content.length, last, NORMAL_FILE] : [firstChild, 0, FOLDER + last, 0];
    archive.set([...plainText(name.toUpperCase().padEnd(64)), ...integers(facts)], HEADING_SIZE + i * ENTRY_SIZE);
    if (!content) return;
    archive.set(content, position);
    position += content.length;
  });
  return archive;
}

function listEntries(files) {
  const root = new Map();
  for (const [path, content] of Object.entries(files)) {
    const folders = path.split("/");
    const name = folders.pop();
    let folder = root;
    for (const step of folders) {
      if (!folder.has(step)) folder.set(step, new Map());
      folder = folder.get(step);
    }
    folder.set(name, content);
  }

  const entries = [];
  const waiting = [{ folder: root }];
  while (waiting.length) {
    const { folder, entry } = waiting.shift();
    if (entry) entry.firstChild = entries.length;
    const names = [...folder.keys()];
    names.forEach((name, i) => {
      const child = folder.get(name);
      const isLast = i === names.length - 1;
      if (child instanceof Map) {
        const folderEntry = { name, isLast };
        entries.push(folderEntry);
        waiting.push({ folder: child, entry: folderEntry });
      } else {
        entries.push({ name, isLast, content: child });
      }
    });
  }
  return entries;
}

/** Date and time in four bytes, as in the days of DOS. */
function toDosTime(date) {
  const day = ((date.getFullYear() - 1980) << 9) | ((date.getMonth() + 1) << 5) | date.getDate();
  const time = (date.getHours() << 11) | (date.getMinutes() << 5) | (date.getSeconds() >> 1);
  return day * 0x10000 + time;
}
