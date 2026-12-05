# Remotion — sistema de edición y renderizado

Remotion es el motor local de edición y exportación del sistema audiovisual de Servi. No es un generador de contenido: compone recursos que ya existen (logo oficial, capturas reales, textos aprobados) y produce los MP4 finales en los formatos de `FORMATOS.md`.

## Qué hace y qué no hace

Hace:

- animar texto, logo y capturas reales;
- insertar el logo oficial sin alterarlo;
- componer escenas, transiciones y cierres publicitarios;
- exportar vertical 9:16, cuadrado 1:1 y horizontal 16:9;
- registrar cada render con su hash SHA-256.

No hace:

- generar imágenes, video ni audio con IA;
- dibujar pantallas falsas de la aplicación;
- redibujar, recolorear ni deformar el logo;
- publicar en redes;
- consumir créditos de Higgsfield, Flovia o MiniMax.

## Ubicación

| Ruta | Uso |
|---|---|
| `remotion/` | Proyecto Remotion (TypeScript + React). |
| `remotion/src/brand/` | Tokens de marca y componente del logo oficial. |
| `remotion/src/lib/` | Formatos y presets de movimiento. |
| `remotion/src/components/` | Componentes reutilizables (escenario, texto animado, capturas, CTA, transiciones). |
| `remotion/src/compositions/` | Escenas y plantillas de campaña. |
| `remotion/src/p1/` | Conceptos de la campaña P1 (A, B, C y D), personajes y audio. |
| `remotion/public/audio/` | Música, efectos y locución (no se versionan). |
| `remotion/public/capturas/` | Copias saneadas de las capturas de la app (no se versionan). |
| `remotion/src/Root.tsx` | Registro de composiciones. |
| `remotion/public/` | Copias de trabajo de los assets (no se versionan). |
| `storage/exports/YYYY/MM/campaña/` | MP4 exportados (no se versionan). |
| `reports/RENDER_LOG.md` | Registro de cada exportación. |

## Comandos

```bash
npm run video:readiness      # audita entorno, dependencias, assets y skills
npm run video:assets         # copia los assets oficiales y verifica SHA-256
npm run video:studio         # abre Remotion Studio para revisar en vivo
npm run video:compositions   # lista las composiciones disponibles
npm run video:check          # TypeScript + ESLint del proyecto Remotion
npm run video:render         # renderiza la prueba técnica en los tres formatos
npm run video:render -- --id Servi-Reel-9x16 --campaign <id>

node scripts/render-video.mjs --id Servi-P1-D-Talento --normalize   # normaliza el audio a -14 LUFS
node scripts/sanitize-capturas.mjs        # genera las copias saneadas de las capturas
node scripts/build-audio.mjs              # sintetiza música y efectos
node scripts/build-voice.mjs              # sintetiza la locución con Piper
```

`video:render` acepta `--id`, `--all`, `--campaign`, `--props` y `--normalize`.
Cada render se valida con FFprobe y queda anotado en `reports/RENDER_LOG.md`.
El detalle de audio y locución está en `AUDIO.md`; el de capturas, en `CAPTURAS_APP_CATALOGO.md`.

## Composiciones

| Composición | Duración | Uso |
|---|---|---|
| `Servi-Prueba-{Vertical,Cuadrada,Horizontal}` | 15 s | Prueba técnica del flujo completo, sin material de IA. |
| `Servi-Intro-Marca-*` | 3 s | Apertura con logo oficial. |
| `Servi-Titular-*` | 5,3 s | Titular animado sobre fondo oscuro. |
| `Servi-App-*` | 4,3 s | Captura real de la app con texto de apoyo. |
| `Servi-Cierre-*` | 3 s | Cierre con CTA. |
| `Servi-Reel-9x16` | 15 s | Plantilla de campaña; recibe textos y captura como props. |
| `Servi-P1-A-Indice` | 20,8 s | Concepto P1 “Índice”. |
| `Servi-P1-B-Ruta` | 22,0 s | Concepto P1 “Ruta”. |
| `Servi-P1-C-Vitrina` | 21,0 s | Concepto P1 “Vitrina”. |
| `Servi-P1-D-Talento` | 28,1 s | Concepto P1 “Tu talento merece ser visto”, con música y locución. |
| `Servi-P1-E-Talento-Pro` | 27,0 s | Quinto prototipo: rig articulado, cámara virtual, música nueva y tres propuestas de cama. |
| `Servi-Debug-Rig` | 2 s | Herramienta de revisión del rig de P1-E; no se exporta al cliente. |

## Formatos

