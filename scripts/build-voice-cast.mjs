/**
 * Casting vocal del elenco narrativo Servi (FASE 4.8, punto 2).
 *
 * Qué hace:
 * 1. Lee el casting (`config/voces-elenco.json`) y el guion de prueba
 *    (`config/locucion-voces-elenco.json`).
 * 2. Sintetiza cada línea con la voz del personaje y SUS parámetros: modelo,
 *    speaker y length_scale / noise_scale / noise_w / sentence_silence.
 * 3. Normaliza cada línea a -16 LUFS, 48 kHz estéreo (igual que P1).
 * 4. Escribe un manifiesto con voz, parámetros, duración y licencia de cada
 *    muestra: sin ese registro una muestra no es evidencia reproducible.
 * 5. Con --lipsync encadena Rhubarb -> tools/verify/rhubarb_to_servi.py y deja
 *    el timeline de visemas listo para `blender/scripts/lipsync_probe.py`.
 * 6. Con --ab sintetiza la misma línea con la voz alternativa del casting para
 *    comparar por escucha (el casting no se cierra por suposición).
 *
 * El audio vive en storage/ (fuera de Git): se regenera con este script.
 *
 * Uso:
 *   node scripts/build-voice-cast.mjs --check
 *   node scripts/build-voice-cast.mjs
 *   node scripts/build-voice-cast.mjs --only doris --category pregunta
 *   node scripts/build-voice-cast.mjs --lipsync
 *   node scripts/build-voice-cast.mjs --ab
 */

import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { args, readJson, writeJson, root } from './lib.mjs';

const options = args();
const RATE = 48000;
const TARGET_LUFS = -16;

const castingFile = path.join(root, 'config', 'voces-elenco.json');
const scriptFile = path.join(root, 'config', 'locucion-voces-elenco.json');
const casting = readJson(castingFile);
const script = readJson(scriptFile);

const outRoot = path.join(root, script.outputDir ?? 'storage/audio/voces');
const qaRoot = path.join(root, script.qaDir ?? 'storage/qa/elenco-voces');
const manifestFile = path.join(outRoot, 'manifest.json');

/* ------------------------------------------------------------------ */
/* Herramientas                                                        */
/* ------------------------------------------------------------------ */

function fail(message) {
  console.error(`ERROR ${message}`);
  process.exit(1);
}

function run(cmd, argv, label) {
  const result = spawnSync(cmd, argv, { encoding: 'utf8', env: { ...process.env, PYTHONUTF8: '1' } });
  if (result.error) fail(`${label}: ${result.error.message}`);
  if (result.status !== 0) {
    console.error(`ERROR ${label}\n${result.stdout ?? ''}\n${result.stderr ?? ''}`);
    process.exit(1);
  }
  return result;
}

function duration(file) {
  const out = spawnSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', file], {
    encoding: 'utf8',
  });
  const value = Number.parseFloat(out.stdout.trim());
  return Number.isFinite(value) ? value : null;
}

/** Modelo de Piper: primero storage/models/piper (sin Git), luego tools/piper. */
function modelPath(voice) {
  const candidates = [
    path.join(root, 'storage', 'models', 'piper', `${voice}.onnx`),
    path.join(root, 'tools', 'piper', 'voices', `${voice}.onnx`),
  ];
  return candidates.find((file) => fs.existsSync(file)) ?? null;
}

/** Ejecutable de Piper: el del proyecto y, si no está, el módulo de Python. */
function piperCommand() {
  const exe = path.join(root, 'tools', 'piper', 'Scripts', 'piper.exe');
  if (fs.existsSync(exe)) return { cmd: exe, base: [] };
  return { cmd: 'python', base: ['-m', 'piper'] };
}

function rhubarbCommand() {
  const dir = path.join(root, 'tools', 'rhubarb');
  if (!fs.existsSync(dir)) return null;
  for (const entry of fs.readdirSync(dir)) {
    const exe = path.join(dir, entry, 'rhubarb.exe');
    if (fs.existsSync(exe)) return exe;
  }
  return null;
}

/* ------------------------------------------------------------------ */
/* Lexicón: solo para el motor, nunca para el texto visible            */
/* ------------------------------------------------------------------ */

