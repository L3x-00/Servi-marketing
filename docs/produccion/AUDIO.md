# Audio de Servi — música, locución y efectos

Sistema de audio reutilizable del sistema audiovisual. Todo el material es **original o local**: no se compró ni se descargó ninguna música, sample, efecto ni voz de terceros. Costo de producción: **$0.00**.

| Capa | Archivo | Origen | Licencia |
|---|---|---|---|
| Música | `remotion/public/audio/music/p1-bed.wav` | Síntesis escrita en `scripts/build-audio.mjs` | Obra del proyecto |
| Efectos | `remotion/public/audio/sfx/*.wav` | Síntesis escrita en `scripts/build-audio.mjs` | Obra del proyecto |
| Locución | `remotion/public/audio/voice/p1-*.wav` | Piper 1.8.0 local, voz `es_MX-claude-high` | Motor GPL-3.0 ejecutado localmente; dataset Apache-2.0 |
| Mezcla | `remotion/src/p1/audio.tsx` | Remotion (`<Audio>`) | — |

Manifiestos:

- `remotion/public/audio/manifest.json`: duración, tamaño y origen de música y efectos.
- `remotion/public/audio/voice/timeline.json`: línea, texto, entrada, fin y duración de cada locución.
- `config/locucion-p1.json`: guion de entrada (texto, segundo de entrada, intención). Es la fuente; el timeline se regenera desde acá.

## Música

| Parámetro | Valor |
|---|---|
| Tempo | 92 BPM (negra = 0,652 s; compás = 2,609 s) |
| Tonalidad | La menor |
| Estructura | 12 compases (31,3 s) + 1,2 s de cola; pensada para loop |
| Progresión | Am7 · Fmaj7 · Cmaj7 · G6, repetida tres veces |
| Capas | Pad de cuatro voces con ataque suave, bajo en los pulsos 1 y 3, pluck tipo marimba en contratiempos, bombo filtrado y hats de ruido |
| Carácter | Cálida, optimista, sin estridencia; deja el rango medio libre para la voz |
| Formato | WAV PCM 16 bits, 48 kHz, estéreo |

La cama entra desde el frame 0 y se repite si la pieza crece. No tiene melodía conductora fuerte: es fondo, no protagonista.

### Identidad sonora

`chime.wav` (1,9 s) es la firma de Servi: dos notas ascendentes con cola de campana. Se coloca **una sola vez**, sobre el cierre y la aparición del logo (24,75 s). Es el único recurso que debería repetirse igual en todas las piezas de la marca.

## Locución

| Parámetro | Valor |
|---|---|
| Motor | Piper 1.8.0 (TTS neuronal, offline) |
| Voz | `es_MX-claude-high` |
| Idioma | Español de México (es-LatAm neutro para Perú) |
| Normalización por línea | −16 LUFS, techo −1,5 dB, 48 kHz estéreo |
| Entrada de cada línea | `at` en `config/locucion-p1.json` |
| Total | 6 líneas; la última termina en 26,02 s |

Seis pistas separadas (no una sola toma) para poder mover un texto sin volver a sintetizar. El texto y los tiempos están en `campaigns/2026-07-19_captacion-general-proveedores-junin/guion-p1d-talento.md`.

### Por qué Piper y no Kokoro

| Criterio | Piper 1.8.0 | Kokoro |
|---|---|---|
| Dependencias | `onnxruntime` + modelo ONNX (~60 MB por voz) | `torch` (cientos de MB) + pesos |
| Ejecución | CPU, sin GPU, offline | CPU/GPU, más pesado |
| Español | Voces `es_MX` y `es_ES` publicadas | Soporte es limitado y variable |
| Licencia | Motor GPL-3.0; voces con licencias por dataset | Apache-2.0 en el código; pesos con su propia licencia |
| Resultado | Voz clara, ritmo natural, suficiente para publicidad | Mejor timbre, costo de instalación mayor |

**Decisión**: Piper. Kokoro se descarta por peso de instalación y por menor cobertura de español, no por calidad. Si en el futuro se quiere una voz más cálida, se evalúa un modelo nuevo con la misma interfaz de `build-voice.mjs`.

### Límites de la voz

- Es una voz sintética. **No se presenta como testimonio de una persona real** y no va asociada a ningún personaje con nombre.
- No se clona ninguna voz real.
- La locución no promete clientes, ingresos ni resultados; el detalle de claims está en el guion.
- Queda pendiente la aprobación de Alex sobre timbre y velocidad. Cambiar de voz implica regenerar las seis líneas y el `timeline.json`, no el video.

## Efectos

