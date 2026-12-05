import fs from 'node:fs';
import path from 'node:path';
import { args, getCampaign, required, root, statusFolder, writeJson } from './lib.mjs';

const options = args();
const campaign = getCampaign(required(options.id, 'Usa --id <id>.'));
const targetStatus = required(options.to, 'Usa --to <estado>.');
const targetFolderName = statusFolder(targetStatus);
if (!targetFolderName) throw new Error(`Estado inválido: ${targetStatus}`);
const allowed = new Map([
  ['draft', ['research', 'archived']], ['research', ['concepts-ready', 'archived']],
  ['concepts-ready', ['awaiting-concept-approval', 'archived']], ['awaiting-concept-approval', ['concept-approved', 'archived']],
  ['concept-approved', ['script-ready', 'archived']], ['script-ready', ['awaiting-script-approval', 'archived']],
  ['awaiting-script-approval', ['production-ready', 'archived']], ['production-ready', ['awaiting-generation-authorization', 'archived']],
  ['awaiting-generation-authorization', ['in-higgsfield-production', 'archived']], ['in-higgsfield-production', ['editing', 'archived']],
  ['editing', ['ready-to-publish', 'archived']], ['ready-to-publish', ['published', 'archived']],
  ['published', ['measuring-results', 'archived']], ['measuring-results', ['completed', 'archived']], ['completed', ['archived']], ['archived', []]
]);
if (!allowed.get(campaign.status)?.includes(targetStatus)) throw new Error(`Transición no permitida: ${campaign.status} → ${targetStatus}`);
if (targetStatus === 'in-higgsfield-production' && !campaign.productionAuthorized) throw new Error('BLOCKER: falta autorización explícita de producción en campaign.json.');
const destination = path.join(root, 'campaigns', targetFolderName, path.basename(campaign.folder));
if (fs.existsSync(destination)) throw new Error(`Destino existente: ${path.relative(root, destination)}`);
const data = JSON.parse(fs.readFileSync(path.join(campaign.folder, 'campaign.json'), 'utf8'));
data.status = targetStatus;
data.updatedAt = new Date().toISOString();
writeJson(path.join(campaign.folder, 'campaign.json'), data);
fs.renameSync(campaign.folder, destination);
console.log(`PASS: ${data.id} movida a ${targetStatus}.`);
