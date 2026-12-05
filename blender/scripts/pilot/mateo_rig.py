"""Rig de Mateo sobre la malla aprobada.

Decisiones:

**Huesos medidos, no proporciones de manual.** Las posiciones salen de cortes
transversales de la malla real (`probe_landmarks.py`), no de ratios. Si la base
cambia, la tabla se vuelve a medir.

**Pesos por "bone heat", no analíticos.** A diferencia del gasfitero estilizado,
Mateo es una malla continua de 42 k quads y 0 no-manifold: el solver de Blender
funciona bien y respeta los dedos sin pegar el anillo al índice. Se valida que
ningún vértice quede sin peso y se poda la influencia de los huesos de ojo.

**Dedos con 3 falanges.** Se midieron los cuatro canales de la mano en el corte
de la malla; el pulgar lleva su cadena propia mirando al frente.

**Expresiones por shape keys.** Blink, sonrisa, cejas y boca. El render es
EEVEE local, así que no hay que exportar morph targets: se animan directamente.

Convenciones: 1 unidad = 1 m, el personaje mira a -Y, +X es su izquierda.
"""
import argparse
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
for p in (HERE, SCRIPTS):
    if p not in sys.path:
        sys.path.insert(0, p)

BODY = "GEO-Mateo"
EYE_L = "GEO-Mateo_eye.L"
EYE_R = "GEO-Mateo_eye.R"
HAIR = ("GEO-Mateo_hair", "GEO-Mateo_beard", "GEO-Mateo_brow", "GEO-Mateo_lash")

# --------------------------------------------------------------------------- #
# medidas (de probe_landmarks.py, sobre la malla aprobada)
# --------------------------------------------------------------------------- #
EYE_C = {"L": Vector((0.0335, -0.0865, 1.5885)),
         "R": Vector((-0.0335, -0.0865, 1.5885))}
EYE_RADIUS = 0.0119
MOUTH = Vector((0.0, -0.1085, 1.5100))
CHIN = Vector((0.0, -0.0950, 1.4620))
SHOULDER = Vector((0.155, 0.000, 1.372))
ELBOW = Vector((0.300, 0.006, 1.118))
WRIST = Vector((0.379, -0.028, 0.886))
# Las piernas de la malla no son verticales: se abren y van hacia atras.
# Medido sobre la malla aprobada, cortando a varias alturas:
#   cadera (0.090, 0.000, 0.925) -> rodilla (0.134, 0.046, 0.470)
#   -> tobillo (0.170, 0.090, 0.100)
# Con los huesos casi verticales en x=0.10 la rodilla quedaba a 3,4 cm del
# centro de la pierna y el tobillo a 5,8 cm: al doblar, la pantorrilla giraba
# fuera de su eje. Los valores siguen la recta que forman los centros de corte.
HIP = Vector((0.090, 0.000, 0.925))
KNEE = Vector((0.134, 0.046, 0.470))
ANKLE = Vector((0.170, 0.090, 0.100))
FOOT_TAIL = Vector((0.205, -0.050, 0.040))
TOE = Vector((0.212, -0.095, 0.030))

# canales de los dedos medidos a z=0.795 (base) y su punta
FINGERS = {
    "index":  (-0.118, -0.128, 0.723),
    "middle": (-0.092, -0.086, 0.716),
    "ring":   (-0.064, -0.061, 0.726),
    "pinky":  (-0.030, -0.030, 0.742),
}
FINGER_X = 0.430


def _mirror(v, side):
    s = 1.0 if side == "L" else -1.0
    return Vector((v.x * s, v.y, v.z))


