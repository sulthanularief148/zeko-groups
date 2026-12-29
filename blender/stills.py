"""Cycles stills for the inner pages: python stills.py <set> [only,these]"""
import sys, os
from kit import *
OUT = os.environ.get('OUT', '/root/site/stills'); os.makedirs(OUT, exist_ok=True); D = os.environ.get('DRAFT'); RES = (480, 300) if D else (1280, 800); SPP = 14 if D else 36
which = sys.argv[1]; only = sys.argv[2].split(',') if len(sys.argv) > 2 else None
def go(n, loc, tgt, lens=50, f=None, focus=None, res=None):
    if only and n not in only: return
    cam(loc, tgt, lens, f, focus); shoot(f'{OUT}/{n}.png', res or RES, SPP)
if which == 'z':
    import zworld as z; zo, wo, co, ab, fo = z.build(); z.floor(); z.light(); scene(SPP, RES, exposure=.25)
    go('tbilisi', (-14, -19, 31.5), (-6.5, 0, 27.6), 38, 5, (-7, -2, 27.5)); go('bridge', (-5.5, -11, 29.2), (1.2, -1.5, 27.4), 34, 4, (.6, -2.4, 27.5)); go('sameba', (7.5, -10.5, 30.5), (12.4, 1, 28.9), 42, 5)
    c = co[1].location; go('gondola', (c.x - 5.2, c.y - 6.0, c.z + .4), (c.x + 1.2, c.y + 1.5, c.z - .7), 40, 2.0, c); 
    p = lambda x, y: (x, y, z.snowz(x, y))
    x, y, h = p(-5.4, -1.7)
    if not only or 'gergeti' in only:  # a snowy shoulder under the church, so its base never hangs over the slope
        kk = K(); [kk.blob('snow', x + a, y + b, h + c - r * .55, r, i, .18, 3, .55) for i, (a, b, c, r) in enumerate([(-.5, -.5, -.15, 1.5), (-1.3, -.3, -.55, 1.3), (.5, -1.0, -.2, 1.2), (-.6, -1.4, -.7, 1.4), (1.2, -.7, .1, 1.1)])]; kk.obj('shoulder')
    go('gergeti', (x - 5.0, y - 6.8, h + .4), (x + .2, y, h + 1.5), 42, 2.8); x, y, h = p(-2.6, -3.9); go('snowboard', (x - 2.5, y + .5, z.snowz(x - 2.5, y + .5) + .8), (x, y, h + .45), 44, 1.6); x, y, h = p(-12.6, -4.0); go('quad', (x - 1.8, y - 2.6, h + .5), (x + .1, y, h + .45), 48, 1.4); x, y, h = p(-1.2, -2.0); go('chalet', (x - 2.6, y - 4.6, h + 1.5), (x, y, h + .8), 46, 2)
    go('villa', (-5.2, -9.5, 5.2), (-.9, -.4, 4.4), 46, 5); go('flats', (-.5, -13, 5.6), (5.6, 0, 6.6), 40, 6); go('tower', (6.5, -15, 5.0), (12, .4, 9.2), 34, 8); go('street', (-9.5, -9.2, 5.4), (5.5, 0, 6.6), 34, 5, (0, -2, 5)); go('zed', (-20, -34, 6), (0, 0, 15.2), 40); go('zgold', (17, -30, 21), (4, 0, 20), 44, 6)
if which == 'book':
    import book as b; o, cap, pp = b.build(); b.floor(); b.light(); scene(SPP, RES, exposure=.2)
    go('uni', (2.4, -12.5, 8.6), (6.4, 1.4, 3.9), 38, 5, (6.3, -.5, 4)); go('oldtown', (-12.5, -10, 7), (-5.4, .4, 3.4), 40, 4); go('cap', (12, -9, 11.2), (6.0, 1.7, 8.1), 42, 2.8, (6.3, 1.7, 9.2)); go('booktop', (-3, -30, 24), (0, .5, 1), 42); go('steth', (-19.5, -15, -.6), (-14.4, -5.6, -4.2), 44, 2.4, (-15, -7, -5)); go('gate', (0, -21, 9), (.6, 0, 2.6), 42, 5, (0, -3, 2))
