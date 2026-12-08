"""Construye la variante AnimKit del elenco Servi (FASE 4.7).

Abre la variante cartoon de la FASE 4.6.4 (que a su vez deriva del Worker CC0
de Quaternius, nunca tocado), añade el **sistema de expresiones faciales**
(`servi.expressions`) y autora el **kit de clips de actuación**
(`servi.clips`), y guarda SOLO la variante derivada AnimKit:

    storage/library/quaternius/modular-men/variants/Servi-<Oficio>-AnimKit.blend

La variante cartoon y el original quedan intactos. Al terminar registra el
manifiesto `library/items/servi-anim-kit-<id>.json` y actualiza
`library/catalog.json` (mismo patrón que `build_cartoon_cast.py`).

    & $bl = "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe"

    # electricista (personaje del piloto P2) + hoja de control
    & $bl -b -P blender\\scripts\\build_animation_kit.py -- --character electricista --qa

Requisito: la variante cartoon debe existir antes
(`build_cartoon_cast.py --character electricista`).

Interruptores: --variant <ruta> (cartoon de origen alternativa),
--out <ruta> (destino del AnimKit), --qa (stills de control).

Al terminar: python blender\\scripts\\library_index.py --verify --write
"""
import bpy
import hashlib
import json
import os
import sys
from datetime import date
from mathutils import Vector

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "blender", "scripts"))

from servi import animakit as AK      # noqa: E402
from servi import cartoon as CT       # noqa: E402
from servi import cast as CAST        # noqa: E402
from servi import clips as CL         # noqa: E402
from servi import expressions as EXE  # noqa: E402
from servi import paths as P          # noqa: E402
from servi import studio as S         # noqa: E402

# clips que salen en la hoja de control (picos visibles del kit)
QA_CLIPS = ("SRV_wave_welcome", "SRV_celebrate_win",
            "SRV_react_surprise", "SRV_thumbs_up")


def arg(name, default=None):
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    for i, a in enumerate(argv):
        if a == name and i + 1 < len(argv):
            return argv[i + 1]
    return default


def flag(name):
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    return name in argv


def find_armature():
    for name in ("CharacterArmature", "Armature"):
        ob = bpy.data.objects.get(name)
        if ob and ob.type == "ARMATURE":
            return ob
    for ob in bpy.context.scene.objects:
        if ob.type == "ARMATURE":
            return ob
    return None


def find_cartoon_variant(spec):
    """Ruta de la variante cartoon (FASE 4.6.4 · 4.8) de este personaje."""
    pack = spec.get("pack", "modular-men")
    roots = [
        os.path.join(REPO, "storage", "library", "quaternius", pack,
                     "variants"),
        os.path.join(r"D:\servi-marketing\storage\library\quaternius", pack,
                     "variants"),
    ]
    for root in roots:
        cand = os.path.join(root, spec["blend_out"])
        if os.path.isfile(cand):
            return cand
    return os.path.join(roots[0], spec["blend_out"])


def height_m():
    zs = []
    for ob in bpy.context.scene.objects:
        if ob.type == "MESH" and not ob.hide_render:
            for c in ob.bound_box:
                zs.append((ob.matrix_world @ Vector(c)).z)
    return round(max(zs) - min(zs), 3) if zs else None


