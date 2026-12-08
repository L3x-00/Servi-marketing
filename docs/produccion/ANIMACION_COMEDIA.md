# FASE 4.7 — Sistema de animación y comedia

Respuesta al mandato del proyecto: **escenas animadas divertidas y para todo
público que empujen la marca y el negocio**, con la calidad y la animación como
prioridad. Esta fase convierte al elenco cartoon de la FASE 4.6.4 (aprobado en
geometría y rostro) en **actores**: un lenguaje de actuación, un kit de clips
reutilizables, expresiones faciales keyframables, tres pilotos de comedia y un
control de calidad específico de animación.

- Entrada: variante cartoon del electricista (FASE 4.6.4), **intacta**.
- Salida: variante **AnimKit** derivada (`storage/library/quaternius/modular-men/variants/Servi-Electricista-AnimKit.blend`) + pilotos P3 en `storage/blender/p3/`.
- Costo: $0.00 — Blender local, cero generación pagada, cero recursos externos nuevos.
- Base: set, iluminación y composición aprobados en P2 (se reutilizan sin
  tocar); 24 acciones del pack Quaternius conservadas; pipeline Blender + Python.
- Cadena de derivados (regla de oro): `Worker.blend` (CC0, intacto) →
  `Servi-Electricista-Cartoon.blend` (4.6.4, intacto) →
  `Servi-Electricista-AnimKit.blend` (esta fase) → `p3_*.blend` (pilotos).

## Qué se construyó

| Pieza | Archivo | Contenido |
|---|---|---|
| Lenguaje de actuación: Rig IK, poses P2 + poses de comedia, cine de luz, curvas, NLA | `blender/scripts/servi/animakit.py` | Nuevo |
| Sistema de expresiones faciales keyframables (7 presets + parpadeo + boca abierta) | `blender/scripts/servi/expressions.py` | Nuevo |
| Kit de 12 clips de actuación reutilizables (Acciones `SRV_*`) | `blender/scripts/servi/clips.py` | Nuevo |
| Builder de la variante AnimKit: expresiones + clips + QA + manifiesto + catálogo | `blender/scripts/build_animation_kit.py` | Nuevo |
| Tres pilotos de comedia (gag → pausa → reacción), un marco narrativo cada uno | `blender/scripts/p3/build_gag.py` | Nuevo |
| Manifiesto del AnimKit (13.º ítem del catálogo) | `library/items/servi-anim-kit-electricista.json` | Nuevo |
| Guía de estilo, comedia y QA (este archivo) | `docs/produccion/ANIMACION_COMEDIA.md` | Nuevo |

---

## ① Guía de estilo de animación

El look objetivo es **ilustración animada 2D en 3D**, no simulación: cada
movimiento está *autorado*, no *calculado*. La referencia es la animación
clásica de cartón, no el motion capture.

### Los doce principios, aplicados a Servi

