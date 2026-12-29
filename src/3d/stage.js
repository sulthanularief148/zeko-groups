// Shared engine: loads the Blender bakes, moves the camera along shots, and only draws when it is on screen.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
export { THREE };

export const B = (x, y, z) => new THREE.Vector3(x, z, -y); // Blender coordinates -> three.js
export const fovOf = (lens) => (2 * Math.atan(12 / lens) * 180) / Math.PI;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (x) => x * x * (3 - 2 * x);
const DIR = '/3d/';

export class Stage {
  constructor(el, { shots, tall, sky, drift = 1 }) {
    this.el = el; this.canvas = el.querySelector('canvas'); this.ticks = []; this.p = 0; this.want = 0; this.mx = 0; this.my = 0; this.tx = 0; this.ty = 0; this.spin = 0; this.spinWant = 0; this.drift = drift;
    this.calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
    this.small = Math.min(innerWidth, innerHeight) < 700;
    this.shotsWide = shots; this.shotsTall = tall || shots;
    const r = (this.renderer = new THREE.WebGLRenderer({ canvas: this.canvas, antialias: true, powerPreference: 'high-performance', alpha: !sky }));
    this.maxDpr = Math.min(devicePixelRatio || 1, this.small ? 2 : 1.75); this.dpr = this.maxDpr; r.setPixelRatio(this.dpr);
    r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1;
    this.scene = new THREE.Scene(); this.camera = new THREE.PerspectiveCamera(30, 1, 0.3, 900);
    if (sky) this.scene.add(skyDome(sky));
    this.size(); new ResizeObserver(() => this.size()).observe(el);
    this.on = true; new IntersectionObserver((e) => { this.on = e[0].isIntersecting; if (this.on) this.wake(); }).observe(el);
    if (!this.calm && matchMedia('(hover:hover)').matches) addEventListener('pointermove', (e) => { this.tx = e.clientX / innerWidth - 0.5; this.ty = e.clientY / innerHeight - 0.5; }, { passive: true });
    document.addEventListener('visibilitychange', () => !document.hidden && this.wake());
    this.canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); el.classList.remove('live'); });
  }
  size() {
    const w = this.el.clientWidth || 1, h = this.el.clientHeight || 1; if (w === this.w && Math.abs(h - this.h) < 90 && this.h && this.small) return; // ignore the phone address bar
    this.w = w; this.h = h; this.tall = w / h < 0.85; this.renderer.setSize(w, h, false); this.camera.aspect = w / h; this.dirty = true;
  }
  drag(target = this.canvas, limit = Infinity) {
    let x0 = null, s0 = 0; target.style.touchAction = 'pan-y'; target.classList.add('can-drag');
    target.addEventListener('pointerdown', (e) => { x0 = e.clientX; s0 = this.spinWant; target.setPointerCapture?.(e.pointerId); target.classList.add('dragging'); });
    target.addEventListener('pointermove', (e) => { if (x0 !== null) this.spinWant = clamp(s0 + ((e.clientX - x0) / this.w) * 3.2, -limit, limit); });
    const up = () => { x0 = null; target.classList.remove('dragging'); }; target.addEventListener('pointerup', up); target.addEventListener('pointercancel', up);
  }
  shot(p) {
    const S = this.tall ? this.shotsTall : this.shotsWide, i = clamp(Math.floor(p), 0, S.length - 1), j = Math.min(i + 1, S.length - 1), t = smooth(clamp(p - i)), a = S[i], b = S[j];
    const L = (u, v) => u.map((q, k) => q + (v[k] - q) * t);
    // orbit between shots instead of cutting through the model
    const ta = L(a.tgt, b.tgt), pa = polar(a), pb = polar(b); let dA = pb[1] - pa[1]; const an = pa[1] + dA * t, rd = pa[0] + (pb[0] - pa[0]) * t + Math.sin(Math.PI * t) * (b.lift || 0), z = pa[2] + (pb[2] - pa[2]) * t;
    return { pos: [ta[0] + Math.cos(an) * rd, ta[1] + Math.sin(an) * rd, ta[2] + z], tgt: ta, fov: fovOf(a.lens + (b.lens - a.lens) * t), sx: (a.sx || 0) + ((b.sx || 0) - (a.sx || 0)) * t, sy: (a.sy || 0) + ((b.sy || 0) - (a.sy || 0)) * t };
  }
  place(time) {
    const s = this.shot(this.p), d = this.calm ? 0 : this.drift, c = this.camera; const a = this.spin + this.mx * 0.22 * d + Math.sin(time * 0.11) * 0.035 * d, dx = s.pos[0] - s.tgt[0], dy = s.pos[1] - s.tgt[1], ca = Math.cos(a), sa = Math.sin(a), r = Math.hypot(dx, dy);
    c.position.copy(B(s.tgt[0] + dx * ca - dy * sa, s.tgt[1] + dx * sa + dy * ca, s.pos[2] - this.my * 0.12 * r * d + Math.sin(time * 0.17) * 0.012 * r * d));
    c.fov = s.fov; c.lookAt(B(...s.tgt)); c.setViewOffset(this.w, this.h, -s.sx * this.w, s.sy * this.h, this.w, this.h); c.updateProjectionMatrix();
  }
  start() { this.t0 = performance.now(); this.live = true; this.p = this.want; this.wake(); }
  wake() { if (!this.live || this.raf) return; this.last = performance.now(); this.raf = requestAnimationFrame((t) => this.frame(t)); }
  frame(now) {
    this.raf = 0; if (!this.on || document.hidden) return; const dt = Math.min(0.05, (now - this.last) / 1000), k = 1 - Math.exp(-dt * 5.5); this.last = now; const T = (now - this.t0) / 1000;
    this.p += (this.want - this.p) * (this.calm ? 1 : k); this.mx += (this.tx - this.mx) * k * 0.6; this.my += (this.ty - this.my) * k * 0.6; this.spin += (this.spinWant - this.spin) * k * 1.4;
    for (const f of this.ticks) f(this.calm ? 0 : T, dt, this.p); this.place(T); this.renderer.render(this.scene, this.camera);
    // step the resolution down if this device can't keep up
    this.n = (this.n || 0) + 1; this.acc = (this.acc || 0) + (now - (this.prev || now)); this.prev = now;
    if (this.n % 50 === 0) { const ms = this.acc / 50; this.acc = 0; if (ms > 27 && ms < 400 && this.dpr > 0.85) { this.dpr = Math.max(0.8, this.dpr * 0.8); this.renderer.setPixelRatio(this.dpr); this.renderer.setSize(this.w, this.h, false); } }
    this.wake();
  }
}
const polar = (s) => { const dx = s.pos[0] - s.tgt[0], dy = s.pos[1] - s.tgt[1]; return [Math.hypot(dx, dy), Math.atan2(dy, dx), s.pos[2] - s.tgt[2]]; };

