"""Renderiza las vistas de aprobación del personaje desde el .blend guardado.

    blender -b storage/blender/gasfitero/gasfitero.blend -P blender/scripts/render_views.py -- --views front three_quarter side back face

Cada vista usa la cámara `CAM_<Vista>` del .blend. Escribe PNG en
`storage/blender/<slug>/renders/` y devuelve tiempos por vista.
"""
import json
import os
import sys
import time

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from servi import paths, studio  # noqa: E402

SLUG = "gasfitero"
NAMES = {"front": "CAM_Front", "three_quarter": "CAM_ThreeQuarter", "side": "CAM_Side",
         "back": "CAM_Back", "face": "CAM_Face", "portrait": "CAM_Portrait"}


def run(views=None, samples=None, res=None, tag=""):
    views = views or ["front", "three_quarter", "side", "back", "face"]
    sc = bpy.context.scene
    if samples:
        sc.eevee.taa_render_samples = samples
    if res:
        sc.render.resolution_x, sc.render.resolution_y = res
    out_dir = paths.renders(SLUG)
    results = []
    for v in views:
        cam_name = NAMES.get(v, f"CAM_{v}")
        cam = bpy.data.objects.get(cam_name)
        if cam is None:
            results.append({"view": v, "ok": False, "error": f"falta {cam_name}"})
            continue
        sc.camera = cam
        name = f"{tag}{v}.png" if tag else f"{v}.png"
        path = os.path.join(out_dir, name)
        sc.render.filepath = path
        t = time.time()
        bpy.ops.render.render(write_still=True)
        results.append({"view": v, "ok": os.path.exists(path),
                        "file": path, "sec": round(time.time() - t, 1)})
    return {"ok": all(r["ok"] for r in results), "renders": results}


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    views = None
    samples = None
    res = None
    tag = ""
    i = 0
    while i < len(args):
        if args[i] == "--views":
            i += 1
            views = []
            while i < len(args) and not args[i].startswith("--"):
                views.append(args[i])
                i += 1
            continue
        if args[i] == "--samples":
            samples = int(args[i + 1])
            i += 2
            continue
        if args[i] == "--res":
            res = (int(args[i + 1]), int(args[i + 2]))
            i += 3
            continue
        if args[i] == "--tag":
            tag = args[i + 1]
            i += 2
            continue
        i += 1
    print("@@JSON@@" + json.dumps(run(views, samples, res, tag=tag), separators=(",", ":")))
