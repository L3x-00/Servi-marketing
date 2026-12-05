# Conceptos audiovisuales — P1 Captación general de proveedores (Junín)

Prototipos construidos con Remotion dentro del repositorio. **Nada fue generado con IA externa, no se consumieron créditos.** Los conceptos A, B y C no tienen audio: todo el material visual proviene de capturas reales de Servi y del logo oficial. El cuarto concepto (D) suma música, locución y efectos, y se documenta en sus propios archivos.

- Formato: vertical 9:16, 1080 × 1920, 30 fps, H.264, sin audio.
- Presupuesto: **$0.00**.
- Textos: solo `brand/approved-messages.md`, `facts.md` (hechos CONFIRMADO) y el patrón del `brief.md`.
- Captura usada: `storage/assets/app/screenshots/web_registro_proveedor2.jpg` (formulario real de "Crear Perfil Profesional"), recortada por encuadre. El original no se modifica.

| Concepto | ID en Remotion | Duración | Frames |
|---|---|---|---|
| A — Índice | `Servi-P1-A-Indice` | 20,8 s | 624 |
| B — Ruta | `Servi-P1-B-Ruta` | 22,0 s | 660 |
| C — Vitrina | `Servi-P1-C-Vitrina` | 21,0 s | 630 |
| D — Talento | `Servi-P1-D-Talento` | 28,1 s | 840 |

Exportaciones validadas con FFprobe en `storage/exports/2026/12/2026-07-19_captacion-general-proveedores-junin/`.

---

## Concepto A — "Índice"

### Narrativa

Servi se presenta como el índice donde cada oficio de Junín tiene una entrada. La pieza abre como una página editorial: un titular grande, una lista de especialidades que se completa sola y, debajo, la constatación de que esa lista ya existe dentro de la plataforma. El recorrido va de lo general (tu trabajo) a lo concreto (el formulario real de registro) y cierra con la invitación.

### Dirección de arte

- **Paleta**: crema `#FAF7F2` con tinta cálida `#0D0B08` y naranja Servi `#FB6103`. Un solo bloque oscuro como "interior" de la plataforma.
- **Tipografía**: display geométrica en pesos 600 y 400, interletrado negativo en titulares, versalitas espaciadas para metadatos. Cuerpo en la fuente de texto de la marca.
- **Retícula**: margen fijo de 72 px, filete horizontal bajo el encabezado, líneas punteadas como pliegos de índice, numeración monoespaciada.
- **Textura**: grano sutil y viñeta cálida. Nada de degradados llamativos ni de ilustraciones.
- **Lo que evita**: diapositivas centradas, plantillas de "personas trabajando", iconos genéricos.

### Gancho

Primer segundo: logo Servi arriba a la izquierda y el titular **"Tu trabajo merece visibilidad."** subiendo por líneas desde una máscara. El espectador ve la marca y la promesa antes de poder hacer scroll.

### Guion y tiempos

| t | Bloque | Qué se ve |
|---|---|---|
| 0,00 | Apertura | Logo Servi y filete de encabezado. Titular de tres líneas (la tercera en naranja). |
| 1,05 | Bajada | "Para quienes ofrecen servicios en Junín." |
| 1,53 | Índice | Cinco filas de especialidades se descubren con clip-path y líneas punteadas. |
| 4,00 | Deriva | La página sube lentamente; la lista queda respirando. |
| 7,20 | Barrido | Cortina oscura baja con filete naranja. Entra "En Servi" y el titular de cuatro líneas. |
| 9,10 | Plataforma | El teléfono con el formulario real entra con spring; el titular se reduce y sube. |
| 10,10 | Recorrido | Scroll interno del formulario, brillo diagonal y tres etiquetas: Especialidades · Tu descripción · Fotos de tu trabajo. |
| 11,10 | Microcopy | "Crea tu perfil y presenta tus servicios." |
| 13,80 | Paso a paso | "Tu perfil, paso a paso" con la captura completa y tres anotaciones. |
| 16,40 | Salida | La captura se retira hacia arriba. |
| 17,10 | Cierre | Logo, "Crea tu perfil en Servi." y botón "Únete gratis". |
| 19,50 | Firma | "Servi · Junín". |

