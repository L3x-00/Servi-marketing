"""Vestuario de Mateo: prendas con volumen propio.

Por que no se copia la superficie del cuerpo
--------------------------------------------
El primer intento extraia la malla del personaje, la desplazaba por la normal y
la recortaba. El resultado se ve como un cuerpo pintado de gris: la ropa no
tiene silueta propia, los bordes quedan en escalera porque se borran caras por
centroide, y los puños parecen calcomanias. Una camiseta no es la piel mas
3 mm: cuelga del hombro, hace pliegues y tiene un bajo que se separa del cuerpo.

Aqui cada prenda es un volumen construido con anillos propios:

- `loft()` apila anillos horizontales para torso y piernas;
- `tube()` barre anillos por un camino para mangas y botas;
- Solidify da grosor de tela, y por eso los bordes (bajo, cuello, puño) se leen
  como tela y no como un corte.

Los pesos no se copian del cuerpo por indice: los vertices de la prenda no
tienen correspondencia. Se toman los 4 vertices de piel mas cercanos (KDTree) y
se mezclan por distancia inversa. Asi la tela se deforma con el musculo.

El logo no se reconstruye. La placa del pecho queda limpia.
"""
import argparse
import math
import os
import sys

import bmesh
import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
for p in (HERE, SCRIPTS):
    if p not in sys.path:
        sys.path.insert(0, p)

from servi import materials as M  # noqa: E402
from servi import meshkit as mk  # noqa: E402

BODY = "GEO-Mateo"
ARM = "MATEO_Rig"
TAU = math.pi * 2

# --- paleta de trabajo: telas y cueros, no el logo -------------------------
GRAPHITE = "#33302C"
GRAPHITE_DK = "#232120"
CANVAS = "#4C443A"
CANVAS_DK = "#3B352D"
LEATHER = "#5E4532"
LEATHER_DK = "#3A2C22"
RUBBER = "#171615"
STEEL = "#B4B9BC"
ORANGE = "#FB6103"
CREAM = "#FAF7F2"


# --------------------------------------------------------------------------- #
# materiales
# --------------------------------------------------------------------------- #
def materials():
    lib = {}
    lib["shirt"] = M.pbr("MAT-Mateo_shirt", GRAPHITE, rough=0.88, sheen=0.04,
                         bump="weave", bump_strength=0.32, bump_scale=430.0)
    lib["shirt_dk"] = M.pbr("MAT-Mateo_shirt_dark", GRAPHITE_DK, rough=0.9,
                            sheen=0.04, bump="weave", bump_strength=0.26,
                            bump_scale=430.0)
    lib["trim"] = M.pbr("MAT-Mateo_trim", ORANGE, rough=0.74,
                        bump="weave", bump_strength=0.14, bump_scale=520.0)
    lib["pants"] = M.pbr("MAT-Mateo_pants", CANVAS, rough=0.92, sheen=0.04,
                         bump="weave", bump_strength=0.4, bump_scale=300.0)
    lib["pants_dk"] = M.pbr("MAT-Mateo_pants_dark", CANVAS_DK, rough=0.92,
                            bump="weave", bump_strength=0.34, bump_scale=300.0)
    lib["leather"] = M.pbr("MAT-Mateo_leather", LEATHER, rough=0.56, spec=0.44,
                           bump="grain", bump_strength=0.34, bump_scale=160.0)
    lib["leather_dk"] = M.pbr("MAT-Mateo_leather_dark", LEATHER_DK, rough=0.6,
                              spec=0.38, bump="grain", bump_strength=0.36,
                              bump_scale=180.0)
    lib["rubber"] = M.pbr("MAT-Mateo_rubber", RUBBER, rough=0.84, spec=0.24,
                          bump="noise", bump_strength=0.3, bump_scale=110.0)
    lib["steel"] = M.pbr("MAT-Mateo_steel", STEEL, rough=0.28, metal=1.0,
                         bump="noise", bump_strength=0.06, bump_scale=320.0)
    lib["plate"] = M.pbr("MAT-Mateo_plate", CREAM, rough=0.8,
                         bump="weave", bump_strength=0.12, bump_scale=520.0)
    return lib


# --------------------------------------------------------------------------- #
# construccion
# --------------------------------------------------------------------------- #
def shell(ob, thickness):
    """Grosor de tela. Sin esto los bordes abiertos se ven como papel."""
    m = ob.modifiers.new("Solidify", "SOLIDIFY")
    m.thickness = thickness
    m.offset = 0.0
    m.use_rim = True
    m.use_rim_only = False
    return ob


