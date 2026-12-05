"""Diagnóstico 3: reproduce el build real (aplicar mods + join) y pinta los párpados.

Si los párpados desaparecen aquí pero no en `_probe_render.py`, el culpable está
en `apply_modifiers` o en `join`.
"""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from servi import character as C, materials as M, meshkit as mk, studio  # noqa: E402
from servi import paths as P  # noqa: E402

studio.reset()
coll = bpy.context.scene.collection
real = M.build_library()
lib = dict(real)
lib["skin"] = M.pbr("D_Skin", "#8A8A8A", rough=0.6)
lib["skin_shadow"] = M.pbr("D_Shadow", "#777777", rough=0.6)
lib["sclera"] = M.pbr("D_Sclera", "#00FF00", rough=0.5)
for k, v in (("polo", "#333333"), ("polo_dark", "#222222"), ("pants", "#333333"),
             ("cap", "#3A3A3A"), ("leather", "#4A4A4A"), ("rubber", "#222222"),
             ("hair", "#222222"), ("steel", "#888888")):
    lib[k] = M.pbr("D_" + k, v, rough=0.7)
lib["brow"] = M.pbr("D_Brow", "#FFFF00", rough=0.6)

data = C.build(lib, coll)
parts = data["parts"]
part_name = {}
for ob in parts:
    for vg in ob.vertex_groups:
        if vg.name.startswith("part:"):
            part_name[ob.name] = vg.name
            break

for ob in parts:
    mk.apply_modifiers(ob)

body = mk.join(parts, "DIAG_Body")

red = M.pbr("D_LidUp", "#FF0000", rough=0.6)
org = M.pbr("D_LidLo", "#FF8800", rough=0.6)
idx_up = len(body.data.materials)
body.data.materials.append(red)
idx_lo = idx_up + 1
body.data.materials.append(org)

vu = body.vertex_groups.get("part:lid_up_L")
vo = body.vertex_groups.get("part:lid_lo_L")
vu2 = body.vertex_groups.get("part:lid_up_R")
vo2 = body.vertex_groups.get("part:lid_lo_R")
sets = {}
for name, vg, idx in (("upL", vu, idx_up), ("loL", vo, idx_lo),
                      ("upR", vu2, idx_up), ("loR", vo2, idx_lo)):
    if vg is None:
        print("falta grupo", name)
        continue
    s = {v.index for v in body.data.vertices
         for g in v.groups if g.group == vg.index}
    sets[name] = s
    for poly in body.data.polygons:
        if all(i in s for i in poly.vertices):
            poly.material_index = idx
    print(name, len(s))

studio.world("#202020", 0.8)
studio.lights((0, 0, 1.48))
cam = studio.aim(studio.camera("DCam", 85), (0, -0.02, 1.49), 0, 1, 0.22)
bpy.context.scene.camera = cam
studio.render_setup(samples=8, res=(520, 520), look="None")
bpy.context.scene.render.filepath = os.path.join(P.renders("gasfitero"), "diag-eye3.png")
bpy.ops.render.render(write_still=True)
print("@@JSON@@{\"ok\":true}")
