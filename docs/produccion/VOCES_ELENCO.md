# Voces del elenco narrativo — FASE 4.8 (punto 2)

Sistema de actuación vocal del elenco cartoon, ejecutado en local con Piper.
Cada personaje tiene una voz asignada, parámetros de síntesis reproducibles,
licencia verificada y muestras de audio; la misma voz conduce después los
visemas del AnimKit y una expresión facial. Costo **$0.00**: no hay API, no hay
servicio y no hay crédito consumido.

> **Estado honesto (2026-12-08)**: la cadena técnica está construida y
> verificada. La **primera escucha ya se hizo** —la firmó el PO, no un agente— y
> el resultado fue: **ninguna voz aprobada**, las cuatro puntuaron 2/5 por
> naturalidad («nada robótico»), y la voz de Rafa además se percibió como
> femenina en un personaje hombre. Nada de lo que hay acá es publicable. Las
> variantes de prosodia y las propuestas de voz están en la sección 9b y se
> escuchan en la misma página; falta la segunda escucha.

## 1. Qué hay y qué no

| Sí | No |
|---|---|
| 4 voces en disco con modelo + config | Voz aprobada: las cuatro quedaron en revisión |
| 36 muestras (8 situaciones × 4 + 4 tomas de diálogo) y 1 escena | Pieza publicable ni testimonio |
| 36 timelines de visemas (Rhubarb → Servi) | Sincronía por fonema del español |
| 4 pruebas de rostro con stills | Emoción continua (Piper no la tiene) |
| Variantes de prosodia (4 perfiles) y 4 propuestas de voz | Naturalidad garantizada: hay techo de motor |
| Página de escucha con hoja de decisión | Aprobación auditiva: pendiente de la segunda escucha |

## 2. Casting

La ficha técnica 3D y la voz se identifican con el mismo id
(`blender/scripts/servi/cast.py` ↔ `config/voces-elenco.json`).

| id | Personaje | Voz vigente | Idioma | Calidad | Estado tras la escucha |
|---|---|---|---|---|---|
| `electricista` | Rafa | `es_MX-claude-high` | es-MX | high | **Rechazada**: se oyó voz de mujer. Reemplazo propuesto: `es_MX-ald-medium` |
| `gasfitero` | Mateo | `es_ES-davefx-medium` | es-ES | medium | En ajuste de prosodia |
| `doris` | Doris | `es_ES-sharvard-medium` | es-ES | medium | En ajuste de prosodia |
| `bruno` | Bruno | `es_MX-ald-medium` | es-MX | medium | En ajuste de prosodia |

Modelos en disco (fuera de Git):

| Archivo | Tamaño | Notas |
|---|---|---|
| `tools/piper/voices/es_ES-davefx-medium.onnx` | 60,3 MB | ruta canónica histórica del proyecto |
| `storage/models/piper/es_MX-claude-high.onnx` | 60,2 MB | |
| `storage/models/piper/es_MX-ald-medium.onnx` | 60,3 MB | |
| `storage/models/piper/es_ES-sharvard-medium.onnx` | 73,2 MB | SHA-256 `234dc4cf…528a54` |

`scripts/build-voice-cast.mjs --check` valida las cuatro (modelo + `.onnx.json`)
y su licencia antes de sintetizar.

## 3. Licencias y procedencia

| Voz | Dataset | Licencia del dataset | Uso comercial | Atribución |
|---|---|---|---|---|
| `es_MX-claude-high` | HirCoir/Piper-TTS-Spanish (Hugging Face Space) | **Apache-2.0** | Sí | No |
| `es_ES-davefx-medium` | propio del autor; fine-tune desde `nl_BE-rdh-medium` | **CC0 1.0** | Sí | No |
| `es_ES-sharvard-medium` | SHARVARD, University of Edinburgh (DataShare 10283/574) | **CC BY 3.0** | Sí | **Sí** |
| `es_MX-ald-medium` | rmcpantoja/Ald_Mexican_Spanish_speech_dataset; fine-tune desde `rdh` (CC0) | **Unlicense** (dominio público) | Sí | No |

