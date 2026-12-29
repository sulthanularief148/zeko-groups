import json, os, kit, zworld as z
zo, wo, co, ab, fo = z.build()
json.dump({'cable': [list(ab[0]), list(ab[1])], 'lamps': kit.LAMPS}, open(os.environ.get('OUT', '/tmp/raw') + '/z.json', 'w'))
