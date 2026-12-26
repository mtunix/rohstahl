// Shows the page in English or German. The English text is the key to the German one.

import { GERMAN } from "./german.js";
import { GERMAN_NAMES } from "./german_names.js";

export const LANGUAGES = { en: "English", de: "Deutsch" };
const TRANSLATED_ATTRIBUTES = ["aria-label", "title", "placeholder"];

let language = "en";

export function currentLanguage() {
  return language;
}

export function useLanguage(wanted) {
  language = Object.hasOwn(LANGUAGES, wanted) ? wanted : "en";
}

/** Fills in values: translate("{name} is ready.", { name: "Hewer.zip" }) */
export function translate(text, values = {}) {
  const found = language === "de" ? (GERMAN[text] ?? text) : text;
  return found.replace(/\{(\w+)\}/g, (placeholder, key) => values[key] ?? placeholder);
}

/** The name of a shape or surface. */
export function translateName(name) {
  return language === "de" ? (GERMAN_NAMES[name] ?? name) : name;
}

/** Translates everything that stands in the page itself. */
export function translatePage(root) {
  root.lang = language;
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const node = walker.currentNode;
    if (["STYLE", "SCRIPT"].includes(node.parentNode.nodeName)) continue;
    const text = node.textContent.trim();
    if (text) node.textContent = node.textContent.replace(text, () => translate(text));
  }
  for (const name of TRANSLATED_ATTRIBUTES) {
    for (const element of root.querySelectorAll(`[${name}]`)) element.setAttribute(name, translate(element.getAttribute(name)));
  }
}

/** The language from the address, from the last visit or of the browser, in this order. */
export function preferredLanguage(address, storage, browserLanguage) {
  const wanted = new URLSearchParams(address).get("lang") ?? readSetting(storage, "language");
  if (wanted && Object.hasOwn(LANGUAGES, wanted)) return wanted;
  return browserLanguage.startsWith("de") ? "de" : "en";
}

/** Loads the page again in the other language. The address has it, too, in case the browser saves no settings. */
export function switchLanguage(wanted, storage) {
  saveSetting(storage, "language", wanted);
  const place = new URLSearchParams(location.hash.slice(1));
  place.set("lang", wanted);
  history.replaceState(null, "", `#${place}`);
  location.reload();
}

/** Settings are only a convenience: nothing is lost if the browser does not keep them. */
// The names of the settings are older than the name of the project. Other ones would lose what people have saved.
export function readSetting(storage, name) {
  try {
    return storage.getItem(`new-blades-${name}`);
  } catch {
    return null;
  }
}

export function saveSetting(storage, name, value) {
  try {
    storage.setItem(`new-blades-${name}`, value);
  } catch {
    // Saving is switched off in this browser.
  }
}
