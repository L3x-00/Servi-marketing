"""Hoja de personaje Servi: veinte vistas renderizadas desde el modelo real.

Renderiza las celdas de la hoja (turnaround, detalles, expresiones y poses) a
partir del AnimKit aprobado, con estudio neutro propio y encuadre por
proyección. No sintetiza la identidad: todo sale del mismo .blend.

Uso (desde la raíz del repo):
  "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b \
      storage/library/quaternius/modular-men/variants/Servi-Electricista-AnimKit.blend \
      -P blender/scripts/character_sheet.py -- --out storage/qa/hoja-personaje/cells

Opciones:
  --out RUTA      carpeta de celdas (por defecto storage/qa/hoja-personaje/cells)
  --samples N     muestras de EEVEE (96 por defecto)
  --test          solo una vista general y los detalles (revisión rápida)
  --view / --look transformada de vista y look de color

Después se compone con `character_sheet_compose.py`.

No guarda el .blend: el master y el AnimKit quedan intactos.
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "blender", "scripts"))

from servi import animakit as AK     # noqa: E402
from servi import expressions as EX  # noqa: E402
from servi import materials as M     # noqa: E402
from servi import meshkit as mk      # noqa: E402
from servi import studio as S        # noqa: E402


# --------------------------------------------------------------------------- #
# argumentos
# --------------------------------------------------------------------------- #
def opt(name, default=None):
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    if name in argv:
        i = argv.index(name)
        if i + 1 < len(argv) and not argv[i + 1].startswith("--"):
            return argv[i + 1]
        return True
    return default


OUT = os.path.abspath(opt("--out", os.path.join(
    REPO, "storage", "qa", "hoja-personaje", "cells")))
TEST = bool(opt("--test", False))
SAMPLES = int(opt("--samples", "96"))
LOOK = opt("--look", "AgX - Punchy")
VIEW = opt("--view", "Khronos PBR Neutral")
LENS_BODY = 65.0
LENS_FACE = 82.0
LENS_DETAIL = 78.0


# --------------------------------------------------------------------------- #
# estudio neutro: cove circular (piso -> pared sin arista) + luces suaves
# --------------------------------------------------------------------------- #
def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def cove(name="SH_Cove", r_floor=10.0, r_cove=3.0, r_wall=14.0, h=13.0,
         seg=128, color="#EDE8DF"):
    prof = [(0.02, 0.0), (r_floor * 0.45, 0.0), (r_floor, 0.0)]
    for i in range(1, 17):
        a = (math.pi / 2.0) * i / 16.0
        prof.append((r_floor + r_cove * math.sin(a),
                     r_cove - r_cove * math.cos(a)))
    prof.append((r_wall, h))

    bm = bmesh.new()
    rings = []
    for i in range(seg):
        a = 2.0 * math.pi * i / seg
        ca, sa = math.cos(a), math.sin(a)
        rings.append([bm.verts.new((r * ca, r * sa, z)) for r, z in prof])
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(len(prof) - 1):
            bm.faces.new((rings[i][k], rings[j][k], rings[j][k + 1],
                          rings[i][k + 1]))
    center = bm.verts.new((0.0, 0.0, 0.0))
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((center, rings[i][0], rings[j][0]))
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    wall = max(bm.faces, key=lambda f: f.calc_center_median().length)
    c = wall.calc_center_median()
    if wall.normal.dot(Vector((c.x, c.y, 0.0))) > 0.0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    mat = M.pbr(name + "_mat", color, rough=0.97, spec=0.10)
    bsdf = next((n for n in mat.node_tree.nodes
                 if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is not None:
        rgb = M._srgb(color)
        for key in ("Emission Color", "Emission"):
            if key in bsdf.inputs:
                bsdf.inputs[key].default_value = (*rgb, 1.0)
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = 0.42
    return mk.new_object(name, bm, material=mat)


def studio():
    S.world(color="#F1EDE5", strength=0.42)
    cove()
    S._area("SH_Key", (-2.05, -2.35, 3.05), (0, 0, 1.05), 470, 2.6,
            (1.0, 0.955, 0.90))
    S._area("SH_Fill", (2.60, -1.85, 1.55), (0, 0, 1.02), 150, 3.4,
            (0.86, 0.91, 1.0))
    S._area("SH_Rim", (1.60, 2.25, 2.85), (0, 0, 1.25), 330, 1.4,
            (1.0, 0.90, 0.76))
    S._area("SH_Top", (0.0, 0.10, 3.70), (0, 0, 0.95), 95, 2.4,
            (1.0, 0.98, 0.95))
    bpy.context.view_layer.update()


# --------------------------------------------------------------------------- #
# medición, encuadre y cámaras
# --------------------------------------------------------------------------- #
CHAR_PREFIX = ("Worker_", "SRVC_", "SRVE_", "P2-sd-")


def char_objects():
    return [ob for ob in bpy.context.scene.objects
            if ob.type == "MESH" and not ob.hide_render
            and ob.name.startswith(CHAR_PREFIX)]


def char_points(near=None, radius=1e9):
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for ob in char_objects():
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        mw = ev.matrix_world
        for v in me.vertices:
            p = mw @ v.co
            if near is None or (p - near).length <= radius:
                pts.append(p.copy())
        ev.to_mesh_clear()
    return pts


def bounds(pts):
    return (Vector((min(p.x for p in pts), min(p.y for p in pts),
                    min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts),
                    max(p.z for p in pts))))


def _screen_extents(c, pts, aspect):
    d = c.data
    vfov = 2.0 * math.atan(d.sensor_height / (2.0 * d.lens))
    tv = math.tan(vfov / 2.0)
    th = tv * aspect
    inv = c.matrix_world.inverted()
    mnx = mny = 1e9
    mxx = mxy = -1e9
    for p in pts:
        q = inv @ p
        z = -q.z
        if z <= 0.01:
            continue
        sx = (q.x / z) / th
        sy = (q.y / z) / tv
        mnx, mxx = min(mnx, sx), max(mxx, sx)
        mny, mxy = min(mny, sy), max(mxy, sy)
    return mnx, mxx, mny, mxy


def aim(c, target, coverage, azimuth, elevation, lens):
    S.aim(c, target, azimuth=azimuth, elevation=elevation,
          coverage=coverage, margin=1.0)
    c["servi_coverage"] = coverage
    c.data.lens = lens
    bpy.context.view_layer.update()
    return c


def fit_cov(c, pts, aspect, azimuth, elevation, lens, margin=0.08,
            share=None):
    """Encuadre estable: centro = centro de la caja, escala corregida.

    `share` fija la cobertura ya calculada (misma escala entre celdas).
    """
    lo, hi = bounds(pts)
    target = (lo + hi) / 2.0
    if share is not None:
        aim(c, target, share, azimuth, elevation, lens)
        return share, target
    cov = max((hi - lo).length, 0.08)
    lim = 1.0 - margin
    aim(c, target, cov, azimuth, elevation, lens)
    for _ in range(5):
        mnx, mxx, mny, mxy = _screen_extents(c, pts, aspect)
        if mnx > 1e8:
            cov *= 1.5
            aim(c, target, cov, azimuth, elevation, lens)
            continue
        k = max(abs(mnx), abs(mxx), abs(mny), abs(mxy))
        if k < 1e-4:
            cov *= 0.5
            aim(c, target, cov, azimuth, elevation, lens)
            continue
        if abs(k - lim) < 0.006:
            break
        cov = min(max(cov * k / lim, 0.06), 40.0)
        aim(c, target, cov, azimuth, elevation, lens)
    return cov, target


def render_cell(name, cam_ob, w, h):
    look = None if VIEW == "Standard" else LOOK
    S.render_setup(engine="BLENDER_EEVEE", samples=SAMPLES, res=(w, h),
                   view=VIEW, look=look)
    bpy.context.scene.render.filepath = os.path.join(OUT, name + ".png")
    bpy.context.scene.camera = cam_ob
    bpy.ops.render.render(write_still=True)
    print("@@CELL@@", name, "%dx%d" % (w, h))


def frame_cell(name, pts, aspect, w, h, azimuth=0.0, elevation=2.0,
               lens=LENS_FACE, margin=0.09, share=None):
    c = S.camera(name and "SH_cam_" + name, lens=lens)
    fit_cov(c, pts, aspect, azimuth, elevation, lens, margin, share)
    if name:
        render_cell(name, c, w, h)
    return c


# --------------------------------------------------------------------------- #
# poses propias de la hoja (pies en el suelo, simétricas para el turnaround)
# --------------------------------------------------------------------------- #
def pose_idle(rig):
    rig.reset()
    rig.root(0, 0, 0.02)
    rig.bend("Abdomen", (1, 0, 0), -1)
    rig.bend("Torso", (1, 0, 0), -1.5)
    rig.bend("Chest", (1, 0, 0), -1)
    rig.bend("Head", (1, 0, 0), -1)
    rig.arms("R", (-0.31, -0.03, 0.93), (-1.0, 0.22, -0.18))
    rig.arms("L", (0.31, -0.03, 0.93), (1.0, 0.22, -0.18))
    rig.grip("R", 22, thumb=8)
    rig.grip("L", 20, thumb=6)


def pose_wave(rig):
    rig.reset()
    rig.root(0, 0, 0.02)
    rig.bend("Abdomen", (1, 0, 0), -2)
    rig.bend("Torso", (1, 0, 0), -3)
    rig.bend("Chest", (1, 0, 0), -2)
    rig.bend("Head", (1, 0, 0), -2)
    rig.bend("Head", (0, 0, 1), -8)
    rig.arms("R", (-0.34, -0.16, 1.94), (-1.0, 0.35, 0.30))
    rig.grip("R", 6, thumb=-14)
    rig.arms("L", (0.31, -0.03, 0.93), (1.0, 0.22, -0.18))
    rig.grip("L", 20, thumb=6)


def pose_open_hands(rig):
    rig.reset()
    rig.root(0, 0, 0.02)
    rig.bend("Abdomen", (1, 0, 0), -1)
    rig.bend("Chest", (1, 0, 0), -2)
    rig.bend("Head", (1, 0, 0), 6)
    rig.arms("R", (-0.24, -0.40, 1.22), (-1.0, 0.45, -0.30))
    rig.arms("L", (0.24, -0.40, 1.22), (1.0, 0.45, -0.30))
    rig.grip("R", 0.0)
    rig.grip("L", 0.0)


def build_tool(arm):
    """Destornillador propio, de una sola pieza y bien alineado.

    El prop del AnimKit (`add_screwdriver`) deja el vástago separado del mango
    y en primer plano se lee roto; aquí se construye una pieza única de apoyo,
    emparentada a la muñeca derecha. No modifica el kit compartido.
    """
    for nm in ("SH_Tool",):
        ob = bpy.data.objects.get(nm)
        if ob:
            bpy.data.objects.remove(ob, do_unlink=True)

    def mat(name, color, rough, metal=0.0):
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        m.use_nodes = True
        b = next((n for n in m.node_tree.nodes
                  if n.type == "BSDF_PRINCIPLED"), None)
        if b is not None:
            b.inputs["Base Color"].default_value = (*color, 1)
            b.inputs["Roughness"].default_value = rough
            b.inputs["Metallic"].default_value = metal
        m.diffuse_color = (*color, 1)
        return m

    handle_mat = mat("SH_tool_handle", (0.72, 0.13, 0.03), 0.42)
    steel_mat = mat("SH_tool_steel", (0.62, 0.64, 0.67), 0.28, 0.65)

    bm = bmesh.new()
    parts = [
        (0.019, 0.0155, 0.088, 0.000),
        (0.0080, 0.0075, 0.020, 0.086),
        (0.0055, 0.0050, 0.094, 0.104),
    ]
    for r1, r2, depth, z in parts:
        bmesh.ops.create_cone(bm, cap_ends=True, segments=16,
                              radius1=r1, radius2=r2, depth=depth,
                              matrix=Matrix.Translation((0.0, 0.0, z + depth / 2)))
    # punta plana
    bmesh.ops.create_cube(bm, size=1.0,
                          matrix=Matrix.Translation((0.0, 0.0, 0.201))
                          @ Matrix.Diagonal((0.011, 0.0018, 0.012, 1.0)))
    me = bpy.data.meshes.new("SH_Tool")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("SH_Tool", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(handle_mat)
    ob.data.materials.append(steel_mat)
    # el mango (primeros 4 anillos) usa el material 0, el resto el 1
    for poly in ob.data.polygons:
        poly.material_index = 0 if poly.center.z < 0.100 else 1
    ob.parent = arm
    ob.parent_type = "BONE"
    ob.parent_bone = "Wrist.R"
    ob.matrix_parent_inverse = Matrix.Identity(4)
    ob.rotation_mode = "XYZ"
    ob.rotation_euler = (math.radians(-90), 0, 0)
    ob.location = (0.0, 0.052, -0.045)
    return ob


def pose_tool(rig, flex=55.0):
    rig.reset()
    rig.root(0, 0, 0.02)
    rig.bend("Chest", (1, 0, 0), 1)
    rig.bend("Neck", (1, 0, 0), 6)
    rig.bend("Head", (1, 0, 0), 9)
    rig.arms("R", (-0.21, -0.45, 1.29), (-1.0, 0.35, -0.40))
    if flex:
        rig.bend("Wrist.R", (1, 0, 0), flex)
    rig.grip("R", 64, thumb=14)
    rig.arms("L", (0.24, -0.03, 1.03), (1.0, 0.35, 0.20))
    rig.grip("L", 22, thumb=4)


def pose_proud(rig):
    """Presenta el trabajo: brazo abierto en alto, pecho fuera."""
    AK.pose_present(rig, open_amt=1.0, yaw=-10)
    rig.root(0, 0, 0.02)
    rig.arms("L", (0.31, -0.03, 0.93), (1.0, 0.22, -0.18))
    rig.grip("L", 20, thumb=6)


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def main():
    ensure_dir(OUT)
    arm = bpy.data.objects.get("CharacterArmature")
    if arm is None:
        raise SystemExit("sin CharacterArmature")
    rig = AK.reset_pose(arm)
    ex = EX.prepare(arm)
    if not ex.ok:
        raise SystemExit("sistema de expresiones inactivo")
    ex.set("rest")
    studio()

    eye = bpy.data.objects["SRVC_Eye_L"].matrix_world.translation.copy()
    smile = bpy.data.objects["SRVC_Smile"].matrix_world.translation.copy()
    face = Vector((0.0, (eye.y + smile.y) / 2 + 0.012,
                   (eye.z + smile.z) / 2 + 0.004))
    head_pts = char_points(face, 0.24)

    rows = []

    # ---------------- fila 1: vistas generales -------------------------------
    pose_idle(rig)
    ex.set("rest")
    bpy.context.view_layer.update()
    pts = char_points()
    W1, H1 = 610, 950
    asp1 = W1 / H1
    views = [
        ("01_frontal", "Frontal", 0.0),
        ("02_tres_cuartos_izq", "Tres cuartos izquierdo", 38.0),
        ("03_perfil_izq", "Perfil izquierdo", 90.0),
        ("04_posterior", "Posterior", 180.0),
        ("05_perfil_der", "Perfil derecho", -90.0),
        ("06_tres_cuartos_der", "Tres cuartos derecho", -38.0),
    ]
    cams = []
    for name, label, az in views:
        c = S.camera("SH_cam_" + name, lens=LENS_BODY)
        cov, tgt = fit_cov(c, pts, asp1, az, 2.0, LENS_BODY, 0.055)
        cams.append((c, cov, tgt))
    cov1 = max(cv for _c, cv, _t in cams)
    tgt1 = cams[0][2]
    row1 = []
    for (c, _cv, _t), (name, label, az) in zip(cams, views):
        aim(c, tgt1, cov1, az, 2.0, LENS_BODY)
        if TEST and name != "01_frontal":
            continue
        render_cell(name, c, W1, H1)
        row1.append({"file": name + ".png", "label": label,
                     "w": W1, "h": H1})
    rows.append({"title": "Vistas generales", "gap": 16, "cells": row1})

    # ---------------- fila 2: detalles --------------------------------------
    W2, H2 = 736, 400
    asp2 = W2 / H2

    frame_cell("07_rostro_frente", head_pts, asp2, W2, H2, 0.0, 2.0,
               LENS_FACE, 0.10)
    ex.set("rest")

    frame_cell("08_rostro_perfil", head_pts, asp2, W2, H2, 90.0, 2.0,
               LENS_FACE, 0.10)

    pose_open_hands(rig)
    ex.set("happy")
    bpy.context.view_layer.update()
    wr = arm.matrix_world @ arm.pose.bones["Wrist.R"].matrix.translation
    wl = arm.matrix_world @ arm.pose.bones["Wrist.L"].matrix.translation
    mid = (wr + wl) / 2.0
    hp = char_points(mid, 0.36)
    frame_cell("09_manos_abiertas", hp, asp2, W2, H2, 0.0, 10.0,
               LENS_DETAIL, 0.09)

    pose_tool(rig, 0.0)
    ex.set("focus")
    tool = build_tool(arm)
    tool.location = (0.0, 0.052, 0.03)
    bpy.context.view_layer.update()
    wr = arm.matrix_world @ arm.pose.bones["Wrist.R"].matrix.translation
    tp = tool.matrix_world.translation.copy()
    hp = char_points((wr + tp) / 2.0, 0.30)
    frame_cell("10_manos_herramienta", hp, asp2, W2, H2, -48.0, 16.0,
               84.0, 0.14)
    bpy.data.objects.remove(tool, do_unlink=True)

    pose_idle(rig)
    ex.set("rest")
    bpy.context.view_layer.update()
    pts = char_points()
    bust = [p for p in pts if p.z > 0.84]
    frame_cell("11_vestuario", bust, asp2, W2, H2, 32.0, 10.0,
               LENS_BODY, 0.16)

    if TEST:
        return

    # ---------------- fila 3: expresiones y actuación -----------------------
    W3, H3 = 405, 400
    asp3 = W3 / H3
    probe = S.camera("SH_cam_probe", lens=LENS_FACE)
    cov_face, _t = fit_cov(probe, head_pts, asp3, 0.0, 2.0, LENS_FACE, 0.10)

    worry = {"brow": {"L": {"dz": 0.007, "tilt": -11},
                      "R": {"dz": 0.007, "tilt": -11}},
             "eyes": {"z": 0.80}, "smile": {"scale": 0.58}}

    exprs = [
        ("12_natural", "Expresión natural", "rest", {}, 24.0),
        ("13_sonrisa", "Sonrisa amigable", "happy", {}, 8.0),
        ("14_sorpresa", "Sorpresa", "surprise", {}, 0.0),
        ("15_concentracion", "Concentración", "focus", {}, 16.0),
        ("16_preocupacion", "Preocupación", "rest", worry, 0.0),
        ("17_boca_abierta", "Boca abierta (hablando)", "rest",
         {"mouth": "open", "mouth_scale": 0.85, "brow": {"dz": 0.003}}, 0.0),
        ("18_boca_cerrada", "Boca cerrada", "rest", {}, 0.0),
    ]
    row3 = []
    for name, label, preset, over, az in exprs:
        pose_idle(rig)
        ex.set(preset, **over)
        bpy.context.view_layer.update()
        frame_cell(name, head_pts, asp3, W3, H3, az, 2.0, LENS_FACE, 0.07,
                   share=cov_face)
        row3.append({"file": name + ".png", "label": label,
                     "w": W3, "h": H3})

    # poses de actuación: misma escala entre sí
    pose_states = []
    for name, label, az, poser, preset in (
            ("19_saludo", "Pose de saludo", 14.0, pose_wave, "happy"),
            ("20_satisfaccion", "Pose de satisfacción", -12.0, pose_proud,
             "proud")):
        poser(rig)
        ex.set(preset)
        bpy.context.view_layer.update()
        pts = char_points()
        c = S.camera("SH_cam_" + name, lens=LENS_BODY)
        cov, tgt = fit_cov(c, pts, asp3, az, 2.0, LENS_BODY, 0.055)
        pose_states.append((c, cov, tgt, name, label, az))
    covp = max(s[1] for s in pose_states)
    for c, _cov, tgt, name, label, az in pose_states:
        aim(c, tgt, covp, az, 2.0, LENS_BODY)
        render_cell(name, c, W3, H3)
        row3.append({"file": name + ".png", "label": label,
                     "w": W3, "h": H3})

    rows.append({"title": "Detalles", "gap": 16, "cells": [
        {"file": "07_rostro_frente.png", "label": "Primer plano del rostro",
         "w": W2, "h": H2},
        {"file": "08_rostro_perfil.png", "label": "Rostro de perfil",
         "w": W2, "h": H2},
        {"file": "09_manos_abiertas.png", "label": "Manos abiertas",
         "w": W2, "h": H2},
        {"file": "10_manos_herramienta.png", "label": "Manos con herramienta",
         "w": W2, "h": H2},
        {"file": "11_vestuario.png", "label": "Vestuario y accesorios",
         "w": W2, "h": H2},
    ]})
    rows.append({"title": "Expresiones y actuación", "gap": 12,
                 "cells": row3})

    with open(os.path.join(OUT, "cells.json"), "w", encoding="utf-8") as fh:
        json.dump({"rows": rows}, fh, ensure_ascii=False, indent=2)
    print("@@SHEET@@", "celdas listas en", OUT)


main()