def loft(name, rings, mat, n=48, e=2.3, thickness=0.005, sub=0,
         cap_start="ngon", cap_end="none"):
    """Apila anillos (z, cy, rx, ry) y devuelve la prenda.

    Ojo con el orden: `rings_along` coloca el PRIMER radio sobre la normal del
    marco, que en un camino vertical es +Y. Es decir, el primer radio es el
    fondo (Y) y el segundo el ancho (X). Aqui se escribe siempre (ancho, fondo)
    y se invierte al pasarlo, para no repetir el error en cada prenda.
    """
    path = [(0.0, cy, z) for z, cy, _rx, _ry in rings]
    radii = [(ry, rx) for _z, _cy, rx, ry in rings]
    ob = mk.sweep(name, path, radii, n=n, e=e, cap_start=cap_start,
                  cap_end=cap_end, material=mat)
    for poly in ob.data.polygons:
        poly.use_smooth = True
    # Subdiv antes que Solidify: primero se suaviza la tela, luego se le da
    # grosor, y el borde del bajo queda redondeado en vez de afilado.
    if sub:
        mk.subsurf(ob, sub)
    if thickness:
        shell(ob, thickness)
    return ob


def tube(name, pts, radii, mat, n=32, e=2.0, thickness=0.005, sub=0,
         cap_start="ngon", cap_end="none"):
    # misma convencion que `loft`: (ancho, fondo) -> (fondo, ancho)
    radii = [(r[1], r[0]) if isinstance(r, (tuple, list)) else r for r in radii]
    ob = mk.sweep(name, pts, radii, n=n, e=e, cap_start=cap_start,
                  cap_end=cap_end, material=mat)
    for poly in ob.data.polygons:
        poly.use_smooth = True
    if sub:
        mk.subsurf(ob, sub)
    if thickness:
        shell(ob, thickness)
    return ob


def folds(ob, amount=0.006, count=7, z0=0.0, z1=2.0, seed=0.0):
    """Arruga vertical suave: desplaza en radial respecto del eje del cuerpo."""
    for v in ob.data.vertices:
        z = v.co.z
        if not (z0 <= z <= z1):
            continue
        t = (z - z0) / max(1e-6, z1 - z0)
        k = count * (0.55 + 0.45 * math.sin(t * 3.1 + seed))
        a = math.atan2(v.co.y, v.co.x)
        d = amount * math.sin(k * a + 5.2 * t + seed) * min(1.0, t * 2.2)
        r = math.hypot(v.co.x, v.co.y)
        if r < 1e-6:
            continue
        v.co.x += d * v.co.x / r
        v.co.y += d * v.co.y / r
    ob.data.update()
    return ob


# --------------------------------------------------------------------------- #
# perfil del cuerpo: los anillos salen de la malla, no de numeros a mano
# --------------------------------------------------------------------------- #
def _seg_dist(p, a, b):
    ab = b - a
    t = (p - a).dot(ab) / max(1e-9, ab.dot(ab))
    t = max(0.0, min(1.0, t))
    return (p - (a + ab * t)).length


class Body:
    """Cortes horizontales de la malla aprobada, sin brazos.

    Escribir los radios a mano fallo dos veces: primero rotados 90 grados y
    luego demasiado ajustados en la espalda. La malla ya sabe su forma; aqui
    se mide y se le suma la holgura de la tela. Asi la misma ropa se puede
    volver a generar sobre otro personaje sin recalcular nada.
    """

    def __init__(self, body, arm, arm_margin=0.110):
        self.V = [v.co.copy() for v in body.data.vertices]
        segs = []
        for side in ("L", "R"):
            for n in (f"upperarm.{side}", f"forearm.{side}", f"hand.{side}"):
                b = arm.data.bones.get(n)
                if b:
                    segs.append((b.head_local.copy(), b.tail_local.copy()))
        self.near_arm = [any(_seg_dist(p, a, b) < arm_margin for a, b in segs)
                         for p in self.V]

    @staticmethod
    def _extent(pts, xmin=None, xmax=None):
        if xmin is not None:
            pts = [p for p in pts if p.x >= xmin]
        if xmax is not None:
            pts = [p for p in pts if p.x <= xmax]
        if len(pts) < 6:
            return None
        cx = (min(p.x for p in pts) + max(p.x for p in pts)) / 2
        cy = (min(p.y for p in pts) + max(p.y for p in pts)) / 2
        rx = (max(p.x for p in pts) - min(p.x for p in pts)) / 2
        ry = (max(p.y for p in pts) - min(p.y for p in pts)) / 2
        return cx, cy, rx, ry

    def torso(self, z, half=0.012):
        band = [p for p, near in zip(self.V, self.near_arm)
                if not near and abs(p.z - z) <= half and abs(p.x) < 0.32]
        return self._extent(band)

    def raw(self, z, half=0.012):
        """Corte sin descartar brazos: sirve para ver cuanto contaminan."""
        band = [p for p in self.V
                if abs(p.z - z) <= half and abs(p.x) < 0.32]
        return self._extent(band)

    def leg(self, z, side, half=0.012):
        s = 1.0 if side == "L" else -1.0
        band = [p for p, near in zip(self.V, self.near_arm)
                if not near and abs(p.z - z) <= half
                and abs(p.x) < 0.32 and p.x * s > 0.012]
        return self._extent(band)


