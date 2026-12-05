"""Mano sin rig: la referencia contra la que comparar la deformacion."""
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


def parse():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--res", nargs=2, type=int, default=[760, 760])
    ap.add_argument("--samples", type=int, default=28)
    return ap.parse_args(argv)


def main():
    a = parse()
    outdir = os.path.abspath(a.outdir)
    os.makedirs(outdir, exist_ok=True)

    S.world("#100E0C", 0.55)
    S.cyclorama(width=4.4)
    S.render_setup(engine="BLENDER_EEVEE", samples=a.samples,
                   res=tuple(a.res), view="AgX")
    cam = S.camera("PROBE_Cam", lens=85.0)
    target = (0.395, -0.050, 0.812)
    S.aim(cam, target, azimuth=62, elevation=20, coverage=0.32, margin=1.0)
    S.lights(target=target)
    S.render_still(os.path.join(outdir, "hand_raw.png"), cam=cam)
    print("@@SHOT@@ hand_raw")


main()
