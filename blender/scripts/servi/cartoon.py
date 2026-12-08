"""Refinamiento cartoon de personajes base (FASE 4.6.4).

Convierte un personaje low-poly de Quaternius (Worker de Modular Men, CC0) en
una variante cartoon Servi: superficies suaves, rostro amigable, manos
redondeadas y materiales mate. El objetivo declarado de la fase es cartoon 3D
con apariencia de ilustración animada 2D — suave, redondeado, amigable,
expresivo, colorido, profesional — sin realismo y sin la estética angular del
pack original.

Reglas (docs/produccion/P2C_CARTOON_REFINADO.md):

- El original no se modifica: toda transformación vive en la variante derivada
  que guarda `blender/scripts/build_cartoon_cast.py`.
- El esqueleto no se toca: ni huesos, ni nombres, ni pesos. Solo se agregan
  modificadores (Subsurf / Bevel / Weighted Normal) ANTES del modificador
  Armature, más ediciones suaves de vértices que conservan los grupos.
- Presupuesto: la variante debe seguir siendo liviana para EEVEE en una GTX
  1650; `stats()` reporta los triángulos evaluados y el builder imprime
  @@STATS.
- El rostro se resuelve con un kit cartoon superpuesto (ojos grandes, cejas,
  sonrisa, nariz simple) emparentado al hueso Head. No hay rig facial y todo
  es reversible: los ojos del pack se ocultan (hide_render), no se borran.
"""
import math
import re

import bmesh
import bpy
from mathutils import Matrix, Vector

from . import materials as M
from . import meshkit as mk

TAU = math.tau


# --------------------------------------------------------------------------- #
# utilidades de materiales
# --------------------------------------------------------------------------- #
def _bsdf(mat):
    if mat is None or not mat.use_nodes:
        return None
    for n in mat.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            return n
    return None


def _base_color(mat):
    b = _bsdf(mat)
    if b is None:
        return None
    sock = b.inputs.get("Base Color")
    if sock is None:
        return None
    v = sock.default_value
    return (v[0], v[1], v[2])


def _luminance(rgb):
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]


# --------------------------------------------------------------------------- #
# clasificación de piezas por región
# --------------------------------------------------------------------------- #
NAME_RULES = [
    ("head", re.compile(r"(?i)(?:^|[_\-\s])(head|helmet|hardhat|casco|face|cara|eye|ojo|hair|pelo|cap|gorra|hat|neck|cuello)")),
    ("hand", re.compile(r"(?i)(?:^|[_\-\s])(hand|hands|mano|manos|palm|finger|dedo|thumb|pulgar)")),
    ("arm", re.compile(r"(?i)(?:^|[_\-\s])(arm|arms|brazo|sleeve|manga|shoulder|hombro)")),
    ("leg", re.compile(r"(?i)(?:^|[_\-\s])(leg|legs|pierna|boot|bota|shoe|feet|foot|zapato|pie|pant|pantalon|trouser)")),
    ("torso", re.compile(r"(?i)(?:^|[_\-\s])(torso|body|cuerpo|vest|chaleco|chest|pecho|hip|belt|cinturon|pocket|bolsillo|shirt|camisa)")),
]

BONE_RULES = [
    ("head", re.compile(r"^(Head|Neck)")),
    ("hand", re.compile(r"^((?:Index|Middle|Ring|Pinky)\d+|Thumb\d+|Wisk)\.(?:L|R)$")),
    ("arm", re.compile(r"^(?:UpperArm|LowerArm|Shoulder|Clavicle)\.(?:L|R)$")),
    ("leg", re.compile(r"^(?:UpperLeg|LowerLeg|Foot|Toe|Heel|PT)\.(?:L|R)$")),
    ("torso", re.compile(r"^(?:Root|Hips|Pelvis|Abdomen|Torso|Chest|Spine|Breast)")),
]


def _bone_region(name):
    for reg, rx in BONE_RULES:
        if rx.match(name):
            return reg
    return None


def _name_region(name):
    for reg, rx in NAME_RULES:
        if rx.search(name):
            return reg
    return None


def _weight_votes(ob):
    """Peso real deformado por region, no presencia de grupos.

    Las mallas del pack Quaternius llevan TODOS los grupos de huesos en cada
    malla (aunque el peso sea 0), asi que contar grupos hacia que cualquier
    malla ganara "hand". Se suma el peso de cada vertice al hueso que lo mueve.
    """
    sums = {}
    for v in ob.data.vertices:
        for g in v.groups:
            if g.weight <= 0.0:
                continue
            try:
                name = ob.vertex_groups[g.group].name
            except (IndexError, AttributeError):
                continue
            sums[name] = sums.get(name, 0.0) + g.weight
    votes = {}
    for bone, w in sums.items():
        reg = _bone_region(bone)
        if reg:
            votes[reg] = votes.get(reg, 0.0) + w
    return votes


def classify(arm):
    """Región de cada malla por nombre + pesos reales de vértices.

    El nombre del objeto manda cuando identifica una región (Worker_Head,
    Worker_Legs...); los pesos resuelven nombres neutros (Body, Armature...).
    Devuelve {nombre_objeto: región}.
    """
    out = {}
    for ob in bpy.context.scene.objects:
        if ob.type != "MESH":
            continue
        votes = _weight_votes(ob)
        region = _name_region(ob.name)
        if region is None and votes:
            region = max(sorted(votes), key=lambda r: votes[r])
        out[ob.name] = region or "prop"
    return out


# --------------------------------------------------------------------------- #
# sombreado y modificadores
# --------------------------------------------------------------------------- #
def shade_smooth(ob):
    me = ob.data
    n = len(me.polygons)
    if n:
        me.polygons.foreach_set("use_smooth", [True] * n)
    try:
        me.use_auto_smooth = True
        me.auto_smooth_angle = math.radians(55.0)
    except AttributeError:
        pass  # Blender 4.1+: sombreado suave pleno + subsurf lo cubre
    return ob


def _armature_slot(ob):
    for i, m in enumerate(ob.modifiers):
        if m.type == "ARMATURE":
            return i
    return None


