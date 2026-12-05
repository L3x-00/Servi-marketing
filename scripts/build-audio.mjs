/**
 * Generador del sistema de audio de Servi.
 *
 * Todo lo que produce este script es **original**: no descarga, samplea ni
 * deriva de ninguna grabación de terceros. Son síntesis aditiva y ruido
 * filtrado escritos aquí, así que la licencia es del proyecto y el costo es $0.
 *
 * Salidas (WAV PCM 16 bits, 48 kHz, estéreo):
 *   remotion/public/audio/music/p1-bed.wav       cama musical de 32 s
 *   remotion/public/audio/sfx/whoosh.wav         transición de barrido
 *   remotion/public/audio/sfx/ui-tap.wav         toque de interfaz
 *   remotion/public/audio/sfx/pop.wav            aparición de tarjeta
 *   remotion/public/audio/sfx/swipe.wav          desplazamiento
 *   remotion/public/audio/sfx/impact.wav         golpe grave de titular
 *   remotion/public/audio/sfx/chime.wav          identidad sonora de Servi
 *
 * Uso:
 *   node scripts/build-audio.mjs
 *   node scripts/build-audio.mjs --check   (solo verifica que existan)
 */

import fs from 'node:fs';
import path from 'node:path';
import { args, root } from './lib.mjs';

const SR = 48000;
const OUT = path.join(root, 'remotion', 'public', 'audio');
const TAU = Math.PI * 2;

/* ------------------------------------------------------------------ */
/* Utilidades de síntesis                                              */
/* ------------------------------------------------------------------ */

const clamp = (v, min = -1, max = 1) => Math.min(max, Math.max(min, v));
const smooth = (t) => t * t * (3 - 2 * t);

/** Envolvente ataque / caída exponencial, sin clics. */
function env(t, attack, decay, curve = 3) {
  if (t < 0) return 0;
  if (t < attack) return smooth(t / attack);
  return Math.exp((-curve * (t - attack)) / decay);
}

/** Envolvente ADSR simple sobre una duración. */
function adsr(t, duration, a, d, s, r) {
  if (t < 0 || t > duration) return 0;
  if (t < a) return smooth(t / a);
  if (t < a + d) return 1 - (1 - s) * smooth((t - a) / d);
  const releaseStart = duration - r;
  if (t < releaseStart) return s;
  return s * (1 - smooth((t - releaseStart) / r));
}

/** Genera la pista: array de [L, R] normalizado a -1..1. */
function track(seconds) {
  const n = Math.ceil(seconds * SR);
  const left = new Float32Array(n);
  const right = new Float32Array(n);
  return { n, left, right, seconds };
}

function addSample(buf, index, value, pan = 0) {
  if (index < 0 || index >= buf.n) return;
  const l = Math.cos(((pan + 1) * Math.PI) / 4);
  const r = Math.sin(((pan + 1) * Math.PI) / 4);
  buf.left[index] += value * l;
  buf.right[index] += value * r;
}

/** Suma una nota con parciales y desafinado estéreo. */
function note(buf, { start, duration, freq, gain = 0.2, partials = [1], pan = 0, attack = 0.01, release, detune = 0 }) {
  const begin = Math.floor(start * SR);
  const end = Math.floor((start + duration) * SR);
  const rel = release ?? Math.min(0.6, duration * 0.5);
  for (let i = begin; i < end; i += 1) {
    const t = (i - begin) / SR;
    const e = adsr(t, duration, attack, Math.max(0.05, duration * 0.3), 0.85, rel);
    if (e <= 0.0001) continue;
    let s = 0;
    partials.forEach((p, k) => {
      const amp = 1 / (k + 1.6);
      const f = freq * p * (1 + (detune / 100) * (k % 2 === 0 ? 1 : -1));
      s += amp * Math.sin(TAU * f * t + k * 0.7);
    });
    addSample(buf, i, s * e * gain, pan);
  }
}

/** Ruido filtrado de un polo (aproximación suave de paso bajo). */
function noiseSweep(buf, { start, duration, gain, fromHz, toHz, panFrom = 0, panTo = 0, q = 0.85 }) {
  const begin = Math.floor(start * SR);
  const end = Math.floor((start + duration) * SR);
  let lowL = 0;
  let lowR = 0;
  let seed = 12345;
  const rnd = () => {
    seed = (seed * 1664525 + 1013904223) % 4294967296;
    return seed / 2147483648 - 1;
  };
  for (let i = begin; i < end; i += 1) {
    const t = (i - begin) / SR;
    const p = t / duration;
    const hz = fromHz * Math.pow(toHz / fromHz, p);
    const a = 1 - Math.exp((-TAU * hz) / SR);
    const nz = rnd();
    lowL += a * (nz - lowL);
    lowR += a * (rnd() - lowR);
    const e = Math.sin(Math.PI * Math.pow(p, 0.7)) ** 1.6;
    const pan = panFrom + (panTo - panFrom) * p;
    const l = Math.cos(((pan + 1) * Math.PI) / 4) * q;
    const r = Math.sin(((pan + 1) * Math.PI) / 4) * q;
    if (i < buf.n) {
      buf.left[i] += lowL * e * gain * l;
      buf.right[i] += lowR * e * gain * r;
    }
  }
}

