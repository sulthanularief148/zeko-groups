// An apartment building that opens floor by floor as you scroll.
import { THREE, Stage, loadBaked, loadJSON, halos, clamp, smooth } from './stage.js';
const FH = 2.9;
// open = how far each floor above the one you look at has lifted
const wide = [
  { pos: [19, -44, 15], tgt: [0, 0, 6.6], lens: 34, sx: 0.19 },
  { pos: [12, -19, 9.6], tgt: [0, 0, 1.6], lens: 28, sx: 0.225 },
  { pos: [11, -19, 12.8], tgt: [0, 0, 4.4], lens: 28, sx: 0.225 },
  { pos: [12, -19, 15.7], tgt: [0, 0, 7.3], lens: 28, sx: 0.225 },
  { pos: [11, -19, 18.6], tgt: [0, 0, 10.2], lens: 28, sx: 0.225 },
  { pos: [14, -22, 23.5], tgt: [0, 0, 12.4], lens: 30, sx: 0.21 },
  { pos: [-24, -50, 22], tgt: [0, 0, 7.4], lens: 34, sx: 0.19 },
];
const tall = wide.map((s, i) => ({ pos: [s.pos[0] * 1.25, s.pos[1] * (i % 6 ? 1.4 : 1.3), s.pos[2] + (i % 6 ? 3.5 : 3)], tgt: s.tgt, lens: 30, sy: i % 6 ? 0.17 : 0.12 }));
export default async function property(el) {
  const s = new Stage(el, { shots: wide, tall, sky: ['#040918', '#14234f', '#6d6f96', '#070d20'] }), [w, info] = await Promise.all([loadBaked(s, 'rooms'), loadJSON('rooms')]); s.scene.add(w.group); s.scene.add(halos(info.lamps, { size: 2.4 }));
  const floors = [0, 1, 2, 3, 4].map((i) => ['_big', '_fine'].map((t) => w.parts[`fl${i}${t}`]).filter(Boolean)), base = floors.map((f) => f.map((o) => o.position.y)), lift = [0, 0, 0, 0, 0];
  s.ticks.push((T, dt, p) => { let y = 0; floors.forEach((f, i) => { const open = i ? smooth(clamp(1 - Math.abs(p - i) * 1.15)) * 7.5 + smooth(clamp(p - 5)) * 1.6 : 0; y += open; f.forEach((o, k) => (o.position.y = base[i][k] + i * FH + y)); const gone = y > 6.5 && p < 5; f.forEach((o) => (o.visible = !gone || y < 7.4)); }); });
  s.drag(); return s;
}
