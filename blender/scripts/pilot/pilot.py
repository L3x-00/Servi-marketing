"""Piloto publicitario de Mateo (9 s, 9:16).

Una sola actuación continua y cuatro cámaras con corte por marcador de línea de
tiempo. Se renderiza a MP4 y Remotion monta encima el logo, el texto y la
captura real de la app. Blender hace la actuación; Remotion hace la pieza.

Historia:
  0,0-2,4  aprieta la válvula. Plano cerrado de las manos.
  2,4-4,4  suelta, se incorpora y se seca la frente con el trapo.
  4,4-6,6  saca el teléfono y lo mira.
  6,6-9,0  levanta la vista a cámara y sonríe. Ahí entra Servi.

Modos: `--mode stills` para revisar encuadres, `--mode video` para la toma final.
"""
import argparse
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
for p in (HERE, SCRIPTS):
    if p not in sys.path:
        sys.path.insert(0, p)

import anim as A  # noqa: E402
import stage as ST  # noqa: E402
from servi import materials as M  # noqa: E402
from servi import meshkit as mk  # noqa: E402
from servi import studio as S  # noqa: E402

VALVE = Vector((-0.360, -0.260, 1.058))
HAND_WORK = (-0.345, -0.300, 1.175)

# (f0, f1, inicio, fin)  inicio/fin = (target, azimuth, elevacion, cobertura)
SHOTS = [
    (0, 72,
     ((-0.240, -0.220, 1.270), 34, 11, 1.08),
     ((-0.215, -0.195, 1.300), 30, 10, 0.90), 54),
    (72, 132,
     ((0.02, 0.00, 1.20), 20, 5, 1.55),
     ((-0.03, -0.02, 1.24), 15, 4, 1.30), 60),
    (132, 198,
     ((-0.02, -0.05, 1.30), 12, 3, 1.05),
     ((-0.05, -0.06, 1.31), 8, 3, 0.94), 58),
    (198, 270,
     ((-0.03, -0.06, 1.34), 6, 2, 0.92),
     ((-0.03, -0.06, 1.42), 4, 3, 0.80), 62),
]


