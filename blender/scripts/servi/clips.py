"""Kit de clips de actuación Servi (FASE 4.7).

Doce clips de cuerpo completo, autorados sobre el lenguaje de `servi.animakit`
y guardados como **Acciones** (`SRV_*`) dentro de la variante AnimKit del
personaje. Cualquier escena futura los reutiliza montándolos en el NLA
(`animakit.nla_strip`) o leyendo sus beats directamente.

Reglas del kit:

- Los clips se autoran en el **origen** (de pie, root 0,0,0): la escena los
  posiciona con `arm.location` o el NLA; el clip nunca decide dónde vive.
- Un clip = una intención (saludar, celebrar, sorprenderse…). La comedia
  nace del **timing**: anticipación → acción (con overshoot) → settle, y
  pausas con `hold` donde el público ríe.
- Todos los clips pasan por `animakit.polish()`: ease in/out en todo, nada
  lineal.
- Idempotente: reconstruir un clip reemplaza su Acción; las 24 acciones del
  pack Quaternius (Idle, Walk, Run…) se conservan intactas — este kit añade
  actuación de campaña, no locomoción.

Lista (duraciones a 30 fps):

| Clip | Frames | Uso típico |
|---|---|---|
| SRV_idle_breathe | 96 | esperas, respiración y peso |
| SRV_wave_welcome | 66 | saludo de apertura |
| SRV_thumbs_up | 42 | cierre de trabajo bien hecho |
| SRV_inspect_tool | 96 | revisar herramienta |
| SRV_tap_fix | 36 | mantenimiento percusivo (gag) |
| SRV_react_surprise | 30 | reacción a gag |
| SRV_react_shrug | 54 | «no salió» cómico |
| SRV_celebrate_win | 54 | celebración del logro |
| SRV_present_open | 48 | presentar el resultado |
| SRV_bow_thanks | 48 | agradecimiento |
| SRV_look_around | 66 | buscar (comedia de espera) |
| SRV_dust_hands | 42 | limpiarse las manos |
"""
import bpy

from . import animakit as AK


# --------------------------------------------------------------------------- #
# poses de clip (en el origen, reutilizables en cualquier escena)
# --------------------------------------------------------------------------- #
def pose_neutral(rig, lift=0.0, lean=0.0):
    """De pie, relajado. Base de todos los clips."""
    rig.reset()
    rig.bend("Abdomen", (1, 0, 0), -2 + lean)
    rig.bend("Torso", (1, 0, 0), -3)
    rig.bend("Chest", (1, 0, 0), -1)
    rig.bend("Head", (1, 0, 0), -3)
    rig.arms("R", (-0.18, -0.14, 1.12 + lift), (-1.0, 0.3, 0.0))
    rig.arms("L", (0.18, -0.14, 1.12 + lift), (1.0, 0.3, 0.0))
    rig.grip("R", 24, thumb=10)
    rig.grip("L", 20)
    return rig


def pose_breathe(rig, t=0.0):
    """Respiración sutil: t = 0 reposo, 1 inhalación completa."""
    rig.reset()
    rig.root(0.004 * t, 0.0, 0.006 * t)
    rig.bend("Abdomen", (1, 0, 0), -2 + 1.2 * t)
    rig.bend("Torso", (1, 0, 0), -3 + 0.8 * t)
    rig.bend("Head", (1, 0, 0), -3 + 1.5 * t)
    rig.bend("Head", (0, 0, 1), -2.0 * t)
    rig.arms("R", (-0.18, -0.14, 1.12 + 0.008 * t), (-1.0, 0.3, 0.0))
    rig.arms("L", (0.18, -0.14, 1.12 + 0.008 * t), (1.0, 0.3, 0.0))
    rig.grip("R", 24 + 4 * t, thumb=10)
    rig.grip("L", 20 + 3 * t)
    return rig


def pose_wave_arm(rig, up=0.0, back=0.0, lean=0.0, wig=0.0):
    """Brazo derecho de saludo: `back` anticipa, `up` sube (1 = altura final)."""
    rig.reset()
    rig.bend("Torso", (1, 0, 0), -3 + 2 * lean)
    rig.bend("Head", (1, 0, 0), -3)
    rig.bend("Head", (0, 0, 1), -6 + 6 * lean)
    ax = -0.30 + 0.16 * up - 0.22 * back + wig
    ay = -0.10 - 0.06 * back
    az = 1.05 + 0.85 * up
    rig.arms("R", (ax, ay, az), (-1.0, 0.4, 0.2))
    rig.grip("R", 4, thumb=-16)
    rig.arms("L", (0.18, -0.14, 1.12), (1.0, 0.3, 0.0))
    rig.grip("L", 20)
    return rig


