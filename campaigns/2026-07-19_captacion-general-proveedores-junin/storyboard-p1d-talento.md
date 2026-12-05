# Storyboard — P1-D “Tu talento merece ser visto”

Desglose plano por plano del cuarto prototipo. Todos los valores están en frames a 30 fps; un frame = 0,0333 s. Composición: `Servi-P1-D-Talento`, 840 frames (28,10 s), 1080 × 1920.

## Mapa de tiempo

| Acto | Entrada (frame) | Entrada (s) | Salida (s) | Duración | Cortina |
|---|---:|---:|---:|---:|---|
| 01 Planteamiento | 0 | 0,00 | 3,73 | 3,73 s | Sin cortina (entra directo) |
| 02 Oficios | 112 | 3,73 | 7,53 | 3,80 s | Baja desde arriba |
| 03 Registro | 226 | 7,53 | 12,67 | 5,13 s | Sube desde abajo |
| 04 Perfil | 380 | 12,67 | 17,33 | 4,67 s | Sube desde abajo |
| 05 Panel | 520 | 17,33 | 23,00 | 5,67 s | Sube desde abajo |
| 06 Cierre | 690 | 23,00 | 28,00 | 5,00 s | Crema, sube desde abajo |

Cada corte llega 26 frames antes de que la escena anterior termine (`OVERLAP = 26`): la cortina ya está en movimiento cuando la escena nueva entra, así no hay un frame con dos titulares a medio dibujar.

La columna “Cortina” indica por dónde entra el paño: “baja desde arriba” o “sube desde abajo”. La cortina es opaca, tapa la costura y deja un filo de color en el borde de avance. El primer acto no lleva cortina para que el gancho esté en el frame 0; el cierre usa una cortina crema para no romper el fondo claro.

## Plano por plano

### Plano 1 — Pregunta

| Campo | Detalle |
|---|---|
| Frames | 0–138 (0,00–4,60 s, con solape) |
| Fondo | Tinta cálida `#0D0B08` con retícula tenue y halo naranja |
| Sujeto | Gasfitero estilizado, 700 px, a la derecha, media sonrisa, llave inglesa al costado |
| Texto | “¿Tienes un / oficio, una / profesión o / un negocio?”; palabras clave en naranja |
| Cámara | Acercamiento lento; respiración y parpadeo del personaje |
| Entradas | Titular por líneas (RevealLine), antetítulo `Planteamiento` |
| Audio | `impact` en el frame 2; música; VO 1 en 0,50 s |
| Transición de salida | Cortina tinta que baja desde arriba con filo naranja |

### Plano 2 — Seis oficios

| Campo | Detalle |
|---|---|
| Frames | 112–252 (3,73–8,40 s, con solape) |
| Fondo | Tinta cálida, retícula, halo |
| Texto | “Dale visibilidad / a tu talento.” (segunda línea en naranja) + “Para quienes ofrecen servicios en Junín.” |
| Sujetos | Seis tarjetas de 286 × 512, dos filas de tres, personaje de 252 px cada una |
| Orden | Gasfitería · Gastronomía · Carpintería · Diseño · Mecánica · Belleza |
| Animación | Cada tarjeta entra con resorte y `pop` escalonado (1 pop cada 5 frames desde 4,07 s); Rosa saluda, el resto respira |
| Cámara | Sin zoom: la composición respira con el movimiento interno |
| Audio | `whoosh` en 3,72 s; 6 `pop`; VO 2 en 3,30 s y VO 3 en 7,90 s |
| Transición de salida | Cortina tinta que sube desde abajo |

### Plano 3 — Formulario real

| Campo | Detalle |
|---|---|
| Frames | 226–406 (7,53–13,53 s, con solape) |
| Fondo | Crema `#FAF7F2`, retícula suave |
| Sujeto | Teléfono con `registro_proveedor.png` (captura real, 623 × 1280) |
| Encuadre | Teléfono entra desde abajo (top 700) y sube; zoom máx. 1,22 con desplazamiento de −150 px |
| Foco | Contorno naranja + velo sobre el resto de la pantalla |
| Zonas | Especialidades 0–1,7 s · Tu descripción 1,7–2,9 s · Fotos de tu trabajo 2,9–4,2 s |
| Texto | “Presenta / tus servicios / en Servi.” + tres llamadas al costado + pie “Crea tu perfil en Servi.” |
| Audio | Tres `ui-tap` (9,25 / 10,45 / 11,72 s); VO 3 |
| Transición de salida | Cortina tinta que sube desde abajo |

### Plano 4 — “Tu perfil también podría aparecer aquí”

