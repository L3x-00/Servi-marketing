# Guiones del elenco narrativo

Acá se dejan los guiones que aporta Alex (o quien lleve la campaña). **El agente
no inventa guiones ni reescribe líneas por su cuenta**: lee el `.md`, comprueba
que la información necesaria esté, y si falta algo pregunta antes de producir.

Un guion puede estar en cualquier estado; el archivo manda. La producción
—voz, visemas, rostro, edición— recién empieza cuando el guion está marcado como
`aprobado` en su encabezado.

## Cómo nombrar el archivo

```
YYYY-MM-DD_slug-del-guion.md
```

Ejemplo: `2026-12-10_anuncio-se-fue-la-luz.md`.

Si el guion pertenece a una campaña que ya existe en `campaigns/`, usar el mismo
slug de la campaña para que se puedan cruzar.

## Encabezado recomendado

No es obligatorio, pero ahorra preguntas. Si falta, el agente deduce lo que
puede y pregunta el resto.

```markdown
---
id: anuncio-se-fue-la-luz
campana: 2026-12-08_reel_anuncio-narrativo-01
formato: vertical 1080x1920
duracion_objetivo: 30
fps: 30
personajes: [doris, rafa]
estado: borrador
---

# Se fue la luz

## Escena 1 — La llamada (0 s – 6 s)

**Doris:** ¿Aló? Rafa, se fue la luz en toda la casa.

**Rafa:** No te muevas, ya estoy yendo. Revisa si el breaker está abajo.
```

Reglas del cuerpo:

- Un bloque por escena, con el rango de tiempo estimado si lo hay.
- Cada línea empieza con el nombre del personaje en negrita y dos puntos.
- Las acotaciones van en cursiva o entre corchetes, nunca mezcladas con el
  diálogo: el texto que se sintetiza es solo lo que dice el personaje.
- Si una palabra se pronuncia distinto de como se escribe (marca, sigla,
  nombre propio), anotarla aparte: `<!-- pronunciar: Servi = SÉR-vi -->`.
- No hace falta indicar la voz ni la emoción del motor: salen del elenco
  (`config/voces-elenco.json`) y de la expresión del plano.

## Qué hace el agente con el archivo

1. Lee el guion y lo contrasta con las reglas del repo (`AGENTS.md`,
   `docs/MARCA_SERVI.md`, `docs/FUNCIONES_PUBLICITABLES.md`).
2. Marca en el propio archivo, o en un `review.md` de la campaña, cualquier
   línea que prometa precios, plazos, cobertura o que presente a un personaje
   sintético como proveedor real.
3. Sintetiza con las voces del elenco y deja el audio y los visemas en
   `storage/` (fuera de Git).
4. No publica nada. La publicación es una decisión aparte y explícita.

## Estado

Los guiones de esta carpeta son material de trabajo: se versionan en Git, pero
no se publican ni se envían a nadie por estar acá.
