// raw Blender exports -> small files for the web: node tools/pack.mjs <rawDir> <outDir>
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { weld, quantize, meshopt, prune, dedup } from '@gltf-transform/functions';
import { MeshoptEncoder } from 'meshoptimizer';
import sharp from 'sharp';
import fs from 'node:fs';
const [raw, out] = process.argv.slice(2); await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
for (const f of fs.readdirSync(raw)) {
  if (f.endsWith('.glb')) {
    const d = await io.read(`${raw}/${f}`);
    // vertex colours: 8 bit is plenty because they already hold display values
    for (const m of d.getRoot().listMeshes()) for (const p of m.listPrimitives()) {
      const c = p.getAttribute('COLOR_0'); if (!c) continue;
      const n = c.getCount(), s = c.getElementSize(), a = new Uint8Array(n * 4), e = []; for (let i = 0; i < n; i++) { c.getElement(i, e); for (let k = 0; k < 3; k++) a[i * 4 + k] = Math.round(Math.min(1, Math.max(0, e[k])) * 85) * 3; a[i * 4 + 3] = 255; }
      p.setAttribute('COLOR_0', d.createAccessor().setType('VEC4').setNormalized(true).setArray(a));
    }
    await d.transform(prune({ keepAttributes: true }), dedup(), weld(), meshopt({ encoder: MeshoptEncoder, level: 'high', quantizePosition: 14, quantizeTexcoord: 14 }));
    await io.write(`${out}/${f}`, d); console.log(f, fs.statSync(`${raw}/${f}`).size >> 10, '->', fs.statSync(`${out}/${f}`).size >> 10, 'KB');
  } else if (f.endsWith('_big.png')) {
    const { width } = await sharp(`${raw}/${f}`).metadata(), b = f.replace('.png', '');
    await sharp(`${raw}/${f}`).webp({ quality: 84, effort: 5 }).toFile(`${out}/${b}.webp`); await sharp(`${raw}/${f}`).resize(Math.min(width >> 1, 1536)).webp({ quality: 80, effort: 5 }).toFile(`${out}/${b}-s.webp`);
    console.log(b, fs.statSync(`${out}/${b}.webp`).size >> 10, fs.statSync(`${out}/${b}-s.webp`).size >> 10, 'KB');
  } else if (/\.(hdr|json)$/.test(f)) fs.copyFileSync(`${raw}/${f}`, `${out}/${f}`);
}
