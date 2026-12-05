"""Escultura procedural sin Sculpt Mode.

Sculpt Mode y sus operadores cuelgan Blender en `-b`, asi que el modelado se
hace con desplazamientos de vertices definidos por campos de caida suave
(smoothstep sobre un elipsoide). Cada pasada es un dict reproducible:

    {"kind": "move"|"normal"|"pinch"|"scale"|"flatten"|"crease",
     "at": (x, y, z), "r": (rx, ry, rz), "amount": float,
     "offset": (dx, dy, dz), "mirror": True, "region": (zmin, zmax)}

`mirror` aplica la misma pasada en -X (con el offset espejado), de modo que
todo el trabajo facial se define una sola vez sobre el lado izquierdo.

La cara mira hacia -Y (Y+ es la nuca).
"""
import math

import bpy
from mathutils import Vector


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def _w(p, at, r):
    """Peso 0..1 con caida suave dentro del elipsoide."""
    dx = (p.x - at[0]) / r[0]
    dy = (p.y - at[1]) / r[1]
    dz = (p.z - at[2]) / r[2]
    q = math.sqrt(dx * dx + dy * dy + dz * dz)
    return smoothstep(1.0 - q) if q < 1.0 else 0.0


def _normals(ob):
    mw = ob.matrix_world
    n = mw.to_3x3().inverted_safe().transposed()
    vs = ob.data.vertices
    return [n @ v.normal for v in vs]


def landmarks(ob, eyes):
    """Puntos de referencia en coordenadas de mundo.

    El menton es el punto mas bajo de la cara que todavia esta por delante de
    la garganta (y < -0.085): asi no se confunde con la base del cuello, que en
    una cabeza realista esta casi a la misma altura pero mucho mas atras.
    """
    mw = ob.matrix_world
    pts = [mw @ v.co for v in ob.data.vertices]
    zs = [p.z for p in pts]
    top, bottom = max(zs), min(zs)
    ec = []
    for e in eyes:
        ev = [e.matrix_world @ v.co for v in e.data.vertices]
        ec.append(sum(ev, Vector()) / len(ev))
    eye_z = (ec[0].z + ec[1].z) * 0.5
    eye_x = (abs(ec[0].x) + abs(ec[1].x)) * 0.5

    mid = [p for p in pts if abs(p.x) < 0.005 and p.y < -0.030]
    lower = [p for p in mid
             if eye_z - 0.20 < p.z < eye_z - 0.02 and p.y < -0.085]
    if lower:
        chin = min(lower, key=lambda p: p.z)
    else:
        fallback = [p for p in mid if eye_z - 0.21 < p.z < eye_z - 0.02]
        chin = min(fallback, key=lambda p: p.z)

    front = [p for p in mid if chin.z + 0.015 < p.z < top - 0.05]
    nose = min(front, key=lambda p: p.y)
    eye = Vector((0.0, (ec[0].y + ec[1].y) * 0.5, eye_z))
    er = sum((v - Vector((0, eye.y, eye_z))).length for v in ec) * 0.5
    return {"top": top, "bottom": bottom, "chin": chin, "nose": nose,
            "eye": eye, "eye_gap": eye_x, "eye_r": er,
            "height": top - bottom}


def apply(ob, passes, verbose=True):
    """Aplica la receta. Devuelve cuantas pasadas tocaron geometria."""
    me = ob.data
    mw = ob.matrix_world
    inv = mw.inverted()
    done = 0
    for i, p in enumerate(passes):
        at = Vector(p["at"])
        r = p["r"]
        kind = p.get("kind", "normal")
        amount = p.get("amount", 0.0)
        off = Vector(p.get("offset", (0, 0, 0)))
        region = p.get("region")
        sides = [1.0, -1.0] if p.get("mirror", True) else [1.0]
        nrm = _normals(ob) if kind in ("normal", "flatten", "crease") else None
        additive = kind in ("move", "normal", "crease", "flatten")
        pos0 = [mw @ v.co for v in me.vertices] if additive else None
        delta = [Vector((0, 0, 0)) for _ in me.vertices] if additive else None

        touched = 0
        for s in sides:
            a = Vector((at.x * s, at.y, at.z))
            o = Vector((off.x * s, off.y, off.z))
            for j, v in enumerate(me.vertices):
                w = pos0[j] if additive else (mw @ v.co)
                if region and not (region[0] <= w.z <= region[1]):
                    continue
                if kind == "scale":
                    d = ((w - a).x / r[0]) ** 2 + ((w - a).y / r[1]) ** 2 + \
                        ((w - a).z / r[2]) ** 2
                    if d >= 1.0:
                        continue
                    wq = smoothstep(1.0 - math.sqrt(d))
                    f = 1.0 + (amount - 1.0) * wq
                    v.co = inv @ Vector((a.x + (w.x - a.x) * f,
                                         a.y + (w.y - a.y) * f,
                                         a.z + (w.z - a.z) * f))
                    touched += 1
                    continue
                wq = _w(w, a, r)
                if wq <= 0.0:
                    continue
                if kind == "move":
                    delta[j] += o * wq
                elif kind == "normal":
                    delta[j] += nrm[j] * (amount * wq)
                elif kind == "pinch":
                    v.co = inv @ Vector((a.x + (w.x - a.x) * (1.0 - amount * wq),
                                         a.y + (w.y - a.y) * (1.0 - amount * wq),
                                         w.z))
                elif kind == "flatten":
                    n = nrm[j].normalized()
                    d = (w - a).dot(n)
                    delta[j] -= n * (d * amount * wq)
                elif kind == "crease":
                    n = nrm[j].normalized()
                    delta[j] -= n * (amount * wq)
                touched += 1
        if additive:
            for j, v in enumerate(me.vertices):
                if delta[j].length_squared > 0.0:
                    v.co = inv @ (pos0[j] + delta[j])
        if touched:
            done += 1
        if verbose:
            print(f"  {i:02d} {kind:8s} at={tuple(round(c,3) for c in at)} "
                  f"r={tuple(round(c,3) for c in r)} -> {touched} verts")
    me.update()
    return done