const lexiconFile = path.join(root, script.lexicon ?? 'config/locucion-lexicon.json');
const lexicon = fs.existsSync(lexiconFile) ? readJson(lexiconFile) : { rules: [] };

function normalizeForEngine(text) {
  let out = text;
  for (const rule of lexicon.rules ?? []) {
    out = out.replace(new RegExp(rule.pattern, 'g'), rule.replace);
  }
  return out.replace(/\s+/g, ' ').trim();
}

/* ------------------------------------------------------------------ */
/* --check: ¿está todo lo que la cadena necesita?                      */
/* ------------------------------------------------------------------ */

function check() {
  const { cmd, base } = piperCommand();
  console.log(`Piper: ${cmd} ${base.join(' ')}`.trim());
  console.log(`Lexicón: ${path.relative(root, lexiconFile)} ${fs.existsSync(lexiconFile) ? 'OK' : 'FALTA'}`);
  const rhubarb = rhubarbCommand();
  console.log(`Rhubarb: ${rhubarb ? path.relative(root, rhubarb) : 'NO ENCONTRADO'}`);
  let missing = 0;
  console.log('\npersonaje      voz                        modelo                              spk  licencia');
  for (const [character, voice] of Object.entries(casting.voices)) {
    const file = modelPath(voice.voice);
    const config = file ? `${file}.json` : null;
    const ok = Boolean(file && fs.existsSync(config));
    if (!ok) missing += 1;
    const license = voice.license?.commercial === 'si' ? 'comercial'
      : voice.license?.commercial === 'si-con-atribucion' ? 'comercial+atribución'
      : 'revisar';
    console.log(
      `${character.padEnd(14)} ${voice.voice.padEnd(26)} ${(ok ? 'presente' : 'FALTA').padEnd(35)} ${String(voice.speaker ?? '-').padEnd(4)} ${license}`
    );
    if (!ok) {
      console.log(`   descargar: https://huggingface.co/rhasspy/piper-voices/resolve/main/${voice.voice.replace('_', '/')}/`);
    }
  }
  console.log(`\n${Object.keys(casting.voices).length - missing}/${Object.keys(casting.voices).length} voces listas.`);
  if (missing) process.exit(1);
}

if (options.check === true) {
  check();
  process.exit(0);
}

/* ------------------------------------------------------------------ */
/* Selección                                                           */
/* ------------------------------------------------------------------ */

const only = options.only ? String(options.only).split(',').map((s) => s.trim()).filter(Boolean) : null;
const categoryFilter = options.category ? String(options.category).split(',').map((s) => s.trim()) : null;

const characters = (script.characters ?? Object.keys(casting.voices))
  .filter((id) => casting.voices[id])
  .filter((id) => !only || only.includes(id));

const categories = (script.categories ?? [])
  .filter((category) => !categoryFilter || categoryFilter.includes(category.id));

if (!characters.length) fail('ningún personaje seleccionado tiene voz en el casting');
if (!categories.length) fail('ninguna categoría seleccionada existe en el guion');

/* ------------------------------------------------------------------ */
/* Síntesis                                                            */
/* ------------------------------------------------------------------ */

const piper = piperCommand();
const entries = [];
const startedAt = new Date().toISOString();

