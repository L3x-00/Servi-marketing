"""Vista rapida del vestuario: frente, tres cuartos, espalda y detalle.

No es una pieza final; es para decidir si la ropa se lee. Se renderiza barato
(720x1200, 16 muestras) porque a esta altura importa la silueta, no el grano.
"""
import argparse
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
for p in (HERE, SCRIPTS):
    if p not in sys.path:
        sys.path.insert(0, p)

from servi import studio as S  # noqa: E402

SHOTS = [
    ("front", 0, 4, 1.98, (0, 0, 0.98), 70.0),
    ("three_quarter", 34, 7, 1.98, (0, 0, 0.98), 70.0),
    ("side", 88, 5, 1.98, (0, 0, 0.98), 70.0),
    ("back", 168, 5, 1.98, (0, 0, 0.98), 70.0),
    ("torso", 26, 4, 0.80, (0, -0.02, 1.24), 85.0),
    ("shoulder", 24, 10, 0.34, (0.10, 0.0, 1.34), 90.0),
    ("crotch", 18, 6, 0.40, (0.0, 0.0, 0.82), 85.0),
    ("belt", 58, -6, 0.52, (0, -0.02, 0.96), 85.0),
]


def parse():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--shots", default="front,three_quarter,side,back,torso,shoulder,crotch,belt")
    ap.add_argument("--res", nargs=2, type=int, default=[720, 1200])
    ap.add_argument("--samples", type=int, default=16)
    return ap.parse_args(argv)


def main():
    a = parse()
    outdir = os.path.abspath(a.outdir)
    os.makedirs(outdir, exist_ok=True)
    want = {s.strip() for s in a.shots.split(",") if s.strip()}

    S.world("#12100D", 0.45)
    S.cyclorama(width=4.4)
    S.render_setup(engine="BLENDER_EEVEE", samples=a.samples,
                   res=tuple(a.res), view="AgX")
    cam = S.camera("PREV_Cam", lens=70.0)

    lights = []
    for name, az, el, cov, target, lens in SHOTS:
        if name not in want:
            continue
        for ob in lights:
            bpy.data.objects.remove(ob, do_unlink=True)
        lights = S.lights(target=target)
        cam.data.lens = lens
        S.aim(cam, target, azimuth=az, elevation=el, coverage=cov, margin=1.0)
        cam.data.dof.use_dof = False
        path = os.path.join(outdir, f"dress_{name}.png")
        S.render_still(path, cam=cam)
        print("@@DRESS@@", name, path)

    print("@@DONE@@")


main()