- El repositorio `rhasspy/piper-voices` (que publica los pesos) es MIT; la
  licencia del dataset es la que manda para el uso del audio.
- **Doris exige atribución** (CC BY 3.0). Texto listo para el pie de la pieza o
  la ficha de la campaña:

  > Voz sintética generada con Piper a partir de `es_ES-sharvard-medium`; el
  > corpus SHARVARD (University of Edinburgh, DataShare 10283/574) se
  > distribuye bajo CC BY 3.0.

- Evidencia de DaveFX (model card + SHA-256 de la copia local):
  `docs/produccion/VOZ_DAVEFX_MODEL_CARD.md`; cadena CC0 confirmada por la
  prueba t1 de `tools/verify/verify.ps1`.
- El `MODEL_CARD` de `ald` fija los ajustes recomendados de inferencia
  (`noise_scale 0.5`, `noise_w 0.333`): se respetan.
- El catálogo oficial solo tiene **nueve voces en español**: daniela (es-AR,
  high), carlfm (es-ES, x_low), davefx, mls_10246 y mls_9972 (es-ES, low),
  sharvard, ald (+ `x_low`) y claude. No hay más donde elegir; la alternativa
  femenina latina es `es_AR-daniela-high`, con acento argentino, dataset
  CC BY-SA 4.0 y base inglesa `lessac`: no se adopta, queda documentada.

## 4. Registro medido (F0)

Medición propia con **YIN** (`tools/verify/voice_metrics.py`), validado antes de
usarse: 8 tonos armónicos de 90 a 240 Hz dan error 0,00 % y el ruido sin período
sale 0 % «sonoro» (`--selftest`). El grupo de cada personaje agrupa **todas las
tramas sonoras** de sus ocho situaciones (no promedia medianas), que es el método
canónico desde `--manifest`:

```powershell
python tools/verify/voice_metrics.py --manifest storage\audio\voces\manifest.json `
  --out storage\qa\elenco-voces\metricas-voz.json
