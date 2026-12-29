"""Zeko modelling kit: every building, tree and prop on the site is modelled here in Blender (bpy)."""
import bpy, math, random, numpy as np
from mathutils import Matrix, Vector, noise as mn
pi = math.pi
for _o in list(bpy.data.objects):
    if _o.type == 'MESH': bpy.data.objects.remove(_o)  # Blender's default cube
def T(x=0, y=0, z=0): return Matrix.Translation((x, y, z))
def Rz(a): return Matrix.Rotation(a, 4, 'Z')
def Rx(a): return Matrix.Rotation(a, 4, 'X')
def Ry(a): return Matrix.Rotation(a, 4, 'Y')
def S(x, y=None, z=None): return Matrix.Diagonal((x, x if y is None else y, x if z is None else z, 1))
def fbm(x, y, z=0, o=5): return mn.fractal(Vector((x, y, z)), 1.0, 2.0, o)
def ridge(x, y, z=0, o=6): return mn.ridged_multi_fractal(Vector((x, y, z)), 1.0, 2.1, o, 1.0, 2.0)
def sm(a, b, x):
    t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t

# ------------------------------------------------------------------ materials
MATS = {}
def hexc(h, a=1):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c) + (a,)
def mat(name, color='#888888', rough=.6, metal=0, emit=0, bump=None, vary=0, alpha=1, trans=0, spec=.5, coat=0, sub=0, glow=0):
    if name in MATS: return name
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes.get('Principled BSDF'); I = b.inputs
    col = hexc(color); I['Base Color'].default_value = col; I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['Specular IOR Level'].default_value = spec
    if coat: I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .08
    if emit: I['Emission Color'].default_value = col; I['Emission Strength'].default_value = emit
    if trans: I['Transmission Weight'].default_value = trans; I['IOR'].default_value = 1.45
    if sub: I['Subsurface Weight'].default_value = sub; I['Subsurface Radius'].default_value = (.3, .35, .45); I['Subsurface Scale'].default_value = .2
    N = nt.nodes; L = nt.links; tc = N.new('ShaderNodeTexCoord')
    if vary:
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.3; n.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], n.inputs['Vector'])
        r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value = .3; r.inputs[2].default_value = .7; r.inputs[3].default_value = 1 - vary; r.inputs[4].default_value = 1 + vary; L.new(n.outputs[0], r.inputs[0])
        h = N.new('ShaderNodeHueSaturation'); h.inputs['Color'].default_value = col; L.new(r.outputs[0], h.inputs['Value']); L.new(h.outputs[0], I['Base Color'])
    if glow:  # rooms are brighter near the ceiling lamp and differ from window to window
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.1; n.inputs['Detail'].default_value = 3; L.new(tc.outputs['Object'], n.inputs['Vector'])
        r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value = .35; r.inputs[2].default_value = .65; r.inputs[3].default_value = emit * .35; r.inputs[4].default_value = emit * 1.5; L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], I['Emission Strength'])
    if bump:
        kind, scale, strength = bump
        if kind == 'noise': n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 8
        else: n = N.new('ShaderNodeTexWave'); n.inputs['Scale'].default_value = scale; n.bands_direction = {'wavex': 'X', 'wavey': 'Y', 'wavez': 'Z'}[kind]
        L.new(tc.outputs['Object'], n.inputs['Vector']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = .08
        L.new(n.outputs[0] if kind == 'noise' else n.outputs['Fac'] if 'Fac' in n.outputs else n.outputs[1], bp.inputs['Height']); L.new(bp.outputs[0], I['Normal'])
    MATS[name] = m; return name
def palette():
    for i, c in enumerate(['#e9cfa6', '#dba57e', '#efe3cf', '#c98f72', '#b9cbc9', '#e7bd8f', '#d8c3b2']): mat(f'wall{i}', c, .85, bump=('noise', 9, .15), vary=.1)
    for i, c in enumerate(['#a34a2e', '#8d3f2a', '#b75c39']): mat(f'roof{i}', c, .75, bump=('wavex', 3.2, .5), vary=.18)
    mat('stone', '#b7a184', .9, bump=('noise', 6, .4), vary=.2); mat('sand', '#d9b077', .85, bump=('noise', 8, .25), vary=.12); mat('fort', '#ae8558', .95, bump=('noise', 4, .6), vary=.25)
    mat('slate', '#6b7780', .6, vary=.1); mat('wood', '#7a4a26', .6, bump=('wavez', 4, .15), vary=.2); mat('woodl', '#b07d4b', .55, vary=.18); mat('woodd', '#3b2417', .5, vary=.15)
    mat('dark', '#1b2130', .5); mat('pane', '#152740', .12, spec=.8); mat('lit', '#ff9d3c', .5, emit=3.4, glow=1); mat('litw', '#ffaa55', .5, emit=1.5, glow=1); mat('lamp', '#ffb65c', .5, emit=26)
    mat('gold', '#e9ae49', .22, 1); mat('goldm', '#dca346', .38, 1); mat('steel', '#c9d6de', .3, .9); mat('teal', '#6fd6e0', .3, emit=2.2); mat('white', '#f3f1ec', .6); mat('conc', '#d6d6d2', .7, bump=('noise', 10, .1), vary=.05)
    mat('snow', '#f4f8ff', .7, bump=('noise', 3, .35), sub=.12); mat('rock', '#57606f', .92, bump=('noise', 5, 1.0), vary=.35); mat('soil', '#6b4c36', .95, bump=('noise', 6, .9), vary=.3)
    alp(); fallmat()
    mat('grass', '#5b7a42', .95, bump=('noise', 14, .8), vary=.25); mat('leaf0', '#4d7a3f', .8, bump=('noise', 10, .9), vary=.3); mat('leaf1', '#6d8f47', .8, bump=('noise', 10, .9), vary=.3); mat('cyp', '#2f5a3c', .85, bump=('noise', 12, .9), vary=.25); mat('pine', '#214a3c', .85, bump=('noise', 12, .8), vary=.25)
    mat('water', '#1c5a6b', .08, spec=.9, bump=('noise', 5, .25)); mat('asph', '#2f3440', .85, bump=('noise', 20, .2)); mat('pave', '#a9a59c', .8, bump=('noise', 12, .2), vary=.1)
    mat('red', '#c23b32', .3, coat=.6); mat('navy', '#142a5c', .45, coat=.3, vary=.06); mat('blue', '#3d8fd6', .35, coat=.5); mat('yellow', '#f0b23a', .4, coat=.4); mat('page', '#f3ead7', .8, bump=('wavez', 30, .12)); mat('cloth', '#dfe4ea', .9); mat('sofa', '#6f86a8', .95, bump=('noise', 40, .2)); mat('sofa2', '#c98d5a', .95); mat('rug', '#a84a3c', 1, vary=.3); mat('screen', '#7fc4ff', .4, emit=2.4); mat('pool', '#35b3c9', .06, emit=.35); mat('skin', '#d9a47c', .7)

def alp(name='alp', lo=.90, hi=.97):
    """mountain: snow settles on the flat parts, rock shows on the steep ones"""
    if name in MATS: return
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; I = N.get('Principled BSDF').inputs; I['Roughness'].default_value = .85
    g = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'], sp.inputs[0]); tc = N.new('ShaderNodeTexCoord'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.6; n.inputs['Detail'].default_value = 10; L.new(tc.outputs['Object'], n.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .75; L.new(n.outputs[0], ad.inputs[0]); L.new(sp.outputs[2], ad.inputs[2]); mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = lo; mr.inputs[2].default_value = hi; L.new(ad.outputs[0], mr.inputs[0])
    n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 3.5; n2.inputs['Detail'].default_value = 9; L.new(tc.outputs['Object'], n2.inputs['Vector']); cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .32; cr.color_ramp.elements[0].color = hexc('#232a38'); cr.color_ramp.elements[1].position = .7; cr.color_ramp.elements[1].color = hexc('#7d8797'); L.new(n2.outputs[0], cr.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mr.outputs[0], mx.inputs['Factor']); L.new(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = hexc('#f3f7ff'); L.new(mx.outputs[2], I['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .8; bp.inputs['Distance'].default_value = .12; L.new(n2.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], I['Normal']); MATS[name] = m
def fallmat():
    m = bpy.data.materials.new('fall'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; I = N.get('Principled BSDF').inputs; I['Base Color'].default_value = hexc('#e4f3fb'); I['Roughness'].default_value = .4; I['Emission Color'].default_value = hexc('#9fd0ea'); I['Emission Strength'].default_value = .25
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (6, 6, .5); n = N.new('ShaderNodeTexNoise'); n.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], n.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value = .42; r.inputs[2].default_value = .62; L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], I['Alpha']); MATS['fall'] = m

# ------------------------------------------------------------------ mesh accumulator
FINE = .3
class K:
    def __init__(s): s.v = []; s.f = []; s.m = []; s.sm = []; s.names = []; s.n = 0; s.fine = []; s.ff = False; s.st = [Matrix.Identity(4)]
    def push(s, M): s.st.append(s.st[-1] @ M); return s
    def pop(s): s.st.pop()
    def __enter__(s): return s
    def __exit__(s, *a): s.pop()
    def at(s, *a, rz=0, sc=1): return s.push(T(*a) @ Rz(rz) @ S(sc))
    def mid(s, m):
        if m not in s.names: s.names.append(m)
        return s.names.index(m)
    def add(s, vs, fs, m, M=None, smooth=False):
        X = s.st[-1] @ M if M is not None else s.st[-1]; A = np.array(X); V = np.asarray(vs, float); V = V @ A[:3, :3].T + A[:3, 3]
        s.v.append(V); o = s.n; flip = np.linalg.det(A[:3, :3]) < 0
        s.f += [tuple(o + i for i in (reversed(f) if flip else f)) for f in fs]; k = s.mid(m); s.m += [k] * len(fs); s.sm += [smooth] * len(fs); s.n += len(V); ex = sorted(np.ptp(V, axis=0)); s.fine += [s.ff or ex[1] < FINE or len(fs) > 40 and ex[2] < 1.2] * len(fs)
    # box: x,y centre, z base
    def box(s, m, x, y, z, w, d, h, c=0, rz=0, M=None):
        X = T(x, y, z + h / 2) @ Rz(rz); X = M @ X if M is not None else X; a, b, e = w / 2, d / 2, h / 2
        if c <= 0:
            vs = [(-a, -b, -e), (a, -b, -e), (a, b, -e), (-a, b, -e), (-a, -b, e), (a, -b, e), (a, b, e), (-a, b, e)]
            return s.add(vs, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, X)
        c = min(c, a * .9, b * .9, e * .9); vs = []; ix = {}
        for i, sx in enumerate((-1, 1)):
            for j, sy in enumerate((-1, 1)):
                for k, sz in enumerate((-1, 1)):
                    for ax in range(3):
                        p = [sx * (a - c), sy * (b - c), sz * (e - c)]; p[ax] = (sx * a, sy * b, sz * e)[ax]; ix[(i, j, k, ax)] = len(vs); vs.append(tuple(p))
        F = []
        for ax in range(3):
            for q in (0, 1):
                o = [i for i in range(3) if i != ax]; loop = []
                for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)): t = [0] * 3; t[ax] = q; t[o[0]] = u; t[o[1]] = v; loop.append(ix[(*t, ax)])
                F.append(loop)
            o = [i for i in range(3) if i != ax]
            for u in (0, 1):
                for v in (0, 1):
                    t0 = [0] * 3; t0[o[0]] = u; t0[o[1]] = v; t1 = t0[:]; t1[ax] = 1; F.append([ix[(*t0, o[0])], ix[(*t1, o[0])], ix[(*t1, o[1])], ix[(*t0, o[1])]])
        for i in (0, 1):
            for j in (0, 1):
                for k in (0, 1): F.append([ix[(i, j, k, 0)], ix[(i, j, k, 1)], ix[(i, j, k, 2)]])
        V = np.array(vs); G = []
        for f in F:
            n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); G.append(tuple(f if n @ V[f].mean(0) > 0 else f[::-1]))
        s.add(vs, G, m, X)
    def lathe(s, m, prof, x=0, y=0, z=0, seg=16, M=None, smooth=True, rz=0):
        vs = []; F = []
        for r, h in prof:
            for i in range(seg): a = 2 * pi * i / seg + rz; vs.append((r * math.cos(a), r * math.sin(a), h))
        for j in range(len(prof) - 1):
            for i in range(seg): q = (i + 1) % seg; F.append((j * seg + i, j * seg + q, (j + 1) * seg + q, (j + 1) * seg + i))
        if prof[0][0] > .001: F.append(tuple(range(seg - 1, -1, -1)))
        if prof[-1][0] > .001: F.append(tuple((len(prof) - 1) * seg + i for i in range(seg)))
        X = T(x, y, z); s.add(vs, F, m, M @ X if M is not None else X, smooth)
    def cyl(s, m, x, y, z, r, h, seg=12, r2=None, M=None, smooth=True): s.lathe(m, [(r, 0), (r if r2 is None else max(r2, .0011), h)], x, y, z, seg, M, smooth)
    def gable(s, m, x, y, z, w, d, h, rz=0, over=0, M=None):
        a, b = w / 2 + over, d / 2 + over; vs = [(-a, -b, 0), (a, -b, 0), (0, -b, h), (-a, b, 0), (a, b, 0), (0, b, h)]; X = T(x, y, z) @ Rz(rz)
        s.add(vs, [(0, 1, 2), (4, 3, 5), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)], m, M @ X if M is not None else X)
    def hip(s, m, x, y, z, w, d, h, over=.15):
        a, b = w / 2 + over, d / 2 + over; r = max(0, a - b), max(0, b - a); t = .1; vs = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, -b, t), (a, -b, t), (a, b, t), (-a, b, t), (-r[0], -r[1], h + t), (r[0], r[1], h + t)]
        F = [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]; F += [(4, 5, 9, 8), (5, 6, 9), (6, 7, 8, 9), (7, 4, 8)] if a >= b else [(4, 5, 8), (5, 6, 9, 8), (6, 7, 9), (7, 4, 8, 9)]; s.add(vs, F, m, T(x, y, z))
    def prism(s, m, pts, depth, M=None, c=0):
        """polygon in XZ (counter-clockwise seen from -Y), extruded along Y, chamfered rims"""
        n = len(pts); P = np.array(pts, float); D = depth / 2
        def inset(q):
            out = []
            for i in range(n):
                a, b, e = P[i - 1], P[i], P[(i + 1) % n]; u = (b - a) / np.linalg.norm(b - a); v = (e - b) / np.linalg.norm(e - b); nu = np.array([-u[1], u[0]]); nv = np.array([-v[1], v[0]]); k = (nu + nv); k = k / (1 + nu @ nv); out.append(b + k * q)
            return out
        rings = [(inset(c), -D), (P, -D + c), (P, D - c), (inset(c), D)] if c else [(P, -D), (P, D)]
        vs = [(p[0], y, p[1]) for r, y in rings for p in r]; F = [tuple(range(n)), tuple((len(rings) - 1) * n + i for i in range(n - 1, -1, -1))]
        for j in range(len(rings) - 1):
            for i in range(n): q = (i + 1) % n; F.append((j * n + i, (j + 1) * n + i, (j + 1) * n + q, j * n + q))
        s.add(vs, F, m, M)
    def tube(s, m, pts, r, seg=6, M=None):
        P = [Vector(p) for p in pts]; vs = []; F = []; up = Vector((0, 0, 1)); n = len(P)
        for i, p in enumerate(P):
            d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); a = d.cross(up if abs(d.z) < .95 else Vector((1, 0, 0))).normalized(); b = a.cross(d); rr = r(i / (n - 1)) if callable(r) else r
            for k in range(seg): t = 2 * pi * k / seg; vs.append(tuple(p + (a * math.cos(t) + b * math.sin(t)) * rr))
        for i in range(n - 1):
            for k in range(seg): q = (k + 1) % seg; F.append((i * seg + k, i * seg + q, (i + 1) * seg + q, (i + 1) * seg + k))
        F += [tuple(range(seg - 1, -1, -1)), tuple((n - 1) * seg + k for k in range(seg))]; s.add(vs, F, m, M, True)
    def grid(s, m, fn, nx, ny, smooth=True, M=None, mf=None):
        """fn(u,v)->(x,y,z); mf(i,j,centre,normal)->material name (optional)"""
        V = [fn(i / nx, j / ny) for j in range(ny + 1) for i in range(nx + 1)]; w = nx + 1; Q = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(ny) for i in range(nx)]
        if not mf: return s.add(V, Q, m, M, smooth)
        A = np.array(V); by = {}
        for q in Q: n = np.cross(A[q[1]] - A[q[0]], A[q[3]] - A[q[0]]); n = n / (np.linalg.norm(n) + 1e-9); by.setdefault(mf(A[list(q)].mean(0), n), []).append(q)
        for k, q in by.items():
            u = sorted({i for f in q for i in f}); r = {a: b for b, a in enumerate(u)}; s.add(A[u], [tuple(r[i] for i in f) for f in q], k, M, smooth)
    def blob(s, m, x, y, z, r, seed=0, amp=.25, sub=2, sz=1):
        V, F = ICO[sub]; o = Vector((seed * 3.1, seed * 1.7, seed)); vs = [tuple(Vector(v) * (r * (1 + amp * mn.noise(Vector(v) * 2.2 + o)))) for v in V]; s.add([(a, b, c * sz) for a, b, c in vs], F, m, T(x, y, z), True)
    def obj(s, name, split=False):
        """turn the accumulated geometry into Blender objects; split=True gives <name>_big (texture bake) and <name>_fine (vertex bake)"""
        V = np.concatenate(s.v); out = []; F = np.array(s.fine)
        for tag, keep in ((('_big', ~F), ('_fine', F)) if split else (('', np.ones(len(s.f), bool)),)):
            ids = np.nonzero(keep)[0]
            if not len(ids): continue
            fs = [s.f[i] for i in ids]; u = np.unique(np.fromiter((i for f in fs for i in f), int)); r = np.zeros(len(V), int); r[u] = np.arange(len(u))
            me = bpy.data.meshes.new(name + tag); me.from_pydata(V[u].tolist(), [], [[int(r[i]) for i in f] for f in fs])
            for q in s.names: me.materials.append(MATS[q])
            me.polygons.foreach_set('material_index', np.array(s.m)[ids]); me.polygons.foreach_set('use_smooth', np.array(s.sm)[ids]); me.update(); o = bpy.data.objects.new(name + tag, me); bpy.context.scene.collection.objects.link(o); print(name + tag, 'tris', sum(len(f) - 2 for f in fs), flush=True); out.append(o)
        return out if split else out[0]