def bone_table():
    """(nombre, head, tail, padre, conectado, deform)."""
    B = [
        ("root", (0, 0, 0), (0, -0.24, 0), None, False, False),
        ("hips", (0, 0, 0.925), (0, 0, 1.020), "root", False, True),
        ("spine", (0, 0, 1.020), (0, 0, 1.140), "hips", True, True),
        ("chest", (0, 0, 1.140), (0, 0, 1.365), "spine", True, True),
        ("neck", (0, 0, 1.365), (0, 0, 1.455), "chest", True, True),
        ("head", (0, 0, 1.455), (0, -0.004, 1.648), "neck", True, True),
        # el pivote de la mandíbula va delante del oído, no en el mentón
        ("jaw", (0, 0.012, 1.524), (0, -0.062, 1.487), "head", False, True),
    ]
    for side in ("L", "R"):
        t = side
        B += [
            (f"eye.{t}", tuple(EYE_C[side]),
             tuple(EYE_C[side] + Vector((0, -0.045, 0))),
             "head", False, True),
            (f"clavicle.{t}", tuple(_mirror(Vector((0.022, 0.0, 1.352)), side)),
             tuple(_mirror(SHOULDER, side)), "chest", False, True),
            (f"upperarm.{t}", tuple(_mirror(SHOULDER, side)),
             tuple(_mirror(ELBOW, side)), f"clavicle.{t}", True, True),
            (f"forearm.{t}", tuple(_mirror(ELBOW, side)),
             tuple(_mirror(WRIST, side)), f"upperarm.{t}", True, True),
            (f"hand.{t}", tuple(_mirror(WRIST, side)),
             tuple(_mirror(Vector((0.402, -0.070, 0.792)), side)),
             f"forearm.{t}", True, True),
            (f"thigh.{t}", tuple(_mirror(HIP, side)),
             tuple(_mirror(KNEE, side)), "hips", False, True),
            (f"shin.{t}", tuple(_mirror(KNEE, side)),
             tuple(_mirror(ANKLE, side)), f"thigh.{t}", True, True),
            (f"foot.{t}", tuple(_mirror(ANKLE, side)),
             tuple(_mirror(FOOT_TAIL, side)),
             f"shin.{t}", True, True),
            (f"toe.{t}", tuple(_mirror(FOOT_TAIL, side)),
             tuple(_mirror(TOE, side)), f"foot.{t}", True, True),
        ]
        B += _finger_bones(side)
    return B


def _finger_bones(side):
    """Tres falanges por dedo. La punta se reparte segun el largo medido."""
    out = []
    for name, (y_base, y_tip, z_tip) in FINGERS.items():
        x = FINGER_X
        z0 = 0.796
        zs = [z0, z0 - (z0 - z_tip) / 3.0, z0 - 2 * (z0 - z_tip) / 3.0, z_tip]
        ys = [y_base + (y_tip - y_base) * i / 3.0 for i in range(4)]
        for i in range(3):
            head = _mirror(Vector((x, ys[i], zs[i])), side)
            tail = _mirror(Vector((x, ys[i + 1], zs[i + 1])), side)
            parent = f"hand.{side}" if i == 0 else f"{name}_{i:02d}.{side}"
            out.append((f"{name}_{i + 1:02d}.{side}", tuple(head), tuple(tail),
                        parent, i > 0, True))
    # pulgar: cadena aparte, nace cerca de la muneca y mira al frente
    thumb = [(0.386, -0.052, 0.868), (0.379, -0.098, 0.843),
             (0.372, -0.130, 0.820), (0.368, -0.150, 0.804)]
    for i in range(3):
        parent = f"hand.{side}" if i == 0 else f"thumb_{i:02d}.{side}"
        out.append((f"thumb_{i + 1:02d}.{side}",
                    tuple(_mirror(Vector(thumb[i]), side)),
                    tuple(_mirror(Vector(thumb[i + 1]), side)),
                    parent, i > 0, True))
    return out


def build_armature(name="MATEO_Rig"):
    data = bpy.data.armatures.new(name)
    arm = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = data.edit_bones
    for bname, head, tail, parent, connected, deform in bone_table():
        b = eb.new(bname)
        b.head = Vector(head)
        b.tail = Vector(tail)
        b.use_deform = deform
        if parent:
            b.parent = eb[parent]
            gap = (eb[parent].tail - b.head).length
            b.use_connect = bool(connected) and gap < 1e-4
    bpy.ops.armature.select_all(action="SELECT")
    try:
        bpy.ops.armature.calculate_roll(type="GLOBAL_POS_Z")
    except RuntimeError:
        pass
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.show_in_front = True
    data.display_type = "OCTAHEDRAL"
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