| Principio | Cómo se aplica aquí | Dónde |
|---|---|---|
| **Timing y espaciado** | Las poses extremas se clavan en frames exactos; el espaciado lo firma la curva (denso en extremos, rápido al centro). Nada de duraciones «redondas por defecto»: cada beat dura lo que tarda leerlo. | `Rig.key()` + `polish()` |
| **Ease in / ease out** | **Cobertura total: interpolación BEZIER con handles AUTO_CLAMPED en todo el brazo y las cámaras. La interpolación lineal está prohibida** — es el antipatrón nº 1 de la animación barata. | `animakit.polish()` |
| **Anticipación** | Ninguna acción mayor empieza sin preparación contraria: el saludo se arma atrás (f8), el pulgar baja antes de subir (f6), el salto se agacha antes de estallar (f8). | beats de cada clip |
| **Exageración** | Moderada y controlada: retroceso ×1,2, brazos en V al celebrar, cabeza atrás al estirarse. Es publicidad amable, no slapstick extremo. | poses de comedia |
| **Aplastar y estirar** | Solo donde no rompe la silueta del oficio: squash sutil de cadera al aterrizar (`pose_land`), estirón de puntillas (`pose_stretch`). La malla no se deforma (regla 4.6.4). | poses step/land/stretch |
| **Acción secundaria** | La cara acompaña SIEMPRE al cuerpo (focus mientras trabaja, oops cuando falla); el destornillador vive en la mano aunque los dedos no lo mencionen. Nunca compite con la acción principal. | `Actor.E()` en P3 |
| **Acción consecutiva y solapamiento** | Las poses se autoran pose-a-pose y la curva genera el solapado natural; el settle de cada clip (último 20 % de frames) es deliberado. | estructura de clips |
| **Entrada lenta / salida lenta** | Igual que ease: AUTO_CLAMPED lo garantiza en ambos extremos de cada transición. | `polish()` |
| **Arcos** | Los objetivos IK (`rig.arms`) viajan por puntos intermedios elevados, nunca en línea recta: el saludo sube pasando por fuera. | tablas de beats |
| **Apetito visual (appeal)** | El personaje siempre es simpático incluso fallando: «oops» asimétrico (una ceja arriba), nunca agresivo. Todo público, siempre. | preset `oops` |
| **Puesta en escena** | Una idea por plano; el gag ocurre en el tercio central de 9:16; el corte nunca ocurre a mitad de gag. | cámaras P3 |
| **Dibujado a mano / seguir el volumen** | N/A directo, pero su herencia manda: los cambios de expresión son a saltos (estilo 2D), no morphs suaves. | swaps `SRVE_*` |

### Timing de referencia (30 fps)

- Transición de pose (reposo → gesto): **6–12 frames**. Snap cómico (pop del
  pulgar, golpe 1 del tap): **4–6 frames**.
- **Pausa cómica: 12–24 frames** — el silencio ES el chiste; no se recorta.
- Parpadeo: cierre de **2–4 frames**, cada **2–4 segundos** de plano.
- Beat mínimo legible en móvil: **0,5 s** (15 frames). Nada relevante dura menos.
- Gag completo (planteo → pausa → reacción): **2–4 s**. Piloto completo: 8–11 s.

### Qué sí / qué no

| Sí | No |
|---|---|
| Curvas BEZIER / AUTO_CLAMPED en todo | Interpolación lineal en cualquier canal |
| Anticipación antes de cada acción mayor | Acciones que empiezan desde cero sin aviso |
| Pausas largas para el gag (el público ríe en el silencio) | Rellenar cada frame con movimiento |
| Cara que acompaña al cuerpo en cada beat | Cuerpo animado con cara congelada |
| Cámara con micro-desplazamiento (viva) | Cámaras estáticas de trípode en plano largo |
| Un cambio de luz por beat (estado, no gradiente continuo) | Luces «respirando» sin intención |
| Overshoot ≤ 15 % del recorrido, con settle | Rebotes elásticos de dibujo animado agresivo |
| Cambios de expresión a saltos (lectura 2D) | Morphs faciales lentos tipo realismo |

---

## ② Kit de animaciones base

Doce clips de actuación, guardados como **Acciones** `SRV_*` dentro del
AnimKit. Un clip = una intención. Autorados en el origen: la escena los
posiciona (`arm.location`) o los monta en el NLA (`animakit.nla_strip`).
Las 24 acciones del pack Quaternius (Idle, Walk, Run…) se conservan intactas:
el kit Servi aporta **actuación de campaña**, no locomoción.

| Clip | Frames | Pico | Uso |
|---|---|---|---|
| `SRV_idle_breathe` | 96 | f22 | esperas, fondos, loops de espera |
| `SRV_wave_welcome` | 66 | f18 | saludo de apertura / presentar al técnico |
| `SRV_thumbs_up` | 42 | f14 | cierre de trabajo bien hecho |
| `SRV_inspect_tool` | 96 | f28 | beat de trabajo, pausa activa |
| `SRV_tap_fix` | 36 | f12 | gag: mantenimiento percusivo |
| `SRV_react_surprise` | 30 | f6 | respuesta a gag o encendido |
| `SRV_react_shrug` | 54 | f20 | «no funcionó», pausa de risa |
| `SRV_celebrate_win` | 54 | f16 | payoff del problema resuelto |
| `SRV_present_open` | 48 | f24 | mostrar el antes/después |
| `SRV_bow_thanks` | 48 | f22 | cierre amable, agradecimiento |
| `SRV_look_around` | 66 | f24 | búsqueda, comedia de espera |
| `SRV_dust_hands` | 42 | f18 | «listo para lo siguiente» |

