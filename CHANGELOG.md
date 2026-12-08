# Changelog

## 2026-12-08

- **Hoja de personaje del electricista**: se crearon `blender/scripts/character_sheet.py` y `blender/scripts/character_sheet_compose.py`. El primero renderiza veinte celdas desde el AnimKit aprobado con estudio neutro propio — cove circular (piso → pared sin arista) y cuatro luces de área —, EEVEE a 96 muestras, transformada `Khronos PBR Neutral` (elegida tras comparar AgX Punchy y Standard: preserva el naranja del chaleco sin quemar la piel) y encuadre por proyección de los vértices reales (`fit_cov`), que reemplaza al ajuste por caja envolvente. El segundo arma la lámina 3840 × 2160 con PIL (cabecera, títulos de fila, tarjetas, etiquetas en español ajustadas al ancho y pie de procedencia). Contenido: seis vistas generales con escala común, cinco detalles y nueve expresiones/poses; los retratos comparten una única cobertura de cámara. La herramienta de la celda «Manos con herramienta» es una malla de apoyo de una pieza construida por el script (`build_tool`), porque el prop de `animakit.add_screwdriver` deja el vástago separado del mango; el kit compartido no se tocó. Ninguna imagen se sintetizó ni se retocó de forma generativa: todo sale del mismo `.blend`, con costo $0.00. La lámina final queda en `storage/blender/characters/electricista/approval/character_sheet_final.png`, fuera de Git, y el procedimiento se documenta en `docs/produccion/HOJA_PERSONAJE.md` (registrado en el índice). El master `Servi-Electricista-Cartoon.blend` y el AnimKit no se guardaron ni modificaron; nada se publicó.

- **Blender 5.2.5 (raíz: `Action.fcurves` eliminado)**: el acceso a curvas se centralizó en `blender/scripts/servi/curves.py` (`action_fcurves`, `action_frame_range`, `set_interpolation`, `action_objects`), que lee `layers → strips → channelbags → fcurves`. Se adaptaron `servi/animakit.py`, `servi/expressions.py`, `p3/build_gag.py` y `pilot/anim.py`; el refinamiento de curvas (BEZIER/AUTO_CLAMPED) queda intacto. No se escribió ningún parche aislado ni se eliminó animación.
- **Sistema de expresiones (raíz: `classify()` contaba presencia de grupos de vértices y todo el Worker quedaba como «hand»)**: se reescribió la clasificación por nombre con suma de pesos como respaldo. `servi/cartoon.py` gana `extract_face_parts()`, que separa las islas reales de ojos, cejas y bigote-boca en `SRVC_Eye_L/R`, `SRVC_Brow_L/R` y `SRVC_Smile` (mismos materiales, pesos y posición) y las retira de `Worker_Head`; la apariencia aprobada no cambia y el master `Servi-Electricista-Cartoon.blend` no se sobrescribe. `expressions.prepare()` auto-extrae si faltan las piezas, y los 7 presets (`rest`, `happy`, `proud`, `surprise`, `focus`, `oops`, `blink`) vuelven a estar activos. El camino de superposición queda como opción `face_style="overlay"`.
- **Keyframing del rostro**: `apply()` coloca la escena en el frame antes de escribir y reevalúa después de keyframear; antes el depsgraph pisaba las claves nuevas con el estado viejo (la boca no se ocultaba/mostraba en la sonda de labios). Párpados y boca abierta se dimensionan a partir del ojo/boca reales extraídos.
- **Lip-sync en español**: Rhubarb se ejecuta con `-r phonetic`; el mapeo Preston Blair mantiene la boca en reposo en los cierres (A) en vez de ocultar la sonrisa, y la cámara de `lipsync_probe.py` encuadra el rostro real. El AnimKit se regeneró con 12 clips `SRV_*` y 7 presets.
- **Evidencia de licencia de la voz**: `docs/produccion/VOZ_DAVEFX_MODEL_CARD.md` versiona el model card de `es_ES-davefx-medium` (cadena CC0 `rdh` → `davefx`) y los SHA-256 de la copia local; `verify.ps1` acepta esa evidencia además del `MODEL_CARD` junto al `.onnx`.
- **Verificación final**: `tools/verify/verify.ps1` → PASS 8 / WARN 0 / FAIL 0 / SKIP 0. Render técnico real de Remotion (`Servi-Prueba-Vertical`, 1080×1920, 60 frames, 2,00 s). `AGENTS.md` y `opencode.jsonc` consolidan los comandos y reglas permanentes de la cadena local. Sin costo, sin reinstalaciones y sin publicar nada.

