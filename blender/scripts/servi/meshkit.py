"""Construcción de malla por barrido de perfiles.

El objetivo es explícito: **no** armar un personaje con esferas y cilindros
pegados. Todo lo orgánico se genera como una superficie de quads continua
(anillos de perfil unidos por loops), que después subdivide. Eso da transiciones
suaves de volumen, loops que siguen la forma y una silueta que se lee.

Convenciones del proyecto (las mismas que espera `blender-character-rigging`):

- 1 unidad = 1 metro.
- El personaje mira hacia **-Y**; su izquierda anatómica es **+X**.
- Pies en Z = 0, centrado en X = 0.
- Cada parte declara un grupo de vértices `part:<nombre>`; el rig lo usa para
  asignar pesos sin depender de "bone heat".
"""
import math

import bmesh
import bpy
from mathutils import Quaternion, Vector

TAU = math.tau


# --------------------------------------------------------------------------- #
# perfil
# --------------------------------------------------------------------------- #
def profile(n, rx, ry, e=2.0, phase=0.0):
    """Anillo cerrado en el plano local.

    `e` es el exponente de superelipse: 2 = elipse, 3–4 = sección de torso
    (más plana de pecho y espalda), 1.4 = forma de gota.
    """
    pts = []
    for i in range(n):
        t = TAU * i / n + phase
        c, s = math.cos(t), math.sin(t)
        x = math.copysign(abs(c) ** (2.0 / e), c) * rx
        y = math.copysign(abs(s) ** (2.0 / e), s) * ry
        pts.append((x, y))
    return pts


def _frames(path, up=(0.0, 0.0, 1.0)):
    """Marcos de transporte paralelo: sin giros bruscos en curvas."""
    pts = [Vector(p) for p in path]
    n = len(pts)
    tangents = []
    for i in range(n):
        if i == 0:
            t = pts[1] - pts[0]
        elif i == n - 1:
            t = pts[-1] - pts[-2]
        else:
            t = pts[i + 1] - pts[i - 1]
        if t.length < 1e-9:
            t = Vector((0, 0, 1))
        tangents.append(t.normalized())

    ref = Vector(up)
    if abs(tangents[0].dot(ref)) > 0.94:
        ref = Vector((0.0, 1.0, 0.0))
    first = (ref - tangents[0] * ref.dot(tangents[0]))
    normals = [first.normalized() if first.length > 1e-9 else Vector((1, 0, 0))]
    for i in range(1, n):
        axis = tangents[i - 1].cross(tangents[i])
        if axis.length < 1e-9:
            normals.append(normals[-1].copy())
        else:
            q = Quaternion(axis.normalized(), tangents[i - 1].angle(tangents[i]))
            v = q @ normals[-1]
            v = (v - tangents[i] * v.dot(tangents[i])).normalized()
            normals.append(v)
    binormals = [t.cross(nm).normalized() for t, nm in zip(tangents, normals)]
    return tangents, normals, binormals


def rings_along(path, radii, n=16, e=2.0, up=(0, 0, 1), phase=0.0, twist=None, arc=None):
    """Anillos 3D a lo largo de un camino. `radii` = [(rx, ry), …] o [(r), …].

    `arc=(a0, a1)` en grados genera una superficie abierta (no cierra el anillo).
    """
    pts = [Vector(p) for p in path]
    tangents, normals, binormals = _frames(pts, up)
    rings = []
    for i, p in enumerate(pts):
        r = radii[i]
        rx, ry = (r, r) if isinstance(r, (int, float)) else (r[0], r[1])
        ee = e[i] if isinstance(e, (list, tuple)) else e
        ph = phase + (twist[i] if twist else 0.0)
        if arc:
            a0, a1 = (math.radians(a) for a in arc)
            prof = [(_arc_pt(rx, ry, ee, a0 + (a1 - a0) * k / (n - 1)))
                    for k in range(n)]
        else:
            prof = profile(n, rx, ry, ee, ph)
        ring = [p + normals[i] * x + binormals[i] * y for (x, y) in prof]
        rings.append(ring)
    return rings


def _arc_pt(rx, ry, e, t):
    c, s = math.cos(t), math.sin(t)
    x = math.copysign(abs(c) ** (2.0 / e), c) * rx
    y = math.copysign(abs(s) ** (2.0 / e), s) * ry
    return (x, y)


