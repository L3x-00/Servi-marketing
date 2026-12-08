"""Acceso unico a las F-curves de una accion.

Blender 5.x elimino `Action.fcurves`: ahora las curvas viven en
`action.layers[*].strips[*].channelbags[*].fcurves`. Los archivos antiguos
siguen abriendo acciones con la API plana, asi que este modulo acepta las dos
formas y evita parches aislados repartidos por los scripts.

Uso:

    from servi import curves as C

    for fc in C.action_fcurves(act):
        ...
"""
import bpy


def action_fcurves(action):
    """Lista de F-curves de `action`, con API plana (<=4.x) o por capas (5.x)."""
    if action is None:
        return []
    flat = getattr(action, "fcurves", None)
    if flat is not None:
        try:
            if len(flat):
                return list(flat)
        except TypeError:
            pass
    out = []
    for layer in getattr(action, "layers", []) or []:
        for strip in getattr(layer, "strips", []) or []:
            for bag in getattr(strip, "channelbags", []) or []:
                out.extend(bag.fcurves)
    return out


def action_frame_range(action):
    """(inicio, fin) con claves en `action`; (0, 0) si no hay curvas."""
    lo = hi = None
    for fc in action_fcurves(action):
        for kp in fc.keyframe_points:
            f = kp.co[0]
            lo = f if lo is None or f < lo else lo
            hi = f if hi is None or f > hi else hi
    return (lo or 0.0, hi or 0.0)


def set_interpolation(action, mode="BEZIER", handle="AUTO_CLAMPED",
                     channels=None, frame=None):
    """Fija interpolacion (y opcionalmente handles) en las curvas de `action`.

    `channels`: si se indica, solo las curvas cuyo data_path termina en uno de
    esos canales. `frame`: si se indica, solo las claves en ese frame exacto.
    Devuelve el numero de claves tocadas.
    """
    n = 0
    for fc in action_fcurves(action):
        if channels and not fc.data_path.endswith(tuple(channels)):
            continue
        for kp in fc.keyframe_points:
            if frame is not None and abs(kp.co[0] - frame) > 1e-6:
                continue
            kp.interpolation = mode
            if handle:
                kp.handle_left_type = handle
                kp.handle_right_type = handle
            n += 1
    return n


def action_objects(action):
    """Objetos de la escena que usan `action` (activa o en pistas NLA)."""
    out = []
    for ob in bpy.data.objects:
        ad = ob.animation_data
        if ad is None:
            continue
        if ad.action == action:
            out.append(ob)
            continue
        for tr in ad.nla_tracks:
            if any(st.action == action for st in tr.strips):
                out.append(ob)
                break
    return out
