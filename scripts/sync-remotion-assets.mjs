/**
 * Copia los recursos oficiales de Servi desde storage/ hacia remotion/public/
 * para que Remotion pueda servirlos con staticFile().
 *
 * Reglas:
 * - Nunca se modifica el original: solo se copia byte a byte y se verifica el SHA-256.
 * - Las copias son derivadas y quedan fuera de Git (remotion/.gitignore).
 * - Si falta un original, el script falla y no escribe nada.
 *
 * Uso:
 *   node scripts/sync-remotion-assets.mjs
 *   node scripts/sync-remotion-assets.mjs --check
 */

import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { args, root } from './lib.mjs';

const publicRoot = path.join(root, 'remotion', 'public');
const manifestFile = path.join(publicRoot, 'assets-manifest.json');

const assets = [
  {
    key: 'logo',
    source: 'storage/assets/brand/logos/Servi-logo-sin-fondo.png',
    dest: 'brand/servi-logo.png',
    classification: 'REAL',
    note: 'Logo oficial con transparencia. Se inserta como asset original: no se genera, redibuja, recolorea ni deforma.'
  },
  {
    key: 'logoDark',
    source: 'storage/assets/brand/logos/servi-logo-oscuro.jpg',
    dest: 'brand/servi-logo-oscuro.jpg',
    classification: 'REAL',
    note: 'Versión del logo sobre fondo oscuro, tal como fue entregada.'
  },
  {
    key: 'logoLight',
    source: 'storage/assets/brand/logos/servi-logo-blanco.jpg',
    dest: 'brand/servi-logo-blanco.jpg',
    classification: 'REAL',
    note: 'Versión del logo sobre fondo claro, tal como fue entregada.'
  },
  {
    key: 'appRegistro',
    source: 'storage/assets/app/screenshots/web_registro_proveedor2.jpg',
    dest: 'app/web_registro_proveedor2.jpg',
    classification: 'REAL',
    note: 'Captura real del registro de proveedores.'
  },
  {
    key: 'appLanding',
    source: 'storage/assets/app/screenshots/web_landing_inicio.jpg',
    dest: 'app/web_landing_inicio.jpg',
    classification: 'REAL',
    note: 'Captura real de la landing pública.'
  },
  {
    key: 'appInicioCliente',
    source: 'storage/assets/app/screenshots/mobile_inicio_cliente.jpg',
    dest: 'app/mobile_inicio_cliente.jpg',
    classification: 'REAL',
    note: 'Captura real del inicio para clientes.'
  },
  {
    key: 'appBusqueda',
    source: 'storage/assets/app/screenshots/mobile_busqueda_proveedores.jpg',
    dest: 'app/mobile_busqueda_proveedores.jpg',
    classification: 'REAL',
    note: 'Captura real de búsqueda de proveedores.'
  },
  {
    key: 'appPerfil',
    source: 'storage/assets/app/screenshots/mobile_perfil_proveedor.jpg',
    dest: 'app/mobile_perfil_proveedor.jpg',
    classification: 'REAL',
    note: 'Captura real de un perfil de proveedor.'
  },
  {
    key: 'capClienteInicio',
    source: 'storage/assets/capturas-app/saneadas/cliente_inicio_top.png',
    dest: 'capturas/cliente_inicio_top.png',
    classification: 'REAL',
    note: 'Inicio de cliente (buscador y categorías) con la franja del saludo personal recortada. Origen: capturas-app/cliente/01_inicio_explora.jpg.'
  },
  {
    key: 'capClienteCategorias',
    source: 'storage/assets/capturas-app/saneadas/cliente_categorias.png',
    dest: 'capturas/cliente_categorias.png',
    classification: 'REAL',
    note: 'Filtros de oficios y servicios profesionales. Sin tarjetas de proveedores.'
  },
  {
    key: 'capPanel',
    source: 'storage/assets/capturas-app/saneadas/proveedor_panel.png',
    dest: 'capturas/proveedor_panel.png',
    classification: 'REAL',
    note: 'Panel del proveedor con el nombre de la cuenta difuminado. Las métricas son DEMOSTRATIVAS: no representan resultados reales.'
  },
  {
    key: 'capEstadisticas',
    source: 'storage/assets/capturas-app/saneadas/proveedor_estadisticas.png',
    dest: 'capturas/proveedor_estadisticas.png',
    classification: 'REAL',
    note: 'Pantalla de estadísticas. Las métricas son DEMOSTRATIVAS: no representan resultados reales.'
  },
  {
    key: 'capPerfil',
    source: 'storage/assets/capturas-app/saneadas/proveedor_perfil.png',
    dest: 'capturas/proveedor_perfil.png',
    classification: 'REAL',
    note: 'Perfil profesional editable con nombre, teléfono y descripción difuminados.'
  },
  {
    key: 'capPlan',
    source: 'storage/assets/capturas-app/saneadas/proveedor_plan.png',
    dest: 'capturas/proveedor_plan.png',
    classification: 'REAL',
    note: 'Cabecera de "Mis Servicios": plan activo y cupo de servicios.'
  },
  {
    key: 'capServicios',
    source: 'storage/assets/capturas-app/saneadas/proveedor_servicios.png',
    dest: 'capturas/proveedor_servicios.png',
    classification: 'REAL',
    note: 'Lista de servicios publicados. Recortada para excluir "Cotizaciones", que esta campaña no puede promocionar.'
  },
  {
    key: 'capLogin',
    source: 'storage/assets/capturas-app/saneadas/registro_login.png',
    dest: 'capturas/registro_login.png',
    classification: 'REAL',
    note: 'Inicio de sesión, sin datos personales.'
  },
  {
    key: 'capCuenta',
    source: 'storage/assets/capturas-app/saneadas/registro_cuenta.png',
    dest: 'capturas/registro_cuenta.png',
    classification: 'REAL',
    note: 'Creación de cuenta, formulario vacío.'
  },
  {
    key: 'capRegistro',
    source: 'storage/assets/capturas-app/saneadas/registro_proveedor.png',
    dest: 'capturas/registro_proveedor.png',
    classification: 'REAL',
    note: 'Formulario de perfil profesional, vacío.'
  }
];

