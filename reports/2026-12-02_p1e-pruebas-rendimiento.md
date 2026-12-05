# P1-E — pruebas, rendimiento y pendientes

Registro de validación de la fase 4.2–4.5 sobre el quinto prototipo `Servi-P1-E-Talento-Pro`. Cada prioridad se cerró con una prueba antes de pasar a la siguiente.

- Fecha: 2026-12-02
- Composición: `Servi-P1-E-Talento-Pro` — 1080 × 1920, 30 fps, 810 frames
- Equipo: i5-10300H, 15,9 GB RAM, GTX 1650 4 GB (render por CPU, `chrome-headless-shell`)
- Presupuesto: **$0.00**

## Resumen

| Prioridad | Qué se hizo | Prueba de cierre | Estado |
|---|---|---|---|
| 1. Skills | 8 skills de método instaladas y auditadas | 22 `SKILL.md` parsean; ninguna con `curl \| bash` ni credenciales | Pasa |
| 2. Animación | Rig articulado + cámara virtual + interacción | `tsc` limpio, ESLint limpio, 40+ stills revisados | Pasa |
| 3. Música | Motor de 12 compases, 3 propuestas | Loudness y TP medidos por propuesta; comparativa escuchable | Pasa |
| 4. Sonido | 10 efectos, 24 cues, ducking por frame | Cues alineados a gesto; sin clipping en el master | Pasa |
| 5. Locución | Lexicón solo en la entrada del motor | `pronunciation-audit.mjs` sin hallazgos | Pasa |
| 6. Prototipo | Seis actos, gancho, cierre, 27 s | MP4 validado con ffprobe y loudnorm | Pasa |

## 1. Skills

| Control | Resultado |
|---|---|
| Skills instaladas | 8 de método + 14 oficiales de Remotion = 22 |
| Ubicación | `remotion/.claude/skills/`, declaradas en `opencode.jsonc` |
| Licencias | MIT / Apache-2.0 en todas |
| Scripts de terceros ejecutados | Ninguno |
| Contenido | Sin instrucciones de exfiltración, sin claves, sin dominios de pago |

Auditoría completa en `docs/produccion/SKILLS.md`.

## 2. Animación

### Rig

| Dato | Valor |
|---|---|
| Grupos con pivote | 12 (raíz, torso, cuello, cabeza, 2 brazos, 2 antebrazos, 2 manos, 2 piernas) |
| Poses del vocabulario | 10 (`rest`, `present`, `pointRight`, `pointLeft`, `pointUpRight`, `handToChest`, `wave`, `offerHand`, `cheer`, `receive`) |
| Capas de vida | Respiración, balanceo, micro-cabeza, parpadeo, boca |
| Determinismo | Total: todo sale de `useCurrentFrame()`, sin estado ni `Math.random()` |

### Cámara

| Acto | Zoom mínimo | Zoom máximo | Rotación | Paralaje |
|---|---:|---:|---:|---|
| 1 Gancho | 1,02 | 1,09 | −0,4° | 2 capas |
| 2 Talento | 1,00 | 1,10 | 0,8° → −0,5° | 3 capas |
| 3 Registro | 1,00 | 1,13 | 1,2° | 3 capas |
| 4 Perfil | 1,01 | 1,055 | ±0,7° | 4 capas |
| 5 Panel | 1,02 | 1,08 | 0,6° | 3 capas |
| 6 Cierre | 1,00 | 1,03 | 0° | 2 capas |

Ningún acto pasa de 1,13, que es el límite probado para no cortar dispositivos ni pies.

### Revisión de frames

Se extrajeron 15 stills del MP4 exportado (no del Studio), en 0,6 / 2,6 / 3,3 / 5,8 / 7,7 / 9,6 / 11,5 / 13,2 / 15,0 / 17,0 / 18,6 / 20,6 / 22,4 / 24,2 / 26,6 s.

Hallazgos corregidos durante la revisión:

| # | Hallazgo | Corrección |
|---|---|---|
| 1 | Una figurante detrás del gancho recibía la mano de Mateo en el pecho | Se eliminó la figura; quedó un charco de luz en el piso |
| 2 | Las dos manos señalaban cuando solo una debía hacerlo | `handShapeL` / `handShapeR` por mano |
| 3 | Los objetos de oficio colgaban hasta el piso en el acto 2 | `prop: false` en carpintería y mecánica |
| 4 | El haz de luz tenía borde duro | `blur` 30 px + máscara de degradado + charco en el piso |
| 5 | En el registro el pulso de contacto caía sobre la mano | Se movió al borde del cristal |
| 6 | Julio quedaba tapado por el titular en el perfil | `x 560`, `focusX 470`, brazo a `pointLeft` |
| 7 | El dedo de Mateo apuntaba al vacío en el panel | Se apuntó a la fila «Gestionar» |
| 8 | Los pies del trío rozaban el borde inferior | `ground` 1830–1860 |
| 9 | La sombra de giro de la cabeza tenía un borde duro en medio de la cara | Degradado `turn` en lugar de rectángulo |
| 10 | `Grain` usaba `background-image` (regla de Remotion) | Sustituido por `<svg>` con `<feTurbulence>` |
| 11 | En el cierre, el brazo levantado de Mateo cruzaba la visera y parecía un saludo ambiguo | `armR 140 / elbowR 8` en lugar de 158/34: la mano queda al costado de la cabeza |
| 12 | El haz del acto 2 marcaba una diagonal dura sobre la cara de Rosa | `blur` 46 px y opacidad inicial 0,62 |