function writeWav(file, buf) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const channels = 2;
  const bits = 16;
  const dataSize = buf.n * channels * (bits / 8);
  const out = Buffer.alloc(44 + dataSize);
  out.write('RIFF', 0);
  out.writeUInt32LE(36 + dataSize, 4);
  out.write('WAVE', 8);
  out.write('fmt ', 12);
  out.writeUInt32LE(16, 16);
  out.writeUInt16LE(1, 20);
  out.writeUInt16LE(channels, 22);
  out.writeUInt32LE(SR, 24);
  out.writeUInt32LE(SR * channels * (bits / 8), 28);
  out.writeUInt16LE(channels * (bits / 8), 32);
  out.writeUInt16LE(bits, 34);
  out.write('data', 36);
  out.writeUInt32LE(dataSize, 40);

  let peak = 0;
  for (let i = 0; i < buf.n; i += 1) {
    peak = Math.max(peak, Math.abs(buf.left[i]), Math.abs(buf.right[i]));
  }
  const norm = peak > 0 ? 0.89 / peak : 1;

  let offset = 44;
  for (let i = 0; i < buf.n; i += 1) {
    const l = Math.tanh(buf.left[i] * norm * 1.05);
    const r = Math.tanh(buf.right[i] * norm * 1.05);
    out.writeInt16LE(Math.round(clamp(l) * 32767), offset);
    out.writeInt16LE(Math.round(clamp(r) * 32767), offset + 2);
    offset += 4;
  }

  fs.writeFileSync(file, out);
  return { bytes: out.length, peak, norm };
}

/* ------------------------------------------------------------------ */
/* Música: cama publicitaria cálida, 92 BPM, La menor                     */
/* ------------------------------------------------------------------ */

const BPM = 92;
const BEAT = 60 / BPM; // 0,652 s
const BAR = BEAT * 4; // 2,609 s
const BARS = 12;
const MUSIC_SECONDS = +(BAR * BARS + 1.2).toFixed(3);

const NOTE = {
  A1: 55.0,
  C2: 65.41,
  D2: 73.42,
  E2: 82.41,
  F2: 87.31,
  G2: 98.0,
  A2: 110.0,
  B2: 123.47,
  C3: 130.81,
  D3: 146.83,
  E3: 164.81,
  F3: 174.61,
  G3: 196.0,
  A3: 220.0,
  B3: 246.94,
  C4: 261.63,
  D4: 293.66,
  E4: 329.63,
  F4: 349.23,
  G4: 392.0,
  A4: 440.0,
  C5: 523.25,
  E5: 659.25,
  G5: 783.99
};

/** Progresión de cuatro acordes que se repite tres veces. */
const PROGRESSION = [
  { root: 'A2', tones: ['A3', 'C4', 'E4', 'G4'] }, // Am7
  { root: 'F2', tones: ['F3', 'A3', 'C4', 'E4'] }, // Fmaj7
  { root: 'C3', tones: ['C4', 'E4', 'G4', 'B3'] }, // Cmaj7
  { root: 'G2', tones: ['G3', 'B3', 'D4', 'E4'] } // G6
];

