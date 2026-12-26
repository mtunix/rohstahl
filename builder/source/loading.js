// The loading screen: the sword comes out of the dark from the pommel to the tip.
//
// This script stands directly after the loading screen, before the large textures, so it runs while they still load.

const loading = {
  /** `share` goes from 0 to 1. */
  show(share) {
    const screen = document.getElementById("loading");
    if (!screen) return;
    screen.style.setProperty("--done", `${Math.round(share * 100)}%`);
    screen.setAttribute("aria-valuenow", Math.round(share * 100));
  },

  /** Shows a step and gives the browser time to draw it. */
  async reach(share) {
    this.show(share);
    await new Promise((resolve) => setTimeout(resolve, 0));
  },

  finish() {
    this.show(1);
    const screen = document.getElementById("loading");
    document.body.classList.remove("is-loading");
    screen.classList.add("is-done");
    setTimeout(() => screen.remove(), 700); // as long as it takes to fade out, see style.css
  },
};
