"""Esqueleto, pesos y expresiones del gasfitero.

Dos decisiones que conviene entender:

**Pesos analíticos, no "bone heat".** Como la malla se construye por partes, cada
vértice sabe a qué parte pertenece (`part:*`). Eso permite calcular los pesos con
una gaussiana sobre los huesos candidatos de esa parte. Es determinista, no falla
en mallas kitbash y no deja vértices sin peso. Después se normaliza, se recortan
las influencias menores a 0.01 y se limita a 4 huesos (requisito de GLB móvil).

**Expresiones por shape keys, no por huesos faciales.** El GLB exporta morph
targets y React Three Fiber los puede animar por frame sin depender de un rig
facial completo. Los huesos de párpado, ceja y ojo quedan en el esqueleto para
miradas y parpadeos puntuales; los gestos de boca van por shape keys.
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

from . import character as C

# --------------------------------------------------------------------------- #
# esqueleto
# --------------------------------------------------------------------------- #
FINGER_BONES = ["index", "middle", "ring", "pinky", "thumb"]


def _finger_bones(side):
    tag = "L" if side > 0 else "R"
    j = C.hand_joints(side)
    out = []
    for name in FINGER_BONES:
        pts = j[name]
        for i in range(len(pts) - 1):
            bname = f"{name}_{i + 1:02d}.{tag}"
            parent = f"{name}_{i:02d}.{tag}" if i else f"hand.{tag}"
            out.append((bname, pts[i], pts[i + 1], parent, i == 0, True))
    return out


def bone_table():
    """(nombre, head, tail, padre, conectado, deform)."""
    B = [
        ("root", (0, 0, 0), (0, -0.20, 0), None, False, False),
        ("hips", (0, 0, 0.800), (0, 0, 0.945), "root", False, True),
        ("spine", (0, 0, 0.945), (0, 0, 1.060), "hips", True, True),
        ("chest", (0, 0, 1.060), (0, 0, 1.225), "spine", True, True),
        ("neck", (0, 0, 1.225), (0, 0, 1.305), "chest", True, True),
        ("head", (0, 0, 1.305), (0, 0, 1.620), "neck", True, True),
        ("jaw", (0, -0.004, 1.382), (0, -0.066, 1.348), "head", False, True),
    ]
    for s in (1, -1):
        tag = "L" if s > 0 else "R"
        e = C.J["elbow"]
        w = C.J["wrist"]
        elbow = Vector((s * e[0], e[1], e[2]))
        wrist = Vector((s * w[0], w[1], w[2]))
        wrist_v, down, _across, _pn = C.hand_frame(s)
        B += [
            (f"clavicle.{tag}", (s * 0.020, 0.0, 1.218), (s * 0.128, 0.004, 1.240),
             "chest", False, True),
            (f"upperarm.{tag}", (s * 0.128, 0.004, 1.240), tuple(elbow),
             f"clavicle.{tag}", True, True),
            (f"forearm.{tag}", tuple(elbow), tuple(wrist), f"upperarm.{tag}", True, True),
            (f"hand.{tag}", tuple(wrist), tuple(wrist_v + down * C.PALM_LEN),
             f"forearm.{tag}", True, True),
            (f"thigh.{tag}", (s * 0.086, 0.0, 0.800), (s * 0.096, -0.010, C.J["knee"]),
             "hips", False, True),
            (f"shin.{tag}", (s * 0.096, -0.010, C.J["knee"]), (s * 0.101, 0.012, 0.105),
             f"thigh.{tag}", True, True),
            (f"foot.{tag}", (s * 0.101, 0.012, 0.105), (s * 0.101, -0.075, 0.040),
             f"shin.{tag}", True, True),
            (f"toe.{tag}", (s * 0.101, -0.075, 0.040), (s * 0.101, -0.160, 0.036),
             f"foot.{tag}", True, True),
            (f"eye.{tag}", (s * C.EYE_X, C.EYE_Y, C.EYE_Z),
             (s * C.EYE_X, C.EYE_Y - 0.065, C.EYE_Z), "head", False, True),
            (f"lid_up.{tag}", (s * C.EYE_X, C.EYE_Y - 0.001, C.EYE_Z + C.EYE_R),
             (s * C.EYE_X, C.EYE_Y - 0.018, C.EYE_Z - 0.002), "head", False, True),
            (f"lid_lo.{tag}", (s * C.EYE_X, C.EYE_Y - 0.001, C.EYE_Z - C.EYE_R),
             (s * C.EYE_X, C.EYE_Y - 0.018, C.EYE_Z + 0.002), "head", False, True),
            (f"brow.{tag}", (s * 0.0425, -0.090, 1.512), (s * 0.0425, -0.110, 1.512),
             "head", False, True),
        ]
        B += _finger_bones(s)
    return B


def build_armature(name="SRV_Gasfitero_Rig", coll=None):
    arm_data = bpy.data.armatures.new(name)
    arm = bpy.data.objects.new(name, arm_data)
    (coll or bpy.context.scene.collection).objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones
    for bname, head, tail, parent, connected, deform in bone_table():
        b = eb.new(bname)
        b.head = Vector(head)
        b.tail = Vector(tail)
        b.use_deform = deform
        if parent:
            b.parent = eb[parent]
            b.use_connect = bool(connected) and (eb[parent].tail - b.head).length < 1e-5
    # roll consistente: Z local hacia arriba del mundo en todos los huesos
    for b in eb:
        b.select = True
    try:
        bpy.ops.armature.calculate_roll(type="GLOBAL_POS_Z")
    except RuntimeError:
        pass
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.show_in_front = True
    arm_data.display_type = "OCTAHEDRAL"
    return arm


# --------------------------------------------------------------------------- #
# pesos
# --------------------------------------------------------------------------- #
def _seg_dist(p, a, b):
    ab = b - a
    L2 = ab.length_squared
    if L2 < 1e-12:
        return (p - a).length
    t = max(0.0, min(1.0, (p - a).dot(ab) / L2))
    return (p - (a + ab * t)).length


def _bone_seg(arm, name):
    b = arm.data.bones[name]
    return b.head_local.copy(), b.tail_local.copy()


def _gauss(p, arm, names, sigma):
    out = {}
    for n in names:
        h, t = _bone_seg(arm, n)
        d = _seg_dist(p, h, t)
        out[n] = math.exp(-(d / sigma) ** 2)
    return out


def _norm(w, max_inf=4, floor=0.01):
    w = {k: v for k, v in w.items() if v > floor}
    if not w:
        return {}
    s = sum(w.values())
    items = sorted(w.items(), key=lambda kv: -kv[1])[:max_inf]
    s = sum(v for _, v in items)
    return {k: v / s for k, v in items}


def _smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _weights_for(part, p, arm, cache=None):
    tag = part.rsplit("_", 1)[-1] if part[-1] in "LR" else None
    if part == "torso":
        z, x = p.z, abs(p.x)
        if z <= 0.900:
            w = {"hips": 1.0}
        elif z < 0.990:
            t = _smoothstep((z - 0.900) / 0.090)
            w = {"hips": 1 - t, "spine": t}
        elif z < 1.100:
            t = _smoothstep((z - 0.990) / 0.110)
            w = {"spine": 1 - t, "chest": t}
        elif z < 1.245:
            w = {"chest": 1.0}
        else:
            t = _smoothstep((z - 1.245) / 0.042)
            w = {"chest": 1 - 0.55 * t, "neck": 0.55 * t}
        if z > 1.140 and x > 0.115:
            c = min(0.6, (x - 0.115) / 0.085 * 0.6)
            side = "L" if p.x > 0 else "R"
            w = {k: v * (1 - c) for k, v in w.items()}
            w[f"clavicle.{side}"] = w.get(f"clavicle.{side}", 0.0) + c
        return w
    if part == "hips":
        return {"hips": 1.0}
    if part == "neck":
        if p.z < 1.262:
            t = _smoothstep((p.z - 1.228) / 0.034)
            return {"chest": 1 - t, "neck": t}
        t = _smoothstep((p.z - 1.262) / 0.066)
        return {"neck": 1 - t, "head": t}
    if part == "head" or part == "mouth" or part == "lip":
        return {"head": 1.0}
    if part.startswith("lid_up"):
        return {f"lid_up.{tag}": 1.0}
    if part.startswith("lid_lo"):
        return {f"lid_lo.{tag}": 1.0}
    if part.startswith("brow"):
        return {f"brow.{tag}": 1.0}
    if part.startswith("eye"):
        return {f"eye.{tag}": 1.0}
    if part.startswith("arm_"):
        return _gauss(p, arm, [f"clavicle.{tag}", f"upperarm.{tag}",
                               f"forearm.{tag}", f"hand.{tag}"], 0.058)
    if part.startswith("palm_"):
        return _gauss(p, arm, [f"forearm.{tag}", f"hand.{tag}"], 0.040)
    if part.startswith("finger_"):
        fname = part.split("_")[1]
        nseg = 3 if fname != "thumb" else 3
        cands = [f"hand.{tag}"] + [f"{fname}_{i:02d}.{tag}" for i in range(1, nseg + 1)]
        return _gauss(p, arm, cands, 0.019)
    if part.startswith("leg_"):
        return _gauss(p, arm, ["hips", f"thigh.{tag}", f"shin.{tag}", f"foot.{tag}"], 0.075)
    if part.startswith("foot_"):
        t = _smoothstep((-0.060 - p.y) / 0.050)
        w = {f"foot.{tag}": 1 - t, f"toe.{tag}": t}
        if p.z > 0.115:
            u = _smoothstep((p.z - 0.115) / 0.040)
            w = {k: v * (1 - u) for k, v in w.items()}
            w[f"shin.{tag}"] = u
        return w
    return {}


def skin(body, arm, report=None):
    """Crea los grupos de pesos desde las etiquetas `part:*`."""
    part_idx = {vg.index: vg.name[5:] for vg in body.vertex_groups
                if vg.name.startswith("part:")}
    part_of = {}
    for v in body.data.vertices:
        for g in v.groups:
            name = part_idx.get(g.group)
            if name is not None:
                part_of[v.index] = name
                break

    bone_groups = {}
    for b in arm.data.bones:
        if b.use_deform:
            bone_groups[b.name] = body.vertex_groups.get(b.name) or body.vertex_groups.new(name=b.name)

    unassigned = []
    unassigned_parts = {}
    counts = {}
    cache = {}
    deform_names = [b.name for b in arm.data.bones if b.use_deform]
    for v in body.data.vertices:
        part = part_of.get(v.index)
        w = _norm(_weights_for(part, v.co, arm, cache)) if part else {}
        if not w:
            # red de seguridad: ningún vértice se queda sin peso
            best, best_d = None, 1e9
            for bname in deform_names:
                h, t = _bone_seg(arm, bname)
                d = _seg_dist(v.co, h, t)
                if d < best_d:
                    best, best_d = bname, d
            if best:
                w = {best: 1.0}
            unassigned.append(v.index)
            key = part or "<sin parte>"
            unassigned_parts[key] = unassigned_parts.get(key, 0) + 1
        counts[part] = counts.get(part, 0) + 1
        for bname, val in w.items():
            bone_groups[bname].add([v.index], val, "REPLACE")

    for vg in list(body.vertex_groups):
        if vg.name.startswith("part:"):
            body.vertex_groups.remove(vg)

    mod = body.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    body.parent = arm

    if report is not None:
        report.update({"verts": len(body.data.vertices), "unassigned": len(unassigned),
                       "unassigned_parts": unassigned_parts,
                       "by_part": counts, "bones_deform": len(bone_groups)})
    return body, part_of


def attach_prop(ob, arm, bone):
    """Prop rígido: modificador de armadura con un solo hueso al 100 %."""
    for vg in list(ob.vertex_groups):
        ob.vertex_groups.remove(vg)
    vg = ob.vertex_groups.new(name=bone)
    vg.add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
    m = ob.modifiers.new("Armature", "ARMATURE")
    m.object = arm
    ob.parent = arm
    return ob


# --------------------------------------------------------------------------- #
# expresiones
# --------------------------------------------------------------------------- #
def _verts_with(part_of, prefixes):
    return {i for i, p in part_of.items() if p in prefixes}


def _gauss_mask(co, center, radius):
    d = (Vector(co) - Vector(center)).length
    return math.exp(-(d / radius) ** 2)


def add_expression_keys(body, arm, part_of):
    """Shape keys de boca y cejas. Se exportan como morph targets del GLB."""
    me = body.data
    n = len(me.vertices)
    basis = np.empty(n * 3, dtype=np.float32)
    me.vertices.foreach_get("co", basis)
    basis = basis.reshape(-1, 3)

    lips = _verts_with(part_of, {"lip", "mouth"})
    brows = {"L": _verts_with(part_of, {"brow_L"}), "R": _verts_with(part_of, {"brow_R"})}
    lids = {"L": _verts_with(part_of, {"lid_up_L"}), "R": _verts_with(part_of, {"lid_up_R"})}

    ob = body
    if ob.data.shape_keys is None:
        ob.shape_key_add(name="Basis", from_mix=False)

    def make(name, delta_fn):
        kb = ob.shape_key_add(name=name, from_mix=False)
        co = basis.copy()
        for i in range(n):
            d = delta_fn(i, co[i])
            if d is not None:
                co[i] = co[i] + d
        kb.data.foreach_set("co", co.ravel())
        # `shape_key_add` nace con value = 1.0: si no se pone a cero, la pose
        # de reposo sale con todas las expresiones aplicadas a la vez y la cara
        # queda deshecha (boca abierta, cejas subidas, ojos cerrados).
        kb.value = 0.0
        return kb

    def smile(i, co):
        if i not in lips:
            return None
        p = Vector(co)
        if abs(p.x) < 0.004:
            return None
        corner = Vector((0.034 if p.x > 0 else -0.034, -0.086, 1.402))
        m = _gauss_mask(p, corner, 0.030)
        if m < 0.02:
            return None
        return Vector((0.0035 * (1 if p.x > 0 else -1) * m, -0.0015 * m, 0.0075 * m))

    def mouth_open(i, co):
        if i not in lips:
            return None
        p = Vector(co)
        m = _gauss_mask(p, (0.0, -0.090, 1.402), 0.045)
        if m < 0.05:
            return None
        dz = -0.013 if p.z < 1.402 else 0.0035
        return Vector((0.0, 0.0025 * m, dz * m))

    def brow_raise(side):
        def fn(i, co):
            if i not in brows[side]:
                return None
            p = Vector(co)
            inner = 1.0 if (p.x > 0) == (side == "L") else 0.0
            return Vector((0.0, 0.0, (0.0055 + 0.0035 * inner)))
        return fn

    def blink(side):
        c = C.eye_center(1 if side == "L" else -1)
        rot = Matrix.Rotation(math.radians(78), 3, "X")

        def fn(i, co):
            if i not in lids[side]:
                return None
            p = Vector(co) - c
            return (rot @ p) - p
        return fn

    make("smile", smile)
    make("mouthOpen", mouth_open)
    make("browUp_L", brow_raise("L"))
    make("browUp_R", brow_raise("R"))
    make("blink_L", blink("L"))
    make("blink_R", blink("R"))
    return [k.name for k in ob.data.shape_keys.key_blocks][1:]
