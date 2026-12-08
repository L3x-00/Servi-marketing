"""Lenguaje de actuación Servi (FASE 4.7: sistema de animación y comedia).

Generaliza el sistema que funcionó en el piloto P2 (`blender/scripts/p2/anim.py`)
para que lo usen el kit de clips (`servi.clips`) y los pilotos de comedia
(`blender/scripts/p3/build_gag.py`). `p2/anim.py` NO se toca: sigue siendo el
piloto aprobado; su lógica vive aquí generalizada.

Qué aporta sobre P2:

- `Rig`: el mismo esqueleto (Quaternius Modular Men: Root/Hips/Abdomen/Torso/
  Chest/Head, UpperArm/LowerArm/Wrist, dedos 1..4, Foot.L/R), con IK de dos
  huesos y agarre de dedos.
- Poses de P2 portadas (work, recoil, proud, crouch, step, land, stand,
  present, thumbs) + poses nuevas de comedia (tap, shrug, celebrate, inspect,
  bow, stretch, look, dust).
- Cine de sala: estados de luz absolutos (`key_room`: dim / day / bright),
  encendido de lámpara (key_light) y el destornillador emparentado a la muñeca.
- Curvas: `polish()` (ease in/out con AUTO_CLAMPED en todo) y `hold()`
  (pausas cómicas: interpolación CONSTANTE). Cámara con `cam_move` y marcadores.
- `nla_strip()`: monta un clip del kit en el NLA para reutilizarlo en escenas.

Documentación de la fase: docs/produccion/ANIMACION_COMEDIA.md.
El original de Quaternius nunca se abre en modo escritura; todo vive en
variantes derivadas (regla de FASE 4.6.4).
"""
import math

import bpy
from mathutils import Matrix, Vector

from . import curves as C

FPS = 30

# --------------------------------------------------------------------------- #
# Rig (matemáticas portadas de p2/anim.py; se copian porque importar anim.py
# ejecutaría su main())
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

    def bend_if(self, bone, axis, deg):
        """bend tolerante: si el hueso no existe, avisa y sigue."""
        if bone in self.pb:
            self.bend(bone, axis, deg)
        else:
            print("@@WARN@@", "hueso ausente, no se dobla:", bone)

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
        up = self.pb["UpperArm." + side]
        lo = self.pb["LowerArm." + side]
        st = up.matrix.translation.copy()
        t = Vector(wrist)
        l1, l2 = up.bone.length, lo.bone.length
        v = t - st
        d = max(v.length, 1e-5)
        u = v / d
        dc = min(d, (l1 + l2) * 0.999)
        a = (l1 * l1 - l2 * l2 + dc * dc) / (2 * dc)
        h = math.sqrt(max(l1 * l1 - a * a, 0.0))
        p = Vector(pole)
        w = p - u * p.dot(u)
        if w.length < 1e-4:
            w = Vector((0, 0, -1)) - u * (-u.z)
        w.normalize()
        e = st + u * a + w * h
        self.aim("UpperArm." + side, e)
        self.aim("LowerArm." + side, t)

    def hand_pos(self, side):
        return self.pb["Wrist." + side].matrix.translation.copy()

    def foot(self, side, dx=0.0, dy=0.0, dz=0.0):
        pb = self.pb.get("Foot." + side)
        if pb is None:
            return
        m = pb.matrix.copy()
        m.translation = m.translation + Vector((dx, dy, dz))
        pb.matrix = m
        bpy.context.view_layer.update()

    def grip(self, side, amount=0.0, thumb=0.0):
        for f in ("Index", "Middle", "Ring", "Pinky"):
            for seg in (1, 2, 3, 4):
                pb = self.pb.get("%s%d.%s" % (f, seg, side))
                if not pb:
                    continue
                a = amount * (1.35 if seg == 1 else 1.0)
                if seg == 4:
                    a *= 0.7
                pb.rotation_quaternion = Matrix.Rotation(
                    math.radians(-a), 4, "X").to_quaternion()
        for seg in (1, 2, 3):
            pb = self.pb.get("Thumb%d.%s" % (seg, side))
            if not pb:
                continue
            pb.rotation_quaternion = Matrix.Rotation(
                math.radians(-thumb if seg == 1 else -thumb * 0.5), 4, "Z").to_quaternion()
        bpy.context.view_layer.update()

    def point(self, side="R"):
        """Dedo índice extendido, resto recogido (el toque fino)."""
        self.grip(side, 78, thumb=10)
        for seg in (1, 2, 3, 4):
            pb = self.pb.get("Index%d.%s" % (seg, side))
            if pb:
                pb.rotation_quaternion = (1, 0, 0, 0)
        bpy.context.view_layer.update()

    def key(self, frame):
        for pb in self.pb:
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            pb.keyframe_insert("location", frame=frame)
        self.arm.keyframe_insert("rotation_euler", frame=frame)
        self.arm.keyframe_insert("location", frame=frame)


