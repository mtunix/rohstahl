// Shows a sword or a single part. A painter does the painting: webgl_painter.js with the graphics card,
// software_painter.js without it.

export const NUMBERS_PER_CORNER = 8; // position, normal, texture position

export class Viewer {
  /** `images` maps sheet names to loaded images. */
  constructor(canvas, images, painter) {
    this.canvas = canvas;
    this.painter = painter;
    this.box = null;
    this.view = { turn: 0, tilt: 0, zoom: 1, along: 0, aside: 0, margin: 0.92 };
    this.useImages(images);
  }

  /** Takes other images for the sheets. The change shows with the next drawing. */
  useImages(images) {
    this.painter.useImages(images);
  }

  show(triangles) {
    const sheets = [...new Set(triangles.map((triangle) => triangle.sheet))];
    const numbers = [];
    const batches = [];
    for (const sheet of sheets) {
      const start = numbers.length / NUMBERS_PER_CORNER;
      for (const triangle of triangles) {
        if (triangle.sheet !== sheet) continue;
        const points = triangle.points.map(toViewDirection);
        const normal = normalOf(points);
        points.forEach((point, i) => numbers.push(...point, ...normal, ...triangle.texture[i]));
      }
      batches.push({ sheet, start, count: numbers.length / NUMBERS_PER_CORNER - start });
    }
    this.box = boxAround(triangles.flatMap((triangle) => triangle.points.map(toViewDirection)));
    this.painter.useTriangles(new Float32Array(numbers), batches);
    this.draw();
  }

  /** In a picture that is higher than wide, the sword stands with its tip up. */
  get isUpright() {
    return this.canvas.height > this.canvas.width;
  }

  /**
   * `view.along` moves the sword towards its tip, so that the grip comes into the middle. `view.aside` moves an upright
   * sword to the side. Both count from the middle of the picture (0) to its edge (1).
   */
  draw() {
    const { canvas, view, box, isUpright } = this;
    if (!box) return;
    // Big enough to fill the picture, but always in full sight.
    const [length, width] = box.size;
    const [pixelsAlong, pixelsAcross] = isUpright
      ? [canvas.height, canvas.width * (1 - Math.abs(view.aside))]
      : [canvas.width, canvas.height];
    const perPixel = view.margin * view.zoom * Math.min(pixelsAlong / length, pixelsAcross / width);
    const rotation = rotationBy(view.turn, view.tilt);
    this.shown = {
      centre: box.centre,
      rotation: isUpright ? standUp(rotation) : rotation,
      scale: [(2 * perPixel) / canvas.width, (2 * perPixel) / canvas.height],
      shift: isUpright ? [view.aside, view.along] : [view.along, 0],
    };
    this.painter.paint(this.shown);
  }

  /** Where a point of the sword is in the picture. Both numbers go from 0 to 1, from the left and from the top. */
  locate(point) {
    const { centre, rotation, scale, shift } = this.shown;
    const [x, y, z] = toViewDirection(point).map((value, axis) => value - centre[axis]);
    const across = rotation[0] * x + rotation[3] * y + rotation[6] * z;
    const up = rotation[1] * x + rotation[4] * y + rotation[7] * z;
    return [(across * scale[0] + shift[0] + 1) / 2, (1 - up * scale[1] - shift[1]) / 2];
  }
}

/** Grip on the left, blade to the right, cutting edge down. */
function toViewDirection([x, y, z]) {
  return [-x, -y, z];
}

function rotationBy(turn, tilt) {
  const [cosTurn, sinTurn, cosTilt, sinTilt] = [Math.cos(turn), Math.sin(turn), Math.cos(tilt), Math.sin(tilt)];
  // Column by column: first turned around the upright axis, then around the long axis of the sword.
  return [
    cosTurn, 0, -sinTurn,
    sinTurn * sinTilt, cosTilt, cosTurn * sinTilt,
    sinTurn * cosTilt, -sinTilt, cosTurn * cosTilt,
  ];
}

/** Adds a quarter turn to the left, so that the tip points up. */
function standUp(rotation) {
  const columns = [0, 3, 6].map((start) => rotation.slice(start, start + 3));
  return columns.flatMap(([x, y, z]) => [-y, x, z]);
}

function boxAround(points) {
  const low = [0, 1, 2].map((axis) => Math.min(...points.map((point) => point[axis])));
  const high = [0, 1, 2].map((axis) => Math.max(...points.map((point) => point[axis])));
  return {
    centre: low.map((value, axis) => (value + high[axis]) / 2),
    size: low.map((value, axis) => high[axis] - value),
  };
}

function normalOf([a, b, c]) {
  const u = b.map((value, i) => value - a[i]);
  const v = c.map((value, i) => value - a[i]);
  const normal = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
  const length = Math.hypot(...normal) || 1;
  return normal.map((value) => value / length);
}
