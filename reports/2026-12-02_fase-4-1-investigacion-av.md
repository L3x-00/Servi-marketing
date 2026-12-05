# Fase 4.1 — Investigación y evolución del sistema de producción audiovisual

**Fecha:** 2026-12-02
**Alcance:** investigación, evaluación y planificación. Sin instalaciones, sin generaciones externas, sin publicaciones.
**Costo ejecutado:** **$0.00** (Flovia y MiniMax sin uso; ninguna API paga invocada).

---

## 1. Resumen ejecutivo

El corte `Servi-P1-D-Talento` cumplió su función: validó arquitectura, guion, capturas y sistema de audio a costo cero. Las cuatro observaciones del propietario son correctas y tienen causas distintas:

| Observación | Causa real | Se resuelve con |
|---|---|---|
| Locución poco natural, con errores de pronunciación y acento | Piper a 22 kHz y fonemización por regla | Lexicón + cambio de motor (Chatterbox) |
| Música no convincente como publicitaria | Falta de arco, gancho y mezcla, no de motor | Reescribir la composición |
| Animación estática | Diseño de movimiento, no tecnología | Rig, cámara, solapes y micro-vida |
| Personajes SVG básicos | Rigging ausente | Rig 2D primero; 3D después |
| Gráfica, color y capturas | Ya resueltas | **Conservar sin cambios** |

La conclusión central: **el 70 % de la mejora no requiere instalar nada**. Requiere método de animación, composición musical y pronunciación. El 30 % restante sí es tecnológico (3D real), y es viable porque el stack actual ya lo soporta sin migrar.

Segundo hallazgo: **el hardware es el límite duro**. Con 4 GB de VRAM y 16 GB de RAM no hay generación musical ni de video local posible. Cualquier plan que dependa de eso fracasa por equipo, no por licencia.

Tercer hallazgo: sí existen skills de calidad real, pero su valor está en el método (rigging, dirección de movimiento, mezcla, derechos) y no en "más IA". La biblioteca `calesthio/generative-media-skills` es MIT, está bien documentada y es segura; 88 de sus 153 skills (58 %) son de proveedores pagos y deben quedar fuera.

---

## 2. Diagnóstico de las limitaciones actuales

### 2.1 Animación

La pieza está construida como una secuencia de entradas y salidas: cada bloque aparece con resorte, se sostiene y se retira con cortina. Entre beats, el cuadro se congela. No hay cámara, no hay parallax, no hay movimiento continuo de fondo, y el easing es uniforme.

Consecuencia: el ojo lee "presentación de diapositivas animadas" y no "película". Es un problema de dirección de movimiento, perfectamente resoluble en 2D.

### 2.2 Personajes

Los seis personajes SVG tienen volumen por gradientes y rig básico, pero les falta jerarquía de huesos, pivotes correctos y biblioteca de poses. El resultado se lee plano cuando el personaje queda en el plano general durante varios segundos.

### 2.3 Audio

- **Música:** misma instrumentación en los 12 compases, sin dinámica, sin motivo, sin sidechain ni reverb de bus.
- **Voz:** 22,05 kHz, acento por regla, sin control de énfasis.
- **Efectos:** presentes y correctos, pero decorativos; falta foley de presencia.

### 2.4 Lo que está bien y no se toca

Composición de marca, paleta, uso del logo, encuadre de capturas, tratamiento de "datos de demostración", estructura narrativa y sistema de render. Todo eso se conserva.

---

## 3. Inventario de herramientas investigadas

### 3.1 Animación y 3D

| Herramienta | Versión | Licencia | Rol | Estado |
|---|---|---|---|---|
| Remotion | 4.0.548 (instalada) | Licencia Remotion (gratis ≤3 empleados) | Motor de composición y render | En uso |
| @remotion/three | 4.0.548 | Licencia Remotion | Puente R3F ↔ Remotion | Compatible, no instalado |
| three | 0.187.0 | MIT | Motor 3D WebGL | No instalado |
| @react-three/fiber | 9.8.2 | MIT | 3D declarativo en React | No instalado, compatible con React 19.3.1 |
| @react-three/drei | última | MIT | Utilidades (GLTF, cámara, entorno) | No instalado |
| Blender | última LTS | GPL-2.0+ | Modelado, rigging, export GLB | **No instalado** |
| glTF / GLB | 2.0 (Khronos) | Especificación abierta | Formato de intercambio | Estándar elegido |
| @remotion/motion-blur, transitions, paths, shapes, animation-utils | 4.0.548 | Licencia Remotion | Motion graphics | Disponibles para instalar |

