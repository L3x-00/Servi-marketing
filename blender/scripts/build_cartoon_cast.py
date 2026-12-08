"""Construye las variantes cartoon del elenco Servi (FASE 4.6.4 · 4.8).

Abre la base CC0 de Quaternius del pack indicado en la ficha (`pack`, por
defecto Modular Men), aplica el refinamiento cartoon (`servi.cartoon.refine`)
y guarda SOLO la variante derivada. El original nunca se escribe. Después
registra la variante en `library/items/servi-cartoon-<id>.json` y en
`library/catalog.json`.

    & $bl = "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe"

    # electricista (personaje del piloto P2) + stills de revisión
    & $bl -b -P blender\\scripts\\build_cartoon_cast.py -- --character electricista --qa

    # elenco civil (Doris y Bruno), uno por uno
    & $bl -b -P blender\\scripts\\build_cartoon_cast.py -- --character doris --qa
    & $bl -b -P blender\\scripts\\build_cartoon_cast.py -- --character bruno --qa

    # todo el elenco con luz verde (build = default)
    & $bl -b -P blender\\scripts\\build_cartoon_cast.py -- --all

    # ajustes de taller: tamaño de ojos, cabeza y sonrisa
    & $bl -b -P blender\\scripts\\build_cartoon_cast.py -- --character electricista --qa --eye-scale 1.15 --head-scale 1.08

Interruptores: --no-face (sin rostro cartoon), --keep-eyes (no ocultar los
ojos del pack), --face-style original|overlay, --quaternius <ruta> (raíz
alternativa de los packs).

Al terminar: python blender\\scripts\\library_index.py --verify --write
"""
import bpy
import bmesh
import hashlib
import json
import math
import os
import sys
from datetime import date
from mathutils import Matrix, Vector

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "blender", "scripts"))

from servi import cartoon as CT      # noqa: E402
from servi import cast as CAST       # noqa: E402
from servi import paths as P         # noqa: E402
from servi import studio as S        # noqa: E402


def arg(name, default=None):
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    for i, a in enumerate(argv):
        if a == name and i + 1 < len(argv):
            return argv[i + 1]
    return default


def flag(name):
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    return name in argv


def find_quaternius():
    """Raíz de los packs: primero storage/library (manifiestos y docs), luego
    la ruta que usa p2/build_scene.py. Se puede forzar con --quaternius."""
    cands = [
        os.path.join(REPO, "storage", "library", "quaternius"),
        os.path.join(REPO, "library", "quaternius"),
        r"D:\servi-marketing\storage\library\quaternius",
        r"D:\servi-marketing\library\quaternius",
    ]
    for c in cands:
        if os.path.isdir(os.path.join(c, "modular-men")):
            return c
    return cands[0]


# Aquí viven las bases de cada pack. Modular Men y Modular Women comparten
# layout; `Humanoid Rigs` es la variante de 51 huesos (no se usa para el
# AnimKit, pero se deja como último recurso para bases que solo existan ahí).
BASE_DIRS = (
    os.path.join("Individual Characters", "Blends"),
    os.path.join("Humanoid Rigs", "Individual Characters", "Blends"),
)

PACK_URLS = {
    "modular-men": "https://quaternius.com/packs/modularmen.html",
    "modular-women": "https://quaternius.com/packs/ultimatemodularwomen.html",
}


def resolve_base(qroot, spec):
    """Ruta real de la base según el pack de la ficha."""
    pack = spec.get("pack", "modular-men")
    for rel in BASE_DIRS:
        cand = os.path.join(qroot, pack, rel, spec["base"] + ".blend")
        if os.path.isfile(cand):
            return cand
    return None


def find_armature():
    for name in ("CharacterArmature", "Armature"):
        ob = bpy.data.objects.get(name)
        if ob and ob.type == "ARMATURE":
            return ob
    for ob in bpy.context.scene.objects:
        if ob.type == "ARMATURE":
            return ob
    return None