function synthesize({ character, category, preset, text, params, outDir, name, voiceEntry, extra = {} }) {
  const voice = voiceEntry ?? casting.voices[character];
  const model = modelPath(voice.voice);
  if (!model) fail(`falta el modelo ${voice.voice} (correr --check)`);

  fs.mkdirSync(outDir, { recursive: true });
  const textFile = path.join(outDir, `${name}.txt`);
  const rawFile = path.join(outDir, `${name}.raw.wav`);
  const finalFile = path.join(outDir, `${name}.wav`);

  const engineText = normalizeForEngine(text);
  fs.writeFileSync(textFile, `${engineText}\n`, 'utf8');

  const argv = [
    ...piper.base,
    '-m', model,
    '-f', rawFile,
    '-i', textFile,
    '--length-scale', String(params.length_scale),
    '--noise-scale', String(params.noise_scale),
    '--noise-w-scale', String(params.noise_w),
    '--sentence-silence', String(params.sentence_silence),
    '--volume', '1',
  ];
  if (voice.speaker !== null && voice.speaker !== undefined) argv.push('-s', String(voice.speaker));

  run(piper.cmd, argv, `piper ${character}/${name}`);

  // Tratamiento opcional de tono (solo propuestas de casting, nunca el casting
  // vigente sin escucha). `rubberband` de FFmpeg no preserva formantes en este
  // build: un cambio grande suena a otra persona; por eso se limita a ±2 st.
  const pitch = Number(voice.post?.pitch_semitones ?? 0);
  const filters = [];
  if (pitch) filters.push(`rubberband=pitch=${(2 ** (pitch / 12)).toFixed(6)}:transients=crisp`);
  filters.push(`loudnorm=I=${TARGET_LUFS}:TP=-1.5:LRA=9`, `aresample=${RATE}`);

  run(
    'ffmpeg',
    ['-v', 'error', '-y', '-i', rawFile, '-af', filters.join(','), '-ac', '2', finalFile],
    `loudnorm ${character}/${name}`
  );
  fs.rmSync(rawFile, { force: true });

  const seconds = duration(finalFile);
  const entry = {
    character,
    name: voice.name,        // nombre interno del personaje (Rafa, Doris…)
    sample: name,            // nombre de la muestra (categoría o toma del diálogo)
    voice: voice.voice,
    speaker: voice.speaker ?? null,
    category,
    preset,
    text,
    engineText,
    params: { ...params },
    post: pitch ? { pitch_semitones: pitch } : null,
    file: path.relative(root, finalFile).replace(/\\/g, '/'),
    duration: seconds === null ? null : +seconds.toFixed(3),
    textFile: path.relative(root, textFile).replace(/\\/g, '/'),
    license: voice.license,
    ...extra,
  };
  entries.push(entry);
  console.log(`OK ${character}/${name}: ${seconds?.toFixed(2) ?? '?'}s  [${voice.voice}]`);
  return entry;
}

/* ------------------------------------------------------------------ */
/* --ab: comparación de voces alternativas (solo eso)                  */
/* ------------------------------------------------------------------ */

if (options.ab === true) {
  const abDir = path.join(outRoot, '_casting');
  const source = script.categories.find((category) => category.id === 'conversacion');
  for (const character of characters) {
    const voice = casting.voices[character];
    if (!voice.alternative?.voice || !source?.texts?.[character]) continue;
    synthesize({
      character,
      category: 'ab',
      preset: 'rest',
      text: source.texts[character],
      params: { ...voice.params },
      outDir: abDir,
      name: `${character}-${voice.alternative.voice}`,
      voiceEntry: {
        ...voice,
        voice: voice.alternative.voice,
        speaker: null,
        license: {
          dataset: 'voz alternativa del casting',
          datasetLicense: 'ver config/voces-elenco.json',
          commercial: 'revisar',
        },
      },
      extra: { alternativeOf: voice.voice },
    });
  }
  console.log(`\nA/B: ${path.relative(root, abDir)} (misma frase, otra voz)`);
  process.exit(0);
}

/* ------------------------------------------------------------------ */
/* --variants: barrido de naturalidad + propuestas de voz              */
/*                                                                     */
/* Piper no tiene control de emoción, pero tres perillas mueven la      */
/* prosodia: noise_scale (variación de la muestra), noise_w (duración   */
/* de los fonemas) y sentence_silence (pausa entre frases). Un valor    */
/* bajo en las dos primeras y una pausa larga es exactamente lo que     */
/* suena «robótico». Este barrido mide esa hipótesis de oído, no la     */
/* declara ganadora: la elige una persona.                             */
/* ------------------------------------------------------------------ */

const VARIANT_PROFILES = [
  { id: 'base', label: 'Base (vigente)', delta: {} },
  { id: 'prosodia', label: 'Más variación', delta: { noise_scale: 0.08, noise_w: 0.1, sentence_silence: -0.1 } },
  {
    id: 'prosodia-fuerte',
    label: 'Variación alta',
    delta: { noise_scale: 0.15, noise_w: 0.18, sentence_silence: -0.15, length_scale: -0.03 },
  },
  { id: 'pausas-cortas', label: 'Pausas cortas', delta: { noise_scale: 0.1, noise_w: 0.14, sentence_silence: -0.22 } },
];

