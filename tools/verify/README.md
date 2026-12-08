# Suite de verificación de integración (IA local)

Demuestra que **cada herramienta llama a la siguiente** y que la cadena
completa funciona de extremo a extremo antes de producir contenido:

    texto → Piper (es_ES-davefx-medium) → WAV
          → Rhubarb Lip Sync (visemas Preston Blair)
          → rhubarb_to_servi.py (timeline Servi)
          → Blender + lipsync_probe.py (rostro AnimKit) → stills
          → FFmpeg (MP4 vertical de ensamble)

    prompt → sd-cli/sd.exe + DreamShaper (CUDA) → PNG

## Cómo se corre

Desde la raíz del repositorio (`D:\servi-marketing`), en PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File tools\verify\verify.ps1
```

Opciones:

| Bandera | Efecto |
|---|---|
| `-Root <ruta>` | raíz del proyecto (por defecto `D:\servi-marketing`) |
| `-Only t4` | corre solo una prueba (`t0`…`t7`); reutiliza artefactos de corridas previas |
| `-SkipImage` | omite la prueba T5 (sd-cli/DreamShaper) |

## Pruebas

| ID | Qué verifica | Criterio PASS |
|---|---|---|
| t0 | Descubrimiento de todas las herramientas | todas las rutas resueltas |
| t1 | Piper + voz DaveFX: texto → WAV | WAV con duración y peso válidos; revisa el MODEL_CARD de la voz (cadena CC0; evidencia versionada en `docs/produccion/VOZ_DAVEFX_MODEL_CARD.md`) |
| t2 | Rhubarb: WAV → mouthCues | JSON con ≥ 5 cues (analiza con `-r phonetic`) |
| t3 | Conversión a timeline Servi | `visemes_servi.json` con estados |
| t4 | Blender: visemas sobre el rostro AnimKit | ≥ 3 stills + `resumen.json` con `ok: true` |
| t5 | sd-cli + DreamShaper (CUDA) | PNG válido; CUDA confirmado en el log (sin CUDA = WARN) |
| t6 | FFmpeg: stills + voz → MP4 | MP4 vertical reproducible |
| t7 | Entorno Remotion + OpenCode | node, remotion y configuración del agente presentes |

## Salidas

Todo cae en `storage/qa/local-ai/` (excluido de Git):

- `resultado.md` y `resultado.json` — reporte de la corrida
- `voz/` — línea de prueba y WAV de Piper
- `labios/` — JSON de Rhubarb, timeline Servi, stills, `probe_lipsync.blend`, `resumen.json`
- `imagen/` — PNG de prueba de SD y logs
- `ensamble/` — MP4 de la cadena completa

## Configuración

`config.json` permite fijar rutas explícitas (blender, piper, voz, rhubarb,
sd, sdModelo, python, animkit). Con valores vacíos la suite autodescubriente
busca en `tools/`, `storage/models`, `C:\Program Files` y el `PATH`.

Documentación completa (matriz, licencias, operación con OpenCode):
`docs/produccion/IA_LOCAL_INTEGRACION.md`.