Reutilización en una escena de campaña:

```python
from servi import animakit as AK
AK.nla_strip(arm, "ServiAct", "SRV_wave_welcome", start=24, scale=1.0)
```

Añadir un clip: 1) pose o beats nuevos en `servi/clips.py`; 2) fila en
`CLIP_TABLE` (frames, pico, uso); 3) regenerar el AnimKit; 4) fila en la tabla
de arriba y en el manifiesto. El mismo kit sirve para el elenco completo:
gasfitero y técnico comparten el esqueleto del Worker.

---

## ③ Librería de expresiones faciales

El rostro cartoon de 4.6.4 (fijo) pasa a ser un **sistema keyframable** sin
tocar rig ni malla: los orígenes de cada pieza se centran
(`origin_set`) para que las transformaciones pivoten bien, y dos piezas nuevas
de intercambio cubren los estados que una transformación no lee.

**Cómo se obtienen las piezas (`SRVC_*`)**: `servi.cartoon.extract_face_parts()`
separa las islas de geometría del rostro original (ojos, cejas y bigote-boca,
con sus materiales y pesos) en objetos animables `SRVC_Eye_L/R`,
`SRVC_Brow_L/R` y `SRVC_Smile`, y las retira de `Worker_Head`. La apariencia
aprobada no cambia: son exactamente las mismas islas, en la misma posición. Si
el rostro ya trae `SRVC_*` (variantes anteriores) no se duplica nada. El camino
antiguo de superposición (`face_style="overlay"`) se conserva como opción, pero
el valor por defecto es `"original"`. Las piezas de intercambio
(`SRVE_LidClosed_*`, `SRVE_MouthOpen`) se siguen generando encima del rostro
real.

| Preset | Cejas | Ojos | Boca | Uso |
|---|---|---|---|---|
| `rest` | reposo | abiertos | sonrisa | base de todo plano |
| `happy` | arriba, arqueadas | ×1,05, sonrisa ×1,18 | sonrisa grande | logro, saludo, cierre |
| `proud` | arriba leve | ×1,02 | sonrisa ×1,12 | presentar trabajo |
| `surprise` | arriba ×1,08 | ×1,18 | **O abierta** | estallido de luz, gag |
| `focus` | abajo, fruncidas | entornados (×0,62 vertical) | sonrisa corta | trabajo, inspección |
| `oops` | **asimétricas** (L arriba, R abajo) | L ×1,12 / R entornado | **O pequeña** | «uy…», fallo cómico |
| `blink` | — | **cerrados** (párpado 2D) | sonrisa | parpadeo de 2–4 frames |

Micro-actuación, reglas:

- **Bigote**: en el `Worker` de Modular Men la pieza «boca» extraída del pack es
  el bigote (material `Moustache`). `apply()` **no** la oculta al abrir la boca:
  `SRVE_MouthOpen` se genera debajo (`below_piece`), así el bigote no
  desaparece al hablar. En las bases civiles la pieza es una boca real y sí se
  oculta cuando la boca abierta la reemplaza.

- **Parpadeo**: cada **2–4 s** por plano; cierre exacto de 2–4 frames
  (`ex.blink(frame, close=3, back="focus")`); nunca durante el gesto pico
  (ocultaría la reacción), sí durante esperas y pausas.
- **Mirada de pensar**: `focus` + cabeza ladeada (`pose_look` con
  `side` bajo) en las esperas; el personaje nunca mira a la nada.
- **Estado completo por frame**: `ex.apply(f, preset)` clava TODOS los canales
  (cejas, ojos, boca, mejillas, visibilidades) — ninguna pieza queda en estado
  viejo. Los cambios son a saltos (`hide_render` CONSTANTE), lectura 2D.
- La asimetría (`oops`) es el secreto cómico: una ceja arriba y otra abajo lee
  «¿y ahora qué hago?» a 60 px.