def _move_before_armature(ob, mod):
    """Deja el modificador antes del Armature para que el rig deforme la
    malla ya subdividida (orden estándar en personajes)."""
    slot = _armature_slot(ob)
    if slot is None:
        return
    try:
        bpy.context.view_layer.objects.active = ob
    except Exception:
        pass
    try:
        bpy.ops.object.modifier_move_to_index(modifier=mod.name, index=slot)
        return
    except Exception:
        pass
    try:
        for _ in range(len(ob.modifiers) + 1):
            if ob.modifiers.find(mod.name) <= _armature_slot(ob) - 1:
                break
            bpy.ops.object.modifier_move_up(modifier=mod.name)
    except Exception:
        print("@@WARN@@", "no se pudo mover", mod.name, "antes del Armature en", ob.name)


def add_subsurf(ob, levels=1, render_levels=None):
    """Subdivisión selectiva: solo donde aporta (cabeza, manos, cuerpo)."""
    for m in ob.modifiers:
        if m.type == "SUBSURF":
            m.levels = max(m.levels, levels)
            m.render_levels = max(m.render_levels or 0, render_levels or levels)
            return m
    m = ob.modifiers.new("SRVC_Subsurf", "SUBSURF")
    m.levels = levels
    m.render_levels = render_levels if render_levels is not None else levels
    m.quality = 3
    _move_before_armature(ob, m)
    return m


def add_bevel(ob, width=0.004, angle=38.0, segments=2):
    """Bordes suaves en ropa y botas: el antialias geométrico del low poly."""
    for m in ob.modifiers:
        if m.type == "BEVEL":
            return m
    m = ob.modifiers.new("SRVC_Bevel", "BEVEL")
    m.width = width
    m.segments = segments
    m.limit_method = "ANGLE"
    m.angle_limit = math.radians(angle)
    m.profile = 0.6
    _move_before_armature(ob, m)
    return m


def weighted_normals(ob):
    """Normales ponderadas para las piezas que quedan sin subsurf."""
    if any(m.type == "WEIGHTED_NORMAL" for m in ob.modifiers):
        return None
    try:
        m = ob.modifiers.new("SRVC_WeightedNormal", "WEIGHTED_NORMAL")
    except Exception:
        return None
    _move_before_armature(ob, m)
    return m


# --------------------------------------------------------------------------- #
# ediciones de vértices (destructivas, solo en la variante)
# --------------------------------------------------------------------------- #
def relax(ob, factor=0.30, iterations=2):
    """Suavizado laplaciano con preservación de volumen: redondea formas
    angulares sin encoger la silueta. Conserva grupos de vértices y orden."""
    me = ob.data
    if me.shape_keys:
        print("@@SKIP@@", "relax", ob.name, "(tiene shape keys)")
        return False
    for _ in range(iterations):
        bm = bmesh.new()
        bm.from_mesh(me)
        try:
            bmesh.ops.smooth_laplacian(
                bm, verts=bm.verts, use_x=True, use_y=True, use_z=True,
                lambda_factor=factor, lambda_border=factor * 0.6,
                preserve_volume=True)
        except Exception:
            try:
                bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=factor)
            except Exception:
                bm.free()
                return False
        bm.to_mesh(me)
        bm.free()
    me.update()
    return True


def _world_bone_point(arm, bone_name, tail=False):
    b = arm.data.bones.get(bone_name)
    if b is None:
        return None
    p = b.tail_local if tail else b.head_local
    return arm.matrix_world @ p


def scale_region_around_bone(arm, objs, bone="Head", factor=1.06, min_weight=0.02):
    """Escala una región alrededor de la cabeza del hueso, por vértice y
    según su peso en el hueso: la cabeza crece un poco (proporción cartoon) y
    la costura con el cuello se funde sin abrirse."""
    if abs(factor - 1.0) < 1e-3 or not objs:
        return 0
    center_w = _world_bone_point(arm, bone)
    if center_w is None:
        print("@@WARN@@", "hueso", bone, "no encontrado; no se escala la región")
        return 0
    touched = 0
    for ob in objs:
        if ob.type != "MESH":
            continue
        groups = [vg for vg in ob.vertex_groups
                  if vg.name == bone or vg.name.startswith(bone + "_")
                  or vg.name.startswith(bone + ".")]
        if not groups:
            continue
        mwi = ob.matrix_world.inverted()
        c = mwi @ center_w
        me = ob.data
        moved = False
        for v in me.vertices:
            w = 0.0
            for vg in groups:
                try:
                    w = max(w, vg.weight(v.index))
                except RuntimeError:
                    pass
            if w < min_weight:
                continue
            s = 1.0 + (factor - 1.0) * w
            v.co = c + (v.co - c) * s
            moved = True
        if moved:
            me.update()
            touched += 1
    if touched:
        print("@@HEAD@@", "región escalada x%.3f sobre %d malla(s)" % (factor, touched))
    return touched


TIP_RX = re.compile(r"^(?:(?:Index|Middle|Ring|Pinky)4|Thumb3)\.(?:L|R)$")


def round_fingertips(arm, objs, shrink=0.16, min_weight=0.25):
    """Redondea las puntas de los dedos: acerca los vértices de la última
    falange hacia la punta del hueso. Prioridad visual de la fase."""
    if not objs:
        return 0
    tips = [b for b in arm.data.bones if TIP_RX.match(b.name)]
    if not tips:
        print("@@WARN@@", "sin huesos de punta de dedo detectados")
        return 0
    n = 0
    for ob in objs:
        if ob.type != "MESH":
            continue
        mwi = ob.matrix_world.inverted()
        changed = False
        for b in tips:
            vg = ob.vertex_groups.get(b.name)
            if vg is None:
                continue
            c = mwi @ (arm.matrix_world @ b.tail_local)
            for v in ob.data.vertices:
                try:
                    w = vg.weight(v.index)
                except RuntimeError:
                    continue
                if w < min_weight:
                    continue
                v.co = c + (v.co - c) * (1.0 - shrink * w)
                changed = True
        if changed:
            ob.data.update()
            n += 1
    if n:
        print("@@HANDS@@", "puntas redondeadas en %d malla(s)" % n)
    return n