function skyDome([top, mid, hor, low]) {
  const c = (h) => new THREE.Color(h);
  const m = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { a: { value: c(top) }, b: { value: c(mid) }, d: { value: c(hor) }, e: { value: c(low) } },
    vertexShader: 'varying vec3 v; void main(){ v=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec3 v; uniform vec3 a,b,d,e; float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
      void main(){ float y=normalize(v).y; vec3 c=y>0.?mix(d,mix(b,a,smoothstep(.12,.62,y)),smoothstep(-.02,.24,y)):mix(d,e,smoothstep(0.02,-.22,y)); c+=(h(gl_FragCoord.xy)-.5)/200.; gl_FragColor=vec4(c,1.); 
      #include <colorspace_fragment>
      }` });
  const o = new THREE.Mesh(new THREE.SphereGeometry(600, 32, 24), m); o.renderOrder = -10; return o;
}

const tl = new THREE.TextureLoader(), gl = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
export const loadGLB = (n) => gl.loadAsync(`${DIR}${n}.glb`).then((g) => g.scene);
export const loadJSON = (n) => fetch(`${DIR}${n}.json`).then((r) => r.json());
export async function loadTex(stage, n) {
  const t = await tl.loadAsync(`${DIR}${n}${stage.small ? '-s' : ''}.webp`); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = stage.small ? 2 : 8; return t;
}
/** soft boxes for live gold and glass: warm key, cool fill, dark gaps between them */
export function studioEnv(stage, { base = '#0b1538', key = '#fff0d2', fill = '#7fa6ff', floor = '#1a1420' } = {}) {
  const e = new THREE.Scene(), add = (c, k, w, h, x, y, z) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); e.add(m); };
  e.add(new THREE.Mesh(new THREE.SphereGeometry(50, 32, 16), new THREE.MeshBasicMaterial({ color: base, side: THREE.BackSide })));
  add(key, 7, 9, 26, 26, 8, 22); add(key, 5, 5, 30, -14, 6, 30); add(key, 2.6, 34, 5, 4, 26, 12); add('#ffb764', 3, 26, 5, 10, -10, 30); add(fill, 3.2, 12, 26, -34, 8, 2); add(fill, 1.6, 30, 10, 0, 10, -36); add(floor, 1, 80, 80, 0, -30, 0);
  const g = new THREE.PMREMGenerator(stage.renderer), t = g.fromScene(e, 0.02).texture; g.dispose(); return t;
}
/** the light in the vertex colours is stored as display values */
export function fineMat(opt = {}) {
  const m = new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false, ...opt });
  m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', 'diffuseColor.rgb *= pow(vColor.rgb, vec3(2.2));'); }; return m;
}
export const bigMat = (map, opt = {}) => new THREE.MeshBasicMaterial({ map, toneMapped: false, ...opt });
/** a GLB whose <x>_big meshes use <x>_big.webp and whose other meshes use vertex colours */
export async function loadBaked(stage, name) {
  const g = await loadGLB(name), jobs = [], fine = fineMat(), parts = {};
  g.traverse((o) => { if (!o.isMesh) return; const n = o.name; parts[n] = o; if (n.endsWith('_big')) jobs.push(loadTex(stage, n).then((t) => { o.material = bigMat(t); })); else o.material = fine; });
  await Promise.all(jobs); return { group: g, parts, fine };
}
/** soft light halos, one draw call */
export function halos(list, { color = '#ffb35c', size = 1.6, opacity = 0.75 } = {}) {
  const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.12, 'rgba(255,255,255,.55)'); g.addColorStop(0.4, 'rgba(255,255,255,.12)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64);
  const geo = new THREE.BufferGeometry().setFromPoints(list.map((p) => B(...p)));
  return new THREE.Points(geo, new THREE.PointsMaterial({ map: new THREE.CanvasTexture(c), color, size, sizeAttenuation: true, transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false }));
}
/** falling snow in a box (Blender coordinates) */
export function snowfall(stage, [x0, x1, y0, y1, z0, z1], n = 700, { size = 0.16, speed = 0.8, opacity = 0.9 } = {}) {
  const a = new Float32Array(n * 3), s = new Float32Array(n); for (let i = 0; i < n; i++) { a[i * 3] = Math.random(); a[i * 3 + 1] = Math.random(); a[i * 3 + 2] = Math.random(); s[i] = Math.random(); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(a, 3)); g.setAttribute('s', new THREE.BufferAttribute(s, 1));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: 0 }, w: { value: 0 }, k: { value: size }, h: { value: 600 }, o: { value: opacity }, lo: { value: new THREE.Vector3(x0, z0, -y1) }, sz: { value: new THREE.Vector3(x1 - x0, z1 - z0, y1 - y0) } },
    vertexShader: `attribute float s; uniform float t,k,h,w; uniform vec3 lo,sz; varying float a; void main(){ vec3 q=position; float v=t*${speed.toFixed(3)}*(.6+.8*s)/sz.y; q.y=fract(q.y-v); a=smoothstep(0.,.08,q.y)*smoothstep(1.,.85,q.y); vec3 p=lo+q*sz; p.x+=sin(t*.6+s*40.)*.35+w*q.y; p.z+=cos(t*.5+s*70.)*.35; vec4 e=modelViewMatrix*vec4(p,1.); gl_Position=projectionMatrix*e; gl_PointSize=min(26.,k*(.5+s)*h/-e.z); }`,
    fragmentShader: 'uniform float o; varying float a; void main(){ float d=length(gl_PointCoord-.5); gl_FragColor=vec4(1.,1.,1.,smoothstep(.5,.1,d)*o*a); }' });
  const p = new THREE.Points(g, m); p.frustumCulled = false; stage.ticks.push((T) => { m.uniforms.t.value = T; m.uniforms.h.value = (stage.h * stage.dpr) / (2 * Math.tan((stage.camera.fov * Math.PI) / 360)); }); p.uniforms = m.uniforms; return p;
}
/** dark mirror floor: a flipped copy under a tinted sheet of glass */
export function mirror(group, { color = '#081230', radius = 60, strength = 0.24, z = 0 } = {}) {
  const c = group.clone(true); c.scale.y *= -1; c.position.y = 2 * z; const f = new THREE.Mesh(new THREE.CircleGeometry(radius * 6, 64), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { c: { value: new THREE.Color(color) }, r: { value: radius }, s: { value: strength } },
    vertexShader: 'varying vec2 p; void main(){ p=position.xy; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec2 p; uniform vec3 c; uniform float r,s; void main(){ float d=length(p)/r; gl_FragColor=vec4(c, (1.-s*smoothstep(1.,.25,d))*smoothstep(6.,2.2,d)); 
    #include <colorspace_fragment>
    }` }));
  f.rotation.x = -Math.PI / 2; f.position.y = z; f.renderOrder = 2; const g = new THREE.Group(); g.add(c, f); return g;
}
