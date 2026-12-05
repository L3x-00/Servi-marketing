# Flovia · MiniMax (imagen, video y voz)

Proveedor audiovisual de Servi vía Flovia MCP. Complementa a Higgsfield; no lo
reemplaza.

## Conexión

- Transporte: `https://api.flovia.dev/mcp` (Streamable HTTP).
- Autenticación: API key en la variable de entorno `FLOVIA_KEY`.
- Configuración del cliente: `~/.config/opencode/opencode.jsonc` con
  `oauth: false` y cabecera `Authorization: Bearer {env:FLOVIA_KEY}`.
- La clave no se guarda en el repositorio, ni en documentos, ni en el chat.
- Requisito: la clave debe permitir el servicio `minimax`.

### Requisito de entorno (fallo observado el 2026-12-01)

El proceso que ejecuta OpenCode debe **heredar** `FLOVIA_KEY` en su entorno. Si la
variable se define con `setx` después de abrir la aplicación, el servidor en
ejecución no la ve, `{env:FLOVIA_KEY}` queda vacío y la conexión termina
autenticándose con la credencial OAuth antigua.

Síntoma exacto: `flovia_status` responde normal, pero `flovia_minimax_image`,
`flovia_minimax_video` o `flovia_minimax_speech` devuelven:

```json
{"ok":false,"explanation":{"code":"not_configured","executed":"no",
 "meaning":"This MiniMax tool needs a Flovia key, because its file is downloaded with one.
 Nothing was generated or charged."}}
```

Nada se genera y nada se cobra en ese caso. Lo importante es **no cambiar el
`operation_id`**: la operación no llegó a ejecutarse.

Verificación antes de reintentar:

1. Abrir una terminal nueva y comprobar que `$env:FLOVIA_KEY` (PowerShell) o
   `%FLOVIA_KEY%` (cmd) imprime la clave.
2. Si la terminal nueva no la ve, reiniciar la sesión de Windows o Explorer:
   Explorer conserva el entorno anterior y las aplicaciones que lanza tampoco lo
   ven.
3. Abrir OpenCode desde esa terminal y ejecutar `opencode mcp list`.
4. Alternativa si persiste: `opencode mcp logout flovia` para eliminar la
   credencial OAuth y dejar la API key como único método.

## Presupuesto y cuota
- Presupuesto autorizado: **$0.00**.
- Modo: solo cuota gratuita. No se compran planes ni créditos.
- Las generaciones descuentan de las ventanas gratuitas compartidas
  (5 horas, semanal, mensual), las mismas que el resto de servicios medidos de
  la cuenta.
- Sin saldo comprado ni plan, una llamada que la cuota no cubra se rechaza
  antes de enviarse (`free_only_exhausted`) y no se cobra nada.
- `spend_mode` sigue en `allow_paid`, pero no existe fuente de cobro.
- Flovia no publica el costo estimado de una generación antes de enviarla. El
  consumo se lee en `flovia_status` después de cada clip (`free_pct_of_week`,
  `resets_at`).

## Capacidades reales (verificadas en el esquema de las herramientas)

| Herramienta | Modelo | Salida | Límites |
|---|---|---|---|
| `flovia_minimax_image` | MiniMax H3 Image | 1 JPEG | prompt ≤ 2000 caracteres; 9:16 nativo en 1536×2720 |
| `flovia_minimax_video` | MiniMax H3 | 1 video 768P | solo texto; 4, 6 u 8 s; 9:16 disponible; sin audio; respuesta `pending` |
| `flovia_minimax_speech` | MiniMax Speech 2.8 | MP3 | ≤ 1000 caracteres; voces fijas; `turbo` o `hd` |
| `flovia_minimax` | MiniMax M3.1-Flash / M3 | texto | no aplica a producción audiovisual |

### Restricciones que condicionan la dirección creativa

1. **Video solo desde texto.** No hay imagen inicial ni referencias. No se puede
   fijar el primer fotograma, así que la continuidad se resuelve con lenguaje de
   cámara, luz y montaje, no con identidad de personajes.
2. **Clips de 4, 6 u 8 segundos.** Un reel de 15 s se arma con varios clips y se
   ajusta en edición.
3. **768P nativo.** Se escala a 1080×1920 en posproducción.
4. **Un solo movimiento de cámara por clip.** Pedir varios produce deriva.
5. **Sin audio.** Música, foley y voz se resuelven en edición.
6. **Sin voz en español.** MiniMax Speech 2.8 solo ofrece voces fijas en inglés
   y japonés. No se usa para narración en español.
7. **Asincronía.** El video responde `pending` con `lookup_id`; se consulta con
   `flovia_lookup` y puede tardar minutos.

## Protocolo de producción

1. Plan aprobado en `production-plan-flovia.md` de la campaña.
2. Prompts listos en `prompts-minimax.md`, con `operation_id` fijado antes de
   enviar.
3. Autorización explícita de Alex para **una** variante por clip.
4. Ejecución de una sola generación.
5. Lectura de `flovia_status`: porcentaje de ventana usado y saldo comprado.
6. Registro en `generation-log.csv`.
7. Descarga del original a `storage/generations/flovia/`.
8. Revisión del clip contra sus criterios de aceptación antes de generar el
   siguiente.

## Idempotencia

- Cada generación usa un `operation_id` único y estable, guardado antes de
  enviar.
- Si el resultado queda `pending` o `unknown`, se conserva el mismo
  `operation_id` y se consulta con `flovia_lookup`. Nunca se genera de nuevo con
  un id nuevo sin autorización: eso se factura otra vez.

## Almacenamiento

- Originales: `storage/generations/flovia/{campaign_id}/{scene_id}/`.
- Nombres: `{tool_short}_{model_slug}_{YYYYMMDD-HHmmss}_{scene}_v{variant}.{ext}`.
- Nunca se sobrescribe un original.
- `storage/` está excluido de Git: los binarios no se versionan.

## Registro

`generation-log.csv` de la campaña, con los campos definidos en
`config/flovia.yaml` (`logging.required_fields`): incluye `operation_id`,
`parameters`, `lookup_id`, `output_path`, `free_window_pct_after` y `bought_usd`.

## Clasificación de assets

- Imagen o video generado: `SYNTHETIC`.
- Pieza final con logo, textos y captura real: `MIXED`.
- Las personas sintéticas no se presentan como proveedores reales ni como
  testimonios.