# --------------------------------------------------------------------------- #
# actuacion
# --------------------------------------------------------------------------- #
def performance():
    """Claves de la actuación. Todo en grados / metros del mundo."""
    K = []

    def k(f, **kw):
        K.append((f, kw))

    # --- 1. trabajar -------------------------------------------------------
    work = dict(
        hipRX=2, spineRX=7, chestRX=5, chestRZ=-12, neckRX=7, headRX=15,
        headRZ=-15, handRX=HAND_WORK[0], handRY=HAND_WORK[1], handRZ=HAND_WORK[2],
        handRRX=-18, handRRZ=34, curlR=0.78, thumbR=0.72,
        handLX=0.34, handLY=-0.07, handLZ=0.90, curlL=0.55, thumbL=0.5,
        sway=0.35, breath=0.65, eyePitch=18,
    )
    # apriete: el antebrazo gira y el hombro empuja, no solo la mano
    for i, f in enumerate(range(0, 62, 8)):
        d = dict(work)
        s = 1 if i % 2 == 0 else -1
        d["handRRZ"] = 34 + 9 * s
        d["chestRX"] = 5 + 1.6 * s
        d["handRZ"] = HAND_WORK[2] + 0.008 * s
        d["headRZ"] = -15 + 2.0 * s
        k(f, **d)
    k(66, **{**work, "handRRZ": 26, "curlR": 0.6, "chestRX": 6})

    # --- 2. soltar, incorporarse, secarse la frente ------------------------
    k(74, hipRX=1, spineRX=4, chestRX=2, chestRZ=-6, neckRX=3, headRX=7,
      headRZ=-8, handRX=-0.31, handRY=-0.16, handRZ=1.02,
      handRRX=-8, handRRZ=12, curlR=0.35, thumbR=0.35,
      handLX=0.34, handLY=-0.07, handLZ=0.90, curlL=0.5, thumbL=0.5,
      sway=0.6, breath=0.9, eyePitch=-2)
    k(86, hipRX=0, spineRX=2, chestRX=0, chestRZ=-2, neckRX=1, headRX=2,
      headRZ=-2, handRX=-0.30, handRY=-0.14, handRZ=1.00,
      handLX=0.30, handLY=-0.10, handLZ=1.02, curlL=0.4,
      sway=0.7, breath=1.1, eyePitch=-3)
    # el trapo sube a la frente
    k(98, hipRX=0, spineRX=1, chestRX=-1, chestRZ=2, neckRX=2, headRX=8,
      headRZ=3, handRX=-0.30, handRY=-0.13, handRZ=0.99,
      handLX=0.05, handLY=-0.17, handLZ=1.55, curlL=0.55,
      handRLX=-40, sway=0.5, breath=1.0, eyePitch=6)
    k(106, hipRX=0, spineRX=1, chestRX=-1, chestRZ=2, neckRX=3, headRX=10,
      headRZ=3, handRX=-0.30, handRY=-0.13, handRZ=0.99,
      handLX=0.10, handLY=-0.19, handLZ=1.50, curlL=0.5,
      handRLX=-30, sway=0.5, breath=0.6, eyePitch=8)
    k(116, hipRX=0, spineRX=2, chestRX=0, chestRZ=0, neckRX=1, headRX=2,
      headRZ=0, handRX=-0.29, handRY=-0.12, handRZ=0.98,
      handLX=0.33, handLY=-0.07, handLZ=0.91, curlL=0.5,
      sway=0.7, breath=1.0, eyePitch=-1)

    # --- 3. el telefono ---------------------------------------------------
    k(124, hipRX=1, spineRX=3, chestRX=2, chestRZ=-4, neckRX=3, headRX=9,
      headRZ=-5, handRX=-0.24, handRY=-0.09, handRZ=0.94,
      handRRX=-12, curlR=0.5, thumbR=0.3,
      handLX=0.33, handLY=-0.07, handLZ=0.91, curlL=0.5,
      sway=0.6, breath=0.9, eyePitch=12)
    k(134, hipRX=1, spineRX=3, chestRX=2, chestRZ=-4, neckRX=3, headRX=12,
      headRZ=-4, handRX=-0.17, handRY=-0.26, handRZ=1.16,
      handRRX=-26, handRRZ=8, curlR=0.55, thumbR=0.22,
      handLX=0.33, handLY=-0.07, handLZ=0.91, curlL=0.5,
      sway=0.6, breath=0.9, eyePitch=16)
    phone = dict(
        hipRX=1, spineRX=3, chestRX=2, chestRZ=-3, neckRX=4, headRX=16,
        headRZ=-14, handRX=-0.105, handRY=-0.255, handRZ=1.285,
        handRRX=-34, handRRZ=12, curlR=0.52, thumbR=0.20,
        handLX=0.32, handLY=-0.08, handLZ=0.92, curlL=0.5, thumbL=0.4,
        sway=0.55, breath=0.8, eyePitch=22, eyeYaw=-12,
    )
    k(144, **phone)
    # dos toques del pulgar
    for f, tv in ((152, 0.44), (158, 0.2), (164, 0.46), (170, 0.2)):
        d = dict(phone)
        d["thumbR"] = tv
        d["handRZ"] = 1.285 + (0.004 if tv > 0.3 else 0)
        k(f, **d)
    k(178, headRX=14, neckRX=4, headRZ=-11, handRX=-0.105, handRY=-0.265,
      handRZ=1.295, handRRX=-32, handRRZ=10, curlR=0.5, thumbR=0.2,
      handLX=0.32, handLY=-0.08, handLZ=0.92, curlL=0.5,
      sway=0.5, breath=0.9, eyePitch=21, eyeYaw=-8, smile=0.18)

    # --- 4. levantar la vista a camara -----------------------------------
    k(192, hipRX=0, spineRX=1, chestRX=-1, chestRZ=-2, neckRX=-2, headRX=-3,
      headRZ=4, handRX=-0.09, handRY=-0.27, handRZ=1.300,
      handRRX=-34, handRRZ=12, curlR=0.5, thumbR=0.2,
      handLX=0.31, handLY=-0.08, handLZ=0.92, curlL=0.45,
      sway=0.5, breath=1.0, eyePitch=-2, smile=0.35, browsUp=0.2)
    k(206, hipRX=0, spineRX=0, chestRX=-2, chestRZ=-1, neckRX=-3, headRX=-4,
      headRZ=3, handRX=-0.085, handRY=-0.285, handRZ=1.310,
      handRRX=-34, handRRZ=12, curlR=0.48, thumbR=0.2,
      handLX=0.30, handLY=-0.09, handLZ=0.93, curlL=0.45,
      sway=0.45, breath=1.1, eyePitch=0, eyeYaw=10, smile=0.72,
      browsUp=0.35)
    k(222, hipRX=0, spineRX=-1, chestRX=-2, chestRZ=0, neckRX=-3, headRX=-3,
      headRZ=2, handRX=-0.080, handRY=-0.290, handRZ=1.315,
      handRRX=-33, handRRZ=11, curlR=0.46, thumbR=0.2,
      handLX=0.30, handLY=-0.09, handLZ=0.93, curlL=0.45,
      sway=0.4, breath=1.1, eyePitch=-1, eyeYaw=11, smile=0.92,
      browsUp=0.3)
    k(240, hipRX=0, spineRX=0, chestRX=-1, chestRZ=0, neckRX=-1, headRX=1,
      headRZ=1, handRX=-0.080, handRY=-0.290, handRZ=1.315,
      handRRX=-33, handRRZ=11, curlR=0.46, thumbR=0.2,
      handLX=0.30, handLY=-0.09, handLZ=0.93, curlL=0.45,
      sway=0.45, breath=1.0, eyePitch=0, eyeYaw=10, smile=0.86,
      browsUp=0.25)
    k(270, hipRX=0, spineRX=0, chestRX=-1, chestRZ=0, neckRX=-1, headRX=0,
      headRZ=1, handRX=-0.080, handRY=-0.290, handRZ=1.315,
      handRRX=-33, handRRZ=11, curlR=0.46, thumbR=0.2,
      handLX=0.30, handLY=-0.09, handLZ=0.93, curlL=0.45,
      sway=0.45, breath=1.0, eyePitch=0, eyeYaw=10, smile=0.88,
      browsUp=0.25)

    # parpadeos: un pico de 3 frames se lee como parpadeo, no como tic
    for bf in (22, 58, 88, 128, 172, 214, 248):
        for off, val in ((-3, 0.0), (0, 1.0), (3, 0.0)):
            K.append((bf + off, {"blinkL": val, "blinkR": val}))
    K.sort(key=lambda kv: kv[0])
    return K