## 3. Música

| Propuesta | Duración | Loudness | Pico | Tamaño |
|---|---:|---:|---:|---:|
| A · Pulso comercial | 26,18 s | −16,1 LUFS | −1,5 dBTP | 4,79 MB |
| B · Electro cálido | 26,18 s | −16,5 LUFS | −2,2 dBTP | 4,79 MB |
| C · Orgánica | 26,18 s | −16,7 LUFS | −2,2 dBTP | 4,79 MB |
| Comparativa A/B/C | 23,30 s (tres cortes de 8 s) | −18,0 LUFS | −2,1 dBTP | 4,27 MB |

Comprobaciones: sin clipping, sin saltos de nivel entre secciones, el motivo se reconoce en la entrada y en el sting, y el bajo cede en cada bombo (sidechain) sin bombear la voz.

## 4. Efectos y mezcla

| Control | Resultado |
|---|---|
| Efectos | 10 archivos `p1e-*.wav`, 24 cues |
| Cues alineados al gesto | Sí; `offsetMs` para corrección sub-frame |
| Ducking | 0,5 → 0,34 durante la locución, ataque 0,34 s, liberación 0,5 s |
| Fade de música | Últimos 12 frames |
| Master | `loudnorm` de dos pasadas, `-c:v copy` (no recomprime video) |

## 5. Locución

| Control | Resultado |
|---|---|
| Motor | Piper local, `es_MX-claude-high` |
| Líneas | 6, última entra a 24,67 s |
| Lexicón | `config/locucion-lexicon.json`, aplicado solo a la entrada del motor |
| Texto visible | Ortografía correcta; `pronunciation-audit.mjs` sin hallazgos |
| Pistas | Una por línea, normalizadas a −16 LUFS |

## 6. Validación del MP4

| Dato | Valor |
|---|---|
| Archivo | `storage/exports/2026/12/2026-07-19_captacion-general-proveedores-junin/Servi-P1-E-Talento-Pro.mp4` |
| Video | h264, 1080 × 1920, 30 fps |
| Audio | aac, 48 kHz, estéreo |
| Duración | 27,10 s (810 frames + cola de AAC) |
| Tamaño | 14,30 MB (14 990 720 bytes) |
| Loudness integrado | −14,05 LUFS |
| True peak medido | −1,35 dBTP (objetivo −1,5; el AAC suma ~0,15 dB) |
| SHA-256 | `625B53D7138F5A011B252DAB380F3DB5E2D3E16E4C6B4EB5BE79EFA17635AB18` |

Comando: `node scripts/render-video.mjs --id Servi-P1-E-Talento-Pro --campaign 2026-07-19_captacion-general-proveedores-junin --normalize`.

## 7. Rendimiento de render

| Dato | P1-D | P1-E |
|---|---:|---:|
| Frames | 840 | 810 |
| Concurrencia | 4 | 4 |
| Peso del MP4 | 9,67 MB | 14,30 MB |
| Bitrate de video | 2,70 Mbps | ~4,2 Mbps |

El peso sube por tres razones medibles: grano de película en todas las capas, degradados de piel y tela más finos, y desenfoques grandes (haz, halos). No hay caída de fluidez: el render se hace por CPU y el tiempo depende de frames, no de la escena.

Tiempo medido en esta sesión: entre **9 y 12 minutos** por exportación completa (810 frames + normalización de audio), según la carga del equipo. Se hicieron tres exportaciones: dos para corregir detalles y la final.

Cuello de botella observado: el desenfoque del haz del acto 2 y el grano son los elementos más caros por frame. Si se necesita un archivo más liviano, bajar el grano a 0,03 reduce bits sin tocar la percepción.

## 8. Regresiones

| Comprobación | Resultado |
|---|---|
| P1-A, P1-B, P1-C | Sin cambios; siguen exportados |
| P1-D | Sin cambios; `p1-bed.wav`, `p1-*.wav`, `ConceptoTalento.tsx`, `Character.tsx` intactos |
| `Servi-Reel-9x16` y plantillas | Sin cambios |
| Assets oficiales | 18 sincronizados y verificados por SHA-256 |
| `video:check` | ESLint y `tsc` limpios |
| `video:readiness` | 0 BLOCKER, 0 WARNING, 10 PASS |

## 9. Pendientes

1. **Aprobación de Alex**: elección de música (A/B/C) y revisión visual/auditiva de los seis actos.
2. **Foley por oficio**: agua, madera y tela reales para los actos 1 y 2 (hoy son sintéticos).
3. **Pilotaje 3D**: fase posterior, con autorización; no se tocó en esta entrega.
4. **Nuevos motores de voz**: prueba controlada de Chatterbox o Kokoro en una línea, con autorización y advertencia de marca de agua.
5. **Versión de 30 s** si se quiere recuperar el catálogo de oficios del acto 2 de P1-D.
6. **`Servi-Debug-Rig`**: queda registrada como herramienta de revisión; se puede quitar del registro sin afectar P1-E.

Nada se publicó. Nada se commiteó. Los cinco prototipos siguen disponibles para comparar.
