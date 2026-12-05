"""Primeros planos de diagnostico: manos y cara.

Tres comparaciones que dicen si el rig esta bien o hay que corregir huesos:

1. mano base (sin rig) vs mano con el rig en reposo -> si la deformacion parte
   la mano aunque no haya rotacion, el problema son los pesos o el roll.
2. dedos abiertos vs dedos cerrados -> si al cerrar se retuerce, el eje de
   flexion de las falanges esta mal.
3. cara frontal y tres cuartos -> parpado, boca y mirada.
"""
import argparse
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
for p in (HERE, SCRIPTS):
    if p not in sys.path:
        sys.path.insert(0, p)

import anim as A  # noqa: E402
from servi import studio as S  # noqa: E402


def parse():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--shots", default="hand_base,hand_open,hand_fist,face_front,face_34")
    ap.add_argument("--res", nargs=2, type=int, default=[760, 760])
    ap.add_argument("--samples", type=int, default=32)
    return ap.parse_args(argv)


def zero_fingers(arm):
    for pb in arm.pose.bones:
        if pb.name.startswith(("index", "middle", "ring", "pinky", "thumb")):
            pb.rotation_quaternion = (1, 0, 0, 0)


def main():
    a = parse()
    arm = bpy.data.objects["MATEO_Rig"]
    body = bpy.data.objects["GEO-Mateo"]
    rig = A.Rig(arm, body)
    outdir = os.path.abspath(a.outdir)
    os.makedirs(outdir, exist_ok=True)

    S.world("#100E0C", 0.55)
    S.cyclorama(width=4.4)
    S.render_setup(engine="BLENDER_EEVEE", samples=a.samples,
                   res=tuple(a.res), view="AgX")
    cam = S.camera("PROBE_Cam", lens=85.0)
    lighter = []

    want = [s.strip() for s in a.shots.split(",") if s.strip()]

    def shoot(tag, target, az, el, cov, lens=85.0):
        nonlocal lighter
        cam.data.lens = lens
        for ob in lighter:
            bpy.data.objects.remove(ob, do_unlink=True)
        lighter = S.lights(target=target)
        S.aim(cam, target, azimuth=az, elevation=el, coverage=cov, margin=1.0)
        cam.data.dof.use_dof = False
        path = os.path.join(outdir, f"{tag}.png")
        S.render_still(path, cam=cam)
        print("@@SHOT@@", tag, path)

    # ---- mano izquierda, sin rotacion de dedos ----------------------------
    if "hand_base" in want or "hand_fist" in want:
        p = dict(A.BASE)
        p["handLX"], p["handLY"], p["handLZ"] = 0.379, -0.028, 0.886
        p["breath"], p["sway"] = 0.0, 0.0
        rig.apply(p)
        zero_fingers(arm)
        bpy.context.view_layer.update()
        if "hand_base" in want:
            shoot("hand_open", (0.395, -0.050, 0.812), 62, 20, 0.32, lens=85)
        if "hand_fist" in want:
            p2 = dict(p)
            p2["curlL"] = 1.0
            p2["thumbL"] = 0.9
            rig.apply(p2)
            bpy.context.view_layer.update()
            shoot("hand_fist", (0.395, -0.050, 0.812), 62, 20, 0.32, lens=85)

    # ---- cara ------------------------------------------------------------
    if "face_front" in want:
        p = dict(A.BASE)
        p["breath"], p["sway"] = 0.0, 0.0
        rig.apply(p)
        bpy.context.view_layer.update()
        shoot("face_front", (0.0, -0.055, 1.575), 0, 2, 0.20, lens=95)

    if "face_34" in want:
        p = dict(A.BASE)
        p["smile"] = 0.85
        p["browsUp"] = 0.4
        p["jaw"] = 0.25
        p["eyePitch"] = -2
        p["breath"], p["sway"] = 0.0, 0.0
        rig.apply(p)
        bpy.context.view_layer.update()
        shoot("face_34", (0.0, -0.055, 1.575), 32, 6, 0.20, lens=95)

    print("@@DONE@@")


main()
