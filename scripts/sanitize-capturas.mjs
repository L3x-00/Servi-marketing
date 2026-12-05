/**
 * Saneamiento de capturas de la app para uso publicitario.
 *
 * Reglas:
 * - No se toca ningún original: solo se leen y se escribe una copia en
 *   `storage/assets/capturas-app/saneadas/`.
 * - Se recorta y/o se difumina solo lo estrictamente necesario:
 *   nombres de usuario, teléfonos, descripciones personales y secciones que la
 *   campaña no puede publicitar.
 * - Si un original no existe, el script falla sin escribir nada.
 *
 * Uso:
 *   node scripts/sanitize-capturas.mjs
 *   node scripts/sanitize-capturas.mjs --check
 */

import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { args, root } from './lib.mjs';

const ORIGINALS = 'storage/assets/capturas-app';
const OUT_DIR = path.join(root, ORIGINALS, 'saneadas');

/**
 * Cada trabajo declara:
 * - crop: ventana sobre el original (x, y, width, height).
 * - blurs: zonas a difuminar dentro de la ventana recortada.
 */
const JOBS = [
  {
    id: 'cliente_inicio_top',
    src: 'cliente/01_inicio_explora.jpg',
    // Dos ventanas apiladas: se descarta la franja del saludo personal y se
    // corta antes de la grilla de proveedores, que no se puede mostrar.
    segments: [
      { x: 0, y: 0, width: 623, height: 100 },
      { x: 0, y: 205, width: 623, height: 155 }
    ],
    blurs: [],
    note: 'Cabecera del inicio de cliente: buscador y filtros. Se descarta el saludo personal y se corta antes de la grilla de proveedores.'
  },
  {
    id: 'cliente_categorias',
    src: 'cliente/02_lista_oficios.jpg',
    crop: { x: 0, y: 300, width: 623, height: 65 },
    blurs: [],
    note: 'Filtros de oficios y servicios profesionales. No incluye tarjetas de proveedores.'
  },
  {
    id: 'proveedor_panel',
    src: 'proveedor/01_panel_principal.png',
    crop: { x: 0, y: 0, width: 875, height: 1798 },
    blurs: [
      { x: 16, y: 238, width: 548, height: 182, strength: 30 },
      { x: 165, y: 1543, width: 270, height: 42, strength: 34 }
    ],
    note: 'Panel del proveedor. Se difumina el nombre de la cuenta y la línea “Consultar precio” (cotizaciones no publicitables). Las métricas son de demostración.'
  },
  {
    id: 'proveedor_estadisticas',
    src: 'proveedor/02_estadisticas.png',
    crop: { x: 0, y: 0, width: 875, height: 1798 },
    blurs: [],
    note: 'Estadísticas. Sin datos personales. Las métricas son de demostración.'
  },
  {
    id: 'proveedor_perfil',
    src: 'proveedor/03_perfil_profesional.jpg',
    crop: { x: 0, y: 0, width: 623, height: 1280 },
    blurs: [
      { x: 88, y: 283, width: 210, height: 48, strength: 16 },
      { x: 88, y: 396, width: 230, height: 76, strength: 16 },
      { x: 88, y: 586, width: 500, height: 82, strength: 12 }
    ],
    note: 'Perfil profesional editable. Se difuminan nombre, teléfono y descripción personal.'
  },
  {
    id: 'proveedor_plan',
    src: 'proveedor/04_publicacion_servicios.jpg',
    crop: { x: 0, y: 0, width: 623, height: 300 },
    blurs: [],
    note: 'Cabecera de "Mis Servicios": plan activo y cupo de servicios.'
  },
  {
    id: 'proveedor_servicios',
    src: 'proveedor/04_publicacion_servicios.jpg',
    crop: { x: 0, y: 400, width: 623, height: 880 },
    blurs: [],
    note: 'Lista de servicios publicados, recortada para excluir "Cotizaciones", que la campaña no puede promocionar.'
  },
  {
    id: 'registro_login',
    src: 'registro/01_inicio_sesion.jpg',
    crop: { x: 0, y: 0, width: 623, height: 1280 },
    blurs: [],
    note: 'Inicio de sesión, sin datos personales.'
  },
  {
    id: 'registro_cuenta',
    src: 'registro/02_registro_usuario.jpg',
    crop: { x: 0, y: 0, width: 623, height: 1280 },
    blurs: [],
    note: 'Creación de cuenta, formulario vacío.'
  },
  {
    id: 'registro_proveedor',
    src: 'registro/03_registro_proveedor.jpg',
    crop: { x: 0, y: 0, width: 623, height: 1280 },
    blurs: [],
    note: 'Formulario de perfil profesional, vacío.'
  }
];

