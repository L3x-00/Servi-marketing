# Evolución del sistema de audio

Investigación sobre música, efectos y locución para dejar atrás el corte actual sin salir de $0.00. Complementa `AUDIO.md`, que documenta lo que ya existe.

## Diagnóstico

### Música

La cama actual (`p1-bed.wav`) está bien construida técnicamente y mal resuelta musicalmente. Razones concretas:

| Problema | Por qué se escucha "de fondo" y no "de anuncio" |
|---|---|
| Sin arco de arreglo | Los 12 compases son la misma instrumentación de punta a punta. Un aviso tiene entrada, desarrollo, pico y resolución. |
| Sin dinámica | No hay filtros que abran, ni capas que entren o salgan, ni silencios. |
| Sin gancho | No hay motivo melódico reconocible que se repita y quede. |
| Sin pegamento | Faltan reverb, compresión de bus y sidechain; los elementos suenan apilados, no mezclados. |
| Timbres sintéticos sin carácter | Osciladores simples sin saturación ni variación por nota. |
| Sin relación con la imagen | La música corre en paralelo; no acentúa cortes ni acciones. |

Ninguno de estos problemas se arregla cambiando de motor. Se arregla **componiendo y mezclando mejor**.

### Locución

Piper entrega una base entendible, pero arrastra tres límites estructurales:

1. **22,05 kHz de sample rate** en la voz `es_MX-claude-high`: techo de brillo y aire. Al resamplear a 48 kHz no se recupera nada.
2. **Acentuación por regla ortográfica** (espeak-ng): las palabras que no siguen la regla —marcas, nombres propios, "Servi"— caen mal acentuadas. También falla en el fraseo: no hay control de énfasis por palabra.
3. **Sin control emocional**: no se le puede pedir "más sonrisa", "más lento en la marca" o "urgente". Solo velocidad global (`--length-scale`) y pausa entre frases.

## Música: tres caminos

| Camino | Herramienta | Licencia | Hardware | Veredicto |
|---|---|---|---|---|
| **A. Composición propia mejorada** | `scripts/build-audio.mjs` ampliado | Obra del proyecto | CPU | **Recomendado.** |
| **B. Generación local** | ACE-Step v1 | Apache-2.0 (código y pesos) | 4 GB VRAM: **insuficiente** | Experimental, no producción. |
| **C. Biblioteca licenciada** | Pixabay, FMA, Uppbeat, Incompetech | Varía por pista | — | Solo como respaldo, con verificación. |

### A. Composición propia mejorada

Es el camino que mantiene la promesa de originalidad y costo cero. El cambio no es de herramienta sino de método:

- **Estructura de aviso**: 0–3 s gancho (motivo solo, sin batería), 3–8 s entrada de pulso, 8–18 s desarrollo con capas, 18–24 s pico, 24–28 s resolución con el motivo otra vez. La duración objetivo manda: 28 s.
- **Motivo de marca**: tres notas (por ejemplo, 5–3–1 en La menor) que aparecen al inicio y al cierre, y que pueden convertirse en el *sting* sonoro de Servi.
- **Programación de batería real**: bombo con envolvente de tono, caja con ruido filtrado y cuerpo, hats con variación de velocity. Sin humanización aleatoria no determinista: usar una tabla pseudoaleatoria sembrada.
- **Sidechain**: el pad y el bajo bajan 3–4 dB cuando entra el bombo. Es lo que hace que suene "moderno".
- **Mezcla**: bus con compresor suave, reverb corta (0,8 s) en el pluck, EQ que libere 1–4 kHz para la voz.
- **Automatización por frame**: filtro que abre en el desarrollo, volumen que baja bajo la locución (ya implementado como ducking).

Costo: horas de trabajo, $0 de licencia. Riesgo: depende de criterio musical, no de cómputo.

### B. Generación local: por qué no

ACE-Step v1 es Apache-2.0 y sería la opción correcta si hubiera GPU. Con 4 GB de VRAM hay que descargar capas a CPU: un clip de 30 s puede tardar decenas de minutos, con calidad impredecible y sin garantía de reproducibilidad. Para un sistema que necesita 10 variantes por campaña, no cierra.