- Suite de verificación de integración de IA local (`tools/verify/`): `verify.ps1` recorre la cadena completa de extremo a extremo — Piper (voz `es_ES-davefx-medium`) → Rhubarb Lip Sync (visemas Preston Blair) → `rhubarb_to_servi.py` (timeline Servi) → `blender/scripts/lipsync_probe.py` (rostro AnimKit, stills) → FFmpeg (MP4 vertical de ensamble) — más la prueba de sd-cli + DreamShaper con CUDA, el entorno Remotion/OpenCode y el reporte `storage/qa/local-ai/resultado.md|resultado.json` (fuera de Git). Cumple el mandato de la fase: toda la cadena conectada, sincronizada y probada antes de producir contenido; soporta `-Only tN` y `-SkipImage`, y no reinstala nada.
- Se creó `blender/scripts/lipsync_probe.py`: aplica el timeline de visemas al rostro AnimKit usando exclusivamente `servi.expressions` (sin tocar rig ni malla), con estudio autónomo (mundo, cámara cercana, dos luces), stills en reposo/cierre/apertura máxima, blend derivado y `resumen.json`. Convierte en cadena probada el pendiente de visemas de la FASE 4.7.
- `.gitignore`: cubre los binarios de inferencia local (`*.exe`, `*.dll` y carpetas de stable-diffusion.cpp con nombre variable), corrige el comentario con encoding roto y elimina el bloque de credenciales duplicado.
- Licencias verificadas en la fuente (2026-12-08): Rhubarb Lip Sync MIT (y los datos de lip sync generados pertenecen al usuario), stable-diffusion.cpp MIT, DreamShaper 8 CreativeML Open RAIL-M (comercial con restricciones de uso responsable), voz `es_ES-davefx-medium` listada como cadena CC0 en el `COMMERCIAL_USE.md` de piper1-gpl (la suite comprueba el MODEL_CARD de la copia local: re-entrenamientos tardíos de 2026), motor Piper MIT/GPL-3.0 según la copia (el audio producido no incorpora código del motor) y Open Generative AI (Anil-matcha) MIT.
- Documentación: `docs/produccion/IA_LOCAL_INTEGRACION.md` (mapa de la cadena, matriz de pruebas, licencias, comandos canónicos para OpenCode y resolución de fallas); registrado en el índice de documentación.
- No se reinstaló ninguna herramienta que ya funcionaba, no se consumieron créditos, no se publicó nada; las salidas de verificación viven en `storage/qa/local-ai/`, fuera de Git.
- FASE 4.7 (sistema de animación y comedia): se creó `blender/scripts/servi/animakit.py`, lenguaje de actuación que generaliza el sistema del piloto P2 (Rig con IK de dos huesos y agarre de dedos, poses de P2 más poses nuevas de comedia —golpecito técnico, encogido, celebración, venia, estirón—, estados de luz absolutos `dim`/`day`/`bright`, destornillador emparentado a la muñeca, cámaras con marcadores, `polish()` con ease in/out AUTO_CLAMPED en todo y `hold()` para pausas cómicas, y `nla_strip()` para reutilizar clips).
- Se creó `blender/scripts/servi/expressions.py`: el rostro cartoon fijo de 4.6.4 pasa a ser keyframable sin tocar rig ni malla — orígenes centrados en cada pieza, párpado cerrado y boca abierta como piezas de intercambio (`hide_render` con interpolación CONSTANTE, lectura 2D), y 7 presets (`rest`, `happy`, `proud`, `surprise`, `focus`, `oops` asimétrico, `blink`) que clavan el estado completo de la cara por frame.
- Se creó `blender/scripts/servi/clips.py`: kit de 12 clips de actuación reutilizables como Acciones `SRV_*` (idle con respiración, saludo, pulgar arriba, inspección, golpecito, sorpresa, encogido, celebración, presentación, venia, mirar alrededor, limpiarse las manos), autorados en el origen para NLA; las 24 acciones del pack Quaternius se conservan intactas.
- Se creó `blender/scripts/build_animation_kit.py`: deriva la variante AnimKit del electricista (cadena Worker CC0 → cartoon 4.6.4 → AnimKit, sin tocar los anteriores), rinde hoja de control con `--qa` (expresiones + picos de clips) y registra manifiesto y catálogo.
- Se creó `blender/scripts/p3/build_gag.py`: tres pilotos de comedia en 1080×1920 sobre el set aprobado de P2, uno por marco narrativo — P3A «El apagón» (problema→solución, 270 f), P3B «La bombilla dudosa» (antes→después con payoff tardío, 250 f) y P3C «Un día de técnico» (día en la vida en 3 actos, 330 f) — con estructura gag→pausa→reacción, caras, luces, cámaras vivas y marcadores de corte.
- Manifiesto `library/items/servi-anim-kit-electricista.json` con `derived_from: servi-cartoon-electricista`; el builder completa `source`/`sha256`/`bytes` y los picos de cada clip al regenerar. El catálogo llega a 13 ítems. Documentación completa de la fase (guía de estilo con los doce principios, tabla de clips, librería de expresiones, pilotos, checklist QA y reconstrucción) en `docs/produccion/ANIMACION_COMEDIA.md`; el índice de documentación registra el documento.
- No se consumieron créditos, no se descargaron recursos nuevos, no se publicó nada; los binarios generados viven en `storage/`, fuera de Git. Nada se publica sin autorización expresa de Alex.
- FASE 4.6.4 (refinamiento cartoon y biblioteca de personajes): se creó `blender/scripts/servi/cartoon.py`, toolkit que convierte las bases Quaternius en variantes cartoon — sombreado suave, subsurf selectivo antes del Armature, relajado laplaciano con volumen, puntas de dedos redondeadas, cabeza levemente mayor por pesos, rostro cartoon superpuesto (ojos grandes, cejas, sonrisa, nariz, mejillas) emparentado al hueso Head, y materiales mate.
- Se creó `blender/scripts/servi/cast.py` (elenco: electricista en producción; gasfitero y técnico en borrador según `PERSONAJES.md`) y `blender/scripts/build_cartoon_cast.py`, que deriva variantes sin escribir los originales, rinde stills de control con `--qa` (turnaround, rostro, mano cerrada con cilindro, saludo y agachado) y registra manifiesto y catálogo.
- `blender/scripts/p2/build_scene.py` acepta `--worker` (usar la variante cartoon del electricista; rig y nombres de materiales intactos) y `--soft` (fuentes más grandes para sombras suaves).
- Manifiesto `library/items/servi-cartoon-electricista.json` con `derived_from` y `source_pending` (el índice sigue verde); el builder completa `source`/`sha256`/`bytes` al generar. Entrada añadida a `library/catalog.json`.
- Documentación de la fase en `docs/produccion/P2C_CARTOON_REFINADO.md`; el índice de documentación registra también el piloto P2.
- No se consumieron créditos, no se descargaron recursos nuevos, no se publicó nada; los binarios generados viven en `storage/`, fuera de Git.

