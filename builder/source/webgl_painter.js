// Paints triangles with WebGL, which uses the graphics card.

import { NUMBERS_PER_CORNER } from "./viewer.js";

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

export class WebglPainter {
  constructor(canvas) {
    const gl = canvas.getContext("webgl", { antialias: true, preserveDrawingBuffer: true });
    if (!gl) throw new Error("WebGL is missing or switched off");
    this.canvas = canvas;
    this.gl = gl;
    this.program = createProgram(gl);
    this.images = {};
    this.textures = {}; // those that were needed so far
    this.buffer = gl.createBuffer();
    this.batches = [];
    gl.enable(gl.DEPTH_TEST);
  }

  useImages(images) {
    for (const texture of Object.values(this.textures)) this.gl.deleteTexture(texture);
    this.images = images;
    this.textures = {};
  }

  useTriangles(numbers, batches) {
    const { gl } = this;
    this.batches = batches;
    gl.bindBuffer(gl.ARRAY_BUFFER, this.buffer);
    gl.bufferData(gl.ARRAY_BUFFER, numbers, gl.STATIC_DRAW);
  }

  paint({ centre, rotation, scale, shift }) {
    const { gl, program, canvas } = this;
    gl.viewport(0, 0, canvas.width, canvas.height);
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.useProgram(program);

    gl.bindBuffer(gl.ARRAY_BUFFER, this.buffer);
    connect(gl, program, "position", 3, 0);
    connect(gl, program, "normal", 3, 3);
    connect(gl, program, "texturePosition", 2, 6);

    gl.uniform2fv(place(gl, program, "scale"), scale);
    gl.uniform2fv(place(gl, program, "shift"), shift);
    gl.uniform3fv(place(gl, program, "centre"), centre);
    gl.uniformMatrix3fv(place(gl, program, "rotation"), false, rotation);

    for (const { sheet, start, count } of this.batches) {
      this.textures[sheet] ??= createTexture(gl, this.images[sheet]);
      gl.bindTexture(gl.TEXTURE_2D, this.textures[sheet]);
      gl.drawArrays(gl.TRIANGLES, start, count);
    }
  }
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
