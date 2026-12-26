// The swords that the visitor has put aside to download them together. The browser remembers them.

import { toItemName } from "./item_script.js";
import { readLink, toLink } from "./link.js";

export class Collection {
  /** `storage` is localStorage or anything like it. `key` is the name that the collection is saved under. */
  constructor(data, fallback, storage, key) {
    Object.assign(this, { data, fallback, storage, key });
    this.links = [];
    this.load();
  }

  /** Another window with the builder may have changed the collection, so it is read again before every change. */
  load() {
    try {
      const saved = JSON.parse(this.storage.getItem(this.key) ?? "[]");
      if (Array.isArray(saved)) this.links = saved.filter((link) => readLink(link, this.data, this.fallback));
    } catch {
      // Nothing saved, or saving is switched off: the collection then lasts as long as the page is open.
    }
  }

  save() {
    try {
      this.storage.setItem(this.key, JSON.stringify(this.links));
    } catch {
      // See load.
    }
  }

  get swords() {
    return this.links.map((link) => readLink(link, this.data, this.fallback));
  }

  has(sword) {
    return this.links.includes(toLink(sword));
  }

  /**
   * Adds a sword and returns it. If another one has the same file name, the new one gets a number.
   * With `replaced`, it takes the place of that sword.
   */
  add(sword, replaced = null) {
    this.load();
    const place = replaced ? this.links.indexOf(toLink(replaced)) : -1;
    const others = this.swords.filter((_, i) => i !== place);
    const added = { ...sword, name: freeName(sword.name, others) };
    if (place >= 0) this.links[place] = toLink(added);
    else this.links.push(toLink(added));
    this.save();
    return added;
  }

  remove(sword) {
    this.load();
    this.links = this.links.filter((link) => link !== toLink(sword));
    this.save();
  }

  clear() {
    this.links = [];
    this.save();
  }
}

/** The games do not tell large and small letters apart in file and script names. */
function freeName(name, swords) {
  const taken = new Set(swords.map((sword) => toItemName(sword.name).toUpperCase()));
  const start = name.replace(/ \d+$/, "").slice(0, 36);
  let free = name;
  for (let number = 2; taken.has(toItemName(free).toUpperCase()); number++) free = `${start} ${number}`;
  return free;
}
