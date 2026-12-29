// Tbilisi and a university standing up out of an open book.
import { THREE, Stage, B, loadBaked, loadJSON, halos } from './stage.js';
const wide = [
  { pos: [-20, -40, 20], tgt: [0, 0, 1.6], lens: 36, sx: 0.21 },
  { pos: [15, -18, 9.5], tgt: [4.6, 0.6, 4.4], lens: 31, sx: -0.2 },
  { pos: [-14, -17, 10], tgt: [-3.6, 0.6, 3.2], lens: 31, sx: 0.23 },
  { pos: [4, -40, 34], tgt: [0, 0, 1], lens: 37, sx: 0.22 },
];
const tall = [
  { pos: [-10, -56, 27], tgt: [0, 0, 1.6], lens: 32, sy: 0.19 },
  { pos: [14, -22, 11], tgt: [6.2, 0.6, 4.6], lens: 30, sy: 0.17 },
  { pos: [-13, -20, 12], tgt: [-5.6, 0.6, 3.4], lens: 30, sy: 0.17 },
  { pos: [4, -44, 40], tgt: [0, 0, 1], lens: 30, sy: 0.16 },
];
export default async function study(el) {
  const s = new Stage(el, { shots: wide, tall }), [w, info] = await Promise.all([loadBaked(s, 'book'), loadJSON('book')]); s.scene.add(w.group);
  const desk = w.parts.desk_big; desk.material.dispose(); desk.material = deskMat(desk.material.map); desk.renderOrder = -1;
  const cap = w.parts.cap, plane = w.parts.pplane, y0 = cap.position.y, rot = cap.rotation.clone(), extra = [0, 1, 2].map(() => { const q = plane.clone(); s.scene.add(q); return q; }), all = [plane, ...extra];
  s.ticks.push((T, dt, p) => {
    cap.position.y = y0 + Math.sin(T * 0.9) * 0.35; cap.rotation.set(rot.x + Math.sin(T * 0.7) * 0.05, rot.y + T * 0.14, rot.z + Math.cos(T * 0.6) * 0.05);
    all.forEach((q, i) => { const a = T * (0.16 + i * 0.02) + i * 1.7 + 0.6, r = 12 + i * 1.8, z = 9.5 + Math.sin(T * 0.4 + i * 2) * 1.6 + i * 0.7; q.position.copy(B(Math.cos(a) * r, Math.sin(a) * r * 0.5 + 5, z)); q.rotation.set(0, a + Math.PI / 2, 0); q.rotateX(-0.35); q.rotateZ(Math.sin(T * 0.4 + i * 2 + 1.5) * 0.18); });
  });
  s.scene.add(halos(info.lamps, { size: 1.5, opacity: 0.5 })); return s;
}
// the desk keeps only its soft shadow, so the page colour shows through
function deskMat(map) {
  return new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { m: { value: map } }, vertexShader: 'varying vec2 u; varying vec3 w; void main(){ u=uv; w=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `uniform sampler2D m; varying vec2 u; varying vec3 w; void main(){ vec3 c=texture2D(m,u).rgb; float l=dot(c,vec3(.3,.5,.2)); float a=clamp(1.-l/.72,0.,.8)*smoothstep(1.,.6,length(vec2(w.x/33.,w.z/25.))); gl_FragColor=vec4(.10,.16,.34,a*.9); }` });
}