### Animaciones

- Titulares: `KineticText` con revelado por línea (máscara + spring `soft`).
- Lista: clip-path por fila, resorte con retardo escalonado y línea punteada que se dibuja.
- Barrido entre bloques: `SectionReveal` con `clip-path: inset()` calculado por frame y filete de acento en el borde del avance.
- Teléfono: entrada con spring `calm` (traslación + rotación), scroll interno por `translateY`, brillo diagonal (`linear-gradient` desplazado).
- Etiquetas: líneas guía que crecen y texto que aparece desde el margen.
- Deriva final: desplazamiento continuo de 0,085 px por frame para que ningún fotograma quede congelado.

### Storyboard

1. **0–1,5 s** — Plano editorial crema. Titular en tres líneas, la palabra "visibilidad." en naranja.
2. **1,5–4 s** — La lista se llena de arriba abajo. Cada fila entra recortada desde la izquierda.
3. **4–7,2 s** — Plano sostenido con deriva vertical mínima.
4. **7,2–9,1 s** — Barrido oscuro; el titular cambia a "Tu servicio también tiene un lugar en Servi."
5. **9,1–13,8 s** — El teléfono ocupa el centro, el formulario se recorre y se etiqueta.
6. **13,8–16,4 s** — Captura completa del formulario con tres marcas.
7. **16,4–20,8 s** — End card crema con logo, titular, botón y firma.

---

## Concepto B — "Ruta"

### Narrativa

La pieza trata la plataforma como un recorrido. Una línea naranja atraviesa la pantalla y va encendiendo oficios como paradas: gasfitería, gastronomía, diseño, electricidad. La ruta no es un mapa geográfico: es la trayectoria de un proveedor que entra, se registra y aparece. Termina en la pantalla del formulario y en el cierre de marca.

### Dirección de arte

- **Paleta**: oscuro cálido `#0D0B08` / `#16110B`, naranja y ámbar como única fuente de luz, un cierre en crema para descansar la vista.
- **Tipografía**: titular display de cuatro líneas a 110 px, etiquetas de nodo en versalitas espaciadas, marquesina inferior con tipografía de contorno (solo trazo).
- **Profundidad**: dos halos desenfocados (naranja y ámbar), retícula de puntos al 10 % y grano. La ruta tiene una sombra que la despega del fondo.
- **Lo que evita**: mapas reales, iconos de oficios, personas, stock de ciudad.

### Gancho

El titular **"Tu servicio también tiene un lugar en Servi."** aparece desde el primer frame; a los 0,9 s la ruta ya está dibujándose hacia abajo. El ojo sigue la línea porque es el único elemento en movimiento.

### Guion y tiempos

| t | Bloque | Qué se ve |
|---|---|---|
| 0,00 | Apertura | Logo, antetítulo "Plataforma local" y titular de cuatro líneas. |
| 0,87 | Ruta | La línea naranja se dibuja de arriba abajo y enciende cuatro nodos con su etiqueta. |
| 5,80 | Marquesina | Franja inferior con especialidades en tipografía de contorno. |
| 9,40 | Barrido | Cortina oscura con filete naranja; entra "En Servi". |
| 9,60 | Plataforma | Titular "Crea tu perfil y presenta tus servicios." y el teléfono subiendo. |
| 11,60 | Recorrido | Scroll del formulario, brillo diagonal y tres chips: Especialidades · Tu descripción · Fotos de tu trabajo. |
| 12,70 | Microcopy | "Todo desde el registro de proveedores." |
| 17,00 | Cierre | Fondo crema, logo, "Haz visible lo que sabes hacer." |
| 18,20 | Apoyo | "Crea tu perfil en Servi." |
| 19,00 | CTA | Botón "Únete gratis". |
| 19,80 | Firma | "Servi · Junín" y "Disponible en Google Play". |

### Animaciones

