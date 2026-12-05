import fs from 'node:fs';
import path from 'node:path';
import { args, getCampaign, required } from './lib.mjs';

const options = args();
const campaign = getCampaign(required(options.id, 'Usa --id <id>.'));
const scenesRoot = path.join(campaign.folder, 'scenes');
const scenes = fs.existsSync(scenesRoot) ? fs.readdirSync(scenesRoot, { withFileTypes: true }).filter((item) => item.isDirectory()).map((item) => item.name).sort() : [];
const content = [
  '# Lista de producción manual', '', `- Campaña: ${campaign.id}`, `- Estado: ${campaign.status}`,
  '- Generación: prohibida hasta recibir autorización explícita de Alex.', '', '## Configuración que debe autorizarse',
  '- Herramienta, modelo, formato, duración, variantes, objetivo, referencias y costo estimado.', '', '## Escenas'
];
if (!scenes.length) content.push('- Aún no hay escenas. Ejecutar `npm run campaign:scenes -- --id <id> --count <n>` después de aprobar el guion.');
for (const scene of scenes) {
  content.push('', `### ${scene}`, `- Escena: scenes/${scene}/scene.md`, `- Imagen inicial: scenes/${scene}/image-prompt.md`, `- Prompt Higgsfield: scenes/${scene}/higgsfield-prompt.md`, `- Diálogo: scenes/${scene}/dialogue.md`, `- Voz: scenes/${scene}/voiceover.md`, `- Nombre de clip sugerido: higgsfield_model_fecha_${scene}_v01.ext`, '- Estado de generación: PENDIENTE DE AUTORIZACIÓN');
}
const output = path.join(campaign.folder, 'production-list.md');
fs.writeFileSync(output, `${content.join('\n')}\n`, 'utf8');
console.log(`PASS: lista creada en ${path.relative(process.cwd(), output)}.`);
