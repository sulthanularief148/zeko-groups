"""One small sculpture for each field of study, on a round plinth."""
from kit import *
def plinth(k, r=4.75):
    k.lathe('white', [(r + .3, -.9), (r + .35, -.8), (r + .35, -.35), (r, -.25), (r, 0)], seg=96, smooth=False); k.lathe('gold', [(r + .36, -.62), (r + .4, -.6), (r + .4, -.5), (r + .36, -.48)], seg=96)
def gear(k, m, r, th, n, M, hole=.3):
    vs = []
    for i in range(n * 4): a = 2 * pi * (i + .5) / (n * 4); q = r if i % 4 in (0, 1) else r * .82; vs.append((q * math.cos(a), q * math.sin(a)))
    k.prism(m, vs, th, M, c=.03); k.lathe('dark', [(r * hole, -th / 2 - .02), (r * hole, th / 2 + .02)], M=M @ Rx(pi / 2), seg=32); k.lathe('gold', [(r * hole * 1.25, -th / 2 - .05), (r * hole * 1.25, th / 2 + .05)], M=M @ Rx(pi / 2), seg=32)
    for i in range(6): a = i * pi / 3; k.lathe('dark', [(r * .11, -th / 2 - .012), (r * .11, th / 2 + .012)], M=M @ T(r * .58 * math.cos(a), 0, r * .58 * math.sin(a)) @ Rx(pi / 2), seg=18)