def auto_weights(body, arm):
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    return body


def prune_groups(body, names):
    """Quita grupos (p. ej. ojos) y renormaliza: si no, esos vértices se hunden."""
    removed = 0
    for n in names:
        vg = body.vertex_groups.get(n)
        if vg:
            body.vertex_groups.remove(vg)
            removed += 1
    # renormalizar a 4 influencias
    deform = {vg.index: vg.name for vg in body.vertex_groups}
    for v in body.data.vertices:
        ws = [(g.group, g.weight) for g in v.groups if g.group in deform and g.weight > 0]
        if not ws:
            continue
        ws.sort(key=lambda kv: -kv[1])
        keep = ws[:4]
        total = sum(w for _, w in keep) or 1.0
        for idx, w in ws:
            if (idx, w) in keep:
                body.vertex_groups[deform[idx]].add([v.index], w / total, "REPLACE")
            else:
                body.vertex_groups[deform[idx]].remove([v.index])
    body.data.update()
    return removed


def fill_unweighted(body, arm):
    """Red de seguridad: ningún vértice sin peso. Asigna al hueso más cercano."""
    names = [b.name for b in arm.data.bones if b.use_deform and b.name not in
             ("eye.L", "eye.R")]
    segs = [(n, arm.data.bones[n].head_local.copy(), arm.data.bones[n].tail_local.copy())
            for n in names]
    fixed = 0
    for v in body.data.vertices:
        if any(g.weight > 0 for g in v.groups):
            continue
        best, best_d = None, 1e9
        for n, a, b in segs:
            d = _seg_dist(v.co, a, b)
            if d < best_d:
                best, best_d = n, d
        if best:
            vg = body.vertex_groups.get(best) or body.vertex_groups.new(name=best)
            vg.add([v.index], 1.0, "REPLACE")
            fixed += 1
    return fixed


# --------------------------------------------------------------------------- #
# expresiones
# --------------------------------------------------------------------------- #
def _gauss(d, r):
    return math.exp(-((d / r) ** 2))


