"""Actuación del piloto cartoon (Quaternius Modular Men + House Interior).

Construye toda la animación sobre `p2_scene.blend`: poses del técnico,
encendido de la lámpara, cámaras y marcadores de corte. Todo se autora en
espacio de armadura (el personaje mira a -Y) y se anima a 30 fps.

    & $bl -b -P blender\\scripts\\p2\\anim.py -- --blend ... --stills 30,110
    & $bl -b -P blender\\scripts\\p2\\anim.py -- --blend ... --save
"""

import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Matrix

FPS = 30
TOTAL = 360

ACCENT = (0.86, 0.24, 0.012)


def arg(name, default=None):
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    for i, a in enumerate(argv):
        if a == name and i + 1 < len(argv):
            return argv[i + 1]
    return default


def flag(name):
    return name in sys.argv


# --------------------------------------------------------------------------- #
# utilidades de pose
# --------------------------------------------------------------------------- #
class Rig:
    def __init__(self, arm):
        self.arm = arm
        self.pb = arm.pose.bones
        for b in self.pb:
            b.rotation_mode = "QUATERNION"

    def reset(self):
        for b in self.pb:
            b.rotation_quaternion = (1, 0, 0, 0)
            b.location = (0, 0, 0)
            b.scale = (1, 1, 1)
        bpy.context.view_layer.update()

    def root(self, x=0.0, y=0.0, z=0.0):
        """Desplaza la cadera (Root) en espacio de armadura."""
        pb = self.pb["Root"]
        m = pb.matrix.copy()
        m.translation = Vector((x, y, z))
        pb.matrix = m
        bpy.context.view_layer.update()

    def bend(self, bone, axis, deg):
        """Gira un hueso alrededor de su cabeza, en ejes de armadura."""
        pb = self.pb[bone]
        m = pb.matrix.copy()
        head = m.translation.copy()
        r = Matrix.Rotation(math.radians(deg), 3, Vector(axis).normalized())
        m3 = r @ m.to_3x3()
        out = m3.to_4x4()
        out.translation = head
        pb.matrix = out
        bpy.context.view_layer.update()

    def aim(self, bone, target, up=(0, 0, 1)):
        pb = self.pb[bone]
        head = pb.matrix.translation.copy()
        d = (Vector(target) - head)
        if d.length < 1e-5:
            return
        d.normalize()
        u = Vector(up).normalized()
        z = u - d * u.dot(d)
        if z.length < 1e-4:
            z = Vector((0, 1, 0)) - d * d.y
        z.normalize()
        x = d.cross(z).normalized()
        z = x.cross(d).normalized()
        m = Matrix((x, d, z)).transposed().to_4x4()
        m.translation = head
        pb.matrix = m
        bpy.context.view_layer.update()

    def arms(self, side, wrist, pole):
        """IK de dos huesos: la mano llega exactamente al objetivo."""
        up = self.pb[f"UpperArm.{side}"]
        lo = self.pb[f"LowerArm.{side}"]
        S = up.matrix.translation.copy()
        T = Vector(wrist)
        L1, L2 = up.bone.length, lo.bone.length
        v = T - S
        d = max(v.length, 1e-5)
        u = v / d
        dc = min(d, (L1 + L2) * 0.999)
        a = (L1 * L1 - L2 * L2 + dc * dc) / (2 * dc)
        h = math.sqrt(max(L1 * L1 - a * a, 0.0))
        p = Vector(pole)
        w = p - u * p.dot(u)
        if w.length < 1e-4:
            w = Vector((0, 0, -1)) - u * (-u.z)
        w.normalize()
        E = S + u * a + w * h
        self.aim(f"UpperArm.{side}", E)
        self.aim(f"LowerArm.{side}", T)

    def hand_pos(self, side):
        return self.pb[f"Wrist.{side}"].matrix.translation.copy()

    def foot(self, side, dx=0.0, dy=0.0, dz=0.0):
        pb = self.pb[f"Foot.{side}"]
        m = pb.matrix.copy()
        m.translation = m.translation + Vector((dx, dy, dz))
        pb.matrix = m
        bpy.context.view_layer.update()

    def grip(self, side, amount=0.0, thumb=0.0):
        for f in ("Index", "Middle", "Ring", "Pinky"):
            for seg in (1, 2, 3, 4):
                pb = self.pb.get(f"{f}{seg}.{side}")
                if not pb:
                    continue
                a = amount * (1.35 if seg == 1 else 1.0)
                if seg == 4:
                    a *= 0.7
                pb.rotation_quaternion = Matrix.Rotation(
                    math.radians(-a), 4, "X").to_quaternion()
        for seg in (1, 2, 3):
            pb = self.pb.get(f"Thumb{seg}.{side}")
            if not pb:
                continue
            pb.rotation_quaternion = Matrix.Rotation(
                math.radians(-thumb if seg == 1 else -thumb * 0.5), 4, "Z").to_quaternion()
        bpy.context.view_layer.update()

    def key(self, frame):
        for pb in self.pb:
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            pb.keyframe_insert("location", frame=frame)
        self.arm.keyframe_insert("rotation_euler", frame=frame)
        self.arm.keyframe_insert("location", frame=frame)


