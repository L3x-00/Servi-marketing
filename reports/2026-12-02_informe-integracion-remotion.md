# Informe — Integración del entorno audiovisual (Fase 1)

Fecha: 2026-12-02
Estado: completa, a la espera de aprobación de Alex.

## 1. Resultado

El sistema de marketing ya tiene un motor local de edición y renderizado (Remotion + FFmpeg) integrado al repositorio, sin consumir créditos y sin generar contenido con IA. Produce el mismo contenido en vertical 9:16, cuadrado 1:1 y horizontal 16:9.

Prueba técnica exportada y verificada:

| Composición | Formato | Duración | Peso | Códec | SHA-256 (12) |
|---|---|---|---|---|---|
| `Servi-Prueba-Vertical` | 1080×1920 | 15,00 s | 1,70 MB | h264 | `35a6b348fd02` |
| `Servi-Prueba-Cuadrada` | 1080×1080 | 15,00 s | 0,99 MB | h264 | `e5bf656c90d1` |
| `Servi-Prueba-Horizontal` | 1920×1080 | 15,00 s | 1,05 MB | h264 | `9c1dcad04235` |

Ubicación: `storage/exports/2026/12/pruebas-tecnicas/` (fuera de Git). Registro: `reports/RENDER_LOG.md`.

## 2. Arquitectura creada

```
remotion/src/
  Root.tsx                     registro de composiciones (17)
  index.ts                     entrypoint
  brand/tokens.ts              colores, tipografías provisionales, sombras
  brand/Logo.tsx               logo oficial, solo opacidad y escala uniforme
  lib/formats.ts               9:16, 1:1, 16:9, 4:5 + zonas seguras
  lib/motion.ts                springs, interpolaciones y fundidos
  components/Stage.tsx         lienzo con zona segura
  components/AnimatedText.tsx  titular palabra por palabra
  components/TextPlate.tsx     etiqueta de categoría
  components/ScreenshotCard.tsx captura real enmarcada
  components/MediaBackdrop.tsx fondo de video o imagen real con velo
  components/CtaButton.tsx     llamada a la acción
  components/EndCard.tsx       cierre con logo, mensaje y CTA
  components/Transition.tsx    barrido y flash
  components/Texture.tsx       grano determinista y viñeta
  components/AudioBed.tsx      música opcional (hoy sin pista autorizada)
  compositions/scenes.tsx      4 escenas base
  compositions/TestRender.tsx  prueba técnica de 15 s
  compositions/ReelTemplate.tsx plantilla de campaña con props
```

Composiciones registradas: `Servi-Prueba-{Vertical|Cuadrada|Horizontal}`, `Servi-Intro-Marca-*`, `Servi-Titular-*`, `Servi-App-*`, `Servi-Cierre-*` y `Servi-Reel-9x16`.

## 3. Archivos creados

- `remotion/src/**` (19 archivos listados arriba; se eliminó el `Composition.tsx` de plantilla).
- `scripts/sync-remotion-assets.mjs` — copia byte a byte + manifiesto SHA-256, modo `--check`.
- `scripts/render-video.mjs` — render, validación FFprobe y registro en `reports/RENDER_LOG.md`.
- `scripts/video-readiness.mjs` — auditoría del entorno sin renderizar.
- `config/remotion.yaml` — configuración del motor, licencia, formatos y reglas.
- `docs/produccion/REMOTION.md` — documentación de uso.
- `opencode.jsonc` — expone las 14 skills oficiales de Remotion al agente.

## 4. Archivos modificados

- `remotion/package.json`: `overrides.ws = 8.23.1` y script `typecheck`.
- `remotion/.gitignore`: excluye las copias de assets y el manifiesto.
- `package.json`: scripts `video:*`.
- `README.md`, `CHANGELOG.md`, `docs/FLUJO_PRODUCCION.md` (etapas 9 y 11), `docs/INDICE_DOCUMENTACION.md`, `docs/contexto-proyecto/commands.md`, `scripts/project-status.mjs`.
- Campaña `2026-07-19_captacion-general-proveedores-junin`: `campaign.yaml`, `review.md`, `generation-log.csv` — Clip B pasa a `REJECTED_CREATIVE_TEST` y la generación queda en pausa.
- `PROJECT_STATUS.md` regenerado con la sección de video local.

## 5. Verificaciones ejecutadas

| Prueba | Resultado |
|---|---|
| `npm run video:readiness -- --strict` | 0 BLOCKER, 0 WARNING, 10 PASS |
| `npm run video:check` (ESLint + tsc) | sin errores |
| `npm run video:compositions` | 17 composiciones listadas |
| `npm run video:assets -- --check` | 8/8 copias coinciden con el original |
| `npm run video:render` (3 formatos) | 3 MP4 válidos, FFprobe OK |
| `npm audit` en `remotion/` | 0 vulnerabilidades |
| Inspección de fotogramas | logo oficial, textos y captura real legibles en los 3 formatos |
| Render con `ws` 8.23.1 | correcto (el override no rompe la codificación) |

## 6. Decisiones tomadas

- El motor de render es local; no hay renderizado en la nube.
- Los colores `#FB6103` y `#FEA521` se muestrearon del logo oficial; crema y oscuro salen de `MARCA_SERVI.md`.
- La tipografía es provisional (pila de sistema) porque no existe archivo tipográfico oficial.
- Los assets se copian con verificación SHA-256; los originales en `storage/` no se tocan.
- Las 6 vulnerabilidades altas se resolvieron con `overrides` de `ws`, sin `npm audit fix --force`.

## 7. Pendientes

1. Archivo tipográfico oficial de Servi.
2. Pista musical o efectos con licencia registrada (hoy el video sale en silencio).
3. Aprobación de Alex para rediseñar la campaña P1 con la plantilla `Servi-Reel-9x16`.
4. Revisar la licencia de Remotion si el equipo supera 3 personas.
5. Definir si el formato 4:5 se exporta también en la siguiente fase (ya está definido en código).

## 8. Comandos

```bash
npm run video:readiness
npm run video:assets
npm run video:studio
npm run video:check
npm run video:compositions
npm run video:render
npm run video:render -- --id Servi-Reel-9x16 --campaign <id>
```

## 9. Límites respetados

- No se generó video, imagen ni audio con IA.
- No se consumieron créditos (Flovia: `$0.00`, no cobrado).
- Higgsfield y Flovia siguen configurados sin cambios.
- No se modificó el logo ni las capturas originales.
- No se publicó contenido.
- No se tocó `oficio_app` ni `my-video/`.