# --------------------------------------------------------------------------- #
# muestreo del rostro por raycast
# --------------------------------------------------------------------------- #
class HeadSurface:
    """Muestreo del frente de la cara sobre mallas evaluadas (con subsurf).

    Se construye un BVH por malla a partir de la geometría evaluada: es
    determinista con modificadores y no depende del estado interno de
    Object.ray_cast.
    """

    def __init__(self, head_objs, helmet_words=("helmet", "hardhat", "casco")):
        from mathutils.bvhtree import BVHTree
        deps = bpy.context.evaluated_depsgraph_get()
        self.targets = []
        for ob in head_objs:
            if ob.type != "MESH" or ob.hide_render:
                continue
            ev = ob.evaluated_get(deps)
            me = ev.to_mesh()
            try:
                me.calc_loop_triangles()
                verts = [v.co.copy() for v in me.vertices]
                tris = [tuple(t.vertices) for t in me.loop_triangles]
                tree = BVHTree.FromPolygons(verts, tris) if tris else None
            finally:
                ev.to_mesh_clear()
            is_helmet = any(w in ob.name.lower() for w in helmet_words)
            self.targets.append((ob, tree, is_helmet))
        self._cache = {}
        self._front_y = None
        self._front_n = None

    def _cast(self, ob, tree, x, z):
        if tree is None:
            return None
        mw = ob.matrix_world
        mwi = mw.inverted()
        origin = mwi @ Vector((x, -3.0, z))
        d = (mwi.to_3x3() @ Vector((0.0, 1.0, 0.0))).normalized()
        loc, nrm, _idx, _dist = tree.ray_cast(origin, d)
        if loc is None:
            return None
        n_world = (mwi.to_3x3().transposed() @ nrm)
        if n_world.length < 1e-9:
            n_world = Vector((0.0, -1.0, 0.0))
        return (mw @ loc, n_world.normalized())

    def hit(self, x, z):
        """Primer impacto frontal sobre mallas que no sean casco."""
        best = None
        for ob, tree, helmet in self.targets:
            if helmet:
                continue
            r = self._cast(ob, tree, x, z)
            if r is not None and (best is None or r[0].y < best[0].y):
                best = r
        return best

    def helmet_hit(self, x, z):
        for ob, tree, helmet in self.targets:
            if not helmet:
                continue
            r = self._cast(ob, tree, x, z)
            if r is not None:
                return r
        return None

    def hit_or(self, x, z):
        key = (round(x, 4), round(z, 4))
        if key in self._cache:
            return self._cache[key]
        r = self.hit(x, z)
        if r is None:
            fy = self._front_y if self._front_y is not None else -0.08
            n = self._front_n.copy() if self._front_n is not None else Vector((0.0, -1.0, 0.0))
            r = (Vector((x, fy, z)), n)
        else:
            if self._front_y is None or r[0].y < self._front_y:
                self._front_y = r[0].y
                self._front_n = r[1].copy()
        self._cache[key] = r
        return r


def face_frame(arm, head_objs, surf, eye_hints=None):
    """Medidas del rostro ancladas al hueso Head y medidas con raycast:
    alto de cráneo, ancho real de la cara a la altura de los ojos."""
    bone = arm.data.bones.get("Head")
    if bone is not None:
        base = (arm.matrix_world @ bone.head_local).z
        top = (arm.matrix_world @ bone.tail_local).z
    else:
        zs = []
        for ob in head_objs:
            for c in ob.bound_box:
                zs.append((ob.matrix_world @ Vector(c)).z)
        if not zs:
            return None
        span = max(zs) - min(zs)
        base, top = min(zs) + 0.22 * span, max(zs)
    skull_h = max(top - base, 0.05)

    probe_z = base + 0.40 * skull_h
    hits_x = [x * 0.005 for x in range(-40, 41)
              if surf.hit(x * 0.005, probe_z) is not None]
    if hits_x:
        face_half_w = max(abs(min(hits_x)), abs(max(hits_x)))
    else:
        face_half_w = 0.10
    face_half_w = max(face_half_w, 0.05)

    eye_z = base + 0.42 * skull_h
    eye_dx = 0.40 * face_half_w
    if eye_hints:
        eye_z = eye_hints.get("z", eye_z)
        eye_dx = eye_hints.get("dx", eye_dx)
    return {"base": base, "top": top, "skull_h": skull_h,
            "face_half_w": face_half_w, "eye_z": eye_z, "eye_dx": eye_dx}


def find_eye_hints(arm, head_objs, surf, frame):
    """Detecta los ojos originales del pack: geometría oscura al frente de la
    cara. Si existen, el kit cartoon se apoya sobre ellos para taparlos."""
    if frame is None:
        return None
    ymin, ymax = 1e9, -1e9
    for ob in head_objs:
        if ob.type != "MESH":
            continue
        for v in ob.data.vertices:
            w = ob.matrix_world @ v.co
            ymin = min(ymin, w.y)
            ymax = max(ymax, w.y)
    if ymin > ymax:
        return None
    limit = ymin + 0.30 * (ymax - ymin)
    pts = []
    for ob in head_objs:
        if ob.type != "MESH":
            continue
        dark_idx = set()
        for i, slot in enumerate(ob.material_slots):
            m = slot.material
            col = _base_color(m) if m else None
            if col is not None and _luminance(col) < 0.30:
                dark_idx.add(i)
        if not dark_idx:
            continue
        mw = ob.matrix_world
        me = ob.data
        for p in me.polygons:
            if p.material_index not in dark_idx:
                continue
            for vi in p.vertices:
                w = mw @ me.vertices[vi].co
                if w.y < limit:
                    pts.append((w.x, w.z))
    if not pts:
        return None
    band = (frame["base"] + 0.15 * frame["skull_h"],
            frame["base"] + 0.72 * frame["skull_h"])
    left = [p for p in pts if p[0] < -0.005 and band[0] <= p[1] <= band[1]]
    right = [p for p in pts if p[0] > 0.005 and band[0] <= p[1] <= band[1]]
    if len(left) < 3 or len(right) < 3:
        return None
    lx = sum(p[0] for p in left) / len(left)
    rx = sum(p[0] for p in right) / len(right)
    lz = sum(p[1] for p in left) / len(left)
    rz = sum(p[1] for p in right) / len(right)
    print("@@FACE@@", "ojos originales detectados; el kit se apoya en ellos")
    return {"z": (lz + rz) / 2.0, "dx": max((abs(lx) + abs(rx)) / 2.0, 0.02),
            "from_original": True}