### 3.2 Audio

| Herramienta | Versión | Licencia | Rol | Estado |
|---|---|---|---|---|
| FFmpeg | instalada | LGPL/GPL | Mezcla, master, filtros | En uso |
| Piper | 1.8.0 | MIT (repo archivado) | TTS local liviano | En uso |
| Kokoro | 82 M | Apache-2.0 | TTS liviano de mejor calidad | Candidato |
| Chatterbox Multilingual | 500 M | MIT | TTS con control emocional | **Candidato principal** |
| Qwen3-TTS | 1,7 B | Apache-2.0 | TTS expresivo, instrucciones | Evaluado, aprieta VRAM |
| VoxCPM2 | ~2 B | Apache-2.0 | TTS con clonación | Descartado por VRAM |
| ACE-Step v1 | 3,5 B | Apache-2.0 | Música generativa | Descartado por VRAM |
| Stable Audio Open | — | Pesos con licencia comunitaria de Stability | SFX/música | Descartado por licencia y VRAM |
| MusicGen (Audiocraft) | — | Código MIT, **pesos CC-BY-NC** | Música | **Descartado: no comercial** |

### 3.3 Skills

| Repositorio | Licencia | Skills | Estado |
|---|---|---|---|
| `remotion-dev/skills` | Oficial | 14 | Ya disponibles |
| `anthropics/skills` | Oficial | 19 | Ya disponibles las relevantes |
| `calesthio/generative-media-skills` | MIT | 153 | Revisado, instalación parcial propuesta |

Detalle en `docs/produccion/SKILLS.md`.

---

## 4. Repositorios oficiales y enlaces

**Animación / 3D**
- Remotion: <https://github.com/remotion-dev/remotion>
- @remotion/three: <https://www.remotion.dev/docs/three>
- Three.js: <https://github.com/mrdoob/three.js>
- React Three Fiber: <https://github.com/pmndrs/react-three-fiber>
- drei: <https://github.com/pmndrs/drei>
- Blender: <https://www.blender.org/> · <https://github.com/blender/blender>
- glTF: <https://www.khronos.org/gltf/>
- glTF Validator: <https://github.com/KhronosGroup/glTF-Validator>

**Audio**
- Piper: <https://github.com/rhasspy/piper> · voces: <https://huggingface.co/rhasspy/piper-voices>
- Kokoro: <https://github.com/hexgrad/kokoro> · <https://huggingface.co/hexgrad/Kokoro-82M>
- Chatterbox: <https://github.com/resemble-ai/chatterbox>
- Qwen3-TTS: <https://github.com/QwenLM/Qwen3-TTS>
- VoxCPM: <https://github.com/OpenBMB/VoxCPM>
- ACE-Step: <https://github.com/ace-step/ACE-Step>
- Stable Audio Tools: <https://github.com/Stability-AI/stable-audio-tools>
- FFmpeg: <https://ffmpeg.org/>

**Skills**
- <https://github.com/calesthio/generative-media-skills>
- <https://github.com/remotion-dev/skills>
- <https://github.com/anthropics/skills>

---

## 5. Skills recomendadas

Instalación propuesta, en este orden y con aprobación previa:

| # | Skill | Para qué |
|---|---|---|
| 1 | `2d-character-rig-animation` | Rig, pivotes, poses, ciclos, handoff determinista |
| 2 | `motion-graphics-direction` | Jerarquía de movimiento y ritmo |
| 3 | `title-kinetic-typography` | Titulares y tipografía en movimiento |
| 4 | `character-design-continuity` | Coherencia entre escenas y formatos |
| 5 | `audio-mixing-mastering` | Mezcla, LUFS y control de master |
| 6 | `music-supervision-scoring` | Arreglo y estructura musical |
| 7 | `sound-design-foley` | Diseño sonoro con criterio |
| 8 | `media-provenance-rights` | Registro de licencias por asset |