def _ico(n):
    import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=n, radius=1); b.verts.ensure_lookup_table(); r = [tuple(v.co) for v in b.verts], [tuple(v.index for v in f.verts) for f in b.faces]; b.free(); return r
ICO = {i: _ico(i) for i in (1, 2, 3, 4)}

# ------------------------------------------------------------------ parts
def window(k, x, y, z, w, h, lit, frame='white', rz=0, sill=True, arch=False, bars=True):
    """a framed window on a wall whose outward direction is -Y before rotation"""
    with k.at(x, y, z, rz=rz):
        t = .05; k.box('lit' if lit else 'pane', 0, .01, 0, w, .04, h)
        for sx in (-1, 1): k.box(frame, sx * (w / 2), -.02, -t / 2, t, .08, h + t)
        k.box(frame, 0, -.02, h - t / 2, w + t, .08, t); k.box(frame, 0, -.045, -t, w + .14 if sill else w, .12, t)
        if bars: k.box(frame, 0, -.02, 0, t * .5, .05, h); k.box(frame, 0, -.02, h * .62, w, .05, t * .5)
        if arch: k.lathe(frame, [(w / 2 + .02, 0), (w / 2 + .02, .07)], 0, 0, 0, 14, T(0, .02, h) @ Rx(pi / 2), False)
