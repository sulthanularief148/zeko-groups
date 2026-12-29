// Photographs the live 3D scenes so a still can show while they load: serve dist on :5200 first, then node tools/posters.mjs [scene]
import { createRequire } from 'module'; import sharp from 'sharp'; const { chromium } = createRequire(process.env.PW || '/opt/node22/lib/node_modules/')('playwright');
const P = { home: '/', study: '/consultancy', travel: '/travel', property: '/property' }, only = process.argv[2]; const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
for (const [n, u] of Object.entries(P)) if (!only || n === only) for (const [t, w, h] of [['', 1680, 1000], ['-tall', 780, 1500]]) {
  const g = await b.newPage({ viewport: { width: w, height: h }, reducedMotion: 'reduce' }); await g.goto('http://localhost:5200' + u); await g.waitForSelector('.film.live', { timeout: 120000 }); await g.addStyleTag({ content: '.words,.bar,.scrim,.poster,.skip{visibility:hidden!important}.stage canvas{transition:none!important;opacity:1!important}' }); await g.waitForTimeout(1500);
  const s = await g.screenshot(); await sharp(s).webp({ quality: 84 }).toFile(`public/img/poster-${n}${t}.webp`); if (!t) await sharp(s).resize(1200, 630, { fit: 'cover', position: 'right' }).jpeg({ quality: 84 }).toFile(`public/img/og-${n}.jpg`); await g.close(); console.log(n + t);
}
await b.close();