Referencia, sin instalar: `threejs-scene-composition`, `remotion-video-composition`, `3d-asset-production`, `cinematic-shot-direction`, `media-qc-delivery`, y los `providers/text-to-speech/{kokoro-tts,resemble-chatterbox,qwen3-tts}`.

Descartadas: todo `providers/image-generation`, `providers/video-generation`, `avatar-video`, `lip-sync`, `world-models`, `motion-capture`, `comfyui-media-workflows` y `virtual-production-icvfx`.

---

## 6. Licencias verificadas

| Asset / herramienta | Licencia | Uso comercial en publicidad | Verificación |
|---|---|---|---|
| Remotion | Licencia Remotion, gratis hasta 3 empleados | Sí, con el flag de licencia gratuita | Documentación oficial |
| Three.js / R3F / drei | MIT | Sí | Repositorios |
| Blender | GPL-2.0+ | Sí (los outputs son del proyecto) | blender.org |
| glTF | Especificación abierta | Sí | Khronos |
| Piper (código) | MIT | Sí | Repo |
| Voz `es_MX-claude-high` | Dataset Apache-2.0 | **Sí** | Model card de `rhasspy/piper-voices` |
| Kokoro | Apache-2.0 (código y pesos) | Sí | HF model card |
| Chatterbox | MIT (código y pesos) | Sí | Repo + HF |
| Qwen3-TTS | Apache-2.0 | Sí | Repo + HF |
| VoxCPM2 | Apache-2.0 | Sí | HF |
| ACE-Step | Apache-2.0 | Sí | Repo |
| MusicGen (pesos) | **CC-BY-NC 4.0** | **No** | HF model card |
| Stable Audio Open (pesos) | Licencia comunitaria Stability | Sujeta a umbral de ingresos | HF model card |
| Música/efectos actuales | Obra del proyecto | Sí | `AUDIO.md` |
| Kenney / Quaternius / Poly Haven | CC0 | Sí | Sitios oficiales |

Pendiente de verificación en el momento de uso (los sitios bloquean el acceso automatizado): Pixabay, Uppbeat, Incompetech, Mixamo. **No se usó ninguno**; si se usaran, se verifica y se registra antes.

---

## 7. Requisitos de hardware

Medición completa en `docs/produccion/HARDWARE.md`.

| Recurso | Valor | Lectura |
|---|---|---|
| CPU | i5-10300H, 4C/8T | Suficiente para 2D y audio |
| RAM | 15,9 GB (1,2 GB libres al medir) | Techo para modelos medianos |
| GPU | GTX 1650, 4 GB VRAM, CC 7.5 | 3D WebGL sí; IA local no |
| Disco | C: 36,6 GB libres · D: 121,2 GB libres | Modelos van a D: |

| Carga | ¿Entra? |
|---|---|
| Remotion 2D 1080×1920 | Sí, holgado |
| Three.js simple con `--gl=angle` | Sí, con medición previa |
| Blender con mallas de baja poligonización | Sí (no instalado) |
| Chatterbox 500M fp16 | Sí, con el escritorio limpio |
| Qwen3-TTS 1,7B | Al límite |
| ACE-Step / video / 3D generativo | **No** |

---

## 8. Comparativa de alternativas

### 8.1 Para "dejar de sentirse estático"

| Alternativa | Costo | Esfuerzo | Impacto | Riesgo |
|---|---|---|---|---|
| Cámara virtual + parallax en 2D | $0 | Bajo | Alto | Bajo |
| Solapes y curvas diferenciadas | $0 | Bajo | Alto | Bajo |
| Micro-vida (respiración, deriva) | $0 | Bajo | Medio-alto | Bajo |
| Rig 2D completo | $0 | Medio | Alto | Bajo |
| 3D real en una escena | $0 | Alto | Alto | Medio (VRAM) |
| 3D generado por IA | Pago | Bajo | Medio | Alto (licencia) |

