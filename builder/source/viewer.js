// Draws a sword or a single part with WebGL.

const VERTEX_SHADER = `
  attribute vec3 position;
  attribute vec3 normal;
  attribute vec2 texturePosition;
  uniform mat3 rotation;
  uniform vec3 centre;
  uniform vec2 scale;
  uniform vec2 shift;
  varying vec2 vTexturePosition;
  varying float brightness;
  void main() {
    vec3 turned = rotation * (position - centre);
    vec3 facing = rotation * normal;
    float fromFront = max(dot(facing, normalize(vec3(-0.35, 0.55, 0.85))), 0.0);
    float fromBehind = max(dot(facing, normalize(vec3(0.7, -0.4, 0.3))), 0.0);
    brightness = 0.55 + 0.75 * fromFront + 0.18 * fromBehind;
    vTexturePosition = texturePosition;
    gl_Position = vec4(turned.xy * scale + shift, -turned.z / 400.0, 1.0);
  }`;

const PIXEL_SHADER = `
  precision mediump float;
  uniform sampler2D sheet;
  varying vec2 vTexturePosition;
  varying float brightness;
  void main() {
    gl_FragColor = vec4(texture2D(sheet, vTexturePosition).rgb * brightness, 1.0);
  }`;

const NUMBERS_PER_CORNER = 8; // position, normal, texture position

export class Viewer {
  /** `images` maps sheet names to loaded images. */
  constructor(canvas, images) {
    this.canvas = canvas;
    const gl = canvas.getContext("webgl", { antialias: true, preserveDrawingBuffer: true });
    if (!gl) throw new Error("This browser cannot show 3D pictures (WebGL is missing or switched off).");
    this.gl = gl;
    this.program = createProgram(gl);
    this.textures = {};
    for (const [name, image] of Object.entries(images)) this.textures[name] = createTexture(gl, image);
    this.buffer = gl.createBuffer();
    this.batches = [];
    this.view = { turn: 0, tilt: 0, zoom: 1, shift: [0, 0], margin: 0.92 };
    gl.enable(gl.DEPTH_TEST);
  }

  show(triangles) {
    const { gl } = this;
    const sheets = [...new Set(triangles.map((triangle) => triangle.sheet))];
    const numbers = [];
    this.batches = [];
    for (const sheet of sheets) {
      const start = numbers.length / NUMBERS_PER_CORNER;
      for (const triangle of triangles) {
        if (triangle.sheet !== sheet) continue;
        const points = triangle.points.map(toViewDirection);
        const normal = normalOf(points);
        points.forEach((point, i) => numbers.push(...point, ...normal, ...triangle.texture[i]));
      }
      this.batches.push({ sheet, start, count: numbers.length / NUMBERS_PER_CORNER - start });
    }
    this.box = boxAround(triangles.flatMap((triangle) => triangle.points.map(toViewDirection)));
    gl.bindBuffer(gl.ARRAY_BUFFER, this.buffer);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(numbers), gl.STATIC_DRAW);
    this.draw();
  }

  draw() {
    const { gl, program, canvas, view } = this;
    if (!this.batches.length) return;
    gl.viewport(0, 0, canvas.width, canvas.height);
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.useProgram(program);

    gl.bindBuffer(gl.ARRAY_BUFFER, this.buffer);
    connect(gl, program, "position", 3, 0);
    connect(gl, program, "normal", 3, 3);
    connect(gl, program, "texturePosition", 2, 6);

    // Big enough to fill the picture, but always in full sight.
    const [width, height] = this.box.size;
    const perPixel = view.margin * view.zoom * Math.min(canvas.width / width, canvas.height / height);
    gl.uniform2f(place(gl, program, "scale"), (2 * perPixel) / canvas.width, (2 * perPixel) / canvas.height);
    gl.uniform2fv(place(gl, program, "shift"), view.shift);
    gl.uniform3fv(place(gl, program, "centre"), this.box.centre);
    gl.uniformMatrix3fv(place(gl, program, "rotation"), false, rotation(view.turn, view.tilt));

    for (const { sheet, start, count } of this.batches) {
      gl.bindTexture(gl.TEXTURE_2D, this.textures[sheet]);
      gl.drawArrays(gl.TRIANGLES, start, count);
    }
  }
}

/** Grip on the left, blade to the right, cutting edge down. */
function toViewDirection([x, y, z]) {
  return [-x, -y, z];
}

function rotation(turn, tilt) {
  const [cosTurn, sinTurn, cosTilt, sinTilt] = [Math.cos(turn), Math.sin(turn), Math.cos(tilt), Math.sin(tilt)];
  // Column by column: first turned around the upright axis, then around the long axis of the sword.
  return [
    cosTurn, 0, -sinTurn,
    sinTurn * sinTilt, cosTilt, cosTurn * sinTilt,
    sinTurn * cosTilt, -sinTilt, cosTurn * cosTilt,
  ];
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

function createProgram(gl) {
  const program = gl.createProgram();
  for (const [type, source] of [[gl.VERTEX_SHADER, VERTEX_SHADER], [gl.FRAGMENT_SHADER, PIXEL_SHADER]]) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader));
    gl.attachShader(program, shader);
  }
  gl.linkProgram(program);
  return program;
}

function createTexture(gl, image) {
  const texture = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, texture);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, image);
  gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
  const sharper = gl.getExtension("EXT_texture_filter_anisotropic");
  if (sharper) gl.texParameteri(gl.TEXTURE_2D, sharper.TEXTURE_MAX_ANISOTROPY_EXT, 8);
  return texture;
}

function connect(gl, program, name, size, offset) {
  const location = gl.getAttribLocation(program, name);
  const bytes = Float32Array.BYTES_PER_ELEMENT;
  gl.enableVertexAttribArray(location);
  gl.vertexAttribPointer(location, size, gl.FLOAT, false, NUMBERS_PER_CORNER * bytes, offset * bytes);
}

function place(gl, program, name) {
  return gl.getUniformLocation(program, name);
}
