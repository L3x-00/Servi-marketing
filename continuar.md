# CONTINUIDAD DE DESARROLLO — SERVI MARKETING
## FASE 4.8 — Producción audiovisual narrativa

### 1. Objetivo general

Continuar desarrollando el sistema profesional de producción audiovisual automatizada de Servi, utilizando las herramientas locales, componentes, personajes, escenarios y recursos que ya se encuentran integrados y verificados.

El objetivo final es disponer de un sistema capaz de producir anuncios publicitarios mediante escenas independientes, reutilizando personajes, expresiones faciales, animaciones, voces, escenarios, efectos sonoros y recursos audiovisuales, para posteriormente agrupar todas las escenas en un video publicitario final.

No se debe reconstruir el sistema existente ni instalar nuevamente herramientas que ya funcionan.

### 2. Estado actual del desarrollo

La IA anterior realizó una investigación extensa del repositorio, su arquitectura, documentación, reglas de desarrollo, recursos disponibles y cadena de producción audiovisual.

Completó la preparación local del primer bloque de trabajo, correspondiente a la ampliación del elenco narrativo, incluyendo una propuesta de personalidades y voces.

Sin embargo, la sesión terminó antes de confirmar el commit y push a `servi/main`.

**La primera tarea es recuperar, verificar y publicar el trabajo anterior antes de continuar con el punto 2.**

No asumir que los archivos preparados en la sesión anterior están disponibles en el entorno actual. Verificarlo antes de reconstruirlos.

### 3. Stack tecnológico y recursos existentes

El sistema ya cuenta con:

- Blender 5.2.5 para modelado, animación y renderizado 3D.
- Python para construcción y automatización de personajes, escenarios y animaciones.
- Quaternius como biblioteca de personajes y escenarios 3D con recursos CC0.
- AnimKit propio para reutilización de animaciones corporales.
- Sistema de expresiones faciales animables.
- Piper TTS para generación local de voces.
- Rhubarb Lip Sync para sincronización labial.
- Remotion para composición, edición y agrupación de escenas.
- FFmpeg para procesamiento, mezcla y normalización audiovisual.
- OpenCode como agente de automatización y producción.
- Sistema de documentación, catálogo de activos y verificación técnica.

La integración local de IA ya había superado una suite de verificación de 8/8 pruebas.

Existe una hoja del personaje electricista con 20 vistas en resolución 3840 × 2160 y un estilo cartoon previamente aprobado.

El electricista es la referencia artística y técnica que debe conservarse.

### 4. Metodología de trabajo establecida

La IA anterior estaba trabajando bajo los siguientes principios:

- Investigar la arquitectura y documentación antes de modificar código.
- Reutilizar los componentes existentes.
- Mantener el estilo cartoon aprobado.
- Realizar cambios pequeños, compatibles y extensibles.
- Evitar modificaciones innecesarias al personaje master.
- Priorizar calidad visual, compatibilidad de rigs y reutilización.
- Validar técnicamente cada modificación antes de publicarla.
- Registrar los cambios en la documentación correspondiente.
- Mantener un presupuesto de producción de USD 0.
- No utilizar servicios de generación de pago.
- No publicar anuncios sin autorización.
- Producir los anuncios escena por escena y agruparlos al final.
- Publicar los cambios de desarrollo únicamente en el remoto `servi`, rama `main`.

### 5. Documentación y archivos de referencia

Antes de continuar, consultar los siguientes archivos del repositorio:

```text
AGENTS.md
CLAUDE.md
PROJECT_STATUS.md
CHANGELOG.md
README.md
opencode.jsonc

docs/INDICE_DOCUMENTACION.md
docs/FLUJO_PRODUCCION.md
docs/MARCA_SERVI.md
docs/FUNCIONES_PUBLICITABLES.md

docs/produccion/PERSONAJES.md
docs/produccion/ANIMACION_COMEDIA.md
docs/produccion/P2C_CARTOON_REFINADO.md
docs/produccion/P2_CARTOON_PILOTO.md
docs/produccion/MATEO_BASE_3D.md
docs/produccion/AUDIO.md
docs/produccion/IA_LOCAL_INTEGRACION.md
docs/produccion/CAPTURAS_APP_CATALOGO.md

blender/scripts/servi/cast.py
blender/scripts/servi/cartoon.py
blender/scripts/servi/animakit.py
blender/scripts/servi/expressions.py
blender/scripts/build_cartoon_cast.py
blender/scripts/build_animation_kit.py
blender/scripts/build_gasfitero.py

library/catalog.json
.opencode/skills/
campaigns/
content-library/
remotion/
tools/verify/
```

No es necesario repetir toda la investigación anterior. Consultar estos archivos para confirmar el estado vigente y evitar sobrescribir cambios posteriores.

---

## 6. PUNTO 1 — Completar el elenco narrativo

### Estado: preparación local terminada, publicación pendiente y validación 3D pendiente

El elenco principal estará compuesto por cuatro personajes:

| Personaje | Nombre interno | Estado |
|---|---|---|
| Electricista | Rafa | Personaje master aprobado |
| Gasfitero | Mateo | Borrador cartoon existente |
| Clienta | Doris | Nueva ficha preparada |
| Cliente | Bruno | Nueva ficha preparada |

Los nombres son exclusivamente internos. No deben presentarse públicamente como proveedores reales ni utilizarse como testimonios.

### 6.1. Electricista — Rafa

Es el personaje de referencia del sistema.

Cuenta con:

- Estilo cartoon aprobado.
- Base Quaternius Modular Men Worker.
- Rig existente y funcional.
- AnimKit con 12 clips `SRV_*`.
- Siete expresiones faciales.
- Sistema de sincronización labial.
- Materiales y proporciones previamente aprobados.

No modificar su diseño, rig, materiales o animaciones sin una necesidad técnica demostrada.

### 6.2. Gasfitero — Mateo

Existe un borrador cartoon basado en la misma familia Worker del electricista.

Se planteó mantener:

- Paleta azul acero.
- Personalidad madura y tranquila.
- Silueta diferenciada.
- Compatibilidad con el AnimKit existente.
- Firma visual futura mediante gorra y llave de gasfitería.

Debe distinguirse del otro modelo de Mateo documentado en `MATEO_BASE_3D.md`, correspondiente a una línea de realismo estilizado.

Para esta fase se utilizará la familia cartoon aprobada, no el modelo realista.

El gasfitero debe conservar `build: manual` hasta superar la revisión artística.

### 6.3. Clienta — Doris

Se preparó una ficha para incorporar un personaje femenino civil.

Base propuesta:

```text
Quaternius Ultimate Modular Women Pack
Licencia: CC0
Pack: modular-women
```

Se eligió esta familia para evitar construir un personaje femenino mediante un simple recoloreado del Worker masculino.

Pendientes técnicos:

- Confirmar disponibilidad del pack.
- Verificar licencia.
- Identificar el nombre exacto del archivo `.blend`.
- Comprobar estructura del rig.
- Validar compatibilidad con el AnimKit.
- Verificar expresiones y sincronización labial.
- Revisar silueta, vestuario, materiales y apariencia final.

El nombre de la base utilizado en la propuesta anterior no estaba confirmado físicamente. No asumir que `Casual Character.blend` existe en el pack femenino.

### 6.4. Cliente — Bruno

Se preparó una ficha para un personaje masculino civil.

Base propuesta:

```text
Quaternius Ultimate Modular Men Pack
Casual Character
Licencia: CC0
```

Se debe reutilizar el pack existente si ya contiene la base civil requerida.

Verificar el nombre real del archivo `.blend`, los materiales disponibles, el rig y la compatibilidad con las animaciones existentes.

La diferenciación debe lograrse mediante vestuario, silueta, paleta, expresiones y comportamiento, no solamente mediante cambios de color.