## 2026-12-03

- Se instalaron `three@0.187.0`, `@react-three/fiber@9.8.2`, `@remotion/three@4.0.548` y `@types/three@0.187.0` (versiones exactas, 0 vulnerabilidades); Remotion sigue en 4.0.548.
- Se construyó el piloto 3D `Servi-P1F-Piloto-3D`: gasfitero estilizado de geometría procedural, articulado por grupos (hombro, codo, muñeca, cadera, rodilla, tobillo), con vocabulario de poses, parpadeo, respiración y saludo.
- Se construyó el set procedural: ciclorama, piso, banco de trabajo, balón de gas, caja de herramientas, luces con sombra y cámara con desplazamiento lento.
- Se midió el rendimiento real: 150 frames a 1080 × 1920 en 101,3 s con `--gl=angle`; el render por software (`--gl=swangle`) es 4–5 veces más lento por frame. Aceleración gráfica confirmada.
- Se documentó el piloto en `docs/produccion/PILOTO_3D.md` y se actualizó `docs/produccion/ANIMACION_3D.md` con el estado implementado.
- Se catalogaron las tres fotos de Huancayo con SHA-256, riesgos y estado de autorización en `docs/produccion/FOTOS_HUANCAYO.md`. Ninguna es publicable todavía.
- Se creó `config/locucion-p1f.json` con las nueve líneas de la narrativa local y se sintetizaron las locuciones con Piper (`es_MX-claude-high`); la línea del perfil usa «puede» para corregir la pronunciación de «podría».
- Se definió `remotion/src/p1f/timeline.ts` como fuente única de duraciones, cortes, cámaras, locuciones y marcadores (1065 frames, 35,5 s).
- Se construyeron las seis escenas (`Scene01-Huancayo` … `Scene06-Cierre`) y la maestra `Servi-P1-F-Huancayo-3D`; cada escena se registra también como composición independiente y comparte el barrido de banda de P1-E.
- Se integró `constitucion.jpg` como postal completa en la apertura, con rótulo de uso interno; `calle.jpg` y `chilca.jpg` quedan fuera por riesgo y encuadre. Las copias de previsualización en `remotion/public/huancayo/` están excluidas de Git.
- Se midió la maestra: 30 frames de 3D ≈ 1,0 s/frame y 30 frames de 2D ≈ 0,16 s/frame, tras descontar el bundling. La pieza completa se estima en ~5 minutos en el equipo del proyecto.
- Se documentó la maestra en `docs/produccion/P1F_HUANCAYO.md` y se actualizó el mapa de escenas de `docs/produccion/PILOTO_3D.md`.
- No se instaló Blender, no se descargaron modelos, no se consumieron créditos de Flovia ni MiniMax y no se publicó nada.
- Se descartó el cuerpo procedural como base artística y se abrió la búsqueda de una base profesional gratuita; el personaje `v22` se conserva como referencia técnica.
- Se investigaron once plataformas y se verificó la licencia en la fuente de cada una en `docs/produccion/PLATAFORMAS_3D.md`. Sketchfab y CGTrader quedan descartadas; Mixamo sin verificar.
- Se descargaron y previsualizaron ocho recursos con el mismo estudio: Einar, Rex, Phil, Jay, Ellie, Victoria (Blender Studio, CC-BY 4.0) y MPFB2 (CC0).
- Se localizó el bundle oficial **Human Base Meshes v1.4.1** de Blender Studio (48,3 MB, CC0), con cuerpo hombre/mujer estilizado y realista, cabeza, mandíbula, ojo, mano y pie con topología de producción. Licencia CC0 comprobada por pieza en Wikimedia Commons.
- Se creó `blender/scripts/preview_asset.py` (comparador de assets con estudio idéntico) y `blender/scripts/library_index.py` (validador de manifiestos, tamaños y SHA-256).
- Se creó la biblioteca con ocho fichas en `library/items/`, `library/catalog.json` y la guía `docs/produccion/BIBLIOTECA_3D.md`; los binarios quedan en `storage/library/`, fuera de Git.
- Se midió la base recomendada: 28 200 tris, cinco vistas comparables en 18,5 s de proceso completo.
- Se escribió el informe comparativo `docs/produccion/CANDIDATOS_BASE_3D.md` con recomendación (Human Base Meshes CC0) y se detuvo la adaptación del gasfitero a la espera de aprobación.
- El piloto y la maestra quedan a la espera de aprobación visual: no se construye la biblioteca de oficios 3D ni se pule la versión final hasta entonces.

