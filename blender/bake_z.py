from bake import *
import zworld as z
Q = float(os.environ.get('Q', 1)); zo, wo, co, ab, fo = z.build(True); fl = z.floor(); z.light(); scene(32)
r = int(3072 * Q)
for o in wo: bake_tex(o, r if 'top' in o.name else r * 2 // 3, int(24 * Q) or 8) if o.name.endswith('_big') else bake_vert(o, int(160 * Q))
for o in co: bake_vert(o, 160)
env(f'{OUT}/z_env.hdr', (0, -14, 14), hide=[zo, fo] + wo + co)
[strip(o) for o in wo + co]; export([o for o in wo + co], f'{OUT}/z.glb'); strip(zo); strip(fo); fo.data.uv_layers.new(name='UVMap'); export([zo], f'{OUT}/z_gold.glb', True); export([fo], f'{OUT}/z_fall.glb')
json.dump({'cable': [list(ab[0]), list(ab[1])]}, open(f'{OUT}/z.json', 'w'))