def balcony(k, w, d, h, style='wood', arches=True):
    """Tbilisi carved balcony: origin at wall, projects to -Y, floor at z=0"""
    m = style; k.box(m, 0, -d / 2, -.08, w, d, .08); n = max(3, round(w / .55)); 
    for i in range(n + 1):
        x = -w / 2 + .04 + i * (w - .08) / n; k.box(m, x, -d + .04, 0, .055, .055, h)
        if arches and i < n:
            c = (w - .08) / n; a = [(x + c / 2 + math.cos(t) * c * .46, -d + .04, h - .24 + math.sin(t) * .2) for t in [pi * j / 6 for j in range(7)]]; k.tube(m, a, .018, 4)
    k.box(m, 0, -d + .04, h - .05, w, .09, .07); k.box(m, 0, -d + .04, .4, w, .07, .045); k.box(m, 0, -d + .04, .06, w, .04, .03)
    for i in range(int(w / .12)): k.box(m, -w / 2 + .08 + i * .12, -d + .04, .07, .025, .025, .34)
    for sx in (-1, 1): k.box(m, sx * (w / 2 - .03), -d / 2, .4, .045, d, .045); k.tube(m, [(sx * w * .38, 0, -.5), (sx * w * .38, -d * .5, -.32), (sx * w * .38, -d * .85, -.08)], .03, 4)
def house(k, R, w=2.2, d=1.9, fl=2, wall=None, bal=True, lit=.55):
    """Old Tbilisi house, front to -Y"""
    fh = .95; wall = wall or f'wall{R.randrange(7)}'; H = fl * fh + .2; k.box('stone', 0, 0, -1.2, w + .08, d + .08, 1.42); k.box(wall, 0, 0, .2, w, d, H - .2); k.box('white', 0, 0, H - .06, w + .14, d + .14, .1, .02)
    k.hip(f'roof{R.randrange(3)}', 0, 0, H + .04, w, d, .5 + R.random() * .3, .2); k.box('stone', w * .25, d * .15, H + .2, .2, .2, .75); k.box(wall, w * .25, d * .15, H + .95, .26, .26, .05)
    nx = max(2, round(w / .75)); b = 0
    for f in range(fl):
        z = .2 + f * fh; bf = bal and f >= 1 and (f == 1 or R.random() < .6)
        for i in range(nx):
            x = -w / 2 + (i + .5) * w / nx
            if f == 0 and i == nx // 2: k.box('wood', x, -d / 2 - .01, .02, .4, .08, .72); k.box('stone', x, -d / 2 - .12, -.05, .56, .26, .1); continue
            window(k, x, -d / 2, z + .24, .34, .5, R.random() < lit, 'wood' if bf else 'white')
        if bf:
            with k.at(0, -d / 2, z + .06): balcony(k, w * (.96 if R.random() < .6 else .6), .5, .82, 'woodl' if R.random() < .35 else 'wood')
        for sx, rz in ((-1, -pi / 2), (1, pi / 2)):
            for j in range(2): window(k, sx * w / 2, -d / 4 + j * d / 2, z + .24, .32, .48, R.random() < lit, rz=rz)
        window(k, 0, d / 2, z + .24, .34, .5, R.random() < lit, rz=pi)
