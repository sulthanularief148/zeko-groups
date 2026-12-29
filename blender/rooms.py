"""Property scene: an apartment building that opens floor by floor."""
from kit import *
W, DP, FH = 13.0, 8.0, 2.9
def walls(k, col='white', win=True, H=FH - .28):
    k.box(col, 0, DP / 2 - .1, .2, W, .2, H); k.box(col, -W / 2 + .1, 0, .2, .2, DP, H)
    for i in range(4):  # back windows
        x = -W / 2 + 1.9 + i * 3.05; k.box('night', x, DP / 2 - .22, .95, 1.5, .04, 1.35); [k.box('dark', x + a, DP / 2 - .24, .93, .05, .06, 1.4) for a in (-.75, 0, .75)]; k.box('dark', x, DP / 2 - .24, 2.28, 1.55, .06, .05); k.box('dark', x, DP / 2 - .24, .9, 1.55, .06, .05)
def slab(k, top='woodf'):
    k.box('white', 0, 0, 0, W + .5, DP + .5, .16, .03); k.box('goldm', 0, -DP / 2 - .255, .05, W + .4, .02, .05); k.box('goldm', W / 2 + .255, 0, .05, .02, DP + .4, .05); k.box(top, 0, 0, .16, W, DP, .04)
def rail(k):
    for z in (.36, .52, .68): k.box('steel', 0, -DP / 2 + .06, z, W, .018, .018); k.box('steel', W / 2 - .06, 0, z, .018, DP, .018)
    k.box('goldm', 0, -DP / 2 + .06, .82, W, .05, .04); k.box('goldm', W / 2 - .06, 0, .82, .05, DP, .04); [k.box('dark', -W / 2 + .15 + i * 1.27, -DP / 2 + .06, .2, .03, .03, .62) for i in range(11)]; [k.box('dark', W / 2 - .06, -DP / 2 + .15 + i * 1.28, .2, .03, .03, .62) for i in range(7)]
    for x, y in ((W / 2 - .15, -DP / 2 + .15), (-W / 2 + .15, -DP / 2 + .15), (W / 2 - .15, DP / 2 - .15), (0, -DP / 2 + .15)): k.box('white', x, y, .2, .16, .16, FH - .28)
