"""Motor de animación de Mateo.

Tres decisiones que hacen la diferencia entre una actuación y una demo:

**Rotaciones en ejes del mundo, no en ejes locales del hueso.** Un hueso vertical
tiene un eje de roll ambiguo; si se anima en local, "inclinar la cabeza" depende
de cómo quedó el roll. Aquí se escribe `rot(pb, pitch, roll, yaw)` en grados
sobre X/Y/Z del mundo y la matriz se convierte al espacio del hueso. Así
`pitch > 0` siempre inclina hacia adelante, y la animación se puede leer.

**Interpolación de Hermite con tangentes, no smoothstep entre claves.** El
smoothstep frena en cada clave y la actuación se ve a saltos. Con tangentes
centradas (Catmull-Rom) la velocidad es continua.

**Capas procedurales encima de las claves.** Respiración, vaivén de cadera y
parpadeo se suman por frame: eso es lo que quita el aspecto de maniquí y no
requiere autorar un solo keyframe más.
"""
import math

import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

FPS = 30

# --------------------------------------------------------------------------- #
# pose base
# --------------------------------------------------------------------------- #
REST_HAND = {"L": Vector((0.379, -0.028, 0.886)),
             "R": Vector((-0.379, -0.028, 0.886))}
REST_FOOT = {"L": Vector((0.112, 0.020, 0.100)),
             "R": Vector((-0.112, 0.020, 0.100))}

BASE = {
    "rootZ": 0.0, "rootY": 0.0, "rootRX": 0.0, "rootRZ": 0.0,
    "hipX": 0.0, "hipY": 0.0, "hipZ": 0.0,
    "hipRX": 0.0, "hipRY": 0.0, "hipRZ": 0.0,
    "spineRX": 0.0, "spineRY": 0.0, "spineRZ": 0.0,
    "chestRX": 0.0, "chestRY": 0.0, "chestRZ": 0.0,
    "neckRX": 0.0, "neckRY": 0.0, "neckRZ": 0.0,
    "headRX": 0.0, "headRY": 0.0, "headRZ": 0.0,
    "handLX": 0.379, "handLY": -0.028, "handLZ": 0.886,
    "handRX": -0.379, "handRY": -0.028, "handRZ": 0.886,
    "handRLX": 0.0, "handRLY": 0.0, "handRLZ": 0.0,
    "handRRX": 0.0, "handRRY": 0.0, "handRRZ": 0.0,
    "footLX": 0.112, "footLY": 0.020, "footLZ": 0.100,
    "footRX": -0.112, "footRY": 0.020, "footRZ": 0.100,
    "footRLX": 0.0, "footRLY": 0.0, "footRLZ": 0.0,
    "footRRX": 0.0, "footRRY": 0.0, "footRRZ": 0.0,
    "curlL": 0.18, "curlR": 0.18, "thumbL": 0.20, "thumbR": 0.20,
    "jaw": 0.0, "smile": 0.0, "blinkL": 0.0, "blinkR": 0.0,
    "browsUp": 0.0, "browsDown": 0.0, "mouthWide": 0.0, "lipsPress": 0.0,
    "breath": 1.0, "sway": 1.0,
    "eyeYaw": 0.0, "eyePitch": 0.0,
}


# --------------------------------------------------------------------------- #
# interpolacion
# --------------------------------------------------------------------------- #
def _hermite(p0, p1, m0, m1, t, dt):
    t2 = t * t
    t3 = t2 * t
    h00 = 2 * t3 - 3 * t2 + 1
    h10 = t3 - 2 * t2 + t
    h01 = -2 * t3 + 3 * t2
    h11 = t3 - t2
    return h00 * p0 + h10 * dt * m0 + h01 * p1 + h11 * dt * m1


def sample_keys(keys, frame, channel):
    """Catmull-Rom sobre una lista ordenada de (frame, dict).

    Solo cuentan las claves que DEFINEN el canal. Antes se rellenaba con el
    valor por defecto, y entonces una clave que solo traia el parpadeo ponia
    a cero todos los demas canales: la actuacion entera volvia al reposo en
    cada parpadeo.
    """
    if not keys:
        return BASE.get(channel, 0.0)
    pts = [(k[0], float(k[1][channel])) for k in keys if channel in k[1]]
    if not pts:
        return BASE.get(channel, 0.0)
    if frame <= pts[0][0]:
        return pts[0][1]
    if frame >= pts[-1][0]:
        return pts[-1][1]
    i = 0
    while i < len(pts) - 1 and pts[i + 1][0] < frame:
        i += 1
    t0, p0 = pts[i]
    t1, p1 = pts[i + 1]
    t_prev, p_prev = pts[max(0, i - 1)]
    t_next, p_next = pts[min(len(pts) - 1, i + 2)]
    dt = max(1e-6, t1 - t0)
    m0 = (p1 - p_prev) / max(1e-6, t1 - t_prev)
    m1 = (p_next - p0) / max(1e-6, t_next - t0)
    t = (frame - t0) / dt
    return _hermite(p0, p1, m0, m1, t, dt)