def flat(name, color, rough=0.7, emit=None):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return m
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*emit[0], 1)
        bsdf.inputs["Emission Strength"].default_value = emit[1]
    m.diffuse_color = (*color, 1)
    return m


# --------------------------------------------------------------------------- #
# prop: destornillador en la mano derecha
# --------------------------------------------------------------------------- #
def add_screwdriver(arm):
    for nm in ("P2-sd-handle", "P2-sd-shaft"):
        ob = bpy.data.objects.get(nm)
        if ob:
            bpy.data.objects.remove(ob, do_unlink=True)

    handle = flat("P2-tool-handle", (0.90, 0.30, 0.03), 0.35)
    shaft = flat("P2-tool-shaft", (0.62, 0.64, 0.68), 0.25)

    for nm, r1, r2, h, mat, z0 in (
        ("P2-sd-handle", 0.018, 0.014, 0.075, handle, 0.0),
        ("P2-sd-shaft", 0.006, 0.004, 0.075, shaft, 0.075),
    ):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8,
                              radius1=r1, radius2=r2, depth=h)
        me = bpy.data.meshes.new(nm)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(nm, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.data.materials.append(mat)
        # el mesh se modela a lo largo de +Z; el hueso de la mano apunta a +Y
        ob.location = (0, 0.035, z0)
        ob.parent = arm
        ob.parent_type = "BONE"
        ob.parent_bone = "Wrist.R"
        ob.matrix_parent_inverse = Matrix.Identity(4)
        ob.rotation_mode = "XYZ"
        ob.rotation_euler = (math.radians(-90), 0, 0)
    return None


# --------------------------------------------------------------------------- #
# poses
# --------------------------------------------------------------------------- #
ROOT_STOOL = 0.745

# El personaje mira a -Y. El piloto de la lámpara está delante de su hombro
# derecho: (x -0.23, y -0.27, z 2.42) en espacio de armadura. Con esta
# geometría el brazo llega cómodo y la cara queda a cámara.


def pose_work(rig, t=0.0, reach=0.0, lean=0.0):
    """De pie en la escalerilla, mano derecha en la lámpara."""
    rig.reset()
    rig.root(0, 0, ROOT_STOOL)
    rig.bend("Abdomen", (1, 0, 0), 4 + lean)
    rig.bend("Torso", (1, 0, 0), 7 + lean)
    rig.bend("Chest", (1, 0, 0), 3)
    rig.bend("Head", (1, 0, 0), -20)
    rig.bend("Head", (0, 0, 1), -8)
    rig.arms("R", (-0.26, -0.37, 2.34 + reach), (-1.0, 0.3, -0.4))
    rig.arms("L", (0.24, -0.10, 1.62), (1.0, 0.3, 0.0))
    rig.grip("L", 24)
    rig.grip("R", 66 + t * 6, thumb=12)
    return rig


def pose_recoil(rig, amount=1.0):
    rig.reset()
    rig.root(0, 0.035, ROOT_STOOL)
    rig.bend("Abdomen", (1, 0, 0), -4 * amount)
    rig.bend("Torso", (1, 0, 0), -7 * amount)
    rig.bend("Chest", (1, 0, 0), -4 * amount)
    rig.bend("Head", (1, 0, 0), -14)
    rig.arms("R", (-0.34, -0.30, 1.94), (-1.0, 0.2, -0.6))
    rig.arms("L", (0.34, -0.26, 1.92), (1.0, 0.2, -0.6))
    rig.grip("L", 8, thumb=-12)
    rig.grip("R", 12, thumb=-12)
    return rig


def pose_proud(rig, vibe=0.0):
    """Manos en la cintura, pecho fuera."""
    rig.reset()
    rig.root(0, 0, ROOT_STOOL)
    rig.bend("Abdomen", (1, 0, 0), -2)
    rig.bend("Torso", (1, 0, 0), -3 - vibe)
    rig.bend("Chest", (1, 0, 0), -2)
    rig.bend("Head", (1, 0, 0), -8 + 2 * vibe)
    rig.arms("R", (-0.20, -0.06, 1.71), (-1.0, 0.2, 0.35))
    rig.arms("L", (0.20, -0.06, 1.71), (1.0, 0.2, 0.35))
    rig.grip("L", 28)
    rig.grip("R", 34, thumb=12)
    return rig


def pose_crouch(rig, depth=1.0):
    rig.reset()
    rig.root(0, 0.02, ROOT_STOOL - 0.09 * depth)
    rig.foot("L", 0, 0, 0.09 * depth)
    rig.foot("R", 0, 0, 0.09 * depth)
    rig.bend("Hips", (1, 0, 0), 12 * depth)
    rig.bend("Abdomen", (1, 0, 0), 10 * depth)
    rig.bend("Torso", (1, 0, 0), 5 * depth)
    rig.bend("Head", (1, 0, 0), 16)
    rig.arms("R", (-0.28, -0.26, 1.80), (-1.0, 0.3, -0.3))
    rig.arms("L", (0.28, -0.26, 1.80), (1.0, 0.3, -0.3))
    rig.grip("L", 20)
    rig.grip("R", 26)
    return rig


def pose_step(rig, low=0.0, forward=0.0):
    """Bajando: la cadera baja y un pie busca el peldaño."""
    rig.reset()
    rig.root(0, forward, ROOT_STOOL - low)
    rig.foot("R", 0, -0.05, -max(low - 0.02, 0.0))
    rig.foot("L", 0, 0.01, 0.02)
    rig.bend("Hips", (1, 0, 0), 8)
    rig.bend("Torso", (1, 0, 0), 4)
    rig.bend("Head", (1, 0, 0), 12)
    lowz = ROOT_STOOL - low
    rig.arms("R", (-0.28, -0.24, lowz + 1.02), (-1.0, 0.3, -0.3))
    rig.arms("L", (0.28, -0.24, lowz + 1.02), (1.0, 0.3, -0.3))
    rig.grip("L", 14)
    rig.grip("R", 20)
    return rig


def pose_land(rig, depth=1.0):
    rig.reset()
    rig.root(0, -0.55, -0.06 * depth)
    rig.foot("L", 0, 0, 0.06 * depth)
    rig.foot("R", 0, 0, 0.06 * depth)
    rig.bend("Hips", (1, 0, 0), 10 * depth)
    rig.bend("Abdomen", (1, 0, 0), 7 * depth)
    rig.bend("Torso", (1, 0, 0), 3 * depth)
    rig.bend("Head", (1, 0, 0), 6)
    rig.arms("R", (-0.30, -0.24, 1.02), (-1.0, 0.3, -0.3))
    rig.arms("L", (0.30, -0.24, 1.02), (1.0, 0.3, -0.3))
    rig.grip("L", 10)
    rig.grip("R", 16)
    return rig


def pose_stand(rig, yaw=0.0, wave=0.0, bounce=0.0):
    """De pie en el suelo, mirando a cámara."""
    rig.reset()
    rig.root(0, -0.55, 0.02 * bounce)
    rig.arm.rotation_euler = (0, 0, math.radians(yaw))
    rig.bend("Abdomen", (1, 0, 0), -2)
    rig.bend("Torso", (1, 0, 0), -3)
    rig.bend("Chest", (1, 0, 0), -1)
    rig.bend("Head", (1, 0, 0), -3)
    rig.bend("Head", (0, 0, 1), -14)
    if wave > 0:
        rig.arms("R", (-0.46, -0.12, 1.86 + 0.07 * wave), (-1.0, 0.4, 0.2))
        rig.grip("R", 4, thumb=-16)
        rig.arms("L", (0.18, -0.12, 1.12), (1.0, 0.3, 0.0))
        rig.grip("L", 18)
    else:
        rig.arms("R", (-0.18, -0.14, 1.12), (-1.0, 0.3, 0.0))
        rig.arms("L", (0.34, -0.02, 1.30), (0.14, -0.16, 1.10))
        rig.grip("L", 22)
        rig.grip("R", 28, thumb=10)
    return rig


def pose_present(rig, open_amt=1.0, yaw=-12, look=-14, bounce=0.0):
    """Presenta la lámpara encendida: brazo derecho abierto hacia ella."""
    rig.reset()
    rig.root(0, -0.55, 0.022 * bounce)
    rig.arm.rotation_euler = (0, 0, math.radians(yaw))
    rig.bend("Abdomen", (1, 0, 0), -2)
    rig.bend("Torso", (1, 0, 0), -3)
    rig.bend("Chest", (1, 0, 0), 2)
    rig.bend("Head", (1, 0, 0), -9)
    rig.bend("Head", (0, 0, 1), look)
    x = 0.30 * open_amt
    rig.arms("R", (-0.40, -0.16, 1.98), (-1.0, 0.25, 0.35))
    rig.grip("R", 8, thumb=-10)
    rig.arms("L", (0.22, -0.04, 1.33), (1.0, 0.2, 0.2))
    rig.grip("L", 26, thumb=8)
    return rig


def pose_thumbs(rig, bounce=0.0, yaw=-18):
    """Pulgar arriba, presentando el trabajo."""
    rig.reset()
    rig.root(0, -0.55, 0.025 * bounce)
    rig.arm.rotation_euler = (0, 0, math.radians(yaw))
    rig.bend("Abdomen", (1, 0, 0), -3)
    rig.bend("Torso", (1, 0, 0), -4)
    rig.bend("Chest", (1, 0, 0), 1)
    rig.bend("Head", (1, 0, 0), -4)
    rig.bend("Head", (0, 0, 1), -10)
    rig.arms("R", (-0.16, -0.28, 1.38), (-1.0, 0.3, -0.2))
    rig.grip("R", 76, thumb=-58)
    rig.arms("L", (0.18, -0.12, 1.10), (1.0, 0.3, 0.0))
    rig.grip("L", 20)
    return rig


# --------------------------------------------------------------------------- #
# lámpara y luz
# --------------------------------------------------------------------------- #
def lamp_materials():
    outer = bpy.data.materials.get("Grey.001")
    if outer:
        b = next((n for n in outer.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b:
            b.inputs["Base Color"].default_value = (0.38, 0.32, 0.24, 1)
            b.inputs["Roughness"].default_value = 0.55
    shade = bpy.data.materials.get("Light")
    if shade and shade.use_nodes:
        nt = shade.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (0.44, 0.37, 0.27, 1)
        bsdf.inputs["Roughness"].default_value = 0.5
        bsdf.inputs["Emission Color"].default_value = (1.0, 0.78, 0.45, 1)
        bsdf.inputs["Emission Strength"].default_value = 0.0
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return shade


def key_shade(frame, strength):
    mat = bpy.data.materials.get("Light")
    if not mat or not mat.use_nodes:
        return
    b = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not b:
        return
    b.inputs["Emission Strength"].default_value = strength
    b.inputs["Emission Strength"].keyframe_insert("default_value", frame=frame)


def key_glass(frame, strength):
    mat = bpy.data.materials.get("P2-bulb-mat")
    if not mat or not mat.use_nodes:
        return
    b = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not b:
        return
    b.inputs["Emission Strength"].default_value = strength
    b.inputs["Emission Strength"].keyframe_insert("default_value", frame=frame)


def key_light(frame, on, flicker=0.0):
    bulb = bpy.data.objects["P2-bulb"].data
    bulb.energy = (520.0 if on else 0.0) * flicker
    bulb.keyframe_insert("energy", frame=frame)

    shade = bpy.data.materials.get("Light")
    if shade:
        bsdf = next((n for n in shade.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf:
            bsdf.inputs["Emission Strength"].default_value = (7.0 if on else 0.0) * flicker
            bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=frame)

    glass = bpy.data.materials.get("P2-bulb-mat")
    if glass:
        b = next((n for n in glass.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        b.inputs["Emission Strength"].default_value = (22.0 if on else 0.0) * flicker
        b.inputs["Emission Strength"].keyframe_insert("default_value", frame=frame)


def key_room_boost(frame, t):
    """Sube el rebote de la sala cuando se enciende la lámpara."""
    ceiling = bpy.data.objects["P2-ceil"].data
    ceiling.energy = 120 + 170 * t
    ceiling.keyframe_insert("energy", frame=frame)

    win = bpy.data.objects["P2-winlight"].data
    win.energy = 420 + 90 * t
    win.keyframe_insert("energy", frame=frame)

    fill = bpy.data.objects["P2-rimlight"].data
    fill.energy = 140 + 60 * t
    fill.keyframe_insert("energy", frame=frame)

    world = bpy.context.scene.world
    bg = world.node_tree.nodes["Background"].inputs[1]
    bg.default_value = 0.62 + 0.26 * t
    bg.keyframe_insert("default_value", frame=frame)


# --------------------------------------------------------------------------- #
# cámaras
# --------------------------------------------------------------------------- #
def make_cam(name, lens):
    cam_d = bpy.data.cameras.new(name)
    cam_d.lens = lens
    cam = bpy.data.objects.new(name, cam_d)
    bpy.context.scene.collection.objects.link(cam)
    return cam


def look_at(cam, loc, target):
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def cam_move(cam, f0, loc0, tgt0, f1, loc1, tgt1):
    look_at(cam, loc0, tgt0)
    cam.keyframe_insert("location", frame=f0)
    cam.keyframe_insert("rotation_euler", frame=f0)
    look_at(cam, loc1, tgt1)
    cam.keyframe_insert("location", frame=f1)
    cam.keyframe_insert("rotation_euler", frame=f1)


# --------------------------------------------------------------------------- #
# montaje
# --------------------------------------------------------------------------- #
def main():
    blend = arg("--blend", r"D:\servi-marketing\storage\blender\p2\p2_scene.blend")
    stills = arg("--stills")
    save = flag("--save")

    bpy.ops.wm.open_mainfile(filepath=blend)
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start = 1
    sc.frame_end = TOTAL

    arm = bpy.data.objects["CharacterArmature"]
    arm.animation_data_clear()
    arm.location = (1.28, 1.02, 0)
    arm.rotation_euler = (0, 0, 0)

    rig = Rig(arm)
    lamp_materials()
    add_screwdriver(arm)

    # --- cámaras -----------------------------------------------------------
    cam_a = make_cam("P2-cam-a", 22)
    cam_b = make_cam("P2-cam-b", 34)
    cam_c = make_cam("P2-cam-c", 28)
    cam_d = make_cam("P2-cam-d", 28)

    cam_move(cam_a, 1, (-1.35, -3.15, 1.55), (0.45, 1.05, 1.30),
             72, (-1.18, -2.98, 1.62), (0.50, 1.02, 1.34))
    cam_move(cam_b, 72, (2.35, -1.95, 1.52), (1.10, 0.72, 1.95),
             131, (2.22, -1.86, 1.56), (1.11, 0.74, 1.97))
    cam_move(cam_c, 131, (2.55, -2.05, 1.32), (1.26, 0.72, 1.02),
             201, (2.42, -1.92, 1.38), (1.28, 0.74, 1.02))
    cam_move(cam_d, 201, (2.10, -2.55, 1.42), (1.16, 0.62, 1.62),
             360, (1.94, -2.72, 1.48), (1.18, 0.62, 1.68))

    sc.camera = cam_a
    for f, cam in ((1, cam_a), (73, cam_b), (132, cam_c), (202, cam_d)):
        mk = sc.timeline_markers.new(f"cam{f}", frame=f)
        mk.camera = cam

    # --- animación del técnico --------------------------------------------
    keys = []

    def K(frame, fn, *a, **kw):
        keys.append((frame, fn, a, kw))

    # trabajando (lámpara apagada)
    K(1, pose_work, 0.0, 0.0, 0.0)
    K(10, pose_work, 0.2, 0.012, 0.5)
    K(19, pose_work, 0.5, -0.004, 0.0)
    K(27, pose_work, 0.8, 0.008, 0.6)
    K(35, pose_work, 0.3, -0.01, 0.2)
    K(44, pose_work, 0.7, 0.006, 0.8)
    K(52, pose_work, 0.1, 0.0, 0.0)
    K(60, pose_work, 0.5, 0.01, 0.4)
    K(68, pose_work, 0.2, -0.008, 0.2)
    K(76, pose_work, 0.0, 0.0, 0.0)
    # parpadeo y encendido (f80-95)
    K(96, pose_recoil, 1.0)
    K(104, pose_recoil, 0.55)
    K(114, pose_proud, 0.0)
    K(124, pose_proud, 1.0)
    # bajada
    K(132, pose_crouch, 1.0)
    K(140, pose_step, 0.26, 0.02)
    K(148, pose_step, 0.42, 0.03)
    K(156, pose_land, 1.0)
    K(164, pose_land, 0.35)
    K(172, pose_stand, yaw=-12, wave=0.0)
    K(186, pose_stand, yaw=-12, wave=1.0)
    K(196, pose_stand, yaw=-12, wave=0.15)
    K(208, pose_stand, yaw=-12, wave=1.0)
    K(218, pose_stand, yaw=-12, wave=0.2)
    K(232, pose_present, 0.25, -12, -18, 0.0)
    K(248, pose_present, 1.0, -12, -18, 1.0)
    K(262, pose_present, 1.0, -12, -10, 0.2)
    K(276, pose_present, 1.0, -12, 0, 0.8)
    K(300, pose_present, 0.95, -12, 0, 0.0)
    K(320, pose_present, 1.0, -12, -5, 0.6)
    K(344, pose_present, 1.0, -12, -6, 0.0)
    K(360, pose_present, 1.0, -12, -7, 0.4)

    for frame, fn, a, kw in keys:
        fn(rig, *a, **kw)
        rig.key(frame)

    # --- luz ---------------------------------------------------------------
    key_light(1, False)
    key_light(78, False)
    key_light(81, True, 0.30)
    key_light(84, False)
    key_light(87, True, 0.65)
    key_light(90, False)
    key_light(94, True, 1.0)
    key_light(360, True, 1.0)

    key_shade(1, 0.0)
    key_shade(78, 0.0)
    key_shade(81, 0.45)
    key_shade(84, 0.0)
    key_shade(87, 0.9)
    key_shade(90, 0.0)
    key_shade(94, 2.4)
    key_shade(360, 2.4)

    key_glass(1, 0.0)
    key_glass(78, 0.0)
    key_glass(81, 3.0)
    key_glass(84, 0.0)
    key_glass(87, 6.0)
    key_glass(90, 0.0)
    key_glass(94, 14.0)
    key_glass(360, 14.0)

    key_room_boost(1, 0.0)
    key_room_boost(93, 0.0)
    key_room_boost(101, 1.0)
    key_room_boost(360, 1.0)

    # --- render ------------------------------------------------------------
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 24
    sc.render.resolution_x = 1080
    sc.render.resolution_y = 1920
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    if hasattr(sc.render.image_settings, "media_type"):
        try:
            sc.render.image_settings.media_type = "IMAGE"
        except TypeError:
            pass

    if save:
        out = arg("--out", r"D:\servi-marketing\storage\blender\p2\p2_anim.blend")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=out)
        print("@@SAVED@@", out)

    if stills:
        frames = [int(x) for x in stills.split(",") if x.strip()]
        base = arg("--still-dir", r"D:\servi-marketing\storage\blender\p2\stills")
        os.makedirs(base, exist_ok=True)
        sc.render.resolution_x = 540
        sc.render.resolution_y = 960
        sc.eevee.taa_render_samples = 20
        for f in frames:
            sc.frame_set(f)
            for cam, tag in ((cam_a, "a"), (cam_b, "b"), (cam_c, "c"), (cam_d, "d")):
                sc.camera = cam
                sc.render.filepath = os.path.join(base, f"{tag}_{f:03d}.png")
                bpy.ops.render.render(write_still=True)
            print("@@STILL@@", f)


main()