def soften_face(arm, head_objs):
    """Mejillas y mentón amables: bultos suaves sobre la malla de la cabeza."""
    if not head_objs:
        return
    surf = HeadSurface(head_objs)
    frame = face_frame(arm, head_objs, surf)
    if frame is None:
        return
    half_w = frame["face_half_w"]
    targets = []
    for s in (1, -1):
        p, _n = surf.hit_or(s * 0.45 * half_w, frame["eye_z"] - 0.16 * frame["skull_h"])
        targets.append((p, 0.35 * half_w, 0.004))
    p, _n = surf.hit_or(0.0, frame["eye_z"] - 0.42 * frame["skull_h"])
    targets.append((p, 0.30 * half_w, 0.003))
    for ob in head_objs:
        if ob.type != "MESH" or ob.data.shape_keys:
            continue
        mwi = ob.matrix_world.inverted()
        rot = mwi.to_quaternion()
        lo = ob.bound_box[0]
        hi = ob.bound_box[6]
        for p, radius, amount in targets:
            c = mwi @ p
            if not all(lo[i] - radius <= c[i] <= hi[i] + radius for i in range(3)):
                continue
            d = rot @ Vector((0.0, -1.0, 0.0))
            mk.bulge(ob, tuple(c), radius, amount, direction=tuple(d))


# --------------------------------------------------------------------------- #
# kit facial cartoon
# --------------------------------------------------------------------------- #
HIDE_RX = re.compile(r"(?i)(eye|pupil|iris|lash|brow|mouth|nose)")


def hide_originals(head_objs, keep_eyes=False):
    """Oculta (no borra) los rasgos originales del pack que el kit reemplaza."""
    hidden = []
    if keep_eyes:
        return hidden
    for ob in head_objs:
        if ob.type != "MESH":
            continue
        hit = HIDE_RX.search(ob.name) or any(
            s.material and HIDE_RX.search(s.material.name)
            for s in ob.material_slots)
        if hit:
            ob.hide_render = True
            ob.hide_viewport = True
            hidden.append(ob.name)
    if hidden:
        print("@@HIDE@@", "ocultos:", ", ".join(hidden))
    return hidden


def _kit_materials(skin=None):
    skin = Vector(skin) if skin else Vector((0.85, 0.64, 0.47))
    blush = tuple(skin.lerp(Vector((0.92, 0.44, 0.36)), 0.38))
    return {
        "sclera": M.pbr("SRVC_Sclera", "#F7F2E7", rough=0.38, spec=0.42),
        "iris": M.pbr("SRVC_Iris", "#54371F", rough=0.30, spec=0.55),
        "pupil": M.pbr("SRVC_Pupil", "#14100F", rough=0.25, spec=0.50),
        "highlight": M.pbr("SRVC_EyeLight", "#FFFFFF", rough=0.10, spec=0.80,
                           emission="#FFFFFF", emission_strength=1.15),
        "brow": M.pbr("SRVC_BrowMat", "#241C16", rough=0.60),
        "mouth": M.pbr("SRVC_MouthMat", "#4A2A22", rough=0.50),
        "nose": M.pbr("SRVC_NoseMat", tuple(skin), rough=0.62, spec=0.35),
        "cheek": M.pbr("SRVC_CheekMat", blush, rough=0.66, spec=0.30),
    }


def _sample_skin(head_objs):
    """Color de piel: material más usado entre las mallas de cabeza (sin casco)."""
    counts = {}
    colors = {}
    for ob in head_objs:
        if ob.type != "MESH" or any(
                w in ob.name.lower() for w in ("helmet", "hardhat", "casco")):
            continue
        for p in ob.data.polygons:
            if p.material_index < len(ob.material_slots):
                m = ob.material_slots[p.material_index].material
                if m:
                    counts[m.name] = counts.get(m.name, 0) + 1
                    colors[m.name] = _base_color(m)
    if not counts:
        return None
    top = max(counts, key=lambda k: counts[k])
    return colors.get(top)


def _eye_lens(name, cx, cz, half_w, half_h, surf, mat, coll, bulge=0.0034,
              segs=28, rows=7, tilt=0.06):
    """Lente de almendra apoyada en la cara: ojo cartoon plano, estilo 2D."""
    side = 1.0 if cx >= 0 else -1.0
    rings = []
    for i in range(rows + 1):
        u = max(0.08, i / rows)
        row = []
        for j in range(segs):
            t = TAU * j / segs
            ct, st = math.cos(t), math.sin(t)
            ax = math.copysign(abs(ct) ** 1.55, ct)
            az = math.copysign(abs(st) ** 1.55, st)
            x = cx + ax * half_w * u
            z = cz + az * half_h * u + tilt * side * ax * half_w * u * 0.25
            p, n = surf.hit_or(x, z)
            g = (1.0 - u * u) ** 0.75
            row.append(tuple(p + n * (0.0012 + bulge * g)))
        rings.append(row)
    bm = mk.bm_from_rings(rings, "pole", "none", cap_round=(0.0008, 0.0))
    ob = mk.new_object(name, bm, material=mat, collection=coll)
    mk.solidify(ob, 0.0009, offset=1.0)
    return ob