def reset_pose(arm):
    """Reposo limpio y sin animación (para medir/derivadas)."""
    if arm.animation_data is not None:
        arm.animation_data_clear()
    rig = Rig(arm)
    rig.reset()
    return rig


# --------------------------------------------------------------------------- #
# poses de P2 (portadas: geometría del banco P2; ROOT_STOOL = de pie en el
# banco de 3 peldaños)
# --------------------------------------------------------------------------- #
ROOT_STOOL = 0.745


def pose_work(rig, t=0.0, reach=0.0, lean=0.0):
    """De pie en el banco, mano derecha en la lámpara."""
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
    """De pie en el suelo (a 0,55 m del banco), mirando a cámara."""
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
# poses nuevas de comedia (FASE 4.7)
# --------------------------------------------------------------------------- #
def pose_tap(rig, back=0.0, lunge=0.0, on_stool=True):
    """El golpecito técnico en la bombilla (mantenimiento percusivo).

    `back`: 0 = dedo en la bombilla; 1 = retirado 20 cm para repetir.
    `lunge`: el cuerpo acompaña el golpe (cómico cuando crece).
    """
    rig.reset()
    rootz = ROOT_STOOL if on_stool else 0.0
    rig.root(0, 0.02 * lunge, rootz)
    rig.bend("Abdomen", (1, 0, 0), 4 + 3 * lunge)
    rig.bend("Torso", (1, 0, 0), 7)
    rig.bend("Chest", (1, 0, 0), 3)
    rig.bend("Head", (1, 0, 0), -20)
    rig.bend("Head", (0, 0, 1), -6)
    # bombilla en espacio de armadura con el banco en (1.28, 1.02, 0)
    bx = -0.23 - 0.30 * back
    by = -0.27 + 0.10 * back
    bz = 2.45 - 0.35 * back - (0 if on_stool else ROOT_STOOL)
    rig.arms("R", (bx, by, bz), (-1.0, 0.3, -0.4))
    rig.arms("L", (0.24, -0.10, 1.62), (1.0, 0.3, 0.0))
    rig.grip("L", 24)
    rig.point("R")
    return rig


def pose_shrug(rig, amount=1.0, tilt=12.0):
    """Encogido de hombros cómico: palmas al aire, cabeza ladeada."""
    rig.reset()
    rig.root(0, 0, ROOT_STOOL)
    rig.bend("Abdomen", (1, 0, 0), -2)
    rig.bend("Torso", (1, 0, 0), -3)
    rig.bend("Head", (1, 0, 0), -6)
    rig.bend("Head", (0, 0, 1), tilt)
    rig.arms("R", (-0.42, -0.02, 1.62 + 0.04 * amount), (-1.0, 0.2, 0.6))
    rig.arms("L", (0.42, -0.02, 1.62 + 0.04 * amount), (1.0, 0.2, 0.6))
    rig.grip("R", 2, thumb=-18)
    rig.grip("L", 2, thumb=-18)
    return rig


