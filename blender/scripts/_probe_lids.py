import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from servi import character as C, materials as M  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
lib = M.build_library()
coll = bpy.context.scene.collection

for name, fn in (("lid_up", lambda: C.lid("T_LidUp", tuple(C.eye_center(1)),
                                          C.EYE_R + 0.0016, 56.0, 88.0, up=True,
                                          material=lib["skin"], collection=coll)),
                 ("lid_lo", lambda: C.lid("T_LidLo", tuple(C.eye_center(1)),
                                          C.EYE_R + 0.0016, 50.0, 84.0, up=False,
                                          material=lib["skin"], collection=coll))):
    ob = fn()
    vs = [v.co for v in ob.data.vertices]
    lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    print(f"{name}: x {lo.x:.4f}..{hi.x:.4f}  y {lo.y:.4f}..{hi.y:.4f}  z {lo.z:.4f}..{hi.z:.4f}")

c = C.eye_center(1)
print(f"eye center {c.x:.4f} {c.y:.4f} {c.z:.4f} r {C.EYE_R}")
