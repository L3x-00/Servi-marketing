# Verificación de integración: herramientas de IA local

Estado: **suite validada en el equipo — PASS 8 / WARN 0 / FAIL 0 / SKIP 0
(2026-12-08)** · Actualizado: 2026-12-08

Regla de la fase (mandato de Alex): **antes de seguir produciendo contenido,
todo tiene que estar conectado — cada herramienta debe poder llamar a la
siguiente, sincronizadas, y la generación multimedia debe funcionar de extremo
a extremo, de la forma más viable y recomendable**. Este documento define qué
significa «conectado» para las herramientas locales de IA, cómo se verifica, y
qué licencias cubren cada pieza. La suite que lo ejecuta es
`tools/verify/verify.ps1`.

Principios heredados: $0.00 de costo (todo local, sin APIs pagadas), no
reinstalar lo que ya funciona, no modificar entregas aprobadas (FASE 4.6.4 y
4.7 intactas), y binarios/modelos/generados fuera de Git.

## La cadena completa

    ┌───────────────────────────── OpenCode (agente único) ─────────────────────────────┐
    │  llama TODO por CLI; esta suite es el contrato de esas llamadas                   │
    └───────────────────────────────────────────────────────────────────────────────────┘

    texto ──► Piper (voz es_ES-davefx-medium) ──► WAV ──┬─► FFmpeg loudnorm ──► Remotion (master)
                                                        └─► Rhubarb (mouthCues A–X)
                                                              └─► rhubarb_to_servi.py (timeline Servi)
                                                                    └─► Blender (rostro AnimKit)
                                                                          └─► stills/frames ──► FFmpeg/Remotion
    prompt ──► sd-cli + DreamShaper (CUDA) ──► PNG (referencias, props, exploración)
    Open Generative AI (Electron, MIT) ──► estudio GUI de exploración (opcional, no automatiza)

## Componentes y cómo se llaman entre sí

| Herramienta | Dónde vive | La llama | Entrada | Salida | Papel |
|---|---|---|---|---|---|
| Piper 1.9 | `tools/piper/` (o `python -m piper`) | suite T1, `scripts/build-voice.mjs`, `scripts/build-voice-cast.mjs` | texto UTF-8 | WAV | voz local en español |
| Rhubarb Lip Sync 1.14 | `tools/rhubarb/` | suite T2, `scripts/build-voice-cast.mjs --lipsync` | WAV | JSON `mouthCues` (Preston Blair) | sincronía de labios |
| `rhubarb_to_servi.py` | `tools/verify/` | suite T3, `build-voice-cast.mjs --lipsync` | JSON Rhubarb | timeline Servi (presets + boca) | traducción visemática |
| `voice_metrics.py` | `tools/verify/` | humano / documentación | WAV (+ texto) | F0 (YIN), voz sonora, ritmo | medición objetiva del casting |
| `lipsync_probe.py` | `blender/scripts/` | suite T4, `build-voice-cast` (manual) | timeline Servi + AnimKit | stills + `.blend` derivado | la voz conduce la cara |
| stable-diffusion.cpp | `tools/` (sd-cli/sd.exe, CUDA 12) | suite T5 | prompt + DreamShaper 8 | PNG | imagen local |
| Blender 5.2 | `C:\Program Files\...` | T4, builders FASE 4.x | scripts Python | `.blend`, PNG | motor 3D del personaje |
| Remotion + FFmpeg | `remotion/` + PATH | T6, `scripts/render-video.mjs` | assets + audio | MP4 9:16 | edición y master |
| Open Generative AI | `tools/Open-Generative-AI/` | humano (GUI) | prompts | imágenes/video | exploración creativa |

La FASE 4.7 dejó documentado («Límites conocidos» de `ANIMACION_COMEDIA.md`)
que los pilotos P3 son mudos por diseño y que la boca «O» podría ser base de
un visema simple: **esta integración convierte ese pendiente en cadena
probada** sin tocar rig ni malla — solo `servi.expressions`.

## Cómo correr la suite

```powershell
# desde D:\servi-marketing (PowerShell)
powershell -ExecutionPolicy Bypass -File tools\verify\verify.ps1

# sin la prueba de imagen (si el modelo aún no está listo)
powershell -ExecutionPolicy Bypass -File tools\verify\verify.ps1 -SkipImage

# solo el eslabón de Blender, reutilizando artefactos de una corrida previa
powershell -ExecutionPolicy Bypass -File tools\verify\verify.ps1 -Only t4
```

