"""Ensamblado de Mateo: cuerpo estilizado + cabeza independiente + ojos.

La cabeza suelta de Blender Studio es mas densa que la integrada en el cuerpo
(4 118 vs ~2 200 verts), pero su cuello es ~25 % mas estrecho. Unirla sin mas
deja un escalon. Aqui se cortan ambas mallas en un plano de cuello, se alinean
y se puentean los dos anillos con `bmesh.ops.bridge_loops`, que reparte los
vertices sobrantes en triangulos; luego se suaviza la costura.

Uso:
    blender -b <bundle.blend> -P blender/scripts/mateo/build.py -- \
        --out <ruta.blend> [--cut-body 1.470] [--cut-head 0.556]
"""
import argparse
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

BODY = "GEO-body_male_stylized"
HEAD = "GEO-head_stylized"
HEAD_EYES = ("GEO-head_stylized.eye.L", "GEO-head_stylized.eye.R")


def parse():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--cut-body", type=float, default=1.460)
    p.add_argument("--cut-head", type=float, default=0.560)
    p.add_argument("--head-drop", type=float, default=0.002)
    # la cabeza del bundle es de ~5,9 cabezas: se reduce a ~7,2 para que el
    # personaje lea como adulto y no como adolescente
    p.add_argument("--head-scale", type=float, default=0.83)
    # el anillo de la cabeza queda por encima del del cuerpo: el puente es un
    # cono corto, no una arandela plana
    p.add_argument("--neck-gap", type=float, default=0.020)
    p.add_argument("--no-merge", action="store_true")
    return p.parse_args(argv)


def isolate(names):
    for ob in list(bpy.data.objects):
        if ob.name not in names:
            bpy.data.objects.remove(ob, do_unlink=True)


def bake_transform(ob):
    """Pasa la transformada del objeto a la malla y la deja en identidad."""
    ob.data.transform(ob.matrix_world)
    ob.matrix_world = Matrix.Identity(4)
    ob.data.update()


def boundary_loop(bm):
    edges = [e for e in bm.edges if len(e.link_faces) == 1]
    if not edges:
        return []
    adj = {}
    for e in edges:
        for v in e.verts:
            adj.setdefault(v, []).append(e)
    prev_edge = edges[0]
    start = prev_edge.verts[0]
    loop = [start]
    cur = prev_edge.other_vert(start)
    while cur is not start and len(loop) < 20000:
        loop.append(cur)
        nxt = [e for e in adj.get(cur, []) if e is not prev_edge]
        if not nxt:
            break
        prev_edge = nxt[0]
        cur = prev_edge.other_vert(cur)
    return loop


def flare_neck(ob, z_cut, z_top, ratio_at_cut, axis):
    """Ensancha el cuello de la cabeza para que su anillo iguale el del cuerpo.

    La cabeza suelta trae el cuello ~25 % mas estrecho; en vez de aplastar el
    cuello del cuerpo (que arrastra los trapecios), se abre el de la cabeza
    justo por debajo de la mandibula, donde no se ve.
    """
    cx, cy = axis
    n = 0
    for v in ob.data.vertices:
        z = v.co.z
        if z > z_top:
            continue
        t = 1.0 if z <= z_cut else (z_top - z) / (z_top - z_cut)
        t = t * t * (3 - 2 * t)
        f = 1.0 + (ratio_at_cut - 1.0) * t
        v.co.x = cx + (v.co.x - cx) * f
        v.co.y = cy + (v.co.y - cy) * f
        n += 1
    ob.data.update()
    return n


def taper_neck(ob, z_lo, z_hi, target_radius):
    """Estrecha el cuello del cuerpo hacia arriba para que el anillo de corte
    case con el de la cabeza y el puente quede casi plano (sin reborde)."""
    pts = [(v.co.copy(), v.co.z) for v in ob.data.vertices
           if z_lo - 0.02 <= v.co.z <= z_hi + 0.02]
    band = [c for c, z in pts if z_lo <= z <= z_hi]
    if not band:
        return None
    cx = sum(p.x for p in band) / len(band)
    cy = sum(p.y for p in band) / len(band)
    r_now = max(((p.x - cx) ** 2 + (p.y - cy) ** 2) ** 0.5 for p in band)
    ratio = target_radius / r_now if r_now else 1.0
    for v in ob.data.vertices:
        z = v.co.z
        if z < z_lo or z > z_hi:
            continue
        t = (z - z_lo) / (z_hi - z_lo)
        t = t * t * (3 - 2 * t)           # smoothstep
        f = 1.0 + (ratio - 1.0) * t
        v.co.x = cx + (v.co.x - cx) * f
        v.co.y = cy + (v.co.y - cy) * f
    ob.data.update()
    return {"axis": (cx, cy), "r_before": r_now, "ratio": ratio}


