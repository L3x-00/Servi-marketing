"""Escenario modular de sala de estar con recursos Quaternius (CC0).

Abre el Worker de Modular Men (1,83 m, ya a escala real), lo recolorea a la
paleta de Servi y construye una sala de estar con el pack House Interior. El
pack de muebles viene al doble de escala: se usa ESC = 0.5.

FASE 4.6.4: `--worker` permite abrir la variante cartoon del electricista en
lugar del original (el rig, los huesos y los nombres de materiales no cambian,
así que poses y recoloreo siguen funcionando igual), y `--soft` agranda las
fuentes de luz para sombras suaves.

    & $bl -b -P blender\\scripts\\p2\\build_scene.py -- --out storage\\blender\\p2\\p2_scene.blend
    & $bl -b -P blender\\scripts\\p2\\build_scene.py -- --out ... --worker "D:\\servi-marketing\\storage\\library\\quaternius\\modular-men\\variants\\Servi-Electricista-Cartoon.blend" --soft
"""

import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector

sys.path.insert(0, r"D:\servi-marketing\blender\scripts")

Q = r"D:\servi-marketing\library\quaternius"
HOUSE = os.path.join(Q, "house-interior", "Blends")
WORKER = os.path.join(Q, "modular-men", "Individual Characters", "Blends", "Worker.blend")
ESC = 0.5

# Paleta de trabajo de la sala (se ajusta contra el render).
CREAM = (0.80, 0.73, 0.62)
WALL = (0.62, 0.55, 0.45)
WOOD = (0.30, 0.155, 0.075)
TEAL = (0.055, 0.20, 0.19)
NAVY = (0.045, 0.075, 0.105)
ORANGE = (0.86, 0.24, 0.012)
CREAM_OBJ = (0.78, 0.74, 0.66)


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


