# Voz `es_ES-davefx-medium` — model card y procedencia

Evidencia versionada de la licencia de la voz usada por Piper en la cadena de
IA local. La copia oficial vive junto al modelo (`tools/piper/voices/MODEL_CARD`,
fuera de Git porque `/tools/piper/` está ignorado); este archivo conserva el
contenido y la verificación para que queden en el repositorio.

## Model card (fuente: rhasspy/piper-voices)

- Idioma: `es_ES` (español de España)
- Hablantes: 1
- Calidad: `medium`
- Frecuencia de muestreo: 22.050 Hz
- Dataset: <https://github.com/OHF-Voice/voice-datasets> — licencia **CC0**
- Entrenamiento: **fine-tune desde el modelo base `rdh`** (medium; `nl_BE`, un
  hablante flamenco, CC0), con MRD y SDP
- Ajustes de inferencia por defecto: `noise_scale 0.5`, `noise_w 0.333`
- Requiere Piper 1.5 o superior

Fuente exacta:
<https://huggingface.co/rhasspy/piper-voices/blob/main/es/es_ES/davefx/medium/MODEL_CARD>

## Verificación de la copia local (2026-12-08)

| Dato | Valor |
|---|---|
| Archivo | `tools/piper/voices/es_ES-davefx-medium.onnx` |
| Tamaño | 63.221.984 bytes (coincide con el publicado) |
| SHA-256 local | `D2C9224E122321AAC3C33343957FFF4D0F465226CB74C66B0F520CA3F8C0DD07` |
| SHA-256 publicado (LFS) | `d2c9224e122321aac3c33343957fff4d0f465226cb74c66b0f520ca3f8c0dd07` |
| Config local | `tools/piper/voices/es_ES-davefx-medium.onnx.json` |
| SHA-256 del config | `7D82D069ECCCA0F87963BD23C33166FE1EF6D24A6B231543931BFE692397F256` |

**Resultado**: la copia local es byte a byte el archivo oficial. El linaje CC0
(`rdh` → `davefx`) queda confirmado por el `MODEL_CARD`. La prueba `t1` de
`tools/verify/verify.ps1` acepta como evidencia tanto el `MODEL_CARD` local
como este documento versionado.

## Por qué importa

piper1-gpl re-entrenó varias voces a finales de 2026 para limpiar cadenas con
base `lessac`. Una copia descargada antes del re-entrenamiento **no califica**
aunque tenga el mismo nombre de archivo. Por eso la verificación exige que la
evidencia cite la base `rdh`; si citara `lessac`, la suite emite WARN y pide
re-descargar la voz desde `rhasspy/piper-voices`.