- `RoutePath`: trazo SVG con `stroke-dasharray`/`stroke-dashoffset` por frame, sombra paralela y nodos que escalan al alcanzar el punto de la curva.
- Chips: entrada con spring corto, desplazamiento escalonado.
- Marquesina: desplazamiento continuo calculado por frame (sin CSS), texto con `-webkit-text-stroke`.
- Barrido: `SectionReveal` con filete naranja de 6 px en el borde.
- Teléfono: entra con spring `calm`, `translateY` + `rotate`, opacidad en rampa; scroll interno y brillo.
- Fondos: halos con `filter: blur()` que se desplazan con el corte para dar parallax.

### Storyboard

1. **0–0,9 s** — Negro cálido, titular completo, antetítulo con línea naranja.
2. **0,9–5,8 s** — La ruta se dibuja en S; cada nodo se enciende y etiqueta al ser alcanzado.
3. **5,8–9,4 s** — Plano sostenido con marquesina de especialidades al pie.
4. **9,4–11,6 s** — Barrido a la sección de plataforma; el titular se reduce y el teléfono sube.
5. **11,6–17,0 s** — Formulario en el teléfono con scroll, brillo y chips.
6. **17,0–22,0 s** — End card crema con logo, titular, botón y firma.

---

## Concepto C — "Vitrina"

### Narrativa

El concepto más comercial: el perfil del proveedor es una vitrina. Tres fichas con recortes reales del formulario se acomodan como piezas de exhibición, una cinta con oficios cruza la pantalla y luego todo se convierte en un catálogo numerado sobre naranja. Cierra con la ficha ganadora y el botón.

### Dirección de arte

- **Paleta**: crema, naranja pleno `#FB6103` → ámbar `#FEA521`, tinta cálida. Es el concepto con más color.
- **Tipografía**: titulares de 158 px en dos líneas, títulos de catálogo en mayúsculas a 74 px, numeración monoespaciada 01/02/03.
- **Composición**: fichas rotadas (−7°, 6°, −2°) con sombra profunda, cinta inclinada a −3,5°, retícula visible al 8-10 %.
- **Lo que evita**: collage desordenado, mockups de teléfono genéricos, stickers.

### Gancho

**"Tu trabajo en vitrina."** a 158 px en el primer frame; a los 0,73 s las fichas ya están entrando desde abajo y a los 1,7 s la cinta cruza. Es el arranque más rápido de los tres.

### Guion y tiempos

| t | Bloque | Qué se ve |
|---|---|---|
| 0,00 | Apertura | Titular de dos líneas, la segunda en naranja. |
| 0,73 | Fichas | Tres fichas reales del formulario entran rotadas con parallax. |
| 1,10 | Bajada | "Para quienes ofrecen servicios en Junín." |
| 1,35 | Encabezado | "Las piezas de tu perfil" + 01 — 03. |
| 1,73 | Cinta | Cinta negra inclinada con oficios en blanco y naranja. |
| 9,00 | Catálogo | Barrido a naranja: 01 Especialidades, 02 Tu descripción, 03 Fotos de tu trabajo, cada una con su recorte. |
| 11,60 | Remate | "Haz visible lo que sabes hacer." |
| 12,30 | Pie | "Todo desde el registro de proveedores." |
| 16,00 | Cierre | End card crema: "Crea tu perfil en Servi." |
| 16,50 | Ficha | La ficha de fotos entra inclinada a la derecha. |
| 17,60 | CTA | Botón "Únete gratis". |
| 18,10 | Firma | "Disponible en Google Play", "Servi · Junín", "03 / 03". |

### Animaciones

- Fichas: spring `soft` con rotación y escala, deriva de parallax diferenciada (−12, −20, −30 px) para separar planos.
- Cinta: revelado por `clip-path: inset()` de izquierda a derecha y marquesina continua.
- Catálogo: filas que entran desplazadas 90 px con spring, filete superior que se dibuja y miniatura que escala desde 0,88.
- Barrido: `SectionReveal` con `direction="down"`.
- End card: ficha con spring, titular por líneas y botón con spring `snappy`.

### Storyboard

