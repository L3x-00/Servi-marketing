"""Vista rapida de un cuerpo del bundle con arcilla: cuerpo completo y cabeza.

Sirve para decidir si conviene tomar el cuerpo realista (que trae cabeza
integrada) en lugar de ensamblar cuerpo estilizado + cabeza independiente.

Uso:
    blender -b <bundle.blend> -P probe_body.py -- --body GEO-body_male_realistic \
        --outdir <dir> --tag realistic
"""
import argparse
import math
import os
import sys

import bpy
from mathutils import Vector


def parse():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--body", required=True)
    p.add_argument("--outdir", required=True)
    p.add_argument("--tag", required=True)
    p.add_argument("--res", nargs=2, type=int, default=[900, 1200])
    return p.parse_args(argv)


def clay():
    m = bpy.data.materials.new("MAT-Probe_clay")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.42, 0.38, 0.35, 1.0)
    b.inputs["Roughness"].default_value = 0.62
    b.inputs["Specular IOR Level"].default_value = 0.18
    return m


def setup_scene(res):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("Probe")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.045, 0.045, 0.05, 1)
    sc.world = w
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 32
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform = "AgX"
    return sc


def light(name, loc, energy, size, target):
    d = bpy.data.lights.new(name, "AREA")
    d.energy = energy
    d.size = size
    ob = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).normalized().to_track_quat("-Z", "Y").to_euler()


def shot(sc, cam, tag, name, tgt, dist, yaw, outdir, lens=85):
    cam.data.lens = lens
    a = math.radians(yaw)
    off = Vector((math.sin(a), -math.cos(a), 0.0)) * dist
    cam.location = tgt + off
    cam.rotation_euler = (-off).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(outdir, f"{name}_{tag}.png")
    bpy.ops.render.render(write_still=True)
    print(f"@@SHOT@@ {sc.render.filepath}")


a = parse()
outdir = os.path.abspath(a.outdir)
os.makedirs(outdir, exist_ok=True)

keep = [bpy.data.objects[a.body]]
for o in bpy.data.objects:
    if o.name.startswith(a.body + ".eye"):
        keep.append(o)
for o in list(bpy.data.objects):
    if o.type in ("MESH", "CURVE") and o not in keep:
        bpy.data.objects.remove(o, do_unlink=True)

mat = clay()
for o in keep:
    o.data.materials.clear()
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True

ob = keep[0]
bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
zs = [v.z for v in bb]
xs = [v.x for v in bb]
ys = [v.y for v in bb]
lo, hi = min(zs), max(zs)
cx = (min(xs) + max(xs)) * 0.5
cy = (min(ys) + max(ys)) * 0.5
h = hi - lo

sc = setup_scene(a.res)
tgt_body = Vector((cx, cy, lo + h * 0.52))
light("key", (cx - 1.4, -2.6, tgt_body.z + 1.5), 900, 3.0, tgt_body)
light("fill", (cx + 2.0, -2.0, tgt_body.z + 0.4), 320, 3.0, tgt_body)
light("rim", (cx + 0.8, 2.4, tgt_body.z + 1.6), 500, 2.0, tgt_body)

cam_d = bpy.data.cameras.new("CAM-Probe")
cam = bpy.data.objects.new("CAM-Probe", cam_d)
bpy.context.scene.collection.objects.link(cam)
sc.camera = cam

# cuerpo completo, encuadre vertical
cam_d.sensor_fit = "VERTICAL"
cam_d.sensor_height = 24
fov = 2 * math.atan(24 * 0.5 / 85)
dist = (h * 1.04 * 0.5) / math.tan(fov * 0.5)
shot(sc, cam, a.tag, "body_full", tgt_body, dist, 0, outdir)
shot(sc, cam, a.tag, "body_three_quarter", tgt_body, dist, 34, outdir)

# cabeza: ventana de 0,30 m desde la coronilla
head_h = 0.30
tgt_head = Vector((cx, cy, hi - head_h * 0.46))
dist_head = (head_h * 1.02 * 0.5) / math.tan(fov * 0.5)
shot(sc, cam, a.tag, "body_head_front", tgt_head, dist_head, 0, outdir)
shot(sc, cam, a.tag, "body_head_three_quarter", tgt_head, dist_head, 38, outdir)
shot(sc, cam, a.tag, "body_head_profile", tgt_head, dist_head, 90, outdir)
