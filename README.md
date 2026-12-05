# Servi Marketing

Sistema local, documental y reutilizable para planificar campañas audiovisuales de Servi. es una plataforma web, no usa APIs de pago y  publica en redes.

## Objetivo

Organizar Reels, historias, piezas estáticas y campañas para captar proveedores, conseguir clientes y fortalecer la marca en Junín, Perú.

## Principios no negociables

- No inventar proveedores, testimonios, ubicaciones, cifras ni resultados.
- El logo oficial nunca se genera, redibuja ni deforma con IA.
- Todo asset se registra como `REAL`, `SINTETICO`, `MIXTO` o `STOCK`.
- Las personas sintéticas solo aparecen en escenas narrativas.
- Toda generación que consume créditos necesita autorización expresa de Alex.
- La generación en Higgsfield y la publicación son siempre manuales.
- Solo se comunican funciones disponibles y hechos confirmados.

## Inicio rápido

1. Lee `AGENTS.md` y los documentos obligatorios de `docs/`.
2. Crea una campaña documental:

   `npm run campaign:new -- --name "Captación de proveedores" --type provider-acquisition`

3. Completa `facts.md`, `campaign-brief.md` y los tres conceptos. Detente en `awaiting-concept-approval` hasta tener una decisión humana.
4. Valida sin generar media:

   `npm run campaign:validate -- --id <id>`

5. Solo tras autorización explícita prepara y ejecuta Higgsfield manualmente.

## Edición y exportación con Remotion

El video se edita y exporta localmente con Remotion (`remotion/`), sin consumir créditos:

```bash
npm run video:readiness   # audita el entorno
npm run video:assets      # sincroniza assets oficiales
npm run video:studio      # revisa en vivo
npm run video:render      # exporta la prueba técnica en 9:16, 1:1 y 16:9
```

Detalle completo en [docs/produccion/REMOTION.md](docs/produccion/REMOTION.md).

Consulta el [índice de documentación](docs/INDICE_DOCUMENTACION.md), el [contexto del sistema](docs/CONTEXTO_SISTEMA_SERVI.md), el [estado actual y stack](docs/ESTADO_ACTUAL_Y_TECNOLOGIAS.md), los [comandos](docs/contexto-proyecto/commands.md), el [flujo operativo](docs/operacion/workflow.md) y [PROJECT_STATUS.md](PROJECT_STATUS.md) para el detalle operativo.

Cuando se active Higgsfield, seguir la [activación manual](docs/produccion/HIGGSFIELD_ACTIVACION_MANUAL.md) y ejecutar la auditoría de preparación antes de cada campaña. La suscripción no autoriza por sí sola ningún gasto ni generación.
