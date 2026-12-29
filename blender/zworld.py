"""The group scene: a giant gold Z. Top stroke = Tbilisi, diagonal = the Caucasus, base = a property street."""
from kit import *
D = 11.0; TOP = 26.4; BASE = 3.2; SL = 20 / 23.5
def dline(x): return BASE + (x + 15.5) * SL
def topz(x, y):
    e = min(1, max(0, (5.5 - abs(y)) / .9), max(0, (17.9 - abs(x)) / 1.2)); e = sm(0, 1, e); n = fbm(x * .3, y * .3) * .35
    h = .55 + n + 2.7 * math.exp(-((x + 12.2) / 3.2) ** 2 - ((y - 2.2) / 3.0) ** 2) + 1.7 * math.exp(-((x - 12.6) / 3.8) ** 2 - ((y - 1.6) / 4.2) ** 2)
    r = abs(x - .6 - .5 * math.sin(y * .5)); return TOP + lerp(-.15, h * lerp(.35, 1, e) - .1, sm(1.5, 2.5, r))
def snowz(x, y):
    b = dline(x); t = (x + 15.5) / 23.5; ed = sm(5.5, 4.3, abs(y)); en = sm(-.02, .1, t) * sm(1.0, .74, t)
    m = max(0, ridge(x * .22 + 3.3, y * .22 + 1.2)) ; back = sm(-1.2, 4.2, y) * sm(5.6, 4.2, y); pk = 7.6 * math.exp(-((x + 7.6) / 3.1) ** 2) + 4.2 * math.exp(-((x + 1.8) / 2.4) ** 2) + 3.0 * math.exp(-((x + 12.3) / 1.8) ** 2)
    h = .35 + fbm(x * .5, y * .5) * .22 + back * en * pk * (.42 + .42 * m); 
    c = math.hypot((x + 5.4), (y + 1.7)); h = lerp(h, 1.5, sm(2.3, 1.2, c) * 1.0); return b + h * lerp(.3, 1, ed)
