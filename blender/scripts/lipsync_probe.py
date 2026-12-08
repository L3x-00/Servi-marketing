"""Sonda de sincronia de labios — verificacion de integracion de IA local.

Aplica el timeline de visemas Servi (salida de tools/verify/rhubarb_to_servi.py,
alimentado por Piper + Rhubarb Lip Sync) al rostro AnimKit de la FASE 4.7 y
rinde stills de control. Prueba que la VOZ LOCAL puede conducir la cara del
personaje sin tocar rig ni malla: usa exclusivamente servi.expressions
(presets + piezas de intercambio SRVE_*).

    Piper (es_ES-davefx-medium) -> WAV
    Rhubarb -> mouthCues (Preston Blair A-X)
    tools/verify/rhubarb_to_servi.py -> visemes_servi.json
    ESTA SONDA -> keyframes en el rostro + stills + resumen.json

El estudio es autonomo (mundo, camara y luces propias): no depende del set P2
ni lo toca. La regla de oro se mantiene: el AnimKit original NO se modifica;
la sonda guarda su propio .blend derivado en el directorio de salida.

Uso (desde la raiz del repo, Blender 5.2):

    & "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b ^
        -P blender\\scripts\\lipsync_probe.py -- ^
        --visemes storage\\qa\\local-ai\\labios\\visemes_servi.json

Opciones:
    --visemes <json>   timeline de rhubarb_to_servi.py (obligatorio)
    --out <dir>        salida (por defecto storage/qa/local-ai/labios)
    --animkit <blend>  variante AnimKit (autodetectada si se omite)
    --stills <n>       cuantos stills de control (6)

Salidas (fuera de Git): visema_*.png, probe_lipsync.blend, resumen.json.
"""
import json
import os
import sys

import bpy
from mathutils import Vector

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "blender", "scripts"))

from servi import animakit as AK      # noqa: E402
from servi import expressions as EXE  # noqa: E402

FPS = 30
DEFAULT_ANIMKIT = os.path.join(
    "storage", "library", "quaternius", "modular-men", "variants",
    "Servi-Electricista-AnimKit.blend")


def arg(name, default=None):
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    for i, a in enumerate(argv):
        if a == name and i + 1 < len(argv):
            return argv[i + 1]
    return default


def resolve(path):
    """Ruta del repo si existe; si no, la ruta D:\\ del equipo del proyecto."""
    for c in (os.path.join(REPO, path), os.path.join(r"D:\servi-marketing", path)):
        if os.path.isfile(c):
            return c
    return os.path.join(REPO, path)


