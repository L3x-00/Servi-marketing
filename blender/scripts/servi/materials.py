"""Materiales PBR para EEVEE, con detalle procedural y color de viewport.

Dos capas en cada material:

1. **Valores PBR** (base, metálico, rugosidad): lo único que sobrevive al GLB.
   Es lo que verá React Three Fiber, así que tiene que estar bien por sí solo.
2. **Detalle procedural** (bump de trama, manchas de uso): aporta en el render
   de Blender y no se exporta. Nunca sustituye al valor base: si el GLB pierde
   el bump, el material sigue siendo correcto.

El color de viewport (`diffuse_color`) se iguala al base para que los contact
sheets de `blender-asset-qa` en modo `material` se lean.
"""
import bpy

SKIN = "#D9A277"
SKIN_SHADOW = "#C08457"
POLO = "#4E7FA6"
POLO_DARK = "#2A4C66"
PANTS = "#2F3A45"
CAP = "#3C6989"
LEATHER = "#6B4A2F"
RUBBER = "#1C1B1A"
STEEL = "#B9BFC4"
HAIR = "#171412"
CREAM = "#FAF7F2"


def _srgb(hex_color):
    h = hex_color.lstrip("#")
    v = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(c ** 2.2 for c in v)


def _set(bsdf, key, value):
    s = bsdf.inputs.get(key)
    if s is not None:
        try:
            s.default_value = value
        except (TypeError, ValueError):
            pass


def _new(name):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    if m.node_tree is None:  # Blender < 5
        try:
            m.use_nodes = True
        except AttributeError:
            pass
    # Las piezas faciales (boca, párpados, pestañas) son superficies abiertas:
    # si el descarte de caras traseras queda activo, desaparecen según cómo
    # caiga el winding. Nunca conviene en este proyecto.
    try:
        m.use_backface_culling = False
    except AttributeError:
        pass
    return m


def _bsdf(mat):
    for n in mat.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            return n
    return None


def pbr(name, base, rough=0.6, metal=0.0, sss=0.0, sheen=0.0, coat=0.0,
        bump=None, bump_strength=0.18, bump_scale=90.0, spec=0.5, ior=1.45,
        emission=None, emission_strength=0.0, alpha=1.0):
    """Material Principled con bump procedural opcional.

    `bump`: None | "weave" (trama de tela) | "grain" (cuero/piel) | "noise".
    """
    mat = _new(name)
    nt = mat.node_tree
    bsdf = _bsdf(mat)
    rgb = _srgb(base) if isinstance(base, str) else base
    _set(bsdf, "Base Color", (*rgb, 1.0))
    _set(bsdf, "Roughness", rough)
    _set(bsdf, "Metallic", metal)
    _set(bsdf, "IOR", ior)
    _set(bsdf, "Specular IOR Level", spec)
    _set(bsdf, "Alpha", alpha)
    if sss:
        _set(bsdf, "Subsurface Weight", sss)
        _set(bsdf, "Subsurface Scale", 0.03)
        _set(bsdf, "Subsurface Radius", (0.36, 0.16, 0.10))
    if sheen:
        _set(bsdf, "Sheen Weight", sheen)
        _set(bsdf, "Sheen Roughness", 0.35)
    if coat:
        _set(bsdf, "Coat Weight", coat)
        _set(bsdf, "Coat Roughness", 0.08)
    if emission:
        _set(bsdf, "Emission Color", (*_srgb(emission), 1.0))
        _set(bsdf, "Emission Strength", emission_strength)

    if bump:
        _wire_bump(nt, bsdf, bump, bump_strength, bump_scale)

    mat.diffuse_color = (*rgb, alpha)
    mat.roughness = rough
    mat.metallic = metal
    if alpha < 1.0:
        mat.blend_method = "BLEND"
    return mat