def medicine(k):
    with k.push(T(-1.7, -2.2, 0) @ Rz(.35)): stetho(k, .95)
    # heart
    def h(u, v):
        t = u * 2 * pi; p = v * pi; x = .16 * 16 * math.sin(t) ** 3 / 2.6; z = (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * .16 / 2.6; s = math.sin(p); return (x * s * 1.55, -math.cos(p) * .72, z * s * 1.55 + 2.5)
    k.grid('heart', h, 72, 28); k.tube('gold', [(0, .3, .1), (0, .3, 1.5)], .08, 10); k.lathe('gold', [(.8, 0), (.8, .08), (.15, .18)], 0, .3, 0, 40)
    pts = [(-1.75, 0), (-.9, 0), (-.65, .35), (-.4, -.55), (-.05, 1.0), (.25, -.7), (.5, .2), (.7, 0), (1.75, 0)]; k.tube('white', [(x * .85, -.83 + .1 * abs(x), 2.62 + z * .8) for x, z in pts], .055, 8)
    closedbook(k, 'navy', 2.6, 3.4, .55, 2.9, .6, 0, -.3); closedbook(k, 'wine', 2.3, 3.0, .5, 2.95, .65, .55, -.12); [k.lathe(m, [(.001, 0), (.16, .04), (.2, .16), (.2, .55), (.16, .67), (.001, .71)], seg=20, M=T(x, y, .2) @ Rz(r) @ Ry(pi / 2)) for x, y, r, m in ((1.4, -3.1, .4, 'red'), (2.4, -2.6, 1.2, 'yellow'), (2.2, -3.6, -.5, 'blue'))]; k.lathe('white', [(.42, 0), (.42, 1.0), (.36, 1.05)], 3.0, 1.0, 1.05, 28); k.lathe('red', [(.46, 0), (.46, .34)], 3.0, 1.0, 2.1, 28); k.box('red', 3.0, .57, 1.4, .36, .03, .12); k.box('red', 3.0, .57, 1.28, .12, .03, .36)
def engineering(k):
    gear(k, 'steel', 2.0, .55, 16, T(-1.3, .6, 2.5)); gear(k, 'gold', 1.25, .55, 10, T(1.58, .6, 3.75) @ Ry(.33)); gear(k, 'navy', 1.0, .55, 8, T(1.35, .6, 1.45) @ Ry(.2)); k.box('dark', 0, 1.05, 0, 4.6, .3, .5, .05); [k.cyl('dark', x, 1.0, .3, .1, z, 8) for x, z in ((-1.3, 2.1), (1.58, 3.3), (1.35, 1.0))]
    with k.at(2.6, -2.0, 0, rz=-.35):
        k.box('green', 0, 0, 0, 2.6, 2.6, .14, .03); k.box('dark', 0, 0, .14, 1.2, 1.2, .16, .02); k.box('gold', 0, 0, .3, .75, .75, .02)
        for i in range(8):
            for s in (-1, 1): k.box('steel', -.52 + i * .15, s * .7, .14, .06, .22, .06); k.box('steel', s * .7, -.52 + i * .15, .14, .22, .06, .06); k.box('gold', -.52 + i * .15, s * 1.02, .14, .03, .42, .012); k.box('gold', s * 1.02, -.52 + i * .15, .14, .42, .03, .012)
    with k.at(-2.6, -2.5, 0, rz=.3): k.lathe('yellow', [(1.0, 0), (1.05, .06), (.86, .1), (.84, .45), (.6, .82), (.001, .98)], seg=36); k.box('yellow', 0, 0, .3, .22, 1.7, .72, .08); k.box('yellow', 0, -.95, .04, 1.3, .6, .06, .03)
def business(k):
    for i, h in enumerate((1.2, 1.9, 1.6, 2.7, 3.7)): k.box(['navy', 'navy', 'blue', 'navy', 'gold'][i], -2.6 + i * 1.05, 1.1, 0, .78, .78, h, .05)
    p = [(-3.1, 1.6), (-1.6, 2.5), (-.5, 2.2), (.6, 3.4), (2.3, 4.8)]; k.tube('red', [(x, .5, z) for x, z in p], .07, 10); k.lathe('red', [(.24, 0), (.001, .55)], M=T(2.25, .5, 4.75) @ Ry(.88), seg=20); [k.blob('white', x, .5, z, .14, amp=0) for x, z in p[:4]]
    for x, y, n in ((2.7, -1.6, 7), (3.5, -.7, 11), (1.8, -2.2, 4)):
        for i in range(n): k.lathe('gold', [(.44, 0), (.47, .03), (.47, .11), (.44, .14), (.36, .14), (.36, .12)], x + .03 * math.sin(i * 2.3), y + .03 * math.cos(i * 1.7), i * .145, 30)
    with k.at(-1.9, -2.0, 0, rz=.22): k.box('woodd', 0, 0, 0, 2.9, .8, 1.85, .12); k.box('wood', 0, -.38, .9, 2.94, .1, .9, .05); k.tube('woodd', [(-.45, 0, 1.8), (-.42, 0, 2.15), (.42, 0, 2.15), (.45, 0, 1.8)], .08, 8); [k.box('gold', x, -.45, .82, .3, .06, .26, .03) for x in (-.8, .8)]
def aviation(k):
    k.lathe('sea', [(4.5, -.02), (4.5, .06)], seg=96)
    with k.push(T(.2, .4, 3.7) @ Rz(.5) @ Ry(-.2) @ S(1.05)):
        n = 40; k.tube('white', [(-3.3 + 6.6 * i / n, 0, .35 * max(0, (-1.6 - (-3.3 + 6.6 * i / n)) / 1.7) ** 1.5) for i in range(n + 1)], lambda t: .56 * min(1, math.sqrt(max(.0004, 1 - max(0, (t - .82) / .18) ** 2)), .12 + 3.4 * t), 28)
        for s in (-1, 1):
            w = [(.95, 0), (-.35, 0), (-1.75, 3.4), (-1.15, 3.4)]; v = [(x, s * y + s * .3, -.18 + y * .1 + d * (1 - y / 4.4)) for d in (.14, 0) for x, y in w]; f = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]; k.add(v, [q if s > 0 else q[::-1] for q in f], 'white'); k.box('navy', -1.45, s * 3.72, .16, .55, .05, .5, .01)
            w = [(-2.45, 0), (-3.05, 0), (-3.5, 1.35), (-3.15, 1.35)]; v = [(x, s * y + s * .1, .32 + y * .06 + d) for d in (.08, 0) for x, y in w]; k.add(v, [q if s > 0 else q[::-1] for q in f], 'white')
            k.lathe('navy', [(.2, 0), (.27, .1), (.27, .75), (.16, 1.1)], M=T(-.55, s * 1.4, -.36) @ Ry(pi / 2), seg=20); k.lathe('dark', [(.22, 1.1), (.001, 1.1)], M=T(-.6, s * 1.4, -.36) @ Ry(pi / 2), seg=20); [k.box('dark', -1.8 + i * .24, s * .55, .1, .1, .04, .13) for i in range(17)]
        k.prism('navy', [(-3.5, .5), (-2.3, .5), (-3.1, 1.95), (-3.6, 1.95)], .1, None, c=.02); k.box('dark', 2.72, 0, .16, .4, .62, .15, .04); k.box('gold', -.4, 0, -.02, 4.6, 1.135, .05)
    with k.push(T(-.6, -2.7, .06) @ Rz(.12) @ S(.95)):  # container ship
        k.prism('navy', [(-2.6, 0), (2.3, 0), (3.1, .85), (-2.8, .85)], 1.1, None, c=.05); k.box('red', -.15, 0, -.02, 4.8, 1.0, .14); k.box('white', -2.1, 0, .85, .8, .95, 1.15, .04); k.box('pane', -2.09, 0, 1.6, .84, .8, .2); k.cyl('gold', -2.3, 0, 2.0, .14, .45, 14); C = random.Random(4)
        for i in range(6):
            for j in range(3):
                for z in range(C.randrange(1, 4)): k.box(C.choice(['red', 'yellow', 'blue', 'cloth', 'green', 'sofa2']), -1.25 + i * .62, -.32 + j * .32, .86 + z * .31, .58, .29, .29, .015)
    [k.blob('white', *q, amp=.3, seed=i, sub=3, sz=.75) for i, q in enumerate(((-3.3, 1.6, 2.5, .62), (-2.6, 1.7, 2.6, .5), (-3.9, 1.6, 2.4, .42), (3.2, 2.2, 2.4, .5), (3.8, 2.2, 2.3, .38)))]