def pose_thumbs_clip(rig, up=0.0, ant=0.0):
    """Pulgar arriba con anticipación (`ant`) y pop (`up`)."""
    rig.reset()
    rig.bend("Torso", (1, 0, 0), -3 - 1.5 * up)
    rig.bend("Head", (1, 0, 0), -3 - 3 * up)
    rig.arms("R", (-0.16 + 0.10 * ant, -0.20 - 0.08 * ant,
                   1.10 + 0.35 * up + 0.10 * ant), (-1.0, 0.3, -0.2))
    rig.grip("R", 76, thumb=-58)
    rig.arms("L", (0.18, -0.14, 1.12), (1.0, 0.3, 0.0))
    rig.grip("L", 20)
    return rig


def pose_tap_clip(rig, back=0.0, height=1.35):
    """Toque con el índice a la altura del pecho (gag genérico)."""
    rig.reset()
    rig.bend("Torso", (1, 0, 0), -3 + 3 * (1 - back))
    rig.bend("Head", (1, 0, 0), -4 + 8 * back)
    rig.arms("R", (-0.24 - 0.24 * back, -0.30 + 0.08 * back,
                   height - 0.20 * back), (-1.0, 0.3, -0.3))
    rig.point("R")
    rig.arms("L", (0.18, -0.14, 1.12), (1.0, 0.3, 0.0))
    rig.grip("L", 20)
    return rig


def pose_surprise(rig, t=0.0):
    """Sobresalto: retroceso, manos abiertas, cara arriba."""
    rig.reset()
    rig.root(0.01 * t, 0.06 * t, -0.01 * t)
    rig.bend("Abdomen", (1, 0, 0), -2 - 4 * t)
    rig.bend("Torso", (1, 0, 0), -3 - 5 * t)
    rig.bend("Head", (1, 0, 0), -3 - 8 * t)
    rig.arms("R", (-0.34, -0.26 + 0.10 * t, 1.15 + 0.55 * t), (-1.0, 0.2, -0.5))
    rig.arms("L", (0.34, -0.26 + 0.10 * t, 1.15 + 0.55 * t), (1.0, 0.2, -0.5))
    rig.grip("R", 2, thumb=-14)
    rig.grip("L", 2, thumb=-14)
    return rig


def pose_shrug_clip(rig, t=0.0, tilt=0.0):
    """Encogido de hombros con ladeo de cabeza."""
    rig.reset()
    rig.root(0, 0, 0.012 * t)
    rig.bend("Torso", (1, 0, 0), -3)
    rig.bend("Head", (1, 0, 0), -4 + 2 * t)
    rig.bend("Head", (0, 0, 1), tilt)
    rig.arms("R", (-0.38 - 0.04 * t, 0.02, 1.50 + 0.10 * t), (-1.0, 0.2, 0.55))
    rig.arms("L", (0.38 + 0.04 * t, 0.02, 1.50 + 0.10 * t), (1.0, 0.2, 0.55))
    rig.grip("R", 2, thumb=-18)
    rig.grip("L", 2, thumb=-18)
    return rig


def pose_win(rig, charge=0.0, pop=0.0):
    """Celebración: `charge` agacha, `pop` salta con brazos en V."""
    rig.reset()
    rig.root(0, 0, 0.05 * pop - 0.07 * charge)
    if charge > 0.05:
        rig.bend("Hips", (1, 0, 0), 10 * charge)
        rig.foot("L", 0, 0, 0.05 * charge)
        rig.foot("R", 0, 0, 0.05 * charge)
    rig.bend("Torso", (1, 0, 0), -3 - 4 * pop + 6 * charge)
    rig.bend("Head", (1, 0, 0), -4 - 12 * pop + 8 * charge)
    az = 1.20 + 0.50 * charge + 0.80 * pop
    ax = 0.30 + 0.10 * charge
    rig.arms("R", (-ax, -0.10, az), (-1.0, 0.4, 0.3))
    rig.arms("L", (ax, -0.10, az), (1.0, 0.4, 0.3))
    rig.grip("R", 4, thumb=-14)
    rig.grip("L", 4, thumb=-14)
    return rig


