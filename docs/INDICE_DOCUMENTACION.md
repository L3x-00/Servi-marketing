# Índice de documentación

## Documentos canónicos en la raíz de `docs/`

Estos cuatro archivos permanecen en la raíz porque son obligatorios al iniciar cualquier trabajo y son la fuente de verdad operativa:

- `MARCA_SERVI.md`: identidad, tono, logo y mercado.
- `POLITICA_REALIDAD_IA.md`: clasificación y límites de uso de IA.
- `FUNCIONES_PUBLICITABLES.md`: funciones y claims que se pueden comunicar.
- `FLUJO_PRODUCCION.md`: flujo obligatorio por campaña.

## Vista general y estado vigente

Dos documentos de lectura rápida que resumen el sistema completo y su estado
técnico. Se actualizan cuando cambia la producción; no sustituyen a los cuatro
canónicos.

- `CONTEXTO_SISTEMA_SERVI.md`: qué es Servi, focos, reglas, estructura,
  campañas, comandos y estado general.
- `ESTADO_ACTUAL_Y_TECNOLOGIAS.md`: stack y versiones, biblioteca 3D, pipeline
  P2, composiciones Remotion, artefactos, rendimiento y pendientes.

## Categorías

| Carpeta | Contenido |
|---|---|
| `contexto-proyecto/` | Visión completa del sistema, inicio, comandos, ciclo de vida y solución de problemas. |
| `marca/` | Dirección creativa y dirección de arte. |
| `politicas-y-calidad/` | Control de calidad y validación. |
| `produccion/` | Formatos, prompts, activación Higgsfield, conexión Flovia/MiniMax, rig 2D, sistema de renderizado Remotion y gobierno de assets. |
| `operacion/` | Flujo operativo detallado y roles/handoffs del equipo. |
| `contenido/` | Biblioteca de campañas y motor de copy. |

## Documentos de producción

| Archivo | Contenido |
|---|---|
| `produccion/REMOTION.md` | Arquitectura de render, composiciones y comandos. |
| `produccion/CAPTURAS_APP_CATALOGO.md` | Catálogo y saneamiento de las capturas de la app. |
| `produccion/PERSONAJES.md` | Biblioteca de personajes, continuidad y prompts. |
| `produccion/AUDIO.md` | Sistema de audio vigente: música, voz y efectos. |
| `produccion/AUDIO_EVOLUCION.md` | Investigación de música, voces y mezcla; incluye lo implementado en P1-E. |
| `produccion/RIG_2D.md` | Rig articulado, cámara virtual, poses y reglas de encuadre del sistema P1-E. |
| `produccion/ANIMACION_3D.md` | Rutas de animación avanzada, Three.js, R3F y Blender. |
| `produccion/PILOTO_3D.md` | Piloto 3D del gasfitero: arquitectura, rendimiento medido y criterios de aprobación. |
| `produccion/P1F_HUANCAYO.md` | Maestra P1-F: línea de tiempo, escenas, audio, fotos y criterios de revisión. |
| `produccion/FOTOS_HUANCAYO.md` | Catálogo de las fotos locales, riesgos y estado de autorización. |
| `produccion/SKILLS.md` | Auditoría y selección de skills para producción. |
| `produccion/HARDWARE.md` | Auditoría del equipo y qué cargas soporta. |
| `produccion/PLAN_GENERACION.md` | Plan de generación por etapas y presupuesto. |
| `produccion/GOBIERNO_DE_ASSETS.md` | Registro de autoría y licencias de assets. |
| `produccion/BIBLIOTECA_3D.md` | Biblioteca 3D: estructura, manifiestos, criterios de licencia y calidad. |
| `produccion/PLATAFORMAS_3D.md` | Investigación de plataformas de recursos 3D y licencias verificadas. |
| `produccion/CANDIDATOS_BASE_3D.md` | Informe comparativo de personajes base y recomendación. |
| `produccion/P2_CARTOON_PILOTO.md` | Piloto cartoon P2: electricista, sala modular y línea reutilizable. |
| `produccion/P2C_CARTOON_REFINADO.md` | FASE 4.6.4: refinamiento cartoon del elenco y biblioteca de personajes Servi. |
| `produccion/ANIMACION_COMEDIA.md` | FASE 4.7: sistema de animación y comedia: lenguaje de actuación, kit de clips, expresiones faciales, pilotos P3 y QA. |
| `produccion/ELENCO_NARRATIVO.md` | FASE 4.8: biblia del elenco cartoon 3D (Rafa, Mateo, Doris, Bruno), identidad visual, personalidades, casting vocal, construcción, licencias y límites. |
| `produccion/VOCES_ELENCO.md` | FASE 4.8 (punto 2): casting vocal del elenco — voces Piper, licencias de dataset, parámetros, registro medido (F0/YIN), nueve situaciones de prueba, cadena de visemas, defecto del bigote corregido y protocolo de escucha. |
| `produccion/HOJA_PERSONAJE.md` | Hoja de personaje del electricista: origen (un solo modelo), veinte vistas, técnica de render y composición, comandos y límites. |
| `produccion/IA_LOCAL_INTEGRACION.md` | Verificación de integración de las herramientas de IA local: cadena voz → visemas → Blender → video, suite de pruebas, licencias y comandos de OpenCode. |
| `produccion/VOZ_DAVEFX_MODEL_CARD.md` | Evidencia versionada de la voz `es_ES-davefx-medium`: model card, cadena CC0 `rdh` → `davefx` y SHA-256 de la copia local. |

## Otras carpetas del sistema

| Ruta | Uso |
|---|---|
| `brand/` | Guías atómicas de voz, identidad, audiencia y mensajes. |
| `knowledge/` | Contexto de producto, audiencias y aprendizajes. |
| `strategy/` | Focos, portafolio, tablero, assets pendientes y medición. |
| `content-library/` | Hooks, CTA, copies, marcos narrativos y estilos. |
| `prompts/` | Prompts reutilizables para Codex/Claude y producción. |
| `templates/` | Plantillas operativas que usan los scripts. |
| `campaigns/` | Campañas y documentos propios de cada una. |
| `guiones/` | Guiones que aporta Alex en `.md` (entrada de producción; el agente no los inventa). Ver `guiones/README.md`. |
| `reports/` | Estado y auditorías generadas. |
| `storage/` | Binarios locales, excluidos de Git. |

No mover `config/`, `scripts/`, `templates/`, `campaigns/` ni `storage/` sin actualizar antes sus consumidores operativos.