API: `EXE.prepare(arm)` → controlador (extrae las piezas del rostro original si
aún no existen); `apply(frame, preset, **over)`, `set(preset)` para stills,
`blink(frame, close, back)`.

---

## ④ Tres pilotos de comedia (P3)

Tres escenas de **8–11 s** en 1080×1920 sobre el set aprobado de P2, una por
marco narrativo de `content-library/story-frameworks/`. Estructura común:
**gag → pausa → reacción**. La regla de oro: **el gag se entiende sin audio**
— el SFX (que se añade en Remotion) refuerza, no explica.

### P3A «El apagón» — problema → solución (270 f ≈ 9 s)

| Beat | Frames | Qué pasa |
|---|---|---|
| Trabajo tranquilo | 1–48 | en el banco, ajusta la lámpara encendida, cara `focus` |
| Planteo | 54–63 | la luz parpadea y **muere**; la sala pasa a penumbra |
| Pausa + oops | 66–76 | se aparta, cara `oops` (pausa de lectura) |
| **Gag** | 78–104 | golpecito técnico ×2 con el índice — el primero no hace nada (**silencio**), el segundo **estalla la luz** |
| Reacción | 105–132 | sobresalto, cara `surprise`, retroceso |
| Payoff | 132–270 | orgulloso, celebra en el banco (con el balancecito), cierra a cámara |

Cine: 4 cámaras (general → primer plano del gag → reacción → push-in final).
Luz: `day` → `dim` (muere) → `bright` (estalla).

### P3B «La bombilla dudosa» — antes → después (250 f ≈ 8,3 s)

| Beat | Frames | Qué pasa |
|---|---|---|
| **Antes** | 1–44 | sala en penumbra, lámpara muerta; instala la bombilla |
| Pausa | 44–56 | termina, se echa atrás satisfecho, mira la lámpara… **nada** |
| Gag 1 | 56–90 | golpecitos ×2 — nada; **pausa larga** mirando a cámara |
| Gag 2 | 90–110 | encogido de hombros cómico («no salió») |
| Rendición | 110–196 | baja del banco y **se limpia las manos**: se rindió |
| **Después** | 202 | la luz **estalla sola** justo cuando ya no la esperaba (timing cómico: el payoff llega tarde) |
| Reacción | 206–250 | sorpresa → feliz → pulgar arriba → presenta la sala brillante |

Cine: 4 cámaras (instalación → primer plano de la pausa → suelo → push-in
final). Luz: `dim` todo el antes → `bright` en f202.

### P3C «Un día de técnico» — día en la vida (330 f ≈ 11 s, 3 actos)

| Acto | Frames | Qué pasa |
|---|---|---|
| Mañana | 1–110 | centro de la sala: estirón de puntillas, mira alrededor, saludo |
| Mediodía | 111–220 | junto a la caja de herramientas: **inspecciona el destornillador** (lo gira, lo entorna), **golpecito contra la palma ×2** (callback del gag A), asiente satisfecho, se limpia las manos |
| Tarde | 221–330 | la sala enciende (lámpara + luz cálida): presenta el día, pulgar arriba, venia de gracias, saludo de cierre |

Cine: una cámara viva por acto (cortes en f111 y f221). El destornillador
solo existe en el acto 2 (visibilidad a saltos). Luz: `day` → `bright` en f224.

### Reglas de comedia de los tres pilotos

1. **Una idea por plano.** El gag nunca compite con un cambio de cámara.
2. **La pausa es el chiste.** 12–24 frames de silencio entre golpe y reacción.
3. **Regla de tres.** Dos intentos fallidos + uno que funciona (o que funciona
   solo, tarde: P3B).
4. **Todo público siempre.** El humor es de situación (cosas que no encienden,
   golpecitos mágicos), nunca a costa del técnico ni del cliente.
5. **El SFX lleva ~50 % de la gracia** (tac-tac, ¡fwoosh!, silencio absoluto en
   la pausa) — se puesta en Remotion; si el gag no sobrevive en mudo, se
   re-guiona antes de gastar en audio.
6. **CTA**: los pilotos cierran en gesto (pulgar/venia) sin texto; el CTA real
   se compone en Remotion reutilizando `content-library/calls-to-action/`
   (provider-ctas.md) sobre el fondo del plano final.