def narrow_neck(ob, z_lo, z_hi, amount):
    """Estrecha el cuello del cuerpo solo en su tramo alto.

    El anillo de la cabeza (reducida) es mas estrecho que el del cuerpo; esto
    quita parte de la diferencia sin aplastar trapecios ni hombros.
    """
    band = [v for v in ob.data.vertices if z_lo < v.co.z <= z_hi]
    if not band:
        return 0
    cx = sum(v.co.x for v in band) / len(band)
    cy = sum(v.co.y for v in band) / len(band)
    for v in ob.data.vertices:
        z = v.co.z
        if z < z_lo or z > z_hi:
            continue
        t = (z - z_lo) / (z_hi - z_lo)
        t = t * t * (3 - 2 * t)
        f = 1.0 - amount * t
        v.co.x = cx + (v.co.x - cx) * f
        v.co.y = cy + (v.co.y - cy) * f
    ob.data.update()
    return len(band)


def bisect(ob, z, clear_above):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
    bmesh.ops.bisect_plane(
        bm, geom=geom, dist=1e-6,
        plane_co=(0, 0, z), plane_no=(0, 0, 1),
        clear_outer=clear_above, clear_inner=not clear_above)
    bm.verts.ensure_lookup_table()
    loop = boundary_loop(bm)
    if not loop:
        bm.free()
        raise SystemExit(f"{ob.name}: el corte no genero borde")
    centre = sum((v.co for v in loop), Vector()) / len(loop)
    radius = max((v.co - centre).length for v in loop)
    xs = [v.co.x for v in loop]
    ys = [v.co.y for v in loop]
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    return {"n": len(loop), "centre": centre, "radius": radius,
            "x": (min(xs), max(xs)), "y": (min(ys), max(ys))}


def bbox(objs):
    lo = Vector((1e9,) * 3)
    hi = Vector((-1e9,) * 3)
    for ob in objs:
        for c in ob.bound_box:
            v = ob.matrix_world @ Vector(c)
            lo = Vector((min(lo[i], v[i]) for i in range(3)))
            hi = Vector((max(hi[i], v[i]) for i in range(3)))
    return lo, hi


