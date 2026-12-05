"""Prueba de rig: cuatro poses y tres vistas. Sirve para validar IK y pesos.

No es una pieza: es el banco de pruebas. Si el codo apunta al lado equivocado o
el hombro se colapsa, se ve aca antes de animar nada.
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

POSES = {
    "rest": {},
    "arms_front": {
        "handLX": 0.22, "handLY": -0.46, "handLZ": 1.15,
        "handRX": -0.22, "handRY": -0.46, "handRZ": 1.15,
        "handRLX": -55, "handRRX": -55, "curlL": 0.1, "curlR": 0.1,
    },
    "work": {
        "hipRX": 6, "spineRX": 10, "chestRX": 8, "neckRX": 6, "headRX": 10,
        "handRX": -0.58, "handRY": -0.60, "handRZ": 1.06,
        "handLX": -0.40, "handLY": -0.66, "handLZ": 0.99,
        "handRRX": -70, "curlR": 0.85, "thumbR": 0.8,
        "curlL": 0.55, "thumbL": 0.5,
        "headRZ": -8, "chestRZ": -6, "sway": 0.3, "breath": 0.6,
    },
    "crouch": {
        "hipZ": -0.26, "hipY": -0.02,
        "hipRX": 16, "spineRX": 14, "chestRX": 6, "neckRX": 4, "headRX": -6,
        "handRX": -0.46, "handRY": -0.50, "handRZ": 0.78,
        "handLX": -0.20, "handLY": -0.56, "handLZ": 0.76,
        "curlR": 0.8, "curlL": 0.6, "sway": 0.2,
    },
    "phone": {
        "hipRZ": 6, "chestRZ": 5, "headRX": 14, "neckRX": 4,
        "handRX": -0.10, "handRY": -0.40, "handRZ": 1.27,
        "handRLX": -30, "handRLZ": -40,
        "handLX": 0.30, "handLY": -0.15, "handLZ": 0.92,
        "curlR": 0.62, "thumbR": 0.25, "smile": 0.4,
        "browsUp": 0.25, "sway": 0.5,
    },
}


def parse():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--poses", default="rest,arms_front,work,crouch,phone")
    ap.add_argument("--res", nargs=2, type=int, default=[820, 1080])
    ap.add_argument("--samples", type=int, default=24)
    return ap.parse_args(argv)


def main():
    a = parse()
    arm = bpy.data.objects["MATEO_Rig"]
    body = bpy.data.objects["GEO-Mateo"]
    rig = A.Rig(arm, body)

    S.world("#100E0C", 0.5)
    S.cyclorama(width=4.4)
    S.render_setup(engine="BLENDER_EEVEE", samples=a.samples,
                   res=tuple(a.res), view="AgX")
    cam = S.camera("PILOT_TestCam", lens=55.0)
    outdir = os.path.abspath(a.outdir)
    os.makedirs(outdir, exist_ok=True)

    made = []
    for key in [s.strip() for s in a.poses.split(",") if s.strip()]:
        p = dict(A.BASE)
        p.update(POSES.get(key, {}))
        p = A.Rig.overlays(24, p)
        rig.apply(p)
        bpy.context.view_layer.update()
        S.aim(cam, (0, 0, 1.02), azimuth=22, elevation=6, coverage=1.95, margin=1.03)
        for ob in made:
            bpy.data.objects.remove(ob, do_unlink=True)
        made = S.lights(target=(0, 0, 1.0))
        path = os.path.join(outdir, f"{key}.png")
        S.render_still(path, cam=cam)
        print(f"@@POSE@@ {key} -> {path}")
    print("@@DONE@@")


main()