| Formato | Tamaño | FPS | Destino |
|---|---|---|---|
| Vertical 9:16 | 1080 × 1920 | 30 | Reel, TikTok, Shorts, WhatsApp Estados |
| Cuadrado 1:1 | 1080 × 1080 | 30 | Feed |
| Horizontal 16:9 | 1920 × 1080 | 30 | YouTube, presentaciones |
| Vertical 4:5 | 1080 × 1350 | 30 | Feed vertical (definido, no exportado en fase 1) |

Cada formato tiene su propia zona segura para que el texto no quede tapado por la interfaz de la red social.

## Assets

Los originales viven en `storage/assets/` y nunca se modifican. `npm run video:assets` copia byte a byte a `remotion/public/` y escribe `remotion/public/assets-manifest.json` con el SHA-256 de cada archivo. `npm run video:assets -- --check` verifica que las copias sigan coincidiendo.

Assets sincronizados en la fase 1:

- `brand/servi-logo.png`: logo oficial con transparencia (1254 × 1254).
- `brand/servi-logo-oscuro.jpg`, `brand/servi-logo-blanco.jpg`: versiones entregadas del logo.
- `app/web_registro_proveedor2.jpg`, `app/web_landing_inicio.jpg`, `app/mobile_inicio_cliente.jpg`, `app/mobile_busqueda_proveedores.jpg`, `app/mobile_perfil_proveedor.jpg`: capturas reales.

Para sumar un asset se edita la lista de `scripts/sync-remotion-assets.mjs`, se registra en `assets.csv` de la campaña y se vuelve a ejecutar la sincronización. No se copian archivos a mano.

Las capturas de la app usadas por P1 se sanean antes de copiarse: `scripts/sanitize-capturas.mjs` escribe en `storage/assets/capturas-app/saneadas/` y `npm run video:assets` las lleva a `remotion/public/capturas/`. El catálogo y las restricciones están en `CAPTURAS_APP_CATALOGO.md`.

## Marca

- Colores base: crema `#FAF7F2` y oscuro cálido `#0D0B08` (documentados en `MARCA_SERVI.md`).
- Naranja `#FB6103` y ámbar `#FEA521`: muestreados del logo oficial. Si aparece un archivo oficial de identidad con valores definidos, `remotion/src/brand/tokens.ts` debe actualizarse desde ese archivo.
- Tipografía: **provisional**. No existe todavía un archivo tipográfico oficial de Servi; se usa una pila de sistema para que el render sea determinista. Cuando exista la fuente oficial se agrega en `remotion/public/fonts` y se actualiza el token.
- El logo se anima solo con opacidad y escala uniforme. Nunca rota, recorta, recolorea ni se deforma.

## Reglas de contenido en video

- Los textos provienen de `brand/approved-messages.md` y de `facts.md` de la campaña.
- La interfaz de Servi solo aparece mediante capturas reales registradas.
- No se agregan teléfonos, direcciones, precios ni testimonios que no estén confirmados en `facts.md`.
- El audio no está incluido: `assets/audio` está vacío. Mientras no haya una pista con licencia y registro, el video se exporta en silencio. Nunca descargar música de terceros sin licencia.
- Las personas sintéticas no se presentan como proveedores reales.

## Licencia

Remotion es de uso comercial gratuito para individuos y empresas de hasta 3 personas (`free-license`). Si Servi supera ese tamaño, hay que adquirir la licencia de empresa antes de seguir renderizando.

Los renders se ejecutan con `--license-key=free-license` y `--is-production=false` mientras el sistema esté en etapa de prueba. Una exportación para publicación debe revisarse contra la licencia vigente.

Referencia: <https://www.remotion.dev/docs/license/pricing>

## Seguridad de dependencias

`npm audit` reportó 6 vulnerabilidades altas, todas originadas en una única dependencia transitiva: `ws` (GHSA-37g9-w4hg-h9qr). La solución de npm era degradar `@remotion/cli` a `3.0.23`, un salto mayor rompiente. En su lugar se fijó `ws` en `8.23.1` mediante `overrides` en `remotion/package.json`. El resultado es 0 vulnerabilidades y el render se verificó funcionando.

Nunca ejecutar `npm audit fix --force`: puede degradar Remotion y romper el sistema.

## Estado de la fase 1

Verificado:

- render real en vertical, cuadrado y horizontal;
- FFprobe confirma códec, tamaño, fps y duración;
- `ws` 8.23.1 no rompe el renderizado;
- 0 vulnerabilidades en `npm audit`;
- 14 skills oficiales de Remotion disponibles.

Pendiente:

- tipografía oficial;
- pista musical con licencia;
- plantilla de campaña con props aprobados por campaña;
- decisión de Alex sobre el rediseño de la campaña P1.

## Coexistencia con los generadores

Higgsfield y Flovia/MiniMax siguen configurados y sin cambios. Remotion no los reemplaza: toma sus resultados, los compone con material real y produce el corte final. La generación sigue siendo manual y sujeta a autorización de créditos.
