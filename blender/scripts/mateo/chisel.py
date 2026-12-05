"""Pasadas de Mateo sobre la base realista: 45 anos, robusto, gasfiter.

La base es un hombre adulto neutro, simetrico y de 7,2 cabezas. Aqui se le da
oficio y edad: mandibula ancha, menton con masa, nariz mas rotunda, parpados
relajados, surcos de los 45, cuello de cargar tubos y un torso con peso. Todo
se mide desde los landmarks del propio modelo, no desde constantes del set
estilizado.

Uso:
    blender -b mateo_r01_base.blend -P chisel.py -- --out mateo_r02_chisel.blend
"""
import argparse
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import sculpt as SC  # noqa: E402

BODY = "GEO-Mateo"
EYES = ("GEO-Mateo_eye.L", "GEO-Mateo_eye.R")


def parse():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--age", type=float, default=1.0)
    return p.parse_args(argv)


def face_passes(L, A):
    ey = L["eye"].z
    cy = L["chin"].z
    ny = L["nose"].y
    nz = L["nose"].z
    ex = L["eye_gap"]
    return [
        # ---- mandibula ancha, de hombre que aprieta la llave stilson
        {"kind": "move", "at": (0.052, 0.002, cy + 0.010), "r": (0.042, 0.058, 0.040),
         "offset": (0.007, 0.001, 0)},
        {"kind": "normal", "at": (0.052, -0.028, cy + 0.004), "r": (0.044, 0.048, 0.040),
         "amount": 0.003},
        {"kind": "move", "at": (0.036, -0.052, cy + 0.002), "r": (0.034, 0.042, 0.034),
         "offset": (0.003, -0.001, 0)},
        # ---- menton con masa, no en punta
        {"kind": "move", "at": (0, -0.096, cy + 0.010), "r": (0.030, 0.036, 0.026),
         "offset": (0, -0.004, -0.001), "mirror": False},
        {"kind": "normal", "at": (0.016, -0.094, cy + 0.006), "r": (0.020, 0.030, 0.024),
         "amount": 0.0025},
        {"kind": "crease", "at": (0, -0.110, cy + 0.030), "r": (0.030, 0.020, 0.012),
         "amount": 0.0012, "mirror": False},                  # surco mentolabial
        # cerrar la boca: la base trae una ranura de 1,5 mm que se ve en el
        # primer plano como un hueco iluminado
        {"kind": "move", "at": (0, -0.112, cy + 0.039), "r": (0.030, 0.020, 0.007),
         "offset": (0, 0, 0.0013), "mirror": False},
        # ---- nariz: puente alto, punta rotunda, alas anchas
        {"kind": "move", "at": (0, ny + 0.016, nz + 0.014), "r": (0.016, 0.030, 0.030),
         "offset": (0, -0.004, 0.001), "mirror": False},
        {"kind": "move", "at": (0, ny, nz), "r": (0.015, 0.022, 0.014),
         "offset": (0, -0.004, -0.001), "mirror": False},
        {"kind": "move", "at": (0.016, ny + 0.014, nz - 0.006), "r": (0.013, 0.020, 0.013),
         "offset": (0.004, -0.002, 0)},
        {"kind": "crease", "at": (0.013, ny + 0.010, nz - 0.013), "r": (0.009, 0.012, 0.007),
         "amount": 0.0018},                                   # surco del ala
        # ---- arco superciliar mas marcado
        {"kind": "normal", "at": (0.030, -0.098, ey + 0.014), "r": (0.032, 0.030, 0.013),
         "amount": 0.003},
        # ---- parpados: mirada relajada de cansado, no de asombro
        {"kind": "move", "at": (ex, -0.104, ey + 0.006), "r": (0.026, 0.015, 0.011),
         "offset": (0, 0.001, -0.0040)},
        {"kind": "crease", "at": (ex, -0.099, ey + 0.018), "r": (0.027, 0.013, 0.007),
         "amount": 0.0017},                                   # pliegue del parpado
        {"kind": "move", "at": (ex, -0.103, ey - 0.020), "r": (0.024, 0.013, 0.008),
         "offset": (0, 0, 0.0013)},                           # parpado inferior
        {"kind": "normal", "at": (ex, -0.100, ey - 0.026), "r": (0.024, 0.014, 0.010),
         "amount": 0.0016},                                   # bolsa bajo el ojo
        # ---- pomulos y mejilla con peso
        {"kind": "normal", "at": (0.052, -0.068, ey - 0.062), "r": (0.030, 0.036, 0.030),
         "amount": 0.003},
        {"kind": "normal", "at": (0.060, -0.048, ey - 0.044), "r": (0.030, 0.034, 0.026),
         "amount": -0.0020},                                  # vacio bajo el pomulo
        {"kind": "crease", "at": (0.030, -0.098, ey - 0.064), "r": (0.016, 0.022, 0.030),
         "amount": 0.0012},                                   # surco nasogeniano
        # ---- boca: labio superior definido, inferior lleno
        {"kind": "normal", "at": (0, -0.120, cy + 0.050), "r": (0.026, 0.014, 0.005),
         "amount": 0.0016, "mirror": False},
        {"kind": "normal", "at": (0, -0.118, cy + 0.036), "r": (0.024, 0.014, 0.007),
         "amount": 0.0020, "mirror": False},
        {"kind": "crease", "at": (0.026, -0.106, cy + 0.042), "r": (0.008, 0.012, 0.008),
         "amount": 0.0018},                                   # comisura
        {"kind": "crease", "at": (0.006, -0.122, cy + 0.060), "r": (0.004, 0.010, 0.010),
         "amount": 0.0012},                                   # columnas del filtrum
        # ---- frente y patas de gallo: edad
        {"kind": "crease", "at": (0, -0.104, ey + 0.042), "r": (0.048, 0.020, 0.005),
         "amount": 0.0012 * A, "mirror": False},
        {"kind": "crease", "at": (0, -0.103, ey + 0.058), "r": (0.042, 0.020, 0.005),
         "amount": 0.0010 * A, "mirror": False},
        {"kind": "crease", "at": (0.048, -0.086, ey + 0.002), "r": (0.010, 0.014, 0.012),
         "amount": 0.0014 * A},                               # patas de gallo
        # ---- orejas: pegadas al craneo y sin punta de elfo
        {"kind": "move", "at": (0.092, 0.006, ey), "r": (0.026, 0.032, 0.038),
         "offset": (-0.0022, 0.0008, 0)},
        {"kind": "move", "at": (0.086, 0.004, ey + 0.032), "r": (0.013, 0.015, 0.011),
         "offset": (0, 0, -0.0022)},
        {"kind": "move", "at": (0.086, 0.002, ey - 0.030), "r": (0.012, 0.014, 0.010),
         "offset": (0, 0, 0.0012)},
    ]


