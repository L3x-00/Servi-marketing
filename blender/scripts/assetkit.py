"""Utilidades para importar y normalizar assets de terceros.

Los OBJ de MakeHuman/MPFB2 traen el cuerpo y decenas de grupos auxiliares
(joints, helper-skirt, helper-hair...) en un solo objeto. Este modulo importa
solo los grupos pedidos, con UVs, para poder evaluar la malla real.
"""
import bpy


def obj_groups(path):
    """Devuelve la lista de grupos 'g' del archivo, en orden de aparicion."""
    seen = []
    with open(path, "r", encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            if line.startswith("g "):
                name = line[2:].strip()
                if name and name not in seen:
                    seen.append(name)
    return seen


def import_obj_groups(path, keep=("body",), object_name="ASSET", y_up=True):
    """Importa un OBJ conservando solo los grupos de `keep`.

    `y_up`: el archivo usa Y como vertical (MakeHuman). Se rota a Z-up.
    Devuelve el objeto creado (o None si no habia geometria).
    """
    verts, uvs, faces, face_uv = [], [], [], []
    vmap = {}
    vcount = 0
    group = None
    uv_index = []
    with open(path, "r", encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            if line.startswith("v "):
                _, x, y, z = line.split()[:4]
                x, y, z = float(x), float(y), float(z)
                if y_up:
                    y, z = -z, y
                verts.append((x, y, z))
                vcount += 1
            elif line.startswith("vt "):
                parts = line.split()
                uvs.append((float(parts[1]), float(parts[2])))
            elif line.startswith("g "):
                group = line[2:].strip()
            elif line.startswith("f "):
                if group not in keep:
                    continue
                idx, uv = [], []
                for tok in line.split()[1:]:
                    bits = tok.split("/")
                    i = int(bits[0])
                    i = i - 1 if i > 0 else vcount + i
                    idx.append(i)
                    if len(bits) > 1 and bits[1]:
                        j = int(bits[1])
                        uv.append(j - 1 if j > 0 else len(uvs) + j)
                    else:
                        uv.append(-1)
                for i in idx:
                    vmap.setdefault(i, len(vmap))
                faces.append([vmap[i] for i in idx])
                face_uv.append([vmap[i] if False else uv[k]
                                for k, i in enumerate(idx)])

    if not faces:
        return None

    ordered = sorted(vmap, key=vmap.get)
    coords = [verts[i] for i in ordered]
    me = bpy.data.meshes.new(object_name)
    me.from_pydata(coords, [], faces)
    me.validate(verbose=False)

    if uvs:
        layer = me.uv_layers.new(name="UVMap")
        for poly, uv in zip(me.polygons, face_uv):
            for li, uvi in zip(poly.loop_indices, uv):
                if 0 <= uvi < len(uvs):
                    layer.data[li].uv = uvs[uvi]

    me.update()
    ob = bpy.data.objects.new(object_name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def drop_helpers(ob, keep_groups=("body",)):
    """Elimina caras cuyo grupo no este en `keep_groups` (malla ya importada).

    Pensado para assets que llegan como un unico objeto con vertex groups.
    """
    names = {g.index for g in ob.vertex_groups if g.name in keep_groups}
    if not names:
        return ob
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    doomed = [f for f in bm.faces
              if not any(g.group in names for v in f.verts for g in v.groups)]
    bmesh.ops.delete(bm, geom=doomed, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    return ob