# --------------------------------------------------------------------------- #
# rig
# --------------------------------------------------------------------------- #
def _fcurves(action):
    """F-curves de una accion, con o sin capas.

    Blender 5.x guarda las curvas en capas -> tiras -> channelbags y ya no
    expone `action.fcurves`. El codigo nuevo tiene que servir igual en las dos
    formas, porque los archivos antiguos siguen abriendose con la API plana.
    """
    flat = getattr(action, "fcurves", None)
    if flat is not None and len(flat):
        return list(flat)
    out = []
    for layer in getattr(action, "layers", []):
        for strip in getattr(layer, "strips", []):
            for bag in getattr(strip, "channelbags", []):
                out.extend(bag.fcurves)
    return out


class Rig:
    def __init__(self, arm, body):
        self.arm = arm
        self.body = body
        for pb in arm.pose.bones:
            pb.rotation_mode = "QUATERNION"
        self.keys = {}
        if body.data.shape_keys:
            for kb in body.data.shape_keys.key_blocks:
                self.keys[kb.name] = kb

    # -- helpers ------------------------------------------------------------
    @staticmethod
    def _rot_world(pb, rx, ry, rz):
        """Rotacion (grados) sobre ejes del mundo, convertida al espacio del hueso."""
        if rx == 0 and ry == 0 and rz == 0:
            pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
            return
        R = Euler((math.radians(rx), math.radians(ry), math.radians(rz)),
                  "XYZ").to_matrix()
        ML = pb.bone.matrix_local.to_3x3()
        q = (ML.inverted() @ R @ ML).to_quaternion()
        pb.rotation_quaternion = q

    @staticmethod
    def _place(pb, world):
        ML = pb.bone.matrix_local.to_3x3()
        delta = Vector(world) - pb.bone.head_local
        pb.location = ML.inverted() @ delta

    # -- aplicar ------------------------------------------------------------
    def apply(self, p):
        self.arm.location = Vector((0.0, p["rootY"], p["rootZ"]))
        self._rot_world(self.arm.pose.bones["root"], 0, 0, p["rootRZ"])

        b = self.arm.pose.bones
        b["hips"].matrix_basis = Matrix.Identity(4)
        self._rot_world(b["hips"], p["hipRX"], p["hipRY"], p["hipRZ"])
        self._rot_world(b["spine"], p["spineRX"], p["spineRY"], p["spineRZ"])
        self._rot_world(b["chest"], p["chestRX"], p["chestRY"], p["chestRZ"])
        self._rot_world(b["neck"], p["neckRX"], p["neckRY"], p["neckRZ"])
        self._rot_world(b["head"], p["headRX"], p["headRY"], p["headRZ"])
        self._rot_world(b["jaw"], max(0.0, p["jaw"]) * 7.0, 0, 0)

        # traslacion de cadera (sin rotar el resto del cuerpo)
        hips = b["hips"]
        hips.location = hips.bone.matrix_local.to_3x3().inverted() @ Vector(
            (p["hipX"], p["hipY"], p["hipZ"]))

        for side in ("L", "R"):
            pbh = b[f"IK_hand.{side}"]
            self._place(pbh, (p["handLX"], p["handLY"], p["handLZ"]) if side == "L"
                        else (p["handRX"], p["handRY"], p["handRZ"]))
            self._rot_world(pbh,
                            p[f"handRLX"] if side == "L" else p[f"handRRX"],
                            p[f"handRLY"] if side == "L" else p[f"handRRY"],
                            p[f"handRLZ"] if side == "L" else p[f"handRRZ"])
            pbf = b[f"IK_foot.{side}"]
            self._place(pbf, (p["footLX"], p["footLY"], p["footLZ"]) if side == "L"
                        else (p["footRX"], p["footRY"], p["footRZ"]))
            self._rot_world(pbf,
                            p[f"footRLX"] if side == "L" else p[f"footRRX"],
                            p[f"footRLY"] if side == "L" else p[f"footRRY"],
                            p[f"footRLZ"] if side == "L" else p[f"footRRZ"])

        for side in ("L", "R"):
            s = 1.0 if side == "L" else -1.0
            curl = p["curlL"] if side == "L" else p["curlR"]
            thumb = p["thumbL"] if side == "L" else p["thumbR"]
            # La palma mira hacia el cuerpo (-X), asi que la flexion de los
            # dedos es una rotacion sobre el eje Y del mundo, no sobre el X
            # local: en X local los dedos se abren de lado como un abanico.
            for f in ("index", "middle", "ring", "pinky"):
                for i, deg in ((1, 62.0), (2, 72.0), (3, 44.0)):
                    pb = b.get(f"{f}_{i:02d}.{side}")
                    if pb:
                        self._rot_world(pb, 0.0, s * deg * curl, 0.0)
            # el pulgar suma un poco de Z para cruzar hacia la palma
            for i, deg in ((1, 34.0), (2, 40.0), (3, 26.0)):
                pb = b.get(f"thumb_{i:02d}.{side}")
                if pb:
                    self._rot_world(pb, 0.0, s * deg * thumb, s * 14.0 * thumb)

        # mirada
        for side in ("L", "R"):
            pb = b.get(f"eye.{side}")
            if pb:
                self._rot_world(pb, p["eyePitch"], 0.0, p["eyeYaw"])

        # cara
        for name, key in (("blink_L", "blinkL"), ("blink_R", "blinkR"),
                          ("smile", "smile"), ("brows_up", "browsUp"),
                          ("brows_down", "browsDown"), ("mouth_wide", "mouthWide"),
                          ("lips_press", "lipsPress")):
            kb = self.keys.get(name)
            if kb is not None:
                kb.value = max(0.0, min(1.0, p[key]))

    # -- procedural ---------------------------------------------------------
    @staticmethod
    def overlays(frame, p):
        t = frame / FPS
        breath = p["breath"]
        sway = p["sway"]
        # respiracion: 4,2 s, sube el pecho y baja minimamente la cadera
        ph = 2 * math.pi * t / 4.2
        p["chestRX"] += 1.05 * breath * math.sin(ph)
        p["neckRX"] += -0.45 * breath * math.sin(ph + 0.6)
        p["hipZ"] += 0.0035 * breath * math.sin(ph + 0.9)
        p["chestRZ"] += 0.35 * breath * math.sin(ph * 0.5)
        # vaiven de peso: dos frecuencias incomensurables
        p["hipRY"] += 0.55 * sway * math.sin(2 * math.pi * t / 7.3)
        p["hipRZ"] += 0.45 * sway * math.sin(2 * math.pi * t / 9.1 + 1.2)
        p["headRY"] += -0.70 * sway * math.sin(2 * math.pi * t / 7.3 + 0.5)
        p["headRZ"] += 0.55 * sway * math.sin(2 * math.pi * t / 9.1 + 2.0)
        # micro-deriva de manos
        p["handLX"] += 0.0025 * sway * math.sin(2 * math.pi * t / 5.7)
        p["handRX"] += 0.0025 * sway * math.sin(2 * math.pi * t / 6.3 + 0.8)
        return p

    def params(self, keys, frame):
        p = {k: sample_keys(keys, frame, k) for k in BASE}
        return self.overlays(frame, p)

    def bake(self, keys, f0, f1, name="MATEO_Action"):
        action = bpy.data.actions.new(name)
        self.arm.animation_data_create()
        self.arm.animation_data.action = action
        try:
            slot = action.slots.new(id_type="OBJECT", name="Mateo")
            self.arm.animation_data.action_slot = slot
        except (AttributeError, TypeError):
            pass
        for f in range(f0, f1 + 1):
            p = self.params(keys, f)
            self.apply(p)
            for pb in self.arm.pose.bones:
                pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)
                if pb.name.startswith(("IK_", "hips", "root")):
                    pb.keyframe_insert("location", frame=f, group=pb.name)
            if self.body.data.shape_keys:
                for kb in self.body.data.shape_keys.key_blocks:
                    if kb.name == "Basis":
                        continue
                    kb.keyframe_insert("value", frame=f)
        for fc in _fcurves(action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
        return action
