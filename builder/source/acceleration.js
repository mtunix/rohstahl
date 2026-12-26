// Finds out whether the browser can use the graphics card, and picks the painter that works.

import { SoftwarePainter } from "./software_painter.js";
import { WebglPainter } from "./webgl_painter.js";

// Names of drivers that only pretend to be a graphics card and let the processor do the work.
const PRETENDERS = /llvmpipe|softpipe|swiftshader|software|basic render/i;

/** "full", "slow" (WebGL works, but without a graphics card) or "none" (no WebGL). */
export function checkAcceleration(canvas) {
  try {
    const { gl } = new WebglPainter(canvas);
    const details = gl.getExtension("WEBGL_debug_renderer_info");
    const names = [gl.getParameter(gl.RENDERER), details && gl.getParameter(details.UNMASKED_RENDERER_WEBGL)];
    gl.getExtension("WEBGL_lose_context")?.loseContext(); // it was only a test
    return names.some((name) => PRETENDERS.test(name)) ? "slow" : "full";
  } catch {
    return "none";
  }
}

export function createPainter(canvas, acceleration) {
  return acceleration === "none" ? new SoftwarePainter(canvas) : new WebglPainter(canvas);
}