def church(k, s=1, stone='sand', roof='slate', dome=None, big=False, seg=12):
    """Georgian cross-dome church. nave along Y"""
    dome = dome or roof
    with k.at(0, 0, 0, sc=s):
        z = 0
        if big:
            k.box(stone, 0, 0, -.6, 15.5, 19.5, .8, .1); k.box(stone, 0, 0, .2, 12.6, 16.6, 2.6, .1); k.box(stone, 0, 0, 2.7, 13, 17, .25)
            for sx in (-1, 1):
                for sy in (-1, 1): k.box(stone, sx * 4.3, sy * 5.9, 2.8, 2.4, 2.4, 1.9, .05); k.lathe(stone, [(.85, 0), (.85, 1.0), (.98, 1.05)], sx * 4.3, sy * 5.9, 4.7, 8, smooth=False); k.lathe(dome, [(1.08, 0), (.02, 1.7)], sx * 4.3, sy * 5.9, 5.75, 8, smooth=False)
                for j in range(9): k.box('dark', sx * 6.32, -6.6 + j * 1.65, .5, .06, .7, 1.7)
            for i in range(7): k.box('dark', -4.8 + i * 1.6, -8.32, .5, .7, .06, 1.7)
            z = 2.8
        H = 5.6
        with k.at(0, 0, z):
            k.box(stone, 0, 0, 0, 8.3, 10.4, H * .62); k.gable(roof, 0, 0, H * .62, 8.6, 10.6, 1.2)
            for rz, L, w in ((0, 12, 4.9), (pi / 2, 9.6, 4.9)):
                with k.at(0, 0, 0, rz=rz):
                    k.box(stone, 0, 0, 0, w, L, H, .04); k.gable(stone, 0, 0, H, w, L, 2.0); 
                    for sx in (-1, 1): a = math.atan2(2.0, w / 2); q = math.hypot(2.0, w / 2) + .3; k.box(roof, 0, 0, 0, q, L + .5, .16, M=T(sx * (w / 4 + .06), 0, H + 1.0) @ Ry(sx * a))
                    for sy, r2 in ((-1, 0), (1, pi)):
                        with k.push(Rz(r2) @ T(0, -L / 2, 0)):
                            # blind arcade: slender columns joined by arches
                            xs = [-2.0, -1.0, 1.0, 2.0]; hs = [H - 1.2, H - .3, H - .3, H - 1.2]
                            for x, h in zip(xs, hs): k.cyl(stone, x, -.06, .1, .09, h, 6); k.box(stone, x, -.08, 0, .34, .26, .22)
                            for x0, x1, h in ((-2, -1, H - 1.1), (-1, 1, H - .2), (1, 2, H - 1.1)): c = (x0 + x1) / 2; r = (x1 - x0) / 2; k.tube(stone, [(c + r * math.cos(t), -.06, h + r * .8 * math.sin(t)) for t in [pi * j / 8 for j in range(9)]], .08, 5)
                            k.box('dark', 0, -.03, 1.9, .5, .1, 2.1); k.box(stone, 0, -.07, 1.75, .8, .14, .14); k.tube(stone, [(.38 * math.cos(t), -.08, 4 + .4 * math.sin(t)) for t in [pi * j / 8 for j in range(9)]], .07, 5)
                            if r2 == 0: k.box('woodd', 0, -.05, .1, .95, .12, 1.45); k.box(stone, 0, -.3, -.02, 1.6, .6, .14)
            D = 3.9; z0 = H + 1.3; k.box(stone, 0, 0, H - .2, 4.7, 4.7, 1.7, .1); k.lathe(stone, [(2.35, 0), (2.35, .3), (2.15, .35), (2.15, D), (2.35, D + .08), (2.5, D + .3)], 0, 0, z0, seg, smooth=False)
            for i in range(seg):
                a = 2 * pi * (i + .5) / seg; Q = Rz(a) @ T(2.1, 0, 0); k.box('lit' if i % 3 == 0 else 'dark', 0, 0, z0 + .9, .1, .42, 2.0, M=Q); k.cyl(stone, 0, 0, z0 + .35, .1, D - .4, 5, M=Rz(2 * pi * i / seg) @ T(2.2, 0, 0)); k.tube(stone, [(0, .5 * math.cos(t), z0 + 2.95 + .42 * math.sin(t)) for t in [pi * j / 6 for j in range(7)]], .06, 4, M=Rz(a) @ T(2.18, 0, 0))
            zc = z0 + D + .3; k.lathe(dome, [(2.62, 0), (2.55, .12), (.12, 4.3)], 0, 0, zc, seg, smooth=False)
            for i in range(seg): a = 2 * pi * i / seg; k.tube(dome, [(2.6 * math.cos(a), 2.6 * math.sin(a), zc + .1), (.1 * math.cos(a), .1 * math.sin(a), zc + 4.3)], .05, 4)
            k.blob('gold', 0, 0, zc + 4.4, .24, amp=0); k.box('gold', 0, 0, zc + 4.4, .11, .11, 1.7); k.box('gold', 0, 0, zc + 5.35, .95, .11, .11)
def fort(k, pts, zf, h=2.6):
    prev = None
    for i, (x, y) in enumerate(pts):
        z = zf(x, y); r = .85 if i % 2 == 0 else .65; q = h + (1.0 if i % 2 == 0 else .3); k.lathe('fort', [(r * 1.12, -1.5), (r, .3), (r * .96, q), (r * 1.1, q + .06), (r * 1.1, q + .22)], x, y, z, 14, smooth=False)
        for j in range(8): a = 2 * pi * j / 8; k.box('fort', math.cos(a) * r * .96, math.sin(a) * r * .96, q + .2, .3, .3, .32, M=T(x, y, z))
        k.box('dark', 0, -r * .98, q * .55, .14, .1, .42, M=T(x, y, z)); 
        if prev:
            X, Y, Z = prev; L = math.hypot(x - X, y - Y); a = math.atan2(y - Y, x - X); zz = min(z, Z); 
            with k.push(T((x + X) / 2, (y + Y) / 2, zz) @ Rz(a)):
                k.box('fort', 0, 0, -1.5, L, .42, h * .72 + 1.5); 
                for j in range(int(L / .42)): k.box('fort', -L / 2 + .25 + j * .42, -.13, h * .72, .24, .16, .26)
        prev = (x, y, z)
def bridge(k, L=9.0, W=1.9):
    """Bridge of Peace, along X, deck at z=0"""
    N, C = 26, 8
    def P(i, j):
        u = i / N * 2 - 1; a = j / C * 2 - 1; w = W * .62 * (1 - .5 * abs(u) ** 2.2); crest = .75 + 1.15 * math.cos(u * 1.3) ** 1.4; eave = .28 + .55 * max(0, math.cos(u * 2.9)) ; t = 1 - abs(a) ** 2.1; return (u * L / 2, a * w, lerp(eave, crest, t))
    for i in range(N + 1):
        for j in range(C + 1):
            if i < N and j in (0, C): k.tube('steel', [P(i, j), P(i + 1, j)], .045, 5)
            if i < N and j < C: k.tube('steel', [P(i, j), P(i + 1, j + 1)], .014, 3); k.tube('steel', [P(i + 1, j), P(i, j + 1)], .014, 3)
    for i in range(N):
        for j in (0, C): q = P(i, j); k.box('teal', q[0], q[1], q[2] - .02, .05, .05, .05)
    k.box('conc', 0, 0, -.14, L * 1.12, W * .62, .12, .02)
    for sy in (-1, 1):
        k.box('steel', 0, sy * W * .3, .3, L * 1.1, .025, .025); k.box('teal', 0, sy * W * .3, -.02, L * 1.08, .02, .02)
        for i in range(44): k.box('steel', -L * .54 + i * L * 1.08 / 43, sy * W * .3, -.02, .018, .018, .32)
        for sx in (-1, 1): k.tube('steel', [(sx * L * .4, sy * W * .32, -.9), (sx * L * .43, sy * W * .5, .5)], .09, 8)
def roundtree(k, R, x, y, z, s=1):
    k.cyl('woodd', x, y, z - .1, .06 * s, .7 * s, 6, .04 * s)
    for i in range(3): a = R.random() * 6.28; k.blob(f'leaf{R.randrange(2)}', x + math.cos(a) * .2 * s * (i > 0), y + math.sin(a) * .2 * s * (i > 0), z + (.85 + i * .16) * s, (.42 - i * .07) * s, R.random() * 99, .5, 2)
