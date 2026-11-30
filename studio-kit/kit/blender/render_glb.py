"""Blender headless: import a .glb (with animation), auto-frame camera, studio lights, render PNG frames or MP4.
blender -b -P render_glb.py -- model.glb out_prefix [--frames 1-48] [--engine CYCLES|EEVEE|WORKBENCH] [--samples 16] [--w 1080 --h 1920] [--action NAME] [--bg 0.02,0.02,0.03] [--gold]"""
import bpy, sys, math, mathutils
a = sys.argv[sys.argv.index('--') + 1:]
src, out = a[0], a[1]
def opt(k, d): return a[a.index(k) + 1] if k in a else d
f0, f1 = map(int, opt('--frames', '1-1').split('-'))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
sc = bpy.context.scene
objs = [o for o in sc.objects if o.type == 'MESH']
act = opt('--action', None)
if act:
    for o in sc.objects:
        if o.animation_data and act in bpy.data.actions: o.animation_data.action = bpy.data.actions[act]
# bounds (evaluated)
dg = bpy.context.evaluated_depsgraph_get(); mn = mathutils.Vector((1e9,) * 3); mx = -mn
for o in objs:
    e = o.evaluated_get(dg)
    for c in e.bound_box:
        w = o.matrix_world @ mathutils.Vector(c); mn = mathutils.Vector(map(min, mn, w)); mx = mathutils.Vector(map(max, mx, w))
ctr = (mn + mx) / 2; size = max((mx - mn).length, 1e-3)
W, H = int(opt('--w', 1080)), int(opt('--h', 1920))
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 50; dist = size * 1.9 * (H / W if H > W else 1) * .8
cam.location = ctr + mathutils.Vector((0, -dist, size * .12)); cam.rotation_euler = (math.radians(88), 0, 0)
d = ctr - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
def light(name, typ, loc, energy, color=(1, 1, 1), size_=2):
    L = bpy.data.lights.new(name, typ); L.energy = energy; L.color = color
    if typ == 'AREA': L.size = size_ * size
    o = bpy.data.objects.new(name, L); o.location = ctr + mathutils.Vector(loc) * size; sc.collection.objects.link(o)
    o.rotation_euler = (ctr - o.location).to_track_quat('-Z', 'Y').to_euler()
gold = '--gold' in a
light('Key', 'AREA', (1.2, -1.4, 1.2), 900 * size * size, (1, .9, .75) if gold else (1, .97, .92))
light('Rim', 'AREA', (-1.3, 1.2, .9), 700 * size * size, (.45, .75, 1))
light('Fill', 'AREA', (-1.5, -1, .2), 200 * size * size)
wd = bpy.data.worlds.new('W'); sc.world = wd; wd.use_nodes = True
bg = wd.node_tree.nodes['Background']; bg.inputs[0].default_value = (*map(float, opt('--bg', '0.02,0.02,0.03').split(',')), 1); bg.inputs[1].default_value = 1
eng = opt('--engine', 'CYCLES')
sc.render.engine = 'BLENDER_EEVEE' if eng == 'EEVEE' else ('BLENDER_WORKBENCH' if eng == 'WORKBENCH' else 'CYCLES')
if sc.render.engine == 'CYCLES':
    sc.cycles.device = 'CPU'; sc.cycles.samples = int(opt('--samples', 16)); sc.cycles.use_denoising = False  # Ubuntu build has no OIDN; use more samples or ffmpeg hqdn3d
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.film_transparent = '--alpha' in a
sc.view_settings.view_transform = 'AgX' if 'AgX' in [v.identifier for v in bpy.types.ColorManagedViewSettings.bl_rna.properties['view_transform'].enum_items] else 'Filmic'
sc.frame_start, sc.frame_end = f0, f1; sc.render.fps = 30
sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = out + '_'
print('ACTIONS', [x.name for x in bpy.data.actions])
bpy.ops.render.render(animation=True)
