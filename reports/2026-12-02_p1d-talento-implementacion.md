# P1-D “Tu talento merece ser visto” — informe de implementación y pruebas

Cuarto prototipo audiovisual de la campaña de captación general de proveedores (Junín). Este informe cubre qué se construyó, con qué se probó, qué mide el archivo final y qué queda pendiente de decisión.

- Fecha: 2026-12-02
- Composición: `Servi-P1-D-Talento`
- Archivo: `storage/exports/2026/12/2026-07-19_captacion-general-proveedores-junin/Servi-P1-D-Talento.mp4`
- Presupuesto ejecutado: **$0.00** (sin generaciones externas, sin créditos)

## Resultado

| Métrica | Valor |
|---|---|
| Resolución | 1080 × 1920 (9:16) |
| Frame rate | 30 fps |
| Duración | 28,10 s (840 frames) |
| Video | H.264, 2,70 Mbps |
| Audio | AAC, 48 kHz, estéreo, 191 kbps |
| Tamaño | 10.137.791 bytes (9,67 MB) |
| Loudness | −14,16 LUFS integrado |
| Pico | −1,29 dBTP |
| SHA-256 | `F2DCFF603C86BDD8C452757B7EC03B38EFBF3667231B6F9E55B6324738CF8891` |

Los tres prototipos anteriores siguen intactos y renderizados: A 20,8 s, B 22,0 s, C 21,0 s. El cuarto no los reemplaza.

## Qué se construyó

### 1. Catálogo y saneamiento de capturas

Once capturas revisadas y medidas. Diez copias saneadas en `storage/assets/capturas-app/saneadas/` con manifiesto de SHA-256; los originales no se tocaron.

- Se descartan los dos perfiles públicos de un negocio real (nombre, teléfono, dirección, fotos del local).
- Panel y estadísticas se muestran siempre con **“Datos de demostración”**; en el panel se difumina además la línea “Consultar precio”, porque las cotizaciones no se publicitan en esta campaña.
- El formulario de registro es el corazón de la escena 03: tres zonas reales (especialidades, descripción, fotos) con foco animado.
- Documento: `docs/produccion/CAPTURAS_APP_CATALOGO.md`.

### 2. Seis personajes

Biblioteca SVG por capas en `remotion/src/p1/Character.tsx`: seis oficios, cada uno con vestuario, objeto, paleta y firma propios. Rig de respiración, balanceo, cabeza, parpadeo y boca. Poses `idle`, `wave`, `present`, `point`.

- Sin nombres, negocios ni testimonios en pantalla: solo la etiqueta del oficio.
- Ofi **no** se usa: no existe un asset oficial aislado y redibujarlo violaría la regla de marca.
- Documento: `docs/produccion/PERSONAJES.md` (incluye prompts para una fase 3D autorizada).

### 3. Sistema de audio

- Música original sintetizada: 92 BPM, La menor, 12 compases, pad + bajo + pluck + percusión (`scripts/build-audio.mjs`).
- Seis efectos originales: whoosh, tap, pop, swipe, impact, chime.
- Locución local con Piper 1.8.0, voz `es_MX-claude-high`, seis pistas a −16 LUFS.
- Ducking determinista por frame, sin estado (`remotion/src/p1/audio.tsx`).
- Normalización final a −14 LUFS con `--normalize` (loudnorm de dos pasadas, `-c:v copy`).
- Documento: `docs/produccion/AUDIO.md`.

### 4. Animación

- Seis actos con cortina (`CurtainReveal`) y solape de 26 frames: ningún corte deja dos titulares a medio dibujar.
- Entradas por resorte (`soft`, `snappy`), titulares con máscara (`RevealLine`), zoom y paneo por keyframes en el panel.
- Teléfonos con `DeviceFrame` y recorte `{x: 22, y: 90, width: 831, height: 1708}` para quitar el aviso “Plan Estándar activo”.
- Anillo naranja sobre el perfil: gráfica de campaña, no interfaz de la app.
- Sin `Math.random()` ni estado: cada frame se renderiza aislado y da siempre lo mismo.

### 5. Documentación

