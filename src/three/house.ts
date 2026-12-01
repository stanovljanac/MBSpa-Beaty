import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { ROOM_IDS, type RoomId } from "@/lib/content";

/**
 * The house: six rooms modelled and lit in Blender (scripts/house). The path-traced
 * light is baked into one texture per room, so the browser only has to draw it.
 * Desktops get one long floor, smaller screens two floors of three.
 */

const W = 4.12, H = 3.12, D = 3.2, FLOOR = -0.18, TOP = 2.94, CEIL = 2.812; // one room with its walls
const GRID: Record<RoomId, [number, number]> = {
  massage: [0, 1], face: [1, 1], nails: [2, 1], pool: [0, 0], sauna: [1, 0], lounge: [2, 0],
};
/** Parts the bake leaves out: the ceiling, seen as a thin edge, and what shows through gaps in slats. */
const CEILING: Record<RoomId, string> = {
  pool: "#d6dfdc", sauna: "#5a3720", massage: "#c9bdae", face: "#d2d8d2", nails: "#dcd3ca", lounge: "#d8d2ca",
};
const BEHIND: Record<RoomId, string> = {
  pool: "#b4c6c1", sauna: "#26130a", massage: "#2b1b12", face: "#9fb5ac", nails: "#b5a99f", lounge: "#b3aaa0",
};
type Anchor = { id: RoomId; x: number; y: number };

const WATER_VERT = `varying vec3 vW; varying vec2 vUv; void main(){ vUv = uv; vec4 w = modelMatrix * vec4(position,1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`;
const NOISE = `
float h21(vec2 p){ p = fract(p*vec2(123.34,456.21)); p += dot(p,p+45.32); return fract(p.x*p.y); }
float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(h21(i),h21(i+vec2(1,0)),f.x), mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x), f.y); }
float wave(vec2 p, float t){ return vn(p*2.1+vec2(t*.22,t*.13)) + .5*vn(p*4.7-vec2(t*.31,-t*.2)) + .25*vn(p*9.5+vec2(-t*.4,t*.5)); }`;
const WATER_FRAG = `${NOISE}
varying vec3 vW; varying vec2 vUv; uniform float t, dim;
void main(){
  vec2 p = vW.xz; float e = .05;
  float a = wave(p,t), bx = wave(p+vec2(e,0.),t), bz = wave(p+vec2(0.,e),t);
  vec3 n = normalize(vec3(-(bx-a)*1.5, 1., -(bz-a)*1.5));
  vec3 v = normalize(cameraPosition - vW);
  float f = pow(1. - max(dot(n,v),0.), 3.);
  vec3 r = reflect(-v, n);
  vec3 sky = mix(vec3(.60,.80,.78), vec3(.97,.99,.99), smoothstep(-.15,.75,r.y + (a-.85)*.45));
  vec3 col = mix(vec3(.47,.73,.71), sky, clamp(.25 + f*.75, 0., 1.));
  float s = pow(max(dot(r, normalize(vec3(-.15,.5,-.85))),0.), 60.);
  col += s*.8;
  gl_FragColor = vec4(col*dim, .52 + f*.3);
}`;
const FRONT_FRAG = `${NOISE}
varying vec3 vW; varying vec2 vUv; uniform float t, dim;
void main(){
  float top = vUv.y + (wave(vec2(vW.x*1.2, 0.), t)-.85)*.02;
  if (top > .985) discard;
  vec3 col = mix(vec3(.40,.68,.67), vec3(.62,.84,.82), smoothstep(0.,1.,vUv.y));
  float line = smoothstep(.95,.985,top);
  gl_FragColor = vec4(mix(col, vec3(.93,.98,.97), line)*dim, .34 + .4*line);
}`;

type RoomNode = {
  id: RoomId; group: THREE.Group; hit: THREE.Mesh; mats: THREE.MeshBasicMaterial[];
  fill: { mat: THREE.MeshBasicMaterial; color: THREE.Color }[]; clip: THREE.Plane[];
  water?: { value: number }; waterT?: { value: number }; light: number;
};

export class House {
  private renderer: THREE.WebGLRenderer;
  private scene = new THREE.Scene();
  private cam = new THREE.PerspectiveCamera(20, 1, 0.5, 300);
  private rooms: RoomNode[] = [];
  private shell = new THREE.Group();
  private terrace = new THREE.Group();
  private terraceMats: THREE.MeshBasicMaterial[] = [];
  private mode: "row" | "grid" = "row";
  private active: RoomId | null = null;
  private hovered: RoomId | null = null;
  private look = new THREE.Vector3();
  private dist = 40;
  private tilt = 0.055;
  private goalLook = new THREE.Vector3();
  private goalDist = 40;
  private ptr = { x: 0, y: 0, sx: 0, sy: 0 };
  private ray = new THREE.Raycaster();
  private w = 1;
  private h = 1;
  private pad = 0;
  private t = 0;
  private last = 0;
  private raf = 0;
  private sized = false;
  private frame?: () => void;
  running = false;