```

| Personaje | Voz | F0 mediana | p10 | p90 | Ritmo | Voz sonora |
|---|---|---|---|---|---|---|
| Rafa | `es_MX-claude-high` | **186,8 Hz** | 146,0 Hz | 237,5 Hz | 145 ppm | 72 % |
| Mateo | `es_ES-davefx-medium` | **117,5 Hz** | 98,1 Hz | 160,5 Hz | 169 ppm | 39 % |
| Doris | `es_ES-sharvard-medium` (F) | **206,5 Hz** | 162,9 Hz | 249,7 Hz | 193 ppm | 78 % |
| Bruno | `es_MX-ald-medium` | **148,4 Hz** | 129,4 Hz | 169,0 Hz | 156 ppm | 76 % |

La primera medición de la fase (mediana de las medianas de cada muestra) dio
184,2 / 116,6 / 202,5 / 147,1 Hz. Al agrupar las tramas —método más defendible—
quedan las cifras de arriba: la diferencia es de 1 a 4 Hz y **no cambia ninguna
conclusión**. Se conserva la primera cifra solo como referencia histórica.

Referencia habitual en habla adulta: hombre ≈ 85–155 Hz, mujer ≈ 165–255 Hz.
Con esa referencia, **Rafa y Doris caen en banda femenina y Mateo y Bruno en
banda masculina**. La ficha de Rafa es un hombre con bigote y su voz se mueve
entre 146 y 237 Hz (p10–p90), por encima de las otras dos voces masculinas del
elenco. Esto **no** prueba cómo suena (el timbre no se mide con F0), pero sí
justifica la comparación A/B antes de producir el anuncio.

Muestra de la comparación (`--ab`, misma frase, otra voz):

| Archivo | Voz | Uso |
|---|---|---|
| `storage/audio/voces/_casting/electricista-es_MX-ald-medium.wav` | ald | Rafa con voz alternativa |
| `storage/audio/voces/_casting/bruno-es_MX-claude-high.wav` | claude | Bruno con voz alternativa |

## 5. Parámetros de síntesis

Piper no tiene control de emoción: la actuación sale del **texto** (frases,
pausas, puntuación) y de tres perillas. Se declaran por personaje en
`config/voces-elenco.json` y por situación en
`config/locucion-voces-elenco.json` (`prosody`, solo velocidad y pausa para no
romper el ajuste de ruido propio de cada modelo).

| Personaje | `length_scale` | `noise_scale` | `noise_w` | `sentence_silence` | Intención |
|---|---|---|---|---|---|
| Rafa | 0,98 | 0,667 | 0,80 | 0,30 s | ágil y seguro |
| Mateo | 1,10 | 0,500 | 0,333 | 0,55 s | pausado y metódico |
| Doris | 1,00 | 0,667 | 0,80 | 0,35 s | vivo, cotidiano |
| Bruno | 0,95 | 0,500 | 0,333 | 0,30 s | rápido y entusiasta |

`sentence_silence` solo actúa **entre** frases: una muestra de una sola frase no
lleva la pausa final. Por eso no se comparan palabras por minuto entre muestras
de distinta longitud; sirven para leer el ritmo relativo de cada personaje.

## 6. Guion de prueba (nueve situaciones)

`config/locucion-voces-elenco.json` cubre lo que pide la especificación. Cada
situación tiene una línea propia por personaje, escrita según su personalidad y
sin prometer precios, plazos ni cobertura.

| # | Situación | id | Preset facial |
|---|---|---|---|
| 1 | Conversación normal | `conversacion` | `rest` |
| 2 | Preguntas | `pregunta` | `focus` |
| 3 | Sorpresa | `sorpresa` | `surprise` |
| 4 | Alegría | `alegria` | `happy` |
| 5 | Explicación de un servicio | `servicio` | `rest` |
| 6 | Situación humorística | `humor` | `happy` |
| 7 | Pausas y reacciones | `pausas` | `rest` |
| 8 | «Servi» y términos locales | `servi` | `rest` |
| 9 | Diálogo entre personajes | `dialogo-se-fue-la-luz` | `rest` |

El diálogo (Doris + Rafa, 14,8 s) es el germen del anuncio del punto 3: cuatro
turnos, dos voces y el mismo motor. Todavía no es una pieza.

## 7. Cadena verificada

    texto → Piper (voz + parámetros) → WAV -16 LUFS / 48 kHz
          → Rhubarb (`-r phonetic`) → mouthCues
          → tools/verify/rhubarb_to_servi.py --preset <expresión>
          → blender/scripts/lipsync_probe.py → stills + resumen.json

```powershell
# 1. ¿está todo?
node scripts/build-voice-cast.mjs --check

# 2. 36 muestras + escena (manifiesto con voz, parámetros y licencia)
node scripts/build-voice-cast.mjs

# 3. visemas de las 36 muestras (0 fallos esperados)
node scripts/build-voice-cast.mjs --lipsync

# 4. solo la cadena de labios, reutilizando el manifiesto
node scripts/build-voice-cast.mjs --lipsync --solo-lipsync

# 5. comparación de casting
node scripts/build-voice-cast.mjs --ab

# 6. métricas por personaje (YIN, agrupando tramas)
python tools\verify\voice_metrics.py --manifest storage\audio\voces\manifest.json `
  --out storage\qa\elenco-voces\metricas-voz.json

# 7. página de escucha (HTML autocontenido, fuera de Git)
node scripts/build-listening-page.mjs
#    abrir: storage\qa\elenco-voces\escucha.html

# 8. rostro con la voz conduciendo la boca (Blender 5.2)
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b `
  -P blender\scripts\lipsync_probe.py -- `
  --visemes storage\qa\elenco-voces\doris\labios\servicio.visemes.json `
  --animkit storage\library\quaternius\modular-women\variants\Servi-Doris-AnimKit.blend `
  --out storage\qa\elenco-voces\doris\rostro --stills 6
```