Duración esperada: 2–5 minutos (la prueba de SD domina). Salida: exit code `0`
sin FAIL, `1` con alguno.

### Qué produce (todo en `storage/qa/local-ai/`, fuera de Git)

| Ruta | Contenido |
|---|---|
| `resultado.md` / `resultado.json` | reporte de la corrida (estados, rutas, artefactos) |
| `voz/` | línea de prueba, WAV de DaveFX, log de Piper |
| `labios/` | JSON de Rhubarb, timeline Servi, stills `visema_*.png`, `probe_lipsync.blend`, `resumen.json` |
| `imagen/` | `prueba-sd.png` y logs del motor |
| `ensamble/` | `prueba-e2e.mp4` (la cadena completa cerrada) |

### Corrida certificada (2026-12-08)

| Prueba | Resultado |
|---|---|
| t0 Descubrimiento | PASS — blender, piper, voz, rhubarb, sd, python, ffmpeg, ffprobe, node |
| t1 Piper | PASS — WAV de 6,5 s; cadena CC0 confirmada (`rdh` en el MODEL_CARD local) |
| t2 Rhubarb | PASS — 50 `mouthCues` con `-r phonetic` (reconocedor para español) |
| t3 Conversión | PASS — 50 estados Servi listos para Blender |
| t4 Blender rostro | PASS — 5 stills con la boca siguiendo la voz |
| t5 SD + CUDA | PASS — PNG de 104 KB; CUDA activo en la GTX 1650 |
| t6 Ensamble FFmpeg | PASS — MP4 vertical de 6 s |
| t7 Entorno | PASS — node v24.14.0, remotion 4.0.548, opencode v2.4.5 |

Reporte archivado en `storage/qa/local-ai/resultado.md` (fuera de Git).

### Prueba técnica de Remotion (fuera de la suite)

Además de la suite, se ejecutó un render mínimo real para cerrar el eslabón de
edición (sin producir una pieza de campaña):

```powershell
cd remotion
npx remotion still src/index.ts Servi-Prueba-Vertical ..\storage\qa\local-ai\remotion\prueba-still.png --frame=30
npx remotion render src/index.ts Servi-Prueba-Vertical ..\storage\qa\local-ai\remotion\prueba-tecnica.mp4 --frames=0-59
```

Resultado: still PNG válido y MP4 H.264 1080×1920, 30 fps, 60 frames, 2,00 s.
Los IDs reales del proyecto son `Servi-Prueba-Vertical`, `Servi-Prueba-Cuadrada`,
`Servi-Prueba-Horizontal` e `Servi-Intro-Marca-*`; `Servi-Prueba` a secas no
existe. Artefactos en `storage/qa/local-ai/remotion/` (fuera de Git).

## Matriz de pruebas y criterios

| ID | Prueba | PASS si | FAIL/SKIP típico |
|---|---|---|---|
| t0 | Descubrimiento | se resuelven blender, piper, voz, rhubarb, python, ffmpeg, ffprobe, node | FAIL: falta una pieza → fijar `tools/verify/config.json` |
| t1 | Piper → WAV | WAV con duración y peso válidos; revisa el MODEL_CARD de la voz | WARN si la copia local de la voz desciende de lessac (ver licencias) |
| t2 | Rhubarb → mouthCues | ≥ 5 cues en el JSON (se ejecuta con `-r phonetic` para español) | FAIL: ver `labios/rhubarb.log` |
| t3 | Conversión Servi | `visemes_servi.json` con estados | FAIL: ver `labios/conversion.log` |
| t4 | Blender rostro | ≥ 3 stills y `resumen.json` con `ok: true` | FAIL si falta el AnimKit: regenerar con `build_animation_kit.py` |
| t5 | SD + CUDA | PNG válido y «CUDA» en el log | WARN si genera por CPU; SKIP si `-SkipImage` o no hay binario/modelo |
| t6 | Ensamble FFmpeg | MP4 vertical reproducible | SKIP si faltan WAV o stills |
| t7 | Remotion + OpenCode | node, remotion y config del agente presentes | WARN por `node_modules` ausente (`npm install` en `remotion/`) |