def reset_pose(arm):
    """Pose de reposo y sin animación: el refinamiento y los raycasts del
    rostro se miden sobre la base en reposo."""
    if arm.animation_data is not None:
        arm.animation_data_clear()
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()


def height_m():
    zs = []
    for ob in bpy.context.scene.objects:
        if ob.type == "MESH" and not ob.hide_render:
            for c in ob.bound_box:
                zs.append((ob.matrix_world @ Vector(c)).z)
    return round(max(zs) - min(zs), 3) if zs else None


def _print_stats(report):
    st = report["stats"]
    print("@@STATS@@", "tris base:", st["base_tris"],
          "· evaluados:", st["eval_tris"], "· huesos:", st["bones"])
    for name, b, e, hidden in st["objects"]:
        tag = " (oculto)" if hidden else ""
        print("@@STATS@@", "%-34s %6d -> %6d%s" % (name, b, e, tag))


# --------------------------------------------------------------------------- #
# poses de control (mismas matemáticas que blender/scripts/p2/anim.py::Rig;
# copiadas aquí porque anim.py ejecuta su main() al importarse)
# --------------------------------------------------------------------------- #
class MiniRig:
    def __init__(self, arm):
        self.arm = arm
        self.pb = arm.pose.bones
        for b in self.pb:
            b.rotation_mode = "QUATERNION"

    def reset(self):
        for b in self.pb:
            b.rotation_quaternion = (1, 0, 0, 0)
            b.location = (0, 0, 0)
            b.scale = (1, 1, 1)
        bpy.context.view_layer.update()

    def root(self, x=0.0, y=0.0, z=0.0):
        pb = self.pb["Root"]
        m = pb.matrix.copy()
        m.translation = Vector((x, y, z))
        pb.matrix = m
        bpy.context.view_layer.update()

    def bend(self, bone, axis, deg):
        pb = self.pb[bone]
        m = pb.matrix.copy()
        head = m.translation.copy()
        r = Matrix.Rotation(math.radians(deg), 3, Vector(axis).normalized())
        m3 = r @ m.to_3x3()
        out = m3.to_4x4()
        out.translation = head
        pb.matrix = out
        bpy.context.view_layer.update()

    def aim(self, bone, target, up=(0, 0, 1)):
        pb = self.pb[bone]
        head = pb.matrix.translation.copy()
        d = (Vector(target) - head)
        if d.length < 1e-5:
            return
        d.normalize()
        u = Vector(up).normalized()
        z = u - d * u.dot(d)
        if z.length < 1e-4:
            z = Vector((0, 1, 0)) - d * d.y
        z.normalize()
        x = d.cross(z).normalized()
        z = x.cross(d).normalized()
        m = Matrix((x, d, z)).transposed().to_4x4()
        m.translation = head
        pb.matrix = m
        bpy.context.view_layer.update()

    def arms(self, side, wrist, pole):
        up = self.pb["UpperArm." + side]
        lo = self.pb["LowerArm." + side]
        st = up.matrix.translation.copy()
        t = Vector(wrist)
        l1, l2 = up.bone.length, lo.bone.length
        v = t - st
        d = max(v.length, 1e-5)
        u = v / d
        dc = min(d, (l1 + l2) * 0.999)
        a = (l1 * l1 - l2 * l2 + dc * dc) / (2 * dc)
        h = math.sqrt(max(l1 * l1 - a * a, 0.0))
        p = Vector(pole)
        w = p - u * p.dot(u)
        if w.length < 1e-4:
            w = Vector((0, 0, -1)) - u * (-u.z)
        w.normalize()
        e = st + u * a + w * h
        self.aim("UpperArm." + side, e)
        self.aim("LowerArm." + side, t)

    def foot(self, side, dx=0.0, dy=0.0, dz=0.0):
        pb = self.pb["Foot." + side]
        m = pb.matrix.copy()
        m.translation = m.translation + Vector((dx, dy, dz))
        pb.matrix = m
        bpy.context.view_layer.update()

    def grip(self, side, amount=0.0, thumb=0.0):
        for f in ("Index", "Middle", "Ring", "Pinky"):
            for seg in (1, 2, 3, 4):
                pb = self.pb.get("%s%d.%s" % (f, seg, side))
                if not pb:
                    continue
                a = amount * (1.35 if seg == 1 else 1.0)
                if seg == 4:
                    a *= 0.7
                pb.rotation_quaternion = Matrix.Rotation(
                    math.radians(-a), 4, "X").to_quaternion()
        for seg in (1, 2, 3):
            pb = self.pb.get("Thumb%d.%s" % (seg, side))
            if not pb:
                continue
            pb.rotation_quaternion = Matrix.Rotation(
                math.radians(-thumb if seg == 1 else -thumb * 0.5), 4, "Z").to_quaternion()
        bpy.context.view_layer.update()