def add_expressions(body, arm):
    """Shape keys de cara. Se apoyan en las posiciones medidas de ojos y boca."""
    me = body.data
    n = len(me.vertices)
    co = [v.co.copy() for v in me.vertices]
    if me.shape_keys is None:
        body.shape_key_add(name="Basis", from_mix=False)

    def make(name, fn):
        kb = body.shape_key_add(name=name, from_mix=False)
        for i in range(n):
            d = fn(i, co[i])
            if d is not None:
                kb.data[i].co = co[i] + d
        kb.value = 0.0
        return name

    def lid_verts(side):
        c = EYE_C[side]
        out = []
        for i, p in enumerate(co):
            if p.y > c.y - 0.004:          # solo la cara anterior del parpado
                continue
            dx = p.x - c.x
            dz = p.z - c.z
            r = math.hypot(dx, dz)
            if r < 0.026 and dz > -0.006:
                out.append((i, p, r, dz))
        return out

    def blink(side):
        c = EYE_C[side]
        verts = lid_verts(side)

        def fn(i, p):
            for j, q, r, dz in verts:
                if j != i:
                    continue
                # el parpado superior baja hasta cubrir el globo; el borde
                # se mueve mas que la cuenca para que no se note el estiron
                m = _gauss(r, 0.020) * max(0.0, min(1.0, (dz + 0.004) / 0.016))
                if m < 0.01:
                    return None
                ang = math.radians(84.0) * m
                rel = p - c
                # rotar alrededor de X: baja el parpado sobre el ojo
                y2 = rel.y * math.cos(ang) - rel.z * math.sin(ang)
                z2 = rel.y * math.sin(ang) + rel.z * math.cos(ang)
                return Vector((0.0, c.y + y2 - p.y, c.z + z2 - p.z))
            return None
        return fn

    def smile():
        def fn(i, p):
            if abs(p.x) < 0.008 or p.y > -0.070:
                return None
            # comisura: a la altura de la boca, 25-32 mm del centro
            corner = Vector((math.copysign(0.026, p.x), -0.101, MOUTH.z - 0.004))
            m = _gauss((p - corner).length, 0.020)
            if m < 0.03:
                return None
            s = 1.0 if p.x > 0 else -1.0
            return Vector((0.0032 * s * m, -0.0012 * m, 0.0062 * m))
        return fn

    def brows_up():
        def fn(i, p):
            if p.y > -0.075 or p.z < 1.545 or p.z > 1.615 or abs(p.x) > 0.062:
                return None
            # dos arcos: el centro de la ceja esta a +-32 mm
            d = min((p - Vector((0.032, -0.101, 1.585))).length,
                    (p - Vector((-0.032, -0.101, 1.585))).length)
            m = _gauss(d, 0.022)
            if m < 0.05:
                return None
            return Vector((0.0, 0.0006 * m, 0.0052 * m))
        return fn

    def brows_down():
        def fn(i, p):
            if p.y > -0.075 or p.z < 1.545 or p.z > 1.615 or abs(p.x) > 0.062:
                return None
            d = min((p - Vector((0.032, -0.101, 1.585))).length,
                    (p - Vector((-0.032, -0.101, 1.585))).length)
            m = _gauss(d, 0.022)
            if m < 0.05:
                return None
            s = 1.0 if p.x > 0 else -1.0
            return Vector((-0.0022 * s * m, 0.0, -0.0042 * m))
        return fn

    def mouth_wide():
        def fn(i, p):
            if p.y > -0.090 or p.z < 1.487 or p.z > 1.532:
                return None
            m = _gauss((p - MOUTH).length, 0.024)
            if m < 0.05:
                return None
            s = 1.0 if p.x > 0 else -1.0
            return Vector((0.0042 * s * m, -0.0008 * m, 0.0004 * m))
        return fn

    def lips_press():
        def fn(i, p):
            if p.y > -0.090 or p.z < 1.492 or p.z > 1.528 or abs(p.x) > 0.030:
                return None
            m = _gauss((p - MOUTH).length, 0.020)
            if m < 0.05:
                return None
            dz = -0.0016 * m if p.z > MOUTH.z else 0.0016 * m
            return Vector((0.0, 0.0006 * m, dz))
        return fn

    names = [
        make("blink_L", blink("L")),
        make("blink_R", blink("R")),
        make("smile", smile()),
        make("brows_up", brows_up()),
        make("brows_down", brows_down()),
        make("mouth_wide", mouth_wide()),
        make("lips_press", lips_press()),
    ]
    return names


# --------------------------------------------------------------------------- #
# ojos y pelo
# --------------------------------------------------------------------------- #
def attach_eyes(arm):
    for side, name in (("L", EYE_L), ("R", EYE_R)):
        ob = bpy.data.objects.get(name)
        if ob is None:
            continue
        for vg in list(ob.vertex_groups):
            ob.vertex_groups.remove(vg)
        vg = ob.vertex_groups.new(name=f"eye.{side}")
        vg.add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
        m = ob.modifiers.get("Armature") or ob.modifiers.new("Armature", "ARMATURE")
        m.object = arm
        ob.parent = arm


