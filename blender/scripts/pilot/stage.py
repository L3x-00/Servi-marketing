"""Escenario piloto: baño en reforma.

Todo procedural. La biblioteca `library/` tiene fichas y binarios, pero ningún
prop con licencia verificada sirve para un baño peruano de reforma; construir
cuatro volúmenes propios es más rápido y más honesto que forzar un asset ajeno.

Qué hace que se lea como un lugar y no como un plató vacío:

- azulejo con junta real (shader de ladrillo) en dos formatos: pared y zócalo;
- tubería de cobre con válvula de escuadra: el objeto del oficio;
- lavadero de pedestal, cubeta, caja de herramientas y trapo;
- polvo y marcas de obra en el piso;
- tres luces: ventana fría de contra, clave cálida y práctico ámbar.

El logo no aparece en el escenario. La placa del pecho queda limpia.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
for p in (HERE, SCRIPTS):
    if p not in sys.path:
        sys.path.insert(0, p)

from servi import materials as M  # noqa: E402
from servi import meshkit as mk  # noqa: E402


# --------------------------------------------------------------------------- #
# shaders del set
# --------------------------------------------------------------------------- #
def _principled(mat):
    for n in mat.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            return n
    return None


def tile_material(name, tile="#E8E2D6", grout="#9A9388", scale=1.0,
                  mortar=0.006, rough=0.28, variation=0.06):
    mat = M.pbr(name, tile, rough=rough, spec=0.55)
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = _principled(mat)
    coord = nodes.new("ShaderNodeTexCoord")
    coord.location = (-1100, -200)
    mapping = nodes.new("ShaderNodeMapping")
    mapping.location = (-920, -200)
    mapping.inputs["Scale"].default_value = (scale, scale, scale)
    links.new(coord.outputs["Object"], mapping.inputs["Vector"])

    brick = nodes.new("ShaderNodeTexBrick")
    brick.location = (-700, -200)
    brick.offset = 0.0
    brick.squash = 1.0
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = mortar
    brick.inputs["Mortar Smooth"].default_value = 0.25
    brick.inputs["Bias"].default_value = 0.0
    brick.inputs["Brick Width"].default_value = 0.30
    brick.inputs["Row Height"].default_value = 0.30
    rgb = M._srgb(tile)
    gr = M._srgb(grout)
    brick.inputs["Color1"].default_value = (*rgb, 1)
    brick.inputs["Color2"].default_value = (rgb[0] * (1 - variation),
                                           rgb[1] * (1 - variation),
                                           rgb[2] * (1 - variation), 1)
    brick.inputs["Mortar"].default_value = (*gr, 1)
    links.new(mapping.outputs["Vector"], brick.inputs["Vector"])

    links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    # la junta queda mas rugosa y mas hundida
    bump = nodes.new("ShaderNodeBump")
    bump.location = (-380, -420)
    bump.inputs["Strength"].default_value = 0.55
    bump.inputs["Distance"].default_value = 0.0016
    links.new(brick.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    rough_mix = nodes.new("ShaderNodeMixRGB")
    rough_mix.location = (-380, -160)
    rough_mix.inputs["Color1"].default_value = (rough, rough, rough, 1)
    rough_mix.inputs["Color2"].default_value = (0.85, 0.85, 0.85, 1)
    links.new(brick.outputs["Fac"], rough_mix.inputs["Fac"])
    links.new(rough_mix.outputs["Color"], bsdf.inputs["Roughness"])
    return mat


def concrete_material(name, base="#8C8579"):
    mat = M.pbr(name, base, rough=0.86, spec=0.3)
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = _principled(mat)
    coord = nodes.new("ShaderNodeTexCoord")
    coord.location = (-900, -300)
    noise = nodes.new("ShaderNodeTexNoise")
    noise.location = (-700, -300)
    noise.inputs["Scale"].default_value = 26.0
    noise.inputs["Detail"].default_value = 8.0
    links.new(coord.outputs["Object"], noise.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.location = (-480, -300)
    a = M._srgb(base)
    b = tuple(c * 0.80 for c in a)
    ramp.color_ramp.elements[0].color = (*b, 1)
    ramp.color_ramp.elements[1].color = (*a, 1)
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nodes.new("ShaderNodeBump")
    bump.location = (-300, -520)
    bump.inputs["Strength"].default_value = 0.18
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def metal_material(name, base="#C9CDD0", rough=0.22):
    mat = M.pbr(name, base, rough=rough, metal=1.0, spec=0.9)
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = _principled(mat)
    coord = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.location = (-600, -400)
    noise.inputs["Scale"].default_value = 180.0
    links.new(coord.outputs["Object"], noise.inputs["Vector"])
    bump = nodes.new("ShaderNodeBump")
    bump.location = (-350, -400)
    bump.inputs["Strength"].default_value = 0.08
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def ceramic_material(name, base="#F4F1EA"):
    return M.pbr(name, base, rough=0.14, spec=0.7, coat=0.4)


# --------------------------------------------------------------------------- #
# geometria
# --------------------------------------------------------------------------- #
def plane(name, x0, x1, y0, y1, z, mat, subdiv=1):
    bm = bmesh.new()
    v = [bm.verts.new((x0, y0, z)), bm.verts.new((x1, y0, z)),
         bm.verts.new((x1, y1, z)), bm.verts.new((x0, y1, z))]
    bm.faces.new(v)
    if subdiv > 1:
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=subdiv - 1,
                                  use_grid_fill=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mk.new_object(name, bm, material=mat)


def wall(name, x0, x1, z0, z1, y, mat, thickness=0.10, rot_z=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= (x1 - x0)
        v.co.y *= thickness
        v.co.z *= (z1 - z0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mk.new_object(name, bm, material=mat)
    ob.location = ((x0 + x1) / 2, y, (z0 + z1) / 2)
    ob.rotation_euler = (0, 0, rot_z)
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    # UV de objeto para que el azulejo no se estire en paredes largas
    return ob


def pipe(name, points, radius, mat, ring=True):
    ob = mk.sweep(name, points, [radius] * len(points), n=16, e=2.0,
                  material=mat, cap_start="ngon", cap_end="ngon")
    parts = [ob]
    if ring:
        for i, p in enumerate(points[1:-1], start=1):
            parts.append(mk.torus(f"{name}_abrazadera{i}", p, major=radius * 1.30,
                                  minor=radius * 0.30, seg_major=20, seg_minor=7,
                                  axis="Z", material=mat))
    return mk.join(parts, name)


def valve(name, center, mat_steel, rot_z=0.0):
    """Válvula de escuadra con volante.

    Se modela en el origen y se coloca después con una matriz: así se puede
    girar el volante hacia el personaje sin recalcular cada pieza a mano.
    """
    c = Vector((0, 0, 0))
    parts = []
    parts.append(mk.ellipsoid(f"{name}_cuerpo", tuple(c), (0.032, 0.032, 0.042),
                              material=mat_steel))
    parts.append(mk.sweep(f"{name}_volante",
                          [(c.x, c.y - 0.045, c.z + 0.055),
                           (c.x, c.y - 0.055, c.z + 0.075)],
                          [0.016, 0.016], material=mat_steel))
    parts.append(mk.torus(f"{name}_aro",
                          (c.x, c.y - 0.060, c.z + 0.082),
                          major=0.042, minor=0.006, seg_major=28, seg_minor=8,
                          axis="Y", material=mat_steel))
    for i in range(4):
        a = math.pi / 2 * i
        parts.append(mk.rounded_box(
            f"{name}_rayo{i}", (c.x + math.cos(a) * 0.021,
                                c.y - 0.060,
                                c.z + 0.082 + math.sin(a) * 0.021),
            (0.040, 0.008, 0.008), radius=0.003,
            rot=Matrix.Rotation(a, 3, "Y"), material=mat_steel))
    ob = mk.join(parts, name)
    ob.matrix_world = (Matrix.Translation(Vector(center))
                       @ Matrix.Rotation(rot_z, 4, "Z"))
    return ob


def basin(name, center, mat_ceramic, mat_metal, mat_cab):
    """Lavadero de pedestal con grifería."""
    x, y, z = center
    parts = []
    # pedestal
    parts.append(mk.sweep(f"{name}_pie",
                          [(x, y, z), (x, y, z + 0.62)],
                          [(0.105, 0.105), (0.150, 0.150)], n=20,
                          material=mat_ceramic, cap_start="ngon", cap_end="ngon"))
    # cubeta
    parts.append(mk.ellipsoid(f"{name}_cubeta", (x, y, z + 0.70),
                              (0.255, 0.205, 0.115), material=mat_ceramic))
    parts.append(mk.ellipsoid(f"{name}_hueco", (x, y + 0.02, z + 0.745),
                              (0.205, 0.160, 0.085), material=mat_ceramic))
    # grifo
    parts.append(mk.sweep(f"{name}_grifo",
                          [(x, y + 0.19, z + 0.745), (x, y + 0.19, z + 0.90),
                           (x, y + 0.10, z + 0.925), (x, y + 0.075, z + 0.885)],
                          [0.018, 0.018, 0.016, 0.014], n=14,
                          material=mat_metal))
    parts.append(mk.torus(f"{name}_basegrifo", (x, y + 0.19, z + 0.752),
                          major=0.030, minor=0.010, axis="Z", material=mat_metal))
    return mk.join(parts, name)


def bucket(name, center, mat_metal):
    x, y, z = center
    ob = mk.sweep(f"{name}", [(x, y, z), (x, y, z + 0.30)],
                  [(0.115, 0.115), (0.150, 0.150)], n=22,
                  material=mat_metal, cap_start="ngon", cap_end="none")
    m = ob.modifiers.new("Solidify", "SOLIDIFY")
    m.thickness = 0.004
    m.offset = -1.0
    return ob


def cloth(name, center, size, mat, rot=0.0):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=8, y_segments=8, size=0.5)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z += 0.012 * math.sin(v.co.x * 26.0) * math.cos(v.co.y * 22.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mk.new_object(name, bm, material=mat)
    ob.location = center
    ob.rotation_euler = (0, 0, rot)
    return ob


# --------------------------------------------------------------------------- #
# luces del set
# --------------------------------------------------------------------------- #
def _area(name, loc, target, power, size, color, shape="RECTANGLE", size_y=None):
    d = bpy.data.lights.new(name, "AREA")
    d.energy = power
    d.color = color
    d.shape = shape
    d.size = size
    if size_y:
        d.size_y = size_y
    ob = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    d_vec = Vector(target) - Vector(loc)
    ob.rotation_euler = d_vec.to_track_quat("-Z", "Y").to_euler()
    return ob


def build():
    lib = {}
    lib["tile"] = tile_material("SET_Azulejo", "#E6DFD2", "#9C9488", scale=1.0)
    lib["tile_dark"] = tile_material("SET_Zocalo", "#3E3A34", "#2A2724",
                                     scale=1.6, rough=0.35)
    lib["floor"] = concrete_material("SET_Piso", "#7E766A")
    lib["chrome"] = metal_material("SET_Cromo", "#CFD4D6", 0.16)
    lib["steel"] = metal_material("SET_Acero", "#9BA1A4", 0.32)
    lib["copper"] = metal_material("SET_Cobre", "#B4703A", 0.28)
    lib["ceramic"] = ceramic_material("SET_Ceramica")
    lib["paint"] = M.pbr("SET_Pintura", "#D9D2C4", rough=0.72, spec=0.35)
    lib["wood"] = M.pbr("SET_Madera", "#5A4633", rough=0.68, spec=0.32,
                        bump="grain", bump_strength=0.35, bump_scale=60.0)
    lib["rag"] = M.pbr("SET_Trapo", "#C9BFA8", rough=0.92,
                       bump="weave", bump_strength=0.4, bump_scale=380.0)

    objs = []
    # piso
    objs.append(plane("SET_Piso", -4.0, 4.0, -4.0, 4.0, 0.0, lib["floor"], subdiv=6))

    # pared del fondo (detras del personaje, +Y)
    objs.append(wall("SET_ParedFondo", -3.4, 3.4, 0.0, 2.9, 1.60, lib["tile"]))
    objs.append(wall("SET_ZocaloFondo", -3.4, 3.4, 0.0, 0.14, 1.545,
                     lib["tile_dark"], thickness=0.025))

    # pared de trabajo a la DERECHA del personaje (-X): su normal mira a +X,
    # asi la camara (que trabaja desde +X) nunca queda detras de ella
    work = mk.rounded_box("SET_ParedTrabajo", (-0.545, -0.28, 1.20),
                          (0.09, 2.10, 2.42), radius=0.010, segments=2,
                          material=lib["tile"])
    objs.append(work)
    skirting = mk.rounded_box("SET_ZocaloTrabajo", (-0.492, -0.28, 0.07),
                              (0.022, 2.10, 0.14), radius=0.006, segments=2,
                              material=lib["tile_dark"])
    objs.append(skirting)

    # tuberia de cobre: sube por la pared y remata en la valvula, a la altura
    # de trabajo (1,06 m) para que el brazo no tenga que estirarse del todo
    pts = [(-0.440, -0.260, 0.02), (-0.440, -0.260, 1.010),
           (-0.400, -0.260, 1.055), (-0.362, -0.260, 1.058)]
    objs.append(pipe("SET_Tuberia", pts, 0.016, lib["copper"]))
    # el volante gira hacia el personaje (+X)
    objs.append(valve("SET_Valvula", (-0.360, -0.260, 1.058), lib["steel"],
                      rot_z=math.radians(90.0)))

    # lavadero al fondo a la derecha: da profundidad sin estorbar los planos
    objs.append(basin("SET_Lavadero", (0.98, 1.02, 0.0), lib["ceramic"],
                      lib["chrome"], lib["wood"]))
    objs.append(bucket("SET_Cubeta", (0.66, 0.30, 0.0), lib["steel"]))
    objs.append(cloth("SET_Trapo", (-0.36, -0.46, 0.015), (0.26, 0.20),
                      lib["rag"], rot=0.65))
    # caja de herramientas en el suelo, fuera del plano cerrado
    box = mk.rounded_box("SET_Caja", (0.62, 0.62, 0.10), (0.44, 0.22, 0.19),
                         radius=0.010, segments=3, material=lib["steel"])
    objs.append(box)
    objs.append(mk.torus("SET_CajaAsa", (0.62, 0.62, 0.215), major=0.070,
                         minor=0.008, axis="X", material=lib["steel"]))
    return lib, objs


def lights():
    obs = []
    # clave suave frontal-alta: envuelve la cara sin quemar la frente
    obs.append(_area("SET_Key", (-0.25, -2.30, 2.95), (-0.10, 0.0, 1.15), 620,
                     1.8, (1.0, 0.91, 0.80), size_y=2.1))
    # relleno frio desde la izquierda de camara: separa el hombro del fondo
    obs.append(_area("SET_Fill", (2.30, -0.90, 1.55), (0.0, 0.0, 1.15), 110,
                     2.2, (0.74, 0.84, 1.0), size_y=1.6))
    # contraluz ambar sobre la pared de trabajo
    obs.append(_area("SET_Rim", (1.35, 1.55, 2.30), (-0.3, 0.2, 1.25), 380,
                     1.1, (1.0, 0.68, 0.34), size_y=1.9))
    # practico calido que calienta el azulejo del fondo
    obs.append(_area("SET_Practical", (-1.10, 0.95, 1.95), (-0.5, 0.9, 1.0), 150,
                     0.6, (1.0, 0.66, 0.30)))
    return obs


def world():
    w = bpy.data.worlds.get("SET_World") or bpy.data.worlds.new("SET_World")
    bpy.context.scene.world = w
    if w.node_tree is None:
        w.use_nodes = True
    bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs["Color"].default_value = (*M._srgb("#100D0A"), 1)
        bg.inputs["Strength"].default_value = 0.35
    return w