| Documento | Contenido |
|---|---|
| `docs/produccion/CAPTURAS_APP_CATALOGO.md` | Las 11 capturas, derivados, restricciones y zonas |
| `docs/produccion/PERSONAJES.md` | Dirección de arte, seis fichas, continuidad, prompts, evaluación de Ofi |
| `docs/produccion/AUDIO.md` | Música, locución, efectos, ducking, licencias, normalización |
| `docs/produccion/PLAN_GENERACION.md` | Plan de generación por etapas, control de gasto, autorización |
| `campaigns/.../guion-p1d-talento.md` | Guion del anuncio y guion de locución con tiempos |
| `campaigns/.../storyboard-p1d-talento.md` | Storyboard plano por plano en frames |

## Pruebas ejecutadas

| Prueba | Comando | Resultado |
|---|---|---|
| TypeScript | `npx tsc --noEmit` (en `remotion/`) | Sin errores |
| Lint | `npm run video:check` | ESLint + tsc limpios |
| Auditoría audiovisual | `npm run video:readiness` | 10 PASS, 0 WARNING, 0 BLOCKER |
| Composición registrada | `node scripts/render-video.mjs --list` | `Servi-P1-D-Talento` 840 frames, 1080 × 1920, 30 fps |
| Render | `render-video.mjs --id Servi-P1-D-Talento --normalize` | OK, audio normalizado desde −18,27 LUFS |
| Contenedor | `ffprobe` | h264 + aac, 48 kHz estéreo, 28,10 s |
| Assets oficiales | `npm run video:assets` | 18 recursos sincronizados y firmados |
| Revisión visual | Stills en frames 2, 5, 7, 11, 16, 21, 23, 26, 27 y del corte en 113–126 | Sin cortes sucios ni texto tapado |

La revisión visual se hizo sobre frames extraídos del MP4 final, no solo del Studio. Se corrigieron en el camino: el arranque en blanco (el primer acto estaba envuelto en la cortina y dejaba dos frames vacíos), el corte seco al cierre (ahora entra con cortina crema), el desplazamiento del titular de oficios (se cortaba contra el logo), la cortina (dejaba ver dos escenas), los `SFX` desalineados tras mover los actos, y los objetos de los personajes del cierre (tapaban el CTA).

## Cumplimiento de reglas

| Regla | Estado |
|---|---|
| Formato 9:16, 1080 × 1920, 25–30 s, 30 fps | Cumple (28,10 s) |
| Presupuesto $0.00 | Cumple; sin generaciones externas |
| Capturas catalogadas, originales intactos | Cumple; 10 derivados + manifiesto |
| Panel y estadísticas marcados como demostración | Cumple; cápsula visible en toda la escena 05 |
| Datos personales y teléfonos saneados | Cumple; perfiles de terceros descartados |
| Seis personajes 3D estilizados definidos | Cumple como dirección de arte + set SVG; render 3D queda como mejora opcional |
| Ofi solo con recursos oficiales | No se usó: no hay asset aislado |
| Animación avanzada en Remotion | Cumple: capas, cortina, parallax, zoom, motion graphics, marca |
| Audio reutilizable con ducking y normalización | Cumple; documentado y reproducible |
| Sin promesas de clientes, ingresos ni resultados | Cumple |
| Sin métricas ficticias presentadas como reales | Cumple |
| Logo sin alterar | Cumple; asset oficial |
| Tres prototipos previos intactos | Cumple |
| Nada publicado | Cumple |

## Pendientes

1. **Aprobación de Alex** de guion, voz, música y personajes.
2. **Incorporar “Tu talento merece ser visto”** a `brand/approved-messages.md`: se usa por pedido directo, pero el listado de marca todavía no lo contiene.
3. **Asset oficial de Ofi** (SVG o PNG ≥ 2000 px) si se quiere sumar como guía.
4. **Permiso escrito de un negocio** si se quiere mostrar un perfil público real en lugar de la pantalla de edición.
5. **Decidir si se ejecuta la Etapa 1** de `PLAN_GENERACION.md` (seis personajes 3D), con autorización previa y solo ventana gratuita.
6. **Versión de 15 s** si se necesita un corte más corto para pauta.

Nada de esto se ejecutó: el prototipo queda para revisión.