def attach_rigid(arm, names, bone):
    """Pelo, barba y pestanas: rigidos al hueso de cabeza.

    Las curvas no admiten `vertex_groups` (VertexGroups.new() no existe para
    Curve). Se emparentan al hueso directamente: Blender usa la *cola* del hueso
    como origen, asi que hay que compensar con `matrix_parent_inverse` o el pelo
    salta a otra posicion.
    """
    done = []
    b = arm.data.bones[bone]
    parent_matrix = (arm.matrix_world @ b.matrix_local
                     @ Matrix.Translation((0.0, b.length, 0.0)))
    for n in names:
        ob = bpy.data.objects.get(n)
        if ob is None:
            continue
        world = ob.matrix_world.copy()
        for vg in list(ob.vertex_groups):
            ob.vertex_groups.remove(vg)
        if ob.type == "CURVE":
            ob.parent = arm
            ob.parent_type = "BONE"
            ob.parent_bone = bone
            ob.matrix_parent_inverse = parent_matrix.inverted()
            ob.matrix_world = world
        else:
            vg = ob.vertex_groups.new(name=bone)
            vg.add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
            m = ob.modifiers.get("Armature") or ob.modifiers.new("Armature", "ARMATURE")
            m.object = arm
            ob.parent = arm
        done.append(n)
    return done


