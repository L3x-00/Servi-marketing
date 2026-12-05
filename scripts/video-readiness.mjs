/**
 * Auditoría del entorno audiovisual local (Remotion + FFmpeg).
 *
 * No renderiza, no descarga navegadores y no consume créditos: solo verifica
 * versiones, dependencias, assets sincronizados y skills disponibles.
 *
 * Uso: node scripts/video-readiness.mjs [--strict]
 */

import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { args, root, writeJson } from './lib.mjs';

const remotionDir = path.join(root, 'remotion');
const messages = [];
const add = (level, text) => messages.push({ level, text });

function capture(command, params, cwd) {
  const result = spawnSync(command, params, { cwd, shell: false, encoding: 'utf8' });
  return { status: result.status, stdout: (result.stdout ?? '').trim(), stderr: (result.stderr ?? '').trim() };
}

function sha256(file) {
  return crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
}

// 1. Node
const nodeVersion = process.versions.node;
const major = Number(nodeVersion.split('.')[0]);
if (major >= 24 || major === 22 || major === 20) add('PASS', `Node ${nodeVersion} cumple el rango de Remotion.`);
else add('BLOCKER', `Node ${nodeVersion} no cumple el rango requerido (^20.19 || ^22.13 || >=24).`);

// 2. Dependencias de Remotion
const remotionPackage = JSON.parse(fs.readFileSync(path.join(remotionDir, 'package.json'), 'utf8'));
const installedFile = path.join(remotionDir, 'node_modules', 'remotion', 'package.json');
if (!fs.existsSync(installedFile)) {
  add('BLOCKER', 'Falta remotion/node_modules. Ejecuta: npm --prefix remotion install');
} else {
  const installed = JSON.parse(fs.readFileSync(installedFile, 'utf8')).version;
  const declared = remotionPackage.dependencies.remotion;
  if (installed === declared) add('PASS', `Remotion instalado ${installed} coincide con package.json.`);
  else add('WARNING', `Remotion instalado ${installed} no coincide con package.json (${declared}).`);
}

// 3. Override de seguridad de ws
const wsFile = path.join(remotionDir, 'node_modules', 'ws', 'package.json');
const overrides = remotionPackage.overrides ?? {};
if (fs.existsSync(wsFile)) {
  const wsVersion = JSON.parse(fs.readFileSync(wsFile, 'utf8')).version;
  const [wmajor, wminor] = wsVersion.split('.').map(Number);
  const safe = wmajor > 8 || (wmajor === 8 && wminor >= 23);
  if (safe) add('PASS', `ws ${wsVersion} incluye la corrección de GHSA-37g9-w4hg-h9qr.`);
  else add('BLOCKER', `ws ${wsVersion} sigue afectado por GHSA-37g9-w4hg-h9qr (requiere >= 8.23.0).`);
  if (overrides.ws) add('PASS', `Override declarado en remotion/package.json: ws ${overrides.ws}.`);
  else add('WARNING', 'No hay override de ws en remotion/package.json; una reinstalación puede reintroducir la vulnerabilidad.');
} else {
  add('WARNING', 'No se encontró ws instalado; no se pudo verificar la corrección.');
}

// 4. FFmpeg y FFprobe
for (const tool of ['ffmpeg', 'ffprobe']) {
  const found = capture(tool, ['-version']);
  if (found.status === 0) {
    const firstLine = found.stdout.split('\n')[0];
    add('PASS', `${tool}: ${firstLine}`);
  } else {
    add('BLOCKER', `${tool} no está disponible en el PATH.`);
  }
}

// 5. Assets sincronizados
const manifestFile = path.join(remotionDir, 'public', 'assets-manifest.json');
if (!fs.existsSync(manifestFile)) {
  add('BLOCKER', 'No hay copias de assets. Ejecuta: npm run video:assets');
} else {
  const manifest = JSON.parse(fs.readFileSync(manifestFile, 'utf8'));
  const stale = [];
  for (const asset of manifest.assets) {
    const source = path.join(root, asset.source);
    const copy = path.join(remotionDir, 'public', asset.dest);
    if (!fs.existsSync(source) || !fs.existsSync(copy) || sha256(source) !== sha256(copy)) stale.push(asset.dest);
  }
  if (stale.length) add('WARNING', `Copias desactualizadas: ${stale.join(', ')}. Ejecuta: npm run video:assets`);
  else add('PASS', `${manifest.assets.length} recursos oficiales sincronizados y verificados por SHA-256.`);
}

// 6. Skills de Remotion
const skillsDir = path.join(remotionDir, '.claude', 'skills');
if (!fs.existsSync(skillsDir)) {
  add('WARNING', 'No se encontró remotion/.claude/skills.');
} else {
  // Las skills se instalan como junctions: statSync sigue el enlace.
  const skills = fs
    .readdirSync(skillsDir)
    .filter((name) => {
      const file = path.join(skillsDir, name, 'SKILL.md');
      return fs.existsSync(file) && fs.statSync(path.join(skillsDir, name)).isDirectory();
    })
    .sort();
  if (skills.length >= 14) add('PASS', `${skills.length} skills oficiales de Remotion disponibles.`);
  else add('WARNING', `Solo se encontraron ${skills.length} skills oficiales de Remotion: ${skills.join(', ')}`);
}

// 7. Configuración del sistema
const configFile = path.join(root, 'config', 'remotion.yaml');
if (fs.existsSync(configFile)) add('PASS', 'config/remotion.yaml presente.');
else add('WARNING', 'Falta config/remotion.yaml.');

// 8. Composiciones registradas (lectura estática del código)
const rootFile = path.join(remotionDir, 'src', 'Root.tsx');
if (fs.existsSync(rootFile)) add('PASS', 'Registro de composiciones encontrado en remotion/src/Root.tsx.');
else add('BLOCKER', 'Falta remotion/src/Root.tsx.');

const blockers = messages.filter((message) => message.level === 'BLOCKER');
const warnings = messages.filter((message) => message.level === 'WARNING');

console.log(`\nAuditoría del entorno audiovisual — ${new Date().toISOString()}\n`);
for (const message of messages) console.log(`${message.level}: ${message.text}`);
console.log(`\nResumen: ${blockers.length} BLOCKER, ${warnings.length} WARNING, ${messages.length - blockers.length - warnings.length} PASS.`);

fs.mkdirSync(path.join(root, 'reports'), { recursive: true });
const report = [
  '# Auditoría del entorno audiovisual',
  '',
  `- Fecha: ${new Date().toISOString()}`,
  `- Node: ${nodeVersion}`,
  `- Remotion: ${remotionPackage.dependencies.remotion}`,
  `- Resultado: ${blockers.length} BLOCKER, ${warnings.length} WARNING`,
  '',
  '## Detalle',
  '',
  ...messages.map((message) => `- ${message.level}: ${message.text}`),
  '',
  'Esta auditoría no renderiza, no descarga navegadores y no consume créditos.',
  ''
].join('\n');
fs.writeFileSync(path.join(root, 'reports', 'VIDEO_READINESS.md'), report, 'utf8');

writeJson(path.join(root, 'reports', 'video-readiness.json'), {
  generatedAt: new Date().toISOString(),
  blockers: blockers.length,
  warnings: warnings.length,
  messages
});

console.log('Reporte: reports/VIDEO_READINESS.md');

if (blockers.length && args().strict === true) process.exit(1);