const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));

function applyDelta(base, delta) {
  return {
    length_scale: +clamp(base.length_scale + (delta.length_scale ?? 0), 0.85, 1.25).toFixed(3),
    noise_scale: +clamp(base.noise_scale + (delta.noise_scale ?? 0), 0.3, 0.92).toFixed(3),
    noise_w: +clamp(base.noise_w + (delta.noise_w ?? 0), 0.2, 0.95).toFixed(3),
    sentence_silence: +clamp(base.sentence_silence + (delta.sentence_silence ?? 0), 0.06, 0.9).toFixed(3),
  };
}

if (options.variants === true) {
  const source = script.categories.find((category) => category.id === 'conversacion');
  if (!source) fail('el guion no tiene la categoría conversacion');
  const varDir = path.join(qaRoot, 'variantes');
  const report = { generatedAt: startedAt, source: source.id, profiles: VARIANT_PROFILES, characters: {}, proposals: [] };

  for (const character of characters) {
    const voice = casting.voices[character];
    const text = source.texts?.[character];
    if (!text) continue;
    const samples = [];
    for (const profile of VARIANT_PROFILES) {
      const params = applyDelta(voice.params, profile.delta);
      const entry = synthesize({
        character,
        category: `variante-${profile.id}`,
        preset: 'rest',
        text,
        params,
        outDir: path.join(varDir, character),
        name: profile.id,
        extra: { variantProfile: profile.id },
      });
      samples.push({
        id: profile.id,
        label: profile.label,
        params,
        file: entry.file,
        duration: entry.duration,
        f0_note: null,
      });
    }
    report.characters[character] = { name: voice.name, voice: voice.voice, samples };
  }

  /* Propuestas de voz: solo lo que la escucha dejó abierto.
   * - Rafa: el PO oyó mujer; `claude` mide 187 Hz y no sirve para un hombre.
   * - Doris: `claude` es la única voz femenina es-MX (high) del catálogo.
   * - Bruno: no queda un tercer hombre en el catálogo; se prueba `ald`
   *   desplazado +1 y +2 semitonos (FFmpeg rubberband, sin preservar
   *   formantes en este build) como voz derivada, no como voz nueva.
   */
  const propDir = path.join(qaRoot, 'propuestas');
  const proposals = [
    {
      id: 'rafa-ald',
      character: 'electricista',
      label: 'Rafa con es_MX-ald-medium (hombre, es-MX)',
      voice: 'es_MX-ald-medium',
      pitch: 0,
      delta: VARIANT_PROFILES[2].delta,
      note: 'Reemplazo directo: registro masculino medido (148 Hz) y cadena Unlicense.',
    },
    {
      id: 'doris-claude',
      character: 'doris',
      label: 'Doris con es_MX-claude-high (mujer, es-MX, high)',
      voice: 'es_MX-claude-high',
      pitch: 0,
      delta: VARIANT_PROFILES[2].delta,
      note: 'Mejora acento y calidad; libera la atribución CC BY de sharvard.',
    },
    {
      id: 'bruno-ald-1',
      character: 'bruno',
      label: 'Bruno con ald desplazado +1 semitono',
      voice: 'es_MX-ald-medium',
      pitch: 1,
      delta: VARIANT_PROFILES[2].delta,
      note: 'Voz derivada para diferenciarlo de Rafa sin descargar otro modelo.',
    },
    {
      id: 'bruno-ald-2',
      character: 'bruno',
      label: 'Bruno con ald desplazado +2 semitonos',
      voice: 'es_MX-ald-medium',
      pitch: 2,
      delta: VARIANT_PROFILES[2].delta,
      note: 'Más joven; al no preservar formantes puede sonar artificial. Se juzga de oído.',
    },
  ];

  for (const proposal of proposals) {
    const base = casting.voices[proposal.character];
    const text = source.texts?.[proposal.character];
    if (!text) continue;
    const params = applyDelta(base.params, proposal.delta);
    const entry = synthesize({
      character: proposal.character,
      category: 'propuesta',
      preset: 'rest',
      text,
      params,
      outDir: propDir,
      name: proposal.id,
      voiceEntry: {
        ...base,
        voice: proposal.voice,
        speaker: null,
        post: proposal.pitch ? { pitch_semitones: proposal.pitch } : null,
        license: { dataset: 'propuesta de casting', datasetLicense: 'ver config/voces-elenco.json', commercial: 'revisar' },
      },
      extra: { proposal: proposal.id },
    });
    report.proposals.push({
      ...proposal,
      params,
      file: entry.file,
      duration: entry.duration,
      voice: proposal.voice,
    });
  }

  writeJson(path.join(varDir, 'variantes.json'), report);
  console.log(`\nVariantes: ${path.relative(root, varDir)} (${characters.length} personajes × ${VARIANT_PROFILES.length} perfiles + ${report.proposals.length} propuestas)`);
  process.exit(0);
}