def bm_from_rings(rings, cap_start="ngon", cap_end="ngon", cap_round=(0.0, 0.0),
                  closed=True):
    """Une anillos consecutivos con quads. Devuelve un `bmesh` nuevo.

    `cap_*`: "ngon" (tapa plana), "pole" (punta redondeada con abanico) o
    "none" (abierto, para conchas que luego llevan Solidify).
    """
    bm = bmesh.new()
    vrings = [[bm.verts.new(co) for co in ring] for ring in rings]
    n = len(vrings[0])
    span = n if closed else n - 1
    for a, b in zip(vrings, vrings[1:]):
        for i in range(span):
            j = (i + 1) % n
            try:
                bm.faces.new((a[i], a[j], b[j], b[i]))
            except ValueError:
                pass
    if closed:
        _cap(bm, vrings[0], rings[0], cap_start, -cap_round[0])
        _cap(bm, vrings[-1], rings[-1], cap_end, cap_round[1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _cap(bm, vring, ring, mode, offset):
    if mode == "none":
        return
    if mode == "ngon":
        if len(vring) > 4:
            bm.faces.new(vring)
        else:
            bm.faces.new(vring)
        return
    center = sum((Vector(c) for c in ring), Vector()) / len(ring)
    if offset:
        normal = (Vector(ring[0]) - center).cross(Vector(ring[1]) - center)
        if normal.length > 1e-9:
            center = center + normal.normalized() * offset
    v = bm.verts.new(center)
    n = len(vring)
    for i in range(n):
        bm.faces.new((vring[i], vring[(i + 1) % n], v))


def new_object(name, bm, material=None, collection=None, part=None, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    if material is not None:
        ob.data.materials.append(material)
    if part:
        vg = ob.vertex_groups.new(name=f"part:{part}")
        vg.add(list(range(len(me.vertices))), 1.0, "REPLACE")
    return ob


def sweep(name, path, radii, n=16, e=2.0, up=(0, 0, 1), phase=0.0, twist=None,
          cap_start="ngon", cap_end="ngon", cap_round=(0.0, 0.0), arc=None,
          closed=True, **kw):
    rings = rings_along(path, radii, n, e, up, phase, twist, arc=arc)
    bm = bm_from_rings(rings, cap_start, cap_end, cap_round, closed=closed)
    return new_object(name, bm, **kw)


def spherical_cap(name, center, radius, direction=(0, -1, 0), half_angle=40.0,
                  segs=28, rings=6, **kw):
    """Casquete sobre una esfera, orientado hacia `direction`.

    Es la forma correcta para iris y pupila: se pega a la superficie del globo
    ocular en lugar de flotar como un disco.
    """
    d = Vector(direction).normalized()
    q = Vector((0.0, 0.0, 1.0)).rotation_difference(d)
    rows = []
    for i in range(rings + 1):
        t = math.radians(half_angle) * i / rings
        t = max(t, 1e-4)
        row = []
        for j in range(segs):
            a = TAU * j / segs
            p = Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a),
                        math.cos(t))) * radius
            row.append(Vector(center) + q @ p)
        rows.append(row)
    bm = bm_from_rings(rows, "pole", "none", cap_round=(radius * 0.02, 0.0))
    return new_object(name, bm, **kw)


def ellipsoid(name, center, radii, segs=24, rings=14, rot=None, **kw):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    for v in bm.verts:
        v.co.x *= radii[0]
        v.co.y *= radii[1]
        v.co.z *= radii[2]
    if rot:
        for v in bm.verts:
            v.co = rot @ v.co
    for v in bm.verts:
        v.co += Vector(center)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_object(name, bm, **kw)


def rounded_box(name, center, size, radius=0.01, segments=3, rot=None, **kw):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=radius,
                    segments=segments, profile=0.5, affect="EDGES",
                    clamp_overlap=True)
    if rot:
        for v in bm.verts:
            v.co = rot @ v.co
    for v in bm.verts:
        v.co += Vector(center)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_object(name, bm, **kw)