if which == 'rooms':
    import rooms as r; o = r.build(); r.light(); scene(SPP, RES, exposure=.1); [bpy.data.objects.remove(l) for l in list(bpy.data.objects) if l.name == 'Light']; r.stack(o); FH = r.FH; H = lambda i: i * FH
    L = [r.interior(i) for i in range(4)]
    for i in range(4):
        for l in L[i]: l.location.z += H(i)
    def upto(n): [setattr(q, 'hide_render', i > n and i < 5) for i, f in enumerate(o) for q in f]; [setattr(l, 'hide_render', i > n) for i, f in enumerate(L) for l in f]
    upto(4); go('block', (15, -30, 5), (0, 0, 7), 36); go('cafe', (-1.2, -11, 1.9), (-3.6, 1, 1.4), 38, 5, (-3.6, -1, 1.4)); go('roof', (9.5, -10.5, 17.6), (-.4, .2, 12.6), 36, 5, (0, -1, 12.5))
    upto(1); go('living', (1.6, -9.5, H(1) + 4.2), (-2.6, 1.2, H(1) + .9), 40, 6); go('kitchen', (3.0, -7.2, H(1) + 3.2), (4.3, 1.4, H(1) + .9), 42, 6); upto(2); go('bedroom', (-1.2, -7.6, H(2) + 3.6), (-4.2, 1.6, H(2) + .7), 42, 6); upto(3); go('office', (2, -9.8, H(3) + 4), (-1.8, 1.2, H(3) + .7), 38, 6)
if which == 'land':
    import rooms as r; palette(); r.light(); scene(SPP, RES, exposure=.45); [bpy.data.objects.remove(l) for l in list(bpy.data.objects) if l.name == 'Light']; k = K(); R = random.Random(2)
    h = lambda x, y: .5 * fbm(x * .16, y * .16) + 2.4 * sm(3, 9, y) * (.6 + .5 * fbm(x * .2 + 4, 1)); flat = lambda x, y: h(x, y) * sm(4.2, 6.4, max(abs(x), abs(y + 1) * 1.25)) * sm(-5.6, -3.5, y) - .06
    k.grid('grass', lambda u, v: (lerp(-13, 13, u), lerp(-9, 9, v), flat(lerp(-13, 13, u), lerp(-9, 9, v))), 120, 90); k.box('soil', 0, 0, -1.6, 26, 18, 1.4); k.box('goldm', 0, -9.02, -.5, 26, .06, .08); k.box('asph', 0, -7.0, -.02, 26, 1.8, .08); [k.box('white', -12 + i * 1.6, -7.0, .065, .8, .07, .01) for i in range(16)]
    for a in range(9): [k.box('white', -4 + a, y, 0, .09, .09, .75) for y in (-4.6, 2.4)]; [k.box('gold', x, -4.6 + a * .875, 0, .09, .09, .75) for x in (-4, 4)]
    for z in (.35, .62): [k.box('gold', 0, y, z, 8, .035, .035) for y in (-4.6, 2.4)]; [k.box('gold', x, -1.1, z, .035, 7, .035) for x in (-4, 4)]
    k.push(T(0, -1.1, .1)); pin(k, 1.5); k.pop(); 
    for i in range(70):
        x, y = R.uniform(-12.5, 12.5), R.uniform(-5.4, 8.6)
        if max(abs(x), abs(y + 1) * 1.25) < 5.6 or (abs(x) < 6 and y < 3.4 and R.random() < .7): continue
        (cypress if R.random() < .3 else roundtree)(k, R, x, y, flat(x, y), R.uniform(1.1, 2.0))
    for i in range(6): lamp(k, -10 + i * 4, -5.75, 0, 1.9, 2)
    area('#ffd9a0', 700, (7, -10, 7), (0, 0, 1), 5); k.obj('land'); go('land', (-9, -19, 8.2), (0, -.6, 1.3), 44)
if which == 'objects':
    import objects as o; o.mats(); o.light(); o.back(); scene(SPP, RES, exposure=.55); [bpy.data.objects.remove(l) for l in list(bpy.data.objects) if l.name == 'Light']
    for n, fn in o.ALL.items():
        k = K(); o.plinth(k); fn(k); ob = k.obj(n); go(n, (-5.5, -17, 7.4), (0, 0, 2.7 if n == 'pathway' else 2.1), 40 if n == 'pathway' else 47); bpy.data.objects.remove(ob)