def pose_celebrate(rig, amp=1.0, on_stool=True):
    """Brazos en V, barbilla arriba: el logro."""
    rig.reset()
    rootz = ROOT_STOOL if on_stool else 0.0
    rig.root(0, 0, rootz)
    rig.bend("Abdomen", (1, 0, 0), -3)
    rig.bend("Torso", (1, 0, 0), -4 - 2 * amp)
    rig.bend("Head", (1, 0, 0), -12 - 4 * amp)
    rig.arms("R", (-0.38, -0.10, 2.05 + 0.08 * amp), (-1.0, 0.4, 0.3))
    rig.arms("L", (0.38, -0.10, 2.05 + 0.08 * amp), (1.0, 0.4, 0.3))
    rig.grip("R", 4, thumb=-14)
    rig.grip("L", 4, thumb=-14)
    return rig


def pose_inspect(rig, lift=0.0, turn=0.0, floor=True):
    """Mira la herramienta de cerca: la sube, la gira, entorna los ojos."""
    rig.reset()
    rootz = 0.0 if floor else ROOT_STOOL
    rig.root(0, 0, rootz)
    rig.bend("Abdomen", (1, 0, 0), 2)
    rig.bend("Torso", (1, 0, 0), 4)
    rig.bend("Head", (1, 0, 0), 14 - 6 * lift)
    rig.bend("Head", (0, 0, 1), 10 * turn)
    hx = -0.10 + 0.04 * turn
    hy = -0.34 + 0.02 * lift
    hz = 1.55 + 0.10 * lift + rootz
    rig.arms("R", (hx, hy, hz), (-1.0, 0.35, 0.4))
    rig.arms("L", (0.20, -0.16, 1.30 + rootz), (1.0, 0.3, 0.0))
    rig.grip("R", 40 - 25 * abs(turn), thumb=10)
    rig.grip("L", 16)
    return rig


def pose_bow(rig, depth=1.0, floor=True):
    """Venia de gracias: mano al pecho, inclinacion adelante."""
    rig.reset()
    rootz = 0.0 if floor else ROOT_STOOL
    rig.root(0, 0.03 * depth, rootz)
    rig.bend("Abdomen", (1, 0, 0), 14 * depth)
    rig.bend("Torso", (1, 0, 0), 16 * depth)
    rig.bend("Chest", (1, 0, 0), 6 * depth)
    rig.bend("Head", (1, 0, 0), 10 * depth)
    rig.arms("R", (-0.14, -0.22, 1.42 + rootz), (-1.0, 0.3, 0.0))
    rig.arms("L", (0.16, -0.30, 1.42 + rootz), (1.0, 0.3, 0.1))
    rig.grip("R", 30, thumb=16)
    rig.grip("L", 30, thumb=16)
    return rig


def pose_stretch(rig, up=1.0, floor=True):
    """Estiron de manana: brazos arriba, cabeza atras, de puntillas."""
    rig.reset()
    rootz = 0.02 * up if floor else ROOT_STOOL
    rig.root(0, 0, rootz)
    rig.bend("Abdomen", (1, 0, 0), -4 * up)
    rig.bend("Torso", (1, 0, 0), -5 * up)
    rig.bend("Head", (1, 0, 0), -14 * up)
    rig.arms("R", (-0.30, -0.06, 2.10 + 0.10 * up), (-1.0, 0.4, 0.2))
    rig.arms("L", (0.30, -0.06, 2.10 + 0.10 * up), (1.0, 0.4, 0.2))
    rig.grip("R", 6, thumb=-20)
    rig.grip("L", 6, thumb=-20)
    return rig


def pose_look(rig, side=0.0, floor=True):
    """Mirada a los lados: buscar (comedia de espera)."""
    rig.reset()
    rootz = 0.0 if floor else ROOT_STOOL
    rig.root(0, 0, rootz)
    rig.bend("Abdomen", (1, 0, 0), -2)
    rig.bend("Torso", (1, 0, 0), -3)
    rig.bend("Head", (1, 0, 0), -4)
    rig.bend("Head", (0, 0, 1), 26 * side)
    rig.arms("R", (-0.18, -0.14, 1.12 + rootz), (-1.0, 0.3, 0.0))
    rig.arms("L", (0.18, -0.14, 1.12 + rootz), (1.0, 0.3, 0.0))
    rig.grip("L", 20)
    rig.grip("R", 24, thumb=10)
    return rig