  constructor(private canvas: HTMLCanvasElement, private calm: boolean, onProgress: (done: number) => void) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: "high-performance" });
    this.renderer.localClippingEnabled = true;
    this.scene.add(new THREE.HemisphereLight("#ffffff", "#cfdedb", 2.1));
    const sun = new THREE.DirectionalLight("#fff8ee", 1.7);
    sun.position.set(-6, 14, 16);
    this.scene.add(sun, this.shell, this.terrace);

    for (const id of ROOM_IDS) {
      const group = new THREE.Group();
      const hit = new THREE.Mesh(new THREE.PlaneGeometry(W, TOP - FLOOR), new THREE.MeshBasicMaterial({ visible: false }));
      hit.position.set(0, (TOP + FLOOR) / 2, D / 2);
      hit.userData.id = id;
      group.add(hit);
      this.scene.add(group);
      const fill = [CEILING[id], BEHIND[id]].map((c) => {
        const mat = new THREE.MeshBasicMaterial({ side: THREE.BackSide });
        return { mat, color: new THREE.Color(c) };
      });
      const top = new THREE.Mesh(new THREE.PlaneGeometry(4, D).rotateX(-Math.PI / 2), fill[0].mat);
      top.position.y = CEIL;
      const box = new THREE.Mesh(new THREE.BoxGeometry(3.99, CEIL + 0.04, D - 0.02), fill[1].mat);
      box.position.y = CEIL / 2 - 0.02 + 0.004;
      group.add(top, box);
      const clip = [new THREE.Plane(new THREE.Vector3(1, 0, 0)), new THREE.Plane(new THREE.Vector3(-1, 0, 0))];
      this.rooms.push({ id, group, hit, mats: [], fill, clip, light: 1 });
    }
    this.load(onProgress);
  }

  private async load(onProgress: (done: number) => void) {
    const gltf = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
    const tex = new THREE.TextureLoader();
    const big = Math.max(innerWidth, 1) * Math.min(devicePixelRatio, 2) > 1100;
    const max = this.renderer.capabilities.getMaxAnisotropy();
    let done = 0;
    const fetchModel = async (name: string, into: THREE.Group, mats: THREE.MeshBasicMaterial[], clippingPlanes: THREE.Plane[] | null = null) => {
      try {
        const [g, map] = await Promise.all([
          gltf.loadAsync(`/house/${name}.glb`),
          tex.loadAsync(`/house/${name}-${big ? "2k" : "1k"}.webp`),
        ]);
        map.flipY = false;
        map.colorSpace = THREE.SRGBColorSpace;
        map.anisotropy = Math.min(8, max);
        const solid = new THREE.MeshBasicMaterial({ map, side: THREE.DoubleSide, clippingPlanes });
        const cut = new THREE.MeshBasicMaterial({ map, side: THREE.DoubleSide, alphaTest: 0.5, clippingPlanes });
        mats.push(solid, cut);
        g.scene.traverse((o) => {
          const m = o as THREE.Mesh;
          if (m.isMesh) m.material = (m.material as THREE.Material).name.startsWith("cutout") ? cut : solid;
        });
        into.add(g.scene);
      } catch { /* a missing room leaves an empty frame, the list still works */ }
      onProgress(++done / (this.rooms.length + 1));
      if (!this.running) this.still();
    };
    await Promise.all([
      ...this.rooms.map(async (r) => {
        await fetchModel(r.id, r.group, r.mats, r.clip);
        if (r.id === "pool") this.water(r);
      }),
      fetchModel("terrace", this.terrace, this.terraceMats),
    ]);
  }

  /** Moving surface and the glassy cut face of the pool. */
  private water(r: RoomNode) {
    const time = { value: 0 }, dim = { value: 1 };
    const mat = (fragmentShader: string) =>
      new THREE.ShaderMaterial({ vertexShader: WATER_VERT, fragmentShader, uniforms: { t: time, dim }, transparent: true, depthWrite: false });
    const z0 = -0.4, z1 = D / 2 - 0.005, y = 0.8;
    const top = new THREE.Mesh(new THREE.PlaneGeometry(3.96, z1 - z0).rotateX(-Math.PI / 2), mat(WATER_FRAG));
    top.position.set(0, y, (z0 + z1) / 2);
    const front = new THREE.Mesh(new THREE.PlaneGeometry(3.96, y), mat(FRONT_FRAG));
    front.position.set(0, y / 2, z1);
    front.renderOrder = 2;
    r.group.add(top, front);
    r.water = dim;
    r.waterT = time;
  }

  /** Roof, end walls and plinth around the rooms; rebuilt when the layout changes. */
  private build() {
    this.shell.traverse((o) => (o as THREE.Mesh).geometry?.dispose());
    this.shell.clear();
    const cols = this.mode === "row" ? 6 : 3, rows = this.mode === "row" ? 1 : 2;
    const fw = cols * W, top = (rows - 1) * H + TOP;
    const mat = (color: string, roughness = 0.9) => new THREE.MeshStandardMaterial({ color, roughness });
    const white = mat("#FBFBFA"), red = mat("#6E1026", 0.7), stone = mat("#E3E8E6"), under = mat("#CFB48C", 0.8);
    const box = (w: number, h: number, d: number, m: THREE.Material, x: number, y: number, z: number, r = 0.03) => {
      const o = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, Math.min(r, h / 2.2, w / 2.2, d / 2.2)), m);
      o.position.set(x, y, z);
      this.shell.add(o);
      return o;
    };
    for (const s of [-1, 1]) box(0.16, top - FLOOR, D, white, s * (fw / 2 + 0.08), (top + FLOOR) / 2, 0, 0.01);
    box(fw + 0.5, 0.07, D + 0.8, under, 0, top + 0.035, 0.12, 0.01);
    box(fw + 0.6, 0.2, D + 0.9, white, 0, top + 0.17, 0.12, 0.04);
    box(fw + 0.64, 0.07, D + 0.94, red, 0, top + 0.3, 0.12, 0.02);
    box(fw + 0.36, 0.14, D + 0.4, stone, 0, FLOOR - 0.07, 0.1, 0.03);
    box(fw + 0.8, 0.14, D + 1.1, stone, 0, FLOOR - 0.21, 0.2, 0.03);
    // soft contact shadow on the ground
    const sh = new THREE.Mesh(
      new THREE.PlaneGeometry(fw + 7, D + 7).rotateX(-Math.PI / 2),
      new THREE.MeshBasicMaterial({ map: softBox(fw + 7, D + 7), transparent: true, depthWrite: false }),
    );
    sh.position.set(0, FLOOR - 0.279, 0.6);
    this.shell.add(sh);

    this.terrace.position.set(0, top + 0.335, 0.05);
    this.rooms.forEach((r, i) => {
      const [c, f] = this.mode === "row" ? [i, 0] : GRID[r.id];
      const x = (c - (cols - 1) / 2) * W;
      r.group.position.set(x, f * H, 0);
      // leaves stop at the wall
      r.clip[0].constant = W / 2 + 0.004 - x;
      r.clip[1].constant = W / 2 + 0.004 + x;
    });
  }

  /* ---------- interaction ---------- */

  focus(id: RoomId | null) {
    this.active = id;
    this.aim();
    if (this.calm) this.still();
  }

  private node(id: RoomId) {
    return this.rooms[ROOM_IDS.indexOf(id)];
  }

  private aim() {
    const aspect = this.w / this.h;
    const tan = Math.tan(THREE.MathUtils.degToRad(this.cam.fov / 2));
    const fit = (w: number, h: number) => Math.max(h / 2 / tan, w / 2 / (tan * aspect)) + D / 2;
    if (this.active) {
      const p = this.node(this.active).group.position;
      this.goalLook.set(p.x, p.y + (TOP + FLOOR) / 2, 0);
      this.goalDist = fit(W * 1.02, (TOP - FLOOR) * 1.06);
      return;
    }
    const row = this.mode === "row";
    const fw = (row ? 6 : 3) * W, fh = (row ? 0 : H) + TOP - FLOOR;
    // in a row the rooms line up with the six columns above the house
    const span = row ? (fw * this.w) / Math.max(1, this.w - 2 * this.pad) : fw + 1.5;
    const roof = 2.75; // terrace and its parasol
    this.goalLook.set(0, FLOOR + (fh + roof) / 2 - 0.1, 0);
    this.goalDist = fit(span, fh + roof + 1.1);
  }

  private pick(x: number, y: number): RoomId | null {
    this.ray.setFromCamera(new THREE.Vector2((x / this.w) * 2 - 1, 1 - (y / this.h) * 2), this.cam);
    return (this.ray.intersectObjects(this.rooms.map((r) => r.hit))[0]?.object.userData.id as RoomId) ?? null;
  }

  /** Follows the mouse; returns the room under it. */
  pointer(x: number, y: number): RoomId | null {
    this.ptr.x = (x / this.w) * 2 - 1;
    this.ptr.y = (y / this.h) * 2 - 1;
    this.hovered = this.pick(x, y);
    this.canvas.style.cursor = this.hovered ? "pointer" : "";
    return this.hovered;
  }
  light(id: RoomId | null) {
    this.hovered = id;
  }
  leave() {
    this.hovered = null;
    this.ptr.x = this.ptr.y = 0;
  }
  click(x: number, y: number) {
    return this.pick(x, y);
  }

  /** Screen position (css px) of every room's floor in the long house, or of the slab under it in the two-floor one. */
  anchors(): Anchor[] {
    const v = new THREE.Vector3(), drop = this.mode === "row" ? 0.02 : -0.15;
    return this.rooms.map((r) => {
      const p = r.group.position;
      v.set(p.x, p.y + drop, D / 2).project(this.cam);
      return { id: r.id, x: ((v.x + 1) / 2) * this.w, y: ((1 - v.y) / 2) * this.h };
    });
  }

  resize(w: number, h: number, pad: number, row: boolean) {
    if (w < 2 || h < 2) return;
    const mode = row ? "row" : "grid";
    const fresh = !this.sized || mode !== this.mode;
    this.w = w;
    this.h = h;
    this.pad = pad;
    this.mode = mode;
    if (fresh) this.build();
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    this.renderer.setSize(w, h, false);
    this.cam.aspect = w / h;
    this.cam.updateProjectionMatrix();
    this.aim();
    if (fresh) {
      this.look.copy(this.goalLook);
      this.dist = this.goalDist;
      this.sized = true;
    }
    if (!this.running) this.still();
  }

  private still() {
    if (!this.sized) return;
    this.look.copy(this.goalLook);
    this.dist = this.goalDist;
    this.draw(0, 1);
    this.frame?.();
  }

  start(onFrame?: () => void) {
    this.frame = onFrame;
    if (this.running) return;
    if (this.calm) {
      this.still();
      return;
    }
    this.running = true;
    this.last = performance.now();
    const loop = (n: number) => {
      if (!this.running) return;
      this.raf = requestAnimationFrame(loop);
      const dt = Math.min((n - this.last) / 1000, 0.05);
      this.last = n;
      this.draw(dt, 1 - Math.exp(-dt * 3.6));
      this.frame?.();
    };
    this.raf = requestAnimationFrame(loop);
  }
  stop() {
    this.running = false;
    cancelAnimationFrame(this.raf);
  }

  private draw(dt: number, k: number) {
    this.t += dt;
    this.look.lerp(this.goalLook, k);
    this.dist += (this.goalDist - this.dist) * k;
    const soft = dt ? 1 - Math.exp(-dt * 4) : 1;
    this.ptr.sx += (this.ptr.x - this.ptr.sx) * soft;
    this.ptr.sy += (this.ptr.y - this.ptr.sy) * soft;
    // closer views may turn more, the baked light still holds there
    const reach = this.active ? 0.13 : 0.05;
    const az = this.ptr.sx * reach;
    this.tilt += ((this.active ? 0.13 : 0.055) - this.tilt) * k;
    const el = this.tilt - this.ptr.sy * 0.025;
    this.cam.position.set(
      this.look.x + Math.sin(az) * Math.cos(el) * this.dist,
      this.look.y + Math.sin(el) * this.dist,
      this.look.z + Math.cos(az) * Math.cos(el) * this.dist,
    );
    this.cam.lookAt(this.look);
    const out = this.active ? 0.75 : 1;
    for (const m of this.terraceMats) m.color.setScalar(m.color.r + (out - m.color.r) * (dt ? 1 - Math.exp(-dt * 7) : 1));
    for (const r of this.rooms) {
      const goal = this.active
        ? r.id === this.active ? 1 : r.id === this.hovered ? 0.82 : 0.6
        : this.hovered && r.id !== this.hovered ? 0.8 : 1;
      r.light += (goal - r.light) * (dt ? 1 - Math.exp(-dt * 7) : 1);
      for (const m of r.mats) m.color.setScalar(r.light);
      for (const f of r.fill) f.mat.color.copy(f.color).multiplyScalar(r.light);
      if (r.water) r.water.value = r.light;
      if (r.waterT) r.waterT.value = this.t;
    }
    this.renderer.render(this.scene, this.cam);
  }

  dispose() {
    this.stop();
    this.scene.traverse((o) => {
      const x = o as THREE.Mesh;
      x.geometry?.dispose();
      const mm = x.material;
      (Array.isArray(mm) ? mm : [mm]).forEach((q) => {
        (q as THREE.MeshBasicMaterial)?.map?.dispose();
        q?.dispose?.();
      });
    });
    this.renderer.dispose();
  }
}

/** Blurred rectangle used as the contact shadow. */
function softBox(w: number, d: number) {
  const s = 24;
  const c = document.createElement("canvas");
  c.width = Math.round(w * s);
  c.height = Math.round(d * s);
  const x = c.getContext("2d")!;
  x.filter = `blur(${s * 0.75}px)`;
  x.fillStyle = "rgba(43,40,41,0.42)";
  x.fillRect(s * 3, s * 2.6, c.width - s * 6, c.height - s * 5.6);
  return new THREE.CanvasTexture(c);
}
