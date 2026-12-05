"""Estudio: ciclorama, luces, cámaras y ajustes de EEVEE.

Pensado para GTX 1650 (4 GB): EEVEE con raytracing de pantalla, sombras suaves
de área y 64–128 muestras. Nada de Cycles para previsualización.
"""
import math

import bmesh
import bpy
from mathutils import Euler, Vector

from . import materials as M
from . import meshkit as mk


# --------------------------------------------------------------------------- #
# escena
# --------------------------------------------------------------------------- #
def reset():
    """Escena limpia. Solo se usa al construir desde cero."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    sc.render.fps = 30
    return sc


def collection(name, parent=None):
    c = bpy.data.collections.get(name)
    if c:
        return c
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c


# --------------------------------------------------------------------------- #
# ciclorama
# --------------------------------------------------------------------------- #
def cyclorama(width=6.0, name="SRV_Cyclorama", color="#1B1714"):
    prof = []
    for i in range(6):
        prof.append((-2.6 + i * 0.7, 0.0))
    prof.append((0.90, 0.0))
    r = 0.62
    for i in range(1, 9):
        a = -math.pi / 2 + (math.pi / 2) * i / 8
        prof.append((0.90 + r * math.cos(a), r + r * math.sin(a)))
    prof.append((0.90 + r, 3.0))

    bm = bmesh.new()
    left = [bm.verts.new((-width / 2, y, z)) for y, z in prof]
    right = [bm.verts.new((width / 2, y, z)) for y, z in prof]
    for i in range(len(prof) - 1):
        bm.faces.new((left[i], right[i], right[i + 1], left[i + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mat = M.pbr("SRV_Studio_Backdrop", color, rough=0.92, spec=0.18)
    ob = mk.new_object(name, bm, material=mat)
    return ob


def world(color="#14100D", strength=0.45):
    sc = bpy.context.scene
    w = bpy.data.worlds.get("SRV_World") or bpy.data.worlds.new("SRV_World")
    sc.world = w
    if w.node_tree is None:
        w.use_nodes = True
    nt = w.node_tree
    bg = next((n for n in nt.nodes if n.type == "BACKGROUND"), None)
    if bg is None:
        bg = nt.nodes.new("ShaderNodeBackground")
        out = next((n for n in nt.nodes if n.type == "OUTPUT_WORLD"), None)
        if out is None:
            out = nt.nodes.new("ShaderNodeOutputWorld")
        nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    rgb = M._srgb(color)
    bg.inputs["Color"].default_value = (*rgb, 1.0)
    bg.inputs["Strength"].default_value = strength
    return w


# --------------------------------------------------------------------------- #
# luces
# --------------------------------------------------------------------------- #
def _area(name, loc, target, power, size, color, shape="SQUARE", size_y=None):
    d = bpy.data.lights.new(name, "AREA")
    d.energy = power
    d.color = color
    d.shape = shape
    d.size = size
    if size_y is not None:
        d.size_y = size_y
    ob = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    direction = Vector(target) - Vector(loc)
    ob.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return ob


def lights(target=(0, 0, 1.05)):
    """Tres puntos cálidos + contraluz ámbar. La clave es el borde derecho."""
    obs = []
    obs.append(_area("SRV_Key", (-1.85, -2.15, 2.45), target, 320, 1.5,
                     (1.0, 0.90, 0.80)))
    obs.append(_area("SRV_Fill", (2.30, -1.70, 1.45), target, 90, 2.0,
                     (0.72, 0.82, 1.0)))
    obs.append(_area("SRV_Rim", (1.55, 1.85, 2.05), target, 260, 1.1,
                     (1.0, 0.66, 0.34)))
    obs.append(_area("SRV_Top", (0.0, 0.35, 3.05), target, 120, 1.4,
                     (1.0, 0.88, 0.72)))
    return obs


# --------------------------------------------------------------------------- #
# cámaras
# --------------------------------------------------------------------------- #
def camera(name, lens=50.0, sensor=36.0):
    d = bpy.data.cameras.new(name)
    d.lens = lens
    d.sensor_width = sensor
    d.sensor_height = sensor * 0.5625
    d.sensor_fit = "VERTICAL"
    d.dof.use_dof = False
    ob = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def aim(cam, target, azimuth=0.0, elevation=6.0, coverage=1.95, margin=1.0):
    """Coloca la cámara a la distancia que encuadra `coverage` metros de alto.

    `azimuth` en grados: 0 = de frente (el personaje mira a -Y, así que la
    cámara se sitúa en -Y), 90 = perfil izquierdo.
    """
    d = cam.data
    d.sensor_fit = "VERTICAL"
    vfov = 2 * math.atan(d.sensor_height / (2 * d.lens))
    dist = (coverage * margin / 2) / math.tan(vfov / 2)
    a = math.radians(azimuth)
    e = math.radians(elevation)
    t = Vector(target)
    pos = t + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e),
                      math.sin(e))) * dist
    cam.location = pos
    cam.rotation_euler = (t - pos).to_track_quat("-Z", "Y").to_euler()
    d.clip_start = 0.05
    d.clip_end = dist * 8
    cam["servi_distance"] = dist
    return cam


def focus(cam, distance):
    d = cam.data
    d.dof.use_dof = True
    d.dof.focus_distance = distance
    d.dof.aperture_fstop = 2.2
    return cam


# --------------------------------------------------------------------------- #
# render
# --------------------------------------------------------------------------- #
def render_setup(engine="BLENDER_EEVEE", samples=64, res=(1200, 1600), percent=100,
                 view="AgX", look=None, transparent=False):
    sc = bpy.context.scene
    r = sc.render
    try:
        r.engine = engine
    except TypeError as e:
        raise ValueError(f"engine {engine!r} inválido: {e}") from None
    r.resolution_x, r.resolution_y = res
    r.resolution_percentage = percent
    r.film_transparent = transparent
    # Blender 5.x separa imagen y video: sin esto, un .blend que venia en modo
    # video solo acepta FFMPEG y el render de PNG falla.
    if hasattr(r.image_settings, "media_type"):
        try:
            r.image_settings.media_type = "IMAGE"
        except TypeError:
            pass
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGBA" if transparent else "RGB"
    if r.engine == "BLENDER_EEVEE":
        ee = sc.eevee
        ee.taa_render_samples = samples
        for attr, val in (("use_raytracing", True), ("use_shadows", True),
                          ("use_volumetric_shadows", True),
                          ("use_shadow_jitter_viewport", True)):
            if hasattr(ee, attr):
                try:
                    setattr(ee, attr, val)
                except (AttributeError, TypeError):
                    pass
        if hasattr(ee, "ray_tracing_options"):
            try:
                ee.ray_tracing_options.resolution_scale = "1"
                ee.ray_tracing_options.use_denoise = True
            except (AttributeError, TypeError):
                pass
    else:
        sc.cycles.samples = samples
        sc.cycles.use_denoising = True
    try:
        sc.view_settings.view_transform = view
    except TypeError:
        pass
    if look:
        try:
            sc.view_settings.look = look
        except TypeError:
            pass
    sc.view_settings.exposure = 0.0
    return sc


def render_still(path, cam=None):
    sc = bpy.context.scene
    if cam:
        sc.camera = cam
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path
