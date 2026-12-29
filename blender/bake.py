"""Bake Cycles light into textures (large surfaces) and vertex colours (fine detail), then write a GLB."""
import sys, os, json, time
from kit import *
OUT = os.environ.get('OUT', '/root/site/raw'); os.makedirs(OUT, exist_ok=True)
def dull():
    """thin metal parts reflect nothing useful when baked, so give them a satin finish instead"""
    for n, c in (('steel', '#dbe6ee'), ('gold', '#e8ab3c'), ('goldm', '#d99f3a')):
        i = MATS[n].node_tree.nodes['Principled BSDF'].inputs; i['Metallic'].default_value = .15; i['Roughness'].default_value = .4; i['Base Color'].default_value = hexc(c)
def _sel(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
def view(arr, path):
    """linear HDR -> the same AgX look as the stills -> 8 bit PNG; returns the display values"""
    h, w = arr.shape[:2]; im = bpy.data.images.new('v', w, h, alpha=True, float_buffer=True); b = np.ones((h, w, 4), np.float32); b[..., :3] = arr[..., :3]; im.pixels.foreach_set(b.ravel()); im.update()
    st = bpy.context.scene.render.image_settings; st.file_format = 'PNG'; st.color_depth = '8'; st.color_mode = 'RGB'; im.save_render(path, scene=bpy.context.scene); bpy.data.images.remove(im)
    im = bpy.data.images.load(path); im.colorspace_settings.name = 'Non-Color'; p = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(p); bpy.data.images.remove(im); return p.reshape(h, w, 4)[..., :3]
def denoise(a):
    """edge-preserving clean-up of the atlas"""
    try:
        import cv2
        l = np.log1p(np.maximum(a, 0)).astype(np.float32); l = cv2.bilateralFilter(l, 5, .12, 1.6); return np.expm1(l)
    except ImportError: return a
def bake_tex(o, res, spp):
    t = time.time(); _sel(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=1.2 / res, area_weight=0, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); t1 = time.time() - t
    im = bpy.data.images.new(o.name, res, res, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'
    for s in o.material_slots:
        nt = s.material.node_tree; n = nt.nodes.get('BAKE') or nt.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'; n.image = im; nt.nodes.active = n
    c = bpy.context.scene; c.cycles.samples = spp; c.render.bake.margin = 6; c.render.bake.target = 'IMAGE_TEXTURES'; bpy.ops.object.bake(type='COMBINED')
    a = np.empty(res * res * 4, np.float32); im.pixels.foreach_get(a); a = denoise(a.reshape(res, res, 4)[..., :3]); view(a, f'{OUT}/{o.name}.png'); print('TEX', o.name, 'uv', round(t1, 1), 'total', round(time.time() - t, 1), flush=True)
def bake_vert(o, spp):
    t = time.time(); _sel(o); me = o.data; at = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = at; me.color_attributes.render_color_index = 0
    c = bpy.context.scene; c.cycles.samples = spp; c.render.bake.target = 'VERTEX_COLORS'; bpy.ops.object.bake(type='COMBINED'); n = len(me.loops); a = np.empty(n * 4, np.float32); at = me.color_attributes['Color']; at.data.foreach_get('color', a); a = a.reshape(n, 4)[:, :3]
    w = 2048; h = (n + w - 1) // w; g = np.zeros((h * w, 3), np.float32); g[:n] = a; d = view(g.reshape(h, w, 3), f'/tmp/v_{o.name}.png').reshape(-1, 3)[:n]; q = np.ones((n, 4), np.float32); q[:, :3] = d; at.data.foreach_set('color', q.ravel()); print('VERT', o.name, n, 'corners', round(time.time() - t, 1), flush=True)
def strip(o):
    """geometry only: light now lives in the texture or the vertex colours"""
    me = o.data; me.materials.clear(); m = bpy.data.materials.get('baked') or bpy.data.materials.new('baked'); me.materials.append(m); me.polygons.foreach_set('material_index', np.zeros(len(me.polygons), int))
def export(objs, path, normals=False):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_normals=normals, export_materials='NONE', export_vertex_color='ACTIVE', export_yup=True, export_animations=False); print('GLB', path, os.path.getsize(path) >> 10, 'KB', flush=True)
def env(path, loc, size=(1024, 512), hide=()):
    """panorama of the lit scene, used for live gold and glass reflections"""
    for o in hide: o.hide_render = True
    s = bpy.context.scene; c = s.camera or bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    if not s.camera: s.collection.objects.link(c); s.camera = c
    c.data.type = 'PANO'; c.data.panorama_type = 'EQUIRECTANGULAR'; c.location = loc; c.rotation_euler = (pi / 2, 0, 0); s.render.resolution_x, s.render.resolution_y = size; s.cycles.samples = 64; s.render.image_settings.file_format = 'HDR'; s.render.image_settings.color_mode = 'RGB'; s.render.filepath = path; bpy.ops.render.render(write_still=True); c.data.type = 'PERSP'
    for o in hide: o.hide_render = False
