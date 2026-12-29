# Zeko Groups website

A concept website for Zeko Groups in Tbilisi: Zeko Consultancy (study), Zeko Tours and Travels, and Zeko Real Estate. It has 22 pages, plus a "page not found" page. The 3D scenes were modelled and lit in Blender.

## Run it

```
npm install
npm start        # builds, then serves http://localhost:5200
```

`npm run build` writes the finished site to `dist/`. The build stops if any link or picture is missing.

## Where things are

| Folder | What is in it |
|---|---|
| `site/content.mjs` | All the words, phone numbers, courses, universities and places. Edit this first. |
| `site/build-pages.mjs` | Turns the content into pages |
| `src/` | Styles, menus, WhatsApp message builders and the 3D scenes (`src/3d`) |
| `public/3d` | Finished 3D models with baked light |
| `public/img` | Pictures rendered in Blender |
| `blender/` | Python scripts that build, light and render every model (Blender 5.3 as a Python module) |
| `tools/` | Packs models and pictures for the web, and takes the opening pictures |
| `test/pages.mjs` | Takes screenshots and reports errors and sideways scrolling |

## Hosting

Vercel builds every push to `main`. Settings are in `vercel.json`. To use another address in the share previews, set `SITE_URL`.

## Before a real launch

- Zeko should confirm all contact details, courses and universities. They come from Zeko's own posters.
- Replace the redrawn marks with Zeko's original logos.
- The site asks search engines not to list it. Remove `noindex` in `vercel.json` and `site/build-pages.mjs` when it goes live.
