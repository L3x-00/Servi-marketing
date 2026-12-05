# Plan de producción — Reel P1 con Flovia / MiniMax

Estado: `AWAITING_ALEX_AUTHORIZATION`. No se generó ningún clip.
Presupuesto autorizado: **$0.00**. Solo cuota gratuita de Flovia.

## 1. Diagnóstico de la campaña existente

La campaña P1 está documentalmente completa en su versión de preproducción, pero
fue diseñada como **imagen inicial + armado en edición**, no como producción de
video generado.

Lo que ya sirve:

- `facts.md` con hechos `CONFIRMADO` y una lista sólida de afirmaciones
  prohibidas.
- `brief.md` con problema, propuesta comprobable, mensaje y restricciones.
- `script.md` y `storyboard.md` con estructura de 15 s en cuatro escenas y textos
  por bloque.
- `prompts.md` con direcciones de arte, cámara, luz y restricciones negativas.
- Assets reales aprobados para edición: logo `brand_logo_main` y captura
  `web_provider_register_2`.
- `generation-review.md` con la autorización de revisión de configuración del
  2026-07-29 y la regla de una sola variante.

Brechas frente a una producción de video con MiniMax:

| Brecha | Efecto | Resolución |
|---|---|---|
| La pieza planificada es una imagen con ChatGPT Images | No hay prompts de video ni parámetros de clip | Se añaden `prompts-minimax.md` y este plan |
| Escena 1 pide "4 a 6 personas en una composición" | En video se lee como pose grupal y MiniMax deriva con varios sujetos | Se convierte en viñetas secuenciales de un sujeto |
| Sin plan de continuidad | El video se genera solo desde texto; los personajes no pueden repetirse | Continuidad por lenguaje de cámara, luz y montaje |
| Sin plan de audio | MiniMax Speech no tiene voz en español | Música + foley; voz real opcional |
| Sin registro de `operation_id` | Riesgo de regenerar y consumir dos veces | Log extendido y protocolo de idempotencia |
| Herramienta marcada como bloqueada (Higgsfield) | No aplica a este proveedor | Flovia se registra como proveedor separado |

No se modificó ni se descartó ninguno de esos documentos: el plan anterior queda
como referencia histórica.

## 2. Adaptaciones realizadas

En el sistema:

- `config/flovia.yaml`: registro del proveedor (modelos, límites, presupuesto,
  cuota, almacenamiento, registro y reglas de autorización).
- `docs/produccion/FLOVIA_MINIMAX.md`: documento operativo del proveedor.
- `templates/scenes/minimax-prompt.template.md`: plantilla de prompt por escena.
- `scripts/flovia-readiness.mjs` + `npm run production:flovia-readiness`:
  auditoría previa que no consume cuota.
- `storage/generations/flovia/`: destino de originales, con convención de nombres.
- `generation-log.csv`: columnas nuevas (`operation_id`, `parameters`,
  `lookup_id`, `original_file`, `free_window_pct_after`, `bought_usd`).
- `campaign.yaml`: bloque `generation_providers` sin borrar las claves previas.

Lo que **no** cambia:

- Higgsfield sigue configurado y bloqueado para esta campaña.
- Logo, captura real, textos y CTA siguen siendo de edición manual.
- Clasificación: clips `SYNTHETIC`, pieza final `MIXED`.

## 3. Concepto creativo

Se conserva el concepto y el patrón de campaña:

- Patrón: `Tu trabajo merece visibilidad`.
- Concepto: `Tu servicio también puede estar en Servi`.

Dispositivo de dirección, nuevo y adaptado al medio: **el gesto antes del
nombre**. Cada viñeta empieza en las manos que hacen el oficio y termina en el
rostro que levanta la mirada. El corte ocurre en ese instante.

Ese dispositivo resuelve el problema central del video generado desde texto: no
se puede mantener la identidad de una persona entre clips, pero sí se puede
mantener un **ritmo visual**: manos → rostro → corte. El espectador percibe una
sola película, aunque cada clip tenga un protagonista distinto, que es
exactamente el mensaje: distintos oficios, un mismo lugar.

