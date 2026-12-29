// npm run build -> dist/ : bundles the code, writes the pages, copies the 3D files, fonts and images
import * as esbuild from 'esbuild'; import fs from 'node:fs'; import path from 'node:path'; import { buildPages } from './site/build-pages.mjs';
const OUT = 'dist', SITE = process.env.SITE_URL || (process.env.VERCEL_PROJECT_PRODUCTION_URL ? `https://${process.env.VERCEL_PROJECT_PRODUCTION_URL}` : 'http://localhost:5200');
fs.rmSync(OUT, { recursive: true, force: true }); fs.cpSync('public', OUT, { recursive: true });
const r = await esbuild.build({ entryPoints: { main: 'src/main.js', style: 'src/style.css' }, outdir: `${OUT}/assets`, bundle: true, splitting: true, format: 'esm', minify: true, target: ['es2022', 'safari16.4'], entryNames: '[name]-[hash]', chunkNames: 'c-[hash]', metafile: true, external: ['/fonts/*'], logLevel: 'warning' });
const a = Object.keys(r.metafile.outputs).map((f) => f.replace(/^dist/, '')), A = { js: a.find((f) => /main-.*js$/.test(f)), css: a.find((f) => /style-.*css$/.test(f)) };
const urls = buildPages(OUT, A, SITE);
// every internal link must point at a page or an anchor that exists
const bad = []; for (const u of urls) { const h = fs.readFileSync(path.join(OUT, `${u === '/' ? 'index' : u.slice(1)}.html`), 'utf8'); for (const m of h.matchAll(/href="(\/[^"]*|#[^"]*)"/g)) { const l = m[1]; if (l[0] === '#' ? l !== '#' && !h.includes(`id="${l.slice(1)}"`) : !urls.includes(l) && !fs.existsSync(path.join(OUT, l))) bad.push(`${u} -> ${l}`); } for (const m of h.matchAll(/(?:src|srcset)="(\/img\/[^" ]+)/g)) if (!fs.existsSync(path.join(OUT, m[1]))) bad.push(`${u} -> ${m[1]}`); }
if (bad.length) { console.error('Broken links:\n' + [...new Set(bad)].join('\n')); if (process.env.STRICT !== '0') process.exit(1); }
console.log(`${urls.length} pages for ${SITE}`);
