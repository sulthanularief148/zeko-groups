// Cycles stills -> webp in two sizes: node tools/img.mjs <pngDir>
import sharp from 'sharp'; import fs from 'node:fs';
for (const f of fs.readdirSync(process.argv[2])) { if (!f.endsWith('.png')) continue; const b = f.slice(0, -4), i = `${process.argv[2]}/${f}`; await sharp(i).webp({ quality: 82, effort: 5 }).toFile(`public/img/${b}.webp`); await sharp(i).resize(720).webp({ quality: 78, effort: 5 }).toFile(`public/img/${b}-s.webp`); await sharp(i).resize(1200, 630, { fit: 'cover' }).jpeg({ quality: 82 }).toFile(`public/img/og-${b}.jpg`); }