| Campo | Detalle |
|---|---|
| Frames | 380–546 (12,67–18,20 s, con solape) |
| Fondo | Degradado tinta cálida con dos halos (naranja 0,3 / ámbar 0,16) |
| Sujeto A | Tarjeta de búsqueda del cliente, 480 px, rotada −5°, segundo plano |
| Sujeto B | Perfil profesional, 420 px, borde naranja de 4 px, anillo exterior de 10 px y pulso de 0,6 % |
| Etiqueta | “Perfil profesional” sobre la tarjeta (aparece en 40–52 frames del acto) |
| Texto | “Tu perfil también / podría / aparecer aquí.” (“podría” en ámbar) |
| Cámara | Sin zoom; las dos tarjetas se acomodan con resortes desfasados |
| Audio | `whoosh` en 12,65 s y `pop` en 14,0 s; VO 4 |
| Transición de salida | Cortina que sube desde abajo |

### Plano 5 — Panel y estadísticas

| Campo | Detalle |
|---|---|
| Frames | 520–716 (17,33–23,87 s, con solape) |
| Fondo | Crema con halo naranja |
| Sujetos | Dos teléfonos: panel (izquierda, −2°) y estadísticas (derecha, +2,4°) |
| Recorte | `{x: 22, y: 90, width: 831, height: 1708}` en ambas capturas: quita el aviso “Plan Estándar activo” |
| Saneado | En el panel se difumina la línea “Consultar precio” (cotizaciones no publicitables) |
| Cámara | Zoom 1 → 1,14 sobre la columna de métricas (frames 30–58 del acto) y regreso (118–150); paneo vertical 0 → −68 → 0 |
| Texto | “Gestiona tus / servicios / desde tu panel.” (“servicios” en naranja) |
| Marca | Cápsula **“Datos de demostración”** + nota “Las cifras de estas pantallas son de demostración.” |
| Pie | “Servicios publicados en tu perfil.” |
| Audio | `whoosh` en 17,32 s, `swipe` en 18,4 s; VO 5 |
| Transición de salida | Cortina crema que sube desde abajo |

### Plano 6 — Cierre

| Campo | Detalle |
|---|---|
| Frames | 690–840 (23,00–28,00 s) |
| Fondo | Crema `#FBF6EE → #F4E9D9` con halo naranja que pulsa a 1,1 Hz |
| Sujetos | Dos personajes recortados por los bordes inferiores (gastronomía a la izquierda, diseño a la derecha), sin objeto de oficio |
| Logo | Oficial, 216 px, arriba (top 296) |
| Texto | “Tu talento / merece / ser visto.” a 108 px; “ser visto” en naranja. Botón “Únete gratis”. Pie: “Disponible en Google Play” y “Servi · Junín” |
| Entradas | Líneas en frames 8/14/20; CTA en 52; tienda en 64; firma en 70 |
| Audio | `whoosh` en 22,95 s; `chime` en 24,75 s; `impact` de apoyo en 25,0 s; VO 6 en 23,20 s |
| Transición de entrada | Cortina crema que sube: tapa el panel y descubre el cierre desde abajo en 14 frames |
| Cierre | Fundido no: la pieza termina con el último frame sostenido para que el loop de la plataforma corte limpio |

## Capas y profundidad

Cada escena se arma en este orden, de atrás hacia adelante:

1. Fondo (degradado o tinta plana).
2. Retícula (`GridBackdrop`) al 4–8 % de opacidad.
3. Halos de color (`Glow`) con desenfoque de 140–170 px.
4. Tarjetas y teléfonos del plano medio.
5. Personajes.
6. Texto y antetítulo.
7. Marca de demostración y pie.
8. Cortina de transición.

El parallax es modesto a propósito: las tarjetas se mueven 70–190 px contra el fondo, no más, para que el texto siga siendo el protagonista. No hay cámara 3D ni perspectiva forzada en el texto.

## Movimiento

| Recurso | Uso |
|---|---|
| `springProgress` preset `soft` | Entradas de tarjetas y teléfonos |
| `springProgress` preset `snappy` | Botón del CTA |
| `RevealLine` | Titulares: suben desde detrás de una máscara, 8–12 frames |
| `keyframes` + `EASE_IN_OUT` | Zoom y paneo del panel |
| `range` + `EASE_OUT` | Aparición de pies, etiquetas y reglas |
| Respiración / parpadeo | Personajes, con `seed` distinto por personaje |

Nada usa `Math.random()` ni estado: cada frame se puede renderizar aislado y el resultado es idéntico.

## Márgenes y seguridad

- Laterales: 64 px.
- Barra superior: top 96 px con logo de 132 px y antetítulo.
- Pie de escena: 148 px desde abajo.
- Cierre: CTA a top 1064, tienda a 1210, firma a 1294.
- Zona inferior de 250 px libre de texto esencial, para que la UI de Reels/TikTok no tape el CTA.
- Ningún texto queda a menos de 64 px del borde.

## Qué no hay en el storyboard

- No hay interfaz inventada: las tres pantallas son capturas reales saneadas.
- No hay testimonios, nombres, precios, reseñas ni cifras reales.
- No hay Ofi: no existe un asset oficial aislado (ver `docs/produccion/PERSONAJES.md`).
- No hay música ni imagen generada con IA. Todo el audio es síntesis propia y la locución es TTS local.
