import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { C as P } from "@/lib/palette";

// tones the floor is painted with
const C = { porcelain: "#F3F8F6", water: P.water, dren: P.red, pine: "#12363A", blush: "#EFC4BB" };

/**
 * The cover pool. Three layers:
 *  1. a mosaic floor (2D canvas) with the headline set into it as cut tiles
 *  2. a GPU height-field water simulation that refracts that floor
 *  3. four objects floating on top (models baked in Blender, scripts/house/cover.py).
 *     Each one lives in its own rectangle: it drifts there and can be dragged there,
 *     and no two rectangles touch, so objects can never meet.
 */

export type FloatKind = "massage" | "face" | "pool" | "nails";
/** Outline of an object on screen, in css px from the top left of the canvas. */
export type FloatBox = { x: number; y: number; w: number; h: number };

const VERT = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;

const DROP = `
varying vec2 vUv; uniform sampler2D t; uniform vec2 center, aspect; uniform float radius, strength;
void main(){
  vec4 d = texture2D(t, vUv);
  float k = max(0.0, 1.0 - length((center - vUv) * aspect) / radius);
  d.r += (0.5 - cos(k * 3.14159265) * 0.5) * strength;
  gl_FragColor = d;
}`;

const STEP = `
varying vec2 vUv; uniform sampler2D t; uniform vec2 px;
void main(){
  vec4 d = texture2D(t, vUv);
  float avg = 0.25 * (texture2D(t, vUv + vec2(px.x,0.)).r + texture2D(t, vUv - vec2(px.x,0.)).r
            + texture2D(t, vUv + vec2(0.,px.y)).r + texture2D(t, vUv - vec2(0.,px.y)).r);
  d.g += (avg - d.r) * 1.9;
  d.g *= 0.986;
  d.r = (d.r + d.g) * 0.9992;
  gl_FragColor = d;
}`;

const VIEW = `
varying vec2 vUv;
uniform sampler2D tSim, tFloor; uniform vec2 px, res; uniform float time, reveal;
uniform vec4 shade[4]; uniform vec3 deep, light;

float caustic(vec2 p, float t){
  // iterated turbulence, after Dave Hoskins / joltz0r
  p = mod(p, 6.28318) - 250.0;
  vec2 i = p; float c = 1.0; const float inten = 0.005;
  for (int n = 0; n < 4; n++) {
    float tt = t * (1.0 - 3.2 / float(n + 1));
    i = p + vec2(cos(tt - i.x) + sin(tt + i.y), sin(tt - i.y) + cos(tt + i.x));
    c += 1.0 / length(vec2(p.x / (sin(i.x + tt) / inten), p.y / (cos(i.y + tt) / inten)));
  }
  c /= 4.0; c = 1.17 - pow(c, 1.4);
  return pow(abs(c), 8.0);
}

void main(){
  float l = texture2D(tSim, vUv - vec2(px.x,0.)).r, r = texture2D(tSim, vUv + vec2(px.x,0.)).r;
  float b = texture2D(tSim, vUv - vec2(0.,px.y)).r, u = texture2D(tSim, vUv + vec2(0.,px.y)).r;
  float h = texture2D(tSim, vUv).r;
  vec2 p = vUv * res;
  // slow swell so the surface never sits still
  vec2 swell = vec2(
    sin(p.y * 0.011 + time * 0.7) + 0.6 * sin(p.x * 0.017 - p.y * 0.009 + time * 0.9),
    cos(p.x * 0.012 - time * 0.6) + 0.6 * cos(p.y * 0.019 + p.x * 0.007 + time * 0.8)) * 0.018;
  vec2 n = vec2(r - l, u - b) * 1.1 + swell;

  vec2 q = p + n * 62.0;
  vec3 col = texture2D(tFloor, q / res).rgb;

  float lap = l + r + b + u - 4.0 * h;
  float c = caustic(q * 0.0072, time * 0.4);
  col *= 0.95 + 0.34 * clamp(c, 0.0, 1.0) - clamp(lap * 2.2, -0.28, 0.2);

  for (int i = 0; i < 4; i++) {
    vec2 d = q - (shade[i].xy + vec2(shade[i].z * 0.34, -shade[i].z * 0.42));
    float dl = length(d);
    float s = 1.0 - smoothstep(shade[i].z * 0.62, shade[i].z * 1.22, dl);
    s *= mix(1.0, smoothstep(shade[i].z * 0.2, shade[i].z * 0.52, dl), shade[i].w); // rings let light through
    col = mix(col, col * vec3(0.50, 0.63, 0.66), s * 0.85);
  }

  vec3 N = normalize(vec3(-n * 2.4, 1.0));
  vec3 H = normalize(normalize(vec3(-0.45, 0.65, 0.75)) + vec3(0.,0.,1.));
  float spec = pow(max(dot(N, H), 0.0), 130.0);
  float slope = clamp(length(n) * 1.1, 0.0, 1.0);
  col = mix(col, light, slope * 0.16);
  col += spec * 0.5 * light;

  // pool wall throws a shade along the top and left
  col = mix(col, col * vec3(0.72, 0.84, 0.85), (1.0 - smoothstep(0.0, 120.0, res.y - p.y)) * 0.55);
  col = mix(deep, col, reveal);
  gl_FragColor = vec4(col, 1.0);
}`;