# --------------------------------------------------------------------------- #
# hoja de control: expresiones + picos de clips
# --------------------------------------------------------------------------- #
def qa_stills(arm, ex, spec):
    """Stills de revisión de la FASE 4.7: hoja de expresiones y picos del kit.

    Se renderiza DESPUÉS de guardar: el estudio (ciclorama, luces, cámaras)
    no contamina la variante guardada.
    """
    S.world(color="#14100D", strength=0.40)
    S.cyclorama(width=3.2, color="#201A15")
    bpy.context.view_layer.update()

    head_pb = arm.pose.bones.get("Head")
    head_pos = arm.matrix_world @ head_pb.matrix.translation if head_pb \
        else Vector((0.0, 0.0, 1.5))
    S.lights(target=(head_pos.x, head_pos.y, head_pos.z - 0.25))

    outdir = P.renders(os.path.join("characters", spec["id"]), "animkit")
    cam_front = S.camera("QA_front", lens=50)
    S.aim(cam_front, (0, 0, 0.92), azimuth=18, elevation=4, coverage=2.05)
    cam_face = S.camera("QA_face", lens=50)
    S.aim(cam_face, (head_pos.x, head_pos.y, head_pos.z),
          azimuth=6, elevation=2, coverage=0.46)

    S.render_setup(engine="BLENDER_EEVEE", samples=48, res=(540, 960),
                   view="AgX")

    # --- hoja de expresiones (cuerpo en reposo) ---------------------------
    AK.reset_pose(arm)
    for preset in ex.presets():
        ex.set(preset)
        name = "expr_%s.png" % preset
        S.render_still(os.path.join(outdir, name), cam=cam_face)
        print("@@STILL@@", name)
    ex.set("rest")

    # --- picos del kit de clips -------------------------------------------
    for cname in QA_CLIPS:
        meta = CL.CLIP_TABLE.get(cname)
        act = bpy.data.actions.get(cname)
        if not meta or act is None:
            continue
        if arm.animation_data is None:
            arm.animation_data_create()
        arm.animation_data.action = act
        bpy.context.scene.frame_set(meta["peak"])
        name = "clip_%s.png" % cname.replace("SRV_", "")
        S.render_still(os.path.join(outdir, name), cam=cam_front)
        print("@@STILL@@", name, "f%d" % meta["peak"])
        arm.animation_data_clear()
    AK.reset_pose(arm)
    print("@@QA@@", "hoja de control en", outdir)
    return outdir


# --------------------------------------------------------------------------- #
# registro en la biblioteca (patrón de build_cartoon_cast.py)
# --------------------------------------------------------------------------- #
def _sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            block = fh.read(chunk)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def register(spec, blend_path, arm, ex, clips, report):
    mid = "servi-anim-kit-" + spec["id"]
    pack = spec.get("pack", "modular-men")
    pack_url = {
        "modular-men": "https://quaternius.com/packs/modularmen.html",
        "modular-women":
            "https://quaternius.com/packs/ultimatemodularwomen.html",
    }.get(pack, "https://quaternius.com/")
    rel = os.path.relpath(
        blend_path, os.path.join(REPO, "storage", "library")).replace(os.sep, "/")
    today = date.today().isoformat()
    item = {
        "id": mid,
        "name": "Servi %s AnimKit" % spec["label"],
        "kind": "character",
        "status": "preview",
        "source": {
            "platform": "derivado local (Quaternius CC0)",
            "url": pack_url,
            "author": "Quaternius (base CC0) · kit de animación Servi",
            "project": "Servi-marketing FASE 4.7",
            "downloaded_at": today,
        },
        "license": {
            "name": "CC0 1.0",
            "url": "https://creativecommons.org/publicdomain/zero/1.0/",
            "commercial": True,
            "modification": True,
            "redistribution": True,
            "attribution_required": False,
            "share_alike": False,
            "credit": "Quaternius (CC0)",
            "notes": ("Derivado de servi-cartoon-%s (base CC0 del pack %s). "
                      "Ni el original ni la variante cartoon se "
                      "modifican." % (spec["id"], pack)),
        },
        "derived_from": "servi-cartoon-" + spec["id"],
        "files": {
            "source": rel,
            "sha256": _sha256(blend_path),
            "bytes": os.path.getsize(blend_path),
            "format": "blend",
            "generated_by": "blender/scripts/build_animation_kit.py --character " + spec["id"],
        },
        "technical": {
            "tris": report.get("stats", {}).get("eval_tris"),
            "base_tris": report.get("stats", {}).get("base_tris"),
            "materials": len(bpy.data.materials),
            "bones": len(arm.data.bones),
            "height_m": report.get("height_m"),
            "rigged": True,
            "faces": True,
            "hands": True,
            "clothing": True,
            "expressions": len(ex.presets()) if ex.ok else 0,
            "clips_servi": len(clips),
            "animations": len(bpy.data.actions),
            "engine": "Blender 5.x / EEVEE",
        },
        "clips": [{"name": c["name"], "frames": c["frames"],
                   "peak": c["peak"], "label": c["label"],
                   "use": c["use"]} for c in clips],
        "expressions": list(ex.presets()) if ex.ok else [],
        "previews": "characters/%s/animkit" % spec["id"],
        "use": {
            "roles": sorted(set(list(spec.get("roles", [])) + ["animacion"])),
            "campaigns": sorted(set(spec.get("campaigns", []))),
        },
        "notes": ("Variante AnimKit de %s (%s, FASE 4.7 · 4.8): "
                  "expresiones faciales keyframables (presets %s) con "
                  "parpadeo e intercambio de boca, y %d clips de actuación "
                  "SRV_* como Acciones reutilizables por NLA. Las %d "
                  "acciones del pack Quaternius se conservan. El builder "
                  "completa source/sha256/bytes al generar." %
                  (spec.get("name") or spec["label"], spec["label"],
                   ", ".join(ex.presets()) if ex.ok else "—",
                   len(clips), report.get("pack_actions", 0))),
    }
    ipath = os.path.join(REPO, "library", "items", mid + ".json")
    os.makedirs(os.path.dirname(ipath), exist_ok=True)
    with open(ipath, "w", encoding="utf-8") as fh:
        json.dump(item, fh, ensure_ascii=False, indent=2)
    print("@@MANIFEST@@", ipath)

    cpath = os.path.join(REPO, "library", "catalog.json")
    cat = {"schema": 1, "updated": today, "count": 0, "items": []}
    if os.path.exists(cpath):
        with open(cpath, "r", encoding="utf-8") as fh:
            cat = json.load(fh)
    items = [i for i in cat.get("items", []) if i.get("id") != mid]
    items.append(item)
    cat["items"] = sorted(items, key=lambda i: i.get("id", ""))
    cat["count"] = len(items)
    cat["updated"] = today
    with open(cpath, "w", encoding="utf-8") as fh:
        json.dump(cat, fh, ensure_ascii=False, indent=2)
    print("@@CATALOG@@", cpath)


