/**
 * Locución de las campañas P1 con Piper (TTS neuronal local, sin servicios).
 *
 * Qué hace:
 * 1. Normaliza el texto con el lexicón de pronunciación (solo para el motor;
 *    la ortografía visible no se toca).
 * 2. Sintetiza cada línea con la voz es_MX-claude-high.
 * 3. Normaliza cada línea a -16 LUFS (FFmpeg loudnorm) y la deja en 48 kHz.
 * 4. Publica las pistas con un timeline.json que Remotion usa para colocar la
 *    voz y bajar la música.
 * 5. Con --mix genera además una mezcla de referencia con ducking por
 *    sidechain y normalización final a -14 LUFS.
 *
 * Licencias:
 * - Piper 1.8.0: motor GPL-3.0, ejecutado localmente; el audio producido no
 *   incorpora código del motor.
 * - Voz es_MX-claude-high: dataset con licencia Apache-2.0 (ver MODEL_CARD en
 *   rhasspy/piper-voices). Uso comercial permitido; se registra en el catálogo.
 *
 * Uso:
 *   node scripts/build-voice.mjs                       (P1-D, por defecto)
 *   node scripts/build-voice.mjs --config config/locucion-p1e.json
 *   node scripts/build-voice.mjs --config config/locucion-p1e.json --mix
 *   node scripts/build-voice.mjs --config config/locucion-p1e.json --check
 */

import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { args, root } from './lib.mjs';

const options = args();
const configRelative = options.config ? String(options.config) : 'config/locucion-p1.json';
const configFile = path.join(root, configRelative);
if (!fs.existsSync(configFile)) {
  console.error(`No existe el guion de locución: ${configRelative}`);
  process.exit(1);
}

const script = JSON.parse(fs.readFileSync(configFile, 'utf8'));

const PREFIX = script.prefix ?? 'p1';
const outDir = path.join(root, script.outputDir ?? 'remotion/public/audio/voice');
const workDir = path.join(root, script.workDir ?? `storage/assets/audio/vo/${PREFIX}`);
const timelineFile = path.join(outDir, script.timelineFile ?? 'timeline.json');
const tsFile = path.join(root, script.timelineTs ?? 'remotion/src/p1/voiceTimeline.ts');
const musicFile = path.join(root, script.music ?? 'remotion/public/audio/music/p1-bed.wav');

const VOICE = script.voice ?? 'es_MX-claude-high';
/** Los modelos de Piper pesan ~60 MB: se guardan en storage, fuera de Git. */
const modelFile = path.join(root, 'storage', 'models', 'piper', `${VOICE}.onnx`);
const VOICE_MODEL = fs.existsSync(modelFile) ? modelFile : VOICE;

/* ------------------------------------------------------------------ */
/* Lexicón de pronunciación                                            */
/* ------------------------------------------------------------------ */

const lexiconFile = script.lexicon ? path.join(root, script.lexicon) : null;
const lexicon = lexiconFile && fs.existsSync(lexiconFile) ? JSON.parse(fs.readFileSync(lexiconFile, 'utf8')) : { rules: [] };

/** Aplica las reglas al texto que recibe el motor. Nunca al texto visible. */
function normalizeForEngine(text) {
  let out = text;
  for (const rule of lexicon.rules ?? []) {
    out = out.replace(new RegExp(rule.pattern, 'g'), rule.replace);
  }
  return out.replace(/\s+/g, ' ').trim();
}

function run(cmd, argv, label) {
  const result = spawnSync(cmd, argv, { encoding: 'utf8' });
  if (result.status !== 0) {
    console.error(`ERROR ${label}\n${result.stderr ?? ''}`);
    process.exit(1);
  }
  return result;
}

function duration(file) {
  const out = spawnSync(
    'ffprobe',
    ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', file],
    { encoding: 'utf8' }
  );
  return Number.parseFloat(out.stdout.trim());
}

if (options.check === true) {
  if (!fs.existsSync(timelineFile)) {
    console.log(`BLOCKER: falta ${path.relative(root, timelineFile)}. Ejecuta build-voice.`);
    process.exit(1);
  }
  const timeline = JSON.parse(fs.readFileSync(timelineFile, 'utf8'));
  const missing = timeline.lines.filter((line) => !fs.existsSync(path.join(root, 'remotion', 'public', line.file)));
  missing.forEach((line) => console.log(`FALTA ${line.file}`));
  if (missing.length) process.exit(1);
  console.log(`OK: ${timeline.lines.length} líneas de locución presentes (${timeline.voice}, ${timeline.composition ?? 'P1'}).`);
  process.exit(0);
}

fs.mkdirSync(workDir, { recursive: true });
fs.mkdirSync(outDir, { recursive: true });
fs.mkdirSync(path.dirname(tsFile), { recursive: true });

const lines = [];