const scenes = [];
const reuseManifest = options['solo-lipsync'] === true;

if (reuseManifest) {
  if (!fs.existsSync(manifestFile)) fail(`no existe ${path.relative(root, manifestFile)}; correr la síntesis primero`);
  const previous = readJson(manifestFile);
  entries.push(...previous.entries);
  scenes.push(...previous.scenes);
  console.log(`Reutilizando ${entries.length} muestras de ${path.relative(root, manifestFile)}`);
} else {
  for (const category of categories) {
    const lineParams = category.prosody ?? {};
    for (const character of characters) {
      const voice = casting.voices[character];
      const text = category.texts?.[character];
      if (!text) continue;
      const params = {
        length_scale: lineParams.length_scale ?? voice.params.length_scale,
        noise_scale: lineParams.noise_scale ?? voice.params.noise_scale,
        noise_w: lineParams.noise_w ?? voice.params.noise_w,
        sentence_silence: lineParams.sentence_silence ?? voice.params.sentence_silence,
      };
      synthesize({
        character,
        category: category.id,
        preset: category.preset ?? 'rest',
        text,
        params,
        outDir: path.join(outRoot, character),
        name: category.id,
      });
    }
  }

  /* ---------------------------------------------------------------- */
  /* Escenas: varias voces en el tiempo                                */
  /* ---------------------------------------------------------------- */

  for (const scene of options['no-scene'] === true ? [] : script.scenes ?? []) {
    const used = scene.lines.filter((line) => characters.includes(line.character));
    if (used.length !== scene.lines.length) continue;

    const placed = [];
    let cursor = 0;
    for (const [index, line] of scene.lines.entries()) {
      const entry = synthesize({
        character: line.character,
        category: scene.id,
        preset: line.preset ?? 'rest',
        text: line.text,
        params: {
          length_scale: casting.voices[line.character].params.length_scale,
          noise_scale: casting.voices[line.character].params.noise_scale,
          noise_w: casting.voices[line.character].params.noise_w,
          sentence_silence: casting.voices[line.character].params.sentence_silence,
        },
        outDir: path.join(outRoot, line.character),
        name: `${scene.id}-${String(index + 1).padStart(2, '0')}`,
        extra: { scene: scene.id, at: +cursor.toFixed(3) },
      });
      placed.push({ ...entry, at: +cursor.toFixed(3), end: +(cursor + (entry.duration ?? 0)).toFixed(3) });
      cursor += (entry.duration ?? 0) + (line.pause ?? 0.35);
    }

    const sceneFile = path.join(qaRoot, `${scene.id}.wav`);
    fs.mkdirSync(path.dirname(sceneFile), { recursive: true });
    const inputs = [];
    const filters = [];
    placed.forEach((line, index) => {
      inputs.push('-i', path.join(root, line.file));
      const ms = Math.round(line.at * 1000);
      filters.push(`[${index}:a]adelay=${ms}|${ms},apad=whole_dur=${cursor.toFixed(2)}[s${index}]`);
    });
    filters.push(`${placed.map((_, i) => `[s${i}]`).join('')}amix=inputs=${placed.length}:normalize=0,loudnorm=I=${TARGET_LUFS}:TP=-1.5:LRA=11[out]`);
    run('ffmpeg', ['-v', 'error', '-y', ...inputs, '-filter_complex', filters.join(';'), '-map', '[out]', sceneFile], `escena ${scene.id}`);

    const total = duration(sceneFile);
    scenes.push({
      id: scene.id,
      label: scene.label,
      file: path.relative(root, sceneFile).replace(/\\/g, '/'),
      duration: total === null ? null : +total.toFixed(3),
      lines: placed.map((line) => ({
        character: line.character,
        voice: line.voice,
        at: line.at,
        end: line.end,
        text: line.text,
      })),
    });
    console.log(`OK escena ${scene.id}: ${total?.toFixed(2) ?? '?'}s, ${placed.length} líneas`);
  }
}