# --------------------------------------------------------------------------- #
# construcción
# --------------------------------------------------------------------------- #
def build_one(spec, opts):
    variant = opts.get("variant") or find_cartoon_variant(spec)
    if not os.path.isfile(variant):
        print("@@ERROR@@", "no existe la variante cartoon:", variant)
        print("@@ERROR@@", "genera primero con build_cartoon_cast.py "
              "--character", spec["id"])
        return False
    print("@@BUILD@@", "AnimKit de", spec["id"], "<-", variant)
    bpy.ops.wm.open_mainfile(filepath=variant)
    arm = find_armature()
    if arm is None:
        print("@@ERROR@@", "sin armadura en", variant)
        return False
    AK.reset_pose(arm)

    pack_actions = len(bpy.data.actions)

    # 1 · sistema de expresiones faciales (rostro 4.6.4 → keyframable)
    ex = EXE.prepare(arm)
    print("@@EXPR@@", "presets:", ", ".join(ex.presets()) if ex.ok
          else "INACTIVO (rostro incompleto)")

    # 2 · kit de clips de actuación (Acciones SRV_*)
    clips = CL.build_clips(arm)
    for c in clips:
        print("@@KITROW@@", c["name"], c["frames"], c["label"], c["use"])

    # 3 · estadística y reporte
    report = {"stats": CT.stats(arm), "height_m": height_m(),
              "pack_actions": pack_actions,
              "expressions": len(ex.presets()) if ex.ok else 0}
    st = report["stats"]
    print("@@STATS@@", "tris base:", st["base_tris"],
          "· evaluados:", st["eval_tris"], "· huesos:", st["bones"],
          "· acciones:", len(bpy.data.actions),
          "(pack %d + kit %d)" % (pack_actions, len(clips)))

    # 4 · guardar SOLO la variante AnimKit (regla de storage/, fuera de Git)
    pack = spec.get("pack", "modular-men")
    out = opts.get("out") or os.path.join(
        REPO, "storage", "library", "quaternius", pack, "variants",
        spec["blend_out"].replace("-Cartoon", "-AnimKit"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print("@@SAVED@@", out)

    # 5 · registro en biblioteca
    register(spec, out, arm, ex, clips, report)

    # 6 · hoja de control (después de guardar: no contamina la variante)
    if opts.get("qa"):
        qa_stills(arm, ex, spec)
    return True


def main():
    opts = {"qa": flag("--qa"),
            "variant": arg("--variant"),
            "out": arg("--out")}
    want = arg("--character", "electricista")
    if want not in CAST.CAST:
        print("@@ERROR@@", "personaje desconocido:", want,
              "· disponibles:", ", ".join(CAST.CAST))
        return
    spec = CAST.CAST[want]
    ok = build_one(spec, opts)
    print("@@DONE@@", "1 de 1" if ok else "0 de 1")
    print("siguiente: python blender\\scripts\\library_index.py --verify --write")


main()