def pose_dust(rig, t=0.0, floor=True):
    """Soplete de manos: listo para otra cosa."""
    rig.reset()
    rootz = 0.0 if floor else ROOT_STOOL
    rig.root(0, 0, rootz)
    rig.bend("Abdomen", (1, 0, 0), -2)
    rig.bend("Torso", (1, 0, 0), -3)
    rig.bend("Head", (1, 0, 0), -6)
    rig.bend("Head", (0, 0, 1), -8)
    dx = 0.05 * t
    rig.arms("R", (-0.06 - dx, -0.30 + 0.02 * t, 1.30 + 0.06 * t + rootz),
             (-1.0, 0.2, 0.4))
    rig.arms("L", (0.06 + dx, -0.30 - 0.02 * t, 1.30 + 0.06 * t + rootz),
             (1.0, 0.2, 0.4))
    rig.grip("R", 10, thumb=-8)
    rig.grip("L", 10, thumb=-8)
    return rig


# --------------------------------------------------------------------------- #
# luces de la sala (estados absolutos; P2 usaba relativos a su propia linea)
# --------------------------------------------------------------------------- #
ROOM = {
    #                techo  ventana  relleno  mundo
    "dim":    dict(ceil=90,  win=330, rim=120, world=0.55),
    "day":    dict(ceil=160, win=420, rim=140, world=0.90),
    "bright": dict(ceil=300, win=510, rim=205, world=1.18),
}


def key_room(frame, level):
    """Estado absoluto de la sala. Cambia solo en beats, nunca a mitad."""
    v = ROOM[level]
    for name, energy in (("P2-ceil", v["ceil"]),
                          ("P2-winlight", v["win"]),
                          ("P2-rimlight", v["rim"])):
        ob = bpy.data.objects.get(name)
        if ob is None:
            print("@@WARN@@", "falta luz", name)
            continue
        ob.data.energy = energy
        ob.data.keyframe_insert("energy", frame=frame)
    world = bpy.context.scene.world
    if world and world.use_nodes:
        bg = world.node_tree.nodes["Background"].inputs[1]
        bg.default_value = v["world"]
        bg.keyframe_insert("default_value", frame=frame)


def lamp_materials():
    """Prepara la pantalla de la lámpara (material Light con emision)."""
    outer = bpy.data.materials.get("Grey.001")
    if outer:
        b = next((n for n in outer.node_tree.nodes
                  if n.type == "BSDF_PRINCIPLED"), None)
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


def key_light(frame, on, flicker=0.0):
    """Bombilla: luz puntual + pantalla + vidrio, con la misma intencion."""
    bulb = bpy.data.objects.get("P2-bulb")
    if bulb is not None:
        bulb.data.energy = (520.0 if on else 0.0) * flicker
        bulb.data.keyframe_insert("energy", frame=frame)
    shade = bpy.data.materials.get("Light")
    if shade and shade.use_nodes:
        b = next((n for n in shade.node_tree.nodes
                  if n.type == "BSDF_PRINCIPLED"), None)
        if b:
            b.inputs["Emission Strength"].default_value = (7.0 if on else 0.0) * flicker
            b.inputs["Emission Strength"].keyframe_insert("default_value", frame=frame)
    glass = bpy.data.materials.get("P2-bulb-mat")
    if glass and glass.use_nodes:
        b = next((n for n in glass.node_tree.nodes
                  if n.type == "BSDF_PRINCIPLED"), None)
        if b:
            b.inputs["Emission Strength"].default_value = (22.0 if on else 0.0) * flicker
            b.inputs["Emission Strength"].keyframe_insert("default_value", frame=frame)