| Archivo | Duración | Qué es | Dónde se usa |
|---|---|---|---|
| `impact.wav` | 0,70 s | Golpe grave con caída rápida | Frame 0 (primer titular) y apoyo del cierre |
| `whoosh.wav` | 0,55 s | Barrido de ruido con paneo | Entradas de sección y cortina |
| `ui-tap.wav` | 0,16 s | Toque corto y seco | Acercamientos del formulario (3) |
| `pop.wav` | 0,28 s | Aparición de tarjeta | Seis tarjetas de oficios y perfil |
| `swipe.wav` | 0,34 s | Deslizamiento corto | Cambio panel → estadísticas |
| `chime.wav` | 1,90 s | Identidad sonora | Cierre |

Los 19 cues están declarados en `SFX` (`remotion/src/p1/ConceptoTalento.tsx`). Todos caen sobre un corte, una aparición o un remate; ninguno va “porque sí”.

## Mezcla y ducking

La mezcla se hace dentro del render, sin pista premezclada:

| Constante | Valor | Efecto |
|---|---|---|
| `MUSIC_VOLUME` | 0,34 | Nivel base de la cama |
| `DUCK_RATIO` | 0,42 | La música baja al 42 % mientras hay voz |
| Ataque | 0,3 s antes de la línea | Baja suave, no en escalón |
| Liberación | 0,45 s después del fin | Vuelve sin bombeo |

El ducking se calcula **por frame** desde `voiceTimeline.ts`, sin estado ni aleatoriedad: el mismo frame da siempre el mismo volumen, así el render es reproducible. Al mover una línea en el guion se regenera `timeline.json` y la música se adapta sola.

## Normalización final

Remotion exporta la mezcla; después el MP4 se normaliza a la referencia de redes:

```bash
node scripts/render-video.mjs --id Servi-P1-D-Talento \
  --campaign 2026-07-19_captacion-general-proveedores-junin --normalize
```

`--normalize` corre `loudnorm` de **dos pasadas** (`I=-14:TP=-1.5:LRA=11`) y reemplaza solo la pista de audio con `-c:v copy`. El video no se recomprime.

Resultado del corte vigente:

| Medición | Valor |
|---|---|
| Loudness integrado | −14,1 LUFS |
| Entrada medida | −18,27 LUFS |
| Pico de muestra | −1,3 dBFS |
| Códec | AAC, 48 kHz, estéreo |

## Regenerar

```bash
node scripts/build-audio.mjs            # música + 6 efectos + manifiesto
node scripts/build-audio.mjs --check    # verifica que existan

node scripts/build-voice.mjs            # sintetiza las 6 líneas con Piper
node scripts/build-voice.mjs --mix      # mezcla de referencia a -14 LUFS
node scripts/build-voice.mjs --check    # verifica pistas y timeline
```

Requisitos de la locución: Python con `piper-tts` instalado y `PYTHONUTF8=1`. Piper falla si el texto llega por stdin desde Node; el script escribe un `.txt` temporal y usa `-i`, que es la forma estable en Windows.

Los modelos ONNX (~60 MB por voz) se guardan en `storage/models/piper/`; `build-voice.mjs` los busca ahí primero y, si no están, pasa el nombre de la voz para que Piper lo resuelva. `storage/` está fuera de Git, así que el modelo no se versiona.

## Pendientes

1. Aprobación de Alex sobre la voz (timbre, velocidad, acento) y sobre la música.
2. Decidir si la identidad sonora (`chime`) se adopta como firma oficial de la marca; hoy solo existe en la campaña P1.
3. Si se aprueba una versión de 15 s, la música no necesita recorte: se corta en el compás 6 y se conserva el `chime`.

## Sistema P1-E (fase 4.2–4.5)

El quinto prototipo usa un sistema de audio propio con prefijo `p1e-`, para no alterar P1-D:

| Capa | Archivo | Diferencia con P1-D |
|---|---|---|
| Música | `p1e-bed.wav` (copia de `p1e-bed-a.wav`) | 110 BPM, 12 compases, cuatro secciones, motivo de tres notas, sidechain |
| Propuestas | `p1e-bed-a/b/c.wav` + `p1e-comparison.wav` | Tres timbres del mismo motor para elegir |
| Efectos | `p1e-*.wav` (10) | Clic de interfaz, tap en el cristal, riser, shimmer, sting de marca, foley de tela |
| Locución | `p1e-*.wav` (6) | Guion en `config/locucion-p1e.json`, lexicón en `config/locucion-lexicon.json` |
| Mezcla | `remotion/src/p1e/audio.tsx` | Ducking por frame con ataque y liberación declarados |

El detalle de la implementación, las tres propuestas y los niveles medidos están en `docs/produccion/AUDIO_EVOLUCION.md`. Los archivos de P1-D (`p1-bed.wav`, `p1-*.wav`) siguen intactos.
