"""Sistema de expresiones faciales Servi (FASE 4.7).

FASE 4.6.4 dejó el rostro cartoon como piezas fijas superpuestas al hueso
`Head` (ojos, cejas, sonrisa, nariz, mejillas). Esta fase las convierte en un
sistema **keyframable** sin tocar el rig ni la malla del personaje:

1. **Origen en el centro geométrico** de cada pieza (`origin_set`), así las
   transformaciones de objeto (subir ceja, entrecerrar ojos, agrandar
   sonrisa) pivotan donde se espera y se pueden animar por canal.
2. **Piezas de intercambio** para los estados que una transformación no puede
   leer: párpado cerrado (parpadeo) y boca abierta (sorpresa / esfuerzo).
   Se ocultan/muestran con `hide_render` keyframeado con interpolación
   CONSTANTE: cambios exactos al frame, estilo 2D, sin fundidos fantasma.
3. **Presets** (`rest`, `happy`, `surprise`, `focus`, `oops`, `proud`) que
   definen el estado COMPLETO de la cara en un frame: `ex.apply(f, "oops")`.
   Cada apply clava todos los canales, así ninguna pieza queda en un estado
   viejo por descuido.

Diseño para todo público: las cejas y la boca llevan la comedia; el parpadeo
(2–4 frames por cierre, cada 2–4 s) es lo que hace al personaje «vivo».

La variante de 4.6.4 no se toca: el builder de la fase 4.7 abre la variante
cartoon y guarda la variante AnimKit derivada. Si el rostro no existe
(`--no-face`), el controlador queda inactivo y todo lo demás sigue.
"""
import math
import re

import bpy
import bmesh
from mathutils import Vector

from . import cartoon as CT
from . import curves as C
from . import materials as M
from . import meshkit as mk

SIDES = ("L", "R")

# piezas del kit 4.6.4 que este sistema controla
EYE_PIECES = ("SRVC_Eye_{s}", "SRVC_Iris_{s}", "SRVC_Pupil_{s}", "SRVC_EyeLight_{s}")
BROW = "SRVC_Brow_{s}"
SMILE = "SRVC_Smile"
CHEEK = "SRVC_Cheek_{s}"
NOSE = "SRVC_Nose"

# piezas nuevas de intercambio (prefijo SRVE_)
BLINK = "SRVE_LidClosed_{s}"
MOUTH_OPEN = "SRVE_MouthOpen"

# En el Worker de Modular Men la boca del pack es el BIGOTE: la isla que
# `cartoon.extract_face_parts` llama «Smile» sale del material del bigote. Ese
# bigote es la firma del personaje y no puede desaparecer al hablar: en vez de
# ocultarlo, la abertura se dibuja debajo. En las bases civiles la pieza sí es
# una boca y se oculta cuando la boca abierta la reemplaza.
MOUSTACHE_RX = re.compile(r"(?i)(moustache|mustache|bigote)")


# --------------------------------------------------------------------------- #
# utilidades
# --------------------------------------------------------------------------- #
def _origin_center(ob):
    """Lleva el origen del objeto a la mediana de su geometría (para que
    location/rotation/scale pivoten en el centro de la pieza)."""
    try:
        for o in bpy.context.scene.objects:
            o.select_set(False)
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="MEDIAN")
        ob["srvx_origin"] = 1
        return True
    except RuntimeError as e:
        print("@@WARN@@", "origin_set falló en", ob.name, e)
        return False


def _rest_basis(ob):
    return (ob.location.copy(), ob.rotation_euler.copy(), ob.scale.copy())


def is_moustache(ob):
    """¿La pieza «boca» es en realidad el bigote del pack?

    Se decide por el material de las caras que quedaron en la pieza (el mismo
    criterio con el que `cartoon.extract_face_parts` la clasificó), no por el
    nombre del objeto: la pieza se llama `SRVC_Smile` en el elenco entero.
    """
    if ob is None or ob.type != "MESH" or not ob.material_slots:
        return False
    for poly in ob.data.polygons:
        i = poly.material_index
        if i < len(ob.material_slots):
            mat = ob.material_slots[i].material
            if mat is not None and MOUSTACHE_RX.search(mat.name):
                return True
    return False