# --------------------------------------------------------------------------- #
# prop: destornillador en la mano derecha (portado de p2/anim.py)
# --------------------------------------------------------------------------- #
def add_screwdriver(arm):
    for nm in ("P2-sd-handle", "P2-sd-shaft"):
        ob = bpy.data.objects.get(nm)
        if ob:
            bpy.data.objects.remove(ob, do_unlink=True)

    def flat(name, color, rough):
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        m.use_nodes = True
        b = next((n for n in m.node_tree.nodes
                  if n.type == "BSDF_PRINCIPLED"), None)
        if b is not None:
            b.inputs["Base Color"].default_value = (*color, 1)
            b.inputs["Roughness"].default_value = rough
        m.diffuse_color = (*color, 1)
        return m

    import bmesh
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
        ob.parent = arm
        ob.parent_type = "BONE"
        ob.parent_bone = "Wrist.R"
        ob.matrix_parent_inverse = Matrix.Identity(4)
        ob.rotation_mode = "XYZ"
        ob.rotation_euler = (math.radians(-90), 0, 0)
        ob.location = (0, 0.035, z0)
    return None


# --------------------------------------------------------------------------- #
# camaras y montaje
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


def marker(sc, frame, cam, tag):
    mk = sc.timeline_markers.new("%s@%d" % (tag, frame), frame=frame)
    mk.camera = cam
    return mk


# --------------------------------------------------------------------------- #
# curvas: eases y pausas comicas
# --------------------------------------------------------------------------- #
def polish(arm):
    """Brazo y camaras en AUTO_CLAMPED: ease in/out en cada transicion.
    Nada interpola lineal (regla de timing de la fase)."""
    acts = []
    if arm.animation_data and arm.animation_data.action:
        acts.append(arm.animation_data.action)
    for ob in bpy.context.scene.objects:
        if ob.type == "CAMERA" and ob.animation_data and ob.animation_data.action:
            acts.append(ob.animation_data.action)
    seen = set()
    for act in acts:
        if id(act) in seen or act.name in seen:
            continue
        seen.add(act.name)
        for fc in C.action_fcurves(act):
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = "AUTO_CLAMPED"
                kp.handle_right_type = "AUTO_CLAMPED"
    return True


def hold(arm, frame, channels=("location",)):
    """Pausa comica: el valor se mantiene EXACTO hasta la siguiente clave
    (CONSTANTE). Usar en el frame donde empieza la pausa."""
    ad = arm.animation_data
    if not ad or not ad.action:
        return False
    for fc in C.action_fcurves(ad.action):
        if not channels or fc.data_path.endswith(tuple(channels)):
            for kp in fc.keyframe_points:
                if abs(kp.co[0] - frame) < 1e-6:
                    kp.interpolation = "CONSTANT"
    return True


# --------------------------------------------------------------------------- #
# NLA: montar un clip del kit en una pista
# --------------------------------------------------------------------------- #
def nla_strip(arm, track_name, action_name, start, scale=1.0,
              blend_in=0, blend_out=0):
    """Pone un clip (SRV_*) en la pista NLA `track_name` desde el frame
    `start`. Para reutilizar el kit en escenas de campana."""
    act = bpy.data.actions.get(action_name)
    if act is None:
        print("@@WARN@@", "clip inexistente:", action_name)
        return None
    if arm.animation_data is None:
        arm.animation_data_create()
    tracks = arm.animation_data.nla_tracks
    tr = next((t for t in tracks if t.name == track_name), None)
    if tr is None:
        tr = tracks.new(track_name)
    strip = tr.strips.new(action_name, start, act)
    strip.scale = scale
    strip.blend_in = blend_in
    strip.blend_out = blend_out
    return strip


def list_clips(prefix="SRV_"):
    """Clips disponibles en el archivo (para reportes y manifiestos)."""
    out = []
    for act in bpy.data.actions:
        if act.name.startswith(prefix):
            end = 0
            for fc in C.action_fcurves(act):
                for kp in fc.keyframe_points:
                    end = max(end, kp.co[0])
            out.append({"name": act.name, "frames": int(end)})
    return sorted(out, key=lambda c: c["name"])
