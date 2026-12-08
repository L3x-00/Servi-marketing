#!/usr/bin/env python3
"""Convierte la salida JSON de Rhubarb Lip Sync al timeline de visemas Servi.

Cadena de integracion local (docs/produccion/IA_LOCAL_INTEGRACION.md):

    texto -> Piper (voz es_ES-davefx-medium) -> WAV
          -> Rhubarb (mouthCues, visemas Preston Blair A-X) -> ESTE SCRIPT
          -> visemes_servi.json -> blender/scripts/lipsync_probe.py (rostro AnimKit)

Mapeo Preston Blair -> sistema de expresiones de la FASE 4.7
(docs/produccion/ANIMACION_COMEDIA.md, seccion "Limites conocidos"): la boca
abierta (SRVE_MouthOpen) escala con la apertura del visema; los cierres (A)
mantienen la boca en reposo y X (silencio) tambien. Es una aproximacion
DELIBERADA para verificar la cadena de extremo a extremo; la fase de voces
afinara el mapeo por fonema del espanol (la fonetica de Rhubarb es inglesa,
por eso el analisis se pide con -r phonetic).

Uso:
    python tools/verify/rhubarb_to_servi.py --in labios.json --out visemes_servi.json [--fps 30]
    python tools/verify/rhubarb_to_servi.py --in labios.json --out v.json --preset happy
"""
import argparse
import datetime
import json
import os
import sys

# Presets faciales validos (FASE 4.7, servi/expressions.py). El preset es la
# expresion base de la escena; la boca la conduce el audio en cada visema.
PRESETS = ("blink", "focus", "happy", "oops", "proud", "rest", "surprise")

# visema -> estado del rostro; "mouth": None = boca cerrada (linea de reposo)
MAPA = {
    "A": {"mouth": None, "mouth_scale": 1.0, "hide_smile": False,
          "nota": "labios cerrados (p, b, m): se conserva la boca en reposo"},
    "B": {"mouth": "open", "mouth_scale": 0.40, "hide_smile": False,
          "nota": "dientes apretados (consonantes)"},
    "C": {"mouth": "open", "mouth_scale": 0.60, "hide_smile": False,
          "nota": "abierta media (e, a corta)"},
    "D": {"mouth": "open", "mouth_scale": 0.80, "hide_smile": False,
          "nota": "abierta amplia (a fuerte)"},
    "E": {"mouth": "open", "mouth_scale": 0.55, "hide_smile": False,
          "nota": "redondeada media (o)"},
    "F": {"mouth": "open", "mouth_scale": 0.45, "hide_smile": False,
          "nota": "labio contra dientes (f, v)"},
    "G": {"mouth": "open", "mouth_scale": 0.65, "hide_smile": False,
          "nota": "posterior (k, g)"},
    "H": {"mouth": "open", "mouth_scale": 0.85, "hide_smile": False,
          "nota": "mandibula caida"},
    "X": {"mouth": None, "mouth_scale": 1.0, "hide_smile": False,
          "nota": "silencio / reposo"},
}
DEFECTO = {"mouth": "open", "mouth_scale": 0.50, "hide_smile": False,
           "nota": "aproximacion por defecto"}


def mismo_estado(a, b):
    return (a["preset"] == b["preset"] and a["mouth"] == b["mouth"]
            and a["mouth_scale"] == b["mouth_scale"]
            and a["hide_smile"] == b["hide_smile"])


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--in", dest="infile", required=True,
                    help="JSON de salida de Rhubarb (-f json)")
    ap.add_argument("--out", dest="outfile", required=True,
                    help="JSON del timeline Servi para lipsync_probe.py")
    ap.add_argument("--fps", type=int, default=30, help="fps del proyecto (30)")
    ap.add_argument("--preset", default="rest", choices=PRESETS,
                    help="expresion base de la escena (por defecto rest)")
    args = ap.parse_args()

    if not os.path.isfile(args.infile):
        print("@@ERROR@@ no existe:", args.infile)
        sys.exit(1)
    with open(args.infile, encoding="utf-8") as f:
        datos = json.load(f)

    cues_in = datos.get("mouthCues") or []
    if not cues_in:
        print("@@ERROR@@ el JSON no tiene mouthCues (revisar la corrida de Rhubarb)")
        sys.exit(1)

    fps = args.fps if args.fps > 0 else 30
    cues = []
    for c in cues_in:
        visema = str(c.get("value") or "X").strip().upper()
        m = MAPA.get(visema, DEFECTO)
        inicio = float(c.get("start") or 0.0)
        cues.append({
            "frame": max(1, 1 + round(inicio * fps)),
            "visema": visema,
            "inicio": inicio,
            "fin": float(c.get("end") or inicio),
            "preset": args.preset,     # expresion base; la boca lleva la voz
            "mouth": m["mouth"],
            "mouth_scale": m["mouth_scale"],
            "hide_smile": m["hide_smile"],
            "nota": m["nota"],
        })

    # fusion de runs identicos: menos keyframes, misma lectura
    fusion = []
    for c in cues:
        if fusion and mismo_estado(fusion[-1], c):
            fusion[-1]["fin"] = c["fin"]
        else:
            fusion.append(dict(c))

    duracion = max(c["fin"] for c in fusion) if fusion else 0.0
    conteo = {}
    for c in cues:
        conteo[c["visema"]] = conteo.get(c["visema"], 0) + 1

    salida = {
        "meta": {
            "generado": datetime.datetime.now().isoformat(timespec="seconds"),
            "fuente": os.path.basename(args.infile),
            "fps": fps,
            "visemas_originales": len(cues),
            "estados_fusionados": len(fusion),
            "duracion_s": round(duracion, 3),
            "conteo_visemas": conteo,
            "preset": args.preset,
            "mapeo": "Preston Blair -> expresiones FASE 4.7 (aproximacion; ver doc)",
        },
        "cues": fusion,
    }
    with open(args.outfile, "w", encoding="utf-8") as f:
        json.dump(salida, f, ensure_ascii=False, indent=2)

    print("@@VISEMAS@@", len(cues), "visemas ->", len(fusion), "estados,",
          "%.2fs" % duracion)
    detalle = ", ".join("%s:%d" % (k, v) for k, v in sorted(conteo.items()))
    print("@@DETALLE@@", detalle)
    print("@@OUT@@", args.outfile)


if __name__ == "__main__":
    main()
