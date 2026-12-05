/**
 * Renderizado local del sistema audiovisual de Servi.
 *
 * Ejecuta Remotion desde remotion/, valida el MP4 resultante con FFprobe y
 * registra la exportación en reports/RENDER_LOG.md.
 *
 * Uso:
 *   node scripts/render-video.mjs --list
 *   node scripts/render-video.mjs --id Servi-Prueba-Vertical
 *   node scripts/render-video.mjs --all
 *   node scripts/render-video.mjs --id Servi-Reel-9x16 --campaign 2026-07-19_captacion-general-proveedores-junin
 *   node scripts/render-video.mjs --id Servi-P1-D-Talento --normalize
 *
 * `--normalize` ajusta el audio del MP4 a -14 LUFS con FFmpeg (loudnorm de dos
 * pasadas) sin recomprimir el video. Sin ese flag el MP4 sale con la mezcla tal
 * como la produce Remotion.
 *
 * Nunca genera contenido: solo codifica composiciones ya definidas en código.
 */

import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { args, root } from './lib.mjs';

const remotionDir = path.join(root, 'remotion');
const cliEntry = path.join(remotionDir, 'node_modules', '@remotion', 'cli', 'remotion-cli.js');
const reportsDir = path.join(root, 'reports');
const logFile = path.join(reportsDir, 'RENDER_LOG.md');

const options = args();

function run(command, params, cwd) {
  const result = spawnSync(command, params, {
    cwd,
    shell: false,
    stdio: 'inherit',
    env: process.env
  });
  if (result.error) throw result.error;
  if (result.status !== 0) {
    throw new Error(`Falló: ${command} ${params.join(' ')}`);
  }
}

function capture(command, params, cwd) {
  const result = spawnSync(command, params, { cwd, shell: false, encoding: 'utf8' });
  return { status: result.status, stdout: result.stdout ?? '', stderr: result.stderr ?? '' };
}

function listCompositions() {
  const out = capture(process.execPath, [cliEntry, 'compositions'], remotionDir);
  process.stdout.write(out.stdout);
  if (out.status !== 0) throw new Error(out.stderr || 'No se pudieron listar las composiciones.');
}

function probe(file) {
  const out = capture('ffprobe', [
    '-v',
    'error',
    '-print_format',
    'json',
    '-show_streams',
    '-show_format',
    file
  ]);
  if (out.status !== 0) throw new Error(`FFprobe falló: ${out.stderr}`);
  const data = JSON.parse(out.stdout);
  const video = data.streams.find((stream) => stream.codec_type === 'video') ?? {};
  const audio = data.streams.find((stream) => stream.codec_type === 'audio');
  return {
    width: video.width,
    height: video.height,
    codec: video.codec_name,
    fps: video.r_frame_rate,
    duration: Number(data.format.duration),
    bytes: Number(data.format.size),
    audio: audio ? audio.codec_name : null
  };
}

function fileHash(file) {
  return crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
}

