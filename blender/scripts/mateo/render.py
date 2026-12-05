"""Renders de revision de un personaje sin rig.

Calcula los puntos de encuadre a partir de la geometria (coronilla, ojos,
manos), monta el estudio y escribe una imagen por toma.

Uso:
    blender -b <mateo.blend> -P blender/scripts/mateo/render.py -- \
        --outdir storage/blender/mateo/renders --shots face,front,side \
        [--res 1600 2000] [--samples 96] [--suffix _v01]
"""
import argparse
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
from servi import studio as S  # noqa: E402

CHAR = "GEO-Mateo"


def parse():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--outdir", required=True)
    p.add_argument("--shots", default="face,three_quarter,front,side,back,full")
    p.add_argument("--res", nargs=2, type=int, default=[1600, 2000])
    p.add_argument("--samples", type=int, default=96)
    p.add_argument("--suffix", default="")
    p.add_argument("--only", default=None,
                   help="nombre del objeto del personaje si no es GEO-Mateo")
    return p.parse_args(argv)


def mesh_objects(name):
    ob = bpy.data.objects.get(name)
    if ob is not None:
        return [ob]
    return [o for o in bpy.data.objects
            if o.type == "MESH" and o.name.startswith(name)]


def bounds(objs):
    lo = Vector((1e9,) * 3)
    hi = Vector((-1e9,) * 3)
    for ob in objs:
        mw = ob.matrix_world
        for v in ob.data.vertices:
            p = mw @ v.co
            lo = Vector((min(lo[i], p[i]) for i in range(3)))
            hi = Vector((max(hi[i], p[i]) for i in range(3)))
    return lo, hi


def eye_centre():
    eyes = [o for o in bpy.data.objects
            if o.type == "MESH" and "eye" in o.name.lower()]
    if not eyes:
        return None
    pts = []
    for ob in eyes:
        mw = ob.matrix_world
        pts += [mw @ v.co for v in ob.data.vertices]
    return sum(pts, Vector()) / len(pts)


def hand_point(objs):
    """Vertice mas alejado del eje en X, a la altura de la cadera-media."""
    best = None
    for ob in objs:
        mw = ob.matrix_world
        for v in ob.data.vertices:
            p = mw @ v.co
            if best is None or abs(p.x) > abs(best.x):
                best = p
    return best


def shots(lo, hi):
    h = hi.z - lo.z
    ec = eye_centre() or Vector((0, 0, lo.z + h * 0.93))
    hp = hand_point(mesh_objects(CHAR)) or Vector((h * 0.2, 0, lo.z + h * 0.45))
    table = {
        # nombre: (target, azimuth, elevation, coverage, lens)
        "face": (Vector((0, 0, ec.z - 0.035)), 0, 2, 0.46, 85),
        "face3q": (Vector((0, 0, ec.z - 0.03)), 32, 3, 0.46, 85),
        "profile": (Vector((0, 0, ec.z - 0.03)), 88, 1, 0.46, 85),
        "eyes": (Vector((0, 0, ec.z - 0.004)), 10, 0, 0.150, 120),
        "neck": (Vector((0, 0, ec.z - 0.16)), 40, -8, 0.34, 100),
        "front": (Vector((0, 0, lo.z + h * 0.52)), 0, 2, h * 1.10, 70),
        "three_quarter": (Vector((0, 0, lo.z + h * 0.52)), 34, 3, h * 1.10, 70),
        "side": (Vector((0, 0, lo.z + h * 0.52)), 90, 3, h * 1.16, 38),
        "back": (Vector((0, 0, lo.z + h * 0.52)), 180, 3, h * 1.16, 38),
        "full": (Vector((0, 0, lo.z + h * 0.50)), 8, 2, h * 1.08, 50),
        # las manos cuelgan a |x| 0,44: el encuadre tiene que ir a la mano,
        # no al eje del cuerpo (antes enfocaba la axila)
        "hands": (Vector((hp.x * 0.92, hp.y, hp.z + 0.075)), 24, 5, 0.420, 100),
        "hand_close": (Vector((hp.x * 0.96, hp.y, hp.z + 0.055)), 52, 7, 0.260, 110),
    }
    return table


def main():
    a = parse()
    name = a.only or CHAR
    objs = mesh_objects(name)
    if not objs:
        raise SystemExit(f"no encuentro {name}")
    lo, hi = bounds(objs)

    for ob in list(bpy.data.objects):
        if ob.type in {"LIGHT", "CAMERA"}:
            bpy.data.objects.remove(ob, do_unlink=True)

    S.world("#100E0C", 0.32)
    S.cyclorama(width=max(4.0, (hi.z - lo.z) * 2.6))
    S.render_setup(engine="BLENDER_EEVEE", samples=a.samples,
                   res=tuple(a.res), view="AgX")

    cam = S.camera("MATEO_Cam", lens=85.0)
    table = shots(lo, hi)
    outdir = os.path.abspath(a.outdir)
    os.makedirs(outdir, exist_ok=True)
    written = []
    made_lights = []
    # El ciclorama tiene la pared detras del personaje (y = +1,5). Al girar la
    # camara a 90 o 180 grados para el perfil y la espalda, la camara queda
    # fuera del plato: la toma trasera salia NEGRA. El set gira con ella.
    cyc = bpy.data.objects.get("SRV_Cyclorama")
    cyc_home = cyc.matrix_world.copy() if cyc else None
    for key in [s.strip() for s in a.shots.split(",") if s.strip()]:
        if key not in table:
            print(f"@@SKIP@@ {key}")
            continue
        target, az, el, cov, lens = table[key]
        cam.data.lens = lens
        S.aim(cam, target, azimuth=az, elevation=el, coverage=cov, margin=1.0)
        if cyc is not None:
            cyc.matrix_world = Matrix.Rotation(math.radians(az), 4, "Z") @ cyc_home
        # S.lights() apunta al objetivo, asi que hay que recrearlas por toma.
        # Sin borrar las anteriores se acumulan y cada toma sale mas expuesta:
        # la toma 10 recibia 40 luces y salia quemada.
        for ob in made_lights:
            bpy.data.objects.remove(ob, do_unlink=True)
        made_lights = S.lights(target=(0, 0, max(lo.z + 0.9, target.z - 0.15)))
        if az:
            bpy.context.view_layer.update()
            rot = Matrix.Rotation(math.radians(az), 4, "Z")
            for ob in made_lights:
                ob.matrix_world = rot @ ob.matrix_world
        path = os.path.join(outdir, f"{key}{a.suffix}.png")
        S.render_still(path, cam=cam)
        written.append(path)
        print(f"@@SHOT@@ {key} -> {path}")

    print(f"@@DONE@@ {len(written)} tomas, {a.res[0]}x{a.res[1]}, "
          f"{a.samples} muestras")


main()
