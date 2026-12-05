# Storyboard — P1-E “Tu talento merece ser visto · Pro”

Desglose plano por plano del quinto prototipo. Todos los valores están en frames a 30 fps; un frame = 0,0333 s. Composición: `Servi-P1-E-Talento-Pro`, 810 frames (27,00 s), 1080 × 1920.

Este documento describe lo que hay en el código. Para el detalle del rig y de las poses, ver `docs/produccion/RIG_2D.md`.

## Mapa de tiempo

| Acto | Entrada (frame) | Entrada (s) | Salida (s) | Duración | Entrada |
|---|---:|---:|---:|---:|---|
| 01 Gancho | 0 | 0,00 | 3,33 | 3,33 s | Sin transición: la pregunta está en el frame 0 |
| 02 Talento | 100 | 3,33 | 8,23 | 4,90 s | Barrido diagonal 18 frames |
| 03 Registro | 247 | 8,23 | 12,70 | 4,47 s | Barrido diagonal 18 frames |
| 04 Perfil | 381 | 12,70 | 17,23 | 4,53 s | Barrido diagonal 18 frames, borde ámbar |
| 05 Panel | 517 | 17,23 | 21,70 | 4,47 s | Barrido diagonal 18 frames |
| 06 Cierre | 651 | 21,70 | 27,00 | 5,30 s | Barrido diagonal 18 frames, borde ámbar |

`OVERLAP = 18` frames: el acto nuevo entra **antes** de que el anterior termine, y la banda de luz del barrido tapa la costura. Ningún corte deja dos titulares a medio dibujar.

## Plano por plano

### Plano 1 — La pregunta

| Campo | Detalle |
|---|---|
| Frames | 0–117 (0,00–3,90 s, con solape) |
| Fondo | Tinta cálida `#0F0C08 → #241A0E`, retícula al 7,5 %, marca de agua “oficio” recortada a la derecha, dos luces de estudio |
| Sujeto | Mateo (gasfitería), 760 px, `ground` 1850, plano medio centrado |
| Actuación | `poseTrack` de 9 poses: reposo → abre brazos (`present`) → mano al pecho → señala arriba (`pointUpRight`) → señala a la derecha (`pointRight`) → reposo |
| Texto | “¿Tienes un / oficio, una / profesión o / un negocio?” con tres subrayados dibujados a mano |
| Cámara | `zoom` 1,04 → 1,02 → 1,09, `x` −2 → −12, `y` 4 → 18, rotación −0,4° |
| Audio | `impact` 0,02 s; `foley-cloth` 0,58 s; dos `click` en 1,30 y 1,92 s; VO 1 desde 0,35 s |
| Riesgo controlado | Sin figurantes detrás: el brazo de Mateo nunca tapa una cara |

### Plano 2 — La luz sobre el oficio

| Campo | Detalle |
|---|---|
| Frames | 100–264 (3,33–8,80 s, con solape) |
| Fondo | Crema `#FAF7F2 → #EFE2CE`, retícula al 5 %, dos halos que respiran |
| Sujetos | Rosa (gastronomía), 820 px, `ground` 1840; carpintería 470 px y mecánica 390 px, apagados (`dim` 0,50 y 0,58) en un plano más lejano |
| Actuación | Rosa entra caminando (`walkCycle`), se detiene, levanta las manos y recibe el haz con la cabeza hacia arriba |
| Objeto de escena | Haz de luz nacido bajo la palabra “visibilidad”: cono con `blur` 30 px, máscara de degradado, pulso de 2,2 Hz y charco de luz en el piso |
| Texto | “Dale **visibilidad** / a tu talento.” + “Para quienes ofrecen servicios en Junín.” |
| Cámara | `zoom` 1,10 → 1,03 → 1,04 → 1,00; `y` −64 → 6; rotación 0,8° → −0,5° |
| Audio | `whoosh` 3,30 s; `shimmer` 4,02 s; `foley-cloth` 5,62 s; VO 2 desde 4,00 s |
| Riesgo controlado | Los figurantes quedan fuera del arco del gesto; el objeto de oficio se apaga (`prop: false`) para que no cuelgue hasta el piso |

### Plano 3 — El formulario real

| Campo | Detalle |
|---|---|
| Frames | 247–399 (8,23–13,30 s, con solape) |
| Fondo | Crema, franja naranja al borde izquierdo (marca de la retícula), teléfono inclinado en perspectiva `rotateY` |
| Sujeto | Camila (diseño), 660 px, cortada por el borde izquierdo como primer término; señala con el índice extendido |
| Actuación | Brazo a 118–145° con seguimiento de 6 frames; la mano acompaña cada salto de campo sin tocar el cristal |
| Objeto | Captura real `registro/03_registro_proveedor.jpg` en `DeviceFrame`, 440 × 904, con tres zonas resaltadas |
| Zonas | Especialidades (frames 0–30), descripción (30–58), fotos del trabajo (58–88) |
| Texto | “Presenta / tus servicios / en Servi.” + tres llamadas con subrayado activo |
| Cámara | `zoom` 1,00 → 1,13 → 1,02; `K = 440/623` para mapear las zonas de la captura al teléfono |
| Audio | `whoosh` 8,22 s; `tap-glass` 8,50 s; tres `click` en 9,20 / 10,14 / 11,12 s; `pop` 11,50 s; VO 3 desde 8,55 s |
| Riesgo controlado | El pulso de contacto vive en el borde del cristal, no sobre la mano: en plano frontal el contacto físico exacto es ambiguo y se evita |