function humanBytes(bytes) {
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function monthPath(date = new Date()) {
  const year = String(date.getFullYear());
  const month = String(date.getMonth() + 1).padStart(2, '0');
  return path.join('storage', 'exports', year, month);
}

function appendLog(rows) {
  fs.mkdirSync(reportsDir, { recursive: true });
  if (!fs.existsSync(logFile)) {
    const header = [
      '# Registro de renderizados',
      '',
      'Cada fila corresponde a una exportación local con Remotion + FFmpeg.',
      'Estos renders no consumen créditos ni servicios externos.',
      '',
      '| Fecha | Composición | Formato | Duración | Tamaño | Códec | SHA-256 | Archivo |',
      '|---|---|---|---|---|---|---|---|'
    ].join('\n');
    fs.writeFileSync(logFile, `${header}\n`, 'utf8');
  }
  const lines = rows.map(
    (row) =>
      `| ${new Date().toISOString()} | ${row.id} | ${row.width}x${row.height} | ${row.duration.toFixed(2)} s | ${humanBytes(
        row.bytes
      )} | ${row.codec} | ${row.sha256.slice(0, 12)}… | \`${row.relative}\` |`
  );
  fs.appendFileSync(logFile, `${lines.join('\n')}\n`, 'utf8');
}

/**
 * Normaliza la pista de audio del MP4 a -14 LUFS (referencia de redes) sin
 * recomprimir el video. Se usa `--normalize` y no altera la composición.
 */
function normalizeAudio(file) {
  const measured = capture('ffmpeg', [
    '-hide_banner',
    '-nostats',
    '-i',
    file,
    '-af',
    'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json',
    '-f',
    'null',
    '-'
  ]);
  if (measured.status !== 0) throw new Error(`No se pudo medir el audio: ${measured.stderr}`);
  const start = measured.stderr.lastIndexOf('{');
  const end = measured.stderr.indexOf('}', start);
  if (start < 0 || end < 0) throw new Error('FFmpeg no devolvió la medición de loudnorm.');
  const data = JSON.parse(measured.stderr.slice(start, end + 1));
  const filter = [
    'loudnorm=I=-14:TP=-1.5:LRA=11',
    `measured_I=${data.input_i}`,
    `measured_TP=${data.input_tp}`,
    `measured_LRA=${data.input_lra}`,
    `measured_thresh=${data.input_thresh}`,
    `offset=${data.target_offset}`,
    'linear=true',
    'print_format=summary'
  ].join(':');
  const target = `${file}.norm.mp4`;
  run('ffmpeg', ['-y', '-v', 'error', '-i', file, '-af', filter, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', target], root);
  fs.renameSync(target, file);
  console.log(`  audio normalizado a -14 LUFS (entrada: ${data.input_i} LUFS)`);
}

function renderOne(id, outputFile, propsFile) {  const params = [
    'render',
    id,
    outputFile,
    '--license-key=free-license',
    '--is-production=false',
    '--log=error'
  ];
  if (propsFile) params.push(`--props=${propsFile}`);
  run(process.execPath, [cliEntry, ...params], remotionDir);
}

const allTargets = ['Servi-Prueba-Vertical', 'Servi-Prueba-Cuadrada', 'Servi-Prueba-Horizontal'];

let ids;
if (options.list === true) {
  listCompositions();
  process.exit(0);
} else if (options.all === true) {
  ids = allTargets;
} else if (options.id) {
  ids = [String(options.id)];
} else {
  console.log('Uso: --list | --id <composicion> | --all [--campaign <id>] [--props <archivo.json>] [--normalize]');
  process.exit(1);
}

if (!fs.existsSync(path.join(remotionDir, 'node_modules'))) {
  throw new Error('Falta remotion/node_modules. Ejecuta: npm --prefix remotion install');
}

const campaign = options.campaign ? String(options.campaign) : 'pruebas-tecnicas';
const outputDir = path.join(root, monthPath(), campaign);
fs.mkdirSync(outputDir, { recursive: true });

const propsFile = options.props ? path.resolve(root, String(options.props)) : null;
if (propsFile && !fs.existsSync(propsFile)) throw new Error(`No existe el archivo de props: ${propsFile}`);

const rows = [];

for (const id of ids) {
  const outputFile = path.join(outputDir, `${id}.mp4`);
  console.log(`\nRender: ${id}`);
  renderOne(id, outputFile, propsFile);

  if (!fs.existsSync(outputFile)) throw new Error(`El render no produjo el archivo: ${outputFile}`);
  if (options.normalize === true) normalizeAudio(outputFile);
  const info = probe(outputFile);
  const row = {
    id,
    ...info,
    sha256: fileHash(outputFile),
    relative: path.relative(root, outputFile)
  };
  rows.push(row);

  console.log(
    `OK ${id}: ${info.width}x${info.height} ${info.codec} ${info.duration.toFixed(
      2
    )} s ${humanBytes(info.bytes)}${info.audio ? ` audio:${info.audio}` : ' sin audio'}`
  );
}

appendLog(rows);
console.log(`\nExportado en: ${path.relative(root, outputDir)}`);
console.log('Registro: reports/RENDER_LOG.md');