### Medición (cuando se publiquen, con autorización de Alex)

- **Retención al segundo 3** (el gag debe plantearse antes de f90).
- **Tiempo de visualización por tipo de gag** (tap percusivo vs. payoff tardío
  vs. montaje) — decide qué gags llenan las campañas.
- Reproducciones completas del piloto de 8–11 s (objetivo: >70 %).

---

## Cómo se reconstruye

```powershell
$bl = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$var = "D:\servi-marketing\storage\library\quaternius\modular-men\variants"
$p3  = "D:\servi-marketing\storage\blender\p3"

# 0. Requisitos: variante cartoon (4.6.4) y set P2 ya generados
& $bl -b -P blender\scripts\build_cartoon_cast.py -- --character electricista --qa
& $bl -b -P blender\scripts\p2\build_scene.py -- --out "$p3\..\p2\p2_scene.blend" --worker "$var\Servi-Electricista-Cartoon.blend" --soft

# 1. Variante AnimKit (expresiones + 12 clips) + hoja de control
& $bl -b -P blender\scripts\build_animation_kit.py -- --character electricista --qa

# 2. Pilotos de comedia (uno por marco narrativo) + stills de revisión
& $bl -b -P blender\scripts\p3\build_gag.py -- --scene a --stills 30,92,110,144
& $bl -b -P blender\scripts\p3\build_gag.py -- --scene b --stills 64,98,172,206
& $bl -b -P blender\scripts\p3\build_gag.py -- --scene c --stills 18,88,171,240

# 3. Secuencia completa de un piloto (render.py de P2 sirve igual)
& $bl -b -P blender\scripts\p2\render.py -- --blend "$p3\p3_a.blend" --out "$p3\frames_a" --start 1 --end 270 --res 1080 --samples 16

# 4. Validar biblioteca y dejar el catálogo al día
python blender\scripts\library_index.py --verify --write
```

Stills de control en `storage/blender/characters/electricista/renders/animkit/`
(hoja de expresiones: `expr_*.png`; picos del kit: `clip_*.png`) y en
`storage/blender/p3/stills_a|b|c/`.

### Compatibilidad con Blender 5.2

Blender 5.2 eliminó `Action.fcurves`: las curvas viven ahora en
`action.layers[*].strips[*].channelbags[*].fcurves`, indexadas por *slot*. Todo
el código del proyecto accede por **un único punto**: `servi.curves`
(`action_fcurves()`, `action_frame_range()`, `set_interpolation()`,
`action_objects()`). No se escribe `action.fcurves` en ningún script; si aparece
una API nueva, se adapta ese módulo y no cada herramienta. `animakit`,
`expressions`, `p3/build_gag` y `pilot/anim` ya delegan ahí. El Refinement de
curvas (BEZIER/AUTO_CLAMPED) se mantiene intacto: el accessor devuelve los
mismos F-curves que antes.

## Presupuesto y rendimiento

- Sin costos: Blender local, cero generación pagada, sin descargas.
- El AnimKit agrega al cartoon solo malla mínima (párpados + boca: ~200 tris)
  y 12 acciones livianas — EEVEE en la GTX 1650 no nota la diferencia; el
  costo de render por frame es el de P2.
- Pilotos de 250–330 frames a 1080×1920: ~15–25 min cada uno, igual que P2.
- Stills de control: minutos.

## ⑤ Control de calidad: checklist QA de animación

Se aplica a cada pieza animada antes de mostrarla a Alex. Un «no» en
cualquier bloque rojo = reprobar y regenerar.

**Principios**
- [ ] Sin interpolación lineal en ningún canal (`polish()` corrido; revisar
      editor de curvas en muestra aleatoria de 3 huesos + 1 cámara).
- [ ] Toda acción mayor tiene anticipación; todo gesto tiene settle.
- [ ] Overshoot ≤ 15 % del recorrido; sin rebotes elásticos agresivos.

**Timing y fluidez**
- [ ] 30 fps exactos (24 aceptable solo si toda la pieza es 24; **nunca
      mezclado**); sin saltos de frame en la reproducción completa.