def pose_rest(rig):
    rig.reset()


def pose_grip(rig):
    rig.reset()
    rig.arms("R", (-0.26, -0.34, 1.16), (-1.0, 0.3, -0.3))
    rig.arms("L", (0.22, -0.06, 1.02), (1.0, 0.3, 0.0))
    rig.grip("R", 72, thumb=14)
    rig.grip("L", 18)


def pose_wave(rig):
    rig.reset()
    rig.bend("Torso", (1, 0, 0), -3)
    rig.arms("R", (-0.34, -0.14, 1.86), (-1.0, 0.4, 0.2))
    rig.grip("R", 6, thumb=-14)
    rig.arms("L", (0.20, -0.10, 1.05), (1.0, 0.3, 0.0))
    rig.grip("L", 16)


def pose_crouch(rig):
    rig.reset()
    rig.root(0, 0.02, -0.10)
    rig.foot("L", 0, 0, 0.06)
    rig.foot("R", 0, 0, 0.06)
    rig.bend("Hips", (1, 0, 0), 10)
    rig.bend("Abdomen", (1, 0, 0), 7)
    rig.bend("Torso", (1, 0, 0), 3)
    rig.bend("Head", (1, 0, 0), 6)
    rig.arms("R", (-0.28, -0.24, 1.05), (-1.0, 0.3, -0.3))
    rig.arms("L", (0.28, -0.24, 1.05), (1.0, 0.3, -0.3))
    rig.grip("L", 10)
    rig.grip("R", 16)


def _qa_material(name, color, rough=0.6):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is not None:
        b.inputs["Base Color"].default_value = (*color, 1.0)
        b.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*color, 1.0)
    return m