/* ------------------------------------------------------------------ */
/* --lipsync: Rhubarb -> visemas Servi                                 */
/* ------------------------------------------------------------------ */

if (options.lipsync === true) {
  const rhubarb = rhubarbCommand();
  if (!rhubarb) fail('no se encontró Rhubarb en tools/rhubarb');
  const converter = path.join(root, 'tools', 'verify', 'rhubarb_to_servi.py');
  const fps = script.fps ?? 30;
  let ok = 0;
  let failed = 0;

  for (const entry of entries) {
    const base = path.join(qaRoot, entry.character, 'labios');
    fs.mkdirSync(base, { recursive: true });
    const rhubarbOut = path.join(base, `${entry.sample}.rhubarb.json`);
    const visemesOut = path.join(base, `${entry.sample}.visemes.json`);
    const wav = path.join(root, entry.file);

    const r1 = spawnSync(rhubarb, ['-f', 'json', '-o', rhubarbOut, '-r', 'phonetic', wav], { encoding: 'utf8' });
    if (r1.status !== 0) {
      console.log(`FALLO rhubarb ${entry.character}/${entry.sample}`);
      failed += 1;
      continue;
    }
    const r2 = spawnSync(
      'python',
      [converter, '--in', rhubarbOut, '--out', visemesOut, '--fps', String(fps), '--preset', entry.preset ?? 'rest'],
      { encoding: 'utf8', env: { ...process.env, PYTHONUTF8: '1' } }
    );
    if (r2.status !== 0) {
      console.log(`FALLO visemas ${entry.character}/${entry.sample}\n${r2.stdout ?? ''}${r2.stderr ?? ''}`);
      failed += 1;
      continue;
    }
    const meta = readJson(visemesOut).meta ?? {};
    entry.visemes = {
      cues: meta.visemas_originales ?? null,
      states: meta.estados_fusionados ?? null,
      duration: meta.duracion_s ?? null,
      file: path.relative(root, visemesOut).replace(/\\/g, '/'),
    };
    ok += 1;
    console.log(`LIPSYNC ${entry.character}/${entry.sample}: ${meta.visemas_originales} visemas -> ${meta.estados_fusionados} estados (${meta.duracion_s}s, preset ${entry.preset})`);
  }
  console.log(`\nLipsync: ${ok} timelines, ${failed} fallos.`);
  if (failed) process.exit(1);
}

/* ------------------------------------------------------------------ */
/* Manifiesto                                                          */
/* ------------------------------------------------------------------ */

if (!reuseManifest) {
  const manifest = {
    generatedAt: startedAt,
    casting: path.relative(root, castingFile).replace(/\\/g, '/'),
    script: path.relative(root, scriptFile).replace(/\\/g, '/'),
    engine: casting.engine,
    lexicon: script.lexicon ?? null,
    normalization: `Cada muestra a ${TARGET_LUFS} LUFS / TP -1.5 dB, ${RATE / 1000} kHz estéreo.`,
    entries,
    scenes,
    note: 'Las muestras son material de evaluación de voces. No son piezas publicables ni testimonios.',
  };
  writeJson(manifestFile, manifest);
  console.log(`\nManifiesto: ${path.relative(root, manifestFile)} (${entries.length} muestras, ${scenes.length} escenas)`);
}