def arts(k):
    with k.at(-1.3, .4, 0, rz=-.25):  # camera
        k.box('dark', 0, 0, 1.0, 3.0, 1.2, 1.9, .16); k.box('sofa2', 0, -.02, 1.25, 3.03, 1.2, 1.0, .06); k.box('dark', .1, 0, 2.85, 1.1, .95, .45, .1); k.lathe('steel', [(.86, 0), (.86, .25), (.78, .3), (.78, .85), (.84, .9), (.84, 1.1), (.68, 1.1), (.6, .8)], M=T(.1, -.55, 1.85) @ Rx(pi / 2), seg=44); k.lathe('lens', [(.64, .82), (.45, .93), (.001, .99)], M=T(.1, -.55, 1.85) @ Rx(pi / 2), seg=44); k.lathe('gold', [(.88, .4), (.88, .46)], M=T(.1, -.55, 1.85) @ Rx(pi / 2), seg=44); k.lathe('red', [(.14, 0), (.14, .1)], 1.05, 0, 2.9, 20); k.box('litw', -1.05, -.61, 2.45, .5, .04, .25, .02); [k.tube('woodd', [(0, 0, 1.05), (a, b, 0)], .07, 8) for a, b in ((-1.2, -.7), (1.2, -.7), (0, 1.3))]
    with k.at(2.5, -.6, 0, rz=.3): k.box('dark', 0, 0, .1, 2.5, .16, 1.6, .03, ); [k.box('white', -1.0 + i * .5, -.09, 1.4, .25, .02, .28) for i in range(5)]; [k.box('white', 0, -.09, .45 + i * .36, 2.2, .02, .025) for i in range(3)]; k.push(T(-1.2, 0, 1.78) @ Ry(-.32)); k.box('dark', 1.25, 0, 0, 2.5, .16, .3, .03); [k.box('white', .25 + i * .5, -.09, .01, .25, .02, .28) for i in range(5)]; k.pop()
    with k.at(.6, -2.9, 0, rz=-.2): k.lathe('woodl', [(1.35, 0), (1.4, .05), (1.35, .12)], seg=48, M=S(1.15, .85, 1)); [k.blob(m, 1.0 * math.cos(a), .72 * math.sin(a), .13, .22, i, .15, 3, .5) for i, (a, m) in enumerate(((.4, 'red'), (1.2, 'yellow'), (2.0, 'blue'), (2.8, 'green'), (3.6, 'white')))]
    for x, y, r, m in ((-3.2, -2.0, .5, 'yellow'), (-2.6, -2.7, .8, 'red')):
        with k.push(T(x, y, .15) @ Rz(r) @ Ry(pi / 2)): k.lathe(m, [(.14, 0), (.14, 2.0)], seg=6, smooth=False); k.lathe('woodl', [(.14, 2.0), (.04, 2.35)], seg=6, smooth=False); k.lathe('dark', [(.04, 2.35), (.001, 2.45)], seg=6); k.lathe('steel', [(.145, -.2), (.145, 0)], seg=12); k.lathe('blush', [(.12, -.4), (.14, -.35), (.14, -.2)], seg=12)