def push_out(ob, bvh, margin=0.006, deepest=-0.035, smooth=2):
    """Saca de la piel los vertices que quedaron dentro.

    Es la garantia final: por mas que un anillo quede corto en un pliegue, la
    tela nunca se hunde en el cuerpo. Solo mueve lo que molesta.

    Empujar vertice por vertice dejaba bordes ondulados, porque el punto mas
    cercano de la piel salta de un musculo a otro entre vertices vecinos. Por
    eso el parche movido se suaviza despues: la tela se corrige como tela,
    no como una nube de puntos.
    """
    idx = []
    worst = 0.0
    for i, v in enumerate(ob.data.vertices):
        loc, nrm, _j, _d = bvh.find_nearest(v.co)
        if loc is None:
            continue
        gap = (v.co - loc).dot(nrm)
        if gap < deepest:
            continue
        if gap < margin:
            worst = max(worst, margin - gap)
            v.co = loc + nrm.normalized() * margin
            idx.append(i)

    if idx and smooth:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.verts.ensure_lookup_table()
        sel = [bm.verts[i] for i in idx]
        for _ in range(smooth):
            bmesh.ops.smooth_vert(bm, verts=sel, factor=0.45,
                                  use_axis_x=True, use_axis_y=True,
                                  use_axis_z=True)
        bm.to_mesh(ob.data)
        bm.free()
        # el suavizado puede devolver algun vertice dentro: segundo toque, sin
        # suavizar, para no volver a ondular
        for v in ob.data.vertices:
            loc, nrm, _j, _d = bvh.find_nearest(v.co)
            if loc is None:
                continue
            if (v.co - loc).dot(nrm) < 0.002:
                v.co = loc + nrm.normalized() * 0.003

    ob.data.update()
    return len(idx), worst


def body_bvh(body):
    dg = bpy.context.evaluated_depsgraph_get()
    return BVHTree.FromObject(body, dg)


def foot_box(prof, side):
    """Caja y giro del pie medido: la bota se adapta, no se adivina."""
    s = 1.0 if side == "L" else -1.0
    pts = [p for p in prof.V if p.z < 0.105 and p.x * s > 0.02]
    if len(pts) < 20:
        return None
    x0 = min(p.x for p in pts)
    x1 = max(p.x for p in pts)
    y0 = min(p.y for p in pts)
    y1 = max(p.y for p in pts)
    toe = min(pts, key=lambda p: p.y)
    heel = max(pts, key=lambda p: p.y)
    ang = math.atan2(toe.x - heel.x, heel.y - toe.y)
    return ((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, ang)


def rings_from(profile, zs, ex, ey, z0=None, z1=None):
    """Convierte cortes medidos en anillos (z, cy, rx, ry) con holgura."""
    out = []
    for z in zs:
        e = profile(z)
        if e is None:
            continue
        _cx, cy, rx, ry = e
        out.append((z, cy, rx + ex, ry + ey))
    return out


# --------------------------------------------------------------------------- #
# piel: pesos por proximidad
# --------------------------------------------------------------------------- #
def skin(body, obj, arm, k=4):
    """Pesa la prenda mezclando los vertices de piel mas cercanos."""
    verts = body.data.vertices
    tree = KDTree(len(verts))
    for i, v in enumerate(verts):
        tree.insert(v.co, i)
    tree.balance()

    bones = {b.name for b in arm.data.bones}
    idx_to_name = {vg.index: vg.name for vg in body.vertex_groups}
    groups = {}

    for vi, v in enumerate(obj.data.vertices):
        found = tree.find_n(v.co, k)
        acc = {}
        for co, bi, dist in found:
            w = 1.0 / max(1e-4, dist)
            for g in verts[bi].groups:
                name = idx_to_name.get(g.group)
                if not name or name not in bones or g.weight <= 0.002:
                    continue
                acc[name] = acc.get(name, 0.0) + g.weight * w
        if not acc:
            continue
        top = sorted(acc.items(), key=lambda kv: -kv[1])[:4]
        total = sum(w for _n, w in top) or 1.0
        for name, w in top:
            vg = groups.get(name)
            if vg is None:
                vg = obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name)
                groups[name] = vg
            vg.add([vi], w / total, "REPLACE")

    m = obj.modifiers.new("Armature", "ARMATURE")
    m.object = arm
    obj.parent = arm
    return len(groups)


def follow_arm(obj, arm, bone, floor=0.62):
    """La manga sigue al humero.

    Con los pesos heredados de la piel, el borde de la manga se quedaba con la
    clavicula: al subir el brazo, el brazo salia por debajo de la manga y se
    veia la piel entre la manga y la camiseta. La manga es una pieza cerrada
    alrededor del brazo, asi que su peso tiene que ser del humero; solo el
    primer anillo conserva algo de clavicula para no despegarse del hombro.
    """
    b = arm.data.bones[bone]
    head = b.head_local
    axis = (b.tail_local - head).normalized()
    by_name = {vg.name: vg for vg in obj.vertex_groups}
    by_index = {vg.index: vg for vg in obj.vertex_groups}
    up = by_name.get(bone) or obj.vertex_groups.new(name=bone)
    clav = by_name.get(bone.replace("upperarm", "clavicle")) or obj.vertex_groups.new(
        name=bone.replace("upperarm", "clavicle"))

    def smooth(t):
        t = max(0.0, min(1.0, t))
        return t * t * (3 - 2 * t)

    for vi, v in enumerate(obj.data.vertices):
        p = obj.matrix_world @ v.co
        d = (p - head).dot(axis)
        w = floor + (1.0 - floor) * smooth((d + 0.04) / 0.06)
        for vg in obj.vertex_groups:
            vg.remove([vi])
        up.add([vi], w, "REPLACE")
        clav.add([vi], 1.0 - w, "REPLACE")


