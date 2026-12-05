"""Materiales de Mateo: piel, ojos y (mas adelante) pelo.

Sin texturas de imagen: todo es procedural y editable en el .blend. Las zonas
del rostro (labios, cuencas, barba) se definen con mascaras geometricas en
coordenadas de objeto, que es estable aunque se reescupa la malla.

Uso:
    blender -b mateo_02_shaped.blend -P blender/scripts/mateo/materials.py -- \
        --out mateo_03_material.blend
"""
import argparse
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import masks as MK  # noqa: E402
import sculpt as SC  # noqa: E402

BODY = "GEO-Mateo"
EYES = ("GEO-Mateo_eye.L", "GEO-Mateo_eye.R")

# tono base: moreno calido de trabajador peruano, sin rojez de quemadura
SKIN = (0.082, 0.036, 0.020)
SKIN_LIGHT = (0.097, 0.045, 0.026)
AREOLA = (0.058, 0.024, 0.016)
NIPPLE = (0.040, 0.016, 0.012)
NAVEL = (0.026, 0.012, 0.009)
LIPS = (0.052, 0.021, 0.015)
CHEEK = (0.104, 0.043, 0.026)
STUBBLE = (0.046, 0.023, 0.014)
SOCKET = (0.048, 0.019, 0.011)
HAIR = (0.012, 0.010, 0.009)
MOUTH = (0.018, 0.009, 0.007)


def parse():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    return p.parse_args(argv)


# --------------------------------------------------------------------------- #
# utilidades de nodos
# --------------------------------------------------------------------------- #
class NB:
    def __init__(self, mat):
        self.nt = mat.node_tree
        self.nt.nodes.clear()
        self.bsdf = self.nt.nodes.new("ShaderNodeBsdfPrincipled")
        self.bsdf.location = (600, 0)
        self.out = self.nt.nodes.new("ShaderNodeOutputMaterial")
        self.out.location = (900, 0)
        self.nt.links.new(self.bsdf.outputs["BSDF"], self.out.inputs["Surface"])

    def node(self, kind, loc=(0, 0), **props):
        n = self.nt.nodes.new(kind)
        n.location = loc
        for k, v in props.items():
            setattr(n, k, v)
        return n

    def link(self, a, b):
        self.nt.links.new(a, b)

    def math(self, op, a, b=None, loc=(0, 0), clamp=False):
        n = self.node("ShaderNodeMath", loc, operation=op, use_clamp=clamp)
        self._feed(n.inputs[0], a)
        if b is not None:
            self._feed(n.inputs[1], b)
        return n.outputs[0]

    def _feed(self, socket, value):
        if isinstance(value, (int, float)):
            socket.default_value = float(value)
        elif isinstance(value, tuple):
            socket.default_value = value
        else:
            self.link(value, socket)

    def maprange(self, value, fmin, fmax, tmin=0.0, tmax=1.0, loc=(0, 0)):
        n = self.node("ShaderNodeMapRange", loc)
        n.interpolation_type = "SMOOTHSTEP"
        n.clamp = True
        self._feed(n.inputs["Value"], value)
        n.inputs["From Min"].default_value = fmin
        n.inputs["From Max"].default_value = fmax
        n.inputs["To Min"].default_value = tmin
        n.inputs["To Max"].default_value = tmax
        return n.outputs["Result"]

    def mix(self, fac, a, b, loc=(0, 0)):
        n = self.node("ShaderNodeMix", loc, data_type="RGBA")
        self._feed(n.inputs[0], fac)
        for sock, val in ((n.inputs[6], a), (n.inputs[7], b)):
            if isinstance(val, tuple):
                sock.default_value = (*val, 1.0) if len(val) == 3 else val
            else:
                self._feed(sock, val)
        return n.outputs[2]

    def mixf(self, fac, a, b, loc=(0, 0)):
        """Mezcla escalar (ShaderNodeMix en modo FLOAT)."""
        n = self.node("ShaderNodeMix", loc, data_type="FLOAT")
        self._feed(n.inputs[0], fac)
        self._feed(n.inputs[2], a)
        self._feed(n.inputs[3], b)
        return n.outputs[0]

    def sep(self, vec, loc=(0, 0)):
        n = self.node("ShaderNodeSeparateXYZ", loc)
        self.link(vec, n.inputs[0])
        return n.outputs

    def attr(self, name, loc=(0, 0)):
        """Atributo de vertice (FLOAT) escrito por masks.py."""
        n = self.node("ShaderNodeAttribute", loc, attribute_name=name,
                      attribute_type="GEOMETRY")
        return n.outputs["Fac"]