const mixHex = (a: string, b: string, t: number) =>
  "#" + new THREE.Color(a).lerp(new THREE.Color(b), t).getHexString();

/** Draws tiles with grout, jittering tone per tile. */
function tiles(
  ctx: CanvasRenderingContext2D, w: number, h: number, size: number, tones: string[], grout: number, seed: number,
) {
  let s = seed;
  const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let y = 0, row = 0; y < h; y += size, row++)
    for (let x = 0; x < w; x += size) {
      ctx.fillStyle = tones[Math.floor(rnd() * tones.length)];
      const j = grout * 0.35;
      ctx.fillRect(x + grout / 2 + (rnd() - 0.5) * j, y + grout / 2 + (rnd() - 0.5) * j, size - grout, size - grout);
    }
}

/** Stacked layout: headline on top, objects below. */
const isTall = (w: number, h: number) => w < 900 || h > w * 0.95;

export type FloorLayout = { lines: string[]; family: string };
/** Space the headline takes, in css px from the top left. */
export type TextRect = { right: number; bottom: number };

export function paintFloor(canvas: HTMLCanvasElement, w: number, h: number, dpr: number, f: FloorLayout, top: number): TextRect {
  canvas.width = Math.round(w * dpr);
  canvas.height = Math.round(h * dpr);
  const ctx = canvas.getContext("2d")!;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  const portrait = isTall(w, h);
  const size = portrait ? Math.max(11, Math.round(w / 52)) : Math.max(13, Math.round(w / 100));
  const grout = w < 760 ? 1.1 : 1.5;

  ctx.fillStyle = mixHex(C.water, C.pine, 0.2);
  ctx.fillRect(0, 0, w, h);
  tiles(ctx, w, h, size, [C.water, mixHex(C.water, C.porcelain, 0.18), mixHex(C.water, C.pine, 0.06), mixHex(C.water, C.porcelain, 0.07), mixHex(C.water, C.pine, 0.1)], grout, 71);

  // fit the headline
  const maxW = portrait ? w * (w < 600 ? 0.86 : 0.8) : w * 0.5;
  const maxH = portrait ? (h - top) * (w < 600 ? 0.42 : 0.5) : h - top - h * 0.07;
  const font = (px: number) => `800 ${px}px ${f.family}`;
  ctx.font = font(100);
  const widest = Math.max(...f.lines.map((l) => ctx.measureText(l).width));
  const lead = 0.83;
  const px = Math.min((maxW / widest) * 100, maxH / (lead * (f.lines.length - 1) + 1.02));
  const left = portrait ? w * 0.05 : w * 0.04;
  const first = top + px * 0.8;

  const draw = (c: CanvasRenderingContext2D, stroke: boolean) => {
    c.font = font(px);
    c.textBaseline = "alphabetic";
    c.lineJoin = "round";
    f.lines.forEach((l, i) => (stroke ? c.strokeText(l, left, first + i * px * lead) : c.fillText(l, left, first + i * px * lead)));
  };

  // grout channel around the letters, then the cut dren-red tiles
  ctx.strokeStyle = mixHex(C.porcelain, C.water, 0.25);
  ctx.lineWidth = grout * 4;
  draw(ctx, true);
  const layer = document.createElement("canvas");
  layer.width = canvas.width;
  layer.height = canvas.height;
  const lc = layer.getContext("2d")!;
  lc.setTransform(dpr, 0, 0, dpr, 0, 0);
  lc.fillStyle = mixHex(C.dren, C.blush, 0.42);
  lc.fillRect(0, 0, w, h);
  tiles(lc, w, h, size, [C.dren, mixHex(C.dren, "#000000", 0.16), mixHex(C.dren, C.blush, 0.08), C.dren], grout, 1913);
  // all lines go on one mask first: destination-in would erase line by line
  const mask = document.createElement("canvas");
  mask.width = canvas.width;
  mask.height = canvas.height;
  const mc = mask.getContext("2d")!;
  mc.setTransform(dpr, 0, 0, dpr, 0, 0);
  draw(mc, false);
  lc.setTransform(1, 0, 0, 1, 0, 0);
  lc.globalCompositeOperation = "destination-in";
  lc.drawImage(mask, 0, 0);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.drawImage(layer, 0, 0);
  const low = /[gjpqy]/.test(f.lines[f.lines.length - 1]) ? 0.23 : 0.03;
  return { right: left + (widest / 100) * px, bottom: first + (f.lines.length - 1) * px * lead + px * low };
}