function buildMusic() {
  const buf = track(MUSIC_SECONDS);
  const chords = [];

  for (let bar = 0; bar < BARS; bar += 1) {
    const chord = PROGRESSION[bar % PROGRESSION.length];
    const start = bar * BAR;
    chords.push({ bar, start, chord });

    // Pad: acorde sostenido con entrada suave y liberación al final del compás.
    chord.tones.forEach((name, i) => {
      note(buf, {
        start: start + 0.02,
        duration: BAR * 0.98,
        freq: NOTE[name],
        gain: 0.055 - i * 0.006,
        partials: [1, 2, 3],
        pan: i === 0 ? -0.35 : i === 1 ? 0.3 : i === 2 ? -0.15 : 0.45,
        attack: 0.45,
        release: 0.9,
        detune: 4 + i
      });
    });

    // Bajo: pulso en 1 y 3, seno puro con octava.
    [0, 2].forEach((beat) => {
      note(buf, {
        start: start + beat * BEAT,
        duration: BEAT * 0.85,
        freq: NOTE[chord.root],
        gain: 0.17,
        partials: [1, 2],
        attack: 0.012,
        release: 0.35,
        pan: 0
      });
    });

    // Pulso armónico: pluck de "marimba" en contratiempos.
    const plucks = [1, 3];
    plucks.forEach((beat, idx) => {
      const name = chord.tones[(idx + 1) % chord.tones.length];
      note(buf, {
        start: start + beat * BEAT + BEAT * 0.5,
        duration: BEAT * 0.5,
        freq: NOTE[name] * 2,
        gain: 0.045,
        partials: [1, 3, 5],
        attack: 0.006,
        release: 0.28,
        pan: idx === 0 ? -0.25 : 0.25
      });
    });
  }

  // Percusión suave: bombo en 1 y 3, shaker en corcheas.
  for (let bar = 0; bar < BARS; bar += 1) {
    const start = bar * BAR;
    [0, 2].forEach((beat) => {
      const begin = Math.floor((start + beat * BEAT) * SR);
      const len = Math.floor(0.22 * SR);
      for (let i = 0; i < len; i += 1) {
        const t = i / SR;
        const f = 92 * Math.exp(-t * 26) + 44;
        const e = Math.exp(-t * 18);
        addSample(buf, begin + i, Math.sin(TAU * f * t) * e * 0.2, 0);
      }
    });
    for (let eighth = 0; eighth < 8; eighth += 1) {
      const at = start + eighth * (BEAT / 2);
      if (eighth % 2 === 1) continue;
      noiseSweep(buf, {
        start: at,
        duration: 0.06,
        gain: 0.035,
        fromHz: 6800,
        toHz: 3200,
        panFrom: -0.5,
        panTo: 0.5
      });
    }
  }

  // Aire: colchón de ruido muy bajo para que la cama no suene "midi".
  noiseSweep(buf, {
    start: 0,
    duration: MUSIC_SECONDS,
    gain: 0.012,
    fromHz: 900,
    toHz: 420,
    q: 0.6
  });

  // Fade in / fade out globales.
  const fadeIn = Math.floor(0.6 * SR);
  const fadeOut = Math.floor(1.2 * SR);
  for (let i = 0; i < buf.n; i += 1) {
    let g = 1;
    if (i < fadeIn) g = i / fadeIn;
    const tail = buf.n - i;
    if (tail < fadeOut) g *= tail / fadeOut;
    buf.left[i] *= g;
    buf.right[i] *= g;
  }

  return buf;
}

/* ------------------------------------------------------------------ */
/* Efectos                                                             */
/* ------------------------------------------------------------------ */

function sfxWhoosh() {
  const buf = track(0.55);
  noiseSweep(buf, { start: 0, duration: 0.5, gain: 0.5, fromHz: 300, toHz: 5200, panFrom: -0.7, panTo: 0.7 });
  noiseSweep(buf, { start: 0.18, duration: 0.34, gain: 0.28, fromHz: 5200, toHz: 700, panFrom: 0.7, panTo: -0.6 });
  return buf;
}

function sfxUiTap() {
  const buf = track(0.16);
  note(buf, { start: 0, duration: 0.12, freq: 1180, gain: 0.32, partials: [1, 2], attack: 0.002, release: 0.09 });
  note(buf, { start: 0, duration: 0.06, freq: 590, gain: 0.16, partials: [1], attack: 0.002, release: 0.05 });
  return buf;
}

function sfxPop() {
  const buf = track(0.28);
  const begin = 0;
  for (let i = 0; i < Math.floor(0.24 * SR); i += 1) {
    const t = i / SR;
    const f = 420 * Math.exp(t * 3.2) + 180;
    const e = Math.exp(-t * 24);
    addSample(buf, Math.floor(begin * SR) + i, Math.sin(TAU * f * t) * e * 0.4, 0);
  }
  return buf;
}

function sfxSwipe() {
  const buf = track(0.34);
  noiseSweep(buf, { start: 0, duration: 0.28, gain: 0.4, fromHz: 4200, toHz: 900, panFrom: 0.5, panTo: -0.5 });
  return buf;
}

function sfxImpact() {
  const buf = track(0.7);
  for (let i = 0; i < Math.floor(0.6 * SR); i += 1) {
    const t = i / SR;
    const f = 70 * Math.exp(-t * 7) + 38;
    const e = Math.exp(-t * 8);
    addSample(buf, i, Math.sin(TAU * f * t) * e * 0.55, 0);
  }
  noiseSweep(buf, { start: 0, duration: 0.35, gain: 0.18, fromHz: 1800, toHz: 300 });
  return buf;
}

/** Identidad sonora: tres notas ascendentes (do–mi–sol) con brillo. */
function sfxChime() {
  const buf = track(1.9);
  const seq = [
    { at: 0.0, f: NOTE.C5 },
    { at: 0.12, f: NOTE.E5 },
    { at: 0.24, f: NOTE.G5 }
  ];
  seq.forEach((step, i) => {
    note(buf, {
      start: step.at,
      duration: 1.2,
      freq: step.f,
      gain: 0.22 - i * 0.03,
      partials: [1, 2, 3, 4.2],
      attack: 0.005,
      release: 1.1,
      pan: (i - 1) * 0.3
    });
  });
  return buf;
}