def cypress(k, R, x, y, z, s=1): k.cyl('woodd', x, y, z - .1, .04 * s, .3 * s, 5); k.lathe('cyp', [(.05, .1), (.2, .3), (.24, .7), (.19, 1.3), (.1, 1.8), (.001, 2.2)], x, y, z, 9, S(1) if s == 1 else T(x, y, z) @ S(s) @ T(-x, -y, -z))
def pine(k, R, x, y, z, s=1, snow=True):
    r = R.random() * 6; ff, k.ff = k.ff, True
    with k.push(T(x, y, z) @ Rz(r) @ S(s)):
        k.cyl('woodd', 0, 0, -.2, .06, .5, 5)
        for i, (h, q) in enumerate(((.22, .52), (.55, .44), (.88, .35), (1.18, .25), (1.45, .15))):
            n = 9; vs = [(0, 0, h + .55 - i * .03)]; 
            for j in range(n * 2): a = pi * j / n + i; rr = q * (1 if j % 2 else .72); vs.append((rr * math.cos(a), rr * math.sin(a), h - (.07 if j % 2 else 0)))
            k.add(vs, [(0, 1 + j, 1 + (j + 1) % (2 * n)) for j in range(2 * n)] + [tuple(range(2 * n, 0, -1))], 'pine')
            if snow:
                vs = [(0, 0, h + .59 - i * .03)]
                for j in range(n * 2): a = pi * j / n + i; rr = q * (.74 if j % 2 else .5); vs.append((rr * math.cos(a), rr * math.sin(a), h + .16 - .02 * i))
                k.add(vs, [(0, 1 + j, 1 + (j + 1) % (2 * n)) for j in range(2 * n)], 'snow')
    k.ff = ff
LAMPS = []
def lamp(k, x, y, z, h=1.1, big=1): p = k.st[-1] @ Vector((x, y, z + h)); LAMPS.append([round(q, 2) for q in p]); k.cyl('dark', x, y, z, .022, h, 5); k.blob('lamp', x, y, z + h, .055 * big, amp=0, sub=1); k.box('dark', x, y, z + h + .05 * big, .1, .1, .02)
def cabin(k, m='red'):
    """gondola, hangs from the origin"""
    k.box('dark', 0, 0, -.05, .5, .1, .1); k.box('dark', 0, 0, -.62, .05, .05, .6); k.box(m, 0, 0, -1.42, .95, .72, .3, .08); k.box(m, 0, 0, -.72, .95, .72, .13, .05); k.box('lit', 0, 0, -1.14, .78, .56, .42); k.box('pane', 0, 0, -1.13, .9, .3, .4)
    for sx in (-1, 1):
        for sy in (-1, 1): k.box(m, sx * .43, sy * .32, -1.2, .07, .07, .52)
def chalet(k, R, s=1):
    with k.at(0, 0, 0, sc=s):
        k.box('stone', 0, 0, -1, 2.4, 2, 1.5); k.box('wood', 0, 0, .5, 2.4, 2, .95); k.gable('wood', 0, 0, 1.45, 2.4, 2, 1.0)
        for i in range(7): k.box('woodd', 0, -1.01, .55 + i * .13, 2.42, .02, .02)
        for sx in (-1, 1): a = math.atan2(1.0, 1.2); k.box('snow', 0, 0, 0, 1.85, 2.7, .2, .07, M=T(sx * .68, 0, 1.98) @ Ry(sx * a)); k.box('woodd', 0, 0, 0, 1.8, 2.6, .06, M=T(sx * .66, 0, 1.86) @ Ry(sx * a))
        for x in (-.75, 0, .75): window(k, x, -1.0, .72, .42, .5, True, 'woodd')
        window(k, 0, -1.0, 1.55, .4, .42, True, 'woodd'); 
        with k.at(0, -1.0, .5): balcony(k, 2.3, .5, .5, 'woodl', False)
        k.box('stone', .6, .4, 1.9, .3, .3, 1.1); k.box('snow', .6, .4, 3.0, .34, .34, .1, .03); 
        for sy in (-.5, .5): window(k, 1.2, sy, .72, .4, .5, True, 'woodd', pi / 2)
def car(k, m, s=1):
    with k.at(0, 0, 0, sc=s): k.box(m, 0, 0, .1, .95, .42, .16, .05); k.box('pane', -.03, 0, .25, .52, .37, .15, .05); k.box(m, -.03, 0, .38, .4, .34, .03, .01); [k.lathe('dark', [(.09, -.03), (.09, .03)], 0, 0, 0, 10, T(sx * .28, sy * .2, .1) @ Rx(pi / 2)) for sx in (-1, 1) for sy in (-1, 1)]; [k.box('lamp', .48, sy * .13, .18, .02, .07, .05) for sy in (-1, 1)]; [k.box('red', -.48, sy * .13, .18, .02, .07, .05) for sy in (-1, 1)]
def person(k, m='navy', s=1, pose=0):
    with k.at(0, 0, 0, sc=s): k.lathe(m, [(.05, 0), (.09, .3), (.12, .55), (.05, .66)], 0, 0, 0, 8); k.blob('skin', 0, 0, .76, .085, amp=0, sub=1)
def boarder(k, s=1, jacket='yellow'):
    with k.at(0, 0, 0, sc=s):
        k.box('red', 0, 0, 0, 1.25, .24, .04, .02); k.tube('navy', [(-.28, 0, .05), (-.24, -.12, .32), (-.05, 0, .55)], .075, 7); k.tube('navy', [(.28, 0, .05), (.26, -.12, .32), (.05, 0, .55)], .075, 7)
        k.tube(jacket, [(0, 0, .5), (.04, -.06, .75), (.1, -.1, .98)], lambda t: .14 + .03 * t, 9); k.tube(jacket, [(.1, -.1, .95), (.42, -.2, .98), (.62, -.12, 1.12)], .055, 6); k.tube(jacket, [(.08, -.1, .95), (-.28, -.12, .92), (-.5, .02, 1.05)], .055, 6); k.blob('dark', .14, -.13, 1.16, .125, amp=0, sub=2); k.box('yellow', .16, -.245, 1.13, .16, .05, .07, .02)
def quad(k, s=1):
    with k.at(0, 0, 0, sc=s):
        for sx in (-1, 1):
            for sy in (-1, 1): k.lathe('dark', [(.2, -.12), (.27, -.08), (.27, .08), (.2, .12)], 0, 0, 0, 14, T(sx * .48, sy * .36, .27) @ Rx(pi / 2)); k.lathe('steel', [(.12, -.125), (.12, .125)], 0, 0, 0, 10, T(sx * .48, sy * .36, .27) @ Rx(pi / 2))
        k.box('dark', 0, 0, .3, 1.0, .36, .2, .05); k.box('red', .42, 0, .5, .5, .62, .12, .05); k.box('red', -.45, 0, .5, .5, .66, .1, .05); k.box('dark', -.08, 0, .55, .62, .26, .14, .05); k.box('red', .3, 0, .6, .3, .26, .16, .05); k.tube('dark', [(.3, -.3, .92), (.36, 0, .86), (.3, .3, .92)], .025, 6); k.box('lamp', .7, .14, .5, .03, .1, .07); k.box('lamp', .7, -.14, .5, .03, .1, .07)
        with k.at(-.1, 0, .62): k.tube('navy', [(0, 0, 0), (.02, 0, .3), (.08, 0, .52)], .15, 8); k.blob('dark', .1, 0, .7, .15, amp=0); [k.tube('navy', [(.05, sy * .14, .46), (.22, sy * .26, .36), (.38, sy * .26, .3)], .05, 6) for sy in (-1, 1)]; [k.tube('dark', [(0, sy * .1, .02), (.25, sy * .24, 0), (.2, sy * .27, -.28)], .065, 6) for sy in (-1, 1)]
