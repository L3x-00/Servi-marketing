"""Perfil Y de la cara alrededor del ojo izquierdo, para ver si la cuenca existe."""
import bpy

body = bpy.data.objects["SRV_Gasfitero_Body"]
me = body.data
names = [m.name if m else "" for m in me.materials]
skin = {i for i, n in enumerate(names) if n == "SRV_Skin"}
head_v = set()
for p in me.polygons:
    if p.material_index in skin:
        head_v.update(p.vertices)

cx, cz = 0.0455, 1.482
print("z      min_y    (x dentro de 1.5 cm del ojo)")
for k in range(-8, 9):
    z0 = cz + k * 0.005
    ys = [me.vertices[i].co.y for i in head_v
          if abs(me.vertices[i].co.z - z0) < 0.004
          and abs(me.vertices[i].co.x - cx) < 0.015]
    if ys:
        print(f"{z0:.3f}  {min(ys):+.4f}  n={len(ys)}")

print("esfera del ojo: frente teorico", -0.072 - 0.025)
print("@@JSON@@{\"ok\":true}")
