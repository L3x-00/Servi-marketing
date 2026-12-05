"""Caja de cada grupo `part:*`: dónde quedó realmente cada pieza."""
import bpy

body = bpy.data.objects["SRV_Gasfitero_Body"]
me = body.data
group_idx = {vg.index: vg.name for vg in body.vertex_groups}
boxes = {}
for v in me.vertices:
    for g in v.groups:
        if g.group not in group_idx:
            continue
        if not group_idx[g.group].startswith("part:"):
            continue
        b = boxes.setdefault(group_idx[g.group], [1e9, -1e9, 1e9, -1e9, 1e9, -1e9])
        b[0] = min(b[0], v.co.x); b[1] = max(b[1], v.co.x)
        b[2] = min(b[2], v.co.y); b[3] = max(b[3], v.co.y)
        b[4] = min(b[4], v.co.z); b[5] = max(b[5], v.co.z)

for k in sorted(boxes):
    if any(t in k for t in ("lid", "eye", "brow", "lip", "mouth", "head")):
        b = boxes[k]
        print(f"{k:20s} x {b[0]:+.4f}..{b[1]:+.4f}  y {b[2]:+.4f}..{b[3]:+.4f}  "
              f"z {b[4]:.4f}..{b[5]:.4f}")
print("@@JSON@@{\"ok\":true}")
