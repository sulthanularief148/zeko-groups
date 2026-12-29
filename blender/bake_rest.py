from bake import *
which = sys.argv[1]; Q = float(os.environ.get('Q', 1)); S0 = 24
def go(o, res, spp=S0):
    if o.name.endswith('_big'): bake_tex(o, int(res * Q), spp)
    else: bake_vert(o, 150)
if which == 'book':
    import book as m; out, cap, pp = m.build(True); f = m.floor(); m.light(); dull(); scene(S0, exposure=.25); cap.hide_render = False
    for o in out: go(o, 3072)
    f.hide_render = True; bake_vert(cap, 200); pp.hide_render = False; bake_vert(pp, 200); f.hide_render = False
    # contact shadow of the pile on the white desk
    s = K(); s.grid('floorw', lambda u, v: (lerp(-34, 34, u), lerp(-26, 26, v), -5.455), 2, 2, smooth=False); sh = s.obj('desk_big'); f.hide_render = True; go(sh, 1024, 48)
    for o in out + [cap, pp, sh]: strip(o)
    export(out + [cap, pp, sh], f'{OUT}/book.glb'); json.dump({'lamps': LAMPS}, open(f'{OUT}/book.json', 'w'))
if which == 'globe':
    import globe as m; mat('walnut', '#4a2513', .32, coat=.6, vary=.25); out, cs, cab = m.build(True); m.light(); dull(); scene(S0, exposure=.55)
    for o in out: go(o, 2560 if 'globe' in o.name else 1536)
    for o in cs: bake_vert(o, 200)
    [strip(o) for o in out + cs]; export(out + cs, f'{OUT}/globe.glb'); json.dump({'lamps': LAMPS, 'cable': [list(cab[0]), list(cab[1])]}, open(f'{OUT}/globe.json', 'w'))
if which == 'rooms':
    import rooms as m; obs = m.build(True); m.light(); dull(); scene(S0, exposure=.1); [bpy.data.objects.remove(l) for l in list(bpy.data.objects) if l.name == 'Light']; allo = [q for o in obs for q in o]
    for i in range(5):
        for q in allo: q.hide_render = q not in obs[i]
        ls = m.interior(i)
        for q in obs[i]: go(q, 1536)
        for l in ls: bpy.data.objects.remove(l)
    for q in allo: q.hide_render = False
    m.stack(obs)
    for q in obs[5]: go(q, 1536)
    for q in allo: q.location = (0, 0, 0)
    [strip(o) for o in allo]; export(allo, f'{OUT}/rooms.glb'); json.dump({'lamps': LAMPS}, open(f'{OUT}/rooms.json', 'w'))