def law(k):
    k.lathe('gold', [(1.15, 0), (1.15, .12), (.85, .2), (.5, .32), (.22, .5), (.14, .8), (.12, 3.8), (.22, 3.9), (.12, 4.05), (.24, 4.3), (.001, 4.6)], -.6, .5, 0, 40)
    A = .09; b = lambda t: (-.6 + t * 2.3 * math.cos(A), .5, 4.0 + t * 2.3 * math.sin(A) + .22 * (1 - abs(t)) ** .6); k.tube('gold', [b(i / 12 - 1) for i in range(25)], .085, 10)
    for t in (-1, 1):
        x, y, z = b(t); [k.tube('gold', [(x, y, z), (x + .95 * math.cos(a), y + .95 * math.sin(a), z - 2.0)], .018, 5) for a in (.5, 2.6, 4.7)]; k.lathe('gold', [(.001, -.42), (.45, -.36), (.8, -.2), (1.0, .02), (.95, .02), (.76, -.15), (.42, -.3), (.001, -.35)], x, y, z - 2.0, 40)
    with k.push(T(2.4, -1.9, 0) @ Rz(-.5)): k.lathe('wood', [(.95, 0), (1.0, .08), (1.0, .28), (.9, .38), (.82, .4)], seg=40); k.push(T(0, 0, .98) @ Ry(.12)); k.lathe('wood', [(.5, -.8), (.55, -.7), (.55, -.45), (.44, -.38), (.44, .38), (.55, .45), (.55, .7), (.5, .8)], M=Rx(pi / 2), seg=32); k.lathe('gold', [(.455, -.12), (.455, .12)], M=Rx(pi / 2), seg=32); k.tube('wood', [(.3, 0, 0), (3.0, 0, .1)], lambda t: .11 + .07 * abs(math.sin(t * 5)), 12); k.pop()
    closedbook(k, 'green', 2.4, 3.1, .6, -3.0, -1.9, 0, .5); closedbook(k, 'wine', 2.1, 2.8, .5, -2.95, -1.85, .6, .25)
