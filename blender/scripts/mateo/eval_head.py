"""Evaluacion de la cabeza: integrada en el cuerpo vs cabeza independiente.

Renderiza un primer plano de cada opcion con la misma camara, luz y samples,
para decidir con evidencia si la cabeza del cuerpo alcanza para un retrato.

Uso:
    blender -b <bundle.blend> -P blender/scripts/mateo/eval_head.py -- \
        --mode integrated|separate --out <png> [--res 1200 1500] [--samples 64]
"""
import argparse
import os
import sys

import bpy
from mathutils import Vector

SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
from servi import studio as S  # noqa: E402


def args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=["integrated", "separate"], required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--res", nargs=2, type=int, default=[1200, 1500])
    p.add_argument("--samples", type=int, default=64)
    p.add_argument("--azimuth", type=float, default=12.0)
    return p.parse_args(argv)


def bbox(objs):
    lo = Vector((1e9,) * 3)
    hi = Vector((-1e9,) * 3)
    for ob in objs:
        mw = ob.matrix_world
        for c in ob.bound_box:
            v = mw @ Vector(c)
            lo = Vector((min(lo[i], v[i]) for i in range(3)))
            hi = Vector((max(hi[i], v[i]) for i in range(3)))
    return lo, hi


def main():
    a = args()

    for ob in list(bpy.data.objects):
        if ob.type in {"LIGHT", "CAMERA"}:
            bpy.data.objects.remove(ob, do_unlink=True)

    if a.mode == "integrated":
        keep = ["GEO-body_male_stylized"]
        for ob in bpy.data.objects:
            if ob.type == "MESH" and not any(
                    ob.name.startswith(k) for k in keep):
                ob.hide_render = True
        eye_z = 1.630
    else:
        keep = ["GEO-head_stylized"]
        for ob in bpy.data.objects:
            if ob.type == "MESH" and not any(
                    ob.name.startswith(k) for k in keep):
                ob.hide_render = True
        eye_z = None

    objs = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render]
    lo, hi = bbox(objs)

    # centrar en X/Y y apoyar
    dx = -(lo.x + hi.x) / 2
    dy = -(lo.y + hi.y) / 2
    dz = -lo.z
    for ob in bpy.data.objects:
        if ob.parent is None:
            ob.location.x += dx
            ob.location.y += dy
            ob.location.z += dz
    bpy.context.view_layer.update()
    lo, hi = bbox(objs)

    if eye_z is not None:
        target = Vector((0, 0, eye_z + 0.06))
        cov = 0.42
    else:
        # ojos de la cabeza suelta, en coordenadas ya desplazadas
        eye = bpy.data.objects.get("GEO-head_stylized.eye.L")
        c = sum((eye.matrix_world @ Vector(v) for v in eye.bound_box),
                Vector()) / 8
        target = Vector((0, 0, c.z + 0.055))
        cov = 0.46

    S.world("#12100E", 0.40)
    S.cyclorama(width=4.0)
    S.lights(target=(0, 0, target.z - 0.05))
    S.render_setup(engine="BLENDER_EEVEE", samples=a.samples,
                   res=tuple(a.res), view="AgX")

    cam = S.camera("EVAL_Cam", lens=85.0)
    S.aim(cam, target, azimuth=a.azimuth, elevation=2.0, coverage=cov, margin=1.0)

    out = os.path.abspath(a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    S.render_still(out, cam=cam)
    print(f"@@OUT@@ {out} (mode={a.mode}, target_z={target.z:.3f})")


main()