def build(sep=False):
    palette(); R = random.Random(11); Z = K()
    top = [(-18, TOP), (-15.6, 23.2), (15.2, 23.2), (18, TOP)]; bot = [(-18, 0), (18, 0), (15.4, BASE), (-15.2, BASE)]; dia = [(-15.5, 3.5), (-8.1, 3.5), (15.1, 22.9), (7.7, 22.9)]
    for p in (top, dia, bot): Z.prism('gold', p, D, c=.22)
    zo = Z.obj('gold_z')
    k = K()
    # --- top stroke: Tbilisi
    def tf(u, v): x = lerp(-17.75, 17.75, u); y = lerp(-5.35, 5.35, v); return (x, y, topz(x, y))
    k.grid('grass', tf, 150, 46, mf=lambda c, n: 'stone' if n[2] < .74 else 'pave' if abs(c[0] - .6 - .5 * math.sin(c[1] * .5)) < 3.1 else 'grass')
    k.prism('soil', [(-17.75, TOP - .05), (17.75, TOP - .05), (17.75, TOP + .16), (-17.75, TOP + .16)], 10.7)
    k.grid('water', lambda u, v: (lerp(-1.5, 2.7, u) + .5 * math.sin(lerp(-5.5, 5.4, v) * .5), lerp(-5.62, 5.4, v), TOP + .22 + .03 * math.sin(u * 9 + v * 30)), 10, 40)
    def fall(u, v): x = lerp(-1.2, 2.6, u); return (x + .5 * math.sin(-2.75) + .06 * math.sin(v * 9 + u * 7), -5.62 - .55 * math.sin(min(v * 5, 1) * pi / 2) - .12 * math.sin(u * 17 + v * 2), TOP + .22 - 6.0 * v ** 1.5)
    w = K(); w.grid('fall', fall, 26, 22)
    for sy in (-1, 1):
        for i in range(16): pass
    with k.at(.6, -2.4, TOP + .95): bridge(k, 5.6, 1.7)
    with k.at(13.0, 1.7, topz(13, 1.7) - .1, rz=.35): church(k, .27, 'sand', 'slate', 'gold', big=True)
    fp = [(-15.4, .2), (-14.2, 1.8), (-12.6, 2.9), (-10.8, 2.9), (-9.6, 1.6)]; fort(k, fp, topz, 1.7)
    with k.at(-12.2, .9, topz(-12.2, .9) - .1, rz=-.3): church(k, .125, 'fort', 'roof1')
    spots = []; tries = 0
    while tries < 5000 and len(spots) < 34:
        tries += 1; x = R.uniform(-16.6, 16.6); y = R.uniform(-4.4, 4.2); r = abs(x - .6 - .5 * math.sin(y * .5))
        if r < 2.75 or math.hypot(x - 13, y - 1.7) < 3.1 or (x < -8.8 and y > -.6) or (abs(y + 2.4) < .7 and r < 4.2): continue
        if any(math.hypot(x - a, (y - b)) < 2.02 for a, b in spots): continue
        spots.append((x, y)); fl = R.choice([2, 2, 3, 3, 4]) if y > -2 else R.choice([2, 2, 3]); z = min(topz(x + a, y + b) for a in (-.8, .8) for b in (-.7, .7))
        with k.at(x, y, z - .05, rz=R.uniform(-.18, .18), sc=.8): house(k, R, R.uniform(1.9, 2.5), R.uniform(1.6, 2.0), fl)
    for i in range(400):
        x = R.uniform(-17, 17); y = R.uniform(-4.9, 4.9); r = abs(x - .6 - .5 * math.sin(y * .5))
        if r < 2.5 or math.hypot(x - 13, y - 1.7) < 2.7 or any(math.hypot(x - a, y - b) < 1.35 for a, b in spots) or (abs(y + 2.4) < .6 and r < 4): continue
        if any(math.hypot(x - a, y - b) < 1.0 for a, b in fp): continue
        spots.append((x, y)) if R.random() < .5 else None; (cypress if R.random() < .4 else roundtree)(k, R, x, y, topz(x, y), R.uniform(.55, .9))
        if len(spots) > 95: break
    for i in range(13):
        for sx in (-1, 1): y = -5 + i * .82; x = .6 + .5 * math.sin(y * .5) + sx * 2.45; abs(y + 2.4) > .5 and lamp(k, x, y, topz(x, y), .55, 1)
    W = []; W += k.obj('top', sep) if sep else [k.obj('top')]; k = K()
    # --- diagonal: the Caucasus
    def sf(u, v): x = lerp(-15.2, 7.4, u); y = lerp(-5.35, 5.35, v); return (x, y, snowz(x, y))
    k.grid('alp', sf, 190, 90)
    k.prism('snow', [(-15.3, 3.45), (-15.1, 3.35), (7.75, 22.85), (7.5, 22.95)], 10.6)
    cx, cy = -5.4, -1.7
    with k.at(cx, cy, snowz(cx, cy) - .05, rz=.5): church(k, .165, 'fort', 'slate')
    with k.at(cx - 1.35, cy + .1, snowz(cx, cy) - .1, rz=.5): k.box('fort', 0, 0, -.6, .55, .55, 1.9); k.lathe('fort', [(.3, 0), (.3, .5)], 0, 0, 1.3, 8, smooth=False); k.lathe('slate', [(.36, 0), (.001, .7)], 0, 0, 1.8, 8, smooth=False)
    for i in range(260):
        x = R.uniform(-15, 5.2); y = R.uniform(-5, 2.6); 
        if math.hypot(x - cx + .4, y - cy) < 2.0 or fbm(x * .5 + 9, y * .5) < -.12 or abs(y + 4.0 - .5 * math.sin(x)) < .75: continue
        z = snowz(x, y); 
        if abs(snowz(x + .3, y) - z - .3 * SL) > .45: continue
        pine(k, R, x, y, z, R.uniform(.45, .85))
    for x, y, r in ((-13.2, -2.6, .4), (-11.4, -1.4, -.2), (-1.2, -2.0, .2)):
        with k.at(x, y, snowz(x, y) + .15, rz=r): chalet(k, R, .52)
    A, B = Vector((-14.6, -4.9, dline(-14.6) + 3.4)), Vector((6.0, -4.9, dline(6.0) + 1.9)); cab = lambda t: A.lerp(B, t) + Vector((0, 0, -1.0 * math.sin(pi * t)))
    for dy in (0, .5): k.tube('goldm', [tuple(cab(i / 24) + Vector((0, dy, 0))) for i in range(25)], .035, 5)
    for t in (.02, .5, .97): p = cab(t); z = snowz(p.x, -4.65); k.cyl('steel', p.x, -4.65, z - .3, .09, p.z - z + .35, 8, .06); k.box('steel', p.x, -4.65, p.z - .06, .12, 1.0, .1)
    cabs = []
    for i, t in enumerate((.16, .34, .66, .84)):
        p = cab(t); c = K(); cabin(c, ['red', 'navy', 'yellow', 'red'][i]); cabs.append((c, p))
    for x, y, r in ((-9.6, -4.3, -.7), (-2.6, -3.9, -.7), (2.2, -3.6, -.6)):
        with k.push(T(x, y, snowz(x, y) + .08) @ Ry(-math.atan(SL) * .9) @ S(.55)): boarder(k)
    with k.push(T(-12.6, -4.0, snowz(-12.6, -4.0) + .05) @ Ry(-math.atan(SL)) @ S(.6)): quad(k)
    W += k.obj('slope', sep) if sep else [k.obj('slope')]; k = K()
    # --- base: property
    g = lambda x, y: BASE
    k.box('grass', 4.2, 0, BASE - .05, 22.4, 10.6, .2, .04); k.box('asph', 4.2, -3.9, BASE + .13, 22.2, 1.7, .04); k.box('pave', 4.2, -2.85, BASE + .13, 22.2, .4, .09, .02); k.box('pave', 4.2, -4.98, BASE + .13, 22.2, .35, .09, .02); k.box('goldm', 4.2, -5.22, BASE + .1, 22.3, .1, .16)
    for i in range(20): k.box('white', -6.2 + i * 1.1, -3.9, BASE + .165, .5, .05, .012)
    z = BASE + .15
    for i in range(6): k.box('gold', -7.0 + i * .5, -2.3, z, .3, .06, .06); k.box('gold', -7.0 + i * .5, .4, z, .3, .06, .06)
    for i in range(6): k.box('gold', -7.2, -2.1 + i * .45, z, .06, .28, .06); k.box('gold', -4.4, -2.1 + i * .45, z, .06, .28, .06)
    with k.at(-5.8, -1.0, z): pin(k, .62)
    with k.at(-.9, -.5, z, sc=.78): villa(k)
    with k.at(5.6, .1, z, sc=1.0): flats(k, R, 7)
    with k.at(12.0, .4, z): tower(k, R, 14, 3.3)
    for x in (-3.6, 2.2, 2.6, 9.0, 9.3, 14.6): 
        for y in (-2.2, 1.6, 3.6): R.random() < .75 and roundtree(k, R, x + R.uniform(-.2, .2), y, z, R.uniform(.8, 1.15))
    for i in range(10): lamp(k, -6 + i * 2.2, -2.75, z, 1.2, 1.2)
    for x, m, y in ((-2.5, 'red', -3.5), (3.6, 'white', -4.3), (7.4, 'navy', -3.5), (11.6, 'yellow', -4.3)):
        with k.at(x, y, z + .02, rz=0 if y > -4 else pi): car(k, m, .95)
    for x in (1.2, 4.6, 8.4, 10.1): 
        with k.at(x, -2.8, z + .07): person(k, R.choice(['navy', 'red', 'yellow', 'white']), .5)
    fo = w.obj('fall'); wo = W + (k.obj('base', sep) if sep else [k.obj('base')]); co = []
    for i, (c, p) in enumerate(cabs): o = c.obj(f'cab{i}'); o.location = p; co.append(o)
    return zo, wo, co, (A, B), fo
