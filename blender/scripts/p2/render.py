"""Renderiza una secuencia del piloto cartoon.

    & $bl -b -P blender\\scripts\\p2\\render.py -- --blend ... --out ... --start 1 --end 360 --res 540 --samples 8
"""

import bpy
import os
import sys


def arg(name, default=None):
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    for i, a in enumerate(argv):
        if a == name and i + 1 < len(argv):
            return argv[i + 1]
    return default


def main():
    blend = arg("--blend", r"D:\servi-marketing\storage\blender\p2\p2_anim.blend")
    out = arg("--out", r"D:\servi-marketing\storage\blender\p2\preview_frames")
    start = int(arg("--start", "1"))
    end = int(arg("--end", "360"))
    w = int(arg("--res", "540"))
    samples = int(arg("--samples", "8"))
    percent = int(arg("--percent", "100"))

    bpy.ops.wm.open_mainfile(filepath=blend)
    sc = bpy.context.scene

    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = samples
    sc.render.resolution_x = w
    sc.render.resolution_y = int(w * 16 / 9)
    sc.render.resolution_percentage = percent
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.use_overwrite = False
    sc.render.use_placeholder = True
    sc.view_settings.view_transform = "AgX"
    sc.frame_start = start
    sc.frame_end = end

    os.makedirs(out, exist_ok=True)
    sc.render.filepath = os.path.join(out, "f_")

    bpy.ops.render.render(animation=True)
    print("@@RENDERED@@", out, start, end)


main()