def limit_arm(obj, z0, z1, x0, x1, floor=0.55, bones=("upperarm.L", "upperarm.R"), keep="chest"):
    """Rebaja la influencia del brazo sobre el torso.

    La piel pesa el costado con el humero porque en reposo el brazo cuelga
    pegado al cuerpo. En la camiseta eso se ve como una aleta al levantar el
    brazo, pero quitar el peso del todo abre la sisa y deja ver la piel. El
    peso del brazo se multiplica por una mascara que baja hasta `floor` en el
    costado y vale 1 en el hombro; lo que se quita se devuelve al pecho.
    """
    by_name = {vg.name: vg for vg in obj.vertex_groups}
    by_index = {vg.index: vg for vg in obj.vertex_groups}
    arm_idx = {by_name[b].index for b in bones if b in by_name}
    if not arm_idx:
        return
    chest = by_name.get(keep) or obj.vertex_groups.new(name=keep)

    def smooth(t):
        t = max(0.0, min(1.0, t))
        return t * t * (3 - 2 * t)

    for vi, v in enumerate(obj.data.vertices):
        p = obj.matrix_world @ v.co
        sz = smooth((p.z - z0) / (z1 - z0))
        sx = smooth((abs(p.x) - x0) / (x1 - x0))
        m = sx * (floor + (1.0 - floor) * sz)
        if m >= 0.999:
            continue
        current = [(g.group, g.weight) for g in v.groups]
        moved = 0.0
        for gi, w in current:
            if gi not in arm_idx:
                continue
            by_index[gi].add([vi], w * m, "REPLACE")
            moved += w * (1.0 - m)
        if moved > 0.001:
            base = next((w for gi, w in current if gi == chest.index), 0.0)
            chest.add([vi], base + moved, "REPLACE")


def bind(ob, arm, bone):
    """Prop rigido: un solo hueso, peso 1."""
    if isinstance(ob, str):
        ob = bpy.data.objects[ob]
    for vg in list(ob.vertex_groups):
        ob.vertex_groups.remove(vg)
    vg = ob.vertex_groups.new(name=bone)
    vg.add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
    m = ob.modifiers.new("Armature", "ARMATURE")
    m.object = arm
    ob.parent = arm
    return ob