for (const line of script.lines) {
  const raw = path.join(workDir, `${line.id}.wav`);
  const finalFile = path.join(outDir, `${PREFIX}-${line.id}.wav`);
  const ttsText = normalizeForEngine(line.text);

  // 1. Síntesis. El texto va en un archivo UTF-8: por stdin, Windows puede
  // reinterpretar los acentos y la voz termina deletreando sílabas.
  const textFile = path.join(workDir, `${line.id}.txt`);
  fs.writeFileSync(textFile, `${ttsText}\n`, 'utf8');
  const piper = spawnSync(
    'python',
    [
      '-m',
      'piper',
      '-m',
      VOICE_MODEL,
      '-f',
      raw,
      '-i',
      textFile,
      '--length-scale',
      String(line.lengthScale ?? 0.95),
      '--sentence-silence',
      String(line.sentenceSilence ?? 0.1),
      '--volume',
      String(line.volume ?? 1)
    ],
    { encoding: 'utf8', env: { ...process.env, PYTHONUTF8: '1' } }
  );
  if (piper.status !== 0) {
    console.error(`ERROR piper ${line.id}\n${piper.stderr ?? ''}`);
    process.exit(1);
  }

  // 2. Normalización de la línea + 48 kHz estéreo.
  run(
    'ffmpeg',
    ['-v', 'error', '-y', '-i', raw, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=9,aresample=48000', '-ac', '2', finalFile],
    `loudnorm ${line.id}`
  );

  const seconds = duration(finalFile);
  lines.push({
    id: line.id,
    text: line.text,
    ttsText,
    intent: line.intent,
    at: line.at,
    end: +(line.at + seconds).toFixed(2),
    duration: +seconds.toFixed(2),
    file: `audio/voice/${PREFIX}-${line.id}.wav`
  });
  console.log(`OK ${line.id}: "${ttsText}" ${seconds.toFixed(2)}s -> ${line.at}s`);
}

// 3. Comprobación de solapamientos: dos locuciones no deben pisarse.
const sorted = [...lines].sort((a, b) => a.at - b.at);
for (let i = 1; i < sorted.length; i += 1) {
  const prev = sorted[i - 1];
  const cur = sorted[i];
  if (cur.at < prev.end - 0.05) {
    console.log(`AVISO: "${cur.id}" entra a ${cur.at}s y "${prev.id}" termina a ${prev.end}s.`);
  }
}

const totalEnd = Math.max(...lines.map((line) => line.end));
const timeline = {
  generatedAt: new Date().toISOString(),
  composition: script.composition ?? 'Servi-P1-D-Talento',
  voice: VOICE,
  engine: 'piper 1.8.0 (local)',
  language: 'es-MX',
  lexicon: script.lexicon ?? null,
  normalization: 'Cada línea a -16 LUFS / TP -1.5 dB, 48 kHz estéreo.',
  totalEnd: +totalEnd.toFixed(2),
  lines
};

fs.writeFileSync(timelineFile, `${JSON.stringify(timeline, null, 2)}\n`, 'utf8');
console.log(`Timeline: ${path.relative(root, timelineFile)} (última línea termina a ${totalEnd.toFixed(2)}s)`);

// 3b. Espejo tipado para la composición (evita imports JSON en el bundler).
const tsLines = lines
  .map(
    (line) =>
      `  {\n    id: '${line.id}',\n    text: ${JSON.stringify(line.text)},\n    at: ${line.at},\n    end: ${line.end},\n    duration: ${line.duration},\n    file: '${line.file}'\n  }`
  )
  .join(',\n');

fs.writeFileSync(
  tsFile,
  `/**
 * Generado por scripts/build-voice.mjs desde ${configRelative}. No editar a mano.
 * Voz: ${VOICE} (Piper local, es-MX). Cada línea normalizada a -16 LUFS.
 */

export type VoiceLine = {
  id: string;
  text: string;
  /** Segundo de entrada dentro de la composición. */
  at: number;
  /** Segundo en que termina la locución. */
  end: number;
  duration: number;
  /** Ruta dentro de remotion/public. */
  file: string;
};

export const VOICE_NAME = '${VOICE}';
export const VOICE_LINES: VoiceLine[] = [
${tsLines}
];
`,
  'utf8'
);
console.log(`Espejo tipado: ${path.relative(root, tsFile)}`);

// 4. Mezcla de referencia opcional con ducking y normalización final.
if (options.mix === true) {
  if (!fs.existsSync(musicFile)) {
    console.log(`AVISO: no existe ${path.relative(root, musicFile)}; se omite la mezcla.`);
    process.exit(0);
  }
  const total = Number(script.mixSeconds ?? 28);
  const filters = [];
  const inputs = ['-i', musicFile];
  lines.forEach((line, index) => {
    inputs.push('-i', path.join(outDir, `${PREFIX}-${line.id}.wav`));
    filters.push(
      `[${index + 1}:a]adelay=${Math.round(line.at * 1000)}|${Math.round(line.at * 1000)},apad=whole_dur=${total}[v${index}]`
    );
  });
  const voiceMix = lines.map((_, index) => `[v${index}]`).join('');
  filters.push(`${voiceMix}amix=inputs=${lines.length}:normalize=0[vo]`);
  filters.push('[vo]asplit[voA][voB]');
  filters.push('[0:a]volume=0.55[music]');
  filters.push('[music][voA]sidechaincompress=threshold=0.05:ratio=8:attack=6:release=320[duck]');
  filters.push('[duck][voB]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[out]');

  const mixDir = path.join(root, 'storage', 'exports', '2026', '12', '2026-07-19_captacion-general-proveedores-junin');
  fs.mkdirSync(mixDir, { recursive: true });
  const mixFile = path.join(mixDir, `${script.composition ?? 'P1'}-mezcla-referencia.wav`);

  run(
    'ffmpeg',
    ['-v', 'error', '-y', ...inputs, '-filter_complex', filters.join(';'), '-map', '[out]', '-t', String(total), mixFile],
    'mezcla'
  );
  console.log(`Mezcla de referencia: ${path.relative(root, mixFile)}`);
}