def pin(k, s=1):
    pr = [(.001, 0)]; pr += [(.62 * math.sin(pi * t) ** .8 * (.35 + .65 * t ** .6) if t < .5 else .62 * math.cos((t - .62) * 2.6), 2.35 * t) for t in [i / 16 for i in range(1, 16)]] ; 
    prof = [(.001, 0), (.1, .22), (.28, .62), (.46, 1.0), (.58, 1.32), (.62, 1.6), (.58, 1.88), (.45, 2.1), (.25, 2.24), (.001, 2.29)]
    with k.at(0, 0, 0, sc=s): k.lathe('gold', prof, seg=28); [k.lathe('navy', [(.27, 0), (.27, .1)], 0, 0, 0, 24, T(0, sy * .52, 1.6) @ Rx(-sy * pi / 2)) for sy in (-1, 1)]

# ------------------------------------------------------------------ modern property
def villa(k, R=None):
    k.box('conc', 0, 0, -.1, 6.4, 4.4, .16, .02); k.box('conc', 1.3, .4, .06, 2.9, 2.4, 1.0, .02); k.box('litw', -1.3, .5, .1, 2.2, 1.7, .88); 
    for i in range(6): k.box('dark', -2.38 + i * .43, -.38, .06, .04, .05, .98)
    k.box('dark', -1.3, .5, .1, 2.3, 1.8, .06); k.box('sofa', -1.5, .1, .16, .8, .3, .2, .05); k.box('wood', .02, -.75, .06, .1, .5, 1.0); k.box('woodl', .55, -.83, .06, .5, .06, .86)
    k.box('white', -.2, .35, 1.06, 5.6, 3.3, .16, .02); k.box('woodl', -1.3, .55, 1.22, 2.6, 2.4, 1.0, .02); k.box('white', 1.25, .4, 1.22, 2.3, 2.0, 1.0, .02)
    for x, w in ((-1.5, 1.5), (1.25, 1.8)):
        k.box('litw', x, -.66 if x < 0 else -.61, 1.36, w, .06, .74); n = 4
        for i in range(n + 1): k.box('dark', x - w / 2 + i * w / n, -.7 if x < 0 else -.65, 1.34, .035, .05, .78)
    k.box('pane', -.2, -1.24, 1.22, 5.4, .03, .3); k.box('steel', -.2, -1.24, 1.52, 5.4, .04, .03); k.box('dark', -.15, .4, 2.22, 5.7, 3.1, .13, .02); k.box('white', 1.9, 1, 2.35, .5, .4, .4, .02)
    k.box('white', -1.7, -1.65, .02, 2.5, 1.0, .08, .02); k.box('pool', -1.7, -1.65, .06, 2.3, .82, .05); 
    for x in (-.1, .45): k.box('woodl', x, -1.65, .1, .3, .75, .06, .02); k.box('cloth', x, -1.4, .15, .28, .25, .06, .02)
    for i in range(4): k.box('conc', 1.2 + i * .0, -1.1 - i * .3, .0, .9, .22, .08)
def flats(k, R, F=7, W=5.2, D=2.8):
    fh = .92; k.box('conc', 0, 0, -.12, W + .8, D + 1, .14, .02)
    for f in range(F):
        s = max(0, f - 4) * .85; w = W - s; o = -s / 2; z = f * fh; k.box('white', o, 0, z, w + .3, D + .5, .1, .015); k.box('conc', o, .15, z + .1, w - .3, D - .6, fh - .1)
        n = 4; c = (w - .4) / n
        for i in range(n):
            x = o - w / 2 + .2 + (i + .5) * c; l = R.random() < .62; k.box('litw' if l else 'pane', x, -D / 2 + .42, z + .16, c * .74, .06, .66); k.box('dark', x, -D / 2 + .38, z + .16, .03, .05, .66); k.box('woodl' if (i + f) % 3 == 0 else 'conc', x + c / 2, -D / 2 + .22, z + .1, .12, .5, fh - .1)
            if l and R.random() < .5: k.box('cloth', x - c * .28, -D / 2 + .37, z + .18, .12, .04, .62)
            if R.random() < .4: k.box('white', x + .2, -D / 2 - .05, z + .1, .16, .16, .12); k.blob('leaf0', x + .2, -D / 2 - .05, z + .3, .12, i + f, .4, 1)
        k.box('pane', o, -D / 2 - .2, z + .1, w + .1, .02, .3); k.box('goldm', o, -D / 2 - .2, z + .4, w + .15, .035, .025)
        for sx in (-1, 1): 
            for j in range(2): k.box('litw' if R.random() < .5 else 'pane', o + sx * (w / 2 - .16), -.35 + j * .9, z + .2, .06, .5, .55)
        if f >= 4: [k.blob('leaf1', o + w / 2 + .1 + j * .28, -.6 + j * .5, z + .2, .2, j + f, .5, 1) for j in range(2)]
    k.box('white', o, 0, F * fh, w + .3, D + .5, .12, .02); k.box('conc', o, .4, F * fh + .1, .9, .8, .4, .02)
def tower(k, R, F=16, W=3.0, fh=.78, tw=.022):
    k.box('conc', 0, 0, -.12, W + 1.2, W + 1.2, .14, .02); k.box('litw', 0, 0, .02, W * .9, W * .9, .85)
    for i in range(-3, 4):
        for a in range(4): k.box('steel', i * W * .15, -W * .48, 0, .06, .06, .9, M=Rz(a * pi / 2))
    for f in range(F):
        s = 1 - f * .014; z = .92 + f * fh; Q = Rz(f * tw); k.box('white', 0, 0, z, W * s + .22, W * s + .22, .07, M=Q); n = 6
        for a in range(4):
            QQ = Q @ Rz(a * pi / 2)
            for i in range(n):
                c = W * s / n; k.box('litw' if R.random() < .32 else 'pane', -W * s / 2 + (i + .5) * c, -W * s / 2 + .03, z + .07, c * .92, .06, fh - .07, M=QQ); 
                if i: k.box('steel', -W * s / 2 + i * c, -W * s / 2 - .02, z + .07, .025, .05, fh - .07, M=QQ)
    z = .92 + F * fh; k.box('goldm', 0, 0, z, W * s + .24, W * s + .24, .14, .03, M=Rz(F * tw)); k.box('white', 0, 0, z + .14, W * .5, W * .5, .4, .03, M=Rz(F * tw)); k.cyl('steel', 0, 0, z + .5, .03, 1.6, 6); k.blob('lamp', 0, 0, z + 2.1, .06, amp=0, sub=1)

# ------------------------------------------------------------------ studio
def scene(samples=96, res=(1600, 1000), exposure=0, look='AgX - Medium High Contrast'):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.samples = samples; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 6; c.sample_clamp_indirect = 4; c.use_adaptive_sampling = True; c.adaptive_threshold = .03
    s.render.resolution_x, s.render.resolution_y = res; s.render.use_persistent_data = True
    try: s.view_settings.view_transform = 'AgX'; s.view_settings.look = look
    except Exception as e: print('VIEW', e)
    s.view_settings.exposure = exposure; return s
def world(top, mid, hor, strength=1, low=None):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; N, L = nt.nodes, nt.links; bg = N.get('Background'); tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); r = N.new('ShaderNodeValToRGB'); L.new(tc.outputs['Generated'], sp.inputs[0]); mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; L.new(sp.outputs[2], mr.inputs[0]); L.new(mr.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].position = .30; e[0].color = hexc(low or top); e[1].position = .95; e[1].color = hexc(top)
    for p, c in ((.5, hor), (.62, mid)): q = e.new(p); q.color = hexc(c)
    L.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength; return w
def sun(col, st, rot, ang=3): l = bpy.data.lights.new('sun', 'SUN'); l.color = hexc(col)[:3]; l.energy = st; l.angle = math.radians(ang); o = bpy.data.objects.new('sun', l); o.rotation_euler = [math.radians(a) for a in rot]; bpy.context.scene.collection.objects.link(o); return o
def area(col, w, loc, tgt, size=6): l = bpy.data.lights.new('a', 'AREA'); l.color = hexc(col)[:3]; l.energy = w; l.size = size; o = bpy.data.objects.new('a', l); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
def cam(loc, tgt, lens=50, f=None, focus=None):
    s = bpy.context.scene; c = s.camera or bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    if not s.camera: s.collection.objects.link(c); s.camera = c
    c.location = loc; c.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 24; c.data.lens = lens; c.data.clip_end = 2000; c.data.dof.use_dof = bool(f)
    if f: c.data.dof.aperture_fstop = f; c.data.dof.focus_distance = (Vector(focus or tgt) - Vector(loc)).length