def floor():
    k = K(); mat('floor', '#0a1430', .12, spec=.6, bump=('noise', .6, .04)); k.lathe('floor', [(160, 0), (160, .01)], seg=64, z=-.02); return k.obj('floor')
def light():
    world('#0b1d4f', '#2b4488', '#8d8fb4', .75, '#070d22'); sun('#ffc487', 4.2, (56, 0, -42), 2.5); area('#86adff', 4200, (-38, -18, 34), (0, 0, 14), 16); area('#ffe2b8', 5200, (34, -40, 30), (4, 0, 12), 12); area('#fff1da', 1800, (0, -46, 6), (0, 0, 14), 9)
    # fill the shelves under each stroke
    area('#ffb468', 160, (4, -4.5, 13), (5, 0, 3), 5); area('#9dc0ff', 260, (-10, -7, 22), (-6, 0, 12), 4)
if __name__ == '__main__':
    build(); floor(); light(); scene(24, (720, 450)); cam((-6, -74, 19), (0, 0, 14.6), 44); shoot('/tmp/z0.png'); cam((-13, -21, 31), (-3, 0, 26.6), 40); shoot('/tmp/z1.png'); cam((-16, -20, 14), (-6, 0, 12), 40); shoot('/tmp/z2.png'); cam((-4, -20, 8), (5, 0, 7), 40); shoot('/tmp/z3.png')