### 8.2 Para personajes

| Alternativa | Animable | Consistencia | Costo | Veredicto |
|---|---|---|---|---|
| Mejorar SVG actuales | Sí (2D) | Total | $0 | Primero |
| GLB CC0 articulado (Quaternius/Kenney) | Sí | Total | $0 | Piloto |
| Modelar en Blender | Sí | Total | $0 + horas | Después del piloto |
| Imagen "3D" generada | No | Baja | Pago | Solo planos fijos |
| Malla generada por IA | Parcial | Baja | Pago | Descartado |

### 8.3 Para voz

| Motor | Naturalidad | Control | VRAM | Licencia | Prioridad |
|---|---|---|---|---|---|
| Piper (actual) | Media | Bajo | 0 | Permisiva | Mantener como respaldo |
| Kokoro | Media-alta | Bajo | <1 GB | Apache-2.0 | 2 |
| Chatterbox | Alta | **Alto** | ~2 GB | MIT | **1** |
| Qwen3-TTS | Alta | Alto | ~4 GB | Apache-2.0 | 3 |
| VoxCPM2 | Alta | Alto | ~4,5 GB | Apache-2.0 | Descartado |

---

## 9. Herramientas recomendadas y descartadas

**Recomendadas**

1. Rig 2D avanzado sobre el código actual.
2. Cámara virtual, parallax y solapes (sin dependencias nuevas).
3. `@remotion/three` + `three` + `@react-three/fiber` para un piloto de 4–6 s.
4. Blender solo si el piloto 3D avanza (export GLB).
5. Chatterbox para locución; Kokoro como alternativa liviana.
6. Reescritura musical en `build-audio.mjs` con arco, motivo y mezcla.
7. Ocho skills de método.
8. `measure_loudness.py` de la skill de mezcla como control adicional.

**Descartadas**

| Herramienta | Motivo |
|---|---|
| ACE-Step, YuE, Stable Audio (local) | 4 GB de VRAM |
| MusicGen | Pesos CC-BY-NC: incompatible con publicidad |
| VoxCPM2 | VRAM |
| Cualquier generación de video local | VRAM y tiempo |
| Skills de proveedores de imagen/video/avatar | Costo por uso |
| ComfyUI | Stack y VRAM |
| HyperFrames, Manim, ICVFX | Sin caso de uso |

---

## 10. Arquitectura audiovisual mejorada

La arquitectura no se reemplaza: se le agregan dos capas y se profesionaliza una.

```
[1] FUENTES
    capturas de la app (saneadas) · datos de campaña · marca
            │
[2] ASSETS
    SVG/PNG · GLB (nuevo) · audio sintetizado · voz TTS
            │
[3] DIRECCIÓN  ◄── NUEVA CAPA DE MÉTODO
    guion · storyboard · shot list · curva de energía · motivo sonoro
            │
[4] ANIMACIÓN
    4a 2D/2.5D: cámara virtual, parallax, rig, poses, micro-vida
    4b 3D: ThreeCanvas + GLB esquelético (piloto acotado)
            │
[5] AUDIO
    música con arco · foley · voz · ducking por frame · master −14 LUFS
            │
[6] ENSAMBLADO (Remotion)
    composiciones por formato 9:16 / 1:1 / 16:9
            │
[7] QA
    tsc + eslint · video:readiness · stills de control · loudness · hash
            │
[8] EXPORT
    H.264 + AAC normalizado · registro en RENDER_LOG.md
```

Cambios respecto de hoy:

| Capa | Antes | Después |
|---|---|---|
| Dirección | Implícita en el código | Documento previo: shot list y curva de energía |
| Animación | Entradas y salidas | Movimiento continuo + cámara + 3D acotado |
| Audio | Capas paralelas | Arco musical, motivo de marca, foley |
| Assets | SVG y capturas | + GLB con manifiesto y licencia registrada |
| QA | Técnico | Técnico + perceptual (stills, contraste, legibilidad) |