1. **0–1,7 s** — Titular sobre crema; tres fichas entran y se acomodan en abanico.
2. **1,7–4 s** — Cinta negra cruza la parte baja con los oficios.
3. **4–9 s** — Plano sostenido con parallax leve de las fichas.
4. **9–12,3 s** — Barrido a naranja; catálogo 01/02/03 con recortes reales.
5. **12,3–16 s** — Remate tipográfico y pie.
6. **16–21 s** — End card crema con ficha, titular, CTA y firma.

---

## Escenas candidatas a generación con MiniMax

Ninguna se generó. Se listan solo como mejora posible **después** de que Alex elija el concepto, y cada una requiere autorización expresa con costo estimado.

| Concepto | Escena | Qué aportaría | Por qué vale una generación |
|---|---|---|---|
| A | Fondo del bloque oscuro (7,2–13,8 s) | Textura de taller con luz cálida, muy desenfocada, sin personas legibles | El bloque oscuro es el más plano de la pieza; una textura real daría profundidad sin competir con el texto. |
| B | Cabecera del bloque de ruta (0–5,8 s) | Atmósfera de ciudad al atardecer, desenfocada, solo luz y siluetas | Reforzaría la idea de "Junín" sin afirmar cobertura ni mostrar lugares reconocibles. |
| C | Fondo del catálogo naranja (9–16 s) | Tela o papel con pliegues iluminados | Aportaría materia a una sección que hoy es color plano. |

Criterio aplicado: se propone IA solo donde el motion graphics ya funciona y falta **materia**, nunca donde falta información ni donde se podría insinuar una persona o un local real.

---

## Concepto D — "Tu talento merece ser visto"

El cuarto prototipo: 28,10 s, con seis personajes de oficio, música original, locución local y efectos. Recorre oficio → visibilidad → servicios en Servi → "tu perfil también podría aparecer aquí" → panel → registro. Usa diez capturas saneadas de la app y marca el panel y las estadísticas como datos de demostración.

- Guion y locución: `guion-p1d-talento.md` (en esta misma carpeta).
- Storyboard plano por plano: `storyboard-p1d-talento.md`.
- Personajes: `docs/produccion/PERSONAJES.md`.
- Audio: `docs/produccion/AUDIO.md`.
- Capturas: `docs/produccion/CAPTURAS_APP_CATALOGO.md`.
- Informe de implementación: `reports/2026-12-02_p1d-talento-implementacion.md`.

Exportación:

```bash
node scripts/render-video.mjs --id Servi-P1-D-Talento \
  --campaign 2026-07-19_captacion-general-proveedores-junin --normalize
```

---

## Cómo verlas en Remotion Studio

```bash
cd D:\servi-marketing
node node_modules/@remotion/cli/remotion-cli.js studio
```

En el panel izquierdo, bajo la carpeta de composiciones, elegir:

- `Servi-P1-A-Indice`
- `Servi-P1-B-Ruta`
- `Servi-P1-C-Vitrina`
- `Servi-P1-D-Talento`

Las cuatro comparten 1080 × 1920 y 30 fps. La barra de tiempo muestra los frames; el reproductor respeta las animaciones por frame.

Para volver a exportar sin consumir créditos:

```bash
node scripts/render-video.mjs --id Servi-P1-A-Indice --campaign 2026-07-19_captacion-general-proveedores-junin
node scripts/render-video.mjs --id Servi-P1-B-Ruta --campaign 2026-07-19_captacion-general-proveedores-junin
node scripts/render-video.mjs --id Servi-P1-C-Vitrina --campaign 2026-07-19_captacion-general-proveedores-junin
node scripts/render-video.mjs --id Servi-P1-D-Talento --campaign 2026-07-19_captacion-general-proveedores-junin --normalize
```

---

## Estado y límites

- Los cuatro conceptos están completos y renderizados; **no hay concepto elegido**.
- A, B y C se hicieron con una sola captura apta. D amplió el material: once capturas revisadas, diez copias saneadas y dos descartadas por identidad de terceros.
- No se usó el Clip B (`REJECTED_CREATIVE_TEST`) ni material de IA.
- Solo D tiene música y locución; A, B y C sostienen el ritmo con cortes y movimiento.