### 6.5. Archivos preparados por la IA anterior

La IA anterior reportó haber preparado los siguientes cinco archivos:

```text
blender/scripts/servi/cast.py
blender/scripts/build_cartoon_cast.py
docs/produccion/ELENCO_NARRATIVO.md
docs/produccion/P2C_CARTOON_REFINADO.md
docs/produccion/PERSONAJES.md
```

**cast.py**

Ampliación del catálogo de personajes:

- Incorporación de las fichas de Doris y Bruno.
- Identificación interna de Rafa y Mateo.
- Paletas diferenciadas.
- Parámetros faciales por personaje.
- Referencias a los packs correspondientes.
- Notas sobre revisión artística y compatibilidad.

**build_cartoon_cast.py**

Generalización del constructor para admitir diferentes packs de Quaternius mediante el campo `pack`.

Cambio principal:

```python
pack = spec.get("pack", "modular-men")
```

La ruta de la base debe construirse utilizando el pack de cada personaje:

```python
base = os.path.join(
    qroot,
    pack,
    "Individual Characters",
    "Blends",
    spec["base"] + ".blend",
)
```

La ruta de salida de las variantes también debe utilizar el pack correspondiente, en lugar de mantener `modular-men` como valor fijo.

La compatibilidad hacia atrás debe conservarse.

El comportamiento de `--all` no debe incorporar automáticamente personajes pendientes de aprobación artística. Los personajes nuevos deben permanecer en modalidad manual hasta su aprobación.

**ELENCO_NARRATIVO.md**

Nuevo documento central con:

- Biblia de personajes.
- Identidades visuales.
- Personalidades.
- Roles narrativos.
- Roles humorísticos.
- Voces propuestas.
- Parámetros de Piper.
- Reglas de continuidad.
- Comandos de construcción.
- Procedencia y licencias.
- Límites técnicos conocidos.

**P2C_CARTOON_REFINADO.md**

Actualización de la tabla del elenco y documentación de las nuevas bases civiles.

**PERSONAJES.md**

Referencia cruzada entre el elenco SVG original de P1 y el nuevo elenco cartoon 3D de FASE 4.8.

### 6.6. Validaciones realizadas

La IA anterior reportó:

- Escritura local de `cast.py`.
- Escritura local de `build_cartoon_cast.py`.
- Validación sintáctica exitosa de ambos archivos Python.
- Preparación del documento central del elenco.
- Actualización de los dos documentos existentes.

No existe evidencia de:

- Construcción efectiva de todos los personajes en Blender.
- Renderizado de los nuevos personajes.
- Compatibilidad real de todos los rigs.
- Aprobación artística de Doris, Bruno y Mateo.
- Commit exitoso.
- Push exitoso.

No confundir la finalización de las fichas y del código con la aprobación visual definitiva del elenco.

---

## 7. PRIMERA TAREA — Recuperar y publicar el punto 1

Antes de realizar nuevos cambios, verificar el estado real del repositorio.

```powershell
git status
git branch --show-current
git remote -v
git log -5 --oneline
git diff --stat
git diff
git diff --cached
git fetch servi main
git log servi/main -5 --oneline
```

Comprobar si los cinco archivos preparados están disponibles localmente o si ya fueron publicados por otro proceso.

Si están disponibles, reutilizarlos. No reconstruirlos innecesariamente.

Si no están disponibles, recuperar los cambios de la sesión anterior cuando sea posible. Reconstruir únicamente lo que realmente se haya perdido, siguiendo las especificaciones documentadas.

Ejecutar nuevamente las validaciones:

```powershell
python -m py_compile blender/scripts/servi/cast.py
python -m py_compile blender/scripts/build_cartoon_cast.py
git diff --check
```

Ejecutar también la suite oficial de verificación existente en `tools/verify/`, utilizando los comandos canónicos de `AGENTS.md` e `IA_LOCAL_INTEGRACION.md`.