Queda registrado como **posible a futuro** si se cambia de equipo. No se descarta por licencia, se descarta por hardware.

### C. Bibliotecas licenciadas: estado de licencias

| Fuente | Modelo de licencia | Traba para publicidad |
|---|---|---|
| Pixabay | Licencia propia: uso comercial sin atribución, prohíbe redistribuir el audio como stock | Aceptable; verificar en la descarga (el sitio bloquea el acceso automatizado). |
| Free Music Archive | CC por pista (CC0, CC-BY, CC-BY-NC) | Hay que filtrar: las NC no sirven para publicidad. |
| Incompetech (Kevin MacLeod) | CC-BY 4.0 | Exige atribución visible; en un reel vertical es incómodo. |
| Uppbeat | Plan gratuito con crédito y límites por plataforma | Restringe usos; el plan pago queda fuera de $0. |
| YouTube Audio Library | Licencia por pista, algunas con atribución | Sirve para YouTube, no necesariamente para pauta. |

Ninguna de estas opciones da exclusividad: la misma pista puede estar en el aviso de un competidor. Para identidad de marca, la música propia gana aunque sea más simple.

## Efectos y diseño sonoro

Lo actual (6 SFX sintetizados) cubre lo básico. Faltan dos capas que hacen la diferencia perceptual:

1. **Foley de presencia**: ropa, pasos, respiración, el "clic" de un dedo tocando la pantalla. Se pueden sintetizar o tomar de Freesound filtrando CC0.
2. **Transiciones con dirección**: no un *whoosh* genérico, sino un sonido que anticipe el movimiento de la cortina (sube si la cortina sube).

Regla: cada efecto debe tener una razón narrativa. Si solo decora, se quita.

## Locución: comparativa de motores

Todos son de código abierto con pesos de licencia permisiva. **Ninguno está implementado**: esta fase es solo evaluación.

| Motor | Licencia (código / pesos) | Tamaño | Español | Control | VRAM estimada | Windows / CPU | Estado |
|---|---|---|---|---|---|---|---|
| **Piper** (actual) | MIT / voces con licencia propia | 60 MB | es_MX, es_ES (varias voces) | Velocidad y pausa | 0 (CPU) | Nativo, andando | **En uso.** |
| **Kokoro 82M** | Apache-2.0 / Apache-2.0 | 82 M | Sí (código `e`) | Vectores de estilo, sin SSML | <1 GB | CPU/GPU; `kokoro-onnx` **no soporta Python 3.14** | Candidato inmediato. |
| **Chatterbox Multilingual** | MIT / MIT | 500 M | Sí (23 idiomas, `language_id`) | `exaggeration`, `cfg_weight`, clonación | ~2 GB fp16 | PyTorch; anda en 3.14 | **Mejor relación calidad/VRAM.** |
| **Qwen3-TTS** | Apache-2.0 / Apache-2.0 | 1,7 B | Sí (10 idiomas) | Instrucciones en lenguaje natural (solo EN/ZH), diseño de voz, clonación | ~4 GB fp16 | PyTorch; al límite de 4 GB | Muy bueno, pero aprieta la GPU. |
| **VoxCPM2** | Apache-2.0 / Apache-2.0 | ~2 B | Sí | Clonación, diseño de voz | ~4,5 GB | PyTorch; no entra cómodo | Descartado por VRAM. |
| Coqui TTS | MPL-2.0 | Varía | Sí | Amplio | Varía | Proyecto con mantenimiento irregular | Descartado. |

Notas verificadas:

- **Piper** usa espeak-ng para fonemizar y su repositorio está archivado (último push 2025-08-26). La voz `es_MX-claude-high` se entrenó con un dataset **Apache-2.0**, lo que habilita uso comercial. Es el techo que ya conocemos.
- **Kokoro** es Apache-2.0 incluso en pesos, 82 M de parámetros, 8 idiomas con español incluido. Su punto débil es el control: no acepta SSML ni énfasis por palabra.
- **Chatterbox** es MIT y tiene el control más útil para publicidad: un parámetro de exageración emocional. **Inserta una marca de agua imperceptible (PerTh) en el audio generado**; hay que decidirlo conscientemente.
- **Qwen3-TTS** permite dirigir la actuación por instrucciones ("voz joven, ritmo medio, sonrisa"), pero las instrucciones solo se aceptan en inglés o chino. El texto hablado va limpio en español.