def _set_state(ob, rest, loc=None, rot=None, scale=None):
    """Transformación absoluta = reposo + deltas."""
    ob.location = rest[0] + (loc or Vector((0.0, 0.0, 0.0)))
    if rot is not None:
        ob.rotation_euler = (rest[1].x + rot[0], rest[1].y + rot[1],
                             rest[1].z + rot[2])
    else:
        ob.rotation_euler = rest[1]
    s = scale or (1.0, 1.0, 1.0)
    ob.scale = (rest[2].x * s[0], rest[2].y * s[1], rest[2].z * s[2])


def _key_all(ob, frame, include_transform=True):
    if include_transform:
        ob.keyframe_insert("location", frame=frame)
        ob.keyframe_insert("rotation_euler", frame=frame)
        ob.keyframe_insert("scale", frame=frame)
    ob.keyframe_insert("hide_render", frame=frame)
    # la visibilidad cambia a saltos, no a fundidos
    if ob.animation_data and ob.animation_data.action:
        for fc in C.action_fcurves(ob.animation_data.action):
            if fc.data_path != "hide_render":
                continue
            for kp in fc.keyframe_points:
                if abs(kp.co[0] - frame) < 1e-6:
                    kp.interpolation = "CONSTANT"


# --------------------------------------------------------------------------- #
# piezas de intercambio
# --------------------------------------------------------------------------- #
def _lid_material():
    return M.pbr("SRVE_LidMat", "#241C16", rough=0.60)


def _build_lid(arm, side, eye_ob):
    """Arco de párpado cerrado, apoyado donde estaba el ojo abierto."""
    c = eye_ob.matrix_world.translation.copy()
    dx = max(eye_ob.dimensions.x, 0.012)
    dz = max(eye_ob.dimensions.z, 0.008)
    dy = max(eye_ob.dimensions.y, 0.006)
    w = dx
    r = max(0.0009, 0.11 * dz)
    pts, radii = [], []
    for t in (-1.0, -0.35, 0.0, 0.35, 1.0):
        x = c.x + t * w * 0.56
        z = c.z + 0.02 * dz - 0.10 * dz * (1.0 - t * t)
        y = c.y - 0.5 * dy - 0.0006
        pts.append((x, y, z))
        radii.append((r * (0.9 if abs(t) < 1 else 0.7), r * 0.8))
    ob = mk.sweep(BLINK.format(s=side), pts, radii, n=10, e=2.0, up=(0, -1, 0),
                  cap_start="pole", cap_end="pole",
                  cap_round=(r * 0.5, r * 0.5), material=_lid_material())
    mk.subsurf(ob, 1)
    CT.attach_to_bone(ob, arm, "Head")
    _origin_center(ob)
    ob.hide_render = True
    ob.hide_viewport = True
    return ob


def _build_mouth_open(arm, smile_ob, below_piece=False):
    """Boca abierta (O de sorpresa / esfuerzo), bajo la línea de sonrisa.

    Se deriva del ancho de la sonrisa, pero acotada: una elipse tan alta como
    ancha llenaba media cara en los rostros pequeños del elenco civil.

    Con `below_piece` (bigote del pack) la abertura va debajo del borde
    inferior del bigote: el bigote se queda puesto y la boca se lee igual.
    """
    c = smile_ob.matrix_world.translation.copy()
    span = max(smile_ob.dimensions.x, 0.06)
    depth = max(smile_ob.dimensions.y, 0.004)
    rx = 0.26 * span
    rz = 0.52 * rx
    if below_piece:
        h = max(smile_ob.dimensions.z, 0.004)
        z0 = c.z - 0.5 * h - rz - 0.0015
    else:
        z0 = c.z - 0.30 * rz - 0.002
    ob = mk.ellipsoid(MOUTH_OPEN, (c.x, c.y - 0.5 * depth - 0.0012, z0),
                      (rx, 0.0035, rz), segs=20, rings=12,
                      material=M.pbr("SRVE_MouthOpenMat", "#331B16", rough=0.50))
    mk.subsurf(ob, 1)
    CT.attach_to_bone(ob, arm, "Head")
    _origin_center(ob)
    ob.hide_render = True
    ob.hide_viewport = True
    return ob