Corrida del 2026-12-08:

| Prueba | Resultado |
|---|---|
| Voces listas (`--check`) | 4/4 con modelo y config |
| Síntesis | 36 muestras + 1 escena (14,8 s), 0 errores |
| Visemas | 36/36 timelines, 0 fallos |
| Rostro Rafa | 69 visemas aplicados · 314 frames · 5 stills |
| Rostro Mateo | 40 visemas · 209 frames · 5 stills |
| Rostro Doris | 24 visemas · 115 frames · 5 stills |
| Rostro Bruno | 44 visemas · 205 frames · 6 stills |
| Métrica F0 | `--selftest` PASS (8/8 tonos, ruido 0 %) |
| Página de escucha | 39 archivos referenciados, 0 faltantes (4 retratos, 32 muestras, 2 A/B, 1 escena) |

Salidas (fuera de Git): `storage/audio/voces/` (muestras + `manifest.json`) y
`storage/qa/elenco-voces/<id>/` (`labios/*.visemes.json`, `rostro/visema_*.png`,
`rostro/resumen.json`).

`rhubarb_to_servi.py` acepta ahora `--preset` (por defecto `rest`): la boca la
lleva el audio y la expresión base la pone el plano. El mapeo Preston Blair →
tres estados de boca sigue siendo aproximado (ver «Límites conocidos» de
`IA_LOCAL_INTEGRACION.md`); esta fase no lo cambia.

## 8. Defecto encontrado y corregido: el bigote

La prueba de labios dejó a la vista un fallo que venía desde la FASE 4.7. En el
`Worker` de Modular Men la isla que `extract_face_parts` clasifica como boca es
el **bigote** (material `Moustache`). Al abrir la boca, el sistema ocultaba esa
pieza para no mostrar dos bocas: **Rafa y Mateo perdían el bigote** justo cuando
hablaban (`expr_surprise.png` del AnimKit, frame 91 del plano de servicio).

Corrección (`servi/expressions.py`, sin tocar rig, malla ni el master):

- `is_moustache(pieza)` decide por el material de las caras que quedaron en la
  pieza, no por el nombre del objeto.
- Si la pieza es bigote, **no se oculta** al abrir la boca y `SRVE_MouthOpen` se
  coloca debajo de su borde inferior (`below_piece=True`).
- Doris y Bruno no cambian: su pieza es una sonrisa real y sigue ocultándose
  cuando la boca abierta la reemplaza.

Se regeneraron los AnimKit de **electricista** y **gasfitero** (los dos con
bigote) y se repitieron las pruebas de rostro. Antes/después en
`storage/qa/elenco-voces/electricista/rostro/visema_091.png` y
`storage/blender/characters/electricista/renders/animkit/expr_surprise.png`.

## 9. Protocolo de escucha (paso humano)

Escuchar con auriculares, a volumen cómodo, sin música. Se puntúa 1–5 y se
anota el motivo; con dos voces en disputa (Rafa) gana la que sostenga el
personaje en el diálogo, no la que suene mejor aislada.

**Forma rápida: la página de escucha.** Reproduce las 32 muestras de los cuatro
personajes, la escena de diálogo y los dos A/B en un solo archivo, con el texto
de cada línea, la duración, la licencia, el F0 medido y una hoja de decisión que
guarda el borrador en el navegador y lo exporta en Markdown.

```powershell
node scripts\build-listening-page.mjs
start storage\qa\elenco-voces\escucha.html
```

La página lee `config/voces-elenco.json`, `config/locucion-voces-elenco.json` y
`storage/audio/voces/manifest.json`: si cambia el casting o se re-sintetiza, se
vuelve a correr y queda al día. El HTML se escribe en `storage/`, fuera de Git,
y no se publica.

**Lista mínima (15 archivos)**, si se escucha sin la página:

| Personaje | Archivos |
|---|---|
| Rafa | `storage/audio/voces/electricista/conversacion.wav`, `servicio.wav`, `humor.wav` |
| Mateo | `storage/audio/voces/gasfitero/conversacion.wav`, `servicio.wav`, `humor.wav` |
| Doris | `storage/audio/voces/doris/conversacion.wav`, `servicio.wav`, `humor.wav` |
| Bruno | `storage/audio/voces/bruno/conversacion.wav`, `servicio.wav`, `humor.wav` |
| Diálogo | `storage/qa/elenco-voces/dialogo-se-fue-la-luz.wav` |
| A/B | `storage/audio/voces/_casting/electricista-es_MX-ald-medium.wav` y `bruno-es_MX-claude-high.wav` |

**Qué se evalúa**

1. **Acento**: ¿suena natural para un cliente de Junín? Palabras testigo:
   «cerrado», «cocina», «zapato», «grifería», «gasfitero», «breaker». Las voces
   `es_ES` (Mateo, Doris) realizan /θ/ donde el español peruano usa /s/.
2. **Registro y edad**: ¿la voz corresponde al personaje? Rafa (187 Hz de
   mediana, 146–237 Hz) es el punto a resolver.
3. **Inteligibilidad**: «Servi» no lleva regla en el lexicón (se escribe igual
   para las cuatro voces); falta confirmar de oído que salga grave llana y no
   «Serví» ni deletreado.
4. **Actuación**: ¿la sorpresa suena a sorpresa y el humor a humor, sin gritar?
5. **Diálogo**: ¿se distinguen las dos voces sin mirar la imagen?

**Decisión registrada (2026-12-08, PO)** — ninguna voz aprobada:

| Personaje | Voz evaluada | Puntaje | Motivo textual | Decisión |
|---|---|---|---|---|
| Rafa | `es_MX-claude-high` | 2 | «rafa es hombre pero la voz es de una mujer ademas no se escucha natural» | Reemplazar |
| Mateo | `es_ES-davefx-medium` | 2 | «esta bien la voz pero tiene que escucharse más natural» | Ajustar prosodia |
| Doris | `es_ES-sharvard-medium` | 2 | «hacerlo más natural y menos robotico» | Ajustar prosodia |
| Bruno | `es_MX-ald-medium` | 2 | «hacerlo más natural y menos robotico» | Ajustar prosodia |

Nota del PO: «las voces tienen que escucharse de forma natural, amigable, corrida
y sobre todo nada robotico». La decisión quedó también en
`config/voces-elenco.json` → `listening`.

## 9b. Ajuste de naturalidad (segunda iteración)

Piper no tiene control de emoción, pero tres perillas mueven la prosodia y son
la única palanca real dentro del motor: `noise_scale` (variación de la muestra),
`noise_w` (duración de los fonemas) y `sentence_silence` (pausa entre frases).
Un valor bajo en las dos primeras más una pausa larga es exactamente lo que
suena «robótico».

`node scripts/build-voice-cast.mjs --variants` sintetiza la misma frase de
conversación con cuatro perfiles por personaje y deja el resultado en
`storage/qa/elenco-voces/variantes/`:

| Perfil | `length_scale` | `noise_scale` | `noise_w` | `sentence_silence` |
|---|---|---|---|---|
| Base (vigente) | sin cambio | sin cambio | sin cambio | sin cambio |
| Más variación | — | +0,08 | +0,10 | −0,10 s |
| Variación alta | −0,03 | +0,15 | +0,18 | −0,15 s |
| Pausas cortas | — | +0,10 | +0,14 | −0,22 s |

Además se generan **cuatro propuestas de voz** (cambian el modelo, no la
perilla), porque la escucha abrió dos frentes que la prosodia no resuelve:

| Propuesta | Personaje | Voz | Por qué |
|---|---|---|---|
| `rafa-ald` | Rafa | `es_MX-ald-medium` | Único hombre es-MX en disco (148 Hz); `claude` mide 187 Hz y se oyó mujer |
| `doris-claude` | Doris | `es_MX-claude-high` | Única mujer es-MX de calidad `high`; mejora acento y libera la atribución CC BY de `sharvard` |
| `bruno-ald-1` | Bruno | `ald` +1 semitono | Voz derivada para diferenciarlo de Rafa sin descargar otro modelo |
| `bruno-ald-2` | Bruno | `ald` +2 semitonos | Más joven; el build de FFmpeg no preserva formantes, así que puede sonar artificial |

Consecuencia de casting que hay que decidir con la segunda escucha: **el catálogo
oficial solo tiene dos voces masculinas en español de calidad aceptable**
(`davefx` y `ald`) para tres personajes hombres. O se acepta una voz derivada
(desplazamiento de tono), o se busca otra voz con licencia verificada, o Bruno
queda fuera del primer anuncio.

```powershell
# barrido de prosodia + propuestas (no toca las 36 muestras ni el guion)
node scripts\build-voice-cast.mjs --variants
node scripts\build-listening-page.mjs
start storage\qa\elenco-voces\escucha.html
```

Lo que **no** se puede prometer: que una voz `medium` de Piper suene natural al
oído de un hablante peruano. El barrido mueve la aguja; si la segunda escucha
sigue puntuando 2, la decisión deja de ser de parámetros y pasa a ser de motor
(otro TTS local o un servicio con licencia, ambos fuera del alcance de esta
fase sin autorización).

## 10. Límites conocidos

- **Piper no actúa con emoción**: no hay pitch ni énfasis por palabra. La
  diferencia entre «sorpresa» y «alegría» es texto + velocidad + pausa +
  expresión facial, no prosodia emocional real.
- **Voces de lectura**: `sharvard` (700 frases leídas) y `ald` (535 clips)
  tienen rango expresivo limitado; el grito o el susurro no existen.
- **Acento peninsular** en Mateo y Doris: el vocabulario es nuestro, la
  fonética no. La decisión es auditiva, no técnica.
- **Registro de Rafa**: 187 Hz de mediana (146–237 Hz). Si la escucha confirma
  que suena femenina, la voz de Rafa pasa a `ald` y Bruno a `claude`; el sistema
  ya soporta el cambio sin tocar código.
- **Un solo modelo por personaje** en esta fase: sin mezcla de voces ni
  variación de speaker salvo Doris (`1` = F).
- **Mapeo visemático aproximado** (Preston Blair → 3 estados de boca): la fase
  de voces sirve para validar la cadena, no para sincronía fonética fina.
- **Duración**: los tiempos de la escena se calculan sumando audio + pausa; si
  se re-sintetiza con otro `length_scale`, los tiempos cambian y hay que
  regenerar la mezcla (lo hace el mismo comando).

## 11. Estado y pendientes

| Punto | Estado |
|---|---|
| Casting declarado y reproducible | Hecho (`config/voces-elenco.json`) |
| Modelos, config y licencias | Hecho: 4/4 |
| Muestras de las nueve situaciones | Hecho: 36 + 1 escena |
| Visemas y rostro por voz | Hecho: 36 timelines, 4 pruebas |
| Métrica objetiva | Hecho (`voice_metrics.py --manifest`, con selftest) |
| Página de escucha | Hecho (`scripts/build-listening-page.mjs` → `storage/qa/elenco-voces/escucha.html`) |
| Bigote al hablar | Corregido (Rafa y Mateo) |
| Primera escucha | Hecha (2026-12-08, PO): 2/5 en las cuatro, ninguna aprobada |
| Variantes de prosodia y propuestas de voz | Hechas (`--variants` → `storage/qa/elenco-voces/variantes/`) |
| **Segunda escucha (variantes)** | **Pendiente (humano)** |
| Guiones | Pendientes: los aporta Alex en `guiones/*.md`; el agente no los inventa |
| Punto 3, anuncio «Se fue la luz» | No iniciado: espera voces aprobadas y guion |