const checkOnly = args().check === true;

function sha256(file) {
  return crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
}

function buildGraph(job) {
  const parts = [];
  let baseLabel;

  if (job.segments) {
    job.segments.forEach((segment, index) => {
      parts.push(`[0:v]crop=${segment.width}:${segment.height}:${segment.x}:${segment.y}[s${index}]`);
    });
    const inputs = job.segments.map((_, index) => `[s${index}]`).join('');
    parts.push(`${inputs}vstack=inputs=${job.segments.length}[base]`);
    baseLabel = 'base';
  } else {
    const crop = `crop=${job.crop.width}:${job.crop.height}:${job.crop.x}:${job.crop.y}`;
    parts.push(`[0:v]${crop}[base]`);
    baseLabel = 'base';
  }

  let current = baseLabel;
  job.blurs.forEach((blur, index) => {
    const out = `o${index}`;
    parts.push(`[${current}]split[${out}a][${out}b]`);
    parts.push(`[${out}b]crop=${blur.width}:${blur.height}:${blur.x}:${blur.y},gblur=sigma=${blur.strength}[${out}c]`);
    parts.push(`[${out}a][${out}c]overlay=${blur.x}:${blur.y}[${out}]`);
    current = out;
  });
  parts.push(`[${current}]format=rgb24[out]`);
  return parts.join(';');
}

const missing = JOBS.filter((job) => !fs.existsSync(path.join(root, ORIGINALS, job.src)));
if (missing.length) {
  for (const job of missing) console.log(`BLOCKER: falta el original ${job.src}`);
  console.log(`No se generó nada. Faltan ${missing.length} de ${JOBS.length}.`);
  process.exit(1);
}

fs.mkdirSync(OUT_DIR, { recursive: true });

const rows = [];
for (const job of JOBS) {
  const sourceFile = path.join(root, ORIGINALS, job.id === job.id ? job.src : job.src);
  const destFile = path.join(OUT_DIR, `${job.id}.png`);
  const sourceHash = sha256(sourceFile);

  if (checkOnly) {
    const exists = fs.existsSync(destFile);
    rows.push({ ...job, dest: destFile, sourceHash, ok: exists });
    console.log(`${exists ? 'OK' : 'FALTA'} ${job.id}.png`);
    continue;
  }

  const result = spawnSync(
    'ffmpeg',
    [
      '-v', 'error',
      '-y',
      '-i', sourceFile,
      '-filter_complex', buildGraph(job),
      '-map', '[out]',
      '-frames:v', '1',
      destFile
    ],
    { encoding: 'utf8' }
  );

  if (result.status !== 0) {
    console.error(`ERROR ${job.id}: ${result.stderr}`);
    process.exit(1);
  }

  rows.push({ ...job, dest: destFile, sourceHash, ok: true });
  console.log(`OK ${job.id}.png <- ${job.src}`);
}

if (checkOnly) {
  const missingOutput = rows.filter((row) => !row.ok);
  if (missingOutput.length) {
    console.log(`Faltan ${missingOutput.length} capturas saneadas. Ejecuta sin --check.`);
    process.exit(1);
  }
  console.log('Todas las capturas saneadas existen.');
  process.exit(0);
}

const manifest = {
  generatedAt: new Date().toISOString(),
  note: 'Copias saneadas para publicidad. Los originales no se modifican. Las capturas de panel y estadísticas contienen métricas de demostración.',
  items: rows.map((row) => ({
    id: row.id,
    source: `${ORIGINALS}/${row.src}`,
    sourceSha256: row.sourceHash,
    output: path.relative(root, row.dest).replaceAll('\\', '/'),
    crop: row.crop,
    blurredRegions: row.blurs.length,
    note: row.note
  }))
};

fs.writeFileSync(
  path.join(OUT_DIR, 'manifest.json'),
  `${JSON.stringify(manifest, null, 2)}\n`,
  'utf8'
);

console.log(`Total: ${rows.length} capturas saneadas.`);
console.log(`Manifiesto: ${path.relative(root, path.join(OUT_DIR, 'manifest.json'))}`);
