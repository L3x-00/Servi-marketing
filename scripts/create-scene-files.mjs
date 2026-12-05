import fs from 'node:fs';
import path from 'node:path';
import { args, getCampaign, replaceTemplate, required, writeJson } from './lib.mjs';

const options = args();
const campaign = getCampaign(required(options.id, 'Usa --id <id>.'));
const count = Number(required(options.count, 'Usa --count <número de escenas>.'));
if (!Number.isInteger(count) || count < 1 || count > 30) throw new Error('La cantidad debe estar entre 1 y 30.');
for (let index = 1; index <= count; index += 1) {
  const number = String(index).padStart(2, '0');
  const folder = path.join(campaign.folder, 'scenes', `scene-${number}`);
  if (fs.existsSync(folder)) throw new Error(`La escena ya existe: ${number}`);
  fs.mkdirSync(folder, { recursive: true });
  for (const [template, output] of Object.entries({
    'scene.template.md': 'scene.md', 'image-prompt.template.md': 'image-prompt.md',
    'higgsfield-prompt.template.md': 'higgsfield-prompt.md', 'dialogue.template.md': 'dialogue.md',
    'voiceover.template.md': 'voiceover.md', 'scene-selection.template.md': 'selection.md'
  })) replaceTemplate(`templates/scenes/${template}`, path.join(folder, output), { '{{NUMBER}}': number });
}
const data = JSON.parse(fs.readFileSync(path.join(campaign.folder, 'campaign.json'), 'utf8'));
data.numberOfScenes = count;
data.updatedAt = new Date().toISOString();
writeJson(path.join(campaign.folder, 'campaign.json'), data);
console.log(`PASS: ${count} escenas creadas en ${campaign.relative}.`);