def obj_coords(nb):
    tc = nb.node("ShaderNodeTexCoord", (-1400, 0))
    return nb.sep(tc.outputs["Object"], (-1200, 0))


# --------------------------------------------------------------------------- #
# piel
# --------------------------------------------------------------------------- #
def skin(ob, L, k=1.0):
    mat = bpy.data.materials.get("MAT-Mateo_skin") or bpy.data.materials.new("MAT-Mateo_skin")
    mat.use_nodes = True
    nb = NB(mat)
    b = nb.bsdf
    x, y, z = obj_coords(nb)
    absx = nb.math("ABSOLUTE", x, loc=(-1050, 200))

    ey = L["eye"].z
    cy = L["chin"].z
    ex = L["eye_gap"]
    # la linea de la boca no es el punto medio nariz-menton: esta ~42 mm
    # sobre el menton. Con la formula anterior los labios quedaban sin mascara.
    mouth = cy + 0.042 * k

    # --- labios -----------------------------------------------------------
    mz = nb.maprange(nb.math("ABSOLUTE", nb.math("SUBTRACT", z, mouth, loc=(-900, 300)),
                             loc=(-800, 300)), 0.0055 * k, 0.0100 * k, 1.0, 0.0, (-700, 300))
    mx = nb.maprange(absx, 0.020 * k, 0.0310 * k, 1.0, 0.0, (-700, 180))
    my = nb.maprange(y, -0.040 * k, -0.074 * k, 0.0, 1.0, (-700, 60))
    lip = nb.math("MULTIPLY", nb.math("MULTIPLY", mz, mx, loc=(-560, 250)),
                  my, loc=(-420, 250))

    # linea de la boca: sin ella los labios no se leen aunque esten modelados
    seam_z = nb.maprange(nb.math("ABSOLUTE", nb.math("SUBTRACT", z, mouth, loc=(-900, 200)),
                                 loc=(-800, 200)), 0.0024 * k, 0.0055 * k, 1.0, 0.0, (-700, 200))
    seam_x = nb.maprange(absx, 0.030 * k, 0.036 * k, 1.0, 0.0, (-700, 80))
    seam = nb.math("MULTIPLY", nb.math("MULTIPLY", seam_z, seam_x, loc=(-560, 160)),
                   my, loc=(-420, 160))

    # --- cuencas / parpados ------------------------------------------------
    dx = nb.math("ABSOLUTE", nb.math("SUBTRACT", absx, ex, loc=(-900, 40)), loc=(-800, 40))
    dz = nb.math("SUBTRACT", z, ey + 0.004 * k, loc=(-900, -60))
    dr = nb.math("SQRT", nb.math("ADD",
                                 nb.math("POWER", nb.math("DIVIDE", dx, 0.040 * k, loc=(-700, 90)),
                                         2.0, loc=(-600, 90)),
                                 nb.math("POWER", nb.math("DIVIDE", dz, 0.031 * k, loc=(-700, -60)),
                                         2.0, loc=(-600, -60)),
                                 loc=(-500, 0)), loc=(-420, 0))
    socket = nb.maprange(dr, 1.30, 0.55, 0.0, 1.0, (-320, 0))

    # --- barba y cuero cabelludo ------------------------------------------
    # el mismo campo que usan los mechones (masks.py): nada de pintar por caras
    beard = nb.attr("beard_w", (-700, -300))
    hair_w = nb.attr("hair_w", (-700, 700))

    # --- color -------------------------------------------------------------
    noise = nb.node("ShaderNodeTexNoise", (-900, 400))
    noise.inputs["Scale"].default_value = 150.0
    noise.inputs["Detail"].default_value = 3.0
    noise.inputs["Roughness"].default_value = 0.45
    nb.link(nb.node("ShaderNodeTexCoord", (-1100, 400)).outputs["Object"], noise.inputs["Vector"])
    mottle = nb.maprange(noise.outputs["Fac"], 0.34, 0.66, 0.0, 1.0, (-620, 400))
    base = nb.mix(nb.math("MULTIPLY", mottle, 0.10, loc=(-460, 400)), SKIN, SKIN_LIGHT,
                  (-300, 420))
    # --- zonas calientes: mejilla, nariz y oreja. La piel de un solo tono se
    # lee como plastico por muy buena que sea la geometria.
    def blob(cx, cy, cz, r, sx=None):
        parts = []
        for comp, c in ((sx if sx is not None else x, cx), (y, cy), (z, cz)):
            delta = nb.math("SUBTRACT", comp, c)
            parts.append(nb.math("MULTIPLY", delta, delta))
        dist = nb.math("SQRT", nb.math("ADD", nb.math("ADD", parts[0], parts[1]), parts[2]))
        return nb.maprange(dist, r, r * 0.15, 0.0, 1.0)

    warm = nb.math("MULTIPLY", blob(0.055, -0.072, ey - 0.048, 0.050, absx), 0.55, loc=(-560, 900))
    warm = nb.math("MAXIMUM", warm,
                   nb.math("MULTIPLY", blob(0.0, -0.116, ey - 0.030, 0.026, absx), 0.42), loc=(-420, 900))
    warm = nb.math("MAXIMUM", warm,
                   nb.math("MULTIPLY", blob(0.090, 0.012, ey - 0.004, 0.026, absx), 0.20), loc=(-420, 820))
    base = nb.mix(warm, base, CHEEK, (-120, 600))

    base = nb.mix(nb.math("MULTIPLY", socket, 0.55, loc=(-200, 120)), base, SOCKET, (-120, 380))

    # --- pezon y ombligo ------------------------------------------------
    # La malla mide 9 mm por cara en el pecho: modelar el pezon daria un
    # bulto blando, no un pezon. El color, en cambio, es lo que se lee a la
    # distancia de campana.
    base = nb.mix(nb.math("MULTIPLY", blob(0.083, -0.079, 1.305, 0.017, absx), 0.85,
                          loc=(-160, 940)), base, AREOLA, (0, 900))
    base = nb.mix(nb.math("MULTIPLY", blob(0.083, -0.079, 1.305, 0.0055, absx), 0.80,
                          loc=(-160, 900)), base, NIPPLE, (0, 820))
    base = nb.mix(nb.math("MULTIPLY", blob(0.0, -0.108, 1.1305, 0.0085, absx), 0.85,
                          loc=(-160, 860)), base, NAVEL, (0, 740))

    base = nb.mix(nb.math("MULTIPLY", beard, 0.34, loc=(-160, -300)), base, STUBBLE, (40, 380))
    base = nb.mix(nb.math("MULTIPLY", lip, 0.92, loc=(-280, 260)), base, LIPS, (200, 380))
    base = nb.mix(nb.math("MULTIPLY", seam, 0.80, loc=(-280, 200)), base, MOUTH, (320, 380))
    base = nb.mix(hair_w, base, HAIR, (240, 700))
    nb.link(base, b.inputs["Base Color"])

    # --- superficie --------------------------------------------------------
    rough = nb.maprange(noise.outputs["Fac"], 0.25, 0.75, 0.545, 0.615, (-620, 620))
    rough = nb.mixf(nb.math("MULTIPLY", lip, 0.60, loc=(-500, 560)), rough, 0.66, (-360, 620))
    nb.link(rough, b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.16
    # el cuero con pelo no dispersa luz: si no, el negro se vuelve gris
    sub = nb.math("MULTIPLY", nb.math("SUBTRACT", 1.0, hair_w, loc=(-420, -700)), 0.10,
                  loc=(-280, -700))
    # el labio es fino: con dispersion se ilumina y pierde color
    sub = nb.math("MULTIPLY", sub,
                  nb.math("SUBTRACT", 1.0, nb.math("MULTIPLY", lip, 0.80, loc=(-420, -600)),
                          loc=(-300, -600)), loc=(-160, -650))
    nb.link(sub, b.inputs["Subsurface Weight"])
    b.inputs["Subsurface Radius"].default_value = (0.9, 0.28, 0.12)
    b.inputs["Subsurface Scale"].default_value = 0.009
    b.inputs["Coat Weight"].default_value = 0.0
    b.inputs["Sheen Weight"].default_value = 0.0

    # poros: dos escalas de bump
    pores = nb.node("ShaderNodeTexNoise", (-700, 820))
    pores.inputs["Scale"].default_value = 420.0
    pores.inputs["Detail"].default_value = 2.0
    nb.link(nb.node("ShaderNodeTexCoord", (-900, 820)).outputs["Object"], pores.inputs["Vector"])
    bump = nb.node("ShaderNodeBump", (300, 780))
    bump.inputs["Strength"].default_value = 0.05
    bump.inputs["Distance"].default_value = 0.00007
    nb.link(pores.outputs["Fac"], bump.inputs["Height"])
    skin_noise = nb.node("ShaderNodeTexNoise", (-700, 640))
    skin_noise.inputs["Scale"].default_value = 65.0
    skin_noise.inputs["Detail"].default_value = 3.0
    nb.link(nb.node("ShaderNodeTexCoord", (-900, 640)).outputs["Object"], skin_noise.inputs["Vector"])
    bump2 = nb.node("ShaderNodeBump", (450, 780))
    bump2.inputs["Strength"].default_value = 0.10
    bump2.inputs["Distance"].default_value = 0.0006
    nb.link(skin_noise.outputs["Fac"], bump2.inputs["Height"])
    nb.link(bump.outputs["Normal"], bump2.inputs["Normal"])
    nb.link(bump2.outputs["Normal"], b.inputs["Normal"])

    mat.diffuse_color = (*SKIN, 1.0)
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    return mat


# --------------------------------------------------------------------------- #
# ojos
# --------------------------------------------------------------------------- #
def eyes(objs):
    made = []
    for ob in objs:
        mat = bpy.data.materials.get("MAT-Mateo_eye") or bpy.data.materials.new("MAT-Mateo_eye")
        if not mat.get("built"):
            mat.use_nodes = True
            nb = NB(mat)
            b = nb.bsdf
            tc = nb.node("ShaderNodeTexCoord", (-1200, 0))
            gen = nb.sep(tc.outputs["Generated"], (-1000, 0))
            # distancia al eje frontal del globo (plano XZ)
            r = nb.math("SQRT", nb.math("ADD",
                        nb.math("POWER", nb.math("SUBTRACT", gen[0], 0.5, loc=(-820, 120)), 2.0, (-720, 120)),
                        nb.math("POWER", nb.math("SUBTRACT", gen[2], 0.5, loc=(-820, -60)), 2.0, (-720, -60)),
                        loc=(-620, 40)), loc=(-520, 40))
            ramp = nb.node("ShaderNodeValToRGB", (-380, 60))
            cr = ramp.color_ramp
            cr.interpolation = "LINEAR"
            stops = [(0.000, (0.004, 0.004, 0.004, 1)),
                     (0.072, (0.009, 0.007, 0.006, 1)),
                     (0.086, (0.034, 0.019, 0.010, 1)),
                     (0.150, (0.028, 0.015, 0.008, 1)),
                     (0.196, (0.020, 0.011, 0.006, 1)),
                     (0.208, (0.007, 0.004, 0.003, 1)),
                     (0.216, (0.012, 0.009, 0.007, 1)),
                     (0.232, (0.055, 0.045, 0.036, 1)),
                     (0.260, (0.034, 0.026, 0.020, 1)),
                     (1.000, (0.022, 0.016, 0.012, 1))]
            cr.elements.remove(cr.elements[1])
            first = cr.elements[0]
            first.position = stops[0][0]
            first.color = stops[0][1]
            for pos, col in stops[1:]:
                e = cr.elements.new(pos)
                e.color = col
            nb.link(r, ramp.inputs["Fac"])

            # venas y variacion del iris
            noise = nb.node("ShaderNodeTexNoise", (-560, 320))
            noise.inputs["Scale"].default_value = 90.0
            noise.inputs["Detail"].default_value = 5.0
            nb.link(tc.outputs["Object"], noise.inputs["Vector"])
            iris_var = nb.maprange(noise.outputs["Fac"], 0.42, 0.62, 0.85, 1.15, (-360, 320))
            hue = nb.node("ShaderNodeHueSaturation", (-120, 60))
            nb.link(ramp.outputs["Color"], hue.inputs["Color"])
            nb.link(iris_var, hue.inputs["Value"])
            hue.inputs["Saturation"].default_value = 1.05
            nb.link(hue.outputs["Color"], b.inputs["Base Color"])
            b.inputs["Roughness"].default_value = 0.55
            b.inputs["Specular IOR Level"].default_value = 0.035
            b.inputs["Coat Weight"].default_value = 0.0
            b.inputs["Coat Roughness"].default_value = 0.22
            b.inputs["IOR"].default_value = 1.42
            mat["built"] = True
            mat.diffuse_color = (0.55, 0.45, 0.38, 1.0)
        ob.data.materials.clear()
        ob.data.materials.append(mat)
        made.append(mat)
    return made


def hair_material(name, dark, light, grey=0.0, rough=0.30, spec=0.10):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (400, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-800, 0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.location = (-600, 0)
    noise.inputs["Scale"].default_value = 55.0
    noise.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (-380, 0)
    cr = ramp.color_ramp
    cr.elements[0].position = 0.42
    cr.elements[0].color = (*dark, 1)
    cr.elements[1].position = 0.62
    cr.elements[1].color = (*light, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    col = ramp.outputs["Color"]
    if grey > 0.0:
        n2 = nt.nodes.new("ShaderNodeTexNoise")
        n2.location = (-600, 320)
        n2.inputs["Scale"].default_value = 9.0
        n2.inputs["Detail"].default_value = 2.0
        nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
        mask = nt.nodes.new("ShaderNodeMapRange")
        mask.location = (-380, 320)
        mask.interpolation_type = "SMOOTHSTEP"
        mask.inputs["From Min"].default_value = 0.48
        mask.inputs["From Max"].default_value = 0.66
        mask.inputs["To Max"].default_value = grey
        nt.links.new(n2.outputs["Fac"], mask.inputs["Value"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.location = (-140, 0)
        nt.links.new(mask.outputs["Result"], mix.inputs[0])
        nt.links.new(col, mix.inputs[6])
        mix.inputs[7].default_value = (0.30, 0.29, 0.28, 1.0)
        col = mix.outputs[2]
    nt.links.new(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = spec
    mat.use_fake_user = True
    mat.diffuse_color = (*dark, 1)
    return mat


def fit_eyes(objs):
    """Un globo ocular demasiado grande asoma por debajo del parpado y lee a
    canica. Se achica 3,5 % y se mete 0,9 mm, que es lo que hace el parpado."""
    for ob in objs:
        if ob.get("fitted"):
            continue
        mw = ob.matrix_world
        inv = mw.inverted()
        c = sum((mw @ v.co for v in ob.data.vertices), Vector()) / len(ob.data.vertices)
        for v in ob.data.vertices:
            p = c + (mw @ v.co - c) * 0.955 + Vector((0, 0.0018, 0))
            v.co = inv @ p
        ob.data.update()
        ob["fitted"] = True
        print(f"ojo ajustado: {ob.name}")


def main():
    a = parse()
    body = bpy.data.objects[BODY]
    eye_objs = [bpy.data.objects[n] for n in EYES]
    fit_eyes(eye_objs)
    L = SC.landmarks(body, eye_objs)
    k = float(body.get("head_k", 1.0))
    MK.write(body, L)
    skin(body, L, k)
    eyes(eye_objs)
    hair_material("MAT-Mateo_hair", (0.008, 0.006, 0.005),
                  (0.020, 0.016, 0.013), grey=0.0, rough=0.72, spec=0.05)
    hair_material("MAT-Mateo_hair_grey", (0.055, 0.050, 0.046),
                  (0.085, 0.079, 0.073), grey=0.0, rough=0.72, spec=0.05)
    hair_material("MAT-Mateo_beard", (0.010, 0.008, 0.006),
                  (0.024, 0.019, 0.015), grey=0.0, rough=0.74, spec=0.04)
    hair_material("MAT-Mateo_brow", (0.019, 0.013, 0.009),
                  (0.038, 0.026, 0.017), grey=0.0, rough=0.74, spec=0.03)
    print(f"piel: {len(body.data.materials)} slot, ojos: {len(eye_objs)}")
    out = os.path.abspath(a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print(f"@@SAVED@@ {out}")


main()