def flat(name, color, rough=0.75, emit=None):
    """Material Principled plano; el pack es low poly y no usa texturas."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return m
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.35
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*emit[0], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit[1]
    m.diffuse_color = (*color, 1.0)
    return m


def box(name, size, loc, mat, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def append_house(file_name, loc, rot_z=0.0, scale=ESC, name=None):
    path = os.path.join(HOUSE, file_name + ".blend")
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = [name or file_name]
    ob = dst.objects[0] if dst.objects else None
    if ob is None:
        raise RuntimeError(f"no se pudo traer {file_name}")
    bpy.context.scene.collection.objects.link(ob)
    ob.scale = (scale, scale, scale)
    ob.location = loc
    ob.rotation_euler = (0, 0, math.radians(rot_z))
    return ob


def recolor(ob, mapping):
    for slot in ob.material_slots:
        m = slot.material
        if m and m.name in mapping:
            slot.material = mapping[m.name]


def tint(prefix, color, rough=0.8):
    """Recolorea por nombre base (el append agrega sufijos .001, .002...)."""
    for m in bpy.data.materials:
        if m.name != prefix and not m.name.startswith(prefix + "."):
            continue
        if not m.use_nodes:
            continue
        bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is None:
            continue
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = rough
        m.diffuse_color = (*color, 1.0)


# --------------------------------------------------------------------------- #
# escena base
# --------------------------------------------------------------------------- #
def main():
    out = arg("--out", r"D:\servi-marketing\storage\blender\p2\p2_scene.blend")
    preview = arg("--preview")
    # FASE 4.6.4: por defecto el original; la variante cartoon se pasa con
    # --worker (build_cartoon_cast.py la genera sin tocar el original).
    worker = arg("--worker", WORKER)
    bpy.ops.wm.open_mainfile(filepath=worker)

    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.render.fps = 24

    # --- personaje: colores de Servi sin tocar la malla ---------------------
    # (idempotente: sobre la variante cartoon aplica los mismos valores)
    vest = bpy.data.materials["Worker_Vest"]
    vest.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*ORANGE, 1)
    vest.diffuse_color = (*ORANGE, 1)
    helmet = bpy.data.materials["Worker_Yellow"]
    helmet.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*CREAM, 1)
    helmet.diffuse_color = (*CREAM, 1)
    for nm, col in (("Brown", NAVY), ("Brown2", (0.03, 0.05, 0.07))):
        m = bpy.data.materials[nm]
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*col, 1)
        m.diffuse_color = (*col, 1)

    # --- materiales del set -------------------------------------------------
    m_wall = flat("P2-walls", WALL, 0.9)
    m_floor = flat("P2-floor", WOOD, 0.55)
    m_cream = flat("P2-cream", CREAM_OBJ, 0.7)
    m_teal = flat("P2-teal", TEAL, 0.8)
    m_dark = flat("P2-dark", (0.04, 0.04, 0.045), 0.6)
    m_metal = flat("P2-metal", (0.35, 0.35, 0.37), 0.35)
    m_wood2 = flat("P2-wood2", (0.30, 0.17, 0.09), 0.6)

    # --- habitación ---------------------------------------------------------
    W, D, H = 6.4, 8.0, 2.95
    box("P2-floor", (W, D, 0.08), (0, 0, -0.04), m_floor)
    box("P2-wall-back", (W, 0.12, H), (0, D / 2, H / 2), m_wall)
    box("P2-wall-left", (0.12, D, H), (-W / 2, 0, H / 2), m_wall)
    box("P2-wall-right", (0.12, D, H), (W / 2, 0, H / 2), m_wall)
    box("P2-ceiling", (W, D, 0.08), (0, 0, H + 0.04), m_cream)

    # rodapié: da escala y evita el borde "flotante" de la pared
    for nm, size, loc in (
        ("P2-skirting-b", (W, 0.05, 0.14), (0, D / 2 - 0.07, 0.07)),
        ("P2-skirting-l", (0.05, D, 0.14), (-W / 2 + 0.07, 0, 0.07)),
        ("P2-skirting-r", (0.05, D, 0.14), (W / 2 - 0.07, 0, 0.07)),
    ):
        box(nm, size, loc, m_cream)

    # --- muebles ------------------------------------------------------------
    # Sala 6,4 x 8,0. El sofá y la ventana cierran la pared del fondo; la
    # lámpara cuelga a la derecha, en zona despejada, para que la escalerilla
    # y el técnico tengan aire alrededor.
    append_house("Couch_Large1", (-1.20, 2.95, 0), rot_z=180)
    append_house("Table_RoundSmall", (-1.15, 1.75, 0))
    append_house("Carpet_1", (-1.15, 1.55, 0.004))
    append_house("Bookshelf", (3.02, 2.20, 0), rot_z=-90)
    append_house("Drawer_1", (2.35, 3.88, 0), rot_z=180)
    append_house("Light_Stand1", (-2.72, 2.30, 0))
    append_house("Houseplant_1", (-2.82, 3.55, 0))
    append_house("Houseplant_4", (2.78, 3.60, 0))
    append_house("Window_Large1", (-1.20, 3.94, 1.58), scale=0.90)

    # --- vestuario del set: la paleta de Servi manda ------------------------
    tint("DarkRed", TEAL)                    # tapizado del sofa
    tint("Red.001", (0.78, 0.46, 0.10))      # cojines mostaza
    tint("White.001", (0.52, 0.33, 0.18))    # estanteria
    tint("White.003", (0.90, 0.86, 0.78))    # marco de la ventana
    tint("White.004", (0.90, 0.86, 0.78))
    tint("DarkRed.001", ORANGE)              # borde de la alfombra
    tint("LightOrange", (0.86, 0.80, 0.70))  # campo de la alfombra
    tint("Wood", (0.50, 0.31, 0.17))
    tint("Wood_Dark", (0.34, 0.19, 0.10))
    tint("Wood_Light", (0.60, 0.40, 0.23))
    tint("Wood.001", (0.50, 0.31, 0.17))
    tint("Wood.002", (0.46, 0.28, 0.15))

    # libros y objetos de la estanteria: la sala tiene que parecer vivida
    book_mats = [
        flat("P2-book-a", (0.55, 0.14, 0.09), 0.7),
        flat("P2-book-b", (0.12, 0.28, 0.26), 0.7),
        flat("P2-book-c", (0.78, 0.52, 0.12), 0.7),
        flat("P2-book-d", (0.20, 0.20, 0.24), 0.7),
    ]
    shelf_x = 2.98
    for sv, (yy, zz) in enumerate(((2.95, 1.52), (2.55, 1.52), (2.95, 1.14))):
        for bi in range(3):
            box(f"P2-books-{sv}-{bi}", (0.16, 0.05 + 0.01 * bi, 0.20),
                (shelf_x, yy, zz - bi * 0.02), book_mats[(sv + bi) % 4])

    # --- lámpara colgante (la que se repara) --------------------------------
    lamp = append_house("Light_Ceiling1", (1.05, 0.75, 2.95), scale=0.70)
    lamp.name = "P2-lamp"
    box("P2-lamp-cord", (0.014, 0.014, 0.06), (1.05, 0.75, 2.93), m_dark)

    # Bombilla: esfera emisiva que se enciende en la animacion.
    bulb_mat = flat("P2-bulb-mat", (1.0, 0.95, 0.85), 0.3, emit=((1.0, 0.78, 0.45), 0.0))
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.045)
    me = bpy.data.meshes.new("P2-bulb-mesh")
    bm.to_mesh(me)
    bm.free()
    bulb_ob = bpy.data.objects.new("P2-bulb-glass", me)
    bulb_ob.location = (1.05, 0.75, 2.42)
    sc.collection.objects.link(bulb_ob)
    bulb_ob.data.materials.append(bulb_mat)

    # --- interruptor en la pared -------------------------------------------
    box("P2-switch-plate", (0.09, 0.02, 0.13), (0.55, 3.93, 1.18), m_cream)
    box("P2-switch", (0.045, 0.03, 0.055), (0.55, 3.91, 1.19), m_dark)

    # --- cuadros: dan vida a la pared del fondo -----------------------------
    frame = flat("P2-frame", (0.16, 0.09, 0.05), 0.6)
    art_a = flat("P2-art-a", (0.72, 0.33, 0.10), 0.65)
    art_b = flat("P2-art-b", (0.13, 0.28, 0.26), 0.65)
    for nm, x, z, w, h, mat in (
        ("P2-art-1", 0.18, 2.02, 0.50, 0.64, art_a),
        ("P2-art-2", -2.55, 2.05, 0.38, 0.48, art_b),
    ):
        box(nm + "-frame", (w + 0.05, 0.03, h + 0.05), (x, 3.92, z), frame)
        box(nm, (w, 0.035, h), (x, 3.90, z), mat)

    # --- escalerilla de tres peldaños --------------------------------------
    # Baja y compacta: deja ver el cuerpo y la lámpara sin cruzar la silueta.
    stool = bpy.data.objects.new("P2-stool", None)
    stool.location = (1.28, 1.02, 0)
    sc.collection.objects.link(stool)
    sx_w, sy_d = 0.62, 0.50
    for side_x in (-sx_w / 2 + 0.03, sx_w / 2 - 0.03):
        panel = box(f"P2-stool-panel{side_x:.2f}", (0.045, sy_d, 0.72),
                    (side_x, 0, 0.36), m_wood2)
        panel.parent = stool
    for i, z in enumerate((0.24, 0.48, 0.72)):
        tread = box(f"P2-stool-step{i}", (sx_w, sy_d - 0.06, 0.05), (0, 0, z), m_wood2)
        tread.parent = stool
    brace = box("P2-stool-brace", (sx_w + 0.02, 0.04, 0.04), (0, -sy_d / 2 + 0.03, 0.10), m_wood2)
    brace.parent = stool

    # --- caja de herramientas ----------------------------------------------
    tool = flat("P2-tool-red", ORANGE, 0.45)
    box("P2-toolbox", (0.34, 0.18, 0.16), (1.95, 0.72, 0.08), tool)
    box("P2-toolbox-handle", (0.16, 0.03, 0.03), (1.95, 0.72, 0.18), m_metal)

    # --- ventana: cielo emisivo (da aire de dia sin modelar el exterior) ---
    glass = bpy.data.materials.get("Glass")
    if glass and glass.use_nodes:
        nt = glass.node_tree
        nt.nodes.clear()
        out_node = nt.nodes.new("ShaderNodeOutputMaterial")
        sky = nt.nodes.new("ShaderNodeEmission")
        sky.inputs["Color"].default_value = (0.86, 0.93, 1.0, 1)
        sky.inputs["Strength"].default_value = 2.2
        nt.links.new(sky.outputs["Emission"], out_node.inputs["Surface"])
    awning = flat("P2-window-awning", (0.96, 0.90, 0.78), 0.8)
    box("P2-window-shade", (1.55, 0.02, 0.26), (-1.20, 3.90, 2.26), awning)

    # --- luces --------------------------------------------------------------
    # Luz de día por la ventana: un sol cálido + un rebote de ventana grande.
    sun_d = bpy.data.lights.new("P2-sun", "SUN")
    sun_d.energy = 4.2
    sun_d.angle = math.radians(8)
    sun_d.color = (1.0, 0.88, 0.72)
    sun = bpy.data.objects.new("P2-sun", sun_d)
    sun.location = (-2.2, 6.5, 4.4)
    sun.rotation_euler = (math.radians(58), 0, math.radians(160))
    sc.collection.objects.link(sun)

    win_d = bpy.data.lights.new("P2-winlight", "AREA")
    win_d.energy = 420
    win_d.size = 2.2
    win_d.shape = "RECTANGLE"
    win_d.size_y = 1.6
    win_d.color = (1.0, 0.93, 0.82)
    win = bpy.data.objects.new("P2-winlight", win_d)
    win.location = (-1.20, 3.80, 1.60)
    win.rotation_euler = (math.radians(-90), 0, 0)
    sc.collection.objects.link(win)

    ceiling_d = bpy.data.lights.new("P2-ceil", "AREA")
    ceiling_d.energy = 160
    ceiling_d.size = 4.5
    ceiling_d.color = (1.0, 0.95, 0.88)
    ceiling = bpy.data.objects.new("P2-ceil", ceiling_d)
    ceiling.location = (0.0, 1.0, 2.88)
    sc.collection.objects.link(ceiling)

    rim_d = bpy.data.lights.new("P2-rimlight", "AREA")
    rim_d.energy = 140
    rim_d.size = 3.0
    rim_d.color = (0.78, 0.86, 1.0)
    rim = bpy.data.objects.new("P2-rimlight", rim_d)
    rim.location = (2.4, -2.2, 2.2)
    rim.rotation_euler = (math.radians(62), 0, math.radians(135))
    sc.collection.objects.link(rim)

    bulb_d = bpy.data.lights.new("P2-bulb", "POINT")
    bulb_d.energy = 0.0
    bulb_d.color = (1.0, 0.70, 0.36)
    bulb_d.shadow_soft_size = 0.10
    bulb = bpy.data.objects.new("P2-bulb", bulb_d)
    bulb.location = (1.05, 0.75, 2.42)
    sc.collection.objects.link(bulb)

    world = bpy.data.worlds.new("P2-world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.22, 0.22, 0.26, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    sc.world = world

    # --- sombras suaves (FASE 4.6.4, --soft) -------------------------------
    # Fuentes más grandes = penumbra amplia, lectura cartoon. No cambia la
    # energía, solo el tamaño angular de cada fuente.
    if flag("--soft"):
        sun_d.angle = math.radians(14)
        win_d.size = 2.9
        win_d.size_y = 2.1
        ceiling_d.size = 5.6
        rim_d.size = 3.9
        bulb_d.shadow_soft_size = 0.16
        print("@@SOFT@@", "sombras suaves activadas")

    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print("@@SAVED@@", out)

    if preview:
        from servi import studio as S
        cam_d = bpy.data.cameras.new("P2-cam-preview")
        cam_d.lens = 20
        cam = bpy.data.objects.new("P2-cam-preview", cam_d)
        sc.collection.objects.link(cam)
        cam.location = (0.10, -3.60, 1.62)
        target = Vector((0.10, 1.60, 1.28))
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.camera = cam
        S.render_setup(engine="BLENDER_EEVEE", samples=48, res=(540, 960), view="AgX")
        S.render_still(preview)


main()