def shoot(path, res=None, samples=None):
    import time; s = bpy.context.scene; t = time.time()
    if res: s.render.resolution_x, s.render.resolution_y = res
    if samples: s.cycles.samples = samples
    s.render.image_settings.file_format = 'PNG'; s.render.filepath = path; bpy.ops.render.render(write_still=True); print('SHOT', path, round(time.time() - t, 1), flush=True)

# ------------------------------------------------------------------ study parts
def uni(k):
    """a classical university front, facing -Y"""
    for i in range(5): k.box('stone', 0, -1.75 - (4 - i) * .14, -.02, 3.7, .5 + 0 * i, .09 * (i + 1))
    k.box('stone', 0, 0, -.6, 9.6, 3.2, 1.05, .04); k.box('ucream', 0, 0, .45, 9.2, 2.8, 2.7); k.box('white', 0, 0, 3.1, 9.6, 3.2, .16, .03); k.box('ucream', 0, 0, 3.26, 9.1, 2.7, .3); k.hip('slate', 0, 0, 3.5, 9.0, 2.6, .5, .1)
    k.box('ucream', 0, -.35, .45, 3.8, 2.9, 2.9); k.box('white', 0, -1.25, 3.3, 4.2, 1.9, .3, .03); k.gable('ucream', 0, -1.25, 3.6, 4.0, 1.7, .95); 
    for sx in (-1, 1): a = math.atan2(.95, 2.0); k.box('white', 0, 0, 0, 2.4, 2.0, .13, .02, M=T(sx * 1.02, -1.25, 4.1) @ Ry(sx * a))
    k.lathe('goldm', [(.3, 0), (.3, .06)], 0, 0, 0, 24, T(0, -2.1, 3.95) @ Rx(pi / 2)); k.box('woodd', 0, -1.81, .45, .8, .06, 1.6); k.box('goldm', .2, -1.86, 1.2, .05, .05, .25)
    for i in range(6):
        x = -1.75 + i * .7; k.lathe('white', [(.2, 0), (.2, .1), (.145, .16), (.125, 2.6), (.17, 2.68), (.2, 2.72), (.2, 2.85)], x, -2.0, .45, 14)
    for sx in (-1, 1):
        for i in range(4):
            x = sx * (2.3 + i * .66)
            for z, h in ((.75, .85), (2.0, .75)): window(k, x, -1.4, z, .34, h, (i + (z > 1)) % 3 == 0, 'white', arch=z > 1)
            k.box('white', x + sx * .33, -1.42, .45, .1, .08, 2.65)
        for j in range(3): window(k, sx * 4.6, -.8 + j * .8, 1.9, .34, .8, j == 1, rz=sx * pi / 2)
    k.lathe('white', [(.95, 0), (.95, .1), (.8, .14), (.8, .75), (.95, .8), (.95, .88)], 0, .1, 3.95, 20, smooth=False); k.lathe('gold', [(.86, 0), (.84, .25), (.7, .6), (.45, .86), (.001, 1.0)], 0, .1, 4.83, 24); k.cyl('goldm', 0, .1, 5.8, .03, .7, 6); k.box('red', .26, .1, 6.2, .5, .02, .28)
    for i in range(10): a = 2 * pi * i / 10; k.box('lit', 0, 0, 4.2, .05, .2, .4, M=T(0, .1, 0) @ Rz(a) @ T(.8, 0, 0))
def capobj(k, s=1):
    """graduation cap, brim centre at origin"""
    with k.at(0, 0, 0, sc=s):
        k.lathe('navy', [(.92, -.62), (.98, -.55), (1.0, 0)], seg=36); k.box('navy', 0, 0, 0, 3.0, 3.0, .1, .04, rz=pi / 4); k.lathe('gold', [(.11, 0), (.11, .05), (.05, .09)], 0, 0, .1, 16)
        pts = [(0, 0, .14), (.7, -.7, .13), (1.38, -1.38, .12), (1.47, -1.47, .0), (1.49, -1.49, -.55)]; k.tube('gold', pts, .028, 7); k.lathe('gold', [(.03, 0), (.09, -.1), (.07, -.18), (.13, -.75), (.001, -.75)], 1.49, -1.49, -.52, 12)
def pagez(x, W=11.2, H=1.35):
    a = min(1, abs(x) / W); return H * (1 - (1 - min(1, a / .34)) ** 2.6) * (1 - .55 * sm(.3, 1, a)) + .12
def openbook(k, W=11.2, L=8.2):
    """gutter along Y, pages to +-X; top surface follows pagez()"""
    k.box('navy', 0, 0, -.5, 2 * W + 1.0, 2 * L + .8, .26, .1)
    for sx in (-1, 1): k.box('goldm', sx * (W + .3), 0, -.235, .05, 2 * L + .3, .012); k.box('goldm', sx * W / 2, L + .2, -.235, W, .05, .012); k.box('goldm', sx * W / 2, -L - .2, -.235, W, .05, .012)
    n = 60; xs = [-W + 2 * W * i / n for i in range(n + 1)]
    k.grid('page', lambda u, v: ((u * 2 - 1) * W, (v * 2 - 1) * L, pagez((u * 2 - 1) * W)), 90, 12)
    for sy in (-1, 1): k.grid('pagee', lambda u, v: ((u * 2 - 1) * -sy * W * (1 + .012 * (1 - v)), sy * L * (1 + .01 * (1 - v)), lerp(-.24, pagez((u * 2 - 1) * W), v)), 90, 6)
    for sx in (-1, 1): k.box('pagee', sx * (W + .0), 0, -.24, .06, 2 * L, pagez(W) + .24)
def lines(k, x0, x1, y0, y1, R, step=.42):
    y = y1
    while y > y0:
        e = x1 - (R.random() < .2) * R.uniform(.3, .6) * (x1 - x0); n = 10
        for i in range(n): a = lerp(x0, e, i / n); b = lerp(x0, e, (i + 1) / n - .012); z = pagez((a + b) / 2); s = math.atan2(pagez(b) - pagez(a), b - a); k.box('ink', 0, 0, 0, abs(b - a), .07, .012, M=T((a + b) / 2, y, z) @ Ry(-s))
        y -= step
def closedbook(k, m, w, l, h, x=0, y=0, z=0, rz=0):
    with k.at(x, y, z, rz=rz):
        k.box(m, 0, 0, 0, w, l, .16, .05); k.box(m, 0, 0, h - .16, w, l, .16, .05); k.box('pagee', .1, 0, .14, w - .45, l - .4, h - .28); k.box(m, -w / 2 + .1, 0, 0, .2, l, h, .06)
        for q in (-.36, .36): k.box('goldm', -w / 2 - .005, q * l, .1, .02, .12, h - .2)
        k.box('goldm', -w / 2 - .005, 0, h * .3, .02, l * .3, h * .4)
def studymats():
    mat('ucream', '#efe2c6', .8, bump=('noise', 9, .12), vary=.05); mat('ink', '#8b8fa3', .9); mat('pagee', '#e6dac0', .9, bump=('wavez', 16, .35)); mat('wine', '#7a2032', .5, coat=.2, vary=.08); mat('green', '#1f5a4c', .5, coat=.2, vary=.08); mat('rubber', '#1c2438', .35, coat=.3); mat('paper', '#ffffff', .8); mat('ribbon', '#c23b4a', .45, coat=.2)
def paperplane(k, s=1):
    with k.at(0, 0, 0, sc=s):
        v = [(1.6, 0, .05), (-1, -.95, .12), (-1, -.14, 0), (-.9, 0, -.42), (-1, .14, 0), (-1, .95, .12)]; k.add(v, [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (2, 1, 0), (3, 2, 0), (4, 3, 0), (5, 4, 0)], 'paper')