def body_passes(L, A):
    ey = L["eye"].z
    cy = L["chin"].z
    h = L["height"]
    return [
        # ---- cuello de oficio
        {"kind": "normal", "at": (0, 0.004, cy - 0.055), "r": (0.070, 0.080, 0.052),
         "amount": 0.004, "mirror": False},
        {"kind": "normal", "at": (0.070, 0.028, cy - 0.085), "r": (0.062, 0.072, 0.048),
         "amount": 0.004},                                    # trapecio
        # ---- hombros y brazos
        {"kind": "normal", "at": (0.185, 0.000, 1.420), "r": (0.058, 0.065, 0.060),
         "amount": 0.006},
        {"kind": "normal", "at": (0.222, -0.004, 1.330), "r": (0.048, 0.058, 0.075),
         "amount": 0.005},                                    # biceps
        {"kind": "normal", "at": (0.300, 0.000, 1.050), "r": (0.048, 0.053, 0.075),
         "amount": 0.005},                                    # antebrazo
        # ---- pecho y vientre con peso
        {"kind": "normal", "at": (0.052, -0.080, 1.372), "r": (0.090, 0.064, 0.064),
         "amount": 0.004},                                    # pectoral
        {"kind": "crease", "at": (0.058, -0.086, 1.332), "r": (0.066, 0.030, 0.010),
         "amount": 0.0011},                                   # pliegue suave
        {"kind": "normal", "at": (0, -0.062, 1.150), "r": (0.125, 0.095, 0.110),
         "amount": 0.011, "mirror": False},                    # vientre
        {"kind": "normal", "at": (0.100, 0.004, 1.120), "r": (0.075, 0.095, 0.105),
         "amount": 0.005},                                    # flancos
        {"kind": "normal", "at": (0, 0.060, 1.180), "r": (0.110, 0.070, 0.090),
         "amount": 0.004, "mirror": False},                    # espalda baja
        # ---- piernas
        {"kind": "normal", "at": (0.098, -0.010, 0.720), "r": (0.058, 0.070, 0.090),
         "amount": 0.004},
        {"kind": "normal", "at": (0.082, 0.030, 0.350), "r": (0.048, 0.058, 0.070),
         "amount": 0.004},                                    # gemelo
    ]