def _wire_bump(nt, bsdf, kind, strength, scale):
    nodes, links = nt.nodes, nt.links
    coord = nodes.new("ShaderNodeTexCoord")
    coord.location = (-900, -300)
    if kind == "weave":
        w1 = nodes.new("ShaderNodeTexWave")
        w1.location = (-700, -220)
        w1.wave_type = "BANDS"
        w1.bands_direction = "X"
        w1.inputs["Scale"].default_value = scale
        w1.inputs["Distortion"].default_value = 1.2
        w2 = nodes.new("ShaderNodeTexWave")
        w2.location = (-700, -460)
        w2.wave_type = "BANDS"
        w2.bands_direction = "Z"
        w2.inputs["Scale"].default_value = scale * 0.9
        w2.inputs["Distortion"].default_value = 1.0
        mix = nodes.new("ShaderNodeMixRGB")
        mix.blend_type = "MULTIPLY"
        mix.location = (-480, -320)
        mix.inputs["Fac"].default_value = 0.65
        links.new(coord.outputs["Object"], w1.inputs["Vector"])
        links.new(coord.outputs["Object"], w2.inputs["Vector"])
        links.new(w1.outputs["Color"], mix.inputs["Color1"])
        links.new(w2.outputs["Color"], mix.inputs["Color2"])
        height = mix.outputs["Color"]
    else:
        noise = nodes.new("ShaderNodeTexNoise")
        noise.location = (-700, -300)
        noise.inputs["Scale"].default_value = scale
        noise.inputs["Detail"].default_value = 6.0 if kind == "grain" else 3.0
        noise.inputs["Roughness"].default_value = 0.62
        links.new(coord.outputs["Object"], noise.inputs["Vector"])
        height = noise.outputs["Fac"]
    bump = nodes.new("ShaderNodeBump")
    bump.location = (-240, -300)
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = 0.002
    links.new(height, bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])


# --------------------------------------------------------------------------- #
# biblioteca del personaje
# --------------------------------------------------------------------------- #
def build_library():
    """Todos los materiales del gasfitero. Idempotente."""
    lib = {}
    lib["skin"] = pbr("SRV_Skin", SKIN, rough=0.52, sss=0.18, spec=0.42,
                      bump="grain", bump_strength=0.06, bump_scale=260.0)
    lib["skin_shadow"] = pbr("SRV_Skin_Shadow", SKIN_SHADOW, rough=0.55, sss=0.18)
    lib["lid"] = pbr("SRV_Skin_Lid", "#CE9668", rough=0.54, sss=0.16)
    lib["polo"] = pbr("SRV_Polo", POLO, rough=0.82, sheen=0.35,
                      bump="weave", bump_strength=0.22, bump_scale=340.0)
    lib["polo_dark"] = pbr("SRV_Polo_Dark", POLO_DARK, rough=0.84, sheen=0.3,
                           bump="weave", bump_strength=0.18, bump_scale=340.0)
    lib["pants"] = pbr("SRV_Pants", PANTS, rough=0.88, sheen=0.2,
                       bump="weave", bump_strength=0.3, bump_scale=280.0)
    lib["cap"] = pbr("SRV_Cap", CAP, rough=0.8, sheen=0.25,
                     bump="weave", bump_strength=0.2, bump_scale=360.0)
    lib["leather"] = pbr("SRV_Leather", LEATHER, rough=0.62, spec=0.4,
                         bump="grain", bump_strength=0.3, bump_scale=180.0)
    lib["rubber"] = pbr("SRV_Rubber", RUBBER, rough=0.78, spec=0.3,
                        bump="noise", bump_strength=0.25, bump_scale=140.0)
    lib["steel"] = pbr("SRV_Steel", STEEL, rough=0.34, metal=1.0,
                       bump="noise", bump_strength=0.05, bump_scale=300.0)
    lib["steel_dark"] = pbr("SRV_Steel_Dark", "#6E757A", rough=0.45, metal=1.0)
    lib["hair"] = pbr("SRV_Hair", HAIR, rough=0.42, spec=0.6,
                      bump="grain", bump_strength=0.45, bump_scale=520.0)
    lib["sclera"] = pbr("SRV_Eye_Sclera", "#DED3C4", rough=0.34, sss=0.06, spec=0.5)
    lib["iris"] = pbr("SRV_Eye_Iris", "#4A3320", rough=0.18, spec=0.85)
    lib["pupil"] = pbr("SRV_Eye_Pupil", "#08070A", rough=0.12, spec=0.9)
    lib["cornea"] = pbr("SRV_Eye_Cornea", "#FFFFFF", rough=0.03, spec=1.0, coat=1.0)
    lib["highlight"] = pbr("SRV_Eye_Highlight", "#FFFFFF", rough=0.10, spec=1.0,
                           emission="#FFFFFF", emission_strength=1.4)
    lib["mouth"] = pbr("SRV_Mouth", "#5A2A26", rough=0.42, sss=0.2)
    lib["teeth"] = pbr("SRV_Teeth", "#F6F1E7", rough=0.24, spec=0.6)
    lib["brow"] = pbr("SRV_Brow", "#241C16", rough=0.55)
    lib["patch"] = pbr("SRV_Logo_Patch", CREAM, rough=0.6)
    lib["phone"] = pbr("SRV_Phone_Body", "#15171A", rough=0.28, metal=0.35, spec=0.7)
    lib["screen_off"] = pbr("SRV_Phone_Screen", "#0B0D10", rough=0.06, spec=1.0, coat=1.0)
    return lib
