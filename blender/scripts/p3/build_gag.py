"""Pilotos de comedia P3 (FASE 4.7): gag → pausa → reacción.

Tres escenas cortas (8–11 s a 30 fps, 1080×1920) sobre el set aprobado del
piloto P2 y el personaje AnimKit de la FASE 4.7 (expresiones + kit de clips).
Cada piloto demuestra un marco narrativo de `content-library/story-frameworks/`:

    --scene a   P3A «El apagón»       problem → solution
    --scene b   P3B «La bombilla dud»  before → after
    --scene c   P3C «Un día de técnico» day in the life (3 actos)

Regla de comedia de la fase (docs/produccion/ANIMACION_COMEDIA.md): el gag se
lee sin audio; la pausa ES el chiste (el público ríe en el silencio); la
reacción cierra el beat. El audio (SFX/música) se añade en Remotion y solo
refuerza: ~50 % de la gracia debe sobrevivir en mudo.

Montaje: abre la variante AnimKit, trae el set P2 (todo lo que no sea el
personaje), construye la actuación con `servi.animakit` + `servi.expressions`,
y guarda SOLO el derivado en storage/blender/p3/. Ni el AnimKit ni el set se
tocan.

    & $bl = "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe"
    $p3 = "D:\\servi-marketing\\storage\\blender\\p3"

    & $bl -b -P blender\\scripts\\p3\\build_gag.py -- --scene a --stills 30,92,110,144
    & $bl -b -P blender\\scripts\\p3\\build_gag.py -- --scene b --stills 64,98,172,206
    & $bl -b -P blender\\scripts\\p3\\build_gag.py -- --scene c --stills 18,88,171,240

    # secuencia completa (el render.py de P2 sirve igual para p3)
    & $bl -b -P blender\\scripts\\p2\\render.py -- --blend "$p3\\p3_a.blend" --out "$p3\\frames_a" --start 1 --end 270 --res 1080 --samples 16
"""
import math
import os
import sys

import bpy
from mathutils import Vector

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "blender", "scripts"))

from servi import animakit as AK      # noqa: E402
from servi import clips as CL         # noqa: E402
from servi import curves as C         # noqa: E402
from servi import expressions as EXE  # noqa: E402

FPS = 30

DEFAULT_ANIMKIT = os.path.join(
    "storage", "library", "quaternius", "modular-men", "variants",
    "Servi-Electricista-AnimKit.blend")
DEFAULT_SET = os.path.join("storage", "blender", "p2", "p2_scene.blend")


def arg(name, default=None):
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    for i, a in enumerate(argv):
        if a == name and i + 1 < len(argv):
            return argv[i + 1]
    return default


def resolve(path, ddrive):
    """Ruta del repo si existe; si no, la ruta D:\\ del equipo del proyecto."""
    cands = [os.path.join(REPO, path), os.path.join(r"D:\servi-marketing", path)]
    for c in cands:
        if os.path.isfile(c):
            return c
    return cands[0]


# --------------------------------------------------------------------------- #
# montaje base
# --------------------------------------------------------------------------- #
def append_set(setblend):
    """Trae el set P2 aprobado: todo objeto del archivo que NO sea el
    personaje (el AnimKit ya trae al electricista con sus nombres)."""
    have = set(bpy.data.objects.keys())
    with bpy.data.libraries.load(setblend, link=False) as (src, dst):
        want = [n for n in src.objects
                if n not in have and not n.startswith("P2-cam")]
        dst.objects = want
    sc = bpy.context.scene
    n = 0
    for ob in dst.objects:
        if ob is not None:
            sc.collection.objects.link(ob)
            n += 1
    print("@@SET@@", n, "objetos del set P2 <", setblend)
    return n


