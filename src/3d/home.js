// The gold Z: each stroke carries one of the three businesses.
import { THREE, Stage, B, loadBaked, loadGLB, studioEnv, loadJSON, halos, snowfall, mirror } from './stage.js';
const wide = [
  { pos: [-8, -80, 21], tgt: [0, 0, 14.4], lens: 40, sx: 0.2 },
  { pos: [-19, -27, 34], tgt: [-6.5, 0, 27.4], lens: 34, sx: 0.23 },
  { pos: [-17, -25, 15], tgt: [-5.6, 0, 12.4], lens: 36, sx: 0.16 },
  { pos: [-1, -23, 7.5], tgt: [5.4, 0, 7.6], lens: 32, sx: 0.14 },
  { pos: [22, -88, 17], tgt: [0, 0, 14.6], lens: 43, sx: 0.2 },
];
const tall = [
  { pos: [-13, -112, 24], tgt: [0, 0, 12.6], lens: 34, sy: 0.1 },
  { pos: [-9, -27, 33], tgt: [-4.4, 0, 27.4], lens: 34, sy: 0.16 },
  { pos: [-17, -27, 15], tgt: [-6.2, 0, 12], lens: 34, sy: 0.16 },
  { pos: [-1, -27, 8], tgt: [7, 0, 9], lens: 32, sy: 0.16 },
  { pos: [24, -110, 18], tgt: [0, 0, 13.4], lens: 34, sy: 0.1 },
];
export default async function home(el) {
  const s = new Stage(el, { shots: wide, tall, sky: ['#040a22', '#0c1c4e', '#5a62a0', '#060d28'] });
  const [w, gold, fall, env, info] = await Promise.all([loadBaked(s, 'z'), loadGLB('z_gold'), loadGLB('z_fall'), studioEnv(s), loadJSON('z')]);
  const gm = new THREE.MeshStandardMaterial({ color: '#ec9f2b', metalness: 1, roughness: 0.22, envMap: env, envMapIntensity: 0.62 }); 
  // reflections shift across the flat faces, as they would from soft boxes a few metres away
  gm.onBeforeCompile = (q) => { q.vertexShader = q.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=(modelMatrix*vec4(position,1.)).xyz;'); q.fragmentShader = q.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <envmap_physical_pars_fragment>', THREE.ShaderChunk.envmap_physical_pars_fragment.replace('reflectVec = transformDirectionByInverseViewMatrix( reflectVec, viewMatrix );', 'reflectVec = normalize( transformDirectionByInverseViewMatrix( reflectVec, viewMatrix ) + vec3( vW.x * .04, ( vW.y - 9. ) * .018, 0. ) );')); };
  gold.traverse((o) => o.isMesh && (o.material = gm));
  const world = new THREE.Group(); world.add(w.group, gold); s.scene.add(world); s.scene.add(mirror(s.small ? gold : world, { radius: 34 }));
  // waterfall
  const fm = new THREE.ShaderMaterial({ transparent: true, side: THREE.DoubleSide, depthWrite: false, uniforms: { t: { value: 0 } }, vertexShader: 'varying vec3 p; void main(){ p=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec3 p; uniform float t; float h(vec2 q){return fract(sin(dot(q,vec2(127.1,311.7)))*43758.5453);} float n(vec2 q){vec2 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
      void main(){ float d=clamp((26.6-p.y)/6.,0.,1.); float a=n(vec2(p.x*7.,p.y*.7+t*3.2))*.6+n(vec2(p.x*17.,p.y*1.6+t*4.6))*.4; a=smoothstep(.3+d*.18,.72,a)*(1.-smoothstep(.55,1.,d)); gl_FragColor=vec4(mix(vec3(.55,.78,.95),vec3(1.),a),a*.85+.12*(1.-d)); }` });
  fall.traverse((o) => { if (o.isMesh) { o.material = fm; o.renderOrder = 3; } }); s.scene.add(fall);
  // gondolas travel along the cable
  const A = new THREE.Vector3(...info.cable[0]), Z = new THREE.Vector3(...info.cable[1]), cabs = [0, 1, 2, 3].map((i) => w.parts[`cab${i}`]);
  s.ticks.push((T) => { fm.uniforms.t.value = T; cabs.forEach((c, i) => { const t = (0.12 + i * 0.25 + T * 0.012) % 1, v = A.clone().lerp(Z, t); v.z -= Math.sin(Math.PI * t); c.position.copy(B(v.x, v.y, v.z)); c.rotation.z = Math.sin(T * 0.9 + i * 2) * 0.03; c.scale.setScalar(Math.min(1, t * 14, (1 - t) * 14)); }); });
  if (info.lamps) s.scene.add(halos(info.lamps, { size: 2.1 }));
  s.scene.add(snowfall(s, [-18, 6, -7, 5, 4, 25], s.small ? 260 : 600, { size: 0.09, speed: 0.7, opacity: 0.8 }));
  return s;
}
