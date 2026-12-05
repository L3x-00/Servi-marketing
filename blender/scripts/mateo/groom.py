"""Pelo de Mateo como curvas generadas: cabello, barba y cejas.

Los sistemas de particulas de Blender crecen por tiempo, no por longitud, y con
gravedad producen mechones de metros. Aqui cada pelo es una curva POLY de pocos
puntos construida sobre la superficie, con longitud real en metros y direccion
tangente al craneo.

La densidad no es uniforme: se muestrea con el peso de `masks.py`, el mismo que
oscurece el cuero en el shader, asi el borde del corte se desvanece en vez de
cortarse en escalon. Las canas van por mechon (indice de material), no por
manchas de textura.

Uso:
    blender -b mateo_r04_material.blend -P blender/scripts/mateo/groom.py -- \
        --out mateo_r05_hair.blend [--density 1.0]
"""
import argparse
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import sculpt as SC  # noqa: E402

BODY = "GEO-Mateo"
EYES = ("GEO-Mateo_eye.L", "GEO-Mateo_eye.R")


def parse():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--density", type=float, default=1.0)
    p.add_argument("--seed", type=int, default=7)
    return p.parse_args(argv)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def attr_weights(ob, name):
    a = ob.data.attributes.get(name)
    if a is None:
        raise SystemExit(f"falta el atributo {name}: correr materials.py primero")
    return {i: d.value for i, d in enumerate(a.data)}


def sample_tris(ob, weight, count, threshold=0.0):
    """Punto, normal y peso, muestreando por area * peso."""
    me = ob.data
    mw = ob.matrix_world
    me.calc_loop_triangles()
    nrm = [mw.to_3x3() @ v.normal for v in me.vertices]
    cand = []
    total = 0.0
    for tri in me.loop_triangles:
        w = sum(weight.get(i, 0.0) for i in tri.vertices) / 3.0
        if w <= threshold:
            continue
        a, b, c = [mw @ me.vertices[i].co for i in tri.vertices]
        area = ((b - a).cross(c - a)).length * 0.5
        cand.append((total, total + area * w, tri.vertices, a, b, c))
        total += area * w
    out = []
    if total <= 0.0:
        return out
    for _ in range(count):
        r = random.random() * total
        for lo, hi, vs, a, b, c in cand:
            if lo <= r <= hi:
                u = random.random()
                v = random.random()
                if u + v > 1.0:
                    u, v = 1.0 - u, 1.0 - v
                pp = a + (b - a) * u + (c - a) * v
                n = (nrm[vs[0]] + nrm[vs[1]] + nrm[vs[2]]).normalized()
                out.append((pp, n, sum(weight.get(i, 0.0) for i in vs) / 3.0))
                break
    return out


def strand(root, n, length, flow, lift=0.16, steps=4, volume=0.0, hug=None):
    """Pelo que nace en el cuero y recorre la superficie.

    `hug` = (cuerpo, separacion_en_raiz, separacion_en_punta): despues de cada
    paso se busca el punto mas cercano de la malla y se limita la distancia.
    Sin eso el mechon vuela en linea recta y la coronilla se lee como una seta.
    """
    root = root + n * 0.0007
    d = flow - n * flow.dot(n)
    if d.length < 1e-6:
        alt = Vector((0, 1, 0))
        d = alt - n * alt.dot(n)
    if d.length < 1e-6:
        d = Vector((0, 0, 1))
    d.normalize()
    d = (d * (1.0 - lift) + n * lift).normalized()
    pts = [root.copy()]
    p = root.copy()
    step = length / steps
    inv = mw = None
    if hug is not None:
        hug_ob, h0, h1 = hug
        inv = hug_ob.matrix_world.inverted()
        mw = hug_ob.matrix_world
    for k in range(steps):
        t = (k + 1.0) / steps
        d = (d - n * (0.55 * d.dot(n))).normalized()
        p = p + d * step
        if volume:
            p = p + n * (volume * smooth(t / 0.55))
        if hug is not None:
            ok, loc, _nor, _idx = hug_ob.closest_point_on_mesh(inv @ p)
            if ok:
                lp = mw @ loc
                off = p - lp
                dist = off.length
                lim = h0 + (h1 - h0) * t
                if dist > lim:
                    p = lp + off * (lim / dist)
        pts.append(p.copy())
    return pts