def main():
    a = parse()
    isolate([BODY, BODY + ".eye.L", BODY + ".eye.R", HEAD, *HEAD_EYES])

    body = bpy.data.objects[BODY]
    head = bpy.data.objects[HEAD]
    eyes = [bpy.data.objects[n] for n in HEAD_EYES]

    for ob in [body, head, *eyes]:
        if ob.parent:
            mw = ob.matrix_world.copy()
            ob.parent = None
            ob.matrix_world = mw
        bake_transform(ob)

    # referencia de escala: distancia ojo -> coronilla, leida de los vertices
    def zrange(ob):
        zs = [v.co.z for v in ob.data.vertices]
        return min(zs), max(zs)

    def zmid(ob):
        mw = ob.matrix_world
        return sum((mw @ v.co).z for v in ob.data.vertices) / len(ob.data.vertices)

    body_eyes = [o for o in bpy.data.objects
                 if o.name.startswith(BODY + ".eye")]
    be_z = sum(zmid(o) for o in body_eyes) / len(body_eyes)
    body_lo_z, body_hi_z = zrange(body)
    he_z = zmid(eyes[0])
    head_lo_z, head_hi_z = zrange(head)

    s = (body_hi_z - be_z) / (head_hi_z - he_z)
    print(f"escala cabeza base = {s:.4f} "
          f"(cuerpo ojo-corona {body_hi_z - be_z:.4f} / "
          f"cabeza {head_hi_z - he_z:.4f})")
    s *= a.head_scale
    print(f"escala cabeza final = {s:.4f} (x{a.head_scale:.3f}); "
          f"cabeza resultante ~{(head_hi_z - head_lo_z) * s:.3f} m")

    # el anillo de la cabeza es mas estrecho: se estrecha el cuello del cuerpo
    # hasta ese radio para que el puente no deje reborde
    rh = bisect(head, a.cut_head, clear_above=False)
    print(f"anillo cabeza n={rh['n']:3d} r={rh['radius']:.4f} "
          f"centro=({rh['centre'].x:.3f},{rh['centre'].y:.3f},{rh['centre'].z:.3f})")
    head_r = rh["radius"] * s

    n = narrow_neck(body, a.cut_body - 0.038, a.cut_body, 0.13)
    print(f"cuello cuerpo estrechado: {n} verts")
    rb = bisect(body, a.cut_body, clear_above=True)
    print(f"anillo cuerpo n={rb['n']:3d} r={rb['radius']:.4f} "
          f"centro=({rb['centre'].x:.3f},{rb['centre'].y:.3f},{rb['centre'].z:.3f})")
    print(f"diferencia de radio en el puente: {head_r - rb['radius']:+.4f} m")

    # los ojos del cuerpo pertenecen a la cabeza descartada
    for ob in body_eyes:
        bpy.data.objects.remove(ob, do_unlink=True)

    if rb["n"] != rh["n"]:
        raise SystemExit(f"anillos incompatibles: {rb['n']} vs {rh['n']}")

    target = Vector((rb["centre"].x, rb["centre"].y,
                     rb["centre"].z + a.neck_gap))
    for ob in [head, *eyes]:
        me = ob.data
        for v in me.vertices:
            v.co = Vector((
                v.co.x * s + target.x - rh["centre"].x * s,
                v.co.y * s + target.y - rh["centre"].y * s,
                v.co.z * s + target.z - rh["centre"].z * s,
            ))
        me.update()

    if not a.no_merge:
        bpy.ops.object.select_all(action="DESELECT")
        head.select_set(True)
        body.select_set(True)
        bpy.context.view_layer.objects.active = body
        with bpy.context.temp_override(active_object=body, object=body,
                                       selected_objects=[head, body],
                                       selected_editable_objects=[head, body]):
            bpy.ops.object.join()

        bm = bmesh.new()
        bm.from_mesh(body.data)
        edges = [e for e in bm.edges if len(e.link_faces) == 1]
        print(f"aristas abiertas tras unir: {len(edges)}")
        if edges:
            res = bmesh.ops.bridge_loops(bm, edges=edges)
            print(f"bridge_loops -> {len(res.get('faces', []))} caras nuevas")
            # suavizar el anillo de union para quitar el borde duro
            bm.verts.ensure_lookup_table()
            ring = [v for v in bm.verts
                    if abs(v.co.z - a.cut_body) < 0.026]
            for _ in range(4):
                avg = {}
                for v in ring:
                    ns = [e.other_vert(v) for e in v.link_edges]
                    if ns:
                        avg[v] = sum((n.co for n in ns), Vector()) / len(ns)
                for v, p in avg.items():
                    v.co = v.co.lerp(p, 0.45)
            print(f"anillo suavizado: {len(ring)} verts")
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(body.data)
        bm.free()
        body.data.update()

    body.name = "GEO-Mateo"
    body.data.name = "GEO-Mateo"
    body["head_k"] = a.head_scale
    body["neck_z"] = a.cut_body
    for i, ob in enumerate(eyes, start=1):
        ob.name = f"GEO-Mateo_eye.{'L' if i == 1 else 'R'}"
        ob.data.name = ob.name

    # centrar en X/Y y apoyar en Z=0
    allobs = [body, *eyes]
    lo, hi = bbox(allobs)
    off = Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))
    for ob in allobs:
        if ob.parent is None:
            ob.location += off
    bpy.context.view_layer.update()

    lo, hi = bbox([body])
    body.data.calc_loop_triangles()
    print(f"alto={hi.z - lo.z:.4f} m  z=[{lo.z:.3f},{hi.z:.3f}]")
    print(f"verts={len(body.data.vertices)} tris={len(body.data.loop_triangles)}")

    out = os.path.abspath(a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print(f"@@SAVED@@ {out}")


main()
