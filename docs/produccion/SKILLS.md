# Auditoría de skills para producción audiovisual

Evaluación de bibliotecas de *skills* (instrucciones empaquetadas para agentes) aplicables al sistema audiovisual de Servi. La revisión inicial no instaló nada; la sección final documenta qué se instaló después, con su auditoría y dónde se aplicó.

## Qué es una skill y por qué importa

Una skill es una carpeta con un `SKILL.md` (y a veces scripts) que el agente carga cuando la tarea coincide con su descripción. Cambia el comportamiento del agente sin tocar el código del proyecto: es documentación ejecutable.

Riesgo asociado: una skill puede indicar llamadas a APIs pagas, descargar binarios o ejecutar scripts. Por eso toda skill se lee antes de instalarse.

## Protocolo de auditoría aplicado

| # | Control | Criterio de aprobación |
|---|---|---|
| 1 | Licencia del repositorio | MIT / Apache-2.0 / CC0. Cualquier otra se evalúa aparte. |
| 2 | Contenido del `SKILL.md` | Sin instrucciones de exfiltración, sin credenciales, sin `curl \| bash`. |
| 3 | Scripts incluidos | Se leen uno por uno. Solo se ejecutan si son locales y deterministas. |
| 4 | Dependencias | Se listan antes de instalar. Nada de instalar en global sin justificación. |
| 5 | Llamadas de red | Se identifican dominios. Un skill de proveedor pago se marca como riesgo de costo. |
| 6 | Mantenimiento | Último push, issues abiertos, estrellas, si está archivado. |
| 7 | Compatibilidad | Que no exija un stack que no tenemos (p. ej. ComfyUI, Lambda, CUDA 12 en Linux). |

## Repositorios evaluados

### `calesthio/generative-media-skills`

<https://github.com/calesthio/generative-media-skills>

| Dato | Valor (verificado 2026-12-02) |
|---|---|
| Licencia | MIT |
| Estrellas / forks | 262 / 54 |
| Archivos | 555 |
| Skills | 153, en `skills/production` (65) y `skills/providers` (88) |
| Creado / último push | 2026-07-11 / 2026-07-14 |
| Issues abiertas | 2 |
| Scripts ejecutables | 10 archivos Python (5 herramientas + 5 pruebas) |
| Archivado | No |

**Calidad.** Es documentación de producción, no una colección de prompts. Cada skill declara límites ("owns / does not own"), distingue hecho documentado de heurística de producción, cita fuentes oficiales con fecha de verificación y define puertas de revisión. La skill de Three.js, por ejemplo, exige manifiesto de escena, evaluación por tiempo absoluto de frame y QA de determinismo: exactamente el vocabulario que nos falta.

**Seguridad.** No hay instaladores ni scripts de shell. Los scripts Python son utilitarios acotados (inspeccionar un glTF, medir loudness, validar subtítulos, verificar un manifiesto) y vienen con pruebas. No hay `postinstall`, ni descargas en tiempo de instalación.

**Riesgo principal.** 88 de las 153 skills son de **proveedores pagos** (ElevenLabs, Runway, Midjourney, Suno, HeyGen, Meshy…). Instalarlas sin filtro es una invitación a consumir cuota. Deben quedar fuera del alcance del agente o marcarse explícitamente como "solo referencia, no ejecutar".

**Veredicto:** apto como **biblioteca de referencia**, con instalación parcial y curada. No instalar el árbol completo.

### `remotion-dev/skills`

<https://github.com/remotion-dev/skills>

Oficial de Remotion. 14 skills (`remotion-best-practices`, `remotion-markup`, `remotion-multimedia`, `remotion-elements`, `remotion-render`, `remotion-studio`, `remotion-interactivity`, `remotion-captions`, `remotion-license`, `remotion-maps`, `remotion-upgrade`, entre otras).

**Ya están disponibles en este entorno.** Son la referencia correcta para markup, timing editable, multimedia y export. No hay que instalar nada.

### `anthropics/skills`

<https://github.com/anthropics/skills>

Oficial de Anthropic: `brand-guidelines`, `canvas-design`, `theme-factory`, `skill-creator`, `frontend-design`, más las de documentos (`docx`, `pptx`, `xlsx`, `pdf`) que ya usamos. **Ya están disponibles** las relevantes.

## Skills recomendadas por necesidad

| Necesidad del brief | Skill | Repo | Veredicto |
|---|---|---|---|
| Sensación estática de las animaciones | `production/creative-direction/2d-character-rig-animation` | calesthio | **Instalar.** Es la más aplicable: pivotes, FK/IK, biblioteca de poses, ciclos, handoff determinista. Mejora los personajes SVG actuales sin pasar a 3D. |
| Personajes básicos / continuidad | `production/creative-direction/character-design-continuity` | calesthio | Instalar. Fija reglas de continuidad entre escenas y generaciones. |
| Motion graphics y ritmo | `production/post-production/motion-graphics-direction` | calesthio | Instalar. Cubre jerarquía de movimiento, easing y relación con el sonido. |
| Tipografía cinética / títulos | `production/post-production/title-kinetic-typography` | calesthio | Instalar. Aplica a los titulares de P1-D. |
| Cámara y puesta en escena | `production/creative-direction/cinematic-shot-direction` | calesthio | Referencia. Útil cuando haya 3D. |
| 3D en navegador | `production/runtime-assembly/threejs-scene-composition` | calesthio | **Referencia obligatoria** antes de escribir la primera escena Three.js. |
| Composición 3D en Remotion | `production/runtime-assembly/remotion-video-composition` | calesthio | Referencia; se solapa con las skills oficiales de Remotion, que ya tenemos. |
| Mezcla y masterización | `production/audio-craft/audio-mixing-mastering` | calesthio | Instalar. Trae `measure_loudness.py`, útil para el control de −14 LUFS. |
| Música y scoring | `production/audio-craft/music-supervision-scoring` | calesthio | Instalar. Vocabulario de arreglo, no de generación. |
| Diseño sonoro y foley | `production/audio-craft/sound-design-foley` | calesthio | Instalar. Aplica a los SFX actuales. |
| Evaluación de voces | `providers/text-to-speech/kokoro-tts`, `resemble-chatterbox`, `qwen3-tts` | calesthio | Solo lectura. Documentan licencia, VRAM y control emocional de cada motor. |
| Música generativa | `providers/music-generation/ace-step` | calesthio | Solo lectura. |
| Derechos y procedencia | `production/governance-delivery/media-provenance-rights` | calesthio | Instalar. Formaliza el registro de licencias por asset. |
| QC y entrega | `production/governance-delivery/media-qc-delivery` | calesthio | Referencia. Se solapa con nuestros `video:check` y `video:readiness`. |
| 3D: preparación de assets | `production/3d-craft/3d-asset-production` | calesthio | Referencia para cuando haya GLB propios. |
| Personajes 3D generados | `providers/3d-generation/*` | calesthio | **Descartar.** Todos son APIs pagas. |