Verificar que no se haya alterado el personaje master ni introducido regresiones.

Preparar un commit exclusivo para este bloque:

```powershell
git add blender/scripts/servi/cast.py
git add blender/scripts/build_cartoon_cast.py
git add docs/produccion/ELENCO_NARRATIVO.md
git add docs/produccion/P2C_CARTOON_REFINADO.md
git add docs/produccion/PERSONAJES.md

git commit -m "feat(elenco): fase 4.8 completa fichas narrativas y builder multi-pack"
```

Antes de publicar, confirmar que el commit contiene únicamente los cambios correspondientes y que la rama local es compatible con el remoto.

Publicar únicamente en:

```powershell
git push servi HEAD:main
```

No utilizar `--force`. Si existen cambios remotos posteriores, integrarlos de forma segura antes de publicar.

Verificar:

```powershell
git fetch servi main
git rev-parse HEAD
git rev-parse servi/main
git rev-list --left-right --count HEAD...servi/main
git status
```

Resultado esperado, si no existen otros cambios concurrentes:

```text
HEAD = servi/main
0 0
Working tree clean
```

Registrar el hash del commit, archivos publicados y resultados de las pruebas.

Una vez publicada correctamente esta entrega, continuar con el punto 2.

---

## 8. PUNTO 2 — Personalidades y voces

### Estado: diseñado parcialmente, pendiente de implementación y verificación efectiva

La IA anterior ya realizó la investigación inicial sobre voces disponibles en Piper y definió una propuesta de casting vocal.

No repetir esta investigación desde cero. Utilizarla como punto de partida y verificar los recursos reales disponibles.

### 8.1. Casting vocal propuesto

| Personaje | Voz Piper | Estado |
|---|---|---|
| Rafa | `es_MX-claude-high` | Utilizada anteriormente en P1 |
| Mateo | `es_ES-davefx-medium` | Cadena local y licencia previamente verificadas |
| Doris | `es_ES-sharvard-medium` | Candidata, pendiente de validación |
| Bruno | `es_MX-ald-medium` | Candidata, pendiente de validación |

La documentación anterior indica que DaveFX cuenta con una cadena de licencia CC0 verificada y que Claude fue utilizado con un dataset Apache-2.0.

Las voces de Doris y Bruno deben superar la revisión de sus respectivas licencias antes de incorporarse a producción comercial.

### 8.2. Personalidades propuestas

**Rafa — Electricista**

Profesional, seguro, cercano, dinámico y resolutivo. Explica las cosas de manera sencilla y transmite confianza.

**Mateo — Gasfitero**

Experimentado, paciente, tranquilo y metódico. Habla pausadamente y utiliza un humor discreto.

**Doris — Clienta**

Expresiva, práctica, inteligente y espontánea. Representa las situaciones cotidianas que experimentan los clientes.

**Bruno — Cliente**

Curioso, entusiasta, algo improvisador y divertido. Puede protagonizar situaciones humorísticas sin resultar ofensivo ni exageradamente torpe.

### 8.3. Implementación técnica requerida

Verificar los modelos Piper existentes antes de descargar nuevos archivos.

Utilizar las rutas canónicas del proyecto, incluyendo cuando corresponda:

```text
tools/piper/voices/
storage/models/piper/
```

Cada voz debe disponer de:

- Modelo ONNX.
- Configuración correspondiente.
- Evidencia de procedencia.
- Licencia del modelo y dataset.
- Parámetros de síntesis reproducibles.
- Muestras de audio.
- Compatibilidad con Rhubarb.
- Compatibilidad con el sistema de sincronización labial.

Utilizar los parámetros soportados por la versión instalada de Piper:

```text
length_scale
noise_scale
noise_w
sentence_silence
```

Ajustar velocidad, pausas y expresividad de cada personaje mediante pruebas auditivas, evitando asumir que los parámetros propuestos son definitivos.