/* ------------------------------------------------------------------ */
/* Ejecución                                                           */
/* ------------------------------------------------------------------ */

/* ================================================================== */
/* P1-E · Motor musical y de efectos                                   */
/* ================================================================== */
/*
 * Motor nuevo, separado del anterior a propósito: `buildMusic()` y los seis
 * efectos originales se conservan intactos para que `p1-bed.wav` y el corte
 * P1-D sigan siendo reproducibles byte a byte.
 *
 * El motor nuevo trabaja por capas (batería / armónico) para poder aplicar
 * sidechain real: el bombo baja el pad y el bajo, que es lo que hace que una
 * cama suene a aviso y no a música de fondo.
 */

const P1E_BPM = 110;
const P1E_BEAT = 60 / P1E_BPM;
const P1E_BAR = P1E_BEAT * 4;
const P1E_BARS = 12;
const P1E_SECONDS = +(P1E_BAR * P1E_BARS).toFixed(3);

const PITCH = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };

/** Frecuencia de una nota escrita, p. ej. "A4", "F#3", "Bb2". */
function hz(name) {
  const match = /^([A-G])(#|b)?(-?\d)$/.exec(name);
  if (!match) throw new Error(`Nota inválida: ${name}`);
  const accidental = match[2] === '#' ? 1 : match[2] === 'b' ? -1 : 0;
  const midi = (Number(match[3]) + 1) * 12 + PITCH[match[1]] + accidental;
  return 440 * Math.pow(2, (midi - 69) / 12);
}

/** Ruido determinista por índice absoluto de muestra. */
function hashNoise(index) {
  const x = Math.sin(index * 12.9898 + 78.233) * 43758.5453;
  return (x - Math.floor(x)) * 2 - 1;
}

/** Ruido con paso alto y paso bajo de un polo. */
function noiseBurst(buf, { at, duration, gain, pan = 0, hp = 0.5, lp = 1, curve = 12, attack = 0.002 }) {
  const begin = Math.floor(at * SR);
  const n = Math.floor(duration * SR);
  let prevIn = 0;
  let hpState = 0;
  let lpState = 0;
  for (let i = 0; i < n; i += 1) {
    const index = begin + i;
    if (index < 0 || index >= buf.n) continue;
    const t = i / SR;
    const nz = hashNoise(index);
    hpState = hp * (hpState + nz - prevIn);
    prevIn = nz;
    lpState += lp * (hpState - lpState);
    const env = t < attack ? t / attack : Math.exp(-(t - attack) * curve);
    addSample(buf, index, lpState * env * gain, pan);
  }
}

function kickHit(buf, at, gain = 0.62) {
  const begin = Math.floor(at * SR);
  const n = Math.floor(0.42 * SR);
  for (let i = 0; i < n; i += 1) {
    const index = begin + i;
    if (index >= buf.n) break;
    const t = i / SR;
    const freq = 46 + 140 * Math.exp(-t * 36);
    const body = Math.sin(TAU * freq * t) * Math.exp(-t * 10.5);
    const click = hashNoise(index) * Math.exp(-t * 420) * 0.5;
    addSample(buf, index, (body + click) * gain, 0);
  }
}

function clapHit(buf, at, gain = 0.3) {
  [0, 0.008, 0.017].forEach((offset, i) => {
    noiseBurst(buf, {
      at: at + offset,
      duration: 0.09,
      gain: gain * (i === 2 ? 1 : 0.65),
      hp: 0.72,
      lp: 0.55,
      curve: 34,
      pan: i === 0 ? -0.12 : i === 1 ? 0.12 : 0
    });
  });
}

function hatHit(buf, at, gain = 0.14, open = false) {
  noiseBurst(buf, {
    at,
    duration: open ? 0.18 : 0.05,
    gain,
    hp: 0.82,
    lp: 0.95,
    curve: open ? 16 : 46,
    pan: 0.22
  });
}

function rimHit(buf, at, gain = 0.16) {
  noiseBurst(buf, { at, duration: 0.05, gain, hp: 0.55, lp: 0.8, curve: 60 });
  note(buf, { start: at, duration: 0.06, freq: hz('A5'), gain: gain * 0.5, partials: [1, 2.4], attack: 0.001, release: 0.05 });
}

/** Bajo con cuerpo y saturación suave. */
function bassHit(buf, at, duration, freq, gain = 0.3) {
  const begin = Math.floor(at * SR);
  const n = Math.floor(duration * SR);
  for (let i = 0; i < n; i += 1) {
    const index = begin + i;
    if (index >= buf.n) break;
    const t = i / SR;
    const env = t < 0.006 ? t / 0.006 : Math.exp(-(t - 0.006) * 3.4) * (t > duration - 0.05 ? (duration - t) / 0.05 : 1);
    const phase = TAU * freq * t;
    const s = Math.sin(phase) + 0.32 * Math.sin(2 * phase) + 0.12 * Math.sin(3 * phase);
    addSample(buf, index, Math.tanh(s * 1.5) * env * gain, 0);
  }
}

/** Campana FM: el timbre del gancho. */
function fmBell(buf, at, duration, freq, gain = 0.16, ratio = 2, index = 2.8, pan = 0) {
  const begin = Math.floor(at * SR);
  const n = Math.floor(duration * SR);
  for (let i = 0; i < n; i += 1) {
    const idx = begin + i;
    if (idx >= buf.n) break;
    const t = i / SR;
    const env = t < 0.004 ? t / 0.004 : Math.exp(-t * (2.6 + 4 / duration));
    const mod = Math.sin(TAU * freq * ratio * t) * index * Math.exp(-t * 7);
    addSample(buf, idx, Math.sin(TAU * freq * t + mod) * env * gain, pan);
  }
}

/** Envolvente de ducking: 1 fuera del bombo, `depth` sobre el golpe. */
function duckEnvelope(times, seconds, depth = 0.42, release = 0.22) {
  const n = Math.ceil(seconds * SR);
  const env = new Float32Array(n).fill(1);
  for (const time of times) {
    const begin = Math.floor(time * SR);
    const length = Math.floor(release * SR);
    for (let i = 0; i < length; i += 1) {
      const index = begin + i;
      if (index >= n) break;
      const p = i / length;
      const value = depth + (1 - depth) * smooth(Math.min(1, p));
      if (value < env[index]) env[index] = value;
    }
  }
  return env;
}

const P1E_CHORDS = [
  { bass: 'A1', tones: ['A3', 'C4', 'E4', 'G4'] },
  { bass: 'F1', tones: ['F3', 'A3', 'C4', 'E4'] },
  { bass: 'C2', tones: ['C4', 'E4', 'G4', 'B4'] },
  { bass: 'G1', tones: ['G3', 'B3', 'D4', 'F4'] }
];

/** Motivo de marca: mi–do–la–si. Se repite en intro, pico y cierre. */
const P1E_MOTIF = ['E5', 'C5', 'A4', 'B4'];

const P1E_STYLE = {
  /** A · Pulso comercial: cuatro por compás, bajo a contratiempo. */
  A: { kick: 'four', hats: 'eighth', bass: 'offbeat', arp: 'sixteenth', clap: true, rim: false, drive: 1.25, bellIndex: 2.6 },
  /** B · Electro cálido: medio tiempo, bajo rodado, más brillo. */
  B: { kick: 'half', hats: 'sixteenth', bass: 'roll', arp: 'eighth', clap: true, rim: true, drive: 1.15, bellIndex: 3.4 },
  /** C · Orgánica: menos bombo, percusión manual, marimba. */
  C: { kick: 'boom', hats: 'shaker', bass: 'pulse', arp: 'marimba', clap: true, rim: true, drive: 1.05, bellIndex: 1.8 }
};

/**
 * Construye una propuesta musical completa.
 * Secciones: intro (2 compases), desarrollo (4), pico (4), resolución (2).
 */
function buildProposal(styleKey) {
  const style = P1E_STYLE[styleKey];
  const drums = track(P1E_SECONDS);
  const harm = track(P1E_SECONDS);
  const kicks = [];

  for (let bar = 0; bar < P1E_BARS; bar += 1) {
    const chord = P1E_CHORDS[bar % 4];
    const start = bar * P1E_BAR;
    const section = bar < 2 ? 'intro' : bar < 6 ? 'build' : bar < 10 ? 'peak' : 'resolve';

    /* Armónico ------------------------------------------------------ */
    // Pad: siempre, más presencia en el pico.
    chord.tones.forEach((tone, i) => {
      note(harm, {
        start: start + 0.01,
        duration: P1E_BAR * 0.99,
        freq: hz(tone),
        gain: (section === 'intro' ? 0.035 : section === 'peak' ? 0.058 : 0.046) - i * 0.004,
        partials: [1, 2, 3],
        attack: section === 'intro' ? 0.7 : 0.28,
        release: 0.5,
        detune: 5 + i,
        pan: i === 0 ? -0.4 : i === 1 ? 0.35 : i === 2 ? -0.12 : 0.44
      });
    });

    // Bajo.
    if (section !== 'intro') {
      const beats = style.bass === 'offbeat' ? [0.5, 1.5, 2.5, 3.5] : style.bass === 'roll' ? [0, 0.75, 1.5, 2, 2.75, 3.5] : style.bass === 'pulse' ? [0, 1, 2, 3] : [0, 1.5, 2, 3.5];
      beats.forEach((beat, i) => {
        const accent = i === 0 ? 1 : 0.78;
        bassHit(harm, start + beat * P1E_BEAT, style.bass === 'roll' ? P1E_BEAT * 0.55 : P1E_BEAT * 0.85, hz(chord.bass), 0.3 * accent);
      });
    }

    // Gancho: motivo en el primer compás de cada sección y en el cierre.
    if (bar === 0 || bar === 4 || bar === 8 || bar === 11) {
      P1E_MOTIF.forEach((tone, i) => {
        fmBell(harm, start + i * P1E_BEAT * 0.75, 1.1, hz(tone), 0.17, 2, style.bellIndex, (i - 1.5) * 0.18);
      });
    }

    // Arpegio: da movimiento continuo en desarrollo y pico.
    if (section === 'build' || section === 'peak') {
      const step = style.arp === 'sixteenth' ? P1E_BEAT / 4 : style.arp === 'eighth' ? P1E_BEAT / 2 : P1E_BEAT;
      const count = Math.round(P1E_BAR / step);
      for (let i = 0; i < count; i += 1) {
        const tone = chord.tones[(i + 1) % chord.tones.length];
        const at = start + i * step;
        const pan = Math.sin(i * 0.7) * 0.4;
        if (style.arp === 'marimba') {
          note(harm, { start: at, duration: 0.3, freq: hz(tone), gain: 0.05, partials: [1, 4, 10], attack: 0.002, release: 0.26, pan });
        } else {
          fmBell(harm, at, 0.32, hz(tone), 0.055, 2, 1.6, pan);
        }
      }
    }

    /* Batería ------------------------------------------------------- */
    if (section !== 'intro' && section !== 'resolve') {
      const kickBeats =
        style.kick === 'four' ? [0, 1, 2, 3] : style.kick === 'half' ? [0, 2] : style.kick === 'boom' ? [0, 1.75, 2.5] : [0, 1.5];
      if (bar === 6 || bar === 7) kickBeats.push(3.5);
      kickBeats.forEach((beat) => {
        kicks.push(start + beat * P1E_BEAT);
        kickHit(drums, start + beat * P1E_BEAT, 0.6);
      });

      if (style.clap) [1, 3].forEach((beat) => clapHit(drums, start + beat * P1E_BEAT, section === 'peak' ? 0.3 : 0.24));
      if (style.rim && section === 'peak') rimHit(drums, start + 2.5 * P1E_BEAT, 0.12);

      const hatStep = style.hats === 'sixteenth' ? P1E_BEAT / 4 : style.hats === 'eighth' ? P1E_BEAT / 2 : P1E_BEAT / 2;
      const hatCount = Math.round(P1E_BAR / hatStep);
      for (let i = 0; i < hatCount; i += 1) {
        const accent = i % 2 === 0 ? 1 : 0.55;
        const open = style.hats === 'shaker' ? false : i === hatCount - 1;
        hatHit(drums, start + i * hatStep, (section === 'peak' ? 0.15 : 0.1) * accent, open);
      }
    }

    if (section === 'resolve') {
      kickHit(drums, start, 0.5);
      kicks.push(start);
      if (bar === 11) {
        kickHit(drums, start + 2 * P1E_BEAT, 0.42);
        kicks.push(start + 2 * P1E_BEAT);
      }
    }
  }

  // Riser de dos compases hacia el pico (compases 5 y 6).
  noiseSweep(harm, {
    start: 4 * P1E_BAR,
    duration: 2 * P1E_BAR,
    gain: 0.1,
    fromHz: 300,
    toHz: 8200,
    panFrom: -0.3,
    panTo: 0.3,
    q: 0.9
  });

  // Sidechain sobre el bus armónico.
  const duck = duckEnvelope(kicks, P1E_SECONDS, styleKey === 'C' ? 0.55 : 0.4, 0.24);
  for (let i = 0; i < harm.n; i += 1) {
    harm.left[i] *= duck[i];
    harm.right[i] *= duck[i];
  }

  // Mezcla y saturación de bus.
  const out = track(P1E_SECONDS);
  for (let i = 0; i < out.n; i += 1) {
    out.left[i] = Math.tanh((harm.left[i] + drums.left[i]) * style.drive) * 0.86;
    out.right[i] = Math.tanh((harm.right[i] + drums.right[i]) * style.drive) * 0.86;
  }

  // Fades: 0,25 s de entrada y cola de 1,1 s al final.
  const fadeIn = Math.floor(0.25 * SR);
  const fadeOut = Math.floor(1.1 * SR);
  for (let i = 0; i < out.n; i += 1) {
    let g = 1;
    if (i < fadeIn) g = i / fadeIn;
    const tail = out.n - i;
    if (tail < fadeOut) g *= tail / fadeOut;
    out.left[i] *= g;
    out.right[i] *= g;
  }

  return out;
}

/** Comparativa de las tres propuestas: 8 s de cada una con micro-fundido. */
function buildComparison(buffers) {
  const segment = 8;
  const fade = 0.35;
  const total = buffers.length * (segment - fade) + fade;
  const out = track(total);
  buffers.forEach((buffer, index) => {
    const startAt = index * (segment - fade);
    const begin = Math.floor(startAt * SR);
    const length = Math.floor(segment * SR);
    for (let i = 0; i < length; i += 1) {
      const index2 = begin + i;
      if (index2 >= out.n) break;
      const t = i / SR;
      let g = 1;
      if (t > segment - fade) g = (segment - t) / fade;
      if (t < fade && index > 0) g = Math.min(g, t / fade);
      out.left[index2] += buffer.left[i] * g * 0.8;
      out.right[index2] += buffer.right[i] * g * 0.8;
    }
  });
  return out;
}

/* ------------------------------------------------------------------ */
/* Efectos de P1-E                                                     */
/* ------------------------------------------------------------------ */

function sfxRiser() {
  const buf = track(1.5);
  noiseSweep(buf, { start: 0, duration: 1.45, gain: 0.42, fromHz: 220, toHz: 9000, panFrom: -0.35, panTo: 0.35, q: 0.95 });
  for (let i = 0; i < Math.floor(1.45 * SR); i += 1) {
    const t = i / SR;
    const p = t / 1.45;
    const f = 180 * Math.pow(6, p);
    const e = Math.pow(p, 2) * 0.12;
    addSample(buf, i, Math.sin(TAU * f * t) * e, 0);
  }
  return buf;
}

function sfxImpactSoft() {
  const buf = track(0.9);
  for (let i = 0; i < Math.floor(0.85 * SR); i += 1) {
    const t = i / SR;
    const f = 38 + 64 * Math.exp(-t * 9);
    const e = Math.exp(-t * 5.2);
    addSample(buf, i, Math.sin(TAU * f * t) * e * 0.72, 0);
  }
  noiseBurst(buf, { at: 0, duration: 0.28, gain: 0.18, hp: 0.35, lp: 0.4, curve: 16 });
  return buf;
}

function sfxWhooshE() {
  const buf = track(0.6);
  noiseSweep(buf, { start: 0, duration: 0.42, gain: 0.4, fromHz: 420, toHz: 6400, panFrom: -0.65, panTo: 0.55 });
  noiseSweep(buf, { start: 0.24, duration: 0.32, gain: 0.24, fromHz: 5200, toHz: 600, panFrom: 0.6, panTo: -0.5 });
  return buf;
}

function sfxClick() {
  const buf = track(0.14);
  noiseBurst(buf, { at: 0, duration: 0.02, gain: 0.3, hp: 0.72, lp: 0.9, curve: 120 });
  note(buf, { start: 0, duration: 0.1, freq: hz('E6'), gain: 0.16, partials: [1, 2], attack: 0.001, release: 0.08 });
  note(buf, { start: 0, duration: 0.12, freq: hz('A4'), gain: 0.12, partials: [1, 3], attack: 0.001, release: 0.1 });
  return buf;
}

function sfxPopE() {
  const buf = track(0.22);
  for (let i = 0; i < Math.floor(0.2 * SR); i += 1) {
    const t = i / SR;
    const f = 300 * Math.exp(t * 9) + 240;
    const e = Math.exp(-t * 32);
    addSample(buf, i, Math.sin(TAU * f * t) * e * 0.42, 0);
  }
  return buf;
}

function sfxSwipeE() {
  const buf = track(0.32);
  noiseBurst(buf, { at: 0, duration: 0.3, gain: 0.34, hp: 0.55, lp: 0.75, curve: 9, pan: -0.2 });
  noiseSweep(buf, { start: 0, duration: 0.26, gain: 0.2, fromHz: 5200, toHz: 1200, panFrom: 0.45, panTo: -0.45 });
  return buf;
}

function sfxShimmer() {
  const buf = track(1.2);
  ['A5', 'C6', 'E6', 'A6'].forEach((tone, i) => {
    note(buf, {
      start: i * 0.045,
      duration: 1,
      freq: hz(tone),
      gain: 0.075 - i * 0.012,
      partials: [1, 2, 3, 5],
      attack: 0.004,
      release: 0.95,
      pan: (i - 1.5) * 0.28
    });
  });
  return buf;
}

/** Identidad sonora de Servi: el motivo del gancho, en versión corta. */
function sfxSting() {
  const buf = track(2.1);
  ['E5', 'C5', 'A4'].forEach((tone, i) => {
    note(buf, {
      start: i * 0.16,
      duration: 1.7 - i * 0.25,
      freq: hz(tone),
      gain: 0.19 - i * 0.02,
      partials: [1, 2, 3, 4.2],
      attack: 0.005,
      release: 1.5,
      pan: (i - 1) * 0.24
    });
  });
  fmBell(buf, 0.48, 1.4, hz('A4'), 0.1, 2, 1.4, 0.1);
  return buf;
}

function sfxFoleyCloth() {
  const buf = track(0.55);
  const begin = 0;
  const n = Math.floor(0.5 * SR);
  let prev = 0;
  let hp = 0;
  for (let i = 0; i < n; i += 1) {
    const t = i / SR;
    const nz = hashNoise(begin + i);
    hp = 0.45 * (hp + nz - prev);
    prev = nz;
    const wobble = 0.5 + 0.5 * Math.sin(TAU * 9 * t);
    const env = Math.sin(Math.PI * Math.min(1, t / 0.5)) * wobble;
    addSample(buf, begin + i, hp * env * 0.18, Math.sin(t * 5) * 0.4);
  }
  return buf;
}

function sfxTapGlass() {
  const buf = track(0.22);
  noiseBurst(buf, { at: 0, duration: 0.03, gain: 0.26, hp: 0.78, lp: 0.92, curve: 90 });
  note(buf, { start: 0, duration: 0.18, freq: hz('C6'), gain: 0.1, partials: [1, 2.7, 4.1], attack: 0.002, release: 0.16 });
  return buf;
}

const P1E_BUFFERS = {};

function p1eMusic(key) {
  if (!P1E_BUFFERS[key]) P1E_BUFFERS[key] = buildProposal(key);
  return P1E_BUFFERS[key];
}

const p1eFiles = {
  'music/p1e-bed-a.wav': () => p1eMusic('A'),
  'music/p1e-bed-b.wav': () => p1eMusic('B'),
  'music/p1e-bed-c.wav': () => p1eMusic('C'),
  'music/p1e-bed.wav': () => p1eMusic('A'),
  'music/p1e-comparison.wav': () => buildComparison([p1eMusic('A'), p1eMusic('B'), p1eMusic('C')]),
  'sfx/p1e-riser.wav': sfxRiser,
  'sfx/p1e-impact.wav': sfxImpactSoft,
  'sfx/p1e-whoosh.wav': sfxWhooshE,
  'sfx/p1e-click.wav': sfxClick,
  'sfx/p1e-pop.wav': sfxPopE,
  'sfx/p1e-swipe.wav': sfxSwipeE,
  'sfx/p1e-shimmer.wav': sfxShimmer,
  'sfx/p1e-sting.wav': sfxSting,
  'sfx/p1e-foley-cloth.wav': sfxFoleyCloth,
  'sfx/p1e-tap-glass.wav': sfxTapGlass
};

const files = {
  'music/p1-bed.wav': buildMusic,
  'sfx/whoosh.wav': sfxWhoosh,
  'sfx/ui-tap.wav': sfxUiTap,
  'sfx/pop.wav': sfxPop,
  'sfx/swipe.wav': sfxSwipe,
  'sfx/impact.wav': sfxImpact,
  'sfx/chime.wav': sfxChime,
  ...p1eFiles
};

if (args().check === true) {
  const missing = Object.keys(files).filter((name) => !fs.existsSync(path.join(OUT, name)));
  missing.forEach((name) => console.log(`FALTA audio/${name}`));
  if (missing.length) process.exit(1);
  console.log(`OK: ${Object.keys(files).length} pistas presentes en remotion/public/audio.`);
  process.exit(0);
}

const rows = [];
for (const [name, build] of Object.entries(files)) {
  const file = path.join(OUT, name);
  const info = writeWav(file, build());
  const seconds = +(info.bytes / (SR * 4)).toFixed(2);
  rows.push({ name, seconds, kb: Math.round(info.bytes / 1024) });
  console.log(`OK audio/${name}  ${seconds}s  ${Math.round(info.bytes / 1024)} KB`);
}

fs.writeFileSync(
  path.join(OUT, 'manifest.json'),
  `${JSON.stringify(
    {
      generatedAt: new Date().toISOString(),
      origin: 'Síntesis original escrita en scripts/build-audio.mjs. No usa samples, música ni efectos de terceros.',
      license: 'Obra del proyecto. Uso comercial propio sin regalías ni atribución externa.',
      sampleRate: SR,
      channels: 2,
      items: rows
    },
    null,
    2
  )}\n`,
  'utf8'
);

console.log(`Total: ${rows.length} archivos. Manifiesto: remotion/public/audio/manifest.json`);