Tono: documental publicitario, no spot aspiracional. Cámara cerca, luz real, piel
real, herramientas gastadas. Nada de brillos, drones ni slow motion decorativo.

## 4. Guion completo

Duración total: 15 s. Vertical 9:16.

| Tiempo | Imagen | Texto en pantalla | Audio |
|---|---|---|---|
| 0.0 – 4.0 | S1 · Manos de un gasfitero aprietan una válvula; levanta la mirada | "Tu servicio también puede estar en Servi" (0.4 – 3.8) | Música cálida entra; foley de llave y agua |
| 4.0 – 8.0 | S2 · Cocinera saltea en wok; vapor y llama; prueba y sonríe | "Oficios, profesionales y negocios" (4.2 – 7.8) | Música sube; foley de sartén |
| 8.0 – 11.0 | S3 · Profesional revisa un plano; lo enrolla y levanta la mirada | "Presenta tus servicios en Junín" (8.2 – 10.8) | Música sostenida; ambiente de oficina |
| 11.0 – 15.0 | S4 · Edición: captura real de registro, luego logo y CTA | "Crea tu perfil en Servi" (11.6 – 15.0) · "Únete gratis" (12.6 – 15.0) | Música resuelve; silencio breve en el CTA |

Narración: **sin voz en off** en la versión 1. MiniMax Speech 2.8 solo ofrece
voces fijas en inglés y japonés, y una voz sintética en inglés contradice el
tono local. Si Alex quiere voz, se graba con voz real o se evalúa otro proveedor
con autorización aparte.

Texto completo de la pieza (idéntico al de `copies.md`, sin cambios):

- Hook: "Tu servicio también puede estar en Servi".
- Variedad: "Oficios, profesionales y negocios".
- Oportunidad: "Presenta tus servicios en Junín".
- CTA: "Crea tu perfil en Servi" / "Únete gratis".

## 5. Storyboard detallado por escena

### S1 — El oficio · gasfitero (clip A)

- Duración: 4 s.
- Sujeto: hombre peruano de ~50 años, manos curtidas, camisa de trabajo azul
  gastada, cinturón de herramientas. Sin uniforme corporativo.
- Primer fotograma: las manos ya están trabajando sobre una válvula de latón bajo
  un lavadero de acero.
- Acción: giro final con llave ajustable, exhalación, se limpia el sudor con la
  muñeca, levanta la mirada.
- Cámara: dolly-in lento de plano medio a primer plano medio, altura de ojos,
  35 mm.
- Luz: luz de tarde por ventana lateral + bombilla cálida.
- Emoción: orgullo tranquilo, sin sonrisa publicitaria.
- Continuidad: abre en manos, cierra en rostro. El corte hacia S2 cae en el
  parpadeo.

### S2 — La cocina · negocio gastronómico (clip B)

- Duración: 4 s.
- Sujeto: mujer peruana de ~38 años, cabello recogido, delantal blanco sobre
  polo oscuro.
- Primer fotograma: el wok ya está al fuego con papa y cebolla.
- Acción: salteado, vapor y lengua de fuego, prueba con cuchara de palo, cierra
  los ojos un instante, levanta la mirada.
- Cámara: dolly lateral lento hacia la derecha, 50 mm.
- Luz: tungsteno cálido de cocina + luz fría de puerta al fondo, contraluz en el
  vapor.
- Emoción: satisfacción de oficio, no euforia.
- Continuidad: mismo tamaño de plano final que S1 para encadenar el corte.

### S3 — El criterio · profesional (clip C)

- Duración: 4 s (se usan 3 s).
- Sujeto: mujer peruana de ~30 años, lentes finos, camisa celeste, oficina
  pequeña.
- Primer fotograma: inclinada sobre un plano impreso, deslizando una regla.
- Acción: enrolla el plano, lo guarda bajo el brazo, se endereza, levanta la
  cabeza.
- Cámara: rack focus del papel al rostro con push-in leve, 50 mm.
- Luz: luz de ventana difusa, balance neutro-cálido.
- Emoción: concentración que se convierte en apertura.
- Continuidad: es la tercera variante del mismo gesto (manos → rostro), con
  menor movimiento de cámara para preparar el cierre.

### S4 — La oportunidad · cierre de marca (sin generación)