# --------------------------------------------------------------------------- #
# camaras
# --------------------------------------------------------------------------- #
def make_camera(name, lens, fstop=2.4):
    cam = S.camera(name, lens=lens)
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = fstop
    return cam


def place(cam, target, azimuth, elevation, coverage, focus_dist=None):
    S.aim(cam, target, azimuth=azimuth, elevation=elevation, coverage=coverage,
          margin=1.0)
    d = cam.data
    d.clip_start = 0.02
    d.clip_end = 40.0
    if focus_dist is None:
        focus_dist = (Vector(target) - cam.location).length
    d.dof.focus_distance = focus_dist


def _lerp(a, b, t):
    return a + (b - a) * t


def _smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def animate_cameras(cams):
    """Una camara por plano y una clave por frame con la trayectoria suave."""
    sc = bpy.context.scene
    for idx, (f0, f1, start, end, lens) in enumerate(SHOTS):
        cam = make_camera(f"CAM_Piloto{idx}", lens)
        cams.append((cam, f0, f1))
        for f in range(f0, f1 + 1):
            t = _smooth((f - f0) / max(1, f1 - f0))
            target = tuple(_lerp(start[0][i], end[0][i], t) for i in range(3))
            az = _lerp(start[1], end[1], t)
            el = _lerp(start[2], end[2], t)
            cov = _lerp(start[3], end[3], t)
            place(cam, target, az, el, cov)
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_euler", frame=f)
            cam.data.keyframe_insert("lens", frame=f)
            cam.data.dof.keyframe_insert("focus_distance", frame=f)

    # marcadores: el corte lo hace la linea de tiempo, no un fundido
    for idx, (cam, f0, _f1) in enumerate(cams):
        m = sc.timeline_markers.new(f"Corte{idx}", frame=f0)
        m.camera = cam
    sc.camera = cams[0][0]


# --------------------------------------------------------------------------- #
# props que siguen a la mano
# --------------------------------------------------------------------------- #
def phone_prop():
    mat_body = M.pbr("MAT-Mateo_phone", "#15171A", rough=0.30, metal=0.35, spec=0.7)
    mat_screen = M.pbr("MAT-Mateo_phone_screen", "#0A0C0F", rough=0.06, spec=1.0,
                       coat=1.0)
    body = mk.rounded_box("GEO-Mateo_phone", (0, 0, 0), (0.074, 0.010, 0.152),
                          radius=0.008, segments=3, material=mat_body)
    screen = mk.rounded_box("GEO-Mateo_phone_scr", (0, -0.006, 0),
                            (0.066, 0.003, 0.138), radius=0.005, segments=2,
                            material=mat_screen)
    return mk.join([body, screen], "GEO-Mateo_phone")


def follow_bone(ob, arm, bone, offset, f0, f1):
    """Bakea la transformacion del prop al hueso indicado, frame a frame."""
    pb = arm.pose.bones[bone]
    ob.parent = None
    ob.animation_data_create()
    for f in range(f0, f1 + 1):
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        m = arm.matrix_world @ pb.matrix @ offset
        ob.matrix_world = m
        ob.keyframe_insert("location", frame=f)
        ob.keyframe_insert("rotation_euler", frame=f)


