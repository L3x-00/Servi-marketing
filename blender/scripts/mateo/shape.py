"""Mateo, etapa 1-2: proporcion 1,70 m, complexion de oficio y rostro.

Se aplica sobre la copia ensamblada (nunca sobre el bundle CC0 original).
Todas las medidas estan en metros y en el espacio final del personaje.

Etapas:
  1. altura 1,70 m y anchos por altura (craneo, torso, extremidades, cuello)
  2. remapeo vertical del rostro (menton mas bajo, coronilla mas baja)
  3. pasadas locales de rostro y complexion

Uso:
    blender -b mateo_01_assembled.blend -P blender/scripts/mateo/shape.py -- \
        --out mateo_02_shaped.blend [--height 1.70]
"""
import argparse
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import sculpt as SC  # noqa: E402

BODY = "GEO-Mateo"
EYES = ("GEO-Mateo_eye.L", "GEO-Mateo_eye.R")

# Espacio de autoria del rostro: las pasadas se escribieron sobre un ensamblado
# con la cabeza a escala 1,0. Si la cabeza se reduce en build.py (`head_k`),
# toda la receta se reescala alrededor del ojo para no reajustar 30 pasadas.
EYE_REF = Vector((0.0, -0.0496, 1.5560))


def head_pass(p, k, eye):
    """Reexpresa una pasada del rostro en el espacio de la cabeza actual."""
    q = dict(p)
    off = Vector(p["at"]) - EYE_REF
    q["at"] = tuple(eye + off * k)
    q["r"] = tuple(c * k for c in p["r"])
    if "offset" in p:
        q["offset"] = tuple(c * k for c in p["offset"])
    kind = p.get("kind", "normal")
    if "amount" in p and kind in ("normal", "crease"):
        q["amount"] = p["amount"] * k
    if "region" in p:
        q["region"] = (eye.z + (p["region"][0] - EYE_REF.z) * k,
                       eye.z + (p["region"][1] - EYE_REF.z) * k)
    return q


def parse():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--height", type=float, default=1.70)
    return p.parse_args(argv)


def scale_all(objs, k, pivot=Vector((0, 0, 0))):
    for ob in objs:
        if ob.parent:
            mw = ob.matrix_world.copy()
            ob.parent = None
            ob.matrix_world = mw
        for v in ob.data.vertices:
            v.co = pivot + (v.co - pivot) * k
        ob.data.update()


