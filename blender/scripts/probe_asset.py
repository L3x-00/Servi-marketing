"""Inspecciona un .blend de terceros sin modificarlo.

Uso:
    blender -b <archivo.blend> -P blender/scripts/probe_asset.py

Imprime un JSON con objetos, mallas, rigs, shape keys, materiales e imágenes
para decidir si un recurso sirve como base antes de adaptarlo.
"""
import json
import sys

import bpy


def _tri_count(ob):
    me = ob.data
    me.calc_loop_triangles()
    return len(me.loop_triangles)


def _mesh_info(ob):
    me = ob.data
    info = {
        "name": ob.name,
        "verts": len(me.vertices),
        "tris": _tri_count(ob),
        "materials": [m.name if m else None for m in me.materials],
        "uv_layers": [uv.name for uv in me.uv_layers],
        "vertex_groups": len(ob.vertex_groups),
        "dimensions": [round(v, 4) for v in ob.dimensions],
        "modifiers": [m.type for m in ob.modifiers],
        "shape_keys": [],
    }
    if me.shape_keys:
        info["shape_keys"] = [kb.name for kb in me.shape_keys.key_blocks]
    return info


def main():
    objs = []
    for ob in bpy.data.objects:
        e = {"name": ob.name, "type": ob.type,
             "parent": ob.parent.name if ob.parent else None,
             "collections": [c.name for c in ob.users_collection]}
        if ob.type == "MESH":
            e.update(_mesh_info(ob))
            e["hide_render"] = ob.hide_render
        elif ob.type == "ARMATURE":
            e["bones"] = len(ob.data.bones)
            e["deform_bones"] = sum(1 for b in ob.data.bones if b.use_deform)
            e["bone_sample"] = [b.name for b in ob.data.bones][:24]
            e["pose_bones"] = len(ob.pose.bones)
            e["bone_shapes"] = len({b.custom_shape for b in ob.pose.bones
                                    if b.custom_shape})
        elif ob.type == "CAMERA":
            e["lens"] = round(ob.data.lens, 1)
        objs.append(e)

    images = []
    for img in bpy.data.images:
        if img.name in {"Render Result", "Viewer Node"}:
            continue
        images.append({"name": img.name, "size": list(img.size),
                       "packed": bool(img.packed_file),
                       "filepath": img.filepath})

    missing = []
    for lib in bpy.data.libraries:
        missing.append({"name": lib.name, "path": lib.filepath,
                        "exists": __import__("os").path.exists(
                            bpy.path.abspath(lib.filepath))})

    arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
    preview = None
    if arm:
        preview = {"armature": arm.name,
                   "actions": [a.name for a in bpy.data.actions][:20],
                   "has_drivers": any(d.driver for d in arm.animation_data.drivers)
                   if arm.animation_data else False}

    data = {
        "file": bpy.data.filepath,
        "blender_version": list(bpy.data.version),
        "units": {"system": bpy.context.scene.unit_settings.system,
                  "scale": bpy.context.scene.unit_settings.scale_length},
        "counts": {t: sum(1 for o in bpy.data.objects if o.type == t)
                   for t in {"MESH", "ARMATURE", "CAMERA", "LIGHT", "EMPTY",
                             "CURVE"}},
        "meshes_tris": sum(_tri_count(o) for o in bpy.data.objects
                           if o.type == "MESH"),
        "objects": objs,
        "images": images,
        "libraries": missing,
        "rig": preview,
        "materials": len(bpy.data.materials),
    }
    print("@@JSON@@" + json.dumps(data, ensure_ascii=False))
    sys.stdout.flush()


main()
