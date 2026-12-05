"""Rutas canónicas del pipeline 3D.

Regla del repositorio (`AGENTS.md`): los binarios viven en `storage/` y quedan
fuera de Git. Aquí solo se resuelven rutas; nada se crea hasta que se escribe.
"""
import os

#: Raíz del repositorio (…/servi-marketing). `blender/scripts/servi/paths.py`.
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))

#: Binarios: .blend, renders, GLB, texturas pesadas.
STORAGE = os.path.join(REPO, "storage", "blender")

#: Un subdirectorio por personaje/escena.
def asset_dir(slug):
    d = os.path.join(STORAGE, slug)
    return d


def ensure(*parts):
    p = os.path.join(*parts)
    os.makedirs(p, exist_ok=True)
    return p


def blend(slug, name=None):
    return os.path.join(asset_dir(slug), f"{name or slug}.blend")


def renders(slug, *sub):
    return ensure(asset_dir(slug), "renders", *sub)


def exports(slug):
    return ensure(asset_dir(slug), "export")