def grip_prop(arm):
    """Cilindro de prueba en la mano derecha: los dedos deben envolverlo sin
    atravesarlo (mismo emparentado que el destornillador de P2)."""
    old = bpy.data.objects.get("QA-grip-cyl")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16,
                          radius1=0.016, radius2=0.014, depth=0.16)
    me = bpy.data.meshes.new("QA-grip-cyl")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("QA-grip-cyl", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(_qa_material("QA-tool", (0.62, 0.64, 0.68), 0.35))
    ob.parent = arm
    ob.parent_type = "BONE"
    ob.parent_bone = "Wrist.R"
    ob.matrix_parent_inverse = Matrix.Identity(4)
    ob.rotation_mode = "XYZ"
    ob.rotation_euler = (math.radians(-90), 0, 0)
    ob.location = (0, 0.045, 0)
    return ob


def qa_stills(arm, spec):
    """Renders de revisión: turnaround, rostro, mano cerrada y deformaciones."""
    S.world(color="#14100D", strength=0.40)
    S.cyclorama(width=3.2, color="#201A15")
    bpy.context.view_layer.update()

    def bone_pos(name):
        pb = arm.pose.bones.get(name)
        if pb is None:
            return Vector((0.0, 0.0, 1.5))
        return arm.matrix_world @ pb.matrix.translation

    head_pos = bone_pos("Head")
    S.lights(target=(head_pos.x, head_pos.y, head_pos.z - 0.25))

    outdir = P.renders(os.path.join("characters", spec["id"]))
    cam_turn = S.camera("QA_turn", lens=50)
    S.aim(cam_turn, (0, 0, 0.92), azimuth=32, elevation=4, coverage=2.05)
    cam_front = S.camera("QA_front", lens=50)
    S.aim(cam_front, (0, 0, 0.92), azimuth=0, elevation=3, coverage=2.05)
    cam_face = S.camera("QA_face", lens=50)
    S.aim(cam_face, (head_pos.x, head_pos.y, head_pos.z),
          azimuth=6, elevation=2, coverage=0.46)

    S.render_setup(engine="BLENDER_EEVEE", samples=48, res=(540, 960),
                   view="AgX")
    rig = MiniRig(arm)

    pose_rest(rig)
    S.render_still(os.path.join(outdir, "rest_front.png"), cam=cam_front)
    print("@@STILL@@", "rest_front.png")
    S.render_still(os.path.join(outdir, "rest_3q.png"), cam=cam_turn)
    print("@@STILL@@", "rest_3q.png")
    S.render_still(os.path.join(outdir, "face_rest.png"), cam=cam_face)
    print("@@STILL@@", "face_rest.png")

    grip_prop(arm)
    pose_grip(rig)
    wrist = bone_pos("Wrist.R")
    cam_hand = S.camera("QA_hand", lens=50)
    S.aim(cam_hand, (wrist.x, wrist.y, wrist.z), azimuth=25, elevation=8,
          coverage=0.38)
    S.render_still(os.path.join(outdir, "hand_grip.png"), cam=cam_hand)
    print("@@STILL@@", "hand_grip.png")

    pose_wave(rig)
    S.render_still(os.path.join(outdir, "deform_wave.png"), cam=cam_turn)
    print("@@STILL@@", "deform_wave.png")
    pose_crouch(rig)
    S.render_still(os.path.join(outdir, "deform_crouch.png"), cam=cam_front)
    print("@@STILL@@", "deform_crouch.png")
    return outdir


# --------------------------------------------------------------------------- #
# registro en la biblioteca
# --------------------------------------------------------------------------- #
def _sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            block = fh.read(chunk)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def register(spec, blend_path, report):
    mid = "servi-cartoon-" + spec["id"]
    pack = spec.get("pack", "modular-men")
    rel = os.path.relpath(
        blend_path, os.path.join(REPO, "storage", "library")).replace(os.sep, "/")
    today = date.today().isoformat()
    item = {
        "id": mid,
        "name": "Servi %s Cartoon" % spec["label"],
        "kind": "character",
        "status": "preview",
        "source": {
            "platform": "derivado local (Quaternius CC0)",
            "url": PACK_URLS.get(pack, "https://quaternius.com/"),
            "author": "Quaternius (base CC0) · refinamiento Servi",
            "project": "Servi-marketing FASE 4.6.4 · 4.8",
            "downloaded_at": today,
        },
        "license": {
            "name": "CC0 1.0",
            "url": "https://creativecommons.org/publicdomain/zero/1.0/",
            "commercial": True,
            "modification": True,
            "redistribution": True,
            "attribution_required": False,
            "share_alike": False,
            "credit": "Quaternius (CC0)",
            "notes": "Derivado del pack %s (CC0). El original no se modifica."
                     % pack,
        },
        "derived_from": "cc0-quaternius-" + pack,
        "files": {
            "source": rel,
            "sha256": _sha256(blend_path),
            "bytes": os.path.getsize(blend_path),
            "format": "blend",
            "generated_by": "blender/scripts/build_cartoon_cast.py --character " + spec["id"],
        },
        "technical": {
            "tris": report["stats"]["eval_tris"],
            "base_tris": report["stats"]["base_tris"],
            "materials": len(bpy.data.materials),
            "bones": report["stats"]["bones"],
            "height_m": report.get("height_m"),
            "rigged": True,
            "faces": True,
            "hands": True,
            "clothing": True,
            "animations": len(bpy.data.actions),
            "engine": "Blender 5.x / EEVEE",
        },
        "previews": "characters/%s/renders" % spec["id"],
        "use": {"roles": spec.get("roles", []),
                "campaigns": spec.get("campaigns", [])},
        "notes": spec.get("notes", ""),
    }
    ipath = os.path.join(REPO, "library", "items", mid + ".json")
    os.makedirs(os.path.dirname(ipath), exist_ok=True)
    with open(ipath, "w", encoding="utf-8") as fh:
        json.dump(item, fh, ensure_ascii=False, indent=2)
    print("@@MANIFEST@@", ipath)

    cpath = os.path.join(REPO, "library", "catalog.json")
    cat = {"schema": 1, "updated": today, "count": 0, "items": []}
    if os.path.exists(cpath):
        with open(cpath, "r", encoding="utf-8") as fh:
            cat = json.load(fh)
    items = [i for i in cat.get("items", []) if i.get("id") != mid]
    items.append(item)
    cat["items"] = sorted(items, key=lambda i: i.get("id", ""))
    cat["count"] = len(items)
    cat["updated"] = today
    with open(cpath, "w", encoding="utf-8") as fh:
        json.dump(cat, fh, ensure_ascii=False, indent=2)
    print("@@CATALOG@@", cpath)


# --------------------------------------------------------------------------- #
# construcción
# --------------------------------------------------------------------------- #
def build_one(qroot, spec, opts):
    pack = spec.get("pack", "modular-men")
    base = resolve_base(qroot, spec)
    if base is None:
        print("@@ERROR@@", "no existe la base:", pack, "/", spec["base"])
        print("@@ERROR@@", "usa --quaternius <ruta> si el pack vive en otra carpeta")
        return False
    print("@@BUILD@@", spec["id"], "<-", base)
    bpy.ops.wm.open_mainfile(filepath=base)
    arm = find_armature()
    if arm is None:
        print("@@ERROR@@", "sin armadura en", base)
        return False
    reset_pose(arm)

    report = CT.refine(arm, spec, opts)
    report["height_m"] = height_m()
    _print_stats(report)

    # La variante vive SIEMPRE en la ruta canónica de storage (regla de
    # AGENTS.md y de los manifiestos), dentro del pack del personaje, aunque
    # la base se lea de otra carpeta.
    out_dir = os.path.join(REPO, "storage", "library", "quaternius",
                           pack, "variants")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, spec["blend_out"])
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print("@@SAVED@@", out)

    register(spec, out, report)
    if opts.get("qa"):
        qa_stills(arm, spec)
    return True


def main():
    qroot = arg("--quaternius") or find_quaternius()
    opts = {
        "qa": flag("--qa"),
        "face": not flag("--no-face"),
        "keep_eyes": flag("--keep-eyes"),
    }
    style = arg("--face-style")
    if style:
        opts["face_style"] = style
    for k in ("eye-scale", "head-scale", "smile"):
        v = arg("--" + k)
        if v is not None:
            opts[k.replace("-", "_")] = float(v)

    want = arg("--character")
    if want:
        if want not in CAST.CAST:
            print("@@ERROR@@", "personaje desconocido:", want,
                  "· disponibles:", ", ".join(CAST.CAST))
            return
        specs = [CAST.CAST[want]]
    elif flag("--all"):
        specs = [s for s in CAST.CAST.values() if s.get("build") == "default"]
    else:
        print(__doc__)
        return

    ok = 0
    for spec in specs:
        if build_one(qroot, spec, opts):
            ok += 1
    print("@@DONE@@", ok, "de", len(specs))
    print("siguiente: python blender\\scripts\\library_index.py --verify --write")


main()