# --------------------------------------------------------------------------- #
# presets
# --------------------------------------------------------------------------- #
# brow: dz = subir/bajar (m), tilt = grados (+ exterior abajo = enojado,
#       - exterior arriba = arqueado), scale
# eyes: scale uniforme, z = aplanado vertical (entrecerrar)
# smile/cheeks: scale
# mouth: "smile" | "open" | None (sin cambio)
# blink: True = párpados cerrados (sustituye los ojos abiertos)
PRESETS = {
    "rest":     {},
    "happy":    {"brow": {"dz": 0.005, "tilt": -6, "scale": 1.05},
                 "eyes": {"scale": 1.05},
                 "smile": {"scale": 1.18}, "cheeks": {"scale": 1.10}},
    "proud":    {"brow": {"dz": 0.006, "tilt": -4},
                 "smile": {"scale": 1.12}, "eyes": {"scale": 1.02}},
    "surprise": {"brow": {"dz": 0.010, "tilt": -10, "scale": 1.08},
                 "eyes": {"scale": 1.18, "z": 1.05},
                 "mouth": "open"},
    "focus":    {"brow": {"dz": -0.004, "tilt": 8, "scale": 1.02},
                 "eyes": {"z": 0.62}, "smile": {"scale": 0.85}},
    "oops":     {"brow": {"L": {"dz": 0.009, "tilt": -12},
                          "R": {"dz": -0.003, "tilt": 5}},
                 "eyes": {"L": {"scale": 1.12},
                          "R": {"scale": 0.95, "z": 0.80}},
                 "mouth": "open", "mouth_scale": 0.72},
    "blink":    {"blink": True},
}