def pose_present_clip(rig, open_amt=1.0, bounce=0.0):
    """Brazo abierto presentando el resultado (en el origen)."""
    rig.reset()
    rig.root(0, 0, 0.02 * bounce)
    rig.bend("Torso", (1, 0, 0), -3)
    rig.bend("Chest", (1, 0, 0), 2)
    rig.bend("Head", (1, 0, 0), -6)
    rig.bend("Head", (0, 0, 1), -10)
    rig.arms("R", (-0.34 - 0.10 * open_amt, -0.14, 1.55 + 0.40 * open_amt),
             (-1.0, 0.25, 0.35))
    rig.grip("R", 8, thumb=-10)
    rig.arms("L", (0.20, -0.06, 1.25), (1.0, 0.2, 0.2))
    rig.grip("L", 24, thumb=8)
    return rig


# --------------------------------------------------------------------------- #
# autores de clip: lista de beats (frame, pose, *args)
# --------------------------------------------------------------------------- #
def clip_idle(rig, K):
    K(1, pose_breathe, 0.0)
    K(22, pose_breathe, 1.0)
    K(46, pose_breathe, 0.10)
    K(70, pose_breathe, 0.85)
    K(96, pose_breathe, 0.0)


def clip_wave(rig, K):
    K(1, pose_wave_arm, 0.0, 0.15)
    K(8, pose_wave_arm, -0.15, 0.35, -0.3)
    K(18, pose_wave_arm, 1.25, 0.0, 0.5)
    K(26, pose_wave_arm, 1.0, 0.0, 0.3)
    K(34, pose_wave_arm, 1.05, 0.0, 0.3, 0.05)
    K(42, pose_wave_arm, 1.0, 0.0, 0.3, -0.05)
    K(50, pose_wave_arm, 1.05, 0.0, 0.25, 0.05)
    K(66, pose_neutral)


def clip_thumbs(rig, K):
    K(1, pose_thumbs_clip, 0.0, 0.0)
    K(6, pose_thumbs_clip, 0.0, 0.5)
    K(14, pose_thumbs_clip, 1.0, 0.0)
    K(22, pose_thumbs_clip, 0.85, 0.0)
    K(30, pose_thumbs_clip, 1.0, 0.0)
    K(42, pose_thumbs_clip, 0.90, 0.0)


def clip_inspect(rig, K):
    K(1, AK.pose_inspect, 0.0, 0.0)
    K(14, AK.pose_inspect, 0.5, 0.0)
    K(28, AK.pose_inspect, 1.0, 0.30)
    K(42, AK.pose_inspect, 1.0, -0.30)
    K(56, AK.pose_inspect, 0.80, 0.15)
    K(72, AK.pose_inspect, 0.40, 0.0)
    K(84, AK.pose_inspect, 0.65, -0.10)
    K(96, AK.pose_inspect, 0.20, 0.0)


def clip_tap(rig, K):
    K(1, pose_tap_clip, 1.0)
    K(8, pose_tap_clip, 0.15)
    K(12, pose_tap_clip, 0.0)
    K(18, pose_tap_clip, 0.50)
    K(24, pose_tap_clip, 0.0)
    K(30, pose_tap_clip, 0.30)
    K(36, pose_tap_clip, 0.60)


def clip_surprise(rig, K):
    K(1, pose_surprise, 0.0)
    K(6, pose_surprise, 1.0)
    K(14, pose_surprise, 0.75)
    K(22, pose_surprise, 0.35)
    K(30, pose_surprise, 0.05)


def clip_shrug(rig, K):
    K(1, pose_shrug_clip, 0.0, 0.0)
    K(10, pose_shrug_clip, 0.60, 8.0)
    K(20, pose_shrug_clip, 1.00, 12.0)
    K(34, pose_shrug_clip, 0.90, -6.0)
    K(46, pose_shrug_clip, 0.40, 4.0)
    K(54, pose_shrug_clip, 0.0, 0.0)


def clip_win(rig, K):
    K(1, pose_win, 0.0, 0.0)
    K(8, pose_win, 1.0, 0.0)
    K(16, pose_win, 0.2, 1.15)
    K(24, pose_win, 0.0, 1.0)
    K(38, pose_win, 0.0, 0.70)
    K(54, pose_win, 0.0, 0.15)


def clip_present(rig, K):
    K(1, pose_present_clip, 0.0)
    K(12, pose_present_clip, 0.30)
    K(24, pose_present_clip, 1.00, 1.0)
    K(34, pose_present_clip, 1.00, 0.2)
    K(48, pose_present_clip, 0.95, 0.0)


def clip_bow(rig, K):
    K(1, AK.pose_bow, 0.0)
    K(10, AK.pose_bow, 0.40)
    K(22, AK.pose_bow, 1.00)
    K(34, AK.pose_bow, 0.60)
    K(48, AK.pose_bow, 0.0)