def main():
    a = parse()
    body = bpy.data.objects[BODY]
    eyes = [bpy.data.objects[n] for n in EYES]
    H = a.height
    K = float(body.get("head_k", 1.0))

    # ---- 1. altura --------------------------------------------------------
    lo_z = min((body.matrix_world @ v.co).z for v in body.data.vertices)
    hi_z = max((body.matrix_world @ v.co).z for v in body.data.vertices)
    k = H / (hi_z - lo_z)
    print(f"altura {hi_z - lo_z:.4f} -> {H} (k={k:.4f})")
    scale_all([body, *eyes], k)
    bpy.context.view_layer.update()

    # ---- 2. anchos por altura --------------------------------------------
    # z como fraccion de la altura; fx = ancho, fy = profundidad.
    # Craneo estrecho (0,92-0,95), cuello de trabajador (1,10), torso con
    # cintura ancha (1,11) y extremidades mas robustas (1,06-1,09).
    curve = [
        (0.00, 1.02, 1.02),
        (0.09, 1.04, 1.03),
        (0.18, 1.06, 1.03),
        (0.27, 1.07, 1.04),
        (0.36, 1.08, 1.05),
        (0.45, 1.09, 1.06),
        (0.53, 1.09, 1.08),
        (0.60, 1.10, 1.10),
        (0.66, 1.11, 1.12),
        (0.71, 1.10, 1.09),
        (0.76, 1.08, 1.06),
        (0.795, 1.07, 1.06),
        (0.812, 1.10, 1.06),
        (0.826, 1.04, 1.02),
        (0.850, 0.99, 0.99),
        (0.880, 0.96, 0.97),
        (0.910, 0.935, 0.96),
        (0.950, 0.92, 0.95),
        (1.000, 0.91, 0.94),
    ]
    curve = [(z * H, fx, fy) for z, fx, fy in curve]
    for ob in [body, *eyes]:
        n = SC.band_scale(ob, curve)
        print(f"band_scale {ob.name}: {n} verts")

    # ---- 3. rostro mas adulto: menton 10 % mas abajo, coronilla 7 % abajo --
    L0 = SC.landmarks(body, eyes)
    chin0 = L0["chin"].z
    eye0 = L0["eye"].z
    top0 = L0["top"]
    print(f"pre-warp: menton {chin0:.3f} ojo {eye0:.3f} coronilla {top0:.3f}")
    points = [(chin0 - 0.11, chin0 - 0.11),
              (chin0, eye0 - (eye0 - chin0) * 1.10),
              (eye0, eye0),
              (top0 + 0.02, eye0 + (top0 + 0.02 - eye0) * 0.93)]
    for ob in [body, *eyes]:
        print(f"z_warp {ob.name}: {SC.z_warp(ob, points)} verts")
    bpy.context.view_layer.update()

    # ojos: 6 % mas pequenos y 2 mm mas hundidos, como en un adulto
    def eye_adjust(ob, factor, offset):
        mw = ob.matrix_world
        inv = mw.inverted()
        pts = [mw @ v.co for v in ob.data.vertices]
        c = sum(pts, Vector()) / len(pts)
        off = Vector(offset)
        for v, p in zip(ob.data.vertices, pts):
            v.co = inv @ (c + (p - c) * factor + off)
        ob.data.update()

    for e in eyes:
        eye_adjust(e, 0.91, (0, 0.002 * K, 0))

    L = SC.landmarks(body, eyes)
    H = L["height"]
    chin, nose, eye = L["chin"], L["nose"], L["eye"]
    print("landmarks: chin", tuple(round(c, 3) for c in chin),
          "nose", tuple(round(c, 3) for c in nose),
          "eye", tuple(round(c, 3) for c in eye),
          "top", round(L["top"], 3))

    # ---- 4. complexion ----------------------------------------------------
    body_passes = [
        {"kind": "normal", "at": (0, -0.030, 0.760 * H), "r": (0.170, 0.110, 0.070),
         "amount": 0.008, "mirror": False},                       # pecho
        {"kind": "normal", "at": (0.055, -0.072, 0.748 * H), "r": (0.075, 0.060, 0.050),
         "amount": 0.010},                                        # pectoral
        {"kind": "crease", "at": (0.052, -0.078, 0.727 * H), "r": (0.070, 0.030, 0.008),
         "amount": 0.003},                                        # surco bajo el pectoral
        {"kind": "normal", "at": (0, -0.048, 0.635 * H), "r": (0.165, 0.115, 0.080),
         "amount": 0.016, "mirror": False},                       # vientre
        {"kind": "normal", "at": (0, 0.050, 0.660 * H), "r": (0.150, 0.090, 0.120),
         "amount": 0.006, "mirror": False},                       # espalda
        # cuello de oficio: grueso y corto
        {"kind": "normal", "at": (0, 0.012, 0.818 * H), "r": (0.082, 0.092, 0.058),
         "amount": 0.011, "mirror": False},
        {"kind": "normal", "at": (0.085, 0.028, 0.793 * H), "r": (0.072, 0.082, 0.058),
         "amount": 0.012},                                        # trapecio
        {"kind": "normal", "at": (0.190, 0.005, 0.800 * H), "r": (0.080, 0.090, 0.070),
         "amount": 0.010},                                        # deltoides
        {"kind": "normal", "at": (0.225, 0.005, 0.720 * H), "r": (0.060, 0.075, 0.090),
         "amount": 0.009},                                        # biceps
        {"kind": "normal", "at": (0.300, 0.010, 0.575 * H), "r": (0.055, 0.070, 0.085),
         "amount": 0.007},                                        # antebrazo
        {"kind": "normal", "at": (0.090, 0.000, 0.360 * H), "r": (0.085, 0.110, 0.120),
         "amount": 0.008},                                        # cuadriceps
        {"kind": "normal", "at": (0.080, 0.020, 0.235 * H), "r": (0.065, 0.085, 0.090),
         "amount": 0.008},                                        # gemelo
    ]

    # ---- 5. rostro --------------------------------------------------------
    ey = eye.z
    cy = chin.z
    fy = -0.101            # plano frontal de la cara a la altura de los ojos
    face_passes = [
        # craneo: templos y parietal (la banda ya estrecho; esto redondea)
        {"kind": "pinch", "at": (0, 0.0, ey + 0.100), "r": (0.170, 0.170, 0.080),
         "amount": 0.030, "region": (ey + 0.035, 9.0)},
        {"kind": "flatten", "at": (0, 0.080, ey + 0.070), "r": (0.140, 0.100, 0.110),
         "amount": 0.28},
        {"kind": "normal", "at": (0.098, -0.030, ey + 0.060), "r": (0.040, 0.060, 0.055),
         "amount": -0.004},                                      # sien hundida
        # orejas: mas pequenas y pegadas (la base las trae de nino)
        {"kind": "scale", "at": (0.110, 0.014, ey + 0.004),
         "r": (0.030, 0.038, 0.048), "amount": 0.54},
        {"kind": "move", "at": (0.112, 0.014, ey + 0.004),
         "r": (0.032, 0.040, 0.050), "offset": (-0.011, 0.005, -0.001)},
        {"kind": "normal", "at": (0.120, -0.012, ey + 0.002), "r": (0.028, 0.040, 0.044),
         "amount": -0.005},                                      # pegar al craneo
        # frente con ligera inclinacion
        {"kind": "move", "at": (0, fy - 0.008, ey + 0.100), "r": (0.090, 0.050, 0.060),
         "offset": (0, 0.007, 0), "mirror": False},
        # arco superciliar marcado (hombre de 45)
        {"kind": "move", "at": (0.043, fy - 0.004, ey + 0.025), "r": (0.050, 0.045, 0.022),
         "offset": (0, -0.012, 0.001)},
        {"kind": "move", "at": (0.020, fy - 0.008, ey + 0.028), "r": (0.022, 0.038, 0.018),
         "offset": (0, -0.006, 0), "mirror": False},
        # cuenca hundida bajo el arco (empuja hacia dentro)
        {"kind": "normal", "at": (0.043, fy + 0.004, ey + 0.004), "r": (0.036, 0.030, 0.015),
         "amount": -0.0045},
        # parpado superior bajado: mirada relajada, no de asombro
        {"kind": "move", "at": (0.043, fy + 0.006, ey + 0.014), "r": (0.034, 0.024, 0.011),
         "offset": (0, 0, -0.0034)},
        # parpado inferior apenas subido
        {"kind": "move", "at": (0.043, fy + 0.006, ey - 0.023), "r": (0.032, 0.022, 0.009),
         "offset": (0, 0, 0.0020)},
        # parpado inferior con algo de bolsa (cansancio de oficio)
        {"kind": "normal", "at": (0.043, fy + 0.002, ey - 0.024), "r": (0.030, 0.026, 0.012),
         "amount": -0.002},
        # pomulos: marca osea, no mejilla de nino
        {"kind": "normal", "at": (0.079, fy + 0.030, ey - 0.012), "r": (0.048, 0.045, 0.032),
         "amount": 0.007},
        {"kind": "normal", "at": (0.090, fy + 0.030, ey - 0.055), "r": (0.050, 0.050, 0.045),
         "amount": -0.008},                                      # mejilla vaciada
        # mandibula ancha y angulosa
        {"kind": "normal", "at": (0.078, -0.030, cy + 0.062), "r": (0.050, 0.056, 0.038),
         "amount": 0.007},
        {"kind": "move", "at": (0.082, -0.024, cy + 0.058), "r": (0.040, 0.050, 0.036),
         "offset": (0.008, 0, 0)},
        # mejilla a la altura de la boca: hacia dentro, sin moflete
        {"kind": "normal", "at": (0.074, -0.045, cy + 0.030), "r": (0.036, 0.048, 0.030),
         "amount": -0.006},
        # menton ancho, no en punta
        {"kind": "move", "at": (0.026, -0.078, cy + 0.014), "r": (0.030, 0.040, 0.026),
         "offset": (0.007, -0.004, 0)},
        # lado de la cara plano: fuera mejilla redonda
        {"kind": "normal", "at": (0.098, -0.006, cy + 0.075), "r": (0.040, 0.070, 0.055),
         "amount": -0.006},
        # menton
        {"kind": "move", "at": (0, -0.088, cy + 0.012), "r": (0.028, 0.040, 0.028),
         "offset": (0, -0.011, -0.002), "mirror": False},
        {"kind": "normal", "at": (0, -0.086, cy + 0.042), "r": (0.026, 0.032, 0.016),
         "amount": -0.004, "mirror": False},                     # surco menton
        # nariz: puente alto, punta y alas
        {"kind": "move", "at": (0, nose.y + 0.012, nose.z + 0.042), "r": (0.021, 0.042, 0.046),
         "offset": (0, -0.020, 0.002), "mirror": False},
        {"kind": "move", "at": (0, nose.y - 0.001, nose.z + 0.002), "r": (0.019, 0.036, 0.020),
         "offset": (0, -0.016, -0.004), "mirror": False},
        {"kind": "move", "at": (0.020, nose.y + 0.016, nose.z - 0.006), "r": (0.015, 0.026, 0.015),
         "offset": (0.006, -0.004, 0), "mirror": True},
        {"kind": "normal", "at": (0, nose.y + 0.020, nose.z - 0.012), "r": (0.010, 0.014, 0.008),
         "amount": -0.003, "mirror": False},                     # bajo la nariz
        # labios: finos y anchos, de adulto
        {"kind": "move", "at": (0, -0.100, cy + 0.062), "r": (0.031, 0.026, 0.010),
         "offset": (0, -0.004, 0), "mirror": False},
        {"kind": "move", "at": (0, -0.100, cy + 0.044), "r": (0.029, 0.026, 0.010),
         "offset": (0, -0.004, 0), "mirror": False},
        {"kind": "crease", "at": (0, -0.098, cy + 0.053), "r": (0.036, 0.020, 0.004),
         "amount": 0.0025, "mirror": False},                     # linea de boca
        {"kind": "crease", "at": (0.040, -0.094, cy + 0.060), "r": (0.011, 0.018, 0.028),
         "amount": 0.0035},                                      # surco nasogeniano
    ]

    print("-- cuerpo")
    SC.apply(body, body_passes)
    print(f"-- rostro (k={K:.3f})")
    SC.apply(body, [head_pass(p, K, eye) for p in face_passes])

    # parpados: cerrar la abertura para que no haya ojos de nino
    ex = L["eye_gap"]
    for rad, amt in (((0.062, 0.075, 0.050), 0.34), ((0.040, 0.050, 0.032), 0.22)):
        n = SC.rim_close(body, [(ex, eye.y, ey), (-ex, eye.y, ey)],
                         tuple(c * K for c in rad), amount=amt, inner=0.004 * K)
        print(f"parpado r={rad} -> {n} verts")
    for sx in (1, -1):
        # relajar el anillo hinchado del parpado
        SC.relax(body, (ex * sx, eye.y, ey + 0.004 * K),
                 tuple(c * K for c in (0.056, 0.062, 0.042)),
                 iterations=2, factor=0.30)
    # surco palpebral: da edad y evita el ojo "pegado"
    SC.apply(body, [head_pass(
        {"kind": "crease", "at": (0.040, -0.0890, 1.5780),
         "r": (0.038, 0.026, 0.008), "amount": 0.0018}, K, eye)])

    SC.shade_smooth(body)
    for e in eyes:
        SC.shade_smooth(e)

    body.data.calc_loop_triangles()
    print(f"verts={len(body.data.vertices)} tris={len(body.data.loop_triangles)}")

    # altura exacta: el remapeo del craneo recorto ~1 cm
    lo = min((body.matrix_world @ v.co).z for v in body.data.vertices)
    hi = max((body.matrix_world @ v.co).z for v in body.data.vertices)
    kz = a.height / (hi - lo)
    if abs(kz - 1.0) > 1e-5:
        for ob in [body, *eyes]:
            for v in ob.data.vertices:
                v.co.z *= kz
            ob.data.update()
        print(f"altura corregida {hi - lo:.4f} -> {a.height} (kz={kz:.4f})")

    lo = min((body.matrix_world @ v.co).z for v in body.data.vertices)
    hi = max((body.matrix_world @ v.co).z for v in body.data.vertices)
    print(f"altura final {hi - lo:.4f}")

    # origen en el suelo y en el eje: los materiales usan coordenadas de objeto
    for ob in [body, *eyes]:
        ob.data.transform(ob.matrix_world)
        ob.matrix_world.identity()
        ob.data.update()

    out = os.path.abspath(a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print(f"@@SAVED@@ {out}")


main()
