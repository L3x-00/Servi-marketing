import fs from 'node:fs';
import path from 'node:path';
import { args, getCampaign, required } from './lib.mjs';

const options = args();
const campaign = getCampaign(required(options.id, 'Usa --id <id>.'));
const messages = [];
const add = (level, text) => messages.push({ level, text });
const mustExist = ['campaign.json', 'campaign.yaml', 'brief.md', 'facts.md', 'assets.csv', 'script.md', 'storyboard.md', 'prompts.md', 'generation-log.csv', 'review.md', 'copies.md', 'metrics.csv', 'campaign-brief.md', 'concepts.md', 'continuity-check.md'];
for (const file of mustExist) if (!fs.existsSync(path.join(campaign.folder, file))) add('BLOCKER', `Falta ${file}.`);
const data = JSON.parse(fs.readFileSync(path.join(campaign.folder, 'campaign.json'), 'utf8'));
for (const field of ['objective', 'audience']) if (!data[field]) add('WARNING', `Campo pendiente: ${field}.`);
if (!data.durationSeconds) add('WARNING', 'Duración total pendiente.');
if (!data.numberOfScenes) add('WARNING', 'No hay escenas creadas.');
const read = (file) => fs.existsSync(path.join(campaign.folder, file)) ? fs.readFileSync(path.join(campaign.folder, file), 'utf8') : '';
const facts = read('facts.md');
if (!facts.includes('CONFIRMADO')) add('BLOCKER', 'facts.md no contiene hechos confirmados.');
const forbidden = [
  [/app store/i, 'Menciona App Store.'], [/cobertura nacional/i, 'Afirma cobertura nacional.'],
  [/(clientes|trabajos|resultados) garantizad/i, 'Incluye una garantía no permitida.'],
  [/testimonio sint[ée]tico/i, 'Incluye un testimonio sintético.'], [/la red m[aá]s grande/i, 'Incluye una superioridad no verificada.']
];
const material = ['brief.md', 'script.md', 'storyboard.md', 'prompts.md', 'copies.md', 'campaign-brief.md'].map(read).join('\n');
for (const [pattern, text] of forbidden) if (pattern.test(material)) add('BLOCKER', text);
if (!/cta/i.test(material) && !data.cta) add('WARNING', 'No se encontró un CTA documentado.');
if (data.numberOfScenes > 0) {
  const scenes = path.join(campaign.folder, 'scenes');
  const folders = fs.existsSync(scenes) ? fs.readdirSync(scenes, { withFileTypes: true }).filter((item) => item.isDirectory()) : [];
  if (folders.length !== data.numberOfScenes) add('BLOCKER', 'La cantidad de carpetas de escena no coincide con campaign.json.');
  for (const scene of folders) {
    for (const file of ['scene.md', 'image-prompt.md', 'higgsfield-prompt.md']) {
      const sceneFile = path.join(scenes, scene.name, file);
      if (!fs.existsSync(sceneFile)) add('BLOCKER', `Falta ${file} en ${scene.name}.`);
    }
    const imagePrompt = read(path.join('scenes', scene.name, 'image-prompt.md'));
    const videoPrompt = read(path.join('scenes', scene.name, 'higgsfield-prompt.md'));
    if (/## Prompt\s*\n\s*## Negative prompt/i.test(imagePrompt)) add(data.status === 'draft' ? 'WARNING' : 'BLOCKER', `Prompt de imagen pendiente en ${scene.name}.`);
    if (/## Prompt final para copiar\s*\n\s*## Negative prompt/i.test(videoPrompt)) add(data.status === 'draft' ? 'WARNING' : 'BLOCKER', `Prompt Higgsfield pendiente en ${scene.name}.`);
  }
}
if (['awaiting-generation-authorization', 'in-higgsfield-production', 'editing'].includes(data.status) && !data.productionAuthorized) add('BLOCKER', 'Falta autorización explícita para producción.');
if (data.status === 'ready-to-publish' && !data.published) add('WARNING', 'Listo para publicar: requiere publicación manual y aprobación final.');
if (!messages.length) add('PASS', 'Campaña documentalmente completa para su estado actual.');
for (const message of messages) console.log(`${message.level}: ${message.text}`);
const blockers = messages.filter((message) => message.level === 'BLOCKER').length;
console.log(`Resumen: ${blockers} BLOCKER, ${messages.filter((m) => m.level === 'WARNING').length} WARNING.`);
if (options.strict && blockers) process.exitCode = 1;