## Skills descartadas

| Grupo | Motivo |
|---|---|
| `providers/image-generation/*` (18 skills) | APIs pagas por imagen. Contradice el presupuesto $0. |
| `providers/video-generation/*` (19) | APIs pagas por segundo. |
| `providers/avatar-video/*`, `providers/lip-sync/*` | Pagas y no aportan al formato actual. |
| `providers/world-models/*`, `providers/motion-capture/*` | Pagas, sin caso de uso. |
| `providers/audio-enhancement/nvidia-maxine-*` | Requiere GPU NVIDIA RTX; la GTX 1650 no aplica. |
| `runtime-assembly/comfyui-media-workflows` | Exige ComfyUI y modelos locales que no entran en 4 GB de VRAM. |
| `runtime-assembly/hyperframes-*`, `manim-*`, `virtual-production-icvfx` | Stack ajeno al nuestro; costo de adopción alto sin beneficio claro. |

## Política de instalación propuesta

1. Las skills se copian a `docs/produccion/skills-vendor/<nombre>/` **para revisión**, no al directorio activo del agente.
2. Se instala en el directorio de skills solo lo aprobado, una por una, dejando registro en `CHANGELOG.md`.
3. Las skills de proveedores pagos **no se instalan**; si hacen falta, se consultan como texto.
4. Toda skill nueva se re-audita si cambia de versión: se guarda el commit de origen.
5. Ninguna skill puede habilitar por sí sola una llamada paga. Esa decisión sigue siendo del propietario.

## Conclusión

Sí hay material de valor real. El aporte no es "más IA": es **método de producción** — rigging, dirección de movimiento, mezcla, derechos, QA. La recomendación es instalar entre 6 y 8 skills de método y usar el resto como referencia, dejando fuera todo lo que empuja a APIs pagas.

## Instalación ejecutada (fase 4.2)

Se instalaron **8 skills de método** en `remotion/.claude/skills/`, declaradas en `opencode.jsonc`, junto a las **14 skills oficiales de Remotion** que ya traía el proyecto. Total: 22 skills, todas parseando.

Auditoría aplicada antes de copiar: licencia MIT/Apache-2.0, lectura completa del `SKILL.md`, revisión de los scripts incluidos buscando `fetch`, `curl`, `exec`, `spawn`, credenciales y dominios de pago. **No se ejecutó ningún script de terceros.** Las skills son texto: se consultan, no se ejecutan.

| # | Skill | Origen | Se aplicó en |
|---|---|---|---|
| 1 | `2d-character-rig-animation` | calesthio | Rig articulado `remotion/src/p1e/rig.tsx`: pivotes, FK, biblioteca de poses, ciclos, handoff determinista |
| 2 | `character-design-continuity` | calesthio | Continuidad de vestuario, color y silueta entre actos y entre P1-D y P1-E |
| 3 | `motion-graphics-direction` | calesthio | Jerarquía de movimiento, easing, relación movimiento–sonido en `scenes.tsx` |
| 4 | `title-kinetic-typography` | calesthio | `RevealLine`, `Marker`, `Sweep` y jerarquía tipográfica de los seis actos |
| 5 | `audio-mixing-mastering` | calesthio | Ducking, niveles de cama, master a −14 LUFS con `loudnorm` |
| 6 | `music-supervision-scoring` | calesthio | Estructura de 12 compases con motivo y resolución en `build-audio.mjs` |
| 7 | `sound-design-foley` | calesthio | Los diez efectos de `p1e-*`, cada uno con intención declarada |
| 8 | `media-provenance-rights` | calesthio | Registro de autoría y licencias: música y efectos propios, capturas internas, logo oficial |

Lo que las skills **no** habilitan: ninguna puede, por sí sola, disparar una llamada paga. La autorización sigue siendo del propietario y el presupuesto ejecutado fue $0.00.

### Skills de Remotion

Las 14 oficiales (`remotion-best-practices`, `remotion-render`, `remotion-multimedia`, `remotion-markup`, `remotion-studio`, `remotion-elements`, `remotion-captions`, `remotion-maps`, `remotion-saas`, `remotion-create`, `remotion-docs`, `remotion-interactivity`, `remotion-license`, `remotion-upgrade`) se usaron como referencia de API y de render. Son la fuente correcta para `staticFile`, `Sequence`, `Audio`, `useCurrentFrame` y la CLI, y evitan inventar APIs.
