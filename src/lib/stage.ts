import {
  ExtrudeGeometry, BufferGeometry, BufferAttribute, Group, LinearFilter, Mesh, PerspectiveCamera, Points, Scene,
  ShaderMaterial, Shape, Texture, TextureLoader, Vector2, Vector3, Vector4, VideoTexture, WebGLRenderer, NoColorSpace,
} from "three";

export type StageItem = { poster: string; preview: string };
type Options = { canvas: HTMLCanvasElement; slot: HTMLElement; items: StageItem[]; calm: boolean; onChange: (i: number) => void; onReady: () => void };

const FOV = 30;
const CAM_Z = 12;
const GAP = 0.118;
const VIEW_H = 2 * CAM_Z * Math.tan((FOV * Math.PI) / 360);
const STEP = 0.5;
const EDGES = [new Vector3(0.0, 0.66, 0.89), new Vector3(1.0, 0.24, 0.55), new Vector3(1.0, 0.82, 0.05)];

const dotVertex = /* glsl */ `
uniform sampler2D uA; uniform sampler2D uB; uniform float uMix; uniform vec2 uFit;
uniform vec4 uRect; uniform vec2 uPointer; uniform float uPull; uniform float uTime; uniform float uScale; uniform float uIn;
varying vec3 vColor;
float hash(vec2 p){ return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); }
void main(){
  vec3 p = position;
  vec2 q = (p.xy - uRect.xy) / uRect.zw;
  float edge = length(q * vec2(0.92, 0.8)) + (hash(floor(p.xy * 8.0)) - 0.5) * 0.28;
  float mask = (1.0 - smoothstep(0.62, 1.02, edge)) * uIn;
  vec2 uv = (q * 0.5) * uFit + 0.5;
  vec3 tex = mix(texture2D(uA, uv).rgb, texture2D(uB, uv).rgb, uMix);
  float lum = dot(tex, vec3(0.299, 0.587, 0.114));
  float ink = smoothstep(0.02, 0.92, 1.0 - lum);
  float near = exp(-dot(p.xy - uPointer, p.xy - uPointer) * 1.1) * uPull;
  float wave = sin(p.x * 0.9 + uTime * 0.7) * cos(p.y * 1.1 - uTime * 0.5);
  p.z += mask * (lum - 0.25) * 1.15 + near * 0.75 + wave * 0.07;
  float size = mix(0.25, mix(0.22, 1.02, ink), mask) + near * 0.42;
  vec3 vivid = clamp(mix(vec3(lum), tex, 1.55), 0.0, 1.0);
  vColor = mix(mix(vec3(0.72, 0.74, 0.80), vec3(1.0, 0.24, 0.55), near * 0.9), vivid, mask);
  vec4 mv = modelViewMatrix * vec4(p, 1.0);
  gl_Position = projectionMatrix * mv;
  gl_PointSize = size * ${GAP.toFixed(3)} * uScale / -mv.z;
}`;
const dotFragment = /* glsl */ `
varying vec3 vColor;
void main(){
  float d = length(gl_PointCoord - 0.5);
  float w = fwidth(d);
  float a = 1.0 - smoothstep(0.5 - w * 1.5, 0.5, d);
  if (a < 0.02) discard;
  gl_FragColor = vec4(vColor, a);
}`;
const slabVertex = /* glsl */ `
varying vec2 vUv; varying vec3 vN; uniform vec2 uSize;
void main(){ vUv = position.xy / uSize + 0.5; vN = normalize(normalMatrix * normal); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const faceFragment = /* glsl */ `
uniform sampler2D uMap; uniform float uLit; varying vec2 vUv;
void main(){ gl_FragColor = vec4(mix(vec3(1.0), texture2D(uMap, vUv).rgb, uLit), 1.0); }`;
const sideFragment = /* glsl */ `
uniform vec3 uColor; varying vec3 vN;
void main(){ gl_FragColor = vec4(uColor * (0.86 + 0.14 * vN.y), 1.0); }`;

type Slab = { group: Group; face: ShaderMaterial; poster: Texture };

export class Stage {
  private renderer: WebGLRenderer;
  private scene = new Scene();
  private camera = new PerspectiveCamera(FOV, 1, 0.1, 40);
  private dots = new Group();
  private drum = new Group();
  private points: Points | null = null;
  private dotMat: ShaderMaterial;
  private slabs: Slab[] = [];
  private video: HTMLVideoElement;
  private videoTex: VideoTexture;
  private pos = 0;
  private target = 0;
  private active = -1;
  private live = false;
  private raf = 0;
  private last = 0;
  private slow = 0;
  private dpr: number;
  private visible = false;
  private paused = false;
  private dead = false;
  private mouse = new Vector2();
  private ease = new Vector2();
  private pull = 0;
  private drag: { x: number; from: number; moved: number } | null = null;
  private slabH = 3;
  private untouched = true;
  private wait = 0;
  private observers: { disconnect(): void }[] = [];
  private off = new AbortController();

  constructor(private o: Options) {
    this.renderer = new WebGLRenderer({ canvas: o.canvas, antialias: true, alpha: true, powerPreference: "high-performance" });
    this.renderer.setClearColor(0xffffff, 0);
    this.dpr = Math.min(window.devicePixelRatio || 1, 1.75);
    this.camera.position.z = CAM_Z;
    this.video = document.createElement("video");
    Object.assign(this.video, { muted: true, loop: true, playsInline: true, preload: "auto", crossOrigin: "anonymous" });
    this.videoTex = new VideoTexture(this.video);
    this.videoTex.colorSpace = NoColorSpace;
    const blank = new Texture();
    this.dotMat = new ShaderMaterial({
      vertexShader: dotVertex, fragmentShader: dotFragment, transparent: true, depthWrite: false, depthTest: false,
      uniforms: {
        uA: { value: blank }, uB: { value: blank }, uMix: { value: 1 }, uFit: { value: new Vector2(1, 1) }, uRect: { value: new Vector4(0, 0, 1, 1) },
        uPointer: { value: new Vector2(99, 99) }, uPull: { value: 0 }, uTime: { value: 0 }, uScale: { value: 1 }, uIn: { value: 0 },
      },
    });
    this.scene.add(this.dots, this.drum);
  }

  async start() {
    const loader = new TextureLoader();
    const posters = await Promise.all(this.o.items.map((i) => loader.loadAsync(i.poster)));
    if (this.dead) return;
    posters.forEach((t, i) => {
      t.colorSpace = NoColorSpace;
      t.minFilter = LinearFilter;
      t.generateMipmaps = false;
      const face = new ShaderMaterial({ transparent: true, vertexShader: slabVertex, fragmentShader: faceFragment, uniforms: { uMap: { value: t }, uLit: { value: 1 }, uSize: { value: new Vector2(1, 1) } } });
      const side = new ShaderMaterial({ transparent: true, vertexShader: slabVertex, fragmentShader: sideFragment, uniforms: { uColor: { value: EDGES[i % 3] }, uSize: { value: new Vector2(1, 1) } } });
      const group = new Group();
      group.add(new Mesh(slabGeometry(), [face, side]));
      face.uniforms.uSize!.value.set(9 / 16, 1);
      this.drum.add(group);
      this.slabs.push({ group, face, poster: t });
    });
    this.listen();
    this.resize();
    this.activate(0);
    this.o.onReady();
    this.wake();
  }

  private listen() {
    const { slot, canvas } = this.o;
    const signal = this.off.signal;
    const io = new IntersectionObserver(([e]) => { this.visible = !!e?.isIntersecting; if (this.visible) this.wake(); else this.video.pause(); });
    io.observe(canvas);
    const ro = new ResizeObserver(() => this.resize());
    ro.observe(canvas);
    ro.observe(slot);
    this.observers.push(io, ro);
    document.addEventListener("visibilitychange", () => (document.hidden ? this.video.pause() : this.wake()), { signal });
    this.video.addEventListener("playing", () => { this.live = true; this.paint(); }, { signal });

    canvas.parentElement!.addEventListener("pointermove", (e) => {
      if (e.pointerType === "touch") return;
      const r = canvas.getBoundingClientRect();
      this.mouse.set(((e.clientX - r.left) / r.width) * 2 - 1, 1 - ((e.clientY - r.top) / r.height) * 2);
      this.pull = 1;
    }, { signal, passive: true });
    canvas.parentElement!.addEventListener("pointerleave", () => { this.pull = 0; this.mouse.set(0, 0); }, { signal });

    slot.addEventListener("pointerdown", (e) => {
      this.untouched = false;
      this.drag = { x: e.clientX, from: this.target, moved: 0 };
      try { slot.setPointerCapture(e.pointerId); } catch { /* the pointer is already gone */ }
    }, { signal });
    slot.addEventListener("pointermove", (e) => {
      if (!this.drag) return;
      const dx = e.clientX - this.drag.x;
      this.drag.moved = Math.max(this.drag.moved, Math.abs(dx));
      this.target = this.drag.from - dx / (slot.clientWidth * 0.34);
    }, { signal });
    slot.addEventListener("pointerup", (e) => {
      if (!this.drag) return;
      const { moved, from, x } = this.drag;
      this.drag = null;
      if (moved > 6) {
        const dx = e.clientX - x;
        const near = Math.round(this.target);
        this.target = near === from && Math.abs(dx) > 30 ? from - Math.sign(dx) : near;
        return;
      }
      const r = slot.getBoundingClientRect();
      const side = (e.clientX - r.left) / r.width - 0.5;
      const half = (this.slabH * 0.5625 * r.height) / (2 * this.slotWorldH) / r.width;
      if (Math.abs(side) <= half) slot.dispatchEvent(new CustomEvent("stage-open"));
      else this.go(Math.sign(side));
    }, { signal });
    slot.addEventListener("pointercancel", () => { this.drag = null; this.target = Math.round(this.target); }, { signal });
  }

  private slotWorldH = 1;

  private resize() {
    const { canvas, slot } = this.o;
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    this.renderer.setPixelRatio(this.dpr);
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    const unit = VIEW_H / h;
    const c = canvas.getBoundingClientRect(), s = slot.getBoundingClientRect();
    const cx = (s.left + s.width / 2 - c.left - w / 2) * unit;
    const cy = -(s.top + s.height / 2 - c.top - h / 2) * unit;
    const sw = s.width * unit, sh = s.height * unit;
    this.slotWorldH = sh;
    this.slabH = Math.min(sh * 0.84, sw * 0.86);
    this.drum.position.set(cx, cy, 0.9);
    this.drum.scale.setScalar(this.slabH * (1 - 0.9 / CAM_Z));
    const u = this.dotMat.uniforms;
    const hw = sw * 0.72, hh = sh * (w < 1060 ? 0.6 : 0.74);
    u.uRect!.value.set(cx, cy, hw, hh);
    const rect = hw / hh, tex = 9 / 16;
    u.uFit!.value.set(rect > tex ? 1 : rect / tex, rect > tex ? tex / rect : 1);
    u.uScale!.value = (h * this.dpr) / (2 * Math.tan((FOV * Math.PI) / 360));
    this.buildDots(w * unit, h * unit);
    this.wake();
  }

  private buildDots(w: number, h: number) {
    const cols = Math.ceil((w * 1.16) / GAP), rows = Math.ceil((h * 1.16) / GAP);
    const a = new Float32Array(cols * rows * 3);
    let k = 0;
    for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) {
      a[k++] = (x - (cols - 1) / 2) * GAP;
      a[k++] = (y - (rows - 1) / 2) * GAP;
      a[k++] = 0;
    }
    const g = new BufferGeometry();
    g.setAttribute("position", new BufferAttribute(a, 3));
    if (this.points) { this.points.geometry.dispose(); this.points.geometry = g; return; }
    this.points = new Points(g, this.dotMat);
    this.points.frustumCulled = false;
    this.points.renderOrder = -1;
    this.dots.add(this.points);
  }

  go(d: number) { this.untouched = false; this.target = Math.round(this.target) + d; this.wake(); }
  setPaused(p: boolean) { this.paused = p; if (p) this.video.pause(); else this.wake(); }

  private activate(i: number) {
    if (i === this.active) return;
    this.active = i;
    this.live = false;
    const u = this.dotMat.uniforms;
    const poster = this.slabs[i]!.poster;
    u.uA!.value = u.uB!.value.image ? u.uB!.value : poster;
    if (u.uA!.value === this.videoTex) u.uA!.value = poster;
    u.uB!.value = poster;
    u.uMix!.value = 0;
    this.slabs.forEach((s) => (s.face.uniforms.uMap!.value = s.poster));
    this.o.onChange(i);
    if (this.o.calm) return;
    this.video.src = this.o.items[i]!.preview;
    this.play();
  }

  private play() {
    if (this.paused || this.o.calm || !this.visible || document.hidden) return;
    this.video.play().catch(() => { /* autoplay refused: the poster stays */ });
  }

  private paint() {
    if (!this.live || this.active < 0) return;
    this.slabs[this.active]!.face.uniforms.uMap!.value = this.videoTex;
    this.dotMat.uniforms.uB!.value = this.videoTex;
  }

  private wake() {
    if (this.dead || !this.slabs.length) return;
    if (this.video.paused && this.video.src) this.play();
    if (!this.raf) { this.last = 0; this.raf = requestAnimationFrame(this.frame); }
  }

  private frame = (t: number) => {
    this.raf = 0;
    if (this.dead || !this.visible || document.hidden) return;
    const raw = this.last ? t - this.last : 16;
    const dt = Math.min(raw, 50) / 1000;
    this.last = t;
    this.watchSpeed(raw);

    // Shows the next video every 7 seconds until the visitor takes over.
    if (this.untouched && !this.paused && !this.o.calm && (this.wait += dt) > 7) { this.wait = 0; this.target += 1; }

    const k = (rate: number) => 1 - Math.exp(-rate * dt);
    this.pos += (this.target - this.pos) * k(this.drag ? 18 : 6);
    const n = this.slabs.length;
    const idx = ((Math.round(this.pos) % n) + n) % n;
    if (idx !== this.active) this.activate(idx);
    this.ease.lerp(this.mouse, k(4));

    const u = this.dotMat.uniforms;
    if (!this.o.calm) u.uTime!.value += dt;
    u.uMix!.value += (1 - u.uMix!.value) * k(5);
    u.uIn!.value += (1 - u.uIn!.value) * k(this.o.calm ? 60 : 2.2);
    u.uPull!.value += (this.pull - u.uPull!.value) * k(5);
    u.uPointer!.value.set((this.ease.x * VIEW_H * this.camera.aspect) / 2, (this.ease.y * VIEW_H) / 2);
    const tilt = this.o.calm ? 0 : 1;
    this.dots.rotation.set(-this.ease.y * 0.07 * tilt, this.ease.x * 0.1 * tilt, 0);
    this.drum.rotation.set(-this.ease.y * 0.12 * tilt, this.ease.x * 0.2 * tilt, 0);

    const R = 1.24;
    this.slabs.forEach((s, i) => {
      let o = (((i - this.pos) % n) + n) % n;
      if (o > n / 2) o -= n;
      const a = o * STEP, d = Math.abs(o);
      s.group.position.set(Math.sin(a) * R, -d * 0.012, (Math.cos(a) - 1) * R);
      s.group.rotation.set(0, a * 0.95, -o * 0.018);
      const show = Math.max(0, Math.min(1, 1.9 - d));
      s.group.visible = show > 0.01;
      s.group.scale.setScalar(Math.max(0.001, show * u.uIn!.value * (1 - Math.min(d, 1) * 0.07)));
      s.face.uniforms.uLit!.value = 1 - Math.min(d, 2) * 0.16;
    });
    this.renderer.render(this.scene, this.camera);
    this.raf = requestAnimationFrame(this.frame);
  };

  /** Lowers the resolution on phones that can't keep up, so scrolling stays smooth. */
  private watchSpeed(ms: number) {
    if (ms > 200) return;
    this.slow = ms > 26 ? this.slow + 1 : Math.max(0, this.slow - 0.5);
    if (this.slow > 40 && this.dpr > 0.8) { this.dpr = Math.max(0.75, this.dpr * 0.75); this.slow = 0; this.resize(); }
  }

  destroy() {
    this.dead = true;
    cancelAnimationFrame(this.raf);
    this.off.abort();
    this.observers.forEach((o) => o.disconnect());
    this.video.pause();
    this.video.removeAttribute("src");
    this.video.load();
    this.scene.traverse((m) => {
      if (m instanceof Mesh || m instanceof Points) { m.geometry.dispose(); [m.material].flat().forEach((x: { dispose(): void }) => x.dispose()); }
    });
    this.slabs.forEach((s) => s.poster.dispose());
    this.videoTex.dispose();
    this.renderer.dispose();
  }
}

function slabGeometry() {
  const w = 9 / 16 / 2, h = 0.5, r = 0.035;
  const s = new Shape();
  s.moveTo(-w + r, -h); s.lineTo(w - r, -h); s.quadraticCurveTo(w, -h, w, -h + r);
  s.lineTo(w, h - r); s.quadraticCurveTo(w, h, w - r, h);
  s.lineTo(-w + r, h); s.quadraticCurveTo(-w, h, -w, h - r);
  s.lineTo(-w, -h + r); s.quadraticCurveTo(-w, -h, -w + r, -h);
  return new ExtrudeGeometry(s, { depth: 0.055, bevelEnabled: false, curveSegments: 6 });
}