# --------------------------------------------------------------------------- #
# controlador
# --------------------------------------------------------------------------- #
class FaceController:
    """Estado completo de la cara por frame: `apply(frame, preset, **over)`."""

    def __init__(self, arm, warn=True):
        self.arm = arm
        self.ok = False
        self.warned = False
        self.parts = {}
        self.rest = {}
        self.smile_is_moustache = False
        self._collect(warn=warn)

    # -- piezas ----------------------------------------------------------- #
    def _collect(self, warn=True):
        objs = bpy.data.objects
        brow = {s: objs.get(BROW.format(s=s)) for s in SIDES}
        eyes = {}
        for s in SIDES:
            # piezas presentes: el rostro original aporta el ojo base y el kit
            # cartoon podía añadir iris/pupila/brillo. Cualquiera sirve.
            eyes[s] = [o for o in (objs.get(p.format(s=s)) for p in EYE_PIECES)
                       if o is not None]
        smile = objs.get(SMILE)
        cheeks = {s: objs.get(CHEEK.format(s=s)) for s in SIDES}
        lids = {s: objs.get(BLINK.format(s=s)) for s in SIDES}
        mouth = objs.get(MOUTH_OPEN)

        if not (all(brow.values()) and all(eyes[s] for s in SIDES) and smile):
            if warn:
                print("@@WARN@@", "rostro cartoon (SRVC_*) incompleto: "
                      "sistema de expresiones inactivo")
            return
        self.parts = {"brow": brow, "eyes": eyes, "smile": smile,
                      "cheeks": cheeks, "lids": lids, "mouth": mouth}
        self.smile_is_moustache = is_moustache(smile)
        self.ok = True

    def ensure_extras(self):
        """Crea (una sola vez) las piezas de intercambio."""
        if not self.ok:
            return False
        changed = False
        for s in SIDES:
            if self.parts["lids"].get(s) is None:
                self.parts["lids"][s] = _build_lid(self.arm, s,
                                                   self.parts["eyes"][s][0])
                changed = True
        if self.parts["mouth"] is None:
            self.parts["mouth"] = _build_mouth_open(
                self.arm, self.parts["smile"],
                below_piece=self.smile_is_moustache)
            changed = True
            if self.smile_is_moustache:
                print("@@EXPR@@", "boca: el bigote del pack se conserva; "
                      "la abertura va debajo")
        if changed:
            bpy.context.view_layer.update()
            print("@@EXPR@@", "piezas de intercambio creadas: párpados + boca abierta")
        # reposo de TODO lo controlado
        for group in (self.parts["brow"], self.parts["cheeks"], self.parts["lids"]):
            for ob in group.values():
                if ob is not None and ob.name not in self.rest:
                    self.rest[ob.name] = _rest_basis(ob)
        for s in SIDES:
            for ob in self.parts["eyes"][s]:
                if ob is not None and ob.name not in self.rest:
                    self.rest[ob.name] = _rest_basis(ob)
        for ob in [self.parts["smile"], self.parts["mouth"]]:
            if ob is not None and ob.name not in self.rest:
                self.rest[ob.name] = _rest_basis(ob)
        return True

    def fix_origins(self):
        """Origen al centro geométrico de cada pieza (idempotente)."""
        if not self.ok:
            return 0
        n = 0
        all_obs = ([self.parts["smile"], self.parts["mouth"]]
                   + list(self.parts["brow"].values())
                   + list(self.parts["cheeks"].values())
                   + list(self.parts["lids"].values()))
        for s in SIDES:
            all_obs += list(self.parts["eyes"][s])
        for ob in all_obs:
            if ob is None or ob.get("srvx_origin"):
                continue
            if _origin_center(ob):
                n += 1
        if n:
            print("@@EXPR@@", "origen centrado en %d piezas" % n)
            # el reposo se re-mide tras mover orígenes
            self.rest = {}
            self.ensure_extras()
        return n

    # -- estado ----------------------------------------------------------- #
    def _apply_state(self, p):
        mouth_mode = p.get("mouth")
        blinking = bool(p.get("blink"))
        mouth_scale = float(p.get("mouth_scale", 1.0))

        brow_cfg = p.get("brow", {}) or {}
        eyes_cfg = p.get("eyes", {}) or {}

        for s in SIDES:
            sign = 1.0 if s == "L" else -1.0
            # ceja: preset compartido o por lado
            cfg = brow_cfg.get(s, brow_cfg if "L" not in brow_cfg else {})
            if cfg:
                dz = float(cfg.get("dz", 0.0))
                tilt = float(cfg.get("tilt", 0.0)) * sign
                sc = float(cfg.get("scale", 1.0))
                ob = self.parts["brow"][s]
                _set_state(ob, self.rest[ob.name],
                           loc=Vector((0.0, 0.0, dz)),
                           rot=(0.0, math.radians(tilt), 0.0),
                           scale=(sc, sc, sc))
            # ojos abiertos: visibles salvo parpadeo
            for ob in self.parts["eyes"][s]:
                if ob is None:
                    continue
                _set_state(ob, self.rest[ob.name])
                ob.hide_render = blinking
                ob.hide_viewport = blinking
            # párpado cerrado: visible solo al parpadear
            lid = self.parts["lids"].get(s)
            if lid is not None:
                _set_state(lid, self.rest[lid.name])
                lid.hide_render = not blinking
                lid.hide_viewport = not blinking
            if not blinking:
                cfg = eyes_cfg.get(s, eyes_cfg if "L" not in eyes_cfg else {})
                if cfg:
                    sc = float(cfg.get("scale", 1.0))
                    sz = float(cfg.get("z", 1.0))
                    for ob in self.parts["eyes"][s]:
                        if ob is not None:
                            _set_state(ob, self.rest[ob.name],
                                       scale=(sc, sc, sc * sz))
            cheek_cfg = p.get("cheeks", {}) or {}
            ob = self.parts["cheeks"].get(s)
            if cheek_cfg and ob is not None:
                sc = float(cheek_cfg.get("scale", 1.0))
                _set_state(ob, self.rest[ob.name], scale=(sc, sc, sc))

        # sonrisa / boca abierta
        smile = self.parts["smile"]
        show_smile = (mouth_mode != "open" or self.smile_is_moustache) \
            and not p.get("hide_smile")
        if "smile" in p and isinstance(p["smile"], dict):
            sc = float(p["smile"].get("scale", 1.0))
            _set_state(smile, self.rest[smile.name], scale=(sc, sc, sc))
        else:
            _set_state(smile, self.rest[smile.name])
        smile.hide_render = not show_smile
        smile.hide_viewport = not show_smile

        mouth = self.parts["mouth"]
        if mouth is not None:
            sc = mouth_scale
            _set_state(mouth, self.rest[mouth.name], scale=(sc, sc, sc))
            mouth.hide_render = mouth_mode != "open"
            mouth.hide_viewport = mouth_mode != "open"

    def apply(self, frame, preset="rest", **over):
        """Clava el estado completo de la cara en `frame` y lo keyframea."""
        if not self.ok:
            if not self.warned:
                print("@@WARN@@", "apply() ignorado: rostro incompleto")
                self.warned = True
            return False
        # La escena tiene que estar EN el frame antes de escribir: si no, el
        # depsgraph reevalua las claves ya creadas al frame actual y las nuevas
        # claves copian el estado viejo (bug detectado en la sonda de labios).
        sc = bpy.context.scene
        if sc.frame_current != int(frame):
            sc.frame_set(int(frame))
        p = dict(PRESETS.get(preset, {}))
        p.update(over)
        self._apply_state(p)
        keyed = []
        for s in SIDES:
            for ob in self.parts["eyes"][s]:
                if ob is not None:
                    _key_all(ob, frame)
                    keyed.append(ob.name)
            for ob in (self.parts["brow"][s], self.parts["cheeks"][s],
                       self.parts["lids"].get(s)):
                if ob is not None:
                    _key_all(ob, frame)
                    keyed.append(ob.name)
        for ob in (self.parts["smile"], self.parts["mouth"]):
            if ob is not None:
                _key_all(ob, frame)
                keyed.append(ob.name)
        # reevaluar DESPUES de keyframear: si se actualiza antes, el depsgraph
        # pisa los valores recien puestos con la animacion ya guardada.
        bpy.context.view_layer.update()
        return True

    def set(self, preset="rest", **over):
        """Estado inmediato sin keyframes (para stills de control)."""
        if not self.ok:
            return False
        p = dict(PRESETS.get(preset, {}))
        p.update(over)
        self._apply_state(p)
        bpy.context.view_layer.update()
        return True

    def blink(self, frame, close=3, back="rest", **back_over):
        """Parpadeo: cierre instantáneo (2–4 frames) y vuelta."""
        if not self.ok:
            return False
        self.apply(frame, "blink")
        self.apply(frame + close, back, **back_over)
        return True

    def presets(self):
        return sorted(PRESETS.keys())


def prepare(arm, build=True):
    """Controlador listo para usar: recolecta, corrige orígenes y crea las
    piezas de intercambio. Idempotente sobre variantes ya preparadas.

    Si el rostro no tiene piezas `SRVC_*`, se extraen de la geometría original
    del personaje (ojos, cejas y boca del pack, con sus materiales) en lugar de
    superponer un rostro nuevo: la apariencia aprobada no cambia, solo pasa a
    ser animable.
    """
    ex = FaceController(arm, warn=False)
    if not ex.ok:
        created = CT.extract_face_parts(arm)
        if created:
            ex = FaceController(arm)
    if not ex.ok:
        print("@@WARN@@", "rostro cartoon (SRVC_*) incompleto: "
              "sistema de expresiones inactivo")
        return ex
    ex.fix_origins()
    if build:
        ex.ensure_extras()
    return ex
