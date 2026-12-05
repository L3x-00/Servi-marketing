import fs from 'node:fs';
import path from 'node:path';
import { args, listCampaigns, required, root } from './lib.mjs';

const options = args();
const id = required(options.id, 'Usa --id <id de campaña>.');
const campaign = listCampaigns().find((item) => item.id === id || path.basename(item.folder) === id);
if (!campaign) throw new Error(`No se encontró la campaña: ${id}`);

const messages = [];
const add = (level, text) => messages.push({ level, text });
const has = (file) => fs.existsSync(path.join(campaign.folder, file));
const read = (file) => (has(file) ? fs.readFileSync(path.join(campaign.folder, file), 'utf8') : '');
const configPath = path.join(root, 'config', 'flovia.yaml');
const config = fs.existsSync(configPath) ? fs.readFileSync(configPath, 'utf8') : '';
const field = (text, name) => text.match(new RegExp(`^\\s*${name}:\\s*(.+)$`, 'm'))?.[1]?.trim() ?? '';

for (const file of ['brief.md', 'facts.md', 'assets.csv', 'script.md', 'storyboard.md', 'prompts.md', 'generation-log.csv', 'review.md', 'copies.md']) {
  if (!has(file)) add('BLOCKER', `Falta ${file}.`);
}
if (!campaign.legacy && !has('campaign.json')) add('BLOCKER', 'Falta campaign.json.');
if (has('facts.md') && !read('facts.md').includes('CONFIRMADO')) add('BLOCKER', 'No hay hechos confirmados.');

if (!config) add('BLOCKER', 'Falta config/flovia.yaml.');
if (config) {
  if (field(config, 'authorized_usd') !== '0.00') add('BLOCKER', 'El presupuesto autorizado no es 0.00.');
  if (field(config, 'paid_generation_authorized') !== 'false') add('BLOCKER', 'La generación pagada no está desactivada.');
  if (field(config, 'free_allowance_only') !== 'true') add('WARNING', 'No está marcado el uso exclusivo de cuota gratuita.');
  if (field(config, 'credential_storage') !== 'prohibited') add('BLOCKER', 'La política de credenciales no está definida.');
}

if (!has('production-plan-flovia.md')) add('BLOCKER', 'Falta production-plan-flovia.md.');
if (!has('prompts-minimax.md')) add('BLOCKER', 'Falta prompts-minimax.md.');
if (has('prompts-minimax.md')) {
  const prompts = read('prompts-minimax.md');
  if (prompts.length < 1500) add('WARNING', 'Los prompts de MiniMax parecen incompletos.');
  if (!/operation_id/i.test(prompts)) add('BLOCKER', 'Los prompts no registran operation_id.');
  if (!/negative|negativ/i.test(prompts)) add('BLOCKER', 'Los prompts no incluyen restricciones negativas.');
}

if (has('generation-log.csv')) {
  const header = read('generation-log.csv').split(/\r?\n/)[0];
  for (const column of ['operation_id', 'parameters', 'free_window_pct_after', 'bought_usd']) {
    if (!header.includes(column)) add('BLOCKER', `generation-log.csv no incluye la columna ${column}.`);
  }
  if (read('generation-log.csv').trim().split(/\r?\n/).length > 1) add('WARNING', 'El registro ya tiene filas: revisar consumo antes de generar.');
}

const storageDir = path.join(root, 'storage', 'generations', 'flovia');
if (!fs.existsSync(storageDir)) add('BLOCKER', 'Falta storage/generations/flovia/.');
if (!fs.existsSync(path.join(storageDir, 'README.md'))) add('WARNING', 'Falta el README de convención de originales.');

const scanFolders = ['config', 'campaigns', 'docs', 'prompts', 'templates', 'scripts', 'strategy', 'brand', 'knowledge', 'content-library', 'reports'];
const leak = /flv_[A-Za-z0-9_-]{15,}/;
const scan = (folder) => {
  if (!fs.existsSync(folder)) return;
  for (const entry of fs.readdirSync(folder, { withFileTypes: true })) {
    const full = path.join(folder, entry.name);
    if (entry.isDirectory()) scan(full);
    else if (/\.(md|ya?ml|json|jsonc|csv|mjs|ps1|txt)$/i.test(entry.name) && leak.test(fs.readFileSync(full, 'utf8'))) {
      add('BLOCKER', `Posible credencial de Flovia en ${path.relative(root, full)}.`);
    }
  }
};
for (const folder of scanFolders) scan(path.join(root, folder));

if (!messages.some((message) => message.level === 'BLOCKER')) {
  add('PASS', 'La campaña está lista para autorizar la primera generación en Flovia.');
}

for (const message of messages) console.log(`${message.level}: ${message.text}`);
const blockers = messages.filter((message) => message.level === 'BLOCKER').length;
const warnings = messages.filter((message) => message.level === 'WARNING').length;
console.log(`Resumen: ${blockers} BLOCKER, ${warnings} WARNING.`);

const output = [
  '# Auditoría de preparación — Flovia / MiniMax', '',
  `- Campaña: ${campaign.id}`,
  `- Ruta: ${campaign.relative}`,
  `- Fecha: ${new Date().toISOString()}`,
  '- Presupuesto autorizado: $0.00 (solo cuota gratuita)',
  '- Generaciones ejecutadas por esta auditoría: 0', '',
  ...messages.map((message) => `- ${message.level}: ${message.text}`), '',
  'Esta auditoría no usa Flovia, no consume cuota y no autoriza generación.'
].join('\n');
fs.writeFileSync(path.join(root, 'reports', 'FLOVIA_READINESS.md'), `${output}\n`, 'utf8');
console.log(`Reporte: reports${path.sep}FLOVIA_READINESS.md`);
if (options.strict && blockers) process.exitCode = 1;
