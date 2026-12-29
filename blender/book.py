"""Study scene: Tbilisi and a university stand up out of an open book."""
from kit import *
def g(x, y): return pagez(x)
def build(sep=False):
    palette(); studymats(); R = random.Random(5); out = []; k = K()
    closedbook(k, 'wine', 21, 15.5, 1.7, .4, .2, -5.45, .05); closedbook(k, 'green', 19.5, 15, 1.5, -.5, 0, -3.72, -.07); closedbook(k, 'navy', 20.5, 15.8, 1.6, .2, 0, -2.18, .03); openbook(k)
    lines(k, -10.4, -1.6, -7.6, -5.6, R); lines(k, 1.6, 10.4, -7.6, -5.6, R)
    k.box('ribbon', 0, 0, 0, .5, 4.2, .03, M=T(.5, -9.4, -.55) @ Rx(.55)); 
    # river ribbon down the gutter, bridge across it
    k.grid('water', lambda u, v: (lerp(-1.15, 1.15, u) + .7 * math.sin(lerp(-5.2, 8.1, v) * .55), lerp(-5.2, 8.1, v), 1.02 + .02 * math.sin(v * 40 + u * 5)), 8, 60)
    k.grid('pave', lambda u, v: (lerp(-1.75, 1.75, u) + .7 * math.sin(lerp(-5.25, 8.12, v) * .55), lerp(-5.25, 8.12, v), .99 - .0 * abs(u)), 6, 60)
    with k.at(-.75, -2.1, 1.55, rz=.12): bridge(k, 6.0, 1.9)
    # grass islands that look cut out of the page
    def isl(cx, cy, rx, ry, hgt, seed):
        k.grid('grass', lambda u, v: (lambda a, r: (cx + rx * r * math.cos(a) * (1 + .1 * math.sin(3 * a + seed)), cy + ry * r * math.sin(a) * (1 + .1 * math.sin(3 * a + seed)), g(cx + rx * r * math.cos(a), 0) + .02 + hgt * (1 - r * r) + .16 * (1 - r ** 8)))(-u * 2 * pi, v), 48, 10)
    isl(-6.2, .8, 4.6, 6.0, 1.7, 1); isl(6.3, 1.2, 4.5, 6.2, .5, 2)
    zl = lambda x, y: g(x, y) + .1 + 1.7 * max(0, 1 - ((x + 6.2) / 4.6) ** 2 - ((y - .8) / 6.0) ** 2); zr = lambda x, y: g(x, y) + .1 + .5 * max(0, 1 - ((x - 6.3) / 4.5) ** 2 - ((y - 1.2) / 6.2) ** 2)
    with k.at(6.3, 1.6, zr(6.3, 1.6) + .1, sc=.92): uni(k)
    with k.at(6.6, 5.4, zr(6.6, 5.4) - .1, rz=.2): church(k, .2, 'sand', 'slate', 'gold', big=True)
    fort(k, [(-9.6, 1.6), (-8.4, 3.6), (-6.6, 4.8), (-4.9, 4.4)], zl, 2.0)
    with k.at(-6.9, 3.0, zl(-6.9, 3.0) - .1, rz=-.4): church(k, .15, 'fort', 'roof1')
    spots = []
    for (cx, z, xr) in ((-6.0, zl, (-9.8, -2.9)), (6.3, zr, (2.9, 10.0))):
        for t in range(2500):
            x, y = R.uniform(*xr), R.uniform(-4.0, 5.6)
            if any(math.hypot(x - a, y - b) < 1.75 for a, b in spots): continue
            if x > 0 and (abs(x - 6.3) < 5.4 and -2.6 < y < 6.6 and not (x < 0)): continue
            if x < 0 and y > 1.6 and x < -3.8: continue
            if ((x - cx) / 4.2) ** 2 + ((y - 1) / 5.4) ** 2 > .92: continue
            if abs(y + 2.1) < 1 and abs(x) < 3.9: continue
            spots.append((x, y))
            with k.at(x, y, z(x, y) - .12, rz=R.uniform(-.2, .2), sc=.72): house(k, R, R.uniform(1.9, 2.4), R.uniform(1.6, 2.0), R.choice([2, 3, 3, 4]), lit=.3)
    for i in range(300):
        sx = R.choice([-1, 1]); x = sx * R.uniform(2.4, 10.4); y = R.uniform(-4.6, 6.6); z = zl if x < 0 else zr; c = 6.2
        if ((abs(x) - c) / 4.4) ** 2 + ((y - 1) / 5.9) ** 2 > 1 or any(math.hypot(x - a, y - b) < 1.15 for a, b in spots) or (x > 0 and abs(x - 6.3) < 4.7 and -1.2 < y < 7.4) or (x < 0 and y > 1.4 and R.random() < .6): continue
        spots.append((x, y)); (cypress if R.random() < .45 else roundtree)(k, R, x, y, z(x, y), R.uniform(.6, 1.0))
    for i in range(7):
        for sx in (-1, 1): y = -4.4 + i * 1.7; x = .7 * math.sin(y * .55) + sx * 1.6; abs(y + 2.1) > .8 and lamp(k, x, y, 1.05, .7)
    for x, y in ((4.2, -2.3), (5.4, -2.9), (7.3, -2.4), (8.2, -2.9), (6.4, -1.9), (3.6, -3.2)):
        with k.at(x, y, zr(x, y)): person(k, R.choice(['navy', 'red', 'yellow', 'blue']), .75)
    with k.push(T(-15.2, -6.4, -5.4) @ Rz(.35)): stetho(k, 1.15)
    with k.push(T(14.8, -6.0, -5.2) @ Rz(1.15)):  # fountain pen
        k.tube('navy', [(-3, 0, .05), (1.2, 0, .05)], .26, 18); k.tube('gold', [(1.2, 0, .05), (1.5, 0, .05)], .27, 18); k.tube('navy', [(1.5, 0, .05), (2.6, 0, .03)], lambda t: .23 - .06 * t, 18); k.tube('gold', [(2.6, 0, .03), (3.5, 0, -.02)], lambda t: .17 * (1 - t) + .01, 12); k.tube('gold', [(-3, 0, .05), (-2.85, 0, .05)], .27, 18); k.box('gold', -1.9, 0, .3, 1.9, .1, .05)
    out += k.obj('book', sep) if sep else [k.obj('book')]
    c = K(); capobj(c, 1.55); cp = c.obj('cap'); cp.location = (6.3, 1.7, 9.2); cp.rotation_euler = (.12, -.2, .25); p = K(); paperplane(p, .8); pp = p.obj('pplane'); pp.location = (-4, -4, 8.4); pp.rotation_euler = (0, -.2, .3)
    return out, cp, pp
def floor():
    k = K(); mat('floorw', '#e9eef8', .35); k.lathe('floorw', [(200, 0), (200, .01)], seg=64, z=-5.47); return k.obj('floorw')
def light(): world('#dfe9fb', '#eef3fc', '#fff6ea', .85, '#cfd9ec'); sun('#ffe9c4', 5.2, (48, 0, -36), 3); area('#ffffff', 2200, (-26, -20, 26), (0, 0, 2), 14); area('#ffd9a8', 900, (24, -20, 14), (4, 0, 2), 8)
if __name__ == '__main__':
    build(); floor(); light(); scene(20, (720, 450), look='AgX - Medium High Contrast'); cam((-9, -36, 17), (0, 0, 2.2), 40); shoot('/tmp/b0.png'); cam((13, -15, 8), (5.4, 1, 3.4), 36); shoot('/tmp/b1.png'); cam((-13, -13, 9), (-4.6, 1, 3), 36); shoot('/tmp/b2.png')
