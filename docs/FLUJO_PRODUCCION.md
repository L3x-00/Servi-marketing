# Flujo de producción

## Etapa 1 — Solicitud

Registrar:

- objetivo;
- plataforma;
- audiencia;
- formato;
- mensaje principal;
- CTA;
- fecha;
- presupuesto;
- assets disponibles.

## Etapa 2 — Hechos

Completar `facts.md`.

Solo los hechos marcados como confirmados pueden aparecer en la pieza.

## Etapa 3 — Assets

Registrar los assets seleccionados en `assets.csv`.

No usar archivos sin origen o autorización conocida.

## Etapa 4 — Brief

Definir:

- problema;
- audiencia;
- propuesta;
- tono;
- concepto;
- formato;
- restricciones.

## Etapa 5 — Guion y storyboard

Para video:

- duración;
- escenas;
- planos;
- acciones;
- texto;
- audio;
- CTA.

## Etapa 6 — Prompts

Crear prompts precisos y separados por escena.

Nunca solicitar al generador que recree el logo.

## Etapa 7 — Autorización

Antes de consumir créditos:

1. Mostrar configuración.
2. Mostrar número de generaciones.
3. Mostrar referencias.
4. Indicar consumo estimado si la herramienta lo informa.
5. Esperar autorización de Alex.

## Etapa 8 — Generación

Guardar originales sin sobrescribir.

Convención:

`tool_model_fecha_hora_variante.ext`

## Etapa 9 — Edición

Con Remotion (recomendado para video):

- sincronizar los assets oficiales (`npm run video:assets`);
- cargar textos aprobados y capturas reales en la plantilla `Servi-Reel-9x16`;
- revisar en Remotion Studio (`npm run video:studio`);
- renderizar el formato correspondiente (`npm run video:render`).

Con Canva (piezas estáticas o retoques puntuales):

- insertar logo oficial;
- insertar textos;
- usar capturas reales;
- adaptar formato;
- validar márgenes.

En ambos casos: el logo no se redibuja, la interfaz no se inventa y los textos salen de `facts.md`. Ver `docs/produccion/REMOTION.md`.

## Etapa 10 — Control de calidad

Completar `review.md`.

## Etapa 11 — Exportación

Guardar finales en:

`storage/exports/YYYY/MM/campaña/`

El render local con Remotion ya escribe en esa ruta y anota cada exportación en `reports/RENDER_LOG.md` con códec, tamaño, duración y SHA-256. Validar el MP4 con FFprobe antes de enviarlo a revisión.

## Etapa 12 — Publicación

Publicación manual por Alex.

## Etapa 13 — Métricas

Registrar resultados reales en `metrics.csv`.
