# Instrucciones para agentes

## Ámbito

Este repositorio es independiente de `oficio_app`.

No modificar, copiar ni ejecutar cambios dentro del repositorio principal de Servi salvo instrucción explícita del usuario.

## Inicio obligatorio

Antes de trabajar:

1. Leer `README.md`.
2. Leer `docs/MARCA_SERVI.md`.
3. Leer `docs/POLITICA_REALIDAD_IA.md`.
4. Leer `docs/FUNCIONES_PUBLICITABLES.md`.
5. Leer `docs/FLUJO_PRODUCCION.md`.
6. Revisar `config/project.json`.

## Cadena de IA local (permanente)

Toda la cadena corre por CLI local, con costo **$0.00** y sin APIs generativas
pagadas. El contrato completo (herramientas, criterios, licencias) está en
`docs/produccion/IA_LOCAL_INTEGRACION.md`; la suite es la fuente de verdad:

```powershell
powershell -ExecutionPolicy Bypass -File tools\verify\verify.ps1
```

Comandos canónicos de este equipo:

| Objetivo | Comando |
|---|---|
| Verificar la cadena | `powershell -ExecutionPolicy Bypass -File tools\verify\verify.ps1` |
| Voz | `tools\piper\Scripts\piper.exe -m tools\piper\voices\es_ES-davefx-medium.onnx -i in.txt -f out.wav` |
| Visemas (español) | `tools\rhubarb\Rhubarb-Lip-Sync-1.14.0-Windows\rhubarb.exe -f json -o labios.json -r phonetic voz.wav` |
| Timeline Servi | `python tools\verify\rhubarb_to_servi.py --in labios.json --out visemes_servi.json --fps 30` |
| Rostro sincronizado | `& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P blender\scripts\lipsync_probe.py -- --visemes visemes_servi.json` |
| Regenerar AnimKit | `& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P blender\scripts\build_animation_kit.py -- --character electricista --qa` |
| Render técnico Remotion | `cd remotion; npx remotion render src/index.ts Servi-Prueba-Vertical ..\storage\qa\local-ai\remotion\prueba-tecnica.mp4 --frames=0-59` |

Reglas que no se negocian:

- **Blender 5.2**: `Action.fcurves` ya no existe. Todo acceso a curvas pasa por
  `servi.curves` (`action_fcurves`, `action_frame_range`, `set_interpolation`).
  No escribir `action.fcurves` en ningún script nuevo.
- **Rostro**: las piezas `SRVC_*` se extraen de la geometría original
  (`servi.cartoon.extract_face_parts`); la apariencia aprobada no se recrea ni
  se superpone. El master `Servi-Electricista-Cartoon.blend` no se sobrescribe:
  se trabaja sobre derivados (`AnimKit`, `probe_lipsync.blend`, P3).
- **Rhubarb**: el análisis de voz en español se pide con `-r phonetic`.
- **Remotion**: los IDs reales son `Servi-Prueba-Vertical`,
  `Servi-Prueba-Cuadrada`, `Servi-Prueba-Horizontal` e `Servi-Intro-Marca-*`.
- **Artefactos**: binarios, modelos, `.blend` y generados viven en `storage/`
  o `tools/` y no entran a Git. Los reportes de la suite quedan en
  `storage/qa/local-ai/`.
- Tras actualizar una herramienta o modelo, volver a correr la suite y archivar
  el reporte. Si un criterio falla, documentar el bloqueo real; no maquillar
  el resultado.

## Reglas de seguridad operativa

- No consumir créditos sin autorización expresa.
- No generar más de una variante pagada salvo autorización.
- No sobrescribir originales.
- No publicar automáticamente.
- No inventar datos.
- No recrear el logo.
- No usar fotos reales sin registro de autorización.
- No presentar una persona sintética como proveedor real.
- No promocionar App Store.
- No promocionar funciones ocultas o no activas.
- No afirmar cobertura fuera de Junín sin evidencia.

## Archivos pesados

Los binarios se guardan en `storage/`, excluido de Git.

Git solo debe versionar:

- documentación;
- briefs;
- prompts;
- copies;
- manifiestos;
- metadatos;
- plantillas;
- scripts.

## Flujo obligatorio por campaña

Cada campaña debe tener:

- `campaign.yaml`
- `brief.md`
- `facts.md`
- `assets.csv`
- `script.md`
- `storyboard.md`
- `prompts.md`
- `generation-log.csv`
- `review.md`
- `copies.md`
- `metrics.csv`

## Autorización

Antes de ejecutar Higgsfield o cualquier herramienta pagada, mostrar:

- herramienta;
- modelo;
- formato;
- duración;
- cantidad de variantes;
- objetivo;
- costo o consumo estimado si está disponible.

Esperar autorización expresa.

## Resultado

Guardar todo en una carpeta de campaña con nombre:

`YYYY-MM-DD_tipo_slug`

Ejemplo:

`2026-07-18_reel_captacion-gasfiteros`
