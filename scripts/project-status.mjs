import fs from 'node:fs';
import path from 'node:path';
import { listCampaigns, root } from './lib.mjs';

const campaigns = listCampaigns();
const grouped = new Map();
for (const campaign of campaigns) grouped.set(campaign.status, [...(grouped.get(campaign.status) ?? []), campaign]);
const lines = ['# Estado del proyecto', '', `Actualizado: ${new Date().toISOString()}`, '', `Campañas detectadas: ${campaigns.length}`, ''];
for (const [status, items] of [...grouped.entries()].sort(([a], [b]) => a.localeCompare(b))) {
  lines.push(`## ${status}`, '');
  for (const item of items) lines.push(`- ${item.id} — ${item.name || 'Sin nombre'} (${item.relative})${item.legacy ? ' [legada]' : ''}`);
  lines.push('');
}
if (!campaigns.length) lines.push('No hay campañas registradas.');

const videoRoot = path.join(root, 'remotion', 'src', 'Root.tsx');
const videoConfig = path.join(root, 'config', 'remotion.yaml');
if (fs.existsSync(videoRoot) && fs.existsSync(videoConfig)) {
  const assetsManifest = path.join(root, 'remotion', 'public', 'assets-manifest.json');
  lines.push(
    '## Video local',
    '',
    '- Motor de edición y renderizado: Remotion (`remotion/`).',
    '- Configuración: `config/remotion.yaml`; documentación: `docs/produccion/REMOTION.md`.',
    `- Assets sincronizados: ${
      fs.existsSync(assetsManifest) ? 'sí (verificar con `npm run video:assets -- --check`)' : 'no (ejecutar `npm run video:assets`)'
    }.`,
    '- Formatos de exportación: vertical 9:16, cuadrado 1:1, horizontal 16:9.',
    '- Generación de video con IA: en pausa por decisión de Alex.',
    ''
  );
}

lines.push('## Seguridad', '', '- No se generó media, no se consumieron créditos y no se publicó desde este sistema.', '- Las campañas en espera requieren aprobación explícita de Alex.');
fs.writeFileSync(path.join(root, 'PROJECT_STATUS.md'), `${lines.join('\n')}\n`, 'utf8');
fs.writeFileSync(path.join(root, 'reports', 'campaign-register.md'), `${lines.join('\n')}\n`, 'utf8');
console.log(`PASS: PROJECT_STATUS.md actualizado con ${campaigns.length} campaña(s).`);
