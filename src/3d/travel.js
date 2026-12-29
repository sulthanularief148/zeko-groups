// The snow globe. Drag it to turn it; a quick drag or the button shakes the snow.
import { THREE, Stage, B, loadBaked, loadJSON, halos, snowfall, studioEnv } from './stage.js';
const wide = [
  { pos: [-9, -41, 7], tgt: [0, 0, 2.7], lens: 36, sx: 0.19 },
  { pos: [-11, -13, 5.4], tgt: [-0.6, 0, 3.2], lens: 27, sx: 0.14 },
  { pos: [9, -13, 4.6], tgt: [1.4, 0, 2.4], lens: 30, sx: -0.13 },
  { pos: [4, -46, 16], tgt: [0, 0, 2.4], lens: 36, sx: 0.19 },
];
const tall = [
  { pos: [-8, -56, 9], tgt: [0, 0, 2], lens: 33, sy: 0.13 },
  { pos: [-10, -19, 6], tgt: [-0.8, 0, 3.4], lens: 28, sy: 0.14 },
  { pos: [8, -18, 5], tgt: [1.6, 0, 2.6], lens: 28, sy: 0.14 },
  { pos: [4, -62, 18], tgt: [0, 0, 1], lens: 32, sy: 0.08 },
];
export default async function travel(el) {
  const s = new Stage(el, { shots: wide, tall, sky: ['#1d5fae', '#7dbbee', '#ffe6cc', '#dcebfa'] }), [w, info] = await Promise.all([loadBaked(s, 'globe'), loadJSON('globe')]);
  const env = studioEnv(s, { base: '#7fb2e0', fill: '#ffffff', floor: '#e8f1fb' }), R = 7.4, C = 4.6;
  // the globe turns; the forest around it stays
  const turn = new THREE.Group(); [w.parts.globe_big, w.parts.globe_fine, w.parts.gcab0, w.parts.gcab1].forEach((o) => o && turn.add(o)); s.scene.add(w.group, turn);
  const glass = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { e: { value: env } }, vertexShader: 'varying vec3 n,v,o; void main(){ n=normalize((modelMatrix*vec4(normal,0.)).xyz); vec4 w=modelMatrix*vec4(position,1.); o=position; v=normalize(cameraPosition-w.xyz); gl_Position=projectionMatrix*viewMatrix*w; }',
    fragmentShader: `varying vec3 n,v,o; void main(){ float f=1.-abs(dot(normalize(n),normalize(v))); vec3 r=reflect(-normalize(v),normalize(n)); float rim=pow(f,3.2);
      float box=smoothstep(.02,.0,abs(r.x-.42)-.11)*smoothstep(.02,.0,abs(r.y-.5)-.24)*step(0.,r.z)*(1.-.8*smoothstep(.01,.0,abs(r.x-.42)-.004))*(1.-.8*smoothstep(.01,.0,abs(r.y-.5)-.006)); float arc=smoothstep(.12,.0,abs(r.x+.72))*smoothstep(-.1,.5,r.y)*.35; float a=.03+rim*.62+box*.5+arc*step(0.,r.z)*.5; gl_FragColor=vec4(mix(vec3(.80,.91,1.),vec3(1.),box+arc),clamp(a,0.,.92)); 
      #include <colorspace_fragment>
      }` });
  const ball = new THREE.Mesh(new THREE.SphereGeometry(R, 72, 48, 0, Math.PI * 2, 0, Math.PI / 2 + 0.66), glass); ball.position.y = C; ball.renderOrder = 6; s.scene.add(ball);
  // snow inside the glass: every flake swirls on its own path, "stir" lifts it off the ground
  const n = s.small ? 700 : 1500, a = new Float32Array(n * 4); for (let i = 0; i < n * 4; i++) a[i] = Math.random(); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('a', new THREE.BufferAttribute(a, 4));
  const fm = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: 0 }, k: { value: 0.25 }, h: { value: 600 }, sw: { value: 0 } },
    vertexShader: `attribute vec4 a; uniform float t,k,h,sw; varying float o; void main(){ float y=fract(a.y-t*(.05+.05*a.w)*(1.-.4*k)); float an=a.x*6.283+sw*(.5+a.w)+t*.07; float py=mix(.25,11.4,y); float cy=py-4.6; float rm=sqrt(max(0.,50.-cy*cy))*.97; float r=rm*sqrt(a.z); vec3 p=vec3(cos(an)*r+sin(t*.8+a.w*40.)*.15,py,sin(an)*r); o=step(a.w*.98,k*.85+.15)*smoothstep(0.,.05,y); vec4 e=modelViewMatrix*vec4(p,1.); gl_Position=projectionMatrix*e; gl_PointSize=min(22.,(.07+.09*a.w)*h/-e.z); }`,
    fragmentShader: 'varying float o; void main(){ float d=length(gl_PointCoord-.5); gl_FragColor=vec4(1.,1.,1.,smoothstep(.5,.15,d)*o*.95); }' });
  const flakes = new THREE.Points(g, fm); flakes.frustumCulled = false; flakes.renderOrder = 5; s.scene.add(flakes);
  const A = new THREE.Vector3(...info.cable[0]), Z = new THREE.Vector3(...info.cable[1]), cabs = [w.parts.gcab0, w.parts.gcab1]; let stir = 1, last = 0;
  s.shake = () => { stir = 1.6; };
  const inner = halos(info.lamps, { size: 0.9, opacity: 0.6 }); turn.add(inner);
  s.ticks.push((T, dt) => {
    const v = Math.abs(s.spin - last) / Math.max(dt, 0.001); last = s.spin; if (v > 1.6) stir = Math.min(1.6, stir + dt * 4); stir = Math.max(0.28, stir - dt * 0.13); const u = fm.uniforms; u.t.value = T; u.k.value = Math.min(1, stir); u.sw.value += dt * stir * 0.9; u.h.value = (s.h * s.dpr) / (2 * Math.tan((s.camera.fov * Math.PI) / 360));
    const j = Math.max(0, stir - 1.1) * 0.06; turn.rotation.z = ball.rotation.z = Math.sin(T * 26) * j; turn.position.x = ball.position.x = Math.sin(T * 31) * j * 2;
    cabs.forEach((c, i) => { let t = (i * 0.5 + T * 0.02) % 1; const p = A.clone().lerp(Z, t); p.z -= 0.55 * Math.sin(Math.PI * t); c.position.copy(B(p.x, p.y, p.z)); c.scale.setScalar(c.userData.k || 1); c.visible = t > 0.05 && t < 0.95; });
  });
  s.scene.add(snowfall(s, [-26, 26, -30, 22, -4.4, 20], s.small ? 350 : 800, { size: 0.13, speed: 0.9, opacity: 0.85 })); s.drag(); return s;
}