Priorizar un español natural y adecuado para el público peruano. Las voces españolas peninsulares propuestas deben evaluarse auditivamente antes de aprobarse.

### 8.4. Pruebas requeridas

Generar muestras de cada personaje que permitan evaluar:

- Conversación normal.
- Preguntas.
- Sorpresa.
- Alegría.
- Explicación de un servicio.
- Situaciones humorísticas.
- Pausas y reacciones.
- Pronunciación de Servi y términos locales.
- Conversación entre dos o más personajes.

Validar la cadena completa:

```text
Texto
→ Piper TTS
→ Audio WAV
→ Rhubarb Lip Sync
→ Fonemas
→ Timeline
→ Animación facial
→ Render de prueba
→ Verificación audiovisual
```

No limitar el trabajo a generar archivos WAV. El objetivo es dejar un sistema de actuación vocal reutilizable, integrado con los personajes y sus expresiones.

Documentar los resultados y publicar el punto 2 en un commit independiente una vez superadas las verificaciones.

---

## 9. PUNTO 3 — Primer anuncio narrativo

### Estado: planificación realizada, implementación pendiente

La IA anterior diseñó el concepto del primer anuncio:

**«Se fue la luz»**

Campaña propuesta:

```text
campaigns/2026-12-08_reel_anuncio-narrativo-01/
```

Características:

- Objetivo: captación de clientes.
- Mercado: Junín, Perú.
- Formato: vertical 9:16.
- Resolución: 1080 × 1920.
- Duración objetivo: aproximadamente 30 segundos.
- FPS: 30.
- Producción: completamente local.
- Presupuesto: USD 0.
- Plataformas: Facebook Reels, TikTok, Instagram Reels y WhatsApp Estados.

Personajes participantes: Rafa, Doris y Bruno.

Mateo se reserva para futuros anuncios relacionados con gasfitería.

### Escenas propuestas

| Escena | Contenido |
|---|---|
| E1 | Se produce un apagón en la sala. |
| E2 | Bruno intenta resolverlo mediante situaciones cómicas. |
| E3 | Doris utiliza Servi para encontrar un electricista. |
| E4 | Rafa llega, revisa y resuelve el problema. |
| E5 | Reacción de los personajes y remate humorístico. |
| E6 | Cierre publicitario, marca y llamada a la acción. |

Reutilizar la sala modular de P2, el lenguaje humorístico de P3A, los clips `SRV_*` y las expresiones existentes.

Las pantallas de la aplicación deben provenir de capturas reales.

No inventar funcionalidades, promesas comerciales, garantías o testimonios.

El profesional debe transmitir confianza y competencia. El humor debe surgir de las situaciones, objetos y reacciones, no de presentar al técnico como incompetente.

### Estructura prevista de campaña

```text
campaigns/2026-12-08_reel_anuncio-narrativo-01/
├── campaign.yaml
├── brief.md
├── facts.md
├── assets.csv
├── script.md
├── storyboard.md
├── prompts.md
├── copies.md
├── generation-log.csv
├── review.md
├── metrics.csv
└── escenas/
    ├── E1.md
    ├── E2.md
    ├── E3.md
    ├── E4.md
    ├── E5.md
    └── E6.md
```

Cada escena debe ser producible de manera independiente, con sus personajes, diálogos, animaciones, cámaras, iluminación, efectos, duración y pruebas.

La planificación anterior contiene tiempos preliminares que deben ajustarse a la duración real de los diálogos y a los 30 segundos objetivo.

No comenzar la producción definitiva del anuncio hasta disponer de los personajes y voces necesarios, debidamente validados.

---

## 10. PUNTO 4 — Sistema de audio narrativo

### Estado: planificación realizada, implementación pendiente

Documento previsto:

```text
docs/produccion/AUDIO_NARRATIVO.md
```

Ampliar el sistema de audio existente para soportar:

- Voces independientes por personaje.
- Sonido ambiental por escenario.
- Música de fondo.
- Efectos sonoros.
- Silencios narrativos.
- Pausas humorísticas.
- Ducking automático durante los diálogos.
- Mezcla y normalización final.

Reutilizar `scripts/build-audio.mjs` y los recursos sonoros existentes.

Para el primer anuncio se propusieron efectos como interruptores, apagón, timbre, encendido de luces, interacciones con el teléfono y aplausos.

Mantener la normalización final de aproximadamente -14 LUFS, siguiendo el sistema documentado.

Evitar música o efectos que oculten las voces y las pausas humorísticas.

---

## 11. PUNTO 5 — Automatización mediante OpenCode

### Estado: planificación realizada, implementación pendiente

Skill propuesta:

```text
.opencode/skills/servi-anuncio/SKILL.md
```

La finalidad es que OpenCode pueda producir nuevas escenas y anuncios reutilizando los recursos existentes sin reconstruirlos en cada campaña.

Flujo esperado:

```text
Brief publicitario
→ Guion narrativo
→ División por escenas
→ Selección de personajes
→ Selección de escenarios
→ Animaciones y expresiones
→ Generación de voces
→ Sincronización labial
→ Configuración de cámaras e iluminación
→ Renderizado independiente
→ Incorporación de audio
→ Verificación por escena
→ Agrupación en Remotion
→ Verificación final
→ Exportación publicitaria
```

La skill debe incluir comandos reales, rutas, reglas de decisión, recuperación ante fallos y procedimientos de validación.

No declarar automatizado un proceso que solamente se encuentre documentado. Verificar su ejecución efectiva.

Actualizar cuando corresponda:

```text
AGENTS.md
CHANGELOG.md
docs/INDICE_DOCUMENTACION.md
PROJECT_STATUS.md
```

Respetar los mecanismos existentes de generación automática de documentación y catálogo.

No registrar activos como construidos si todavía no existen físicamente.

---

## 12. Orden obligatorio de continuidad

1. Recuperar los cinco archivos preparados en el punto 1.
2. Verificar el estado local y remoto.
3. Repetir las validaciones técnicas.
4. Realizar el commit y push pendiente a `servi/main`.
5. Confirmar el hash y la sincronización con el remoto.
6. Continuar con el punto 2: personalidades y voces.
7. Verificar las voces y la cadena de sincronización labial.
8. Completar las validaciones 3D pendientes del elenco antes de utilizarlo en producción.
9. Documentar y publicar el punto 2.
10. Continuar posteriormente con los anuncios narrativos, sonido y automatización.

### 13. Restricciones generales

- No rehacer trabajos ya completados.
- No modificar el master aprobado innecesariamente.
- No cambiar la versión de Blender.
- No reinstalar herramientas funcionales.
- No consumir créditos de servicios externos.
- No utilizar generación de pago.
- No introducir parches aislados cuando sea posible resolver la necesidad mediante componentes reutilizables.
- No publicar archivos binarios pesados, modelos o renders sin respetar las reglas de almacenamiento del repositorio.
- No realizar push a otros remotos.
- No utilizar force push.
- No declarar pruebas aprobadas sin haberlas ejecutado.
- No confundir preparación documental con implementación efectiva.
- No avanzar al siguiente bloque sin registrar el resultado del anterior.

### 14. Reporte obligatorio al finalizar cada bloque

Entregar un resumen con:

- Estado del trabajo.
- Archivos creados y modificados.
- Cambios técnicos realizados.
- Pruebas ejecutadas.
- Resultados PASS, WARN, FAIL y SKIP.
- Compatibilidad con el sistema existente.
- Costos generados.
- Limitaciones pendientes.
- Hash del commit.
- Estado del push a `servi/main`.
- Siguiente tarea.

**Comienza recuperando y publicando el punto 1. Una vez confirmado el push, continúa directamente con el desarrollo y validación del punto 2, aprovechando toda la investigación y planificación anterior.**