# --------------------------------------------------------------------------- #
# IK
# --------------------------------------------------------------------------- #
def _ctrl_bone(arm, name, head, tail, parent="root"):
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    b = eb.new(name)
    b.head = Vector(head)
    b.tail = Vector(tail)
    b.use_deform = False
    b.parent = eb[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    return b


def _rest_angle(arm, name):
    """Cuanto se aparta un hueso de su direccion de reposo, en grados."""
    bpy.context.view_layer.update()
    pb = arm.pose.bones[name]
    rest = arm.data.bones[name]
    d_pose = (pb.tail - pb.head)
    d_rest = (rest.tail_local - rest.head_local)
    if d_pose.length < 1e-9 or d_rest.length < 1e-9:
        return 180.0
    return math.degrees(d_pose.normalized().angle(d_rest.normalized()))


def _solve_poles(arm):
    """Barre el angulo del polo hasta que la cadena en reposo quede intacta."""
    for pb in arm.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()

    for driven in ("forearm.L", "forearm.R", "shin.L", "shin.R"):
        con = next((c for c in arm.pose.bones[driven].constraints
                    if c.type == "IK"), None)
        if con is None:
            continue
        best_a, best_e = con.pole_angle, 1e9
        # barrido grueso
        for step in range(-180, 181, 5):
            con.pole_angle = math.radians(step)
            e = _rest_angle(arm, driven)
            if e < best_e:
                best_a, best_e = math.radians(step), e
        # afinado fino alrededor del mejor
        base = math.degrees(best_a)
        for step in range(-4, 5):
            a = math.radians(base + step * 0.5)
            con.pole_angle = a
            e = _rest_angle(arm, driven)
            if e < best_e:
                best_a, best_e = a, e
        con.pole_angle = best_a
        print(f"@@POLE@@ {driven} angulo={math.degrees(best_a):.2f} "
              f"error={best_e:.4f}")

    for pb in arm.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()


def add_ik(arm):
    """Controles de mano y pie + polos. Se autoran con `pb` en animacion."""
    data = arm.data
    for side in ("L", "R"):
        s = 1.0 if side == "L" else -1.0
        wrist = _mirror(WRIST, side)
        ankle = _mirror(ANKLE, side)
        # El control debe nacer con la MISMA orientacion que el hueso que
        # gobierna. Si mira a otro lado, el Copy Rotation del paso siguiente
        # tuerce la mano o el pie incluso sin tocar nada.
        hand_tail = _mirror(Vector((0.402, -0.070, 0.792)), side)
        foot_tail = _mirror(FOOT_TAIL, side)
        _ctrl_bone(arm, f"IK_hand.{side}", tuple(wrist), tuple(hand_tail))
        _ctrl_bone(arm, f"IK_foot.{side}", tuple(ankle), tuple(foot_tail))
        _ctrl_bone(arm, f"pole_elbow.{side}", (s * 0.30, 0.55, 1.10),
                   (s * 0.30, 0.65, 1.10))
        _ctrl_bone(arm, f"pole_knee.{side}", (s * 0.10, -0.55, 0.48),
                   (s * 0.10, -0.65, 0.48))

    for pb in arm.pose.bones:
        pb.rotation_mode = "XYZ"

    for side in ("L", "R"):
        fore = arm.pose.bones[f"forearm.{side}"]
        c = fore.constraints.new("IK")
        c.target = arm
        c.subtarget = f"IK_hand.{side}"
        c.pole_target = arm
        c.pole_subtarget = f"pole_elbow.{side}"
        c.pole_angle = math.radians(-90.0) if side == "L" else math.radians(90.0)
        c.chain_count = 2
        c.use_stretch = False

        hand = arm.pose.bones[f"hand.{side}"]
        cr = hand.constraints.new("COPY_ROTATION")
        cr.target = arm
        cr.subtarget = f"IK_hand.{side}"
        # LOCAL: la muneca gira *respecto del antebrazo*. En WORLD la mano
        # se queda clavada en su orientacion de reposo y el hueso se parte
        # en cuanto el brazo sube.
        cr.target_space = "LOCAL"
        cr.owner_space = "LOCAL"
        cr.mix_mode = "REPLACE"

        shin = arm.pose.bones[f"shin.{side}"]
        k = shin.constraints.new("IK")
        k.target = arm
        k.subtarget = f"IK_foot.{side}"
        k.pole_target = arm
        k.pole_subtarget = f"pole_knee.{side}"
        k.pole_angle = math.radians(-90.0) if side == "L" else math.radians(90.0)
        k.chain_count = 2
        k.use_stretch = False

        foot = arm.pose.bones[f"foot.{side}"]
        fr = foot.constraints.new("COPY_ROTATION")
        fr.target = arm
        fr.subtarget = f"IK_foot.{side}"
        fr.target_space = "LOCAL"
        fr.owner_space = "LOCAL"
        fr.mix_mode = "REPLACE"

    # El angulo del polo no se adivina: se mide. Con la cadena en reposo el
    # IK debe devolver exactamente la pose de reposo; cualquier otro angulo
    # retuerce el muslo o el brazo sin que se vea el motivo. Se barre el
    # circulo completo y se deja el que menos desvia.
    _solve_poles(arm)

    for side in ("L", "R"):
        for finger in list(FINGERS) + ["thumb"]:
            for i in range(1, 4):
                pb = arm.pose.bones[f"{finger}_{i:02d}.{side}"]
                pb.rotation_mode = "XYZ"
    return arm


def collections(arm):
    """Organiza los huesos para poder seleccionarlos sin perderse."""
    try:
        sets = arm.data.collections
        deform = sets.new("Deform")
        ctrl = sets.new("Controles")
        face = sets.new("Cara")
        for b in arm.data.bones:
            if b.name.startswith("IK_") or b.name.startswith("pole_"):
                ctrl.assign(b)
            elif b.name.startswith(("eye.", "jaw")) or "_0" in b.name:
                face.assign(b)
            else:
                deform.assign(b)
    except AttributeError:
        pass


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def parse():
    # Blender entrega toda la linea de comandos en sys.argv; argparse se
    # detiene en `--` y perderia nuestros flags. Hay que cortar ahi.
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    return ap.parse_args(argv)


def main():
    a = parse()
    body = bpy.data.objects[BODY]

    arm = build_armature()
    print("@@RIG@@ huesos", len(arm.data.bones))

    auto_weights(body, arm)
    body = bpy.data.objects[BODY]
    removed = prune_groups(body, ["eye.L", "eye.R"])
    fixed = fill_unweighted(body, arm)
    groups = [vg.name for vg in body.vertex_groups]
    print(f"@@WEIGHTS@@ grupos={len(groups)} ojos_podados={removed} sin_peso_rellenados={fixed}")

    names = add_expressions(body, arm)
    print("@@KEYS@@", names)

    attach_eyes(arm)
    rigid = attach_rigid(arm, HAIR, "head")
    print("@@RIGID@@", rigid)

    add_ik(arm)
    collections(arm)

    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, 250
    arm.rotation_mode = "XYZ"

    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.out))
    print("@@SAVED@@", os.path.abspath(a.out))


main()