- Duración: 4 s.
- Material: captura real `web_registro_proveedor2.jpg` (11.3 – 13.6) sobre
  tarjeta crema `#FAF7F2`, luego logo oficial `Servi-logo-sin-fondo.png`.
- Texto: CTA principal y secundario.
- Prohibido: inventar campos, marcos de teléfono, notificaciones o badges.
- Decisión 2026-12-01: el perfil se representa **solo** con la captura real de la
  app. Sin nombres, teléfonos, direcciones ni placas con datos inventados.

## 6. Prompts optimizados para MiniMax

Los textos completos, listos para copiar, están en `prompts-minimax.md`. Criterios
aplicados:

- Inglés para el modelo, con vocabulario de cine (dolly, rack focus, 35 mm).
- Un solo movimiento de cámara por clip.
- Fotograma inicial descrito en acción, no en reposo: evita el arranque estático
  típico de la generación desde texto.
- Fotograma final descrito como beat emocional, para tener un punto de corte
  limpio.
- Rasgos peruanos explícitos y texturas reales (poros, sudor, polvo, metal
  gastado) para alejarse del look genérico.
- Bloque de restricciones negativas repetido en cada prompt: sin texto, sin
  logos, sin interfaz, sin teléfonos, sin insignias, sin números.
- Sin nombres, negocios, direcciones ni placas: no se puede inventar identidad.

## 7. Duración de cada clip

| Clip | Duración generada | Uso en el corte |
|---|---|---|
| A | 4 s | 4.0 s |
| B | 4 s | 4.0 s |
| C | 4 s | 3.0 s |
| S4 | — | 4.0 s (edición) |
| **Total** | **12 s de video generado** | **15 s** |

MiniMax solo admite 4, 6 u 8 s. Se elige 4 s en los tres clips porque permite
tres viñetas distintas con el menor costo por clip y el menor riesgo de deriva; 6
u 8 s se reservan para una versión de 30 s.

## 8. Configuración técnica

| Parámetro | Valor |
|---|---|
| Herramienta | `flovia_minimax_video` |
| Modelo | MiniMax H3 |
| Relación de aspecto | `9:16` |
| Duración por clip | 4 s |
| Resolución nativa | 768P |
| Entrada | solo texto |
| Audio del clip | ninguno |
| Variantes | 1 por clip |
| Maestro de edición | 1080×1920, 30 fps, Rec.709 |
| Códec de exportación | H.264, AAC 192 kbps, ~10–12 Mbps |
| Portada | fotograma del Clip A, sin generación extra |
| Imagen (si se pide) | `flovia_minimax_image`, 9:16 nativo 1536×2720 |

## 9. Cantidad de generaciones necesarias

| Tipo | Cantidad | Estado |
|---|---|---|
| Video (clips A, B, C) | 3 | Requiere autorización |
| Video opcional (clip D, mecánico) | 1 | No autorizado |
| Imagen | 0 | No se necesita |
| Voz TTS | 0 | Sin voz en español en MiniMax |
| **Total mínimo** | **3** | |

Se ejecuta de a **una generación por autorización**. La primera es el Clip B.

## 10. Consumo estimado

- Costo monetario: **$0.00**. No hay saldo comprado ni plan; no existe fuente de
  cobro.
- Consumo de cuota: Flovia **no publica el costo estimado antes de enviar** en
  este MCP. Se mide después de cada clip con `flovia_status`
  (`free_pct_of_week`, `resets_at`).
- Estado de partida verificado hoy: ventanas de 5 h, semanal y mensual al 0%,
  `minimax_generations.operations = 0`, saldo `$0.00`.
- Si la cuota no cubre una generación, la llamada se rechaza antes de enviarse
  (`free_only_exhausted`) y no se cobra ni se consume nada.

## 11. Plan de edición y posproducción

1. **Ingesta**: originales sin renombrar desde `storage/generations/flovia/…`;
   se registran en `generation-log.csv` antes de editarlos.
2. **Línea de tiempo**: 1080×1920, 30 fps. Los clips se conforman desde 24 fps.
3. **Montaje**: cortes duros en el instante en que cada sujeto levanta la mirada.
   Sin transiciones suaves salvo el paso a S4 (corte directo sobre tarjeta crema).