def part(k, x, y, w, d, col='white', H=FH - .28): k.box(col, x, y, .2, w, d, H)
seat = lambda k: chair(k, 0, 0, 0)
def build(sep=False):
    palette(); studymats(); mat('woodf', '#a87647', .45, vary=.12, bump=('wavey', 2.2, .12)); mat('night', '#23417e', .2, emit=.35); mat('glassy', '#9fc3dc', .1); mat('tile', '#dfe6ea', .35, vary=.03); mat('teal2', '#2d6f77', .8); mat('blush', '#d9a08a', .85); R = random.Random(8); fl = []
    at = lambda k, f, x, y, rz=0, **a: (k.st.append(k.st[-1] @ T(x, y, .2) @ Rz(rz)), f(k, **a), k.pop())
    # 0 ground: a cafe and a shop
    k = K(); slab(k, 'tile'); walls(k, 'cloth'); part(k, 1.6, 1.4, .14, 5.2); rail(k)
    k.box('teal2', -4.2, 2.2, .2, 3.8, .7, 1.05, .02); k.box('stone', -4.2, 2.15, 1.25, 4.0, .85, .07, .02); k.box('dark', -5.2, 2.2, 1.32, .8, .5, .5, .04); [k.blob('yellow', -4.0 + i * .3, 2.1, 1.4, .1, i, .2, 2) for i in range(5)]
    [k.box('woodl', -4.2, 3.6, 1.5 + i * .5, 3.4, .3, .05) for i in range(2)]; [k.cyl(['navy', 'wine', 'green', 'gold'][i % 4], -5.7 + i * .28, 3.6, 1.55 + (i % 2) * .5, .07, .28, 8) for i in range(12)]
    for x, y in ((-4.8, -.4), (-2.6, .2), (-4.4, -2.4), (-1.9, -2.2)): k.cyl('woodl', x, y, .9, .48, .05, 22); k.cyl('dark', x, y, .2, .04, .7, 8); k.cyl('dark', x, y, .2, .25, .03, 16); k.st.append(T(0, 0, .2)); [chair(k, x + .72 * math.cos(a), y + .72 * math.sin(a), a - pi / 2) for a in (.4, .4 + pi)]; k.pop(); k.lathe('white', [(.05, 0), (.07, .09)], x + .15, y, .95, 10)
    for i in range(3): pendant(k, -5.2 + i, 2.1, FH - .1, 'gold', .75)
    [k.box('woodl', 4.2, 3.55, .7 + i * .62, 3.6, .4, .05) for i in range(3)]; [k.box(R.choice(['navy', 'red', 'yellow', 'cloth', 'green', 'blush']), 2.7 + (i % 6) * .58, 3.5, .75 + (i // 6) * .62, .36, .28, R.uniform(.2, .42), .02) for i in range(18)]; k.box('woodl', 4.2, .6, .2, 2.0, 1.0, .8, .03); [k.box(R.choice(['blush', 'blue', 'cloth', 'yellow']), 3.5 + i * .45, .6, 1.0, .34, .6, .08, .02) for i in range(4)]; plant(k, 5.6, -2.8, 1.5, 3); plant(k, -5.9, -3.1, 1.3, 1); pendant(k, 3.6, .6, FH - .1, 'dark', .6); pendant(k, 4.8, .6, FH - .1, 'dark', .6)
    fl.append(k)
    # 1 living room and kitchen
    k = K(); slab(k); walls(k); part(k, 2.4, 2.4, .14, 3.2); rail(k); k.box('rug', -3.2, -.5, .2, 4.4, 3.2, .03); at(k, sofa, -3.2, 1.1, w=2.8); at(k, sofa, -5.3, -.7, pi / 2, w=1.6, m='teal2'); k.box('woodd', -3.2, -.6, .45, 1.3, .7, .05, .02); k.box('dark', -3.2, -.6, .2, .9, .4, .26); k.lathe('white', [(.12, 0), (.18, .08)], -3.3, -.6, .5, 14); at(k, tv, -.4, 3.3, w=1.7); 
    at(k, kitchen, 4.2, 3.45, w=2.4); at(k, table, 4.3, -.6, w=1.9, d=1.0); pendant(k, 3.9, -.6, FH - .1, 'gold', .8); pendant(k, 4.7, -.6, FH - .1, 'gold', .8); at(k, shelf, -5.85, 2.6, pi / 2, R=R); plant(k, -5.8, -2.9, 1.4, 2); pendant(k, -3.2, 0, FH - .1, 'white', .5); art(k, 1.2, 3.76, 1.2, .9, 1.1, 'teal2')
    fl.append(k)
    # 2 bedrooms and bath
    k = K(); slab(k); walls(k, 'cloth'); part(k, -1.9, 1.2, .14, 5.4); part(k, 2.3, 1.2, .14, 5.4); rail(k); k.box('sofa', -4.3, .9, .2, 3.4, 3.0, .03); at(k, bed, -4.3, 2.4, m='teal2'); [k.box('woodl', x, 3.3, .2, .5, .45, .5, .02) for x in (-5.65, -2.95)]; [(k.cyl('dark', x, 3.3, .7, .03, .2, 6), k.lathe('lampsh', [(.17, 0), (.11, .24)], x, 3.3, .88, 14, smooth=True)) for x in (-5.65, -2.95)]
    k.box('tile', .2, 1.2, .2, 4.0, 5.4, .02); at(k, bath, .2, 3.2); k.box('woodl', -1.35, .6, .6, .5, 1.5, .5, .02); k.box('white', -1.35, .6, 1.1, .54, 1.54, .05); k.lathe('white', [(.12, 0), (.22, .12)], -1.35, .6, 1.15, 16); k.box('pane', -1.8, .6, 1.5, .03, 1.2, .9); k.lathe('white', [(.18, 0), (.2, .38), (.26, .42)], 1.6, 1.2, .22, 16); plant(k, 1.6, 3.2, 1.2, 5)
    k.box('yellow', 4.4, .2, .2, 2.6, 2.4, .03); at(k, bed, 5.0, 2.4, w=1.2, m='blue'); at(k, desk, 3.2, 3.2, w=1.2); at(k, shelf, 2.65, .4, pi / 2, R=R, w=1.2, h=1.3); k.blob('red', 4.0, -.6, .42, .2, amp=0, sub=3); k.box('blue', 4.6, .2, .24, .3, .3, .3, .02); k.box('red', 4.9, .5, .24, .3, .3, .3, .02); art(k, -4.3, 3.76, 1.75, 1.5, .8, 'blush'); [pendant(k, x, .8, FH - .1, 'white', .5) for x in (-4.3, .2, 4.4)]; plant(k, -5.9, -2.9, 1.4, 6); fl.append(k)
    # 3 office
    k = K(); slab(k, 'conc'); walls(k); part(k, 2.2, 1.6, .06, 4.6, 'glassy'); rail(k)
    for i in range(4): at(k, desk, -5.0 + (i % 2) * 2.4 + .4, 2.7 - (i // 2) * 2.7, w=1.7)
    at(k, table, 4.4, 1.2, w=2.8, d=1.2); [at(k, seat, 3.3 + i * 1.1, 1.2 + 1.0, 0) for i in range(3)]; [at(k, seat, 3.3 + i * 1.1, 1.2 - 1.0, pi) for i in range(3)]; k.box('screen', 4.4, 3.72, 1.2, 2.0, .04, 1.1); at(k, sofa, -.1, -2.6, pi, w=2.2, m='navy'); plant(k, 1.4, 3.1, 1.6, 7); plant(k, -5.9, -2.9, 1.5, 8); at(k, shelf, .3, 3.5, R=R, w=1.8); [pendant(k, x, y, FH - .1, 'dark', .5) for x, y in ((-3.4, 2.0), (-3.4, -.6), (3.8, 1.2), (5.0, 1.2))]
    fl.append(k)
    # 4 roof garden
    k = K(); slab(k, 'conc'); k.box('woodf', -1.0, 0, .2, W - 3, DP - 1.0, .05); [k.box('steel', 0, sy * (DP / 2 - .06), .4 + i * .2, W, .02, .02) for sy in (-1, 1) for i in range(3)]; [k.box('dark', -W / 2 + .1 + i * 1.28, sy * (DP / 2 - .06), .2, .04, .04, .8) for sy in (-1, 1) for i in range(11)]; [k.box('goldm', 0, sy * (DP / 2 - .06), 1.0, W, .06, .05) for sy in (-1, 1)]; [k.box('steel', sx * (W / 2 - .06), 0, .4 + i * .2, .02, DP, .02) for sx in (-1, 1) for i in range(3)]; [k.box('goldm', sx * (W / 2 - .06), 0, 1.0, .06, DP, .05) for sx in (-1, 1)]
    k.box('white', -2.6, .9, .2, 5.4, 2.7, .42, .05); k.box('pool', -2.6, .9, .58, 5.0, 2.3, .06); [(k.box('woodl', x, -2.2, .45, .7, 1.7, .08, .03), k.box('cloth', x, -1.6, .53, .6, .45, .14, .05), k.box('woodd', x, -2.2, .25, .6, 1.4, .2)) for x in (-4.6, -3.4, -2.2)]
    k.box('white', 4.3, 1.5, .2, 3.2, 3.6, .3, .04); k.box('grass', 4.3, 1.5, .48, 3.0, 3.4, .1); [roundtree(k, R, x, y, .55, 1.5) for x, y in ((3.6, 2.4), (5.1, 1.0))]; [k.blob('leaf0', 3.2 + i * .5, .1, .7, .26, i, .5, 2) for i in range(5)]
    for sx in (-1, 1):
        for sy in (-1, 1): k.box('wood', 3.6 + sx * 1.3, -2.2 + sy * .95, .2, .12, .12, 2.3)
    [k.box('wood', 3.6, -3.2 + i * .33, 2.5, 3.0, .07, .14) for i in range(7)]; k.st.append(T(3.6, -2.0, .2)); sofa(k, 2.0, 'cloth'); k.pop(); [k.blob('lamp', 2.4 + i * .4, -3.1 + .05 * i, 2.36 - .16 * math.sin(i / 6 * pi), .045, amp=0, sub=1) for i in range(7)]
    fl.append(k)
    mat('lampsh', '#ffd9a0', .6, emit=3)
    obs = []
    for i, q in enumerate(fl): obs.append(q.obj(f'fl{i}', True) if sep else [q.obj(f'fl{i}')])
    # plot and street
    s = K(); s.lathe('grass', [(13.5, -.35), (13.6, -.2), (13.4, -.02)], seg=96); s.lathe('goldm', [(13.62, -.5), (13.7, -.42), (13.62, -.34)], seg=96); s.lathe('navy', [(12.6, -1.4), (13.6, -1.3), (13.6, -.4)], seg=96); s.box('pave', 0, 0, -.06, W + 3, DP + 3, .08, .02); s.box('pave', 0, -8.4, -.06, 4, 7, .07); 
    s.grid('asph', lambda u, v: (lambda a, r: (r * math.cos(a), r * math.sin(a), .01))(lerp(-2.55, -.59, u), lerp(9.6, 11.9, v)), 60, 1); [s.box('white', 0, 0, .012, .9, .08, .012, M=Rz(-2.45 + i * .16) @ T(0, 0, 0) @ T(10.75, 0, 0) @ Rz(pi / 2)) for i in range(12)]
    for a, m in ((-2.1, 'red'), (-1.2, 'white'), (-.85, 'navy')): s.st.append(Rz(a) @ T(10.2 if m != 'white' else 11.3, 0, .02) @ Rz(pi / 2)); car(s, m, 2.6); s.pop()
    for i in range(26):
        a = lerp(-.4, pi + .4, i / 25); r = R.uniform(9.6, 12.4); roundtree(s, R, r * math.cos(a), r * math.sin(a), -.02, R.uniform(1.6, 2.8))
    for a in (-2.6, -2.2, -1.85, -1.3, -.95, -.55): lamp(s, 9.0 * math.cos(a), 9.0 * math.sin(a), 0, 2.4, 2)
    obs.append(s.obj('plot', sep) if sep else [s.obj('plot')]); return obs
def interior(i, on=1):
    """warm ceiling light for one floor, at local height"""
    return [area('#ffd6a0', 150 * on, (x, -.3, FH - .15), (x, -.3, 0), 2.4) for x in (-4.3, 0, 4.3)] if i < 4 else []
def light(): world('#0a1534', '#2b4274', '#a7a3bf', .75, '#0a1024'); sun('#ffd2a0', 2.6, (55, 0, 38), 3); area('#9db8ff', 1300, (-24, -20, 20), (0, 0, 5), 14); area('#ffe6c8', 1300, (20, -28, 18), (0, 0, 5), 12)
def stack(obs, gap=0, pick=None):
    for i, o in enumerate(obs[:5]):
        for q in o: q.location = (0, 0, i * (FH + gap))
if __name__ == '__main__':
    o = build(); light(); scene(20, (720, 450)); stack(o, 0)
    for i in range(4):
        for l in interior(i): l.location.z += i * FH
    cam((17, -34, 14), (0, 0, 7), 34); shoot('/tmp/r0.png'); [setattr(q, 'hide_render', True) for i in (2, 3, 4) for q in o[i]]; cam((9, -17, 11.5), (0, 0, 3.4), 34); shoot('/tmp/r1.png'); [setattr(q, 'hide_render', False) for q in o[2]];  cam((9, -17, 14.5), (0, 0, 6.4), 34); shoot('/tmp/r2.png'); [setattr(q, 'hide_render', False) for q in o[4]+o[3]];  cam((12, -20, 24.5), (0, 0, 11.4), 36); shoot('/tmp/r3.png')
