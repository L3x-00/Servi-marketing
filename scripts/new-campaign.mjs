import fs from 'node:fs';
import path from 'node:path';
import { args, isoDate, required, root, slugify, writeJson, copyTextTemplate } from './lib.mjs';

const options = args();
const name = required(options.name, 'Usa --name "Nombre de campaña".');
const type = required(options.type, 'Usa --type <tipo-de-campaña>.');
const slug = slugify(options.slug || name);
if (!slug) throw new Error('El nombre no produjo un slug válido.');
const id = `${isoDate()}_${type}_${slug}`;
const folder = path.join(root, 'campaigns', 'drafts', id);
if (fs.existsSync(folder)) throw new Error(`La campaña ya existe: ${path.relative(root, folder)}`);

fs.mkdirSync(folder, { recursive: true });
for (const file of ['assets.csv', 'brief.md', 'facts.md', 'generation-log.csv', 'metrics.csv', 'prompts.md', 'review.md', 'script.md', 'storyboard.md', 'copies.md']) {
  copyTextTemplate(`templates/campaign/${file}`, path.join(folder, file));
}
for (const [template, output] of Object.entries({
  'campaign-brief.template.md': 'campaign-brief.md', 'concepts.template.md': 'concepts.md',
  'selected-concept.template.md': 'selected-concept.md', 'script.template.md': 'script-detail.md',
  'storyboard.template.md': 'storyboard-detail.md', 'production-plan.template.md': 'production-plan.md',
  'production-authorization.template.md': 'production-authorization.md',
  'continuity-check.template.md': 'continuity-check.md', 'publication-copy.template.md': 'publication-copy.md',
  'results.template.md': 'results.md', 'lessons.template.md': 'lessons.md'
})) copyTextTemplate(`templates/campaign/${template}`, path.join(folder, output));
fs.mkdirSync(path.join(folder, 'scenes'));
fs.mkdirSync(path.join(folder, 'characters'));
const now = new Date().toISOString();
writeJson(path.join(folder, 'campaign.json'), {
  id, name, slug, createdAt: now, updatedAt: now, status: 'draft', objective: '', campaignType: type,
  audience: '', location: 'Junín, Perú', platforms: ['Facebook Reels', 'Instagram Reels', 'TikTok', 'WhatsApp Estados'],
  format: '9:16', durationSeconds: 0, numberOfScenes: 0, selectedConcept: null,
  requiresApproval: true, productionAuthorized: false, published: false
});
fs.writeFileSync(path.join(folder, 'campaign.yaml'), `id: ${id}\nname: ${name}\nstatus: draft\nobjective:\nmarket: Junín, Perú\nlanguage: es\naudience:\ncta:\nowner: Alex\npublication: manual\npaid_generation_authorized: false\ncreated_at: ${isoDate()}\nupdated_at: ${isoDate()}\n`, 'utf8');
console.log(`PASS: campaña creada en ${path.relative(root, folder)}`);
console.log('Estado: DRAFT. Completa facts.md y concepts.md; no se generó media ni se consumieron créditos.');