def clip_look(rig, K):
    K(1, AK.pose_look, 0.0)
    K(12, AK.pose_look, 0.90)
    K(24, AK.pose_look, 1.00)
    K(38, AK.pose_look, -0.90)
    K(50, AK.pose_look, -1.00)
    K(66, AK.pose_look, 0.0)


def clip_dust(rig, K):
    K(1, AK.pose_dust, 0.0)
    K(10, AK.pose_dust, 0.60)
    K(18, AK.pose_dust, 1.00)
    K(26, AK.pose_dust, 0.40)
    K(34, AK.pose_dust, 0.80)
    K(42, AK.pose_dust, 0.10)


# --------------------------------------------------------------------------- #
# tabla del kit
# --------------------------------------------------------------------------- #
CLIP_TABLE = {
    "SRV_idle_breathe":   dict(author=clip_idle, frames=96, peak=22,
                               label="Idle con respiración",
                               use="esperas, fondos, loops de espera"),
    "SRV_wave_welcome":   dict(author=clip_wave, frames=66, peak=18,
                               label="Saludo de bienvenida",
                               use="apertura, presentar al técnico"),
    "SRV_thumbs_up":      dict(author=clip_thumbs, frames=42, peak=14,
                               label="Pulgar arriba",
                               use="cierre de trabajo bien hecho"),
    "SRV_inspect_tool":   dict(author=clip_inspect, frames=96, peak=28,
                               label="Inspección de herramienta",
                               use="beat de trabajo, pausa activa"),
    "SRV_tap_fix":        dict(author=clip_tap, frames=36, peak=12,
                               label="Golpecito técnico",
                               use="gag: mantenimiento percusivo"),
    "SRV_react_surprise": dict(author=clip_surprise, frames=30, peak=6,
                               label="Reacción de sorpresa",
                               use="respuesta a gag o encendido"),
    "SRV_react_shrug":    dict(author=clip_shrug, frames=54, peak=20,
                               label="Encogido cómico",
                               use="«no funcionó», pausa de risa"),
    "SRV_celebrate_win":  dict(author=clip_win, frames=54, peak=16,
                               label="Celebración con salto",
                               use="payoff del problema resuelto"),
    "SRV_present_open":   dict(author=clip_present, frames=48, peak=24,
                               label="Presentar el resultado",
                               use="mostrar el antes/después"),
    "SRV_bow_thanks":     dict(author=clip_bow, frames=48, peak=22,
                               label="Venia de gracias",
                               use="cierre amable, agradecimiento"),
    "SRV_look_around":    dict(author=clip_look, frames=66, peak=24,
                               label="Mirar alrededor",
                               use="búsqueda, comedia de espera"),
    "SRV_dust_hands":     dict(author=clip_dust, frames=42, peak=18,
                               label="Limpiarse las manos",
                               use="«listo para lo siguiente»"),
}


# --------------------------------------------------------------------------- #
# construcción
# --------------------------------------------------------------------------- #
def build_clips(arm, names=None):
    """Crea (o regenera) los clips del kit como Acciones `SRV_*`.

    No toca las acciones del pack Quaternius: solo reemplaza acciones con el
    mismo nombre de este kit. Devuelve la lista para el manifiesto.
    """
    rig = AK.Rig(arm)
    built = []
    for name, meta in CLIP_TABLE.items():
        if names and name not in names:
            continue
        old = bpy.data.actions.get(name)
        if old is not None:
            bpy.data.actions.remove(old)
        act = bpy.data.actions.new(name)
        act.use_fake_user = True
        if arm.animation_data is None:
            arm.animation_data_create()
        arm.animation_data.action = act

        keys = []

        def K(frame, fn, *a, **kw):
            keys.append((frame, fn, a, kw))

        meta["author"](rig, K)
        for frame, fn, a, kw in sorted(keys, key=lambda k: k[0]):
            fn(rig, *a, **kw)
            rig.key(frame)
        AK.polish(arm)
        built.append({"name": name, "frames": meta["frames"],
                      "peak": meta["peak"], "label": meta["label"],
                      "use": meta["use"]})
        print("@@CLIP@@", name, "·", meta["frames"], "f · peak f%d" % meta["peak"],
              "·", meta["label"])

    # el brazo queda limpio para la escena; las acciones viven en el archivo
    arm.animation_data_clear()
    AK.reset_pose(arm)
    print("@@KIT@@", len(built), "clips construidos")
    return built