### Qué falta para arreglar la pronunciación actual

Antes de cambiar de motor hay una mejora barata: **lexicón de pronunciación**. Para cada línea se marca la sílaba tónica con una grafía que espeak-ng resuelva bien ("Sérvi", "Junín"), se prueba, y se mide. Resuelve el 80 % de los errores sin instalar nada.

Si no alcanza, el orden de adopción recomendado es: **Chatterbox** (control emocional, 2 GB) → **Kokoro** (liviano, para variantes rápidas) → **Qwen3-TTS** (solo si se libera VRAM).

## Mezcla y masterización

La cadena actual ya normaliza a −14 LUFS. Lo que falta:

| Etapa | Herramienta | Objetivo |
|---|---|---|
| Ducking | Ya resuelto por frame en `audio.tsx` | −6 a −8 dB de música bajo la voz |
| EQ de voz | FFmpeg `highpass=f=90,equalizer` | Quitar retumbe, dar presencia en 3 kHz |
| Compresión | FFmpeg `acompressor` | Nivelar la locución antes de mezclar |
| Reverb corta | FFmpeg `aecho` o IR | Unificar voz y música en el mismo espacio |
| Master | `loudnorm` de dos pasadas | −14 LUFS, TP ≤ −1,0 dBTP |
| Verificación | `ffprobe` + `loudnorm` de control | Registrar en `RENDER_LOG.md` |

## Identidad sonora de Servi

Propuesta concreta, reutilizable en todos los formatos:

1. **Motivo de 3 notas** (0,6–0,8 s) en La menor, tempo del sistema.
2. **Sting de cierre** con el motivo + una cola de reverb de 1,2 s.
3. **Sonido de UI** propio para el "tap" de la app: un click con cuerpo de madera, no un beep.
4. **Silencio intencional** de 0,3 s antes del cierre: el silencio también es marca.

Todo se sintetiza en `build-audio.mjs`, queda versionado como código y se puede regenerar idéntico.

## Recomendación

| Prioridad | Acción | Costo |
|---|---|---|
| 1 | Reescribir la música con estructura de aviso, motivo y mezcla | $0 |
| 2 | Lexicón de pronunciación sobre Piper | $0 |
| 3 | Probar Chatterbox en una línea y comparar a ciegas | $0 (local) |
| 4 | Foley de presencia y transiciones con dirección | $0 |
| 5 | Definir el motivo de marca y el sting | $0 |
| — | ACE-Step, Stable Audio, Qwen3-TTS, VoxCPM2 | Fuera de alcance por hardware o por licencia de pesos. |

## Implementación de la fase 4.2–4.5 (P1-E)

Las prioridades 1, 2, 4 y 5 de la tabla anterior ya están ejecutadas en el prototipo `Servi-P1-E-Talento-Pro`. Todo se sintetiza y se procesa localmente, con costo $0.00.

### Música: motor con estructura de aviso

`scripts/build-audio.mjs` se reescribió como motor en lugar de secuencia fija:

- **Tempo y forma:** 110 BPM, 12 compases, cuatro secciones (entrada, desarrollo, clímax, resolución). La energía sube en escalones; el último compás resuelve en el acorde de tónica y deja cola para el cierre.
- **Motivo de marca:** tres notas que se enuncian en la entrada, se fragmentan en el desarrollo y reaparecen completas en el sting final.
- **Arreglo:** pad, bajo con sidechain, pluck, percusión sintética y campana. El sidechain hace que el bajo ceda en cada bombo, que es lo que da la sensación de "pulso comercial" y no de pista plana.
- **Sin ambigüedad tonal:** La menor fija, sin modulaciones ni notas de paso que ensucien la mezcla bajo la voz.

Tres propuestas generadas para comparar, todas con el mismo motor y distinto timbre:

| Propuesta | Carácter | Loudness | Pico | Archivo |
|---|---|---|---|---|
| **A · Pulso comercial** | Pluck brillante, pulso marcado, energía ascendente | −16,1 LUFS | −1,5 dBTP | `p1e-bed-a.wav` |
| **B · Electro cálido** | Pad ancho, menos percusión, más aire | −16,5 LUFS | −2,2 dBTP | `p1e-bed-b.wav` |
| **C · Orgánica** | Marimba y madera, aire artesanal | −16,7 LUFS | −2,2 dBTP | `p1e-bed-c.wav` |

Se montó una comparativa con tres cortes de 8 s (uno por propuesta, con microfundido de 0,35 s entre ellos) para escuchar sin cambiar de archivo: `p1e-comparison.wav`, 23,30 s, −18,0 LUFS / −2,1 dBTP.

**Elegida para el corte: A.** Es la que mejor sostiene un anuncio de captación: pulso claro desde el segundo 0, el motivo se entiende sin concentración y no compite con la locución. La cama activa es `p1e-bed.wav`, una copia de A; cambiar de propuesta es reemplazar ese archivo o pasar `music` a `P1EAudio`.

Las camas de P1-D (`p1-bed.wav` y `p1-*.wav`) no se tocaron: P1-D sigue renderizando idéntico.

### Efectos: diez sonidos con intención

| Archivo | Intención | Dónde se usa |
|---|---|---|
| `p1e-impact.wav` | Golpe seco de entrada | Primer frame del gancho |
| `p1e-whoosh.wav` | Barrido de aire | Entradas de titular y cambios de acto |
| `p1e-swipe.wav` | Tela/objeto que cruza | Teléfono que entra en cuadro |
| `p1e-pop.wav` | Aparición pequeña | Insignias y etiquetas |
| `p1e-click.wav` | Clic de interfaz con cuerpo de madera | Focos del formulario |
| `p1e-tap-glass.wav` | Contacto en el cristal | Pulsos sobre la pantalla |
| `p1e-riser.wav` | Tensión ascendente | Antes del clímax |
| `p1e-shimmer.wav` | Brillo | Haz de luz del acto 2 |
| `p1e-sting.wav` | Motivo de marca completo | Cierre, con el logo |
| `p1e-foley-cloth.wav` | Presencia física | Gestos amplios de los personajes |

Cada efecto tiene un `cues` con tiempo en segundos y `offsetMs` para clavarlo al frame. No hay efectos "de relleno": si un movimiento no tiene consecuencia sonora, no lleva sonido.

### Mezcla

- Música a 0,5 de ganancia base; durante la locución baja a **0,34** (≈ −9,4 dB) con ataque de 0,34 s y liberación de 0,5 s, calculado por frame en `remotion/src/p1e/audio.tsx`.
- Locución en pistas separadas (una por línea) a −16 LUFS, para poder mover texto sin volver a sintetizar.
- Fade de música en los últimos 12 frames para que el sting cierre limpio.
- Master final con `--normalize`: `loudnorm` de dos pasadas a −14 LUFS, TP objetivo −1,5 dBTP, sin recomprimir el video. Medición final: −14,05 LUFS y −1,35 dBTP (el AAC agrega ~0,15 dB al pico).

### Locución y pronunciación

- El lexicón (`config/locucion-lexicon.json`) se aplica **solo a la entrada del motor**: se escribe "Sérvi" o "Junín" con la grafía que espeak-ng resuelve bien, pero en pantalla el texto mantiene su ortografía correcta.
- `scripts/build-voice.mjs --config config/locucion-p1e.json` sintetiza las seis líneas de P1-E con Piper (`es_MX-claude-high`) y escribe `timeline-p1e.json`.
- `scripts/pronunciation-audit.mjs` revisa que ninguna palabra del lexicón se cuele en los textos visibles.
- La última línea entra a 24,67 s; la composición dura 27,0 s, así que el cierre respira 2,3 s después de la voz.

### Lo que sigue pendiente en audio

1. Escucha A/B/C de Alex antes de fijar la música definitiva.
2. Prueba controlada de Chatterbox o Kokoro en una sola línea (fase posterior, con autorización).
3. Foley específico por oficio (agua, madera, tela) si se quiere más realismo en los actos de personaje.