---

## 11. Plan de implementación por prioridades

| Etapa | Contenido | Esfuerzo | Requiere instalar | Resultado |
|---|---|---|---|---|
| **0** | Aprobar este informe | — | No | Dirección acordada |
| **1** | Música nueva: arco, motivo, sidechain, mezcla | 1–2 jornadas | No | Música que suena a aviso |
| **2** | Lexicón de pronunciación sobre Piper | ½ jornada | No | Errores de acento resueltos en su mayoría |
| **3** | Rig 2D + poses + micro-vida + cámara virtual | 2–4 jornadas | No | Deja de sentirse estático |
| **4** | Foley y transiciones con dirección | 1 jornada | No | Presencia sonora |
| **5** | Instalar 8 skills de método | ½ jornada | Sí (skills) | Proceso documentado |
| **6** | Chatterbox: prueba a ciegas de una línea | 1 jornada | Sí (pip + pesos) | Decisión de voz con evidencia |
| **7** | Piloto 3D de 4–6 s en R3F | 3–5 jornadas | Sí (npm + GLB) | Dato real de rendimiento |
| **8** | Producción del corte 5 con todo lo anterior | 3–5 jornadas | Según 5–7 | Pieza nueva |

La etapa 3 es la de mayor impacto por hora invertida. La 7 es la única con incertidumbre técnica real y por eso va después de tener el resto resuelto.

---

## 12. Estrategia para mantener $0.00

1. **Nada de APIs por uso.** Las skills de proveedores no se instalan; si se consultan, es como texto.
2. **Música y SFX propios.** Síntesis en código: sin licencias, sin reclamos, reproducible.
3. **TTS local.** Pesos Apache-2.0 o MIT, descargados una vez a `storage/models/`.
4. **3D de bibliotecas CC0.** Kenney, Quaternius, Poly Haven.
5. **Un solo gasto posible:** horas-persona. No hay costo variable por pieza.
6. **Regla de excepción:** cualquier herramienta paga se propone con herramienta, modelo, formato, cantidad, objetivo y costo estimado, y espera autorización expresa.

---

## 13. Qué se necesita aprobar

1. **Instalar las 8 skills de método** listadas en la sección 5 (solo texto, sin scripts de terceros).
2. **Reescribir la música** en `build-audio.mjs` (etapa 1).
3. **Rig 2D** sobre `Character.tsx` (etapa 3).
4. **Autorizar la prueba de Chatterbox** (descarga de pesos ~2 GB a `storage/models/`).
5. **Autorizar el piloto 3D**: `three`, `@react-three/fiber`, `@remotion/three`, `@react-three/drei` + un GLB CC0.
6. **Blender**: queda fuera hasta que el piloto 3D lo justifique.

Nada de esto se ejecutó. No se instaló ningún paquete, no se descargó ningún modelo, no se generó ningún asset y no se publicó nada.

---

## 14. Límites de esta investigación

- Los tiempos de render 3D son **estimaciones**: no se midieron porque medirlos exige instalar el stack.
- Los sitios de Pixabay, Adobe/Mixamo e Incompetech bloquearon el acceso automatizado: sus términos quedan marcados como "verificar al usar", no como verificados.
- Las cifras de VRAM de los motores TTS son estimaciones por tamaño de parámetros, no mediciones.
- La calidad subjetiva de las voces no se evaluó con audio: no se sintetizó nada en esta fase.
- Las versiones de paquetes se verificaron contra los registros de npm, PyPI y GitHub el 2026-12-02.

## Anexos

- `docs/produccion/HARDWARE.md` — auditoría del equipo
- `docs/produccion/SKILLS.md` — auditoría de skills
- `docs/produccion/ANIMACION_3D.md` — animación y personajes 3D
- `docs/produccion/AUDIO_EVOLUCION.md` — música, efectos y voz
- `docs/produccion/AUDIO.md` — sistema de audio vigente
- `docs/produccion/PERSONAJES.md` — biblioteca actual de personajes
- `docs/produccion/REMOTION.md` — sistema de render