def _fan_disc(name, center, n, r_axis, u_axis, radius, offset, mat, coll, segs=28):
    bm = bmesh.new()
    c0 = bm.verts.new(tuple(center + n * offset))
    rim = []
    for i in range(segs):
        a = TAU * i / segs
        p = center + n * offset + (r_axis * math.cos(a) + u_axis * math.sin(a)) * radius
        rim.append(bm.verts.new(tuple(p)))
    for i in range(segs):
        bm.faces.new((c0, rim[i], rim[(i + 1) % segs]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mk.new_object(name, bm, material=mat, collection=coll)


def _eye_discs(side, cx, cz, half_w, half_h, surf, lib, coll, bulge=0.0034):
    p0, n = surf.hit_or(cx, cz)
    p0 = p0 + n * (0.0012 + bulge)
    u = Vector((0.0, 0.0, 1.0))
    u = u - n * u.dot(n)
    if u.length < 1e-4:
        u = Vector((0.0, 1.0, 0.0)) - n * n.y
    u = u.normalized()
    r = u.cross(n).normalized()
    tag = "L" if side > 0 else "R"
    iris = _fan_disc("SRVC_Iris_%s" % tag, p0, n, r, u, 0.55 * half_w,
                     0.0006, lib["iris"], coll)
    pupil = _fan_disc("SRVC_Pupil_%s" % tag, p0, n, r, u, 0.24 * half_w,
                      0.0011, lib["pupil"], coll)
    hp = p0 + u * (0.30 * half_h) + r * (side * 0.26 * half_w)
    hl = _fan_disc("SRVC_EyeLight_%s" % tag, hp, n, r, u, 0.13 * half_w,
                   0.0016, lib["highlight"], coll, segs=20)
    return [iris, pupil, hl]


def _brow(name, side, cx, cz, half_w, half_h, surf, mat, coll):
    span = 1.10 * half_w
    zb = cz + half_h * 1.18
    tube = max(0.0016, 0.055 * 2 * half_w)
    pts, radii = [], []
    for t, w in ((-1.0, 0.85), (-0.35, 1.0), (0.35, 1.05), (1.0, 0.80)):
        x = cx + side * t * span
        z = zb + half_h * (0.16 * (1 - t * t) - 0.06 * t)
        p, n = surf.hit_or(x, z)
        pts.append(tuple(p + n * 0.0012))
        radii.append((tube * w, tube * w * 0.8))
    return mk.sweep(name, pts, radii, n=10, e=2.0, up=(0, -1, 0),
                    cap_start="pole", cap_end="pole",
                    cap_round=(tube * 0.5, tube * 0.5),
                    material=mat, collection=coll)


def _smile(frame, surf, mat, coll, scale=1.0):
    """Sonrisa reconocible: línea curva con comisuras arriba."""
    half_w = frame["face_half_w"]
    span = 0.55 * half_w * scale
    z0 = frame["eye_z"] - 0.34 * frame["skull_h"]
    lift = 0.10 * half_w
    r = max(0.0016, 0.022 * half_w)
    pts, radii = [], []
    for i, w in enumerate((0.75, 1.0, 1.08, 1.0, 0.75)):
        t = -1.0 + 2.0 * i / 4
        x = t * span
        z = z0 + lift * (t * t)
        p, n = surf.hit_or(x, z)
        pts.append(tuple(p + n * 0.0016))
        radii.append((r * w, r * w))
    return mk.sweep("SRVC_Smile", pts, radii, n=10, e=2.0, up=(0, -1, 0),
                    cap_start="pole", cap_end="pole",
                    cap_round=(r * 0.6, r * 0.6),
                    material=mat, collection=coll)


def _nose(frame, surf, mat, coll):
    """Nariz simple: botón pequeño del tono de piel medido del modelo."""
    half_w = frame["face_half_w"]
    z = frame["eye_z"] - 0.20 * frame["skull_h"]
    p, n = surf.hit_or(0.0, z)
    rot = Vector((0.0, 1.0, 0.0)).rotation_difference(n).to_matrix()
    return mk.ellipsoid("SRVC_Nose", tuple(p + n * 0.002),
                        (0.055 * half_w, 0.075 * half_w, 0.060 * half_w),
                        rot=rot, segs=16, rings=10,
                        material=mat, collection=coll)


def _cheeks(frame, surf, mat, coll):
    half_w = frame["face_half_w"]
    z = frame["eye_z"] - 0.19 * frame["skull_h"]
    out = []
    for s in (1, -1):
        p, n = surf.hit_or(s * 0.58 * half_w, z)
        u = Vector((0.0, 0.0, 1.0))
        u = (u - n * u.dot(n)).normalized()
        r = u.cross(n).normalized()
        out.append(_fan_disc("SRVC_Cheek_%s" % ("L" if s > 0 else "R"),
                             p, n, r, u, 0.16 * half_w, 0.0006,
                             mat, coll, segs=24))
    return out


def attach_to_bone(ob, arm, bone_name):
    """Emparenta el objeto a un hueso conservando su transformación mundial.

    El padre BONE usa como origen la COLA del hueso (offset = longitud en Y),
    no la cabeza: `matrix_parent_inverse` tiene que compensar ese offset o la
    pieza aparece desplazada una longitud de hueso (bug de la fase 4.6.4).
    """
    bpy.context.view_layer.update()
    world = ob.matrix_world.copy()
    ob.parent = arm
    pb = arm.pose.bones.get(bone_name)
    if pb is None:
        print("@@WARN@@", "hueso", bone_name, "no encontrado; kit emparentado a la armadura")
        ob.parent_type = "OBJECT"
        ob.matrix_parent_inverse = arm.matrix_world.inverted() @ world
        bpy.context.view_layer.update()
        return ob
    ob.parent_type = "BONE"
    ob.parent_bone = bone_name
    bone_mtx = (arm.matrix_world @ pb.matrix
                @ Matrix.Translation((0.0, pb.bone.length, 0.0)))
    ob.matrix_parent_inverse = bone_mtx.inverted() @ world
    bpy.context.view_layer.update()
    return ob


def face_kit(arm, head_objs, opts, coll=None):
    """Construye el rostro cartoon completo. Devuelve (objetos, medidas)."""
    if not head_objs:
        print("@@WARN@@", "sin mallas de cabeza; no se construye el rostro")
        return [], None
    coll = coll or bpy.context.scene.collection
    surf = HeadSurface(head_objs)
    frame = face_frame(arm, head_objs, surf)
    if frame is None:
        return [], None
    hints = find_eye_hints(arm, head_objs, surf, frame)
    if hints:
        frame = face_frame(arm, head_objs, surf, eye_hints=hints)

    eye_scale = float(opts.get("eye_scale", 1.0))
    half_w = frame["face_half_w"]
    eye_hw = 0.24 * half_w * eye_scale
    eye_hh = 1.28 * eye_hw

    # despejar el borde del casco: si la visera tapa la ceja, bajar el rostro
    brow_z = frame["eye_z"] + eye_hh * 1.18
    tries = 0
    while (tries < 3
           and surf.helmet_hit(0.0, brow_z) is not None
           and frame["eye_z"] - 0.05 * frame["skull_h"]
           > frame["base"] + 0.24 * frame["skull_h"]):
        frame["eye_z"] -= 0.05 * frame["skull_h"]
        brow_z = frame["eye_z"] + eye_hh * 1.18
        tries += 1
        print("@@FACE@@", "rostro bajado para despejar el casco")

    lib = _kit_materials(_sample_skin(head_objs))
    obs = []
    for s in (1, -1):
        tag = "L" if s > 0 else "R"
        cx = s * frame["eye_dx"]
        obs.append(_eye_lens("SRVC_Eye_%s" % tag, cx, frame["eye_z"],
                             eye_hw, eye_hh, surf, lib["sclera"], coll))
        obs += _eye_discs(s, cx, frame["eye_z"], eye_hw, eye_hh, surf, lib, coll)
        obs.append(_brow("SRVC_Brow_%s" % tag, s, cx, frame["eye_z"],
                         eye_hw, eye_hh, surf, lib["brow"], coll))
    obs.append(_smile(frame, surf, lib["mouth"], coll,
                      scale=float(opts.get("smile", 1.0))))
    obs.append(_nose(frame, surf, lib["nose"], coll))
    if opts.get("cheeks", True):
        obs += _cheeks(frame, surf, lib["cheek"], coll)

    for ob in obs:
        mk.subsurf(ob, 1)
        attach_to_bone(ob, arm, "Head")
    print("@@FACE@@", "kit: %d piezas · ancho de cara %.3f m · ojos x%.2f"
          % (len(obs), 2 * half_w, eye_scale))
    return obs, frame


# --------------------------------------------------------------------------- #
# rostro original -> piezas animables (apariencia aprobada intacta)
# --------------------------------------------------------------------------- #
FACE_MAT_RX = (
    ("eye", re.compile(r"(?i)^(eye|ojo)s?$")),
    ("brow", re.compile(r"(?i)(brow|ceja)")),
    ("mouth", re.compile(r"(?i)(moustache|mustache|bigote|mouth|boca)")),
)
FACE_PART_NAMES = ("SRVC_Eye_L", "SRVC_Eye_R", "SRVC_Brow_L", "SRVC_Brow_R",
                   "SRVC_Smile")


def _face_material_kind(mat_name, extra=None):
    key = (mat_name or "").split(".")[0]
    if extra:
        kind = extra.get(key) or extra.get(mat_name)
        if kind:
            return kind
    for kind, rx in FACE_MAT_RX:
        if rx.search(mat_name or ""):
            return kind
    return None


def _material_islands(me, mat_index):
    """Islas (componentes conexas) de las caras de un material."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    pending = {f.index for f in bm.faces if f.material_index == mat_index}
    out = []
    while pending:
        stack = [pending.pop()]
        comp = {stack[0]}
        while stack:
            f = bm.faces[stack.pop()]
            for e in f.edges:
                for lf in e.link_faces:
                    if lf.index in pending:
                        pending.remove(lf.index)
                        comp.add(lf.index)
                        stack.append(lf.index)
        co = [v.co for fi in comp for v in bm.faces[fi].verts]
        mn = Vector((min(p.x for p in co), min(p.y for p in co),
                     min(p.z for p in co)))
        mx = Vector((max(p.x for p in co), max(p.y for p in co),
                     max(p.z for p in co)))
        out.append({"faces": comp, "center": (mn + mx) * 0.5,
                    "dims": mx - mn})
    bm.free()
    return out


def _faces_disjoint(me, faces):
    """True si las caras no comparten vertices con el resto de la malla.

    Garantiza que extraerlas no altera la subdivisión ni el sombreado del
    resto de la cabeza: las islas del pack son independientes.
    """
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    ok = True
    for f in bm.faces:
        inside = f.index in faces
        for v in f.verts:
            touches_in = any(lf.index in faces for lf in v.link_faces)
            if inside != touches_in:
                ok = False
                break
        if not ok:
            break
    bm.free()
    return ok


def _drop_faces(ob, drop=None, keep=None):
    """Borra caras conservando el resto de la malla (y sus pesos)."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()
    if keep is not None:
        kill = [f for f in bm.faces if f.index not in keep]
    else:
        kill = [f for f in bm.faces if f.index in (drop or ())]
    if kill:
        bmesh.ops.delete(bm, geom=kill, context="FACES")
        bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    return len(kill)


def extract_face_parts(arm=None, coll=None, materials=None):
    """Separa ojos, cejas y boca del pack en objetos `SRVC_*` animables.

    No crea geometría nueva ni materiales nuevos: duplica las islas exactas de
    la malla original (pesos y modificadores incluidos) y las retira de la
    cabeza. El resultado en reposo es idéntico al aprobado; solo pasa a poder
    keyframearse como sistema de expresiones.

    `materials` permite mapear por personaje los nombres del pack cuando no
    siguen la convención (`{"Brown": "eye", "Hair_Brown": "brow"}`), como en
    Ultimate Modular Women.
    """
    existing = {n: bpy.data.objects.get(n) for n in FACE_PART_NAMES}
    if all(existing.values()):
        return existing

    plan = []
    for ob in bpy.context.scene.objects:
        if ob.type != "MESH" or not ob.material_slots or not ob.data.vertices:
            continue
        ys = [v.co.y for v in ob.data.vertices]
        xs = [v.co.x for v in ob.data.vertices]
        front, back = min(ys), max(ys)
        depth = max(back - front, 1e-6)
        width = max(max(xs) - min(xs), 1e-6)
        for mi, slot in enumerate(ob.material_slots):
            kind = _face_material_kind(
                slot.material.name if slot.material else "", materials)
            if kind is None:
                continue
            islands = _material_islands(ob.data, mi)
            if not islands:
                continue
            if kind == "mouth":
                groups = {"": set().union(*[set(i["faces"]) for i in islands])}
                names = {"": "SRVC_Smile"}
            else:
                groups, names = {}, {}
                for isl in islands:
                    if kind == "brow":
                        # el material de cejas también pinta el pelo: solo las
                        # islas pequeñas y delanteras son cejas
                        if isl["center"].y > front + 0.35 * depth:
                            continue
                        if isl["dims"].x > 0.35 * width:
                            continue
                    tag = "L" if isl["center"].x >= 0.0 else "R"
                    groups.setdefault(tag, set()).update(isl["faces"])
                    names[tag] = ("SRVC_Eye_%s" if kind == "eye"
                                  else "SRVC_Brow_%s") % tag
            for key, faces in groups.items():
                name = names[key]
                if existing.get(name) is not None:
                    continue
                if not _faces_disjoint(ob.data, faces):
                    print("@@WARN@@", "isla no independiente; no se extrae:", name)
                    continue
                plan.append((ob, faces, name))

    if not plan:
        return {n: bpy.data.objects.get(n) for n in FACE_PART_NAMES
                if bpy.data.objects.get(n)}

    created = {}
    for ob, faces, name in plan:
        target = coll or (ob.users_collection[0] if ob.users_collection
                          else bpy.context.scene.collection)
        dup = ob.copy()
        dup.data = ob.data.copy()
        dup.name = name
        dup.data.name = name + "_mesh"
        target.objects.link(dup)
        _drop_faces(dup, keep=faces)
        dup["srvx_facepart"] = 1
        created[name] = dup

    # quitar del original SOLO las islas extraídas (verificado: no comparten
    # vértices con el resto, así que la apariencia del resto no cambia)
    for ob in {id(p[0]): p[0] for p in plan}.values():
        drop = set()
        for o, faces, _n in plan:
            if o == ob:
                drop |= faces
        _drop_faces(ob, drop=drop)

    bpy.context.view_layer.update()
    print("@@FACE@@", "rostro original -> piezas animables:",
          ", ".join(sorted(created)))
    return {n: bpy.data.objects.get(n) for n in FACE_PART_NAMES
            if bpy.data.objects.get(n)}


def split_hair(materials):
    """Saca el pelo a su propio objeto antes de suavizar la cabeza.

    Los packs de Quaternius modelan el peinado como conchas sueltas dentro de
    la malla de la cabeza. Catmull-Clark sobre una concha abierta la encoge y
    la hunde en la cara (mechones atravesando la mejilla). Al separarlas en su
    propia malla, el cráneo se suaviza y el peinado conserva la forma original.

    `materials` son prefijos de material de la ficha (`["Hair", "Hair_Blond"]`).
    Devuelve los objetos nuevos.
    """
    wanted = {m.split(".")[0] for m in (materials or [])}
    out = []
    for ob in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
        slots = {i for i, s in enumerate(ob.material_slots)
                 if s.material and s.material.name.split(".")[0] in wanted}
        if not slots:
            continue
        faces = {p.index for p in ob.data.polygons if p.material_index in slots}
        if not faces:
            continue
        target = (ob.users_collection[0] if ob.users_collection
                  else bpy.context.scene.collection)
        dup = ob.copy()
        dup.data = ob.data.copy()
        dup.name = ob.name + "_Hair"
        dup.data.name = dup.name + "_mesh"
        target.objects.link(dup)
        _drop_faces(dup, keep=faces)
        _drop_faces(ob, drop=faces)
        dup["srvx_hair"] = 1
        out.append(dup)

    if out:
        bpy.context.view_layer.update()
        print("@@HAIR@@", ", ".join(o.name for o in out))
    return out


def eye_hints_from_parts():
    """Centro y separación de los ojos ya extraídos, para anclar el rostro."""
    left = bpy.data.objects.get("SRVC_Eye_L")
    right = bpy.data.objects.get("SRVC_Eye_R")
    if left is None or right is None:
        return None
    centers = []
    for ob in (left, right):
        pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        mn = Vector((min(p.x for p in pts), min(p.y for p in pts),
                     min(p.z for p in pts)))
        mx = Vector((max(p.x for p in pts), max(p.y for p in pts),
                     max(p.z for p in pts)))
        centers.append((mn + mx) * 0.5)
    z = (centers[0].z + centers[1].z) / 2.0
    dx = (abs(centers[0].x) + abs(centers[1].x)) / 2.0
    return {"z": z, "dx": max(dx, 0.02)}


def add_smile(arm, head_objs, coll=None, scale=1.0, dz=0.0):
    """Crea la boca animable cuando el pack no modela ninguna.

    Ultimate Modular Women no trae boca (ni material de boca). Se añade una
    línea curva sobre la superficie del rostro, con el material del sistema de
    expresiones, para que `SRVC_Smile` exista y pueda animarse.
    """
    smile = bpy.data.objects.get("SRVC_Smile")
    if smile is not None:
        return smile
    surf = HeadSurface(head_objs)
    frame = face_frame(arm, head_objs, surf, eye_hints_from_parts())
    if frame is None:
        return None
    lib = _kit_materials(_sample_skin(head_objs))
    smile = _smile(frame, surf, lib["mouth"], coll, scale=scale)
    if dz:
        smile.location.z += dz
    attach_to_bone(smile, arm, "Head")
    print("@@FACE@@", "boca añadida sobre el rostro del pack")
    return smile


# --------------------------------------------------------------------------- #
# materiales
# --------------------------------------------------------------------------- #
def matte_pass(objs, rough_min=0.62, rough_max=0.88, spec_max=0.32):
    """Acabado mate y uniforme: sube rugosidad, corta especular, respeta
    herramientas metálicas."""
    seen = set()
    for ob in objs:
        if ob.type != "MESH":
            continue
        for slot in ob.material_slots:
            m = slot.material
            if m is None or m.name in seen:
                continue
            seen.add(m.name)
            b = _bsdf(m)
            if b is None:
                continue
            met = b.inputs.get("Metallic")
            if met is not None and met.default_value >= 0.85:
                continue
            r = b.inputs.get("Roughness")
            if r is not None:
                r.default_value = min(max(r.default_value, rough_min), rough_max)
            s = b.inputs.get("Specular IOR Level")
            if s is not None:
                s.default_value = min(s.default_value, spec_max)


def apply_palette(objs, rules):
    """Recolorea por prefijo de material (tolera sufijos .001). Las reglas
    vienen de la ficha del personaje en servi/cast.py."""
    if not rules:
        return
    used = set()
    for ob in objs:
        for slot in ob.material_slots:
            if slot.material:
                used.add(slot.material.name)
    for m in bpy.data.materials:
        if m.name not in used or not m.use_nodes:
            continue
        for prefix, color, rough in rules:
            if m.name == prefix or m.name.startswith(prefix + "."):
                b = _bsdf(m)
                if b is None:
                    break
                b.inputs["Base Color"].default_value = (*color, 1.0)
                b.inputs["Roughness"].default_value = rough
                m.diffuse_color = (*color, 1.0)
                print("@@PALETTE@@", m.name, "->", prefix)
                break


# --------------------------------------------------------------------------- #
# estadística
# --------------------------------------------------------------------------- #
def _eval_tris(ob, deps):
    try:
        ev = ob.evaluated_get(deps)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        n = len(me.loop_triangles)
        ev.to_mesh_clear()
        return n
    except Exception:
        return len(ob.data.polygons)


def stats(arm, objs=None):
    objs = objs or [o for o in bpy.context.scene.objects if o.type == "MESH"]
    deps = bpy.context.evaluated_depsgraph_get()
    rows, base_t, eval_t = [], 0, 0
    for ob in objs:
        ob.data.calc_loop_triangles()
        b = len(ob.data.loop_triangles)
        e = _eval_tris(ob, deps)
        rows.append((ob.name, b, e, bool(ob.hide_render)))
        base_t += b
        eval_t += e
    return {"objects": rows, "base_tris": base_t, "eval_tris": eval_t,
            "bones": len(arm.data.bones) if arm else 0}


# --------------------------------------------------------------------------- #
# orquestador
# --------------------------------------------------------------------------- #
TREATMENT = {
    "head": dict(subsurf=2),
    "hand": dict(subsurf=2),
    "arm": dict(subsurf=1),
    "leg": dict(subsurf=1, bevel=0.004),
    "torso": dict(subsurf=1, bevel=0.005),
}


def refine(arm, spec, opts=None):
    """Pipeline completo de la fase 4.6.4 sobre una base abierta en memoria.
    Devuelve un reporte para el manifiesto y la consola."""
    opts = dict(opts or {})
    opts.setdefault("face", True)
    opts.setdefault("keep_eyes", False)
    face_opts = dict(spec.get("face", {}))
    for k in ("eye_scale", "smile", "head_scale", "cheeks"):
        if k in opts:
            face_opts[k] = opts[k]

    # 0 · piezas visibles: algunas bases del pack traen mallas ocultas
    # (Casual_2 oculta el pantalón). El derivado es un personaje completo.
    for ob in bpy.context.scene.objects:
        if ob.type == "MESH" and ob.hide_render:
            ob.hide_render = False
            print("@@SHOW@@", ob.name)

    # 0b · pelo a su propia malla (los packs lo modelan como conchas dentro de
    # la cabeza; con subdivisión se hundiría en la cara)
    hair = split_hair(spec.get("hair")) if spec.get("hair") else []
    hair_names = {ob.name for ob in hair}

    regions = classify(arm)
    meshes = [ob for ob in bpy.context.scene.objects if ob.type == "MESH"]
    by = {}
    for ob in meshes:
        reg = "prop" if ob.name in hair_names else regions.get(ob.name, "prop")
        by.setdefault(reg, []).append(ob)
    for reg in sorted(by):
        print("@@REGION@@", reg, len(by[reg]),
              ", ".join(o.name for o in by[reg])[:110])

    report = {"regions": {k: [o.name for o in v] for k, v in by.items()}}
    if hair:
        report["hair"] = sorted(hair_names)

    # 1 · sombreado suave global (adiós facetado low poly)
    for ob in meshes:
        shade_smooth(ob)

    # 2 · relajado de formas duras: solo cabeza y manos
    for ob in by.get("head", []) + by.get("hand", []):
        relax(ob, factor=0.30, iterations=2)

    # 3 · proporciones: cabeza levemente mayor (lectura cartoon). El pelo
    # acompaña el mismo factor para no dejar el cráneo fuera del peinado.
    scale_region_around_bone(arm, by.get("head", []) + hair, "Head",
                             float(face_opts.get("head_scale", 1.06)))

    # 4 · manos: puntas de dedos redondeadas
    round_fingertips(arm, by.get("hand", []))

    # 5 · mejillas y mentón amables
    soften_face(arm, by.get("head", []))

    # 6 · modificadores selectivos, siempre antes del Armature. La ficha puede
    # ajustar el tratamiento (p. ej. menos subdivisión en cabezas con pelo
    # modelado como conchas separadas, donde Catmull-Clark las hunde en la cara).
    treatment = dict(TREATMENT)
    for reg, tr in (spec.get("treatment") or {}).items():
        treatment[reg] = dict(treatment.get(reg, {}), **tr)
    for reg, tr in treatment.items():
        for ob in by.get(reg, []):
            if tr.get("bevel"):
                add_bevel(ob, tr["bevel"])
            if tr.get("subsurf"):
                add_subsurf(ob, tr["subsurf"])
    for ob in meshes:
        reg = regions.get(ob.name, "prop")
        if reg not in treatment or not treatment[reg].get("subsurf"):
            weighted_normals(ob)

    # 7 · rostro animable. Por defecto se extraen los rasgos originales del
    # pack (ojos, cejas, boca) tal cual: la apariencia aprobada no cambia.
    # `face_style="overlay"` conserva el kit cartoon superpuesto de 4.6.4.
    style = opts.get("face_style") or spec.get("face_style") or "original"
    if opts.get("face", True) and by.get("head"):
        if style == "overlay":
            report["hidden_originals"] = hide_originals(
                by["head"], keep_eyes=opts.get("keep_eyes", False))
            _obs, frame = face_kit(arm, by["head"], face_opts)
            if frame:
                report["face_frame"] = {k: round(v, 4) for k, v in frame.items()}
        else:
            fmats = face_opts.get("materials") or {}
            parts = extract_face_parts(arm, materials=fmats)
            if not bpy.data.objects.get("SRVC_Smile"):
                # El pack no modela boca (Ultimate Modular Women): se añade una
                # línea curva con el material de expresiones para que el
                # lip-sync y las sonrisas tengan dónde actuar.
                if add_smile(arm, by["head"],
                             scale=float(face_opts.get("smile", 1.0))):
                    parts = extract_face_parts(arm, materials=fmats)
            report["face_parts"] = sorted(parts)

    # 8 · materiales mate + paleta del personaje
    matte_pass(meshes)
    apply_palette(meshes, spec.get("palette", []))

    # 9 · estadística de control
    report["stats"] = stats(arm, meshes)
    return report