def make_world():
    """Mundo con los valores aprobados del set P2."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("P3-world")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.22, 0.22, 0.26, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    sc.world = w
    return w


def cut_to(arm, frame, loc):
    """Salto de posición exactamente en un corte de cámara."""
    arm.location = loc
    arm.keyframe_insert("location", frame=frame)
    arm.keyframe_insert("location", frame=frame + 1)
    AK.hold(arm, frame, channels=("location",))
    AK.hold(arm, frame + 1, channels=("location",))


def prop_state(ob, frame, visible):
    """Visibilidad de un prop a saltos (CONSTANTE, sin fundidos)."""
    if ob is None:
        return
    ob.hide_render = not visible
    ob.hide_viewport = not visible
    ob.keyframe_insert("hide_render", frame=frame)
    if ob.animation_data and ob.animation_data.action:
        for fc in C.action_fcurves(ob.animation_data.action):
            if fc.data_path != "hide_render":
                continue
            for kp in fc.keyframe_points:
                if abs(kp.co[0] - frame) < 1e-6:
                    kp.interpolation = "CONSTANT"


# --------------------------------------------------------------------------- #
# poses locales de los pilotos
# --------------------------------------------------------------------------- #
def pose_tap_palm(rig, t=0.0):
    """Golpecito de la herramienta contra la palma izquierda (inspección)."""
    rig.reset()
    rig.bend("Torso", (1, 0, 0), -2)
    rig.bend("Head", (1, 0, 0), 6)
    rig.bend("Head", (0, 0, 1), -8)
    rig.arms("L", (0.16, -0.28, 1.28), (1.0, 0.35, 0.6))
    rig.grip("L", 34, thumb=14)
    dz = 0.10 - 0.10 * t
    rig.arms("R", (0.10, -0.30, 1.36 + dz), (-1.0, 0.35, 0.5))
    rig.grip("R", 52, thumb=12)
    return rig


def pose_nod(rig, t=0.0):
    """Asentir: t = 1 cabeza abajo, t = 0 arriba."""
    rig.reset()
    rig.bend("Torso", (1, 0, 0), -3)
    rig.bend("Head", (1, 0, 0), -2 + 14 * t)
    rig.arms("R", (-0.18, -0.14, 1.12), (-1.0, 0.3, 0.0))
    rig.arms("L", (0.18, -0.14, 1.12), (1.0, 0.3, 0.0))
    rig.grip("R", 24, thumb=10)
    rig.grip("L", 20)
    return rig


def _floor(rig, fn, *a, **kw):
    """Ejecuta una pose de clip y la baja a la zona de aterrizaje del banco
    (y = -0.55 en espacio de armadura, donde dejan pose_land/pose_stand)."""
    fn(rig, *a, **kw)
    m = rig.pb["Root"].matrix.copy()
    m.translation = Vector((m.translation.x, -0.55, m.translation.z))
    rig.pb["Root"].matrix = m
    bpy.context.view_layer.update()
    return rig


# --------------------------------------------------------------------------- #
# motor de beats
# --------------------------------------------------------------------------- #
class Actor:
    """Cuerpo + cara + luces en una sola línea de tiempo."""

    def __init__(self, arm, ex):
        self.rig = AK.Rig(arm)
        self.ex = ex
        self.body = []
        self.face = []
        self.notes = []

    def K(self, frame, fn, *a, note=""):
        self.body.append((frame, fn, a))
        if note:
            self.notes.append((frame, note))

    def E(self, frame, preset):
        self.face.append((frame, preset))

    def blink(self, frame, back="rest"):
        self.face.append((frame, "blink"))
        self.face.append((frame + 3, back))

    def play(self):
        for frame, fn, a in sorted(self.body, key=lambda b: b[0]):
            fn(self.rig, *a)
            self.rig.key(frame)
        for frame, preset in sorted(self.face, key=lambda f: f[0]):
            self.ex.apply(frame, preset)
        for frame, note in self.notes:
            print("@@GAG@@", "f%03d" % frame, note)


# --------------------------------------------------------------------------- #
# P3A «El apagón» — problema → solución (270 f ≈ 9 s)
# --------------------------------------------------------------------------- #
def scene_a(sc, arm, ex):
    total = 270
    arm.location = (1.28, 1.02, 0)
    arm.rotation_euler = (0, 0, 0)

    cam_a = AK.make_cam("P3A-cam-a", 22)
    cam_b = AK.make_cam("P3A-cam-b", 34)
    cam_c = AK.make_cam("P3A-cam-c", 28)
    cam_d = AK.make_cam("P3A-cam-d", 28)
    AK.cam_move(cam_a, 1, (-1.35, -3.15, 1.55), (0.45, 1.05, 1.30),
                66, (-1.18, -2.98, 1.62), (0.50, 1.02, 1.34))
    AK.cam_move(cam_b, 67, (0.60, -2.20, 2.10), (1.10, 0.95, 1.95),
                104, (0.55, -2.10, 2.15), (1.12, 0.98, 1.98))
    AK.cam_move(cam_c, 105, (2.35, -1.95, 1.50), (1.28, 0.90, 1.45),
                160, (2.25, -1.88, 1.55), (1.30, 0.95, 1.50))
    AK.cam_move(cam_d, 161, (1.95, -2.65, 1.45), (1.28, 1.00, 1.50),
                total, (1.72, -2.50, 1.52), (1.30, 1.05, 1.55))
    sc.camera = cam_a
    AK.marker(sc, 1, cam_a, "a")
    AK.marker(sc, 67, cam_b, "b")
    AK.marker(sc, 105, cam_c, "c")
    AK.marker(sc, 161, cam_d, "d")

    ac = Actor(arm, ex)
    # trabajando con la lámpara encendida
    ac.K(1, AK.pose_work, 0.0, 0.0, 0.0, note="trabaja tranquilo")
    ac.K(12, AK.pose_work, 0.3, 0.008, 0.4)
    ac.K(24, AK.pose_work, 0.6, -0.006, 0.0)
    ac.K(36, AK.pose_work, 0.4, 0.01, 0.6)
    ac.K(48, AK.pose_work, 0.2, 0.0, 0.2)
    ac.K(60, AK.pose_work, 0.0, 0.0, 0.0, note="la luz parpadea y muere")
    # reacción: pausa + oops
    ac.K(68, AK.pose_recoil, 0.7, note="se aparta: oops")
    # gag: mantenimiento percusivo (golpecito técnico ×2)
    ac.K(78, AK.pose_tap, 0.55, 0.0, note="prepara el dedo")
    ac.K(86, AK.pose_tap, 0.25, 0.0)
    ac.K(92, AK.pose_tap, 0.0, 0.3, note="golpe 1 — nada (pausa)")
    ac.K(99, AK.pose_tap, 0.6, 0.0, note="silencio…")
    ac.K(105, AK.pose_tap, 0.0, 0.9, note="golpe 2 — ¡ESTALLA la luz!")
    # reacción y cierre
    ac.K(110, AK.pose_recoil, 1.0, note="reacción de sobresalto")
    ac.K(120, AK.pose_recoil, 0.35)
    ac.K(132, AK.pose_proud, 0.0, note="orgulloso")
    ac.K(144, AK.pose_celebrate, 1.0, True, note="celebra en el banco")
    ac.K(158, AK.pose_celebrate, 0.4, True)
    ac.K(174, AK.pose_proud, 0.8)
    ac.K(198, AK.pose_proud, 0.2)
    ac.K(226, AK.pose_celebrate, 0.35, True)
    ac.K(total, AK.pose_proud, 0.5, note="cierre a cámara")

    # luz: encendida → parpadea → muere → estalla con el golpe 2
    AK.key_light(1, True, 1.0)
    AK.key_room(1, "day")
    AK.key_light(54, True, 0.45)
    AK.key_light(57, False)
    AK.key_light(60, True, 0.25)
    AK.key_light(63, False)
    AK.key_room(66, "dim")
    AK.key_light(105, True, 1.0)
    AK.key_room(109, "bright")

    # cara
    ac.E(1, "focus")
    ac.E(36, "focus")
    ac.blink(44, "focus")
    ac.E(66, "oops")
    ac.E(78, "focus")
    ac.blink(88, "focus")
    ac.E(105, "surprise")
    ac.E(120, "happy")
    ac.blink(128, "happy")
    ac.E(144, "happy")
    ac.E(174, "proud")
    ac.E(226, "happy")
    ac.E(total, "proud")

    ac.play()
    return total


# --------------------------------------------------------------------------- #
# P3B «La bombilla dudosa» — antes → después (250 f ≈ 8,3 s)
# --------------------------------------------------------------------------- #
def scene_b(sc, arm, ex):
    total = 250
    arm.location = (1.28, 1.02, 0)
    arm.rotation_euler = (0, 0, 0)

    cam_a = AK.make_cam("P3B-cam-a", 24)
    cam_b = AK.make_cam("P3B-cam-b", 34)
    cam_c = AK.make_cam("P3B-cam-c", 26)
    cam_d = AK.make_cam("P3B-cam-d", 28)
    AK.cam_move(cam_a, 1, (-1.30, -3.05, 1.55), (0.90, 1.00, 1.55),
                44, (-1.20, -2.95, 1.60), (0.95, 1.00, 1.58))
    AK.cam_move(cam_b, 45, (0.70, -2.30, 1.90), (1.15, 1.05, 1.75),
                100, (0.65, -2.22, 1.94), (1.17, 1.08, 1.78))
    AK.cam_move(cam_c, 101, (2.45, -2.15, 1.30), (1.10, 0.55, 1.20),
                201, (2.35, -2.05, 1.35), (1.15, 0.60, 1.25))
    AK.cam_move(cam_d, 202, (1.85, -2.70, 1.45), (1.20, 0.85, 1.45),
                total, (1.65, -2.55, 1.52), (1.22, 0.95, 1.50))
    sc.camera = cam_a
    AK.marker(sc, 1, cam_a, "a")
    AK.marker(sc, 45, cam_b, "b")
    AK.marker(sc, 101, cam_c, "c")
    AK.marker(sc, 202, cam_d, "d")

    ac = Actor(arm, ex)
    # ANTES: sala apagada, instala la bombilla
    ac.K(1, AK.pose_work, 0.0, 0.0, 0.0, note="antes: penumbra, instala")
    ac.K(12, AK.pose_work, 0.45, 0.01, 0.3)
    ac.K(24, AK.pose_work, 0.7, -0.006, 0.0)
    ac.K(36, AK.pose_work, 0.3, 0.004, 0.5)
    ac.K(44, AK.pose_proud, 0.0, note="listo… mira la lámpara (pausa)")
    # gag 1: nada. golpecitos
    ac.K(56, AK.pose_tap, 0.5, 0.0, note="desconfía")
    ac.K(64, AK.pose_tap, 0.0, 0.2, note="golpe 1 — nada")
    ac.K(72, AK.pose_tap, 0.7, 0.0)
    ac.K(80, AK.pose_tap, 0.0, 0.8, note="golpe 2 — nada (pausa larga)")
    ac.K(90, AK.pose_tap, 0.45, 0.0)
    # gag 2: encogido
    ac.K(98, AK.pose_shrug, 1.0, 12.0, note="encogido: no funcionó")
    ac.K(106, AK.pose_shrug, 0.25, -6.0)
    # se rinde: baja y se limpia las manos
    ac.K(114, AK.pose_crouch, 1.0, note="baja del banco")
    ac.K(121, AK.pose_step, 0.26, 0.02)
    ac.K(128, AK.pose_step, 0.42, 0.03)
    ac.K(135, AK.pose_land, 1.0)
    ac.K(144, AK.pose_land, 0.3)
    ac.K(156, _floor, CL.pose_dust, 0.0, note="se limpia las manos: se rinde")
    ac.K(164, _floor, CL.pose_dust, 0.55)
    ac.K(172, _floor, CL.pose_dust, 1.0)
    ac.K(180, _floor, CL.pose_dust, 0.45)
    ac.K(188, _floor, CL.pose_dust, 0.85)
    ac.K(196, _floor, CL.pose_dust, 0.15)
    # DESPUÉS: la luz estalla sola cuando ya no la espera
    ac.K(206, _floor, CL.pose_surprise, 1.0, note="¡estalla sola! sorpresa")
    ac.K(216, _floor, CL.pose_surprise, 0.55)
    ac.K(226, AK.pose_thumbs, 0.2, note="pulgar arriba")
    ac.K(238, AK.pose_thumbs, 0.6)
    ac.K(total, AK.pose_present, 1.0, -12, -8, 0.4, note="presenta: después")

    # luz: muerta todo el ANTES; estalla en f202 (timing cómico)
    AK.key_light(1, False)
    AK.key_room(1, "dim")
    AK.key_light(202, True, 1.0)
    AK.key_room(206, "bright")

    ac.E(1, "focus")
    ac.E(44, "rest")
    ac.E(56, "oops")
    ac.E(64, "focus")
    ac.blink(74, "focus")
    ac.E(98, "oops")
    ac.E(114, "focus")
    ac.E(156, "rest")
    ac.blink(170, "rest")
    ac.E(206, "surprise")
    ac.E(220, "happy")
    ac.E(226, "proud")
    ac.blink(240, "proud")
    ac.E(total, "happy")

    ac.play()
    return total


# --------------------------------------------------------------------------- #
# P3C «Un día de técnico» — día en la vida, 3 actos (330 f ≈ 11 s)
# --------------------------------------------------------------------------- #
def scene_c(sc, arm, ex):
    total = 330
    # acto 1: centro de la sala
    arm.location = (0.10, 1.35, 0)
    arm.rotation_euler = (0, 0, 0)

    cam_a = AK.make_cam("P3C-cam-a", 24)
    cam_b = AK.make_cam("P3C-cam-b", 30)
    cam_c = AK.make_cam("P3C-cam-c", 26)
    AK.cam_move(cam_a, 1, (-1.10, -2.40, 1.50), (0.10, 1.35, 1.20),
                110, (-0.95, -2.30, 1.56), (0.12, 1.35, 1.24))
    AK.cam_move(cam_b, 111, (2.15, -1.45, 1.45), (1.70, 0.95, 1.30),
                220, (2.05, -1.38, 1.50), (1.72, 0.97, 1.33))
    AK.cam_move(cam_c, 221, (0.55, -2.85, 1.55), (0.90, 0.85, 1.45),
                total, (0.78, -2.58, 1.62), (0.92, 0.92, 1.50))
    sc.camera = cam_a
    AK.marker(sc, 1, cam_a, "acto1")
    AK.marker(sc, 111, cam_b, "acto2")
    AK.marker(sc, 221, cam_c, "acto3")

    # el destornillador solo existe en el acto 2 (mediodía)
    AK.add_screwdriver(arm)
    for nm in ("P2-sd-handle", "P2-sd-shaft"):
        ob = bpy.data.objects.get(nm)
        prop_state(ob, 1, False)
        prop_state(ob, 111, True)
        prop_state(ob, 221, False)

    ac = Actor(arm, ex)
    # ACTO 1 · mañana: estirón, mirar, saludo
    ac.K(1, CL.pose_neutral, 0.0, 0.4, note="mañana: somnoliento")
    ac.K(10, CL.pose_breathe, 0.35)
    ac.K(18, AK.pose_stretch, 1.0, True, note="estirón")
    ac.K(27, AK.pose_stretch, 0.8, True)
    ac.K(36, AK.pose_stretch, 0.2, True)
    ac.K(46, AK.pose_look, 0.85, True, note="mira la sala")
    ac.K(56, AK.pose_look, -0.85, True)
    ac.K(64, AK.pose_look, 0.0, True)
    ac.K(74, CL.pose_wave_arm, 0.0, 0.15, note="saludo del día")
    ac.K(80, CL.pose_wave_arm, -0.15, 0.35, -0.3)
    ac.K(88, CL.pose_wave_arm, 1.2, 0.0, 0.5)
    ac.K(96, CL.pose_wave_arm, 1.0, 0.0, 0.3, 0.05)
    ac.K(104, CL.pose_wave_arm, 1.0, 0.0, 0.25, -0.05)
    ac.K(110, CL.pose_neutral, 0.0, 0.0)

    # ACTO 2 · mediodía: en la caja de herramientas
    cut_to(arm, 111, (1.70, 0.95, 0))
    ac.K(118, AK.pose_inspect, 0.0, 0.0, True, note="mediodía: inspecciona")
    ac.K(130, AK.pose_inspect, 0.5, 0.15, True)
    ac.K(142, AK.pose_inspect, 1.0, -0.30, True)
    ac.K(154, AK.pose_inspect, 0.9, 0.25, True)
    ac.K(166, pose_tap_palm, 0.0, note="golpecito en la palma ×2")
    ac.K(171, pose_tap_palm, 1.0)
    ac.K(177, pose_tap_palm, 0.2)
    ac.K(182, pose_tap_palm, 1.0)
    ac.K(188, pose_tap_palm, 0.1)
    ac.K(198, pose_nod, 0.0, note="asiente: está buena")
    ac.K(204, pose_nod, 1.0)
    ac.K(210, pose_nod, 0.15)
    ac.K(216, pose_nod, 0.6)
    ac.K(220, CL.pose_dust, 0.35, note="cierra la mañana")

    # ACTO 3 · tarde: la sala encendida, cierre a cámara
    cut_to(arm, 221, (0.90, 0.60, 0))
    ac.K(230, CL.pose_present_clip, 0.2, 0.0, note="tarde: presenta el día")
    ac.K(240, CL.pose_present_clip, 1.0, 1.0)
    ac.K(252, CL.pose_present_clip, 1.0, 0.2)
    ac.K(262, CL.pose_thumbs_clip, 0.0, 0.0, note="pulgar arriba")
    ac.K(272, CL.pose_thumbs_clip, 1.0, 0.0)
    ac.K(282, CL.pose_thumbs_clip, 0.9, 0.0)
    ac.K(292, AK.pose_bow, 0.0, True, note="gracias")
    ac.K(300, AK.pose_bow, 1.0, True)
    ac.K(310, AK.pose_bow, 0.25, True)
    ac.K(318, CL.pose_wave_arm, 0.9, 0.0, 0.2)
    ac.K(324, CL.pose_wave_arm, 1.0, 0.0, 0.25, 0.05)
    ac.K(total, CL.pose_neutral, 0.0, 0.0, note="cierre")

    # luz: mañana día → mediodía igual → tarde: lámpara + sala brillante
    AK.key_light(1, False)
    AK.key_room(1, "day")
    AK.key_light(224, True, 1.0)
    AK.key_room(224, "bright")

    ac.E(1, "rest")
    ac.E(18, "focus")
    ac.E(36, "rest")
    ac.blink(50, "rest")
    ac.E(88, "happy")
    ac.E(110, "rest")
    ac.E(118, "focus")
    ac.blink(150, "focus")
    ac.E(166, "focus")
    ac.E(198, "happy")
    ac.E(220, "rest")
    ac.E(230, "proud")
    ac.E(262, "proud")
    ac.blink(278, "proud")
    ac.E(292, "happy")
    ac.E(318, "happy")
    ac.E(total, "proud")

    ac.play()
    return total


SCENES = {
    "a": (scene_a, "P3A-ElApagon", "problem-solution", (30, 92, 110, 144)),
    "b": (scene_b, "P3B-LaBombillaDudosa", "before-after", (64, 98, 172, 206)),
    "c": (scene_c, "P3C-UnDiaDeTecnico", "day-in-the-life", (18, 88, 171, 240)),
}


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def cam_for_frame(sc, f):
    best = None
    for mk in sc.timeline_markers:
        if mk.frame <= f and mk.camera:
            if best is None or mk.frame > best.frame:
                best = mk
    return best.camera if best else sc.camera


def main():
    key = arg("--scene", "a")
    if key not in SCENES:
        print("@@ERROR@@", "escena desconocida:", key,
              "· disponibles:", ", ".join(sorted(SCENES)))
        return
    fn, slug, framework, still_frames = SCENES[key]

    animkit = arg("--animkit") or resolve(
        DEFAULT_ANIMKIT, r"D:\servi-marketing")
    setblend = arg("--set") or resolve(DEFAULT_SET, r"D:\servi-marketing")
    for path, what in ((animkit, "variante AnimKit"), (setblend, "set P2")):
        if not os.path.isfile(path):
            print("@@ERROR@@", "no existe la", what, ":", path)
            print("@@ERROR@@", "genera primero: build_animation_kit.py / "
                  "p2/build_scene.py")
            return

    print("@@BUILD@@", slug, "· marco:", framework)
    bpy.ops.wm.open_mainfile(filepath=animkit)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.render.fps = FPS
    sc.frame_start = 1

    append_set(setblend)
    make_world()

    arm = bpy.data.objects.get("CharacterArmature")
    if arm is None:
        print("@@ERROR@@", "sin CharacterArmature en el AnimKit")
        return
    arm.animation_data_clear()

    AK.lamp_materials()
    ex = EXE.prepare(arm)
    if not ex.ok:
        print("@@WARN@@", "sin rostro cartoon: los pilotos salen sin cara "
              "(regenerar la variante cartoon con rostro)")

    total = fn(sc, arm, ex)
    sc.frame_end = total
    AK.polish(arm)

    # render: vertical 9:16, EEVEE, AgX (igual que P2)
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

    out = arg("--out") or os.path.join(
        REPO, "storage", "blender", "p3", "p3_%s.blend" % key)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print("@@SAVED@@", out)
    print("@@PILOT@@", slug, "·", total, "f ·", round(total / FPS, 1), "s ·",
          framework)

    stills = arg("--stills")
    if stills:
        frames = [int(x) for x in stills.split(",") if x.strip()] \
            or list(still_frames)
        base = arg("--still-dir") or os.path.join(
            REPO, "storage", "blender", "p3", "stills_%s" % key)
        os.makedirs(base, exist_ok=True)
        sc.render.resolution_x = 540
        sc.render.resolution_y = 960
        sc.eevee.taa_render_samples = 20
        for f in frames:
            sc.frame_set(f)
            sc.camera = cam_for_frame(sc, f)
            sc.render.filepath = os.path.join(base, "gag_%03d.png" % f)
            bpy.ops.render.render(write_still=True)
            print("@@STILL@@", "gag_%03d.png" % f)


main()
