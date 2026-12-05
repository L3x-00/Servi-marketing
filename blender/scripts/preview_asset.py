"""Previsualizaciones comparables de un personaje de terceros.

Abre un .blend (o importa un .obj) y lo renderiza con el mismo estudio que
usamos para Servi: ciclorama, tres puntos cálidos, EEVEE, misma resolución.
No guarda el archivo original.

Uso:
    blender -b <asset.blend> -P blender/scripts/preview_asset.py -- \
        --slug victoria --views front side three_quarter face hands \
        [--obj ruta.obj] [--clay] [--samples 24] [--res 700 933] [--scale 0.1]

Salida: storage/library/previews/<slug>/<view>.png (+ preview.json)
"""
import argparse
import json
import os
import sys

import bpy
from mathutils import Vector

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(SCRIPTS))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

from servi import studio as S  # noqa: E402

SKIP_PREFIX = ("WGT", "LTC", "HLP", "META", "GEO-rig")


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--slug", required=True)
    p.add_argument("--views", nargs="*",
                   default=["front", "three_quarter", "side", "back", "face",
                            "hands"])
    p.add_argument("--obj", default=None,
                   help="importar OBJ en vez de usar el .blend")
    p.add_argument("--groups", nargs="*", default=None,
                   help="grupos 'g' del OBJ que se conservan (p.ej. body)")
    p.add_argument("--clay", action="store_true", help="material gris unico")
    p.add_argument("--fast", action="store_true",
                   help="desactiva particulas, geometria nodal y drivers")
    p.add_argument("--only", nargs="*", default=None,
                   help="conservar solo objetos cuyo nombre empiece por alguno "
                        "de estos prefijos (util en bundles con varios assets)")
    p.add_argument("--samples", type=int, default=24)
    p.add_argument("--res", nargs=2, type=int, default=[700, 933])
    p.add_argument("--out", default=None)
    p.add_argument("--no-floor", action="store_true")
    p.add_argument("--scale", type=float, default=0.0,
                   help="escala manual; por defecto 0.1 si el alto supera 3 m")
    return p.parse_args(argv)


# --------------------------------------------------------------------------- #
# limpieza
# --------------------------------------------------------------------------- #
def purge_scene_lighting():
    for ob in list(bpy.data.objects):
        if ob.type in {"LIGHT", "CAMERA"}:
            bpy.data.objects.remove(ob, do_unlink=True)


def simplify(objs):
    """Quita lo que bloquea la evaluacion en assets de film.

    Particulas de pelo (miles de hebras) y geometria nodal con drivers roscados
    pueden tardar minutos o colgar la evaluacion. Para comparar silueta, ropa y
    rostro no hacen falta.
    """
    dropped = {"particles": 0, "nodes": 0, "drivers": 0}
    for ob in bpy.data.objects:
        for m in ob.modifiers:
            if m.type in {"PARTICLE_SYSTEM", "NODES"}:
                if m.type == "PARTICLE_SYSTEM":
                    dropped["particles"] += 1
                else:
                    dropped["nodes"] += 1
                m.show_viewport = False
                m.show_render = False
        if ob.animation_data and ob.animation_data.drivers:
            dropped["drivers"] += len(ob.animation_data.drivers)
            ob.animation_data_clear()
    for mat in bpy.data.materials:
        if mat.animation_data and mat.animation_data.drivers:
            dropped["drivers"] += len(mat.animation_data.drivers)
            mat.animation_data_clear()
    return dropped


def character_meshes(only=None):
    out = []
    for ob in bpy.data.objects:
        if ob.type != "MESH" or ob.hide_render:
            continue
        if ob.name.startswith(SKIP_PREFIX):
            continue
        if only and not any(ob.name.startswith(p) for p in only):
            continue
        cols = " ".join(c.name.lower() for c in ob.users_collection)
        if "widget" in cols or "helper" in cols:
            continue
        if len(ob.data.vertices) < 8:
            continue
        out.append(ob)
    return out


def bbox(objs):
    lo = Vector((1e9, 1e9, 1e9))
    hi = Vector((-1e9, -1e9, -1e9))
    for ob in objs:
        mw = ob.matrix_world
        for corner in ob.bound_box:
            v = mw @ Vector(corner)
            lo = Vector((min(lo.x, v.x), min(lo.y, v.y), min(lo.z, v.z)))
            hi = Vector((max(hi.x, v.x), max(hi.y, v.y), max(hi.z, v.z)))
    return lo, hi


def bone_point(names, prefer="tail"):
    for arm in bpy.data.objects:
        if arm.type != "ARMATURE":
            continue
        for b in arm.data.bones:
            low = b.name.lower()
            if any(n in low for n in names):
                p = b.tail_local if prefer == "tail" else b.head_local
                return arm.matrix_world @ p
    return None


def apply_clay(objs):
    mat = bpy.data.materials.get("PREVIEW_Clay")
    if mat is None:
        mat = bpy.data.materials.new("PREVIEW_Clay")
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (0.62, 0.60, 0.58, 1)
        bsdf.inputs["Roughness"].default_value = 0.62
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.35
    for ob in objs:
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    return mat


