import { wa } from '../site/content.mjs';
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], and = (a) => (a.length < 2 ? a.join('') : `${a.slice(0, -1).join(', ')} and ${a.at(-1)}`);

/* menu */
const menu = $('#menu'), mb = $('.menu-btn'), open = (o) => { menu.hidden = !o; mb.setAttribute('aria-expanded', o); mb.textContent = o ? 'Close' : 'Menu'; document.body.style.overflow = o ? 'hidden' : ''; };
mb.onclick = () => open(menu.hidden); addEventListener('keydown', (e) => { if (e.key === 'Escape' && !menu.hidden) { open(false); mb.focus(); } }); addEventListener('pageshow', () => open(false));

/* 3D film: the still image shows at once, the live scene fades in when it is ready */
const film = $('[data-film]');
if (film) {
  const beats = $$('.beat', film), stage = $('.stage', film); let live;
  const where = () => { const m = innerHeight / 2, c = beats.map((b) => { const r = b.getBoundingClientRect(); return r.top + r.height / 2; }); let p = 0; for (let i = 0; i < c.length - 1; i++) if (m >= c[i]) p = i + Math.min(1, (m - c[i]) / (c[i + 1] - c[i])); return p; };
  // stay on each view while its words are on screen, travel in between
  const hold = (p) => { const i = Math.floor(p), t = Math.min(1, Math.max(0, (p - i - 0.16) / 0.68)); return i + t; };
  const upd = () => { document.body.classList.toggle('past', film.getBoundingClientRect().bottom < 90); const p = where(); film.dataset.side = beats[Math.round(p)].classList[1] || 'left'; if (live) live.want = hold(p); };
  addEventListener('scroll', upd, { passive: true }); addEventListener('resize', upd); upd();
  const ok = (() => { try { return !!document.createElement('canvas').getContext('webgl2'); } catch { return false; } })();
  const scenes = { home: () => import('./3d/home.js'), study: () => import('./3d/study.js'), travel: () => import('./3d/travel.js'), property: () => import('./3d/property.js') };
  const go = () => scenes[film.dataset.film]().then((m) => m.default(stage)).then((s) => { live = s; upd(); s.start(); requestAnimationFrame(() => requestAnimationFrame(() => film.classList.add('live'))); window.__live = s; const b = $('[data-shake]'); if (b && s.shake) b.onclick = () => s.shake(); }).catch((e) => console.warn('3D scene not available, showing the still image.', e));
  if (ok && !navigator.connection?.saveData) (document.readyState === 'complete' ? go() : addEventListener('load', go, { once: true })); else $('[data-shake]')?.remove();
}

/* course finder */
const find = $('[data-find]');
if (find) find.oninput = () => { const q = find.value.trim().toLowerCase(); let any = false; $$('[data-field]').forEach((f) => { const title = $('h2', f).textContent.toLowerCase().includes(q); let n = 0; $$('li', f).forEach((l) => { const h = q && l.textContent.toLowerCase().includes(q); n += h ? 1 : 0; l.className = q && !title ? (h ? 'hit' : 'miss') : h ? 'hit' : ''; }); f.hidden = !!q && !n && !title; any ||= !f.hidden; }); $('.none').hidden = any; };

/* message builders: each one only prepares a WhatsApp message, nothing is stored or sent by the page */
const link = (root, text, out) => { $('[data-go]', root).href = wa(text); if (out) out.textContent = text; };
$$('[data-pick]').forEach((r) => { const f = () => link(r, r.dataset.pick.replace('{x}', $(':checked', r).value), $('output', r)); r.onchange = f; f(); });
$$('[data-ask]').forEach((r) => { const f = () => { const t = $('textarea', r).value.trim(); link(r, $(':checked', r).value + (t ? ` ${t}` : ''), $('output', r)); }; r.oninput = f; r.onsubmit = (e) => e.preventDefault(); f(); });
$$('[data-say]').forEach((r) => { const f = () => { const [a, b, c] = $$('select', r).map((s) => s.value); link(r, `Hello Zeko Real Estate, I want to ${a} ${b} in ${c}. How can you help?`); }; r.onchange = f; f(); });
$$('[data-trip]').forEach((r) => {
  const n = { people: [1, 30], days: [1, 21] };
  const f = () => { const v = (k) => $$(`[name=${k}]:checked`, r).map((x) => x.value), p = +$('[name=people]', r).value, d = +$('[name=days]', r).value, w = v('want'), a = v('need'); link(r, `Hello Zeko Tours and Travels, I am planning a winter trip to Georgia in ${$('select', r).value}, for ${p} ${p === 1 ? 'person' : 'people'} and ${d} ${d === 1 ? 'day' : 'days'}.${w.length ? ` We would like ${and(w)}.` : ''}${a.length ? ` Please arrange ${and(a)}.` : ''}`.replace('We would', p === 1 ? 'I would' : 'We would'), $('[data-msg]', r)); };
  $$('[data-d]', r).forEach((b) => { b.onclick = (e) => { e.preventDefault(); const o = $('output', b.parentNode), [lo, hi] = n[o.name || o.getAttribute('name')]; o.value = Math.min(hi, Math.max(lo, +o.value + +b.dataset.d)); f(); }; }); r.onchange = f; f();
});

/* tabs */
$$('[data-tabs]').forEach((r) => { const t = $$('[role=tab]', r), show = (i, focus) => t.forEach((b, j) => { const on = i === j; b.setAttribute('aria-selected', on); b.tabIndex = on ? 0 : -1; $('#' + b.getAttribute('aria-controls')).hidden = !on; if (on && focus) b.focus(); }); t.forEach((b, i) => { b.onclick = () => show(i); b.onkeydown = (e) => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) show((i + d + t.length) % t.length, true); }; }); });