def pathway(k):
    """a globe with three flight paths out of Georgia"""
    r = 2.5; c = (0, .3, 3.3); k.lathe('gold', [(1.3, 0), (1.3, .12), (.5, .25), (.16, .5), (.14, .8)], 0, .3, 0, 40); k.tube('gold', [(c[0] + 2.85 * math.sin(a), c[1], c[2] + 2.85 * math.cos(a)) for a in [-.2 + (pi + .4) * i / 40 for i in range(41)]], .08, 8); V, F = ICO[4]
    k.add([tuple(r * x + y for x, y in zip(v, c)) for v in V], F, 'globesea', smooth=True)
    def P(lon, lat, h=1.0): lo, la = math.radians(lon - 80), math.radians(lat); return Vector((c[0] + r * h * math.cos(la) * math.sin(lo), c[1] - r * h * math.cos(la) * math.cos(lo), c[2] + r * h * math.sin(la)))
    # raised dots for land: simple outlines of the continents
    land = [[(-10, 36), (0, 50), (10, 58), (30, 70), (60, 72), (100, 76), (140, 72), (178, 66), (160, 60), (140, 52), (135, 44), (122, 38), (120, 24), (108, 18), (108, 10), (100, 14), (98, 8), (94, 18), (80, 8), (74, 18), (66, 25), (58, 26), (56, 18), (44, 12), (36, 30), (34, 36), (26, 38), (18, 41), (8, 43), (-2, 36)], [(-16, 14), (-16, 28), (-6, 35), (10, 37), (32, 31), (43, 11), (51, 11), (40, -6), (40, -16), (32, -28), (20, -35), (13, -20), (9, 3), (-8, 5)], [(114, -22), (130, -12), (142, -11), (153, -27), (146, -38), (135, -34), (116, -34)], [(-165, 62), (-125, 70), (-80, 72), (-56, 52), (-70, 42), (-81, 28), (-97, 25), (-90, 16), (-80, 8), (-105, 20), (-122, 36), (-130, 54)], [(-80, 8), (-50, 0), (-35, -8), (-48, -28), (-68, -54), (-74, -40), (-70, -18), (-81, -4)], [(68, 24), (88, 24), (80, 8), (74, 16)]]
    def inside(p, L):
        x, y = p; r_ = False; j = len(L) - 1
        for i in range(len(L)):
            if (L[i][1] > y) != (L[j][1] > y) and x < (L[j][0] - L[i][0]) * (y - L[i][1]) / (L[j][1] - L[i][1]) + L[i][0]: r_ = not r_
            j = i
        return r_
    for la in range(-56, 78, 3):
        n = int(120 * math.cos(math.radians(la)))
        for i in range(n):
            lo = -180 + 360 * i / n
            if any(inside((lo, la), L) for L in land): p = P(lo, la, 1.0); d = (p - Vector(c)).normalized(); k.lathe('gold', [(.044, -.02), (.044, .03)], M=T(*p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), seg=7)
    G = (44.8, 41.7)
    for lo, la, m in ((78, 21, 'yellow'), (134, -25, 'teal'), (-40, 52, 'red')):
        a, b = P(*G) - Vector(c), P(lo, la) - Vector(c); pts = [tuple(Vector(c) + a.lerp(b, t).normalized() * r * (1.01 + .42 * math.sin(pi * t))) for t in [i / 30 for i in range(31)]]; k.tube(m, pts, .04, 8); k.blob(m, *pts[-1], .1, amp=0)
        q = Vector(pts[16]); d = (Vector(pts[17]) - q).normalized(); k.push(T(*q) @ d.to_track_quat('X', 'Z').to_matrix().to_4x4()); paperplane(k, .26); k.pop()
    p = P(*G); d = (p - Vector(c)).normalized(); k.push(T(*p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); pin(k, .24); k.pop()
ALL = dict(medicine=medicine, engineering=engineering, business=business, aviation=aviation, arts=arts, law=law, pathway=pathway)
def mats(): palette(); studymats(); mat('heart', '#c2293a', .28, coat=.7, sub=.1); mat('sea', '#1f5f9e', .12, bump=('noise', 3, .5)); mat('lens', '#1a1440', .03, coat=1, spec=1); mat('globesea', '#12285e', .28, coat=.4); mat('blush', '#d9a08a', .85)
def light(): world('#dfe9fb', '#eef3fc', '#fff6ea', .75, '#cfd9ec'); sun('#ffe9c4', 4.0, (46, 0, -38), 4); area('#ffffff', 700, (-12, -12, 14), (0, 0, 2), 8); area('#ffd9a8', 300, (12, -9, 7), (0, 0, 2), 5)
def back(): k = K(); mat('sweep', '#dbe6fa', .6); k.grid('sweep', lambda u, v: (lerp(-50, 50, u), lerp(-40, 26, v), -.9 + 26 * sm(.62, 1, v) ** 2), 2, 60); return k.obj('sweep')
