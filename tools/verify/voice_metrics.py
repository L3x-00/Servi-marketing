#!/usr/bin/env python3
"""Metricas objetivas de una muestra de voz (apoyo al casting, no lo reemplaza).

Mide lo que una grabacion puede demostrar sin oido humano:

- F0 mediana (Hz) sobre las tramas sonoras, con YIN (de Cheveigne & Kawahara,
  2002): funcion de diferencia acumulada normalizada, umbral 0,15 e
  interpolacion parabolica. YIN evita el error de octava que produce la
  autocorrelacion simple, que es el error tipico al describir un registro.
- Proporcion de voz sonora (tramas sobre el umbral de energia / tramas
  totales): aproxima cuanto silencio y pausa hay.
- Duracion, palabras por minuto y caracteres por segundo del texto declarado.
- Energia (RMS en dBFS) y pico, para comprobar que la normalizacion corrio.

Lo que NO mide: acento, naturalidad, timbre agradable ni adecuacion al publico.
Eso lo decide una escucha humana (ver `docs/produccion/VOCES_ELENCO.md`).

`--selftest` valida el medidor con tonos armonicos de F0 conocida y con ruido
(que debe salir no sonoro). Sin ese control, el numero de F0 no es evidencia.

Uso:
    python tools/verify/voice_metrics.py muestra1.wav [muestra2.wav ...]
    python tools/verify/voice_metrics.py --selftest
    python tools/verify/voice_metrics.py --json muestra.wav

Salida por archivo:
    @@VOICE@@ ruta | f0=..Hz | sonora=..% | dur=..s | wpm=.. | rms=..dBFS
"""
import argparse
import json
import math
import os
import sys
import wave

import numpy as np

FMIN, FMAX = 60.0, 500.0
FRAME, HOP = 0.040, 0.010
YIN_THRESHOLD = 0.15
VOICED_MAX = 0.30          # cmndf minimo aceptable para considerar la trama sonora
SILENCE_DBFS = -45.0


def load_wav(path):
    with wave.open(path, "rb") as w:
        sr = w.getframerate()
        ch = w.getnchannels()
        width = w.getsampwidth()
        n = w.getnframes()
        raw = w.readframes(n)
    if width == 2:
        x = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    elif width == 4:
        x = np.frombuffer(raw, dtype="<i4").astype(np.float64) / 2147483648.0
    elif width == 1:
        x = (np.frombuffer(raw, dtype=np.uint8).astype(np.float64) - 128.0) / 128.0
    else:
        raise ValueError("ancho de muestra no soportado: %d bytes" % width)
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    return x, sr


def frames(x, sr):
    win = int(FRAME * sr)
    step = int(HOP * sr)
    if len(x) < win:
        return []
    return [(i, x[i:i + win]) for i in range(0, len(x) - win + 1, step)]


def yin_pitch(seg, sr):
    """F0 de una trama con YIN. Devuelve (hz, calidad) o (None, calidad)."""
    w = len(seg)
    seg = seg - seg.mean()
    if not np.any(seg):
        return None, 1.0
    tau_min = max(2, int(sr / FMAX))
    tau_max = min(w - 2, int(sr / FMIN))
    if tau_max <= tau_min:
        return None, 1.0

    # funcion de diferencia d(tau) en la forma exacta de YIN
    sq = np.concatenate(([0.0], np.cumsum(seg ** 2)))
    total = sq[-1]
    corr = np.correlate(seg, seg, mode="full")[w - 1:]
    tau = np.arange(tau_max + 1)
    e_head = sq[np.clip(w - tau, 0, w)]          # suma de x[0..w-tau-1]^2
    e_tail = total - sq[np.clip(tau, 0, w)]      # suma de x[tau..w-1]^2
    d = e_head + e_tail - 2.0 * corr[:tau_max + 1]
    d[0] = 0.0
    d = np.maximum(d, 0.0)

    cmndf = np.ones_like(d)
    cum = np.cumsum(d[1:])
    cmndf[1:] = d[1:] * np.arange(1, len(d)) / np.maximum(cum, 1e-12)
    cmndf[0] = 1.0

    rng = cmndf[tau_min:tau_max + 1]
    if not rng.size:
        return None, 1.0
    below = np.where(rng < YIN_THRESHOLD)[0]
    if below.size:
        i = int(below[0])
        # primer minimo local por debajo del umbral (evita el "valle" inicial)
        j = i
        while j + 1 < rng.size and rng[j + 1] < rng[j]:
            j += 1
        i = j
    else:
        i = int(np.argmin(rng))
    quality = float(rng[i])
    idx = i + tau_min

    # interpolacion parabolica sobre cmndf
    if 1 <= idx < len(cmndf) - 1:
        y0, y1, y2 = cmndf[idx - 1], cmndf[idx], cmndf[idx + 1]
        den = y0 - 2.0 * y1 + y2
        delta = 0.5 * (y0 - y2) / den if abs(den) > 1e-12 else 0.0
        delta = float(np.clip(delta, -0.5, 0.5))
    else:
        delta = 0.0
    period = idx + delta
    if period <= 1:
        return None, quality
    hz = sr / period
    if not (FMIN <= hz <= FMAX):
        return None, quality
    return float(hz), quality