def band_scale(ob, curve, z_lo=None, z_hi=None):
    """Escala X/Y segun la altura, con transiciones suaves.

    `curve` = [(z, fx, fy), ...] ascendente. Es la herramienta para arreglar
    proporciones globales (craneo ancho, torso estrecho, cuello fino) sin
    mover los rasgos de sitio.
    """
    me = ob.data
    mw = ob.matrix_world
    inv = mw.inverted()
    zs = [c[0] for c in curve]
    lo = z_lo if z_lo is not None else min(zs)
    hi = z_hi if z_hi is not None else max(zs)

    def factors(z):
        if z <= zs[0]:
            return curve[0][1], curve[0][2]
        if z >= zs[-1]:
            return curve[-1][1], curve[-1][2]
        for i in range(len(curve) - 1):
            z0, x0, y0 = curve[i]
            z1, x1, y1 = curve[i + 1]
            if z0 <= z <= z1:
                t = smoothstep((z - z0) / (z1 - z0))
                return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        return curve[-1][1], curve[-1][2]

    n = 0
    for v in me.vertices:
        w = mw @ v.co
        if w.z < lo or w.z > hi:
            continue
        fx, fy = factors(w.z)
        v.co = inv @ Vector((w.x * fx, w.y * fy, w.z))
        n += 1
    me.update()
    return n


def z_warp(ob, points):
    """Remapea la altura con una polilinea (z_original, z_nuevo).

    Sirve para alargar la parte baja del rostro o bajar la coronilla sin
    tocar el resto del cuerpo.
    """
    me = ob.data
    mw = ob.matrix_world
    inv = mw.inverted()
    pts = points
    n = 0
    for v in me.vertices:
        w = mw @ v.co
        z = w.z
        if z <= pts[0][0] or z >= pts[-1][0]:
            continue
        for i in range(len(pts) - 1):
            z0, n0 = pts[i]
            z1, n1 = pts[i + 1]
            if z0 <= z <= z1:
                t = (z - z0) / (z1 - z0)
                v.co = inv @ Vector((w.x, w.y, n0 + (n1 - n0) * t))
                n += 1
                break
    me.update()
    return n


def rim_close(ob, centers, r, amount, inner=0.0):
    """Cierra una abertura (parpados) contrayendo su borde hacia el centro.

    Contraccion en el plano XZ alrededor de cada centro: el parpado superior
    baja, el inferior sube y las comisuras se acercan. No toca la profundidad
    (Y), asi que la esfera del ojo sigue cubierta. Todos los centros se
    evaluan sobre la misma instantanea, para que izquierda y derecha sean
    exactamente simetricas.
    """
    me = ob.data
    mw = ob.matrix_world
    inv = mw.inverted()
    pos0 = [mw @ v.co for v in me.vertices]
    new = list(pos0)
    n = 0
    for center in centers:
        cx, cy, cz = center
        for j, w in enumerate(pos0):
            q = _w(w, center, r)
            if q <= 0.0:
                continue
            dx = w.x - cx
            dz = w.z - cz
            d = math.hypot(dx, dz)
            if d <= inner:
                continue
            f = 1.0 - amount * q
            new[j] = Vector((cx + dx * f, w.y, cz + dz * f))
            n += 1
    for j, p in enumerate(new):
        me.vertices[j].co = inv @ p
    me.update()
    return n


def relax(ob, center, r, iterations=2, factor=0.35, keep=None):
    """Suavizado laplaciano local (relaja pliegues y bultos).

    `keep` opcional: funcion(punto) -> True para no mover ese vertice (por
    ejemplo el borde del parpado, que debe conservar su filo).
    """
    me = ob.data
    mw = ob.matrix_world
    inv = mw.inverted()
    adj = [[] for _ in me.vertices]
    for e in me.edges:
        a, b = e.vertices
        adj[a].append(b)
        adj[b].append(a)
    weight = [_w(mw @ v.co, center, r) for v in me.vertices]
    for _ in range(iterations):
        pos = [mw @ v.co for v in me.vertices]
        new = list(pos)
        for i, w in enumerate(weight):
            if w <= 0.0 or not adj[i]:
                continue
            if keep and keep(pos[i]):
                continue
            avg = Vector((0, 0, 0))
            for j in adj[i]:
                avg += pos[j]
            avg /= len(adj[i])
            new[i] = pos[i].lerp(avg, factor * w)
        for i, p in enumerate(new):
            me.vertices[i].co = inv @ p
    me.update()


def shade_smooth(ob, angle=math.radians(38)):
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.data.update()


def mirror_fix(ob):
    """Recompone normales tras deformar."""
    me = ob.data
    me.update()
    me.validate()