**Re-ejecutar la suite tras actualizar cualquier herramienta o modelo.** La
cadena es aditiva: T1 usa el WAV de la corrida actual o previa, T2 el de T1, y
así — por eso `-Only` permite re-probar un eslabón sin repetir todo.

## Licencias (verificadas en la fuente, 2026-12-08)

| Pieza | Licencia | Uso comercial | Fuente verificada |
|---|---|---|---|
| Rhubarb Lip Sync 1.14 | **MIT** | Sí; además «los datos de lip sync generados pertenecen al usuario» | github.com/DanielSWolf/rhubarb-lip-sync (`LICENSE.md`) |
| stable-diffusion.cpp | **MIT** | Sí | github.com/leejet/stable-diffusion.cpp |
| DreamShaper 8 (Lykon) | **CreativeML Open RAIL-M** | Sí, con restricciones de uso responsable (nada ilegal/dañino) | huggingface.co/Lykon (model card) |
| Piper (motor) | MIT (rhasspy/piper, archivado) o GPL-3.0 (OHF-Voice/piper1-gpl, desarrollo activo) según la copia | Sí: el audio producido no incorpora código del motor | github.com/rhasspy/piper · github.com/OHF-Voice/piper1-gpl |
| Voz `es_ES-davefx-medium` | **Cadena CC0** (dataset propio CC0, fine-tune desde `nl_BE-rdh-medium` CC0) | Sí — está listada en el `COMMERCIAL_USE.md` de piper1-gpl | github.com/OHF-Voice/piper1-gpl/blob/main/docs/COMMERCIAL_USE.md |
| Open Generative AI (Anil-matcha) | MIT | Sí | github.com/Anil-matcha/Open-Generative-AI |
| Blender / Remotion / FFmpeg / Three.js | GPL-2+ / licencia Remotion / LGPL-GPL / MIT | Ya verificados en fases previas | `docs/ESTADO_ACTUAL_Y_TECNOLOGIAS.md`, CHANGELOG 2026-12-02 |

**Nota sobre la voz DaveFX**: piper1-gpl re-entrenó varias voces a finales de
2026 para limpiar cadenas con base lessac; una copia descargada antes del
re-entrenamiento **no califica** aunque tenga el mismo nombre de archivo. El
`MODEL_CARD` junto al `.onnx` debe citar la base `rdh`. La prueba T1 lo
comprueba automáticamente: si cita `rdh` → PASS con «cadena CC0 confirmada»;
si cita `lessac` → WARN con instrucción de re-descargar desde
`rhasspy/piper-voices`; si no hay MODEL_CARD → PASS con aviso de verificación
manual. La evidencia versionada (contenido del model card + SHA-256 de la copia
local) está en `docs/produccion/VOZ_DAVEFX_MODEL_CARD.md`; la suite acepta
cualquiera de las dos fuentes.

## Reglas operativas de la integración

1. **OpenCode no consume APIs pagadas**: todo pasa por CLI local. Los comandos
   canónicos del agente quedan en la tabla siguiente.
2. **Ningún binario, modelo ni generado entra a Git**: `.gitignore` cubre
   `/tools/` pesado, `*.onnx`, `*.safetensors`, `*.gguf`, `*.ckpt`, `*.exe`,
   `*.dll` y `/storage/qa/local-ai/`. En Git solo viven scripts y esta
   documentación.
3. **El AnimKit y las variantes aprobadas no se tocan**: la sonda guarda su
   propio derivado (`probe_lipsync.blend`) en el directorio de QA.
4. **La app Open Generative AI es GUI**: sirve para exploración creativa
   humana; la producción automatizada es la cadena CLI anterior.
5. Tras cualquier actualización de herramienta o modelo, la suite se corre de
   nuevo y su reporte se archiva en `storage/qa/local-ai/`.

### Comandos canónicos para OpenCode