## 2026-12-02

- Se integró Remotion como motor local de edición y renderizado en `remotion/`.
- Se creó el sistema de componentes de marca (escenario, logo oficial, texto animado, capturas reales, CTA, transiciones).
- Se registraron composiciones en tres formatos (vertical 9:16, cuadrado 1:1, horizontal 16:9) y una plantilla de campaña `Servi-Reel-9x16`.
- Se agregó sincronización de assets oficiales con verificación SHA-256 (`scripts/sync-remotion-assets.mjs`).
- Se agregó renderizado con validación FFprobe y registro en `reports/RENDER_LOG.md` (`scripts/render-video.mjs`).
- Se agregó auditoría del entorno audiovisual (`scripts/video-readiness.mjs`).
- Se corrigieron 6 vulnerabilidades altas de `ws` mediante `overrides` a `8.23.1`, sin `npm audit fix --force`.
- Se construyeron tres conceptos audiovisuales para P1 (proveedores, Junín): `Servi-P1-A-Indice`, `Servi-P1-B-Ruta` y `Servi-P1-C-Vitrina`, documentados en `campaigns/2026-07-19_captacion-general-proveedores-junin/conceptos-remotion.md`.
- Se construyó el cuarto concepto `Servi-P1-D-Talento` (“Tu talento merece ser visto”): 840 frames, 28,10 s, con música, locución y efectos, a partir de las once capturas de la app.
- Se agregó el catálogo y saneamiento de capturas (`scripts/sanitize-capturas.mjs`, `docs/produccion/CAPTURAS_APP_CATALOGO.md`); los originales no se modifican.
- Se agregó la biblioteca de seis personajes SVG por capas (`remotion/src/p1/Character.tsx`, `docs/produccion/PERSONAJES.md`), sin nombres ni negocios en pantalla.
- Se agregó música y efectos originales por síntesis (`scripts/build-audio.mjs`) y locución local con Piper (`scripts/build-voice.mjs`), documentados en `docs/produccion/AUDIO.md`.
- Se agregó `--normalize` a `scripts/render-video.mjs`: loudnorm de dos pasadas a −14 LUFS sin recomprimir el video.
- Se documentaron el guion y el storyboard de P1-D y el plan de generación (`docs/produccion/PLAN_GENERACION.md`).
- Se exportó y normalizó el MP4 de P1-D a −14,1 LUFS; los tres prototipos anteriores quedan intactos.
- Se investigó la evolución del sistema audiovisual (fase 4.1): hardware, skills, 3D en Remotion, música y voces, en `reports/2026-12-02_fase-4-1-investigacion-av.md`.
- Se documentaron `docs/produccion/HARDWARE.md`, `SKILLS.md`, `ANIMACION_3D.md` y `AUDIO_EVOLUCION.md`.
- Se verificaron licencias de Remotion, Three.js, Blender, Piper, Kokoro, Chatterbox, Qwen3-TTS, VoxCPM2 y ACE-Step; se descartaron MusicGen (pesos CC-BY-NC) y Stable Audio Open por licencia, y toda la IA generativa local por VRAM.
- No se instalaron paquetes ni skills, no se descargaron modelos y no se generó material nuevo en esta fase.
- Se instalaron 8 skills de método en `remotion/.claude/skills` (auditadas, sin ejecutar scripts de terceros), junto a las 14 oficiales de Remotion; documentadas en `docs/produccion/SKILLS.md`.
- Se construyó el rig 2D articulado del sistema P1-E (`remotion/src/p1e/rig.tsx`): pivotes independientes de cabeza, brazos, antebrazos, manos, torso y piernas, vocabulario de 10 poses, `poseTrack`, respiración, parpadeo y balanceo desfasado por personaje.
- Se añadió cámara virtual con foco, rotación y paralaje por capas (`remotion/src/p1e/camera.tsx`).
- Se reescribió `scripts/build-audio.mjs` como motor musical de 12 compases a 110 BPM con motivo, desarrollo, clímax y resolución; tres propuestas (A pulso comercial, B electro cálido, C orgánica) más comparativa, y diez efectos con intención.
- Se agregó el lexicón de pronunciación (`config/locucion-lexicon.json`), aplicado solo a la entrada de Piper; los textos visibles conservan su ortografía (`scripts/pronunciation-audit.mjs`).
- Se construyó y exportó el quinto prototipo `Servi-P1-E-Talento-Pro`: 810 frames, 27,10 s, 1080×1920, maestro a −14 LUFS.
- Se documentaron `docs/produccion/RIG_2D.md`, `guion-p1e-talento-pro.md`, `storyboard-p1e-talento-pro.md`, la comparativa P1-E/P1-D y el reporte de pruebas.
- Los prototipos A–D y sus recursos (`p1-*.wav`, `Character.tsx`, `ConceptoTalento.tsx`) quedaron intactos; todo lo nuevo usa prefijo `p1e-`.
- No se generó material con IA, no se consumieron créditos y no se publicó contenido.

## 2026-07-29

- Se añadió la capa documental y de scripts Node.js del sistema audiovisual.
- Se preservaron las campañas históricas y los cambios locales existentes.
- No se generaron assets, no se consumieron créditos y no se publicó contenido.