def hide_between(ob, visible):
    ob.animation_data_create()
    for f in range(1, 271):
        on = visible[0] <= f <= visible[1]
        ob.hide_render = not on
        ob.hide_viewport = not on
        ob.keyframe_insert("hide_render", frame=f)
        ob.keyframe_insert("hide_viewport", frame=f)


# --------------------------------------------------------------------------- #
# render
# --------------------------------------------------------------------------- #
def parse():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="stills",
                    choices=["stills", "video", "frames"])
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--frames", default="20,90,150,240")
    ap.add_argument("--res", nargs=2, type=int, default=[1080, 1920])
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--exposure", type=float, default=-1.4,
                    help="Compensacion de exposicion; la escena se quema con 0.")
    ap.add_argument("--range", nargs=2, type=int, default=[1, 270],
                    help="Rango de frames para --mode frames (para reanudar).")
    ap.add_argument("--save-pose", default=None,
                    help="Guarda una copia con la pose de --frames y sale (diagnostico).")
    return ap.parse_args(argv)


def main():
    a = parse()
    outdir = os.path.abspath(a.outdir)
    os.makedirs(outdir, exist_ok=True)

    arm = bpy.data.objects["MATEO_Rig"]
    body = bpy.data.objects["GEO-Mateo"]

    # ---- escenario --------------------------------------------------------
    ST.build()
    ST.world()
    lights = ST.lights()

    S.render_setup(engine="BLENDER_EEVEE", samples=a.samples,
                   res=tuple(a.res), view="AgX")
    bpy.context.scene.view_settings.exposure = a.exposure

    # ---- actuacion --------------------------------------------------------
    rig = A.Rig(arm, body)
    action = rig.bake(performance(), 1, 270, "MATEO_Piloto")
    print("@@ACTION@@", action.name, len(A._fcurves(action)))

    # ---- camaras ----------------------------------------------------------
    cams = []
    animate_cameras(cams)
    print("@@CAMS@@", [(c.name, f0, f1) for c, f0, f1 in cams])

    # ---- telefono: aparece a partir del frame 120 y sigue a la mano derecha
    phone = phone_prop()
    # Agarre calibrado en el mundo (pantalla hacia la cara, eje largo casi
    # vertical) y convertido al marco de hand.R. Se calcula una vez con
    # calib_phone.py; escribir los angulos a mano dejaba el telefono detras de
    # los dedos.
    grip = Matrix((
        (-0.135689, -0.737310, 0.661787, 0.031706),
        (0.962876, 0.059195, 0.263373, 0.142784),
        (-0.233362, 0.672956, 0.701906, 0.029591),
        (0.0, 0.0, 0.0, 1.0),
    ))
    follow_bone(phone, arm, "hand.R", grip, 120, 270)
    hide_between(phone, (120, 270))

    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = a.range
    sc.render.fps = 30

    if a.mode == "stills":
        for f in [int(x) for x in a.frames.split(",") if x.strip()]:
            sc.frame_set(f)
            for cam, f0, f1 in cams:
                if f0 <= f <= f1:
                    sc.camera = cam
                    break
            path = os.path.join(outdir, f"PILOT_{f:03d}.png")
            if a.save_pose:
                bpy.ops.wm.save_as_mainfile(filepath=a.save_pose, copy=True)
                print("@@POSE@@", a.save_pose, f)
                return
            S.render_still(path, cam=sc.camera)
            print(f"@@STILL@@ {f} {path} cam={sc.camera.name}")
    elif a.mode == "frames":
        # Secuencia PNG numerada: Remotion monta encima logo, textos y audio.
        # Los cortes los resuelve la linea de tiempo, que cambia de camara en
        # cada marcador; el nombre del archivo no depende de la camara.
        r = sc.render
        r.filepath = os.path.join(outdir, "PILOT_")
        r.image_settings.file_format = "PNG"
        r.image_settings.color_mode = "RGB"
        r.image_settings.color_depth = "8"
        r.image_settings.compression = 20
        r.use_file_extension = True
        bpy.ops.render.render(animation=True)
        print("@@FRAMES@@", r.filepath)
    else:
        r = sc.render
        r.filepath = os.path.join(outdir, "mateo_piloto.mp4")
        if hasattr(r.image_settings, "media_type"):
            r.image_settings.media_type = "VIDEO"
        r.image_settings.file_format = "FFMPEG"
        r.ffmpeg.format = "MPEG4"
        r.ffmpeg.codec = "H264"
        r.ffmpeg.constant_rate_factor = "HIGH"
        r.ffmpeg.ffmpeg_preset = "GOOD"
        r.use_file_extension = True
        bpy.ops.render.render(animation=True)
        print("@@VIDEO@@", r.filepath)

    print("@@DONE@@")


if __name__ == "__main__":
    main()