# --------------------------------------------------------------------------- #
# vistas
# --------------------------------------------------------------------------- #
def build_views(height, lo, hi, want):
    """Devuelve {nombre: (target, azimuth, elevation, coverage, lens)}."""
    ctr_z = (lo.z + hi.z) / 2
    head = bone_point(("head",), "tail")
    if head is None:
        head = Vector((0, 0, hi.z - 0.11))
    face_t = Vector((0, (lo.y + hi.y) / 2, head.z - 0.045))

    hand = bone_point(("wrist",), "head")
    if hand is None:
        hand = Vector((hi.x * 0.55, (lo.y + hi.y) / 2, lo.z + height * 0.44))
    hand_t = Vector((hand.x + (0.07 if hand.x >= 0 else -0.07), hand.y, hand.z))

    table = {
        "front": (Vector((0, 0, ctr_z)), 0, 6, height * 1.06, 50),
        "three_quarter": (Vector((0, 0, ctr_z)), 34, 6, height * 1.06, 50),
        "side": (Vector((0, 0, ctr_z)), 90, 4, height * 1.06, 50),
        "back": (Vector((0, 0, ctr_z)), 180, 6, height * 1.06, 50),
        "body": (Vector((0, 0, ctr_z)), 12, 4, height * 1.02, 60),
        "face": (face_t, 14, 2, 0.42, 85),
        "face_side": (face_t, 78, 2, 0.42, 85),
        "hands": (hand_t, 40, 0, 0.32, 85),
    }
    return {k: table[k] for k in want if k in table}


def main():
    args = parse_args()
    outdir = args.out or os.path.join(ROOT, "storage", "library", "previews",
                                      args.slug)
    os.makedirs(outdir, exist_ok=True)

    if args.obj:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        if args.groups:
            import assetkit
            assetkit.import_obj_groups(args.obj, keep=tuple(args.groups),
                                       object_name=args.slug)
        else:
            try:
                bpy.ops.wm.obj_import(filepath=args.obj,
                                      forward_axis="NEGATIVE_Z", up_axis="Y")
            except AttributeError:
                bpy.ops.import_scene.obj(filepath=args.obj)
            for ob in bpy.data.objects:
                ob.select_set(True)
            bpy.context.view_layer.objects.active = (
                bpy.context.selected_objects[0])
            bpy.ops.object.transform_apply(location=False, rotation=True,
                                           scale=True)
        bpy.context.view_layer.update()

    purge_scene_lighting()
    if args.only:
        for ob in bpy.data.objects:
            if ob.type == "MESH" and not any(
                    ob.name.startswith(p) for p in args.only):
                ob.hide_render = True
    simplified = simplify(character_meshes(args.only)) if args.fast else None
    bpy.context.scene.frame_set(1)

    objs = character_meshes(args.only)
    if not objs:
        raise SystemExit("no hay mallas visibles")

    lo, hi = bbox(objs)
    height = max(hi.z - lo.z, 0.01)
    s = args.scale or (0.1 if height > 3.0 else 1.0)
    if abs(s - 1.0) > 1e-6:
        for ob in bpy.data.objects:
            if ob.parent is None:
                ob.scale = tuple(v * s for v in ob.scale)
                ob.location = tuple(v * s for v in ob.location)
        bpy.context.view_layer.update()
        lo, hi = bbox(objs)
        height = max(hi.z - lo.z, 0.01)

    # apoyar en el suelo sin tocar X/Y
    dx = -(lo.x + hi.x) / 2
    dy = -(lo.y + hi.y) / 2
    dz = -lo.z
    if max(abs(dx), abs(dy), abs(dz)) > 0.001:
        for ob in bpy.data.objects:
            if ob.parent is None:
                ob.location.x += dx
                ob.location.y += dy
                ob.location.z += dz
        bpy.context.view_layer.update()
        lo, hi = bbox(objs)

    if args.clay:
        apply_clay(objs)

    S.world("#141210", 0.55)
    if not args.no_floor:
        S.cyclorama(width=max(4.0, height * 2.4))
    S.lights(target=(0, 0, (lo.z + hi.z) / 2))
    S.render_setup(engine="BLENDER_EEVEE", samples=args.samples,
                   res=tuple(args.res), view="AgX")

    cam = S.camera("PREVIEW_Cam", lens=50.0)
    views = build_views(height, lo, hi, args.views)
    report = {"slug": args.slug, "height_m": round(height, 4),
              "bbox": [[round(v, 4) for v in lo], [round(v, 4) for v in hi]],
              "meshes": len(objs), "tris": 0, "clay": bool(args.clay),
              "scale": s, "views": {}}
    for ob in objs:
        ob.data.calc_loop_triangles()
        report["tris"] += len(ob.data.loop_triangles)
    if simplified:
        report["simplified"] = simplified

    for name, (t, az, el, cov, lens) in views.items():
        cam.data.lens = lens
        S.aim(cam, t, azimuth=az, elevation=el, coverage=cov, margin=1.0)
        path = os.path.join(outdir, f"{name}.png")
        S.render_still(path, cam=cam)
        report["views"][name] = os.path.basename(path)
        print(f"@@VIEW@@ {name} -> {path}")

    with open(os.path.join(outdir, "preview.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    print("@@JSON@@" + json.dumps(report, ensure_ascii=False))


main()