# --------------------------------------------------------------------------- #
# piezas
# --------------------------------------------------------------------------- #
def drape(target, name, origin, size, offset, mat, u=(1, 0, 0), v=(0, 0, 1),
          back=(0, 1, 0), res=(10, 12), thickness=0.004, round_corners=0.2):
    """Panel proyectado sobre una superficie: bolsillos que siguen el volumen."""
    dg = bpy.context.evaluated_depsgraph_get()
    bvh = BVHTree.FromObject(target, dg)
    u = Vector(u).normalized()
    v = Vector(v).normalized()
    back = Vector(back).normalized()
    o = Vector(origin)
    rows = []
    for j in range(res[1] + 1):
        ty = j / res[1] - 0.5
        row = []
        for i in range(res[0] + 1):
            tx = i / res[0] - 0.5
            cx = abs(tx) * 2 - (1 - round_corners)
            cy = abs(ty) * 2 - (1 - round_corners)
            if cx > 0 and cy > 0 and (cx * cx + cy * cy) > round_corners ** 2:
                m = round_corners ** 2 / (cx * cx + cy * cy) ** 0.5
                tx *= m
                ty *= m
            p = o + u * (tx * size[0]) + v * (ty * size[1])
            hit, nrm, _idx, _d = bvh.ray_cast(p - back * 0.60, back)
            if hit is None:
                hit, nrm = p, -back
            row.append(hit + nrm.normalized() * offset)
        rows.append(row)
    bm = bmesh.new()
    grid = [[bm.verts.new(p) for p in row] for row in rows]
    for j in range(res[1]):
        for i in range(res[0]):
            bm.faces.new((grid[j][i], grid[j][i + 1],
                          grid[j + 1][i + 1], grid[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    if thickness:
        shell(ob, thickness)
    return ob


def pipe_wrench(name, mat_steel, mat_grip):
    """Llave Stillson: mango, cabeza, mordaza y tuerca."""
    parts = [
        mk.rounded_box(f"{name}_mango", (0, 0, -0.10), (0.026, 0.020, 0.32),
                       radius=0.008, segments=3, material=mat_grip),
        mk.rounded_box(f"{name}_cabeza", (0, 0.004, 0.080), (0.034, 0.026, 0.072),
                       radius=0.007, segments=3, material=mat_steel),
        mk.rounded_box(f"{name}_mordaza", (0, 0.028, 0.128), (0.030, 0.014, 0.048),
                       radius=0.005, segments=3,
                       rot=Matrix.Rotation(math.radians(-14), 3, "X"),
                       material=mat_steel),
        mk.torus(f"{name}_tuerca", (0, 0.006, 0.052), major=0.020, minor=0.007,
                 seg_major=20, seg_minor=8, axis="Z", material=mat_steel),
    ]
    return mk.join(parts, name)


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def parse():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    ap.add_argument("--measure", action="store_true")
    return ap.parse_args(argv)


def main():
    a = parse()
    body = bpy.data.objects[BODY]
    arm = bpy.data.objects[ARM]
    lib = materials()

    garments = []
    props = []

    prof = Body(body, arm)

    # modo medicion: imprime los cortes para disenar la ropa con numeros
    # reales en vez de a ojo
    if a.measure:
        for z in (0.76, 0.79, 0.82, 0.845, 0.86, 0.88, 0.90, 0.93,
                  0.96, 0.98, 1.00, 1.02, 1.04, 1.08, 1.12, 1.16,
                  1.20, 1.24, 1.28, 1.32, 1.36):
            print("@@T@@", z, prof.torso(z))
            print("@@L@@", z, prof.leg(z, "L"))
        for z in (0.96, 0.98, 1.00, 1.02):
            print("@@RAW@@", z, prof.raw(z), prof.torso(z))
        for b in arm.data.bones:
            if any(k in b.name for k in ("arm", "hand", "shoulder")):
                print("@@BONE@@", b.name,
                      tuple(round(v, 3) for v in b.head_local),
                      tuple(round(v, 3) for v in b.tail_local))
        band = [(p, n) for p, n in zip(prof.V, prof.near_arm)
                if abs(p.z - 1.03) <= 0.012 and abs(p.x) > 0.20 and not n]
        for p, n in band[:6]:
            print("@@PX@@", tuple(round(v, 3) for v in p), n)
        for side in ("L", "R"):
            b = arm.data.bones[f"upperarm.{side}"]
            print("@@ARM@@", side, tuple(round(v, 4) for v in b.head_local),
                  tuple(round(v, 4) for v in b.tail_local),
                  round((b.tail_local - b.head_local).length, 4))
        # radio real del brazo por estacion a lo largo del hueso: la manga
        # tiene que ser eso mas holgura, no un numero inventado. Se filtran
        # los vertices por grupo de pesos para no medir el torso, que esta a
        # 12 cm del hueso y engaña al percentil.
        b = arm.data.bones["upperarm.L"]
        gi = body.vertex_groups["upperarm.L"].index
        armv = set()
        for v in body.data.vertices:
            for g in v.groups:
                if g.group == gi and g.weight > 0.6:
                    armv.add(v.index)
        a0, d = b.head_local.copy(), (b.tail_local - b.head_local)
        ln = d.length
        d = d / ln
        print("@@ARMV@@", len(armv))
        for i in range(0, 15):
            s = i * 0.02
            c = a0 + d * s
            band = [prof.V[k] for k in armv
                    if abs((prof.V[k] - c).dot(d)) <= 0.012]
            if len(band) < 8:
                print("@@RAD@@", round(s, 3), None)
                continue
            perp = sorted((p - c - d * (p - c).dot(d)).length for p in band)
            near = [x for x in perp if x < 0.092]
            print("@@RAD@@", round(s, 3), len(band),
                  round(near[-1] if near else -1, 4),
                  round(perp[len(perp) // 2], 4))
        return

    # ---- camiseta ---------------------------------------------------------
    # El torso se da a mano porque los brazos se cruzan con el pecho en X: un
    # corte horizontal no los separa (el margen al hueso del brazo incluye
    # medio torso). Los valores salen de los cortes medidos mas 13-15 mm de
    # holgura, y comprobados contra la espalda y el pecho.
    shirt = loft("GEO-Mateo_shirt", [
        (0.985, 0.003, 0.158, 0.107),
        (1.030, 0.000, 0.156, 0.106),
        (1.080, 0.000, 0.166, 0.123),
        (1.130, 0.001, 0.178, 0.134),
        (1.170, 0.001, 0.186, 0.142),
        (1.210, 0.006, 0.190, 0.146),
        (1.250, 0.011, 0.192, 0.149),
        (1.290, 0.018, 0.193, 0.145),
        (1.330, 0.026, 0.198, 0.138),
        (1.362, 0.036, 0.200, 0.124),
        (1.385, 0.034, 0.196, 0.112),
        (1.400, 0.032, 0.184, 0.104),
        (1.415, 0.029, 0.170, 0.094),
        (1.430, 0.025, 0.132, 0.082),
        (1.443, 0.021, 0.104, 0.073),
        (1.450, 0.019, 0.092, 0.070),
    ], lib["shirt"], n=56, e=2.60, thickness=0.005, sub=1,
        cap_start="none", cap_end="none")
    # Los pliegues empiezan por encima del cinturon: antes arrancaban en 0.995
    # y el pliegue sacaba la camiseta 5 mm por delante de la correa.
    folds(shirt, amount=0.005, count=8, z0=1.035, z1=1.16, seed=0.4)
    garments.append(shirt)

    # cuello de punto: banda baja que tapa el borde del escote
    collar = loft("GEO-Mateo_collar", [
        (1.436, 0.023, 0.096, 0.077),
        (1.448, 0.020, 0.093, 0.075),
        (1.458, 0.018, 0.090, 0.073),
    ], lib["shirt_dk"], n=40, e=2.05, thickness=0.005,
        cap_start="none", cap_end="none")
    garments.append(collar)

    # Manga corta (sisa). El eje sigue el hueso del brazo y los anillos van
    # a lo largo de el; el primero queda 35 mm POR DENTRO del hombro, con el
    # mismo radio que el resto. Asi la manga es un cilindro que nace dentro
    # del torso: no hay cono, no hay arco sobre el hombro y no se ve piel
    # debajo. El deltoide medido (63 mm) es mas ancho que el torso de la
    # camiseta (190 mm de medio ancho), por eso la manga tiene que ser la capa
    # de fuera en el hombro.
    ARM0 = Vector((0.155, 0.0, 1.372))
    ARMD = (Vector((0.300, 0.006, 1.118)) - ARM0).normalized()
    def arm_pt(s):
        p = ARM0 + ARMD * s
        return p

    for tag, sx in (("L", 1), ("R", -1)):
        pts, radii = [], []
        # El primer anillo nace dentro del hombro con radio chico: si se
        # engorda, al subir el brazo (secarse la frente) el canto de la manga
        # asoma sobre el hombro como una cuchilla.
        for s, r in ((-0.018, 0.020), (0.008, 0.046), (0.045, 0.058),
                     (0.090, 0.057), (0.135, 0.052), (0.162, 0.049)):
            p = arm_pt(s)
            pts.append((sx * p.x, p.y, p.z))
            radii.append((r, r + 0.001))
        sleeve = tube(f"GEO-Mateo_sleeve.{tag}", pts, radii,
                      lib["shirt"], n=30, e=2.02, thickness=0.005, sub=1,
                      cap_start="ngon", cap_end="none")
        garments.append(sleeve)

        # Vivo del puño: apenas 2-3 mm por fuera de la manga. Con 7 mm de
        # resalte y 4 mm de grosor se leia como un aro flotante sobre el
        # brazo en el plano medio.
        cuff = tube(f"GEO-Mateo_cuff.{tag}", [
            tuple([sx * arm_pt(0.149).x, arm_pt(0.149).y, arm_pt(0.149).z]),
            tuple([sx * arm_pt(0.170).x, arm_pt(0.170).y, arm_pt(0.170).z]),
        ], [(0.0512, 0.0522), (0.0500, 0.0510)],
            lib["shirt_dk"], n=28, e=2.02, thickness=0.003,
            cap_start="none", cap_end="none")
        garments.append(cuff)

    # ---- pantalon ---------------------------------------------------------
    # Ojo: por encima de la entrepierna el corte horizontal de la malla es la
    # pelvis entera, no un muslo. Por eso la cadera y la pernera median lo
    # mismo y sus bordes se peleaban. Ahora la cadera baja cerrandose como una
    # columna entre las piernas y las perneras nacen dentro de ella.
    zs = [1.025, 0.995, 0.960, 0.925, 0.890, 0.860, 0.835]
    rings = rings_from(prof.torso, zs, 0.014, 0.010)
    # La cadera termina 6 mm por dentro de la pernera: desde ahi la silueta la
    # llevan las piernas y el borde de la cadera queda tapado. Los tres ultimos
    # anillos bajan cerrandose en gota entre las piernas: eso es el tiro. Su
    # cara de delante va 2-7 mm por detras de la cara de delante de las
    # perneras, asi que no asoma, y tapa la cuna de piel que quedaba entre los
    # dos tubos por encima del punto en que se tocan.
    rings += [(0.812, 0.020, 0.186, 0.126),
              (0.800, 0.016, 0.194, 0.128),
              (0.792, 0.016, 0.140, 0.122),
              (0.778, 0.010, 0.100, 0.114),
              (0.748, 0.004, 0.034, 0.092)]
    hips = loft("GEO-Mateo_pants_hips", rings,
                lib["pants"], n=52, e=2.12, thickness=0.005, sub=1,
                cap_start="ngon", cap_end="ngon")
    garments.append(hips)

    # perneras: los tres primeros anillos van encogidos dentro de la cadera;
    # a 0.812 el tubo es el muslo de verdad y ya tapa el borde de arriba
    ZLEG = [(0.890, 0.55), (0.860, 0.72), (0.835, 0.90), (0.812, 1.0),
            (0.780, 1.0), (0.720, 1.0), (0.660, 1.0), (0.600, 1.0),
            (0.540, 1.0), (0.480, 1.0), (0.420, 1.0), (0.360, 1.0),
            (0.300, 1.0), (0.278, 1.0)]
    for tag, sx in (("L", 1), ("R", -1)):
        pts, radii = [], []
        for z, shr in ZLEG:
            e = prof.leg(z, tag)
            if e is None:
                continue
            cx, cy, rx, ry = e
            # mas holgura bajo la rodilla: un pantalon de trabajo no se ciñe
            # a la pantorrilla como un legging
            ease = 0.020 if z < 0.46 else 0.014
            acx = abs(cx)
            rxi = rx * shr + ease
            ryi = ry * shr + ease
            # Entrepierna: si el borde interior no llega al centro, la pernera
            # se alarga hacia dentro por el mismo lado en que se corre el eje.
            # Asi las dos se tocan y la silueta de fuera no cambia.
            if 0.700 <= z <= 0.820:
                # Las dos perneras se CRUZAN en el centro (34 mm por lado) para
                # que no quede rendija entre los muslos: al tocarse solo en el
                # punto mas ancho, la pared interior se abre delante y detras y
                # se veia la piel por una grieta triangular.
                gap = acx - rxi
                d = (gap + 0.034) / 2.0
                if d > 0.0:
                    acx -= d
                    rxi += d
            pts.append((sx * acx, cy, z))
            radii.append((rxi, ryi))
        leg = tube(f"GEO-Mateo_pants_leg.{tag}", pts, radii,
                   lib["pants"], n=34, e=2.05, thickness=0.005, sub=1,
                   cap_start="ngon", cap_end="none")
        garments.append(leg)

    # ---- botas ------------------------------------------------------------
    # Canon medido hasta el tobillo y horma que sube a su encuentro: antes el
    # canon flotaba tres centimetros sobre el zapato y se leia como calcetin.
    ZSHAFT = [0.310, 0.240, 0.170, 0.120]
    for tag, sx in (("L", 1), ("R", -1)):
        fit = foot_box(prof, tag)
        if fit is None:
            continue
        cx, cy, w, ln, ang = fit

        pts, radii = [], []
        for z in ZSHAFT:
            e = prof.leg(z, tag)
            if e is None:
                continue
            ex, ey, rx, ry = e
            pts.append((sx * abs(ex), ey, z))
            radii.append((rx + 0.014, ry + 0.014))
        if not pts:
            continue
        ax, ay = pts[-1][0], pts[-1][1]
        for z, t, r in ((0.106, 0.20, 0.062), (0.090, 0.34, 0.058)):
            pts.append((ax + (cx - ax) * t, ay + (cy - ay) * t, z))
            radii.append((r, r + 0.006))
        shaft = tube(f"GEO-Mateo_boot.{tag}", pts, radii, lib["leather_dk"],
                     n=28, e=2.05, thickness=0.006, sub=1,
                     cap_start="ngon", cap_end="none")
        garments.append(shaft)

        # horma: el pie medido mas 6 mm por lado y 74 mm de alto. Antes media
        # casi 10 cm y se leia como un zueco. La planta se apoya en la suela.
        ZC = 0.058
        shoe = mk.rounded_box(
            f"GEO-Mateo_shoe.{tag}", (cx, cy, ZC),
            (w + 0.012, ln + 0.018, 0.074), radius=0.020, segments=3,
            rot=Matrix.Rotation(ang, 3, "Z"), material=lib["leather_dk"])
        # Puntera: se afina y baja hacia delante, comprimiendo hacia el centro
        # de la caja (no hacia el suelo, que dejaba una cuna).
        c = Vector((cx, cy, 0.0))
        rot = Matrix.Rotation(ang, 3, "Z")
        inv = rot.inverted()
        for v in shoe.data.vertices:
            p = inv @ (v.co - c)
            f = max(0.0, min(1.0, (-p.y - 0.010) / (0.5 * ln)))
            if f > 0.0:
                p.x *= 1.0 - 0.30 * f
                # La puntera baja hacia la planta, no hacia el centro de la
                # caja: comprimir alrededor de ZC dejaba el pico del pie
                # flotando 2 cm sobre la suela y se leia como un zueco.
                p.z = 0.022 + (p.z - 0.022) * (1.0 - 0.44 * f)
            # talon: el contrafuerte sube por detras en vez de cortarse plano
            b = max(0.0, min(1.0, (p.y - 0.010) / (0.5 * ln)))
            if b > 0.0:
                p.z += 0.012 * b
            if p.z < 0.022:
                p.z = 0.022
            v.co = c + rot @ p
        garments.append(shoe)

        sole = mk.rounded_box(
            f"GEO-Mateo_sole.{tag}", (cx, cy, 0.012),
            (w + 0.016, ln + 0.010, 0.024), radius=0.008, segments=3,
            rot=Matrix.Rotation(ang, 3, "Z"), material=lib["rubber"])
        props.append(sole)

    # ---- cinturon ---------------------------------------------------------
    # Va 7 mm por fuera del pantalon medido: si se copia el anillo del cuerpo
    # queda hundido en la tela.
    belt_rings = rings_from(prof.torso, [0.966, 1.000, 1.030], 0.021, 0.017)
    print("@@BELT@@", belt_rings)
    belt = loft("GEO-Mateo_belt", belt_rings,
                lib["leather"], n=52, e=2.12, thickness=0.006,
                cap_start="none", cap_end="none")
    garments.append(belt)

    buckle = mk.rounded_box("GEO-Mateo_buckle", (0, -0.124, 0.998),
                            (0.056, 0.012, 0.044), radius=0.004, segments=3,
                            material=lib["steel"])
    props.append(buckle)

    for tag, sx in (("L", 1), ("R", -1)):
        # Pasador naranja: unico acento de marca sobre la prenda, y va
        # atado al hueso de la cadera (no se deforma).
        keeper = mk.rounded_box(f"GEO-Mateo_keeper.{tag}",
                                (sx * 0.046, -0.120, 0.998),
                                (0.012, 0.010, 0.034), radius=0.002,
                                segments=2, material=lib["trim"])
        props.append(keeper)

    # ---- portaherramientas ------------------------------------------------
    for tag, sx in (("L", 1), ("R", -1)):
        pouch = mk.rounded_box(f"GEO-Mateo_pouch.{tag}",
                               (sx * 0.178, 0.030, 0.900),
                               (0.056, 0.076, 0.120), radius=0.012,
                               segments=3, material=lib["leather"])
        flap = mk.rounded_box(f"GEO-Mateo_pouch_flap.{tag}",
                              (sx * 0.178, 0.030, 0.955),
                              (0.062, 0.082, 0.022), radius=0.008,
                              segments=3, material=lib["leather_dk"])
        props.append(pouch)
        props.append(flap)

    # llave Stillson colgada del cinturon, detras de la bolsa izquierda
    wrench = pipe_wrench("GEO-Mateo_wrench", lib["steel"], lib["leather_dk"])
    for v in wrench.data.vertices:
        v.co *= 0.72
    wrench.location = (0.185, 0.072, 0.955)
    wrench.rotation_euler = (math.radians(-4), math.radians(8), 0)
    props.append(wrench)

    # ---- bolsillos --------------------------------------------------------
    # Sin bolsillo de pecho. En el encuadre del piloto (plano medio y corto)
    # el panel proyectado se leia como una placa pegada sobre la camiseta y
    # su filo naranja como una tira suelta: se retiro en la revision del
    # 2026-12-03. El acento de marca queda en los pasadores del cinturon.
    for tag, sx in (("L", 1), ("R", -1)):
        pocket = drape(bpy.data.objects[f"GEO-Mateo_pants_leg.{tag}"],
                       f"GEO-Mateo_pocket_thigh.{tag}",
                       (sx * 0.110, -0.070, 0.665), (0.086, 0.120), 0.0015,
                       lib["pants_dk"], u=(1, 0, 0), v=(0, 0, 1),
                       back=(0, 1, 0), res=(9, 11), thickness=0.003)
        props.append(pocket)

    # ---- piel -------------------------------------------------------------
    # Garantia final: ninguna prenda puede quedar dentro de la piel, por mas
    # que un anillo salga corto en un pliegue. Solo se mueve lo que molesta.
    bvh = body_bvh(body)
    fixed = {}
    # El pantalon sale de la malla medida, asi que no se toca: empujarlo por
    # vertice contra la piel era lo que dejaba el borde ondulado en el muslo.
    # La camiseta tampoco: el deltoide ya lo cubre la manga, que nace dentro
    # del hombro con el radio del brazo medido.
    tight = ["GEO-Mateo_boot.L", "GEO-Mateo_boot.R"]
    for name in tight:
        g = bpy.data.objects.get(name)
        if g is None:
            continue
        moved, worst = push_out(g, bvh, 0.006)
        fixed[name] = (len(g.data.vertices), moved, round(worst, 4))
    print("@@PUSH@@", fixed)
    for g in garments + props:
        print("@@BOX@@", g.name, tuple(round(v, 3) for v in g.dimensions))

    report = {}
    for g in garments:
        ngroups = skin(body, g, arm)
        report[g.name] = (len(g.data.vertices), ngroups)
    print("@@GARMENTS@@", report)

    # El costado de la camiseta no sigue al humero: la manga ya cubre el
    # deltoide y el peso heredado del brazo sacaba una aleta en la axila.
    limit_arm(shirt, 1.245, 1.365, 0.100, 0.175, floor=0.55)
    for tag in ("L", "R"):
        follow_arm(bpy.data.objects[f"GEO-Mateo_sleeve.{tag}"], arm, f"upperarm.{tag}")

    bind(buckle, arm, "hips")
    for tag in ("L", "R"):
        bind(f"GEO-Mateo_sole.{tag}", arm, f"foot.{tag}")
        bind(f"GEO-Mateo_pouch.{tag}", arm, "hips")
        bind(f"GEO-Mateo_pouch_flap.{tag}", arm, "hips")
        bind(f"GEO-Mateo_keeper.{tag}", arm, "hips")
        bind(f"GEO-Mateo_pocket_thigh.{tag}", arm, f"thigh.{tag}")
    bind(wrench, arm, "hips")

    print("@@SAVED@@", os.path.abspath(a.out))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.out))


main()