def stetho(k, s=1):
    """stethoscope lying on the XY plane"""
    with k.at(0, 0, 0, sc=s):
        def path(f, n=60): return [f(i / n) for i in range(n + 1)]
        k.tube('rubber', path(lambda t: (1.9 * math.sin(t * 2 * pi * .92 + .2) * (1 - .25 * t), -1.2 + 2.9 * t + .9 * math.cos(t * 2 * pi * .92), .13 + .1 * math.sin(t * pi))), .12, 10)
        for sx in (-1, 1): k.tube('steel', path(lambda t: (.62 + sx * (.06 + .75 * math.sin(t * pi * .72)), 2.55 + 2.4 * t, .13 + .25 * t), 24), .06, 8); k.blob('rubber', .62 + sx * .63, 4.97, .4, .15, amp=0)
        k.lathe('steel', [(.5, 0), (.62, .05), (.62, .14), (.45, .22), (.2, .3), (.16, .5)], .4, -.32, .0, 32); k.lathe('goldm', [(.52, .145), (.5, .19)], .4, -.32, 0, 32)

# ------------------------------------------------------------------ rooms
def sofa(k, w=2.2, m='sofa'):
    k.box(m, 0, 0, .12, w, .9, .3, .08); k.box(m, 0, .36, .3, w, .26, .55, .1); [k.box(m, sx * (w / 2 - .1), 0, .12, .24, .92, .52, .09) for sx in (-1, 1)]; n = max(2, round(w / .8)); [k.box(m, -w / 2 + .22 + (i + .5) * (w - .44) / n, -.06, .4, (w - .5) / n, .66, .16, .06) for i in range(n)]; k.box('yellow', -w * .28, .16, .54, .36, .14, .34, .06, rz=.2); k.box('cloth', w * .27, .16, .54, .34, .14, .32, .06, rz=-.25); [k.box('woodd', sx * (w / 2 - .15), sy * .34, 0, .06, .06, .13) for sx in (-1, 1) for sy in (-1, 1)]
def bed(k, w=1.8, m='blue'):
    k.box('woodl', 0, 0, .1, w + .1, 2.15, .2, .03); k.box('woodl', 0, 1.08, 0, w + .3, .1, 1.05, .04); k.box('cloth', 0, 0, .3, w, 2.05, .24, .08); k.box(m, 0, -.32, .42, w + .06, 1.42, .16, .07); k.box('cloth', 0, .3, .46, w + .07, .3, .14, .05); [k.box('white', sx * w * .24, .74, .52, w * .4, .42, .18, .08) for sx in (-1, 1)]
def table(k, w=1.6, d=.9, chairs=4):
    k.box('wood', 0, 0, .7, w, d, .06, .02); [k.box('woodd', sx * (w / 2 - .1), sy * (d / 2 - .1), 0, .06, .06, .7) for sx in (-1, 1) for sy in (-1, 1)]; k.lathe('white', [(.1, 0), (.13, .16), (.09, .24)], 0, 0, .76, 12); k.blob('leaf1', 0, 0, 1.08, .16, 3, .5, 2)
    for i in range(chairs): sx = -1 if i % 2 else 1; sy = 1 if i < 2 else -1; chair(k, sx * w * .25, sy * (d / 2 + .22), 0 if sy > 0 else pi)
def chair(k, x, y, rz, m='sofa2'):
    with k.at(x, y, 0, rz=rz): k.box(m, 0, 0, .42, .42, .42, .07, .03); k.box(m, 0, .2, .5, .42, .06, .45, .03); [k.box('woodd', a * .17, b * .17, 0, .035, .035, .42) for a in (-1, 1) for b in (-1, 1)]
def kitchen(k, w=3.4):
    k.box('white', 0, 0, .05, w, .62, .82, .01); k.box('stone', 0, -.02, .87, w + .04, .68, .06, .01); n = round(w / .6)
    for i in range(n): k.box('dark', -w / 2 + (i + .5) * w / n + w / n * .5 - .012, -.312, .08, .012, .02, .76); k.box('goldm', -w / 2 + (i + .5) * w / n, -.33, .74, .2, .03, .02); k.box('woodl', -w / 2 + (i + .5) * w / n, .14, 1.55, w / n - .02, .34, .62, .01)
    k.box('dark', w * .2, 0, .93, .6, .5, .015); k.box('steel', -w * .2, 0, .925, .6, .4, .02); k.tube('steel', [(-w * .2, .2, .93), (-w * .2, .2, 1.25), (-w * .2, .05, 1.3), (-w * .2, .0, 1.2)], .02, 6); k.box('litw', 0, .1, 1.53, w * .9, .05, .02); k.box('steel', w / 2 + .38, .02, 0, .7, .68, 1.95, .03); k.box('dark', w / 2 + .1, -.34, .9, .02, .03, .5)
def plant(k, x, y, s=1, i=0):
    with k.at(x, y, 0, sc=s): k.lathe('white', [(.16, 0), (.22, .36), (.18, .36)], seg=14); k.cyl('woodd', 0, 0, .3, .02, .5, 5); [k.blob(f'leaf{(i + j) % 2}', .12 * math.cos(j * 2.1), .12 * math.sin(j * 2.1), .75 + j * .16, .27 - j * .02, i * 7 + j, .55, 2) for j in range(4)]
def shelf(k, R, w=1.4, h=2.0):
    k.box('woodl', 0, 0, 0, w, .32, .05); [k.box('woodl', sx * w / 2, 0, 0, .05, .32, h) for sx in (-1, 1)]
    for i in range(1, 5):
        z = h * i / 5 + .04; k.box('woodl', 0, 0, z, w, .32, .04); x = -w / 2 + .1
        while x < w / 2 - .2:
            if R.random() < .75: q = R.uniform(.04, .08); k.box(R.choice(['navy', 'red', 'cloth', 'sofa', 'yellow', 'green', 'wine']), x, -.02, z + .04, q, .2, R.uniform(.2, .3)); x += q + .006
            else: x += .14
def tv(k, w=1.7): k.box('woodl', 0, .1, .1, w + .5, .4, .36, .02); k.box('dark', 0, .22, .68, w, .06, .95, .02); k.box('screen', 0, .185, .71, w - .06, .01, .88)
def desk(k, w=1.5, m='wood'): k.box(m, 0, 0, .7, w, .7, .05, .01); [k.box('dark', sx * (w / 2 - .05), 0, 0, .05, .6, .7) for sx in (-1, 1)]; k.box('dark', 0, .18, .95, .62, .04, .38, .01); k.box('screen', 0, .155, .97, .58, .01, .34); k.box('dark', 0, .2, .75, .08, .08, .25); k.box('white', 0, -.12, .75, .42, .14, .02); chair(k, 0, -.55, pi, 'dark')
def pendant(k, x, y, z, m='dark', drop=.6): k.cyl('dark', x, y, z - drop, .012, drop, 5); k.lathe(m, [(.22, -.02), (.08, .16), (.03, .2)], x, y, z - drop, 18); k.blob('lamp', x, y, z - drop + .02, .07, amp=0, sub=1)
def bath(k): k.box('white', 0, 0, 0, 1.7, .78, .55, .12); k.box('pool', 0, 0, .5, 1.45, .56, .062); k.tube('goldm', [(.7, .3, .5), (.7, .3, .85), (.5, .2, .86)], .022, 6)
def art(k, x, y, z, w, h, m, rz=0):
    with k.at(x, y, z, rz=rz): k.box('goldm', 0, 0, 0, w, .05, h); k.box('white', 0, -.02, .04, w - .08, .03, h - .08); k.box(m, 0, -.03, .1, w - .24, .03, h - .22); k.lathe('yellow', [(h * .16, 0), (h * .16, .012)], 0, 0, 0, 20, T(w * .1, -.045, h * .58) @ Rx(pi / 2))