| Objetivo | Comando |
|---|---|
| Verificar toda la cadena | `powershell -ExecutionPolicy Bypass -File tools\verify\verify.ps1` |
| Voz de una línea | `tools\piper\Scripts\piper.exe -m tools\piper\voices\es_ES-davefx-medium.onnx -i in.txt -f out.wav` |
| Visemas (español) | `tools\rhubarb\Rhubarb-Lip-Sync-1.14.0-Windows\rhubarb.exe -f json -o labios.json -r phonetic voz.wav` |
| Timeline Servi | `python tools\verify\rhubarb_to_servi.py --in labios.json --out visemes_servi.json --fps 30 [--preset happy]` |
| Voces del elenco (estado) | `node scripts\build-voice-cast.mjs --check` |
| Muestras del elenco | `node scripts\build-voice-cast.mjs` |
| Visemas de las muestras | `node scripts\build-voice-cast.mjs --lipsync` |
| A/B de casting | `node scripts\build-voice-cast.mjs --ab` |
| Métrica de voz | `python tools\verify\voice_metrics.py --selftest` |
| Métricas por personaje | `python tools\verify\voice_metrics.py --manifest storage\audio\voces\manifest.json --out storage\qa\elenco-voces\metricas-voz.json` |
| Página de escucha | `node scripts\build-listening-page.mjs` → `storage\qa\elenco-voces\escucha.html` |
| Variantes de naturalidad | `node scripts\build-voice-cast.mjs --variants` → `storage\qa\elenco-voces\variantes\` |
| Rostro sincronizado | `& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P blender\scripts\lipsync_probe.py -- --visemes visemes_servi.json` |
| Regenerar AnimKit | `& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P blender\scripts\build_animation_kit.py -- --character electricista --qa` |
| Imagen de referencia | `tools\open-generative-ai-data\bin\sd-cli.exe -m tools\open-generative-ai-data\models\DreamShaper_8_pruned.safetensors -p "<prompt de marca>" -o ref.png --steps 20` |
| Render técnico Remotion | `cd remotion && npx remotion render src/index.ts Servi-Prueba-Vertical ..\storage\qa\local-ai\remotion\prueba-tecnica.mp4 --frames=0-59` |
| Master de campaña | `node scripts\render-video.mjs ...` (Remotion, flujo existente) |

## Qué hacer si una prueba falla

| Síntoma | Causa probable | Acción |
|---|---|---|
| t0 no encuentra una herramienta | carpeta con nombre distinto | fijar la ruta en `tools/verify/config.json` |
| t1 falla y el log habla de acentos | texto mal codificado por el pipe | la suite ya escribe UTF-8 y usa `--input_file`/stdin por archivo; ver `voz/piper.log` |
| t1 WARN «desciende de lessac» | copia de la voz anterior al re-entrenamiento | re-descargar `es_ES-davefx-medium` de `rhasspy/piper-voices` y reemplazar |
| t2 falla | WAV no soportado | Rhubarb acepta WAV 16-bit; Piper ya lo produce así — revisar `labios/rhubarb.log` |
| t4 falla «falta el AnimKit» | la variante 4.7 no está generada | `blender -b -P blender\scripts\build_animation_kit.py -- --character electricista --qa` |
| t5 genera pero WARN (sin CUDA) | binario compilado para CPU | bajar el build `cu12` de stable-diffusion.cpp |
| t7 WARN node_modules | dependencias de Remotion sin instalar | `cd remotion; npm install` |

## Límites conocidos

- **Mapeo visemático aproximado**: Rhubarb analiza con `-r phonetic` (reconocedor
  pensado para español) y el timeline Servi traduce Preston Blair a tres estados
  de boca (cerrada / abierta por escala / reposo). Los cierres (A) mantienen la
  boca en reposo en lugar de ocultar la sonrisa, para que el rostro aprobado no
  desaparezca al hablar. Es suficiente para verificar la cadena y para gags con
  voz; la fase de voces afinará el mapeo por fonema español si hace falta.
- **GTX 1650 (4 GB VRAM)**: SD 1.x y derivados (DreamShaper) a 512 px fluyen;
  SDXL puede requerir cuantización; modelos grandes (FLUX, video) quedan
  fuera por hardware.
- **El personaje mira a −Y** en el set P2/P3: la sonda de labios encuadra
  ese frente; si una variante futura cambia de orientación, se ajusta la
  cámara en `lipsync_probe.py`.
- **Open Generative AI no entra a la cadena CLI**: sus descargas (modelos) ya
  quedan cubiertas por los patrones de `.gitignore`.
