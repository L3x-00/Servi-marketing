import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

export const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

export function args(argv = process.argv.slice(2)) {
  const result = {};
  for (let index = 0; index < argv.length; index += 1) {
    const token = argv[index];
    if (!token.startsWith('--')) continue;
    const key = token.slice(2);
    const value = argv[index + 1];
    result[key] = value && !value.startsWith('--') ? value : true;
    if (result[key] !== true) index += 1;
  }
  return result;
}

export function slugify(value) {
  return value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()
    .replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
}

export function isoDate() {
  return new Date().toISOString().slice(0, 10);
}

export function readJson(file) {
  return JSON.parse(fs.readFileSync(file, 'utf8'));
}

export function writeJson(file, data) {
  fs.writeFileSync(file, `${JSON.stringify(data, null, 2)}\n`, 'utf8');
}

function readLegacyMetadata(folder) {
  const file = path.join(folder, 'campaign.yaml');
  const text = fs.readFileSync(file, 'utf8');
  const field = (name) => text.match(new RegExp(`^${name}:\\s*(.+)$`, 'm'))?.[1]?.trim() ?? '';
  return { id: field('id') || path.basename(folder), name: field('name'), status: field('status') || 'legacy', legacy: true };
}

export function listCampaigns() {
  const campaignsRoot = path.join(root, 'campaigns');
  const found = [];
  function visit(folder) {
    const names = fs.readdirSync(folder, { withFileTypes: true });
    if (names.some((entry) => entry.isFile() && entry.name === 'campaign.json')) {
      const campaign = readJson(path.join(folder, 'campaign.json'));
      found.push({ ...campaign, folder, relative: path.relative(root, folder), legacy: false });
      return;
    }
    if (names.some((entry) => entry.isFile() && entry.name === 'campaign.yaml')) {
      const campaign = readLegacyMetadata(folder);
      found.push({ ...campaign, folder, relative: path.relative(root, folder) });
      return;
    }
    for (const entry of names) if (entry.isDirectory()) visit(path.join(folder, entry.name));
  }
  if (fs.existsSync(campaignsRoot)) visit(campaignsRoot);
  return found.sort((a, b) => a.id.localeCompare(b.id));
}

export function getCampaign(id) {
  const campaign = listCampaigns().find((item) => item.id === id || path.basename(item.folder) === id);
  if (!campaign) throw new Error(`No se encontró la campaña: ${id}`);
  if (campaign.legacy) throw new Error(`La campaña ${id} es heredada y no tiene campaign.json; se conserva sin moverla.`);
  return campaign;
}

export function required(value, message) {
  if (!value || value === true) throw new Error(message);
  return value;
}

export function copyTextTemplate(source, destination) {
  fs.copyFileSync(path.join(root, source), destination);
}

export function replaceTemplate(source, destination, replacements) {
  let text = fs.readFileSync(path.join(root, source), 'utf8');
  for (const [needle, value] of Object.entries(replacements)) text = text.replaceAll(needle, value);
  fs.writeFileSync(destination, text, 'utf8');
}

export function statusFolder(status) {
  const folders = {
    draft: 'drafts', research: 'active', 'concepts-ready': 'active',
    'awaiting-concept-approval': 'awaiting-approval', 'concept-approved': 'active',
    'script-ready': 'active', 'awaiting-script-approval': 'awaiting-approval',
    'production-ready': 'ready-for-production', 'awaiting-generation-authorization': 'awaiting-approval',
    'in-higgsfield-production': 'in-production', editing: 'active',
    'ready-to-publish': 'ready-for-production', published: 'active',
    'measuring-results': 'active', completed: 'completed', archived: 'archived'
  };
  return folders[status];
}
