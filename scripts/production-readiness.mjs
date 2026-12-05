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
for (const file of ['brief.md', 'facts.md', 'assets.csv', 'script.md', 'storyboard.md', 'prompts.md', 'generation-log.csv', 'review.md', 'copies.md']) {
  if (!has(file)) add('BLOCKER', `Falta ${file}.`);
}
if (!has('generation-review.md') && !has('production-authorization.md')) add('BLOCKER', 'Falta configuración de generación o autorización de producción.');
if (has('facts.md') && !fs.readFileSync(path.join(campaign.folder, 'facts.md'), 'utf8').includes('CONFIRMADO')) add('BLOCKER', 'No hay hechos confirmados.');
if (has('prompts.md') && fs.readFileSync(path.join(campaign.folder, 'prompts.md'), 'utf8').length < 300) add('WARNING', 'El prompt maestro parece incompleto.');
if (campaign.legacy) {
  const yaml = fs.readFileSync(path.join(campaign.folder, 'campaign.yaml'), 'utf8');
  if (!/paid_generation_authorized:\s*true/i.test(yaml)) add('BLOCKER', 'La ejecución pagada no está autorizada en campaign.yaml.');
  if (/generation_tool_blocked:\s*[\s\S]*?Higgsfield/i.test(yaml)) add('WARNING', 'Higgsfield sigue marcado como bloqueado para esta campaña.');
} else {
  const data = JSON.parse(fs.readFileSync(path.join(campaign.folder, 'campaign.json'), 'utf8'));
  if (!data.productionAuthorized) add('BLOCKER', 'La ejecución pagada no está autorizada en campaign.json.');
  if (!data.objective || !data.audience || !data.durationSeconds || !data.numberOfScenes) add('BLOCKER', 'Faltan campos operativos en campaign.json.');
}
if (!messages.length) add('PASS', 'La campaña está lista para una autorización final de ejecución.');
for (const message of messages) console.log(`${message.level}: ${message.text}`);
const output = [
  '# Auditoría de preparación de producción', '', `- Campaña: ${campaign.id}`, `- Ruta: ${campaign.relative}`, `- Fecha: ${new Date().toISOString()}`, '',
  ...messages.map((message) => `- ${message.level}: ${message.text}`), '',
  'Esta auditoría no usa Higgsfield, no consume créditos y no autoriza generación.'
].join('\n');
fs.writeFileSync(path.join(root, 'reports', 'HIGGSFIELD_READINESS.md'), `${output}\n`, 'utf8');
console.log(`Reporte: reports${path.sep}HIGGSFIELD_READINESS.md`);