function sha256(file) {
  return crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
}

const checkOnly = args().check === true;
const missing = assets.filter((asset) => !fs.existsSync(path.join(root, asset.source)));
if (missing.length) {
  for (const asset of missing) console.log(`BLOCKER: falta el original ${asset.source}`);
  console.log(`No se copió nada. Faltan ${missing.length} de ${assets.length} recursos.`);
  process.exit(1);
}

const entries = [];
const stale = [];

for (const asset of assets) {
  const sourceFile = path.join(root, asset.source);
  const destFile = path.join(publicRoot, asset.dest);
  const sourceHash = sha256(sourceFile);
  const sourceSize = fs.statSync(sourceFile).size;

  if (checkOnly) {
    const ok = fs.existsSync(destFile) && sha256(destFile) === sourceHash;
    if (!ok) stale.push(asset.dest);
    entries.push({ ...asset, sha256: sourceHash, bytes: sourceSize, inSync: ok });
    continue;
  }

  fs.mkdirSync(path.dirname(destFile), { recursive: true });
  fs.copyFileSync(sourceFile, destFile);

  const copyHash = sha256(destFile);
  if (copyHash !== sourceHash) throw new Error(`La copia no coincide con el original: ${asset.dest}`);
  if (fs.statSync(destFile).size !== sourceSize) throw new Error(`Tamaño distinto tras copiar: ${asset.dest}`);

  entries.push({ ...asset, sha256: sourceHash, bytes: sourceSize, inSync: true });
  console.log(`OK ${asset.dest} <- ${asset.source} (${sourceSize} bytes)`);
}

if (checkOnly) {
  for (const entry of entries) {
    console.log(`${entry.inSync ? 'OK' : 'DESACTUALIZADO'} ${entry.dest} (${entry.sha256.slice(0, 12)}…)`);
  }
  if (stale.length) {
    console.log(`Hay ${stale.length} copias desactualizadas. Ejecuta: npm run video:assets`);
    process.exit(1);
  }
  console.log('Todas las copias coinciden con los originales.');
  process.exit(0);
}

fs.writeFileSync(
  manifestFile,
  `${JSON.stringify(
    {
      generatedAt: new Date().toISOString(),
      note: 'Copias de recursos oficiales para Remotion. Los originales viven en storage/ y no se modifican.',
      assets: entries.map(({ key, source, dest, classification, note, sha256, bytes }) => ({
        key,
        source,
        dest,
        classification,
        note,
        sha256,
        bytes
      }))
    },
    null,
    2
  )}\n`,
  'utf8'
);

console.log(`Manifiesto: ${path.relative(root, manifestFile)}`);
console.log(`Total: ${entries.length} recursos sincronizados.`);