def age_mass(L, A):
    """45 anos y contextura robusta: peso en el tronco y descolgado del rostro.

    La base es un adulto joven y atletico. Estas pasadas no cambian la
    estructura (eso ya lo hacen face_passes y body_passes): agregan la grasa
    y la gravedad que separan a un hombre de 45 que carga tubos de un modelo
    de 25.
    """
    ey = L["eye"].z
    cy = L["chin"].z
    ex = L["eye_gap"]
    return [
        # ---- tronco: barriga baja y flancos, no six-pack
        {"kind": "normal", "at": (0, -0.058, 1.110), "r": (0.135, 0.100, 0.115),
         "amount": 0.0070 * A, "mirror": False},
        {"kind": "normal", "at": (0.098, 0.000, 1.095), "r": (0.070, 0.090, 0.100),
         "amount": 0.0055 * A},                              # flancos / salvavidas
        {"kind": "normal", "at": (0, 0.058, 1.130), "r": (0.115, 0.075, 0.095),
         "amount": 0.0045 * A, "mirror": False},              # espalda baja
        # ---- brazos de oficio: mas volumen, sobre todo antebrazo
        {"kind": "normal", "at": (0.205, -0.006, 1.392), "r": (0.052, 0.060, 0.062),
         "amount": 0.0040 * A},                               # deltoides
        {"kind": "normal", "at": (0.224, -0.006, 1.320), "r": (0.046, 0.056, 0.070),
         "amount": 0.0030 * A},                               # biceps
        {"kind": "normal", "at": (0.310, 0.000, 1.000), "r": (0.044, 0.050, 0.070),
         "amount": 0.0035 * A},                               # antebrazo
        {"kind": "normal", "at": (0.345, 0.004, 0.880), "r": (0.038, 0.042, 0.050),
         "amount": 0.0025 * A},                               # muneca
        # ---- cuello y nuca mas anchos
        {"kind": "normal", "at": (0, 0.010, cy - 0.060), "r": (0.072, 0.082, 0.050),
         "amount": 0.0030 * A, "mirror": False},
        # ---- muslos
        {"kind": "normal", "at": (0.092, -0.008, 0.700), "r": (0.056, 0.068, 0.100),
         "amount": 0.0030 * A},
        # ---- rostro: descolgado
        {"kind": "normal", "at": (0.050, -0.070, cy + 0.028), "r": (0.030, 0.030, 0.028),
         "amount": 0.0022 * A},                               # papada / jowl
        {"kind": "normal", "at": (0.058, -0.058, cy + 0.052), "r": (0.028, 0.030, 0.030),
         "amount": 0.0018 * A},                               # mejilla caida
        {"kind": "normal", "at": (ex, -0.098, ey - 0.024),
         "r": (0.026, 0.015, 0.011), "amount": 0.0012 * A},   # bolsa del parpado
        {"kind": "crease", "at": (0.032, -0.096, ey - 0.062), "r": (0.018, 0.024, 0.032),
         "amount": 0.0008 * A},                               # surco nasogeniano
        {"kind": "crease", "at": (0, -0.102, ey + 0.070), "r": (0.038, 0.020, 0.005),
         "amount": 0.0007 * A, "mirror": False},              # tercera linea de frente
    ]


def asymmetry(L):
    """Rompemos la simetria exacta del maniqui: nadie es espejo de si mismo."""
    ey = L["eye"].z
    cy = L["chin"].z
    nz = L["nose"].z
    ny = L["nose"].y
    return [
        {"kind": "move", "at": (0, ny, nz + 0.002), "r": (0.016, 0.020, 0.016),
         "offset": (0.0012, 0.0006, 0), "mirror": False},      # nariz desviada 1 mm
        {"kind": "move", "at": (0.030, -0.098, ey + 0.016), "r": (0.026, 0.020, 0.012),
         "offset": (0, 0, 0.0014), "mirror": False},           # ceja izquierda mas alta
        {"kind": "move", "at": (0.026, -0.108, cy + 0.042), "r": (0.010, 0.012, 0.010),
         "offset": (0, 0, 0.0010), "mirror": False},           # comisura
        {"kind": "move", "at": (0.185, 0, 1.418), "r": (0.060, 0.070, 0.070),
         "offset": (0.002, 0, -0.003), "mirror": False},       # hombro caido
        {"kind": "normal", "at": (0.050, -0.070, ey - 0.060), "r": (0.028, 0.034, 0.028),
         "amount": 0.0015, "mirror": False},                   # mejilla
    ]


def main():
    a = parse()
    body = bpy.data.objects[BODY]
    eyes = [bpy.data.objects[n] for n in EYES]
    L = SC.landmarks(body, eyes)
    print(f"landmarks: menton {L['chin'].z:.3f} nariz {L['nose'].y:.3f}/{L['nose'].z:.3f} "
          f"ojo {L['eye'].z:.3f} gap {L['eye_gap']:.3f} alto {L['height']:.3f}")

    print("-- cuerpo --")
    SC.apply(body, body_passes(L, a.age))
    print("-- peso y edad --")
    SC.apply(body, age_mass(L, a.age))
    print("-- rostro --")
    SC.apply(body, face_passes(L, a.age))
    print("-- asimetria --")
    SC.apply(body, asymmetry(L))

    # relajar las costuras que dejan las pasadas de mandibula y cuello
    SC.relax(body, (0.050, -0.030, L["chin"].z + 0.010), (0.050, 0.060, 0.045),
             iterations=2, factor=0.30)
    SC.relax(body, (0.0, 0.000, L["chin"].z - 0.060), (0.085, 0.095, 0.060),
             iterations=2, factor=0.28)

    SC.shade_smooth(body)
    out = os.path.abspath(a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print(f"@@SAVED@@ {out}")


if __name__ == "__main__":
    main()
