"""Indice y validador de la biblioteca 3D.

Cada recurso vive en `library/items/<id>.json` (metadatos versionados) y sus
binarios en `storage/library/<...>` (fuera de Git). Este script valida los
manifiestos, comprueba que los archivos existan, verifica el SHA-256 y
regenera `library/catalog.json`.

Uso (sin Blender):
    python blender/scripts/library_index.py
    python blender/scripts/library_index.py --verify
    python blender/scripts/library_index.py --write
"""
import argparse
import hashlib
import json
import os
import re
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
LIB = os.path.join(ROOT, "library")
ITEMS = os.path.join(LIB, "items")
CATALOG = os.path.join(LIB, "catalog.json")

REQUIRED = {
    "id": str, "name": str, "kind": str, "status": str,
    "source": dict, "license": dict, "files": dict, "technical": dict,
}
SOURCE_REQUIRED = ("platform", "url", "author")
LICENSE_REQUIRED = ("name", "url", "commercial", "modification",
                    "redistribution", "attribution_required")
KINDS = {"character", "prop", "environment", "material", "hdri",
         "animation", "rig", "texture", "reference"}
STATUS = {"incoming", "preview", "approved", "rejected", "reference"}


def sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            block = fh.read(chunk)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def load_items():
    out = []
    if not os.path.isdir(ITEMS):
        return out
    for name in sorted(os.listdir(ITEMS)):
        if not name.endswith(".json"):
            continue
        path = os.path.join(ITEMS, name)
        try:
            with open(path, "r", encoding="utf-8") as fh:
                out.append((name, json.load(fh)))
        except Exception as exc:  # noqa: BLE001
            print(f"ERROR {name}: JSON invalido ({exc})")
    return out


def validate(name, item, verify=False):
    errs = []
    for key, typ in REQUIRED.items():
        if key not in item:
            errs.append(f"falta '{key}'")
        elif not isinstance(item[key], typ):
            errs.append(f"'{key}' debe ser {typ.__name__}")
    if errs:
        return errs

    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,60}", item["id"]):
        errs.append("id debe ser slug en minusculas (3-61, a-z0-9-)")
    if not name.startswith(item["id"]):
        errs.append(f"el archivo {name} no empieza por el id {item['id']}")
    if item["kind"] not in KINDS:
        errs.append(f"kind '{item['kind']}' no esta en {sorted(KINDS)}")
    if item["status"] not in STATUS:
        errs.append(f"status '{item['status']}' no esta en {sorted(STATUS)}")
    for key in SOURCE_REQUIRED:
        if not item["source"].get(key):
            errs.append(f"source.{key} vacio")
    for key in LICENSE_REQUIRED:
        if key not in item["license"]:
            errs.append(f"license.{key} ausente")
    if item["license"].get("name") in {"", "?", None}:
        errs.append("license.name indefinida")
    if item["license"].get("attribution_required") and not item["license"].get(
            "credit"):
        errs.append("attribution_required sin license.credit")

    rel = item["files"].get("source")
    if rel:
        path = os.path.join(ROOT, "storage", "library", rel.replace("/", os.sep))
        if not os.path.isfile(path):
            errs.append(f"no existe {path}")
        else:
            size = os.path.getsize(path)
            declared = item["files"].get("bytes")
            if declared and declared != size:
                errs.append(f"bytes declarados {declared} != {size}")
            if verify and item["files"].get("sha256"):
                digest = sha256(path)
                if digest != item["files"]["sha256"]:
                    errs.append("sha256 no coincide")
    return errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true",
                    help="recalcular SHA-256 de cada binario")
    ap.add_argument("--write", action="store_true",
                    help="regenerar library/catalog.json")
    args = ap.parse_args()

    items = load_items()
    total_err = 0
    rows = []
    for name, item in items:
        errs = validate(name, item, verify=args.verify)
        total_err += len(errs)
        rows.append(item)
        flag = "ok" if not errs else "ERROR"
        lic = item.get("license", {}).get("name", "?")
        tri = item.get("technical", {}).get("tris")
        print(f"{flag:5s} {item.get('id','?'):24s} {item.get('status','?'):9s} "
              f"{lic:12s} tris={tri}")
        for e in errs:
            print(f"      - {e}")

    if args.write:
        os.makedirs(LIB, exist_ok=True)
        cat = {
            "schema": 1,
            "updated": date.today().isoformat(),
            "count": len(rows),
            "items": sorted(rows, key=lambda r: r.get("id", "")),
        }
        with open(CATALOG, "w", encoding="utf-8") as fh:
            json.dump(cat, fh, ensure_ascii=False, indent=2)
        print(f"escrito {CATALOG} ({len(rows)} recursos)")

    print(f"\n{len(rows)} recursos, {total_err} errores")
    return 1 if total_err else 0


if __name__ == "__main__":
    sys.exit(main())
