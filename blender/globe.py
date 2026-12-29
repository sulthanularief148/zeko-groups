"""Travel scene: a snow globe with the Gergeti church under Mount Kazbek."""
from kit import *
RG = 7.4; CZ = 4.6   # glass radius, centre height; snow floor at z=0
def hz(x, y):
    r = math.hypot(x, y); edge = sm(5.6, 3.8, r)
    m = max(0, ridge(x * .3 + 5, y * .3 + 2)); pk = 7.4 * math.exp(-((x - .4) / 2.0) ** 2 - ((y - 2.6) / 1.35) ** 2) + 3.4 * math.exp(-((x + 2.9) / 1.35) ** 2 - ((y - 2.4) / 1.3) ** 2) + 3.0 * math.exp(-((x - 3.2) / 1.3) ** 2 - ((y - 2.2) / 1.3) ** 2)
    h = pk * (.62 + .24 * m) + fbm(x * .7, y * .7) * .18 + .18; hill = 1.75 * sm(2.3, .7, math.hypot(x + 1.7, y + .2)); return max(h * edge + .25 * sm(6, 5, r), hill * edge + h * .4 * edge)
def build(sep=False):
    palette(); R = random.Random(3); k = K()
    alp('alp2', .72, .82); k.grid('alp2', lambda u, v: (lambda a, r: (r * math.cos(a), r * math.sin(a), hz(r * math.cos(a), r * math.sin(a))))(-u * 2 * pi, v * 5.75), 180, 80)
    # base: walnut and gold, like a real globe
    k.lathe('walnut', [(7.6, -4.1), (7.75, -3.95), (7.75, -3.5), (7.2, -3.1), (6.7, -2.2), (6.5, -1.2), (6.7, -.75), (6.7, -.4)], seg=96); k.lathe('gold', [(6.78, -.42), (6.86, -.36), (6.86, -.12), (6.7, -.05), (5.7, -.02), (5.7, .02)], seg=96); k.lathe('gold', [(7.6, -3.62), (7.82, -3.6), (7.82, -3.46), (7.5, -3.4)], seg=96); k.lathe('walnut', [(7.9, -4.5), (8.05, -4.4), (8.05, -4.1), (7.7, -4.05)], seg=96)
    with k.push(T(0, -6.62, -1.75) @ Rx(.14)): k.box('gold', 0, 0, -.55, 4.4, .14, 1.1, .05); k.box('walnut', 0, -.05, -.45, 4.15, .1, .9, .04); [k.box('gold', *q, M=T(0, -.12, 0) @ S(.36)) for q in ((0, 0, .72, 1.6, .08, .28), (0, 0, -1.0, 1.6, .08, .28))]; k.prism('gold', [(-.28, -.24), (-.02, -.24), (.28, .2), (.02, .2)], .05, T(0, -.12, 0)); k.box('gold', 1.25, -.1, -.02, 1.0, .03, .04); k.box('gold', -1.25, -.1, -.02, 1.0, .03, .04)
    cx, cy = -1.7, -.2; z = hz(cx, cy) - .06
    with k.at(cx, cy, z, rz=.45): church(k, .15, 'sand', 'slate')
    with k.at(cx - 1.0, cy + .35, z - .05, rz=.45): k.box('sand', 0, 0, -.5, .46, .46, 1.7); k.lathe('sand', [(.25, 0), (.25, .45)], 0, 0, 1.2, 8, smooth=False); k.lathe('slate', [(.33, 0), (.001, .62)], 0, 0, 1.64, 8, smooth=False)
    n = 0
    for i in range(1500):
        a = R.random() * 6.28; r = 5.1 * math.sqrt(R.random()); x, y = r * math.cos(a), r * math.sin(a); z = hz(x, y)
        if math.hypot(x - cx, y - cy) < 1.55 or (abs(y + 3.0 + .25 * x) < .75) or math.hypot(x - 2.3, y + 1.0) < 1.15 or (x > -.6 and y < -.6 and R.random() < .8) or z > 3.4: continue
        if abs(hz(x + .2, y) - z) > .24 or abs(hz(x, y + .2) - z) > .24: continue
        pine(k, R, x, y, z, R.uniform(.38, .8)); n += 1
        if n > 95: break
    with k.at(2.3, -1.0, hz(2.3, -1.0) + .02, rz=-.35): chalet(k, R, .62)
    with k.at(-3.3, -2.0, hz(-3.3, -2.0) + .02, rz=.6): chalet(k, R, .42)
    # snowman
    with k.at(.7, -3.9, hz(.7, -3.9) - .05, rz=.2, sc=.72): k.blob('snow', 0, 0, .34, .4, amp=.03, sub=3); k.blob('snow', 0, 0, .88, .3, amp=.03, sub=3); k.blob('snow', 0, 0, 1.3, .21, amp=.02, sub=3); k.lathe('yellow', [(.045, 0), (.001, .26)], 0, 0, 0, 8, T(0, -.2, 1.3) @ Rx(pi / 2)); [k.blob('dark', sx * .08, -.19, 1.37, .025, amp=0, sub=1) for sx in (-1, 1)]; k.lathe('dark', [(.26, 0), (.26, .03), (.16, .03), (.16, .3)], 0, 0, 1.46, 16); k.lathe('red', [(.23, 0), (.25, .05), (.23, .1)], 0, 0, 1.08, 16); [k.tube('woodd', [(sx * .25, 0, .95), (sx * .62, -.05, 1.2)], .02, 4) for sx in (-1, 1)]
    with k.push(T(-1.1, -3.5, hz(-1.1, -3.5) + .06) @ Rz(.3) @ Ry(-.1) @ S(.55)): quad(k)
    with k.push(T(3.3, -2.9, hz(3.3, -2.9) + .1) @ Rz(-.25) @ Ry(.22) @ S(.55)): boarder(k)
    for i in range(7): x = -3.6 + i * 1.15; lamp(k, x, -2.55 - .25 * x, hz(x, -2.55 - .25 * x), .62, .9)
    A, C = Vector((-4.5, -1.35, 2.2)), Vector((4.35, .9, 5.2)); cab = lambda t: A.lerp(C, t) + Vector((0, 0, -.55 * math.sin(pi * t)))
    for dy in (0, .22): k.tube('goldm', [tuple(cab(i / 24) + Vector((0, dy, 0))) for i in range(25)], .018, 5)
    for t in (.0, 1): p = cab(t); zz = hz(p.x, p.y); k.cyl('steel', p.x, p.y, zz - .3, .07, p.z - zz + .32, 8, .05); k.box('steel', p.x, p.y, p.z - .04, .1, .6, .08)
    out = k.obj('globe', sep) if sep else [k.obj('globe')]; cs = []
    for i, t in enumerate((.3, .72)): c = K(); c.push(S(.6)); cabin(c, ['red', 'yellow'][i]); o = c.obj(f'gcab{i}'); o.location = cab(t); o.rotation_euler = (0, 0, .25); cs.append(o)
    # winter ground around the globe
    s = K(); s.grid('snow', lambda u, v: (lambda a, r: (r * math.cos(a), r * math.sin(a), -4.62 + sm(9, 26, r) * (.9 + 1.4 * fbm(r * math.cos(a) * .07, r * math.sin(a) * .07) + 1.8 * sm(18, 40, r)) + .1 * fbm(r * math.cos(a) * .4, r * math.sin(a) * .4)))(-u * 2 * pi, 7 + 50 * v * v), 120, 40)
    gz = lambda x, y: -4.62 + sm(9, 26, math.hypot(x, y)) * (.9 + 1.4 * fbm(x * .07, y * .07) + 1.8 * sm(18, 40, math.hypot(x, y)))
    for i in range(190):
        a = R.uniform(-.35, 3.5); r = R.uniform(25, 54); x, y = r * math.cos(a), r * math.sin(a); pine(s, R, x, y, gz(x, y) - .2, R.uniform(1.7, 3.5))
    out += s.obj('winter', sep) if sep else [s.obj('winter')]
    return out, cs, (A, C)
def glass():
    mat('glass', '#ffffff', .0, trans=1, spec=.5); k = K(); k.lathe('glass', [(RG * math.cos(a), RG * math.sin(a)) for a in [-.66 + (pi / 2 + .66) * i / 48 for i in range(48)]] + [(.0005, RG)], z=CZ, seg=96); return k.obj('glass')
def light(): mat('walnut', '#4a2513', .32, coat=.6, vary=.25, bump=('wavez', 2, .04)); world('#0f3f86', '#6fb0ea', '#ffe2c0', .8, '#9cc4ee'); sun('#ffe2b4', 4.6, (58, 0, -48), 2); area('#bfe0ff', 1500, (-20, -16, 16), (0, 0, 3), 10); area('#ffc98a', 500, (14, -14, 6), (0, 0, 1), 5)
if __name__ == '__main__':
    mat('walnut', '#4a2513', .32, coat=.6, vary=.25); build(); light(); scene(20, (720, 450)); cam((-7, -34, 5), (0, 0, 2.4), 40); shoot('/tmp/g0.png'); cam((-8, -11, 6), (-.8, 0, 2.6), 36); shoot('/tmp/g1.png'); glass(); cam((9, -30, 6), (0, 0, 2.6), 44); shoot('/tmp/g2.png')