def add_light(nombre, loc, energia, tamano, objetivo):
    """Area light que apunta al objetivo (la cabeza del personaje)."""
    ld = bpy.data.lights.new(nombre, type="AREA")
    ld.energy = energia
    ld.size = tamano
    ob = bpy.data.objects.new(nombre, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    direccion = (Vector(objetivo) - Vector(loc)).normalized()
    ob.rotation_euler = direccion.to_track_quat("-Z", "Y").to_euler()
    return ob


def elegir_marcos(cues, n):
    """Frames representativos: reposo (X), cierre (A), apertura maxima,
    uno intermedio, el ultimo; el resto equiespaciado hasta n."""
    marc = []

    def add(f):
        f = int(f)
        if f >= 1 and f not in marc:
            marc.append(f)

    for c in cues:
        if c.get("visema") == "X":
            add(c["frame"])
            break
    for c in cues:
        if c.get("visema") == "A":
            add(c["frame"])
            break
    if cues:
        add(max(cues, key=lambda c: (c["mouth_scale"] if c.get("mouth") == "open" else 0))["frame"])
        add(cues[len(cues) // 2]["frame"])
        add(cues[-1]["frame"])
    if len(marc) < n and cues:
        paso = max(1, len(cues) // max(1, n - len(marc)))
        for i in range(0, len(cues), paso):
            add(cues[i]["frame"])
            if len(marc) >= n:
                break
    return sorted(marc)[:n]


def main():
    vis_file = arg("--visemes")
    if not vis_file:
        print("@@ERROR@@", "falta --visemes (salida de rhubarb_to_servi.py)")
        return
    if not os.path.isfile(vis_file):
        print("@@ERROR@@", "no existe:", vis_file)
        return
    with open(vis_file, encoding="utf-8") as f:
        datos = json.load(f)
    cues = datos.get("cues") or []
    if not cues:
        print("@@ERROR@@", "el timeline no tiene visemas")
        return

    animkit = arg("--animkit") or resolve(DEFAULT_ANIMKIT)
    if not os.path.isfile(animkit):
        print("@@ERROR@@", "no existe la variante AnimKit:", animkit)
        print("@@ERROR@@", "generarla con:")
        print("@@ERROR@@", '  blender -b -P blender/scripts/build_animation_kit.py -- --character electricista --qa')
        return

    out_dir = os.path.abspath(arg("--out") or os.path.join(REPO, "storage", "qa", "local-ai", "labios"))
    os.makedirs(out_dir, exist_ok=True)
    n_stills = int(arg("--stills", "6"))

    bpy.ops.wm.open_mainfile(filepath=animkit)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.render.fps = FPS
    sc.frame_start = 1

    arm = bpy.data.objects.get("CharacterArmature")
    if arm is None:
        print("@@ERROR@@", "sin CharacterArmature en el AnimKit")
        return
    arm.animation_data_clear()

    ex = EXE.prepare(arm)
    if not ex.ok:
        print("@@ERROR@@", "rostro cartoon incompleto: regenerar la variante")
        print("@@ERROR@@", "cartoon 4.6.4 con rostro (build_cartoon_cast.py)")
        return

    # limpiar animacion previa del rostro (QA del builder) para que solo
    # mande el timeline de visemas
    for ob in bpy.data.objects:
        if ob.name.startswith(("SRVC_", "SRVE_")) and ob.animation_data:
            ob.animation_data_clear()

    # 1. aplicar el timeline: un estado completo de cara por visema
    estados = []
    for c in cues:
        over = {}
        if c.get("mouth"):
            over["mouth"] = c["mouth"]
        if c.get("mouth_scale") is not None:
            over["mouth_scale"] = float(c["mouth_scale"])
        if c.get("hide_smile"):
            over["hide_smile"] = True
        if not ex.apply(int(c["frame"]), c.get("preset", "rest"), **over):
            print("@@ERROR@@", "no se pudo aplicar el visema en f%d" % int(c["frame"]))
            return
        estados.append({
            "frame": int(c["frame"]), "visema": c.get("visema"),
            "mouth": c.get("mouth"), "mouth_scale": c.get("mouth_scale"),
            "hide_smile": bool(c.get("hide_smile")),
        })
    total = max(int(cues[-1]["frame"]) + 8, 30)
    sc.frame_end = total

    # 2. estudio autonomo: mundo, camara cercana y dos luces
    w = bpy.data.worlds.new("LipSync-world")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.22, 0.22, 0.26, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    sc.world = w

    head_pb = arm.pose.bones.get("Head")
    if head_pb is None:
        print("@@ERROR@@", "sin hueso Head en el rig del AnimKit")
        return
    head = (arm.matrix_world @ head_pb.head).copy()
    # foco real del rostro: la boca extraida del pack (SRVC_Smile) + 0.055 m
    mouth_ob = bpy.data.objects.get("SRVC_Smile")
    if mouth_ob is not None:
        focus = (mouth_ob.matrix_world.translation + Vector((0.0, 0.0, 0.055))).copy()
    else:
        focus = head + Vector((0.0, 0.0, 0.22))

    cam = AK.make_cam("LipSync-cam", 40)
    # plano cercano de rostro (~0.4 m de alto): los visemas tienen que leerse
    AK.cam_move(cam, 1, focus + Vector((0.15, -0.42, 0.04)), focus,
                total, focus + Vector((0.09, -0.38, 0.05)), focus)
    sc.camera = cam

    add_light("LipSync-key", focus + Vector((1.50, -1.30, 1.20)), 90, 2.5, focus)
    add_light("LipSync-fill", focus + Vector((-1.80, -1.00, 0.40)), 25, 3.5, focus)

    # 3. render igual que los stills de P3: 540x960, EEVEE, AgX, PNG
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 20
    sc.render.resolution_x = 540
    sc.render.resolution_y = 960
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    if hasattr(sc.render.image_settings, "media_type"):
        try:
            sc.render.image_settings.media_type = "IMAGE"
        except TypeError:
            pass

    # 4. stills de control en los momentos que importan
    stills = []
    for f in elegir_marcos(cues, n_stills):
        sc.frame_set(f)
        nombre = "visema_%03d.png" % f
        sc.render.filepath = os.path.join(out_dir, nombre)
        bpy.ops.render.render(write_still=True)
        stills.append(nombre)
        print("@@STILL@@", nombre)

    blend_out = os.path.join(out_dir, "probe_lipsync.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_out)

    resumen = {
        "ok": True,
        "visemas": len(cues),
        "estados_aplicados": len(estados),
        "frames": total,
        "stills": stills,
        "blend": blend_out,
        "estados": estados,
    }
    with open(os.path.join(out_dir, "resumen.json"), "w", encoding="utf-8") as f:
        json.dump(resumen, f, ensure_ascii=False, indent=2)

    print("@@PROBE@@", "visemas aplicados:", len(cues), "· frames:", total)
    print("@@SUMMARY@@", "ok=true", "stills=%d" % len(stills),
          "archivo=resumen.json")


main()