def measure(path, text=None):
    x, sr = load_wav(path)
    if not len(x):
        return {"file": path, "error": "vacio"}
    dur = len(x) / sr
    rms = float(np.sqrt(np.mean(x ** 2)))
    db = 20.0 * math.log10(max(rms, 1e-9))
    peak = float(np.max(np.abs(x)))

    pitches = []
    sounding = 0
    free = 0
    for _, seg in frames(x, sr):
        e = float(np.sqrt(np.mean(seg ** 2)))
        edb = 20.0 * math.log10(max(e, 1e-9))
        if edb < SILENCE_DBFS:
            continue
        free += 1
        hz, q = yin_pitch(seg, sr)
        if hz is not None and q <= VOICED_MAX:
            pitches.append(hz)
            sounding += 1

    out = {
        "file": path,
        "duration_s": round(dur, 3),
        "sample_rate": sr,
        "frames": free,
        "voiced_frames": sounding,
        "voiced_ratio": round(sounding / free, 3) if free else None,
        "f0_median_hz": round(float(np.median(pitches)), 1) if pitches else None,
        "f0_p10_hz": round(float(np.percentile(pitches, 10)), 1) if pitches else None,
        "f0_p90_hz": round(float(np.percentile(pitches, 90)), 1) if pitches else None,
        "rms_dbfs": round(db, 1),
        "peak_dbfs": round(20.0 * math.log10(max(peak, 1e-9)), 1),
    }
    if text:
        words = [w for w in text.replace("\n", " ").split(" ") if w.strip()]
        out["words"] = len(words)
        out["words_per_min"] = round(len(words) / dur * 60.0, 1) if dur > 0 else None
        out["chars_per_s"] = round(len(text) / dur, 1) if dur > 0 else None
    return out


def harmonic_tone(f0, sr=22050, seconds=1.5, harmonics=6, noise=0.01, seed=7):
    rng = np.random.default_rng(seed)
    t = np.arange(int(seconds * sr)) / sr
    x = np.zeros_like(t)
    for k in range(1, harmonics + 1):
        x += (1.0 / k) * np.sin(2 * math.pi * k * f0 * t + 0.3 * k)
    x += noise * rng.standard_normal(len(t))
    x /= np.max(np.abs(x))
    return x, sr


def selftest():
    ok = True
    print("== selftest: tonos armonicos de F0 conocida ==")
    for f0 in (90.0, 110.0, 126.0, 160.0, 177.0, 197.0, 210.0, 240.0):
        x, sr = harmonic_tone(f0)
        got = []
        for _, seg in frames(x, sr)[20:80]:
            hz, q = yin_pitch(seg, sr)
            if hz is not None:
                got.append(hz)
        med = float(np.median(got)) if got else float("nan")
        err = abs(med - f0) / f0 * 100.0 if got else 100.0
        state = "PASS" if err < 2.0 else "FAIL"
        if state == "FAIL":
            ok = False
        print("  [%s] f0=%.1f Hz -> medido=%.1f Hz (error %.2f%%)"
              % (state, f0, med, err))

    print("== selftest: ruido sin periodo (debe salir no sonoro) ==")
    rng = np.random.default_rng(11)
    x = 0.3 * rng.standard_normal(22050)
    voiced = 0
    total = 0
    for _, seg in frames(x, 22050):
        total += 1
        hz, q = yin_pitch(seg, 22050)
        if hz is not None and q <= VOICED_MAX:
            voiced += 1
    ratio = voiced / total if total else 1.0
    state = "PASS" if ratio < 0.05 else "FAIL"
    if state == "FAIL":
        ok = False
    print("  [%s] tramas marcadas sonoras: %.1f%% (maximo 5%%)" % (state, ratio * 100))
    print("@@SELFTEST@@", "ok" if ok else "falla")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description="Metricas objetivas de voz (YIN).")
    ap.add_argument("files", nargs="*", help="WAV a medir")
    ap.add_argument("--text", help="texto original (para palabras por minuto)")
    ap.add_argument("--json", action="store_true", help="salida JSON completa")
    ap.add_argument("--selftest", action="store_true", help="validar el medidor")
    args = ap.parse_args()

    if args.selftest:
        sys.exit(selftest())
    if not args.files:
        ap.error("indica al menos un WAV o --selftest")

    results = []
    for path in args.files:
        if not os.path.isfile(path):
            print("@@ERROR@@ no existe:", path)
            continue
        r = measure(path, args.text)
        results.append(r)
        print("@@VOICE@@ %s | f0=%s Hz | sonora=%s%% | dur=%ss | rms=%s dBFS"
              % (path, r.get("f0_median_hz"), None if r["voiced_ratio"] is None
                 else round(r["voiced_ratio"] * 100), r.get("duration_s"),
                 r.get("rms_dbfs")))
        if r.get("words_per_min") is not None:
            print("         palabras=%s wpm=%s" % (r["words"], r["words_per_min"]))

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
