"""Comparativa rapida de las cabezas del bundle, con material de arcilla.

Sirve para decidir sobre que base se esculpe: la estilizada trae ojos de 77 mm
(tres veces un ojo adulto) y la realista de 24 mm. Mismo encuadre, misma luz,
misma arcilla: lo que se ve es solo la topologia.

Uso:
    blender -b <bundle.blend> -P probe_head.py -- --head GEO-head_stylized \
        --outdir <dir> --tag stylized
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
    p.add_argument("--head", required=True)
    p.add_argument("--outdir", required=True)
    p.add_argument("--tag", required=True)
    p.add_argument("--res", nargs=2, type=int, default=[900, 1100])
    return p.parse_args(argv)


def clay():
    m = bpy.data.materials.get("MAT-Probe_clay") or bpy.data.materials.new("MAT-Probe_clay")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.42, 0.38, 0.35, 1.0)
    b.inputs["Roughness"].default_value = 0.62
    b.inputs["Specular IOR Level"].default_value = 0.18
    return m


def setup_world():
    sc = bpy.context.scene
    w = bpy.data.worlds.new("Probe")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.045, 0.045, 0.05, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    sc.world = w


def light(name, loc, energy, size, target):
    d = bpy.data.lights.new(name, "AREA")
    d.energy = energy
    d.size = size
    ob = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    direction = (Vector(target) - Vector(loc)).normalized()
    ob.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return ob


def render(head, outdir, tag, res):
    sc = bpy.context.scene
    ob = bpy.data.objects[head]
    # solo la cabeza (y sus ojos si son hijos del mismo nombre)
    keep = {ob}
    for o in bpy.data.objects:
        if o.name.startswith(head + ".") and o.name[len(head) + 1:].split(".")[0] in (
                "eye", "iris", "sclera"):
            keep.add(o)
    for o in list(bpy.data.objects):
        if o.type in ("MESH", "CURVE") and o not in keep:
            bpy.data.objects.remove(o, do_unlink=True)

    mat = clay()
    for o in keep:
        if o.type != "MESH":
            continue
        o.data.materials.clear()
        o.data.materials.append(mat)
        for p in o.data.polygons:
            p.use_smooth = True

    # centro y alto reales de la cabeza
    bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    zs = [v.z for v in bb]
    lo, hi = min(zs), max(zs)
    c = sum(bb, Vector()) / 8.0
    h = hi - lo

    setup_world()
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 32
    for attr, val in (("use_raytracing", True), ("use_shadows", True)):
        if hasattr(sc.eevee, attr):
            setattr(sc.eevee, attr, val)
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"

    tgt = Vector((c.x, c.y - 0.01, lo + h * 0.60))
    light("key", (c.x - 0.75, c.y - 1.05, tgt.z + 0.55), 190, 0.9, tgt)
    light("fill", (c.x + 0.95, c.y - 0.75, tgt.z + 0.10), 60, 1.2, tgt)
    light("rim", (c.x + 0.35, c.y + 0.95, tgt.z + 0.55), 120, 0.7, tgt)

    cam_d = bpy.data.cameras.new("CAM-Probe")
    cam_d.lens = 85
    cam_d.sensor_width = 36
    cam = bpy.data.objects.new("CAM-Probe", cam_d)
    bpy.context.scene.collection.objects.link(cam)
    sc.camera = cam

    fov = 2 * math.atan(cam_d.sensor_width * 0.5 / cam_d.lens)
    dist = (h * 1.06 * 0.5) / math.tan(fov * 0.5) * 0.82

    os.makedirs(outdir, exist_ok=True)
    for name, yaw in (("front", 0), ("three_quarter", 38), ("profile", 90)):
        a = math.radians(yaw)
        off = Vector((math.sin(a), -math.cos(a), 0.0)) * dist
        cam.location = tgt + off
        cam.rotation_euler = (-off).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(outdir, f"head_{tag}_{name}.png")
        bpy.ops.render.render(write_still=True)
        print(f"@@SHOT@@ {sc.render.filepath}")


a = parse()
render(a.head, os.path.abspath(a.outdir), a.tag, a.res)