4. **Ajuste de duración**: A 4.0 s, B 4.0 s, C 3.0 s. Si un clip llega con
   movimiento inicial muerto, se recorta el primer medio segundo.
5. **Grano y color**: unificar temperatura (cálido), contraste medio, negros
   ligeramente levantados. No saturar naranjas.
6. **Textos**: tipografía de marca, zona superior segura; márgenes 220 px arriba
   y 320 px abajo para no chocar con la interfaz de Reels/TikTok.
7. **S4**: captura real sin retoques funcionales, escala 102 % con movimiento
   mínimo; logo oficial PNG, nunca recreado.
8. **Audio**: cama musical cálida y foley real por oficio. Sin voz en v1.
9. **Mezcla**: música a −12 LUFS integrado, CTA sin pico por encima de −1 dBTP.
10. **Control de calidad**: `review.md` completo y comparación contra los criterios
    de aceptación de cada clip.
11. **Exportación**: `storage/exports/2026/12/2026-07-19_captacion-general-proveedores-junin/`.
12. **Publicación**: manual, por Alex. Nada se publica automáticamente.

## 12. Resultado de la auditoría de preparación

Ejecutada con `npm run production:flovia-readiness -- --id 2026-07-19_captacion-general-proveedores-junin`.
Reporte: `reports/FLOVIA_READINESS.md`.

| Verificación | Resultado |
|---|---|
| Documentos obligatorios de campaña | PASS |
| Hechos `CONFIRMADO` en `facts.md` | PASS |
| `config/flovia.yaml` con presupuesto `0.00` | PASS |
| Generación pagada desactivada | PASS |
| `credential_storage: prohibited` | PASS |
| `production-plan-flovia.md` presente | PASS |
| `prompts-minimax.md` con `operation_id` y restricciones negativas | PASS |
| `generation-log.csv` con columnas Flovia | PASS |
| Registro sin filas previas (sin consumo) | PASS |
| `storage/generations/flovia/` preparado | PASS |
| Barrido de credenciales en el repositorio | PASS (sin coincidencias) |
| **Total** | **0 BLOCKER · 0 WARNING** |

Estado de la cuenta en la verificación: cuota al 0% en las tres ventanas, saldo
`$0.00`, `minimax_generations.operations = 0`.

## 13. Configuración exacta de la primera generación de prueba

| Campo | Valor |
|---|---|
| Herramienta | `flovia_minimax_video` |
| Modelo | MiniMax H3 |
| Escena | S2 — cocinera de negocio local |
| Duración | `seconds: 4` |
| Formato | `ratio: "9:16"`, 768P |
| Variantes | 1 |
| Objetivo | Validar encuadre, luz, movimiento de cámara y calidad de piel antes de producir el resto del reel |
| Referencias | Ninguna (MiniMax H3 no acepta imagen de entrada) |
| Consumo estimado | No disponible antes de enviar; se lee en `flovia_status` después |
| Costo monetario | $0.00 |
| operation_id | `c72e5d18-4a9b-4f60-b3d7-8e15a2c90642` |
| conversation_id | `servi-p1-reel-2026-12` |
| Prompt | Bloque "Clip B" de `prompts-minimax.md`, sin cambios |
| Destino del original | `storage/generations/flovia/2026-07-19_captacion-general-proveedores-junin/s02/mm_h3video_<fecha-hora>_s02_v1.mp4` |

Criterios de aceptación del clip B:

- Una sola persona, sin terceros ni manos extra.
- Manos y utensilios correctos; sin dedos fundidos.
- Movimiento de cámara único y estable (dolly lateral), sin saltos ni reencuadres.
- Luz cálida de cocina coherente con la dirección de arte; vapor creíble.
- Rostro peruano creíble, piel con textura, sin retoque plástico.
- Ausencia total de texto, logos, interfaz, teléfonos, números o marcas.
- Último fotograma con la mirada levantada: sirve como punto de corte.
- Se usa en el corte final del reel; no es material desechable.

Si el clip no cumple: se registra como `approved=no` con el motivo, no se
regenera automáticamente y se pide autorización para un nuevo intento.