def add_curve_object(name, splines, bevel, mats):
    """`splines` es una lista de (puntos, indice de material)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = bevel
    cu.bevel_resolution = 0
    cu.use_fill_caps = False
    cu.resolution_u = 1
    for pts, mi in splines:
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            sp.points[i].co = (p.x, p.y, p.z, 1.0)
        sp.points[0].radius = 1.0
        sp.points[-1].radius = 0.15
        sp.material_index = mi
    for m in mats:
        cu.materials.append(m)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    return ob


# --------------------------------------------------------------------------- #
# direccion de peinado
# --------------------------------------------------------------------------- #
def comb(p, L):
    """Corte corto peinado hacia atras: arriba sube, en los lados y la nuca cae."""
    ey = L["eye"].z
    top = smooth((p.z - (ey + 0.028)) / 0.075)
    back = smooth((p.y + 0.030) / 0.070)
    # raya a la izquierda del personaje: el pelo se abre a los dos lados
    part = math.tanh((p.x - 0.021) / 0.026)
    side = top * (0.34 * part + 0.18)
    d = Vector((p.x * 0.25 + side, 0.85 + 0.15 * back,
                0.45 * top - 0.55 * back * (1.0 - top)))
    if d.length < 1e-6:
        d = Vector((0, 1, 0))
    return d.normalized()


def hair_len(p, L):
    """Largo del mechon: mas largo en la coronilla, corto en patillas y nuca."""
    ey = L["eye"].z
    top = smooth((p.z - (ey + 0.045)) / 0.055)
    back = smooth((p.y - (-0.015)) / 0.070)
    return 0.0110 + 0.0104 * top - 0.0035 * back


def grey_at(p, L):
    """Probabilidad de cana: sienes y patillas primero, luego la coronilla."""
    a = abs(math.degrees(math.atan2(p.x, -(p.y + 0.018))))
    temple = smooth((a - 38.0) / 30.0) * smooth((120.0 - a) / 40.0)
    return 0.030 + 0.30 * temple


# --------------------------------------------------------------------------- #
# cejas
# --------------------------------------------------------------------------- #
def brow_roots(ob, L, cols=64, rows=3):
    """Raices de ceja: arco en el plano XZ proyectado con ray_cast sobre la cara."""
    ey = L["eye"].z
    out = []
    inv = ob.matrix_world.inverted()
    for i in range(cols):
        s = i / (cols - 1.0)
        dx = 0.018 + 0.034 * s
        arch = 0.011 + 0.012 * s - 0.009 * s * s
        thick = 0.0038 + 0.0044 * s * (1.0 - s) * 2.0
        for j in range(rows):
            t = j / (rows - 1.0)
            dz = ey + arch + (t - 0.5) * thick
            for side in (1, -1):
                probe = inv @ Vector((side * dx, -0.30, dz))
                ok, loc, nor, idx = ob.ray_cast(probe, Vector((0, 1, 0)))
                if not ok:
                    continue
                p = ob.matrix_world @ loc
                nn = (ob.matrix_world.to_3x3() @ nor).normalized()
                if nn.y > -0.30:
                    continue
                # descartar lo que se fue al puente de la nariz
                if abs(p.x) > abs(dx) + 0.012 or abs(p.z - dz) > 0.012:
                    continue
                out.append((p, nn, s))
    return out


def eye_ball(ob):
    mw = ob.matrix_world
    pts = [mw @ v.co for v in ob.data.vertices]
    c = sum(pts, Vector()) / len(pts)
    r = max((p - c).length for p in pts)
    return c, r


def lash(root, up, length, curl=0.45, steps=3):
    """Pestana: nace en el borde del parpado y se curva hacia arriba."""
    pts = [root.copy()]
    p = root.copy()
    d = up.normalized()
    for k in range(steps):
        t = (k + 1.0) / steps
        d = (d + Vector((0, 0, curl * t))).normalized()
        p = p + d * (length / steps)
        pts.append(p.copy())
    return pts


def lashes(ob, c, count=40):
    """Pestanas sobre el borde real del parpado, proyectadas con ray_cast.

    Nacen en la piel (no en el globo): asi no quedan escondidas detras del
    parpado ni flotando delante del ojo.
    """
    out = []
    inv = ob.matrix_world.inverted()
    for i in range(count):
        u = -1.0 + 2.0 * i / (count - 1.0)
        tx = c.x + u * 0.0115
        found = None
        for lift in (0.0010, 0.0028, 0.0046, 0.0064):
            tz = c.z + lift + 0.0012 * (1.0 - u * u)
            probe = inv @ Vector((tx, -0.35, tz))
            ok, loc, nor, idx = ob.ray_cast(probe, Vector((0, 1, 0)))
            if not ok:
                continue
            p = ob.matrix_world @ loc
            nn = (ob.matrix_world.to_3x3() @ nor).normalized()
            if nn.y > -0.25 or p.y > c.y + 0.004:
                continue
            if abs(p.x - tx) > 0.005 or abs(p.z - tz) > 0.006:
                continue
            found = (p, nn)
            break
        if found is None:
            continue
        p, nn = found
        d = (nn * 0.50 + Vector((u * 0.30, -0.20, 0.92))).normalized()
        h = 0.0042 * (0.55 + 0.45 * (1.0 - 0.5 * abs(u)))
        out.append(lash(p + nn * 0.0002, d, h * random.uniform(0.82, 1.18)))
    return out


def main():
    a = parse()
    random.seed(a.seed)
    ob = bpy.data.objects[BODY]
    eyes = [bpy.data.objects[n] for n in EYES]
    L = SC.landmarks(ob, eyes)
    scalp = attr_weights(ob, "hair_w")
    beard = attr_weights(ob, "beard_w")
    print(f"cuero: {sum(1 for w in scalp.values() if w > 0.02)} verts, "
          f"barba: {sum(1 for w in beard.values() if w > 0.02)} verts")

    hair_mat = bpy.data.materials.get("MAT-Mateo_hair")
    grey_mat = bpy.data.materials.get("MAT-Mateo_hair_grey")
    beard_mat = bpy.data.materials.get("MAT-Mateo_beard")
    if hair_mat is None or beard_mat is None or grey_mat is None:
        raise SystemExit("faltan materiales de pelo: correr materials.py primero")

    d = a.density
    ey = L["eye"].z

    # ---- cabello
    roots = sample_tris(ob, scalp, int(76000 * d))
    spl = []
    greys = 0
    for p, n, w in roots:
        h = hair_len(p, L) * random.uniform(0.70, 1.30)
        # borde: en la linea del pelo los mechones no terminan todos a la
        # misma altura. Unos quedan casi enteros y otros a la mitad, y eso
        # es lo que rompe la silueta de gorro.
        edge = smooth(w)
        h *= (0.16 + 0.84 * edge) * (1.0 - random.uniform(0.0, 0.80) * (1.0 - edge))
        # el contorno no es una circunferencia: se rompe con dos ondas lentas
        az = math.atan2(p.x, -(p.y + 0.018))
        h *= 1.0 + 0.16 * math.sin(az * 5.0 + 0.7) + 0.10 * math.sin(az * 11.0)
        # grumos: campo de interferencia a ~3 cm, coherente entre mechones vecinos
        cl = (math.sin(p.x * 190.0 + 1.7) * math.sin(p.y * 190.0 + 0.6) *
              math.sin(p.z * 190.0 + 2.9))
        h *= 1.0 + 0.42 * cl
        fl = comb(p, L)
        ang = random.uniform(-0.55, 0.55) + 0.85 * cl
        ca, sa = math.cos(ang), math.sin(ang)
        fl = Vector((fl.x * ca - fl.y * sa, fl.x * sa + fl.y * ca, fl.z))
        mi = 1 if random.random() < grey_at(p, L) else 0
        greys += mi
        vol = 0.0016 * random.uniform(0.3, 1.4) * (1.0 + 0.8 * cl)
        # en la linea del pelo el mechon se pega a la frente; arriba se levanta
        lift = 0.05 + 0.13 * smooth((p.z - (ey + 0.055)) / 0.045)
        spl.append((strand(p, n, h, fl, lift=lift, steps=4, volume=vol,
                           hug=(ob, 0.0020, 0.0062)), mi))
    add_curve_object("GEO-Mateo_hair", spl, 0.00013, [hair_mat, grey_mat])
    print(f"cabello: {len(spl)} mechones, {greys} canas")

    # ---- barba corta y densa
    roots = sample_tris(ob, beard, int(88000 * d))
    spl = []
    for p, n, w in roots:
        # la barba va rapada a una longitud: el borde lo hace la densidad,
        # no un mechon mas corto en la ultima fila
        h = 0.0044 * random.uniform(0.70, 1.30)
        jx = random.uniform(-0.22, 0.22)
        down = Vector((jx, 0.20 + jx * 0.3, -1))
        mi = 1 if random.random() < 0.045 else 0
        spl.append((strand(p, n, h, down, lift=0.07, steps=3), mi))
    add_curve_object("GEO-Mateo_beard", spl, 0.000070, [beard_mat, grey_mat])
    print(f"barba: {len(spl)} mechones")

    # ---- cejas
    roots = brow_roots(ob, L, cols=int(72 * d), rows=int(5 * d))
    spl = []
    for p, n, s in roots:
        sgn = 1.0 if p.x >= 0 else -1.0
        h = (0.0026 - 0.0009 * s) * random.uniform(0.75, 1.20)
        outward = Vector((sgn, -0.32, 0.06 + 0.30 * s))
        for _ in range(4):
            jitter = Vector((random.uniform(-1.0, 1.0), random.uniform(-1.0, 1.0),
                             random.uniform(-1.0, 1.0))) * 0.0011
            spl.append((strand(p + jitter, n, h * random.uniform(0.8, 1.15),
                               outward + jitter * 3.0, lift=0.03, steps=3), 0))
    brow_mat = bpy.data.materials.get("MAT-Mateo_brow") or beard_mat
    add_curve_object("GEO-Mateo_brow", spl, 0.000080, [brow_mat])
    print(f"cejas: {len(spl)} mechones")

    # ---- pestanas
    spl = []
    for ob_eye in eyes:
        c, r = eye_ball(ob_eye)
        made = lashes(ob, c)
        print(f"globo {ob_eye.name}: centro {tuple(round(v, 4) for v in c)} "
              f"r={r:.4f} pestanas={len(made)}")
        for pts in made:
            spl.append((pts, 0))
    add_curve_object("GEO-Mateo_lash", spl, 0.000055, [beard_mat])
    print(f"pestanas: {len(spl)}")

    out = os.path.abspath(a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print(f"@@SAVED@@ {out}")


if __name__ == "__main__":
    main()