- [ ] Pausas cómicas de 12–24 frames presentes y NO recortadas.
- [ ] Parpadeo cada 2–4 s; nunca en el pico del gesto.

**Legibilidad 9:16 (móvil)**
- [ ] El gag ocurre en el tercio central vertical; se lee a 540 px de ancho.
- [ ] La silueta del personaje nunca se funde con el fondo en el pico del
      gesto (contraste chaleco/pared).
- [ ] El oficio se reconoce a 60 px (chaleco + casco).
- [ ] Un plano = una idea; el corte nunca cae a mitad de gag.

**Gag y comedia**
- [ ] El gag se entiende **con el video en mudo** (SFX solo refuerza).
- [ ] Regla de tres o payoff tardío según el marco; reacción clara al cierre.
- [ ] Humor de situación, apto para todo público; el técnico nunca es el
      payaso (el objeto falla, el profesional resuelve).

**Marca y continuidad**
- [ ] Paleta: naranja de marca solo en acentos y chaleco del electricista;
      materiales mate sin brillitos plásticos.
- [ ] Cara consistente con los stills aprobados de 4.6.4 (ojos, sonrisa,
      casco despejado).
- [ ] Luz por estados (`dim`/`day`/`bright`), sin gradientes sin intención.
- [ ] CTA compuesto en Remotion desde `content-library/calls-to-action/`;
      nada de claims fuera de `docs/FUNCIONES_PUBLICITABLES.md`.

**Técnico**
- [ ] 1080×1920, EEVEE, AgX, PNG sin alpha; sin frames vacíos ni NaN.
- [ ] Manos no atraviesan props (revisar stills de pico del kit).
- [ ] `library_index.py --verify` en verde tras registrar la pieza.

## Procedencia y licencia

- Cadena CC0 íntegra: Worker (Quaternius CC0) → cartoon 4.6.4 → AnimKit 4.7.
  Uso comercial, modificación y redistribución permitidos; crédito por
  cortesía: «Quaternius (CC0)».
- El AnimKit se registra como `servi-anim-kit-electricista` (13.º ítem del
  catálogo) con `derived_from: servi-cartoon-electricista`. El builder completa
  `source`/`sha256`/`bytes` y los picos de cada clip al ejecutarse, y actualiza
  `library/catalog.json`.
- Binarios en `storage/` (fuera de Git); en Git solo scripts, manifiestos y
  documentación.

## Límites conocidos

- Los clips son **actuación sin locomoción**: caminar/correr usan las acciones
  del pack Quaternius; si una campaña necesita caminar con estilo Servi, es
  una fase aparte.
- Sin visemas propios del kit: la sincronía de labios se resuelve en la cadena
  de IA local (`docs/produccion/IA_LOCAL_INTEGRACION.md`) con Rhubarb en modo
  `-r phonetic` y `lipsync_probe.py`; los pilotos P3 siguen siendo mudos por
  diseño y la boca «O» (`SRVE_MouthOpen`) es la base del visema.
- La boca abierta y el párpado son **piezas de intercambio** (estilo 2D): no
  hay morph continuo entre sonrisa y O — es una decisión estética, no un
  límite técnico, y queda documentada como tal.
- El `oops` asimétrico es la expresión más experimental: validar en
  `expr_oops.png` antes de usarlo en campaña.
- Las poses de pierna para caminar no se autoraron (las piernas de P2 solo
  plantan): P3C evita caminar con cortes de montaje.

## Estado de la entrega

- **Hecho**: lenguaje de actuación (`animakit`), sistema de expresiones
  (`expressions`), kit de 12 clips (`clips`), builder AnimKit con QA y
  registro, tres pilotos P3 completos (cuerpo, cara, luces, cámaras,
  marcadores), manifiesto, catálogo (13 ítems), guía + QA (este documento).
- **Pendiente de revisión de Alex**: hoja de expresiones (`expr_*.png`),
  picos del kit (`clip_*.png`) y stills de los tres pilotos. Aprobación
  visual antes de renderizar secuencias completas.
- **No incluido**: audio/SFX (Remotion, fase siguiente), CTA compuesto,
  publicación, datos comerciales, gasto alguno. Nada se publica sin
  autorización expresa de Alex.