def torus(name, center, major=0.1, minor=0.01, seg_major=32, seg_minor=10, axis="Z", **kw):
    bm = bmesh.new()
    rings = []
    for i in range(seg_major):
        a = TAU * i / seg_major
        c = Vector((math.cos(a) * major, math.sin(a) * major, 0.0))
        tangent = Vector((-math.sin(a), math.cos(a), 0.0))
        radial = Vector((math.cos(a), math.sin(a), 0.0))
        ring = []
        for j in range(seg_minor):
            b = TAU * j / seg_minor
            ring.append(c + radial * (math.cos(b) * minor) + Vector((0, 0, math.sin(b) * minor)))
        rings.append([bm.verts.new(p) for p in ring])
    for i in range(seg_major):
        a, b = rings[i], rings[(i + 1) % seg_major]
        for j in range(seg_minor):
            k = (j + 1) % seg_minor
            bm.faces.new((a[j], a[k], b[k], b[j]))
    if axis == "X":
        for v in bm.verts:
            v.co = Quaternion((0, 1, 0), math.pi / 2) @ v.co
    elif axis == "Y":
        for v in bm.verts:
            v.co = Quaternion((1, 0, 0), math.pi / 2) @ v.co
    for v in bm.verts:
        v.co += Vector(center)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_object(name, bm, **kw)


def shell(rings, thickness=0.006, offset=-1.0, **kw):
    """Superficie abierta + Solidify: gorra, cabello, visera, correas."""
    bm = bm_from_rings(rings, "none", "none")
    ob = new_object(kw.pop("name"), bm, **kw)
    m = ob.modifiers.new("Solidify", "SOLIDIFY")
    m.thickness = thickness
    m.offset = offset
    m.use_rim = True
    return ob


# --------------------------------------------------------------------------- #
# operaciones
# --------------------------------------------------------------------------- #
def subsurf(ob, levels=2, render_levels=None):
    m = ob.modifiers.new("Subdivision", "SUBSURF")
    m.levels = levels
    m.render_levels = render_levels if render_levels is not None else levels
    m.quality = 3
    return m


def bevel(ob, width=0.004, segments=2, angle=40.0):
    m = ob.modifiers.new("Bevel", "BEVEL")
    m.width = width
    m.segments = segments
    m.limit_method = "ANGLE"
    m.angle_limit = math.radians(angle)
    return m


def solidify(ob, thickness=0.006, offset=-1.0):
    m = ob.modifiers.new("Solidify", "SOLIDIFY")
    m.thickness = thickness
    m.offset = offset
    return m


def mirror_x(ob, name=None):
    """Copia espejada real (no modificador): el export debe llevar la geometría."""
    me = ob.data.copy()
    dup = bpy.data.objects.new(name or ob.name.replace(".L", ".R"), me)
    for c in ob.users_collection:
        c.objects.link(dup)
    dup.matrix_world = ob.matrix_world.copy()
    for v in me.vertices:
        v.co.x = -v.co.x
    me.flip_normals()
    return dup


def join(objs, name, active=None):
    objs = [o for o in objs if o is not None]
    target = active or objs[0]
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = target
    if len(objs) > 1:
        bpy.ops.object.join()
    target.name = name
    target.data.name = name
    return target


def apply_modifiers(ob, only=None):
    bpy.context.view_layer.objects.active = ob
    for m in list(ob.modifiers):
        if only and m.type not in only:
            continue
        bpy.ops.object.modifier_apply(modifier=m.name)


def uv_unwrap(ob, angle=66.0, margin=0.003):
    """Smart UV: deja una capa válida para GLB y para un futuro bake."""
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin)
    bpy.ops.object.mode_set(mode="OBJECT")


def stats(ob):
    me = ob.data
    me.calc_loop_triangles()
    return {"name": ob.name, "verts": len(me.vertices), "faces": len(me.polygons),
            "tris": len(me.loop_triangles),
            "dimensions": [round(d, 4) for d in ob.dimensions]}


# --------------------------------------------------------------------------- #
# deformación local (cuencas, pómulos, pliegues)
# --------------------------------------------------------------------------- #
def dent(ob, center, radius, depth, direction=(0, 1, 0), mirror_x_axis=False,
         power=2.0):
    """Hunde una zona de la malla con caída gaussiana.

    Sirve para las cuencas de los ojos: la esfera del ojo se apoya en el hueco y
    el párpado se funde con la cara. `depth` positivo empuja en `direction`.
    """
    c = Vector(center)
    d = Vector(direction).normalized()
    me = ob.data
    for v in me.vertices:
        p = v.co
        if mirror_x_axis:
            p = Vector((abs(p.x), p.y, p.z))
        r = (p - c).length
        m = math.exp(-((r / radius) ** power))
        if m > 0.004:
            v.co = v.co + d * (depth * m)
    me.update()


def bulge(ob, center, radius, amount, direction=(0, -1, 0), power=2.0):
    """Lo contrario de `dent`: levanta una zona (pómulo, ceja, mentón)."""
    return dent(ob, center, radius, -amount, direction, power=power)
