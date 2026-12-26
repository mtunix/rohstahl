// Loads the textures. There are two versions: classic ones, as coarse as those of the games, and high-res ones.
/* global SHEET_IMAGES, HIGH_RES_SHEET_IMAGES */

let classicImages; // promises, from the moment they are needed for the first time
let highResImages;

/** The high-res textures come last in the page, so that the rest can be used before they are there. */
const pageIsLoaded = new Promise((resolve) => {
  if (document.readyState === "complete") resolve();
  else window.addEventListener("load", resolve);
});

/** Loaded images by the name of their sheet. `showProgress` gets a share from 0 to 1. */
export function loadClassicImages(showProgress) {
  classicImages ??= loadImages(SHEET_IMAGES, showProgress);
  return classicImages;
}

/** Sheets without a high-res version stay classic. */
export function loadHighResImages() {
  highResImages ??= pageIsLoaded.then(async () => ({
    ...(await loadClassicImages()),
    ...(await loadImages(HIGH_RES_SHEET_IMAGES)),
  }));
  return highResImages;
}

async function loadImages(addresses, showProgress = () => {}) {
  const loaded = {};
  for (const [name, address] of Object.entries(addresses)) {
    const picture = new Image();
    picture.src = address;
    await picture.decode();
    loaded[name] = picture;
    showProgress(Object.keys(loaded).length / Object.keys(addresses).length);
  }
  return loaded;
}
