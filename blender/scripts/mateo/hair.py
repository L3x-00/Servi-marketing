"""Pelo de Mateo: cabello corto, barba corta y cejas, con sistemas de particulas.

Cada sistema se limita con un grupo de vertices construido por geometria
(altura de la linea del pelo, contorno de la barba), de modo que la receta es
reproducible y no depende de pintar a mano.

Uso:
    blender -b mateo_03_material.blend -P blender/scripts/mateo/hair.py -- \
        --out mateo_04_hair.blend [--density 1.0]
"""
import argparse
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import sculpt as SC  # noqa: E402

BODY = "GEO-Mateo"


def parse():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--density", type=float, default=1.0)
    return p.parse_args(argv)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def group(ob, name, weights):
    g = ob.vertex_groups.get(name)
    if g:
        ob.vertex_groups.remove(g)
    g = ob.vertex_groups.new(name=name)
    for i, w in weights.items():
        if w > 0.002:
            g.add([i], min(1.0, w), "REPLACE")
    return g


def hair_material(name, dark, light, grey=0.0, rough=0.30):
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
        mix.inputs[7].default_value = (0.42, 0.41, 0.40, 1.0)
        col = mix.outputs[2]
    nt.links.new(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.45
    bsdf.inputs["Coat Weight"].default_value = 0.08
    mat.diffuse_color = (*dark, 1)
    return mat


def add_system(ob, name, vgroup, count, length, normal, child_count,
               mat_index, radius=0.00045, rough=0.0025, clump=0.35):
    mod = ob.modifiers.new(name, "PARTICLE_SYSTEM")
    ps = mod.particle_system
    ps.name = name
    ps.vertex_group_density = vgroup
    st = ps.settings
    st.name = name
    st.type = "HAIR"
    st.use_advanced_hair = True
    st.emit_from = "FACE"
    st.distribution = "RAND"
    st.use_emit_random = True
    st.count = count
    st.hair_length = length
    st.normal_factor = normal
    st.object_align_factor = (0, 0, 0)
    st.factor_random = 0.15
    st.child_type = "INTERPOLATED"
    st.rendered_child_count = child_count
    st.child_percent = 2
    st.clump_factor = clump
    st.clump_shape = 0.1
    st.roughness_1 = rough
    st.roughness_1_size = 0.6
    st.roughness_endpoint = rough * 0.7
    st.roughness_end_shape = 0.6
    st.root_radius = 1.0
    st.tip_radius = 0.0
    st.radius_scale = radius
    st.shape = 0.0
    st.use_close_tip = True
    st.display_step = 3
    st.render_step = 3
    st.material = mat_index
    return ps


def main():
    a = parse()
    ob = bpy.data.objects[BODY]
    me = ob.data
    mw = ob.matrix_world
    L = SC.landmarks(ob, [bpy.data.objects[n] for n in
                          ("GEO-Mateo_eye.L", "GEO-Mateo_eye.R")])
    ey = L["eye"].z
    cy = L["chin"].z
    nose = L["nose"].z
    mouth = (nose + cy) * 0.5 + 0.012
    eye_x = L["eye_gap"]

    scalp, beard, brow = {}, {}, {}
    for v in me.vertices:
        p = mw @ v.co
        # ---- cabello: linea del pelo de frente a nuca
        t = smooth((p.y + 0.05) / 0.15)
        thr = ey + 0.078 - 0.105 * t
        w = smooth((p.z - thr) / 0.022)
        if abs(p.x) > 0.108 and p.y > -0.03 and p.z < ey + 0.045:
            w = 0.0                                    # no invadir la oreja
        if p.z < ey - 0.03:
            w = 0.0
        if w > 0:
            scalp[v.index] = w

        # ---- barba: mandibula, menton, bigote y patillas
        jaw_z = smooth((cy + 0.092 - p.z) / 0.045)
        side = smooth((0.100 - abs(p.x)) / 0.030)
        front = smooth((-0.010 - p.y) / 0.050)
        wb = jaw_z * side * front
        # bigote
        stache = (smooth((mouth + 0.028 - p.z) / 0.012) *
                  smooth((p.z - mouth + 0.004) / 0.010) *
                  smooth((0.046 - abs(p.x)) / 0.014) *
                  smooth((-0.070 - p.y) / 0.030))
        wb = max(wb, stache * 0.9)
        # labios fuera
        lip = 1.0 - (smooth((abs(p.x) - 0.030) / 0.010) *
                     smooth((0.017 - abs(p.z - mouth)) / 0.008))
        wb *= (1.0 - lip)
        if wb > 0:
            beard[v.index] = wb

        # ---- cejas
        dz = p.z - (ey + 0.030)
        dx = abs(p.x)
        wt = (smooth((0.070 - abs(dz + 0.006 * (dx - 0.040))) / 0.011) *
              smooth((dx - 0.008) / 0.006) *
              smooth((0.072 - dx) / 0.010) *
              smooth((-0.080 - p.y) / 0.020))
        if wt > 0:
            brow[v.index] = wt

    print(f"grupos: scalp={len(scalp)} beard={len(beard)} brow={len(brow)}")
    group(ob, "scalp", scalp)
    group(ob, "beard", beard)
    group(ob, "brow", brow)

    # materiales de pelo
    hair_mat = hair_material("MAT-Mateo_hair", (0.016, 0.013, 0.011),
                             (0.045, 0.036, 0.030), grey=0.55, rough=0.30)
    beard_mat = hair_material("MAT-Mateo_beard", (0.020, 0.016, 0.014),
                              (0.060, 0.050, 0.042), grey=0.35, rough=0.36)
    ob.data.materials.append(hair_mat)
    i_hair = len(ob.data.materials) - 1
    ob.data.materials.append(beard_mat)
    i_beard = len(ob.data.materials) - 1

    d = a.density
    add_system(ob, "Hair", "scalp", int(2600 * d), 0.040, 0.10,
               int(14 * d), i_hair, radius=0.00042, rough=0.0022, clump=0.45)
    add_system(ob, "Beard", "beard", int(1500 * d), 0.017, 0.14,
               int(10 * d), i_beard, radius=0.00030, rough=0.0014, clump=0.55)
    add_system(ob, "Brow", "brow", int(260 * d), 0.010, 0.16,
               int(8 * d), i_beard, radius=0.00024, rough=0.0008, clump=0.30)

    for ps in ob.particle_systems:
        ps.point_cache.frame_start = 1
        ps.point_cache.frame_end = 1

    print(f"sistemas: {[p.name for p in ob.particle_systems]}")
    out = os.path.abspath(a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print(f"@@SAVED@@ {out}")


main()