/* ---------- objects ---------- */

const KINDS: FloatKind[] = ["massage", "face", "pool", "nails"];
/** Half extents of each model at radius 1, measured with every tilt and sway it makes. */
const EXT: Record<FloatKind, { l: number; r: number; t: number; b: number }> = {
  massage: { l: 0.66, r: 0.78, t: 1.0, b: 1.04 },
  face: { l: 1.02, r: 1.11, t: 1.13, b: 1.18 },
  pool: { l: 1, r: 1, t: 1, b: 1 },
  nails: { l: 0.85, r: 0.83, t: 0.97, b: 1.03 },
};
const SIZE: Record<FloatKind, number> = { massage: 1.05, face: 0.95, pool: 1.05, nails: 1.06 };
/** How round each shadow is, relative to the object radius. */
const SHADE: Record<FloatKind, number> = { massage: 0.62, face: 0.8, pool: 0.92, nails: 0.84 };
/** Where each object rests inside the free room of its rectangle: -1 left or top, 1 right or bottom. */
const REST: Record<FloatKind, [number, number]> = { massage: [0.3, -0.3], face: [-0.15, 0.35], pool: [-0.3, 0.3], nails: [0.25, -0.3] };
/** Hovering makes an object this much bigger. */
const GROW = 1.04;

type Float = {
  kind: FloatKind; model: THREE.Group; tilt: THREE.Group; hover: number; over: boolean; phase: number;
  x: number; y: number; vx: number; vy: number; r: number;
  /** rectangle its centre may never leave, y up */
  x0: number; x1: number; y0: number; y1: number;
  /** resting point and how far it drifts from it */
  ax: number; ay: number; mx: number; my: number;
  held: boolean; gx: number; gy: number; hx: number; hy: number; loose: number;
};

export class Pool {
  private renderer: THREE.WebGLRenderer;
  private quad: THREE.Mesh;
  private flat = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  private a!: THREE.WebGLRenderTarget;
  private b!: THREE.WebGLRenderTarget;
  private drop: THREE.ShaderMaterial;
  private step: THREE.ShaderMaterial;
  private view: THREE.ShaderMaterial;
  private floorCanvas = document.createElement("canvas");
  private floorTex: THREE.CanvasTexture;
  private fx = new THREE.Scene();
  private top = new THREE.Scene();
  private cam = new THREE.OrthographicCamera();
  private floats: Float[] = [];
  private w = 1;
  private h = 1;
  private t = 0;
  private last = 0;
  private raf = 0;
  private started = 0;
  private nextDrip = 4;
  private queue: [number, number, number, number][] = [];
  private pointer = { x: -999, y: -999 };
  running = false;