### Plano 4 — El perfil

| Campo | Detalle |
|---|---|
| Frames | 381–535 (12,70–17,83 s, con solape) |
| Fondo | Tinta oscura `#0D0B08` con halo ámbar; el “04” en contorno se mueve en paralaje |
| Sujeto | Julio (carpintería), 620 px, `ground` 2010: entra desde la derecha y queda en primer término, cortado por el encuadre |
| Objeto | Captura real del perfil, 470 px, flotando con `rotateY` −14° → −8° y barrido de luz sobre el cristal |
| Actuación | Brazo a 46–74° con codo alto; la mano se apoya en el borde del teléfono |
| Texto | “Tu perfil también / **podría** / aparecer aquí.” + etiqueta “Perfil profesional” unida por una línea |
| Cámara | `zoom` 1,02 → 1,055 → 1,01; `x` −8 → 12; rotación −0,7° → 0,7° |
| Audio | `whoosh` 12,70 s; `shimmer` 13,30 s; `pop` 13,95 s; VO 4 desde 13,15 s |
| Riesgo controlado | Nombre y contacto del perfil llegan difuminados desde el catálogo de capturas |

### Plano 5 — El panel

| Campo | Detalle |
|---|---|
| Frames | 517–669 (17,23–22,30 s, con solape) |
| Fondo | Crema, reflejo naranja en el piso, dos halos |
| Sujeto | Mateo, 660 px, `ground` 1800: entra caminando, se planta y señala las métricas |
| Objeto | Captura real del panel en `DeviceFrame`, 384 × 790, inclinado `rotateY` −9° |
| Texto | “Gestiona tus / servicios / desde tu **panel**.” + insignia “Datos de demostración” y su nota, fijas arriba a la izquierda |
| Cámara | `zoom` 1,03 → 1,08 → 1,02; `x` −30 → 52 siguiendo el gesto |
| Audio | `whoosh` 17,22 s; `tap-glass` 17,60 s; `swipe` 19,20 s; VO 5 desde 17,55 s |
| Riesgo controlado | La insignia de demostración está visible desde el primer frame del acto, no aparece después |

### Plano 6 — El cierre

| Campo | Detalle |
|---|---|
| Frames | 651–809 (21,70–27,00 s) |
| Fondo | Crema `#FBF6EE` con halo que respira y retícula tenue |
| Marca | Logo oficial 230 px, centrado; sin recrear ni recolorear |
| Texto | “Tu talento / merece / **ser visto.**”; botón “Únete gratis”; “Disponible en Google Play”; “Servi · Junín” |
| Sujetos | Trío: Rosa 520 px (`ground` 1840), Camila 470 px (`ground` 1830), Mateo 545 px (`ground` 1860). Se toman de las manos; Mateo levanta el brazo |
| Actuación | Entrada en tres tiempos (44 frames), respiración desfasada, brazos que se encuentran en el centro |
| Cámara | `zoom` 1,03 → 1,00, `y` 10 → 0, sin paneo: el cierre no se mueve |
| Audio | `whoosh` 21,68 s; `riser` 22,06 s; `pop` en el botón 23,20 s; **`sting` 24,55 s**; `impact` 0,16 a 26,35 s |
| Riesgo controlado | Ningún objeto de oficio en el cierre: tapaban el CTA en P1-D |

## Continuidad entre planos

| Elemento | Regla |
|---|---|
| Personajes | Mismo vestuario y paleta que P1-D; sin nombres ni negocios en pantalla |
| Capturas | Los mismos diez derivados saneados de P1-D; originales intactos |
| Titulares | Siempre arriba a la izquierda, fuera del `Camera`, para que el zoom no recorte el margen |
| Contador | `01`–`05` en la barra superior; el cierre no lleva contador |
| Luz | Cálida en todo el anuncio; el acto 4 invierte a fondo oscuro para que el perfil brille |
| Sonido | Cada acto entra con `whoosh` y cada gesto importante tiene su efecto |

## Verificación

Los stills de control se extraen **del MP4 final**, no del Studio. Puntos de control: 0,6 s, 2,6 s, 3,3 s, 5,8 s, 7,7 s, 9,6 s, 11,5 s, 13,2 s, 15,0 s, 17,0 s, 18,6 s, 20,6 s, 22,4 s, 24,2 s y 26,6 s.
