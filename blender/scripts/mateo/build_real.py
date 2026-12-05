"""Base de Mateo: cuerpo realista del bundle, una sola malla continua.

Se abandona el ensamblado cuerpo estilizado + cabeza suelta: la cabeza del
cuerpo realista ya trae nariz, labios, parpados y orejas modelados, los ojos
miden 24 mm (un ojo adulto, no el de 77 mm del set estilizado) y las manos y
los pies vienen unidos, sin costuras que disimular.

El multires del bundle se aplica para esculpir sobre la densidad final.

Uso:
    blender -b <bundle.blend> -P blender/scripts/mateo/build_real.py -- \
        --out storage/blender/mateo/mateo_r01_base.blend [--height 1.70]
"""
import argparse
import os
import sys

import bpy
from mathutils import Matrix, Vector

BODY = "GEO-body_male_realistic"
EYES = (BODY + ".eye.L", BODY + ".eye.R")


def parse():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--height", type=float, default=1.70)
    p.add_argument("--no-multires", action="store_true")
    return p.parse_args(argv)


def isolate(names):
    for ob in list(bpy.data.objects):
        if ob.name not in names:
            bpy.data.objects.remove(ob, do_unlink=True)


def bake_transform(ob):
    ob.data.transform(ob.matrix_world)
    ob.matrix_world = Matrix.Identity(4)
    ob.data.update()


def verts_world(objs):
    out = []
    for ob in objs:
        mw = ob.matrix_world
        out.extend(mw @ v.co for v in ob.data.vertices)
    return out


def bbox(objs):
    vs = verts_world(objs)
    lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    return lo, hi


def dims(ob):
    vs = verts_world([ob])
    return (max(v.z for v in vs) - min(v.z for v in vs))


def main():
    a = parse()
    isolate([BODY, *EYES])

    body = bpy.data.objects[BODY]
    eyes = [bpy.data.objects[n] for n in EYES]

    for ob in [body, *eyes]:
        if ob.parent:
            mw = ob.matrix_world.copy()
            ob.parent = None
            ob.matrix_world = mw
        if ob.animation_data:
            ob.animation_data_clear()
        bake_transform(ob)

    if not a.no_multires:
        bpy.context.view_layer.objects.active = body
        for m in list(body.modifiers):
            if m.type == "MULTIRES":
                m.levels = m.render_levels = 1
                with bpy.context.temp_override(object=body, active_object=body):
                    bpy.ops.object.modifier_apply(modifier=m.name)
                print(f"multires aplicado (nivel 1): {len(body.data.vertices)} verts")
            else:
                print(f"modificador conservado: {m.type}")

    for m in list(body.modifiers):
        if m.type != "MULTIRES":
            body.modifiers.remove(m)

    # escala a la altura pedida y apoyo en el piso
    h0 = dims(body)
    s = a.height / h0
    for ob in [body, *eyes]:
        ob.data.transform(Matrix.Scale(s, 4))
        ob.data.update()
    lo, hi = bbox([body, *eyes])
    off = Vector((-(lo.x + hi.x) / 2.0, -(lo.y + hi.y) / 2.0, -lo.z))
    for ob in [body, *eyes]:
        ob.data.transform(Matrix.Translation(off))
        ob.data.update()
        ob.location = (0, 0, 0)

    body.name = "GEO-Mateo"
    body.data.name = "GEO-Mateo"
    body["head_k"] = 1.0
    for i, ob in enumerate(eyes, start=1):
        ob.name = f"GEO-Mateo_eye.{'L' if i == 1 else 'R'}"
        ob.data.name = ob.name

    lo, hi = bbox([body])
    body.data.calc_loop_triangles()
    print(f"alto={hi.z - lo.z:.4f} m  z=[{lo.z:.3f},{hi.z:.3f}]  escala={s:.5f}")
    print(f"verts={len(body.data.vertices)} tris={len(body.data.loop_triangles)}")
    for ob in eyes:
        print(f"{ob.name}: centro z={ob.matrix_world.translation.z:.4f}")

    out = os.path.abspath(a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print(f"@@SAVED@@ {out}")


if __name__ == "__main__":
    main()
