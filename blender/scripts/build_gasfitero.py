"""Construye el gasfitero piloto completo y guarda el .blend.

Uso (headless):

    blender -b --factory-startup -P blender/scripts/build_gasfitero.py

Escribe en `storage/blender/gasfitero/` (fuera de Git) y devuelve un JSON con
métricas. No renderiza: eso lo hace `render_views.py` sobre el .blend guardado.
"""
import json
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from servi import character, meshkit as mk, materials as M, paths, rig, studio  # noqa: E402

SLUG = "gasfitero"


def _apply_all(parts):
    for o in parts:
        mk.apply_modifiers(o)


def _place_prop(ob, palm, forward, up_hint=Vector((0, 0, 1))):
    """Orienta un prop apoyado en la palma."""
    z = Vector(forward).normalized()
    x = up_hint.cross(z)
    if x.length < 1e-6:
        x = Vector((1, 0, 0))
    x.normalize()
    y = z.cross(x).normalized()
    from mathutils import Matrix
    ob.matrix_world = Matrix((
        (x.x, y.x, z.x, palm.x),
        (x.y, y.y, z.y, palm.y),
        (x.z, y.z, z.z, palm.z),
        (0, 0, 0, 1),
    ))


def main():
    studio.reset()
    root = studio.collection("SRV_Gasfitero")
    geo = studio.collection("SRV_Gasfitero_Geo", root)
    studio.collection("SRV_Studio")

    lib = M.build_library()
    data = character.build(lib, geo)
    parts, props = data["parts"], data["props"]

    _apply_all(parts)
    _apply_all(props)

    body = mk.join(parts, "SRV_Gasfitero_Body")
    mk.uv_unwrap(body)

    arm = rig.build_armature("SRV_Gasfitero_Rig", root)
    report = {}
    body, part_of = rig.skin(body, arm, report)
    keys = rig.add_expression_keys(body, arm, part_of)

    # props: la llave cuelga del cinturón; el teléfono queda en la mano izquierda
    # para las actuaciones futuras, oculto en el render de aprobación.
    wrench_parts = [p for p in props if "Wrench" in p.name]
    phone_parts = [p for p in props if "Phone" in p.name]
    wrench = mk.join(wrench_parts, "SRV_LlaveInglesa")
    phone = mk.join(phone_parts, "SRV_Telefono")
    for ob in (wrench, phone):
        mk.uv_unwrap(ob)

    from mathutils import Euler, Matrix
    wrench.matrix_world = (Matrix.Translation(Vector((-0.126, -0.101, 0.872)))
                           @ Euler((0.04, 0.11, 0.0)).to_matrix().to_4x4())
    rig.attach_prop(wrench, arm, "hips")

    jl = character.hand_joints(1)
    _place_prop(phone, jl["palm_end"] + Vector((0, -0.020, 0)), Vector((0, 0, 1)))
    rig.attach_prop(phone, arm, "hand.L")
    phone.hide_render = True

    # estudio
    studio.cyclorama()
    studio.world()
    studio.lights((0, 0, 1.02))

    cams = {
        "front": studio.aim(studio.camera("CAM_Front", 50), (0, 0, 0.86), 0, 3, 1.98),
        "three_quarter": studio.aim(studio.camera("CAM_ThreeQuarter", 55), (0, 0, 0.86), 36, 5, 1.98),
        "side": studio.aim(studio.camera("CAM_Side", 55), (0, 0, 0.86), 90, 3, 1.98),
        "back": studio.aim(studio.camera("CAM_Back", 55), (0, 0, 0.86), 180, 3, 1.98),
        "face": studio.aim(studio.camera("CAM_Face", 85), (0, -0.02, 1.500), 8, 1, 0.38),
    }
    studio.focus(cams["face"], cams["face"].get("servi_distance", 1.3))
    bpy.context.scene.camera = cams["front"]

    studio.render_setup(samples=64, res=(1200, 1600), look="AgX - Medium High Contrast")

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 90

    out = paths.blend(SLUG)
    paths.ensure(paths.asset_dir(SLUG))
    bpy.ops.wm.save_as_mainfile(filepath=out)

    stats = mk.stats(body)
    stats.update({
        "blend": out,
        "bones": len(arm.data.bones),
        "bones_deform": report.get("bones_deform"),
        "unassigned": report.get("unassigned"),
        "unassigned_parts": report.get("unassigned_parts"),
        "shape_keys": keys,
        "materials": len(body.data.materials),
        "wrench_tris": mk.stats(wrench)["tris"],
        "phone_tris": mk.stats(phone)["tris"],
        "height": round(max(v.co.z for v in body.data.vertices), 4),
    })
    print("@@JSON@@" + json.dumps(stats, separators=(",", ":")))


if __name__ == "__main__":
    main()