  constructor(canvas: HTMLCanvasElement, private layout: FloorLayout, private calm: boolean, private onFrame: (p: FloatBox[]) => void) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
    this.renderer.autoClear = false;
    const u = (o: Record<string, unknown>) => Object.fromEntries(Object.entries(o).map(([k, value]) => [k, { value }]));
    const mat = (fragmentShader: string, uniforms: Record<string, unknown>) =>
      new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader, uniforms: u(uniforms), depthTest: false, depthWrite: false });
    const v2 = () => new THREE.Vector2();
    this.drop = mat(DROP, { t: null, center: v2(), aspect: v2(), radius: 0.03, strength: 0 });
    this.step = mat(STEP, { t: null, px: v2() });
    this.floorTex = new THREE.CanvasTexture(this.floorCanvas);
    this.floorTex.colorSpace = THREE.NoColorSpace;
    this.floorTex.generateMipmaps = false;
    this.floorTex.minFilter = THREE.LinearFilter;
    // sRGB triplets: this shader writes display values directly
    const raw = (hex: string) => new THREE.Vector3(...[1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255));
    this.view = mat(VIEW, {
      tSim: null, tFloor: this.floorTex, px: v2(), res: v2(), time: 0, reveal: calm ? 1 : 0,
      shade: Array.from({ length: 4 }, () => new THREE.Vector4(-999, -999, 1, 0)),
      deep: raw(C.water), light: raw(C.porcelain),
    });
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.view);
    this.quad.frustumCulled = false;
    this.fx.add(this.quad);

    KINDS.forEach((kind, i) => {
      const model = new THREE.Group(), tilt = new THREE.Group();
      tilt.add(model);
      this.top.add(tilt);
      this.floats.push({
        kind, model, tilt, hover: 0, over: false, phase: i * 1.9, x: 0, y: 0, vx: 0, vy: 0, r: 60,
        x0: 0, x1: 0, y0: 0, y1: 0, ax: 0, ay: 0, mx: 0, my: 0, held: false, gx: 0, gy: 0, hx: 0, hy: 0, loose: 1,
      });
    });
    this.load();
  }

  /** Baked models: one texture each, light already painted in. */
  private load() {
    const gltf = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
    const tex = new THREE.TextureLoader();
    for (const f of this.floats)
      Promise.all([gltf.loadAsync(`/cover/${f.kind}.glb`), tex.loadAsync(`/cover/${f.kind}.webp`)]).then(([g, map]) => {
        map.flipY = false;
        map.colorSpace = THREE.SRGBColorSpace;
        map.anisotropy = 8;
        const mat = new THREE.MeshBasicMaterial({ map, side: THREE.DoubleSide });
        g.scene.traverse((o) => { if ((o as THREE.Mesh).isMesh) (o as THREE.Mesh).material = mat; });
        f.model.add(g.scene);
        if (!this.running && this.a) this.frame(performance.now(), true);
      }).catch(() => { /* the label still works without its model */ });
  }

  hover(i: number, over: boolean) {
    this.floats[i].over = over;
  }

  /** top: space kept free for the page header. label: height of the name under an object. */
  resize(w: number, h: number, top: number, label: number) {
    if (w < 2 || h < 2) return;
    this.w = w;
    this.h = h;
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75));
    this.renderer.setSize(w, h, false);
    const cell = Math.max(4, Math.max(w, h) / 320);
    const sw = Math.round(w / cell), sh = Math.round(h / cell);
    const rt = () =>
      new THREE.WebGLRenderTarget(sw, sh, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, depthBuffer: false });
    this.a?.dispose();
    this.b?.dispose();
    this.a = rt();
    this.b = rt();
    this.step.uniforms.px.value.set(1 / sw, 1 / sh);
    this.view.uniforms.px.value.set(1 / sw, 1 / sh);
    this.view.uniforms.res.value.set(w, h);
    this.drop.uniforms.aspect.value.set(w / h, 1);
    Object.assign(this.cam, { left: 0, right: w, top: h, bottom: 0, near: -600, far: 600 });
    this.cam.updateProjectionMatrix();
    const text = paintFloor(this.floorCanvas, w, h, Math.min(devicePixelRatio, 2), this.layout, top);
    this.floorTex.dispose();
    this.floorTex.needsUpdate = true;
    this.place(text, top, label);
    if (!this.running) this.frame(performance.now(), true);
  }

  /**
   * Splits the free water into one rectangle per object, beside the headline on wide
   * screens and under it on tall ones. Object, name and drift all fit inside.
   */
  private place(text: TextRect, top: number, label: number) {
    const { w, h } = this;
    const z = isTall(w, h)
      ? { x0: w * 0.02, x1: w * 0.98, top: text.bottom + 10, bottom: h - 8 }
      : { x0: text.right + w * 0.025, x1: w * 0.985, top: top + 4, bottom: h - 14 };
    const zw = z.x1 - z.x0, zh = z.bottom - z.top;
    const cols = zw / zh > 2 ? 4 : 2, rows = 4 / cols;
    const cw = zw / cols, ch = zh / rows;
    const gap = 3; // half the water kept clear between two rectangles
    const roomX = Math.max(9, cw * 0.05), roomY = Math.max(5, ch * (cw < 260 ? 0.03 : 0.05));
    const base = Math.max(24, Math.min(...KINDS.map((k) => {
      const e = EXT[k], s = SIZE[k] * GROW;
      return Math.min((cw - 2 * gap - 2 * roomX) / ((e.l + e.r) * s), (ch - label - 2 * gap - 2 * roomY) / ((e.t + e.b) * s));
    })));
    this.floats.forEach((f, i) => {
      const e = EXT[f.kind], c = i % cols, row = Math.floor(i / cols);
      f.r = base * SIZE[f.kind];
      const g = f.r * GROW;
      const span = (lo: number, hi: number) => (lo > hi ? [(lo + hi) / 2, (lo + hi) / 2] : [lo, hi]);
      [f.x0, f.x1] = span(z.x0 + c * cw + gap + e.l * g, z.x0 + (c + 1) * cw - gap - e.r * g);
      const [t0, t1] = span(z.top + row * ch + gap + e.t * g, z.top + (row + 1) * ch - gap - label - e.b * g);
      [f.y0, f.y1] = [h - t1, h - t0];
      const hx = (f.x1 - f.x0) / 2, hy = (f.y1 - f.y0) / 2;
      f.mx = Math.min(hx * 0.55, f.r * 0.15);
      f.my = Math.min(hy * 0.75, f.r * 0.12);
      const [rx, ry] = REST[f.kind];
      f.ax = (f.x0 + f.x1) / 2 + THREE.MathUtils.clamp(rx * hx, -f.r * 0.3, f.r * 0.3) * (1 - f.mx / (hx || 1));
      f.ay = (f.y0 + f.y1) / 2 - THREE.MathUtils.clamp(ry * hy, -f.r * 0.2, f.r * 0.2) * (1 - f.my / (hy || 1));
      f.held = false;
      f.x = f.ax;
      f.y = f.ay;
      f.vx = f.vy = 0;
    });
  }

  /** x,y in css px from the top-left of the canvas */
  touch(x: number, y: number, strength = 0.05, radius = 0.035) {
    if (this.queue.length < 14) this.queue.push([x, this.h - y, strength, radius]);
  }

  /** The pointer only stirs the water, it never pushes the objects. */
  move(x: number, y: number) {
    const p = this.pointer, ny = this.h - y;
    const speed = p.x > -900 ? Math.hypot(THREE.MathUtils.clamp(x - p.x, -60, 60), THREE.MathUtils.clamp(ny - p.y, -60, 60)) : 0;
    p.x = x;
    p.y = ny;
    if (speed > 1.5 && !this.calm) this.touch(x, y, Math.min(0.012 + speed * 0.0011, 0.045), 0.03);
  }

  grab(i: number, x: number, y: number) {
    const f = this.floats[i];
    f.gx = x - f.x;
    f.gy = this.h - y - f.y;
  }
  drag(i: number, x: number, y: number) {
    const f = this.floats[i];
    f.held = true;
    f.hx = THREE.MathUtils.clamp(x - f.gx, f.x0, f.x1);
    f.hy = THREE.MathUtils.clamp(this.h - y - f.gy, f.y0, f.y1);
  }
  release(i: number) {
    const f = this.floats[i];
    if (f.held) f.loose = 0;
    f.held = false;
  }

  nudge(i: number) {
    const f = this.floats[i];
    this.touch(f.x, this.h - f.y, 0.09, 0.1);
  }

  /** A burst of drops when the cover first appears */
  splash() {
    if (this.calm) return;
    for (let i = 0; i < 16; i++)
      setTimeout(() => {
        this.touch(this.w * (0.04 + Math.random() * 0.62), this.h * (0.15 + Math.random() * 0.75), 0.1 + Math.random() * 0.12, 0.028 + Math.random() * 0.035);
      }, 60 + i * 75 + Math.random() * 60);
  }

  start() {
    if (this.running) return;
    this.running = true;
    this.last = performance.now();
    if (!this.started) {
      this.started = this.last;
      this.splash();
    }
    if (this.calm) {
      this.frame(this.last, true);
      this.running = false;
      return;
    }
    const loop = (n: number) => {
      if (!this.running) return;
      this.raf = requestAnimationFrame(loop);
      this.frame(n);
    };
    this.raf = requestAnimationFrame(loop);
  }

  stop() {
    this.running = false;
    cancelAnimationFrame(this.raf);
  }

  private pass(m: THREE.ShaderMaterial) {
    m.uniforms.t.value = this.a.texture;
    this.quad.material = m;
    this.renderer.setRenderTarget(this.b);
    this.renderer.render(this.fx, this.flat);
    [this.a, this.b] = [this.b, this.a];
  }

  private frame(now: number, still = false) {
    const real = (now - this.last) / 1000;
    const dt = still ? 0 : Math.min(real, 0.05);
    this.last = now;
    this.t += dt;
    const { w, h } = this;

    if (!still) {
      if (this.t > this.nextDrip) {
        this.touch(Math.random() * w, Math.random() * h, 0.07, 0.025);
        this.nextDrip = this.t + 1.6 + Math.random() * 2.6;
      }
      if (dt > 0) this.drift(dt);
      for (const [x, y, s, r] of this.queue.splice(0)) {
        this.drop.uniforms.center.value.set(x / w, y / h);
        this.drop.uniforms.strength.value = s;
        this.drop.uniforms.radius.value = r;
        this.pass(this.drop);
      }
      const n = dt > 0.024 ? 3 : 2;
      for (let i = 0; i < n; i++) this.pass(this.step);
      const k = this.view.uniforms.reveal;
      k.value = Math.min(1, k.value + real / 0.9);
    }

    this.view.uniforms.tSim.value = this.a.texture;
    this.view.uniforms.time.value = this.t;
    this.floats.forEach((f, i) => this.view.uniforms.shade.value[i].set(f.x, f.y, f.r * SHADE[f.kind], f.kind === "pool" ? 1 : 0));
    this.quad.material = this.view;
    this.renderer.setRenderTarget(null);
    this.renderer.clear();
    this.renderer.render(this.fx, this.flat);
    this.renderer.clearDepth();

    const lean = (v: number) => THREE.MathUtils.clamp(v * 0.0007, -0.09, 0.09);
    for (const f of this.floats) {
      f.tilt.position.set(f.x, f.y, 0);
      f.hover += ((f.over ? 1 : 0) - f.hover) * (dt ? 1 - Math.exp(-dt * 9) : 1);
      f.tilt.scale.setScalar(f.r * (1 + f.hover * (GROW - 1)));
      f.tilt.rotation.set(
        -0.1 + Math.sin(this.t * 0.9 + f.phase) * 0.045 - lean(f.vy),
        0.06 + Math.cos(this.t * 0.75 + f.phase) * 0.045 + lean(f.vx),
        Math.sin(this.t * 0.5 + f.phase * 2) * 0.05);
    }
    this.renderer.render(this.top, this.cam);
    this.onFrame(this.floats.map((f) => {
      const e = EXT[f.kind];
      return { x: f.x - e.l * f.r, y: h - f.y - e.t * f.r, w: (e.l + e.r) * f.r, h: (e.t + e.b) * f.r };
    }));
  }

  /** Two slow waves per axis: close to random, yet always inside the rectangle. */
  private drift(dt: number) {
    const s = Math.sin, t = this.t;
    for (const f of this.floats) {
      const p = f.phase;
      const px = f.ax + f.mx * (0.62 * s(t * 0.52 + p * 1.3) + 0.38 * s(t * 0.31 + p * 2.9));
      const py = f.ay + f.my * (0.62 * s(t * 0.46 + p * 2.1) + 0.38 * s(t * 0.27 + p * 0.7));
      // after a drag the object eases back to its path instead of snapping
      f.loose = Math.min(1, f.loose + dt / 1.6);
      const k = f.held ? 14 : 1.4 + 4 * f.loose * f.loose;
      const e = 1 - Math.exp(-dt * k), bx = f.x, by = f.y;
      f.x = THREE.MathUtils.clamp(f.x + ((f.held ? f.hx : px) - f.x) * e, f.x0, f.x1);
      f.y = THREE.MathUtils.clamp(f.y + ((f.held ? f.hy : py) - f.y) * e, f.y0, f.y1);
      const soft = 1 - Math.exp(-dt * 8);
      f.vx += ((f.x - bx) / dt - f.vx) * soft;
      f.vy += ((f.y - by) / dt - f.vy) * soft;
      const sp = Math.hypot(f.vx, f.vy);
      if (sp > 30 && Math.random() < 0.5)
        this.touch(f.x + (f.vx / sp) * f.r * 0.8, this.h - (f.y + (f.vy / sp) * f.r * 0.8), Math.min(sp * 0.00022, 0.04), (f.r / this.h) * 0.8);
    }
  }

  dispose() {
    this.stop();
    this.a?.dispose();
    this.b?.dispose();
    this.floorTex.dispose();
    this.top.traverse((o) => {
      const m = o as THREE.Mesh;
      m.geometry?.dispose();
      (m.material as THREE.MeshBasicMaterial)?.map?.dispose();
      (m.material as THREE.Material)?.dispose?.();
    });
    this.renderer.dispose();
  }
}
