"""Medidas de la base, para disenar las pasadas con numeros y no a ojo.

Uso:
    blender -b mateo_r01_base.blend -P measure.py
"""
import sys
import os

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sculpt as SC  # noqa: E402

ob = bpy.data.objects["GEO-Mateo"]
eyes = [bpy.data.objects["GEO-Mateo_eye.L"], bpy.data.objects["GEO-Mateo_eye.R"]]
L = SC.landmarks(ob, eyes)
mw = ob.matrix_world
pts = [mw @ v.co for v in ob.data.vertices]

print("== landmarks ==")
for k, v in L.items():
    if isinstance(v, Vector):
        print(f"  {k:8s} ({v.x:+.4f}, {v.y:+.4f}, {v.z:+.4f})")
    else:
        print(f"  {k:8s} {v:.4f}")

ey, cy, ny, top = L["eye"].z, L["chin"].z, L["nose"].z, L["top"]
print(f"\n== proporciones ==\n  altura {L['height']:.4f}  cabezas {L['height'] / (top - cy):.2f}")
print(f"  ojo-corona {top - ey:.4f}  ojo-menton {ey - cy:.4f}  menton-corona {top - cy:.4f}")

# ancho del craneo y la mandibula
for label, z0, z1 in (("craneo (ojo+3cm)", ey + 0.02, ey + 0.08),
                      ("pomulos", ey - 0.02, ey + 0.02),
                      ("mandibula", cy + 0.02, cy + 0.05),
                      ("menton", cy - 0.01, cy + 0.01)):
    band = [p for p in pts if z0 <= p.z <= z1]
    if band:
        print(f"  {label:18s} |x|max {max(abs(p.x) for p in band):.4f} "
              f"y=[{min(p.y for p in band):.4f},{max(p.y for p in band):.4f}]")

# orejas: |x| maximo sobre la linea del ojo, sin contar el craneo
for label, z in (("oreja", ey), ("oreja+1cm", ey + 0.01)):
    band = [p for p in pts if abs(p.z - z) < 0.006]
    if band:
        wide = max(band, key=lambda p: abs(p.x))
        print(f"  {label:18s} |x|max {abs(wide.x):.4f} en y={wide.y:.3f}")

print("\n== cuerpo ==")
for label, z in (("coronilla", 1.70), ("cuello", 1.50), ("hombros", 1.42),
                 ("pecho", 1.32), ("cintura", 1.15), ("cadera", 1.00),
                 ("muslo", 0.75), ("rodilla", 0.48), ("pantorrilla", 0.32),
                 ("tobillo", 0.10)):
    band = [p for p in pts if abs(p.z - z) < 0.012]
    if not band:
        continue
    xs = [p.x for p in band]
    ys = [p.y for p in band]
    # ancho del torso: solo el grupo central (|x| < 0.30)
    core = [p for p in band if abs(p.x) < 0.30]
    print(f"  {label:11s} z={z:.2f} ancho {max(xs) - min(xs):.3f} "
          f"prof {max(ys) - min(ys):.3f} "
          f"torso|x|max {max((abs(p.x) for p in core), default=0):.3f}")

# brazos: radio del antebrazo/biceps en el lado izquierdo
for label, z in (("biceps", 1.33), ("codo", 1.15), ("antebrazo", 1.02), ("muneca", 0.88)):
    band = [p for p in pts if abs(p.z - z) < 0.012 and p.x > 0.18]
    if band:
        print(f"  brazo {label:11s} z={z:.2f} x=[{min(p.x for p in band):.3f},"
              f"{max(p.x for p in band):.3f}] "
              f"grosor {max(p.y for p in band) - min(p.y for p in band):.3f}")

# manos y pies
band = [p for p in pts if p.z < 0.85 and p.x > 0.25]
if band:
    print(f"  mano z=[{min(p.z for p in band):.3f},{max(p.z for p in band):.3f}] "
          f"x=[{min(p.x for p in band):.3f},{max(p.x for p in band):.3f}]")
band = [p for p in pts if p.z < 0.06]
print(f"  pie largo y=[{min(p.y for p in band):.3f},{max(p.y for p in band):.3f}] "
      f"ancho {max(p.x for p in band) - min(p.x for p in band):.3f}")
