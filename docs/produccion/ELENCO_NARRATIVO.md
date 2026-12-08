# Elenco narrativo Servi — FASE 4.8

Biblia única del elenco cartoon 3D que protagoniza la producción audiovisual
narrativa. Cuatro personajes internos, un mismo sistema técnico: base CC0 de
Quaternius, rig de 62 huesos, AnimKit `SRV_*` y siete expresiones faciales.
Todo se construye en local con Blender 5.2, costo **$0.00**, sin APIs pagadas.

> **Regla de realidad**: son personajes de ficción. Los nombres son internos
> (para hablar entre nosotros), no aparecen en pantalla y **nunca** se presentan
> como proveedores reales, testimonios ni reseñas. Ver
> `docs/POLITICA_REALIDAD_IA.md` y `docs/MARCA_SERVI.md`.

## 1. Quiénes son

| id | Nombre interno | Rol narrativo | Base (CC0) | Pack | Altura | Tris evaluados |
|---|---|---|---|---|---|---|
| `electricista` | Rafa | Oficio de referencia, guía experto | `Worker` | `modular-men` | 1,861 m | 84 336 |
| `gasfitero` | Mateo | Segundo oficio, calma y método | `Worker` | `modular-men` | 1,877 m | 52 312 |
| `doris` | Doris | Clienta civil: pregunta, duda, agradece | `Casual` | `modular-women` | 1,871 m | 45 940 |
| `bruno` | Bruno | Cliente civil: improvisa, se entusiasma | `Casual_2` | `modular-men` | 1,877 m | 49 308 |

Tris de la variante cartoon sin AnimKit, contados con modificadores
(`library/items/servi-cartoon-*.json`). El AnimKit agrega párpados, boca
abierta y clips: Rafa 84 976 · Mateo 55 704 · Doris 47 704 · Bruno 50 816.

Fichas técnicas: `blender/scripts/servi/cast.py` (una entrada por personaje).
Variantes: `storage/library/quaternius/<pack>/variants/` (fuera de Git).

## 2. Identidad visual

Todos comparten la misma dirección de arte de `P2C_CARTOON_REFINADO.md`:
superficie suave y redondeada, materiales mate, cabeza levemente mayor, manos
con puntas redondeadas y rostro de lectura 2D. Lo que los distingue es la
**silueta y la paleta**, no un cambio de modelo.

### Rafa — Electricista

- **Silueta**: chaleco de seguridad con franjas claras + casco con visera.
- **Paleta**: chaleco naranja y casco crema con los valores lineales aprobados
  en P2 (`0,86·0,24·0,012` y `0,80·0,73·0,62`), pantalón azul noche y botas
  oscuras. Es la única excepción a «el naranja no viste»: es ropa de trabajo
  aprobada en P2.
- **Rostro**: ojos, cejas y bigote extraídos del pack (`SRVC_*`). Su «boca» es
  el bigote; la sonrisa del kit no se usa.
- **No se toca**: diseño, rig, materiales ni clips (personaje master del
  sistema). Cualquier cambio exige necesidad técnica demostrada.

### Mateo — Gasfitero

- **Silueta**: igual familia Worker; se distingue por color y por el casco
  azul acero (sustituto declarado de su gorra).
- **Paleta**: chaleco azul acero `#4E7FA6`, casco azul `#3C6989`, pantalón
  gris azulado `#2F3A45`, botas `#1F242B`.
- **Rostro**: rasgos originales del pack, incluido el bigote.
- **Pendiente de firma**: gorra de trabajo y llave inglesa propias (ver
  `PERSONAJES.md` ficha 01 y `MATEO_BASE_3D.md`; esa otra línea es realista
  estilizada y **no** se usa en esta fase).

### Doris — Clienta

- **Silueta**: mujer civil, pelo a la altura del mentón, remera clara y
  pantalón ajustado; zapatos bajos. Sin uniforme: no representa un oficio.
- **Paleta**: prenda ciruela `#8C4A5C`, remera crema `#EFE4D4`, calzado
  grafito `#3C4148`, pelo castaño oscuro `#3A2A22`.
- **Rostro**: ojos y cejas salen del pack (materiales `Brown` y `Hair_Brown`);
  el pack **no modela boca**, así que se añade `SRVC_Smile` sobre la superficie
  del rostro con el material de expresiones.
- **Detalle técnico**: el peinado viene como conchas dentro de la malla de la
  cabeza; se separa a `Casual_Head_Hair` para poder suavizar el cráneo sin
  hundir los mechones en la cara (`servi.cartoon.split_hair`).

### Bruno — Cliente

- **Silueta**: hombre civil, pelo corto con flequillo en picos, polo de manga
  corta, pantalón recto y zapatillas con suela clara.
- **Paleta**: polo verde oliva `#5F7F5C`, pantalón gris azulado `#39444F`,
  zapatillas `#2A2622` con suela `#E8E2D6`, pelo `#33261E`.
- **Rostro**: ojos y cejas del pack (`Eye`, `Eyebrows`); boca procedural como
  Doris (`SRVC_Smile`).
- **Base**: `Casual_2` trae el pantalón oculto en el `.blend` original; el
  builder lo vuelve visible (`@@SHOW@@`) porque el derivado es un personaje
  completo.

## 3. Personalidad y voz

La voz está implementada y medida; **falta la aprobación auditiva** (la firma
una persona, no un agente). Detalle completo, licencias, mediciones y protocolo
de escucha: `docs/produccion/VOCES_ELENCO.md`.

| Personaje | Personalidad | Voz | Licencia | F0 mediana | Estado |
|---|---|---|---|---|---|
| Rafa | Profesional, seguro, cercano, resolutivo. Explica simple y transmite confianza. | `es_MX-claude-high` → propuesta `ald` | Apache-2.0 | 187 Hz | **Rechazada en escucha** (se oyó voz de mujer): reemplazo propuesto |
| Mateo | Experimentado, paciente, metódico. Habla pausado, humor discreto. | `es_ES-davefx-medium` | CC0 1.0 | 118 Hz | En ajuste de prosodia (escucha: 2/5) |
| Doris | Expresiva, práctica, espontánea. Encarna la duda cotidiana del cliente. | `es_ES-sharvard-medium` (speaker 1) → propuesta `claude` | CC BY 3.0 · atribución | 207 Hz | En ajuste de prosodia (escucha: 2/5) |
| Bruno | Curioso, entusiasta, algo improvisador, divertido sin ser torpe. | `es_MX-ald-medium` | Unlicense (dominio público) | 148 Hz | En ajuste de prosodia (escucha: 2/5) |

Criterio de acento: el público es peruano y se prioriza español latino neutro.
Las voces peninsulares (`davefx`, `sharvard`) se evalúan antes de aprobarse; si
el acento resta credibilidad, se cambia la voz, no el guion. La única alternativa
femenina latina del catálogo oficial es `es_AR-daniela-high` (acento argentino,
dataset CC BY-SA 4.0): documentada, no adoptada.

### Ritmo por personaje (parámetros vigentes)

`config/voces-elenco.json`. `length_scale` = velocidad (mayor = más lento),
`noise_scale`/`noise_w` = variación y cadencia, `sentence_silence` = pausa entre
frases. Los valores de ruido respetan el ajuste recomendado por cada modelo.

| Personaje | `length_scale` | `noise_scale` | `noise_w` | `sentence_silence` | Intención |
|---|---|---|---|---|---|
| Rafa | 0,98 | 0,667 | 0,80 | 0,30 s | Ágil, seguro, sin apuro |
| Mateo | 1,10 | 0,500 | 0,333 | 0,55 s | Pausado, deja respirar la frase |
| Doris | 1,00 | 0,667 | 0,80 | 0,35 s | Vivo, con energía cotidiana |
| Bruno | 0,95 | 0,500 | 0,333 | 0,30 s | Rápido, entusiasta, algo atropellado |

Piper no tiene control de emoción: la actuación sale del texto, la velocidad, la
pausa y la expresión facial del AnimKit. El guion de prueba de las nueve
situaciones vive en `config/locucion-voces-elenco.json`.

### Cómo habla cada uno

- **Rafa**: frases cortas, segunda persona, cero tecnicismos sin traducir.
  «Mirá, esto se resuelve en una visita». No promete plazos ni precios.
- **Mateo**: explica el porqué antes del cómo; remata con un humor seco.
  «Si sigue goteando, no era la junta».
- **Doris**: pregunta lo que el cliente real pregunta en voz alta, sin
  tecnicismo: «¿y eso cuánto tarda?», «¿me lo podés dejar andando hoy?».
- **Bruno**: se entusiasma con la solución, exagera un poco para el gag.
  «¡Yo ya me veo con la ducha nueva!».

## 4. Roles narrativos y humor

| Personaje | Función dramática | Recurso de humor | Lo que nunca hace |
|---|---|---|---|
| Rafa | Resuelve el conflicto, da la información y el cierre de marca | Su calma frente al caos ajeno | No se burla del cliente |
| Mateo | Segunda mirada experta; contrasta con Rafa | Remate seco, una sola línea | No grita ni pierde la paciencia |
| Doris | Pone el problema en escena; voz del cliente | La duda exagerada, el detalle doméstico | No es torpe ni histérica |
| Bruno | Acelera la trama, propone el plan absurdo | El entusiasmo desmedido y la improvisación | No es el «tonto» del gag |

Regla de oro del gag: **el chiste es de la situación, nunca del personaje**. El
oficio se respeta; el error es del momento, no de la profesión.

## 5. Reglas de continuidad

1. **Un personaje = una ficha.** Nada de variantes improvisadas por campaña:
   si hace falta otro vestuario, se agrega la ficha en `servi/cast.py` y se
   documenta acá antes de construir.
2. **El master no se sobrescribe.** `Servi-Electricista-Cartoon.blend` y su
   AnimKit son intocables; todo trabajo nuevo deriva en otra variante.
3. **Paleta cerrada.** Los hex de la sección 2 son la referencia; el naranja
   `#FB6103` y el ámbar `#FEA521` siguen reservados a marca y acentos.
4. **Nombres internos.** En pantalla no aparece ningún nombre propio de
   personaje ni de proveedor.
5. **Escala coherente.** Rafa 1,86 m · Doris 1,87 m · Mateo y Bruno 1,88 m; no
   hay personajes «más grandes» por jerarquía.
6. **Mismo frente.** Todos miran a −Y en sus variantes; las cámaras de las
   campañas respetan esa orientación.
7. **La firma sobrevive.** Casco y chaleco (Rafa), azul acero (Mateo), prenda
   ciruela sin uniforme (Doris), polo oliva y flequillo (Bruno).
8. **Sin rasgos de personas reales**, sin logos de terceros, sin herramientas
   de marca.
9. **Estado `manual` = no produce campaña.** Mateo, Doris y Bruno siguen en
   `build: manual` hasta la revisión artística; solo Rafa es `default`.

## 6. Cómo se construye

```powershell
$bl = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"

# 1. Variante cartoon + stills de control (540x960, 48 muestras)
& $bl -b -P blender\scripts\build_cartoon_cast.py -- --character doris --qa
& $bl -b -P blender\scripts\build_cartoon_cast.py -- --character bruno --qa
& $bl -b -P blender\scripts\build_cartoon_cast.py -- --character gasfitero --qa

# 2. AnimKit sobre la variante (expresiones + 12 clips SRV_*)
& $bl -b -P blender\scripts\build_animation_kit.py -- --character doris --qa

# 3. Biblioteca y catálogo al día
python blender\scripts\library_index.py --verify --write
```

El builder resuelve la base por `pack` (`modular-men`, `modular-women`) con la
ruta `Individual Characters/Blends` y, como respaldo, `Humanoid Rigs/...`. La
salida va siempre a `storage/library/quaternius/<pack>/variants/`. `--all` solo
construye los personajes con `build: "default"` (hoy, Rafa).

Stills de control en `storage/blender/characters/<id>/renders/` (variante) y
`.../renders/animkit/` (expresiones y picos de clips).

## 7. Procedencia y licencias

| Pieza | Origen | Licencia | Uso comercial |
|---|---|---|---|
| `cc0-quaternius-modular-men` | Quaternius · Modular Men | CC0 1.0 | Sí, sin atribución |
| `cc0-quaternius-modular-women` | Quaternius · Ultimate Modular Women | CC0 1.0 | Sí, sin atribución |
| `servi-cartoon-*` / `servi-anim-kit-*` | Derivados locales | CC0 1.0 (heredada) | Sí |

- Manifiestos: `library/items/cc0-quaternius-*.json`, `library/items/servi-*.json`.
- El `License.txt` del ZIP femenino repite el encabezado «Ultimate Modular
  Males» (error de copia del autor); la página del pack y el resto del archivo
  confirman que el pack descargado es el femenino y su licencia es CC0.
- El pack femenino incluye una carpeta `Humanoid Rigs` de **51 huesos** (usa
  `Hand` en vez de `Wrist`) que **no** es compatible con el AnimKit: se usa
  siempre `Individual Characters`, rig de 62 huesos.
- Se conserva el crédito a Quaternius por cortesía, no por obligación.

## 8. Límites técnicos conocidos

- **Rostro sin shape keys.** Las expresiones son siete presets (`blink`,
  `focus`, `happy`, `oops`, `proud`, `rest`, `surprise`) que mueven piezas
  `SRVC_*` / `SRVE_*`; no hay malla facial con morph targets.
- **Ojos del elenco**: se conservan los del pack (puntos pequeños), como en el
  Rafa aprobado; no se rediseña el rostro.
- **Doris y Bruno no traen boca** en su base: la sonrisa es una línea
  procedural (`add_smile`) y la boca abierta una elipse acotada al 26 % del
  ancho de la sonrisa. En primeros planos extremos se nota el trazo; en plano
  medio y en 1080 × 1920 funciona.
- **Rafa y Mateo hablan con bigote**: su pieza «boca» del pack es el bigote
  (`Moustache`). Al abrir la boca no se oculta: la abertura se dibuja debajo
  (`servi.expressions.is_moustache`). Antes de la corrección el bigote
  desaparecía al hablar.
- **Cuello largo**: es la proporción del pack (también en Rafa, donde el
  cuello queda tapado por el cuello de la camisa). No se corrige por
  escalado para no romper los pesos.
- **Mateo sin gorra**: el casco azul es sustituto declarado; la firma completa
  requiere modelar la prenda.
- **Cabeza de Doris/Bruno**: el pelo se separa a su propia malla para que el
  suavizado no lo hunda en la cara; si se cambia de base, revisar que siga
  siendo un conjunto de islas independientes (`@@HAIR@@`).

## 9. Estado y pendientes

| Punto | Estado |
|---|---|
| Fichas de los cuatro personajes | Hecho (`servi/cast.py`) |
| Builder multi-pack | Hecho (`pack` por ficha, salida por pack) |
| Variantes cartoon construidas | Hecho: 4 de 4 |
| AnimKit construido | Hecho: 4 de 4 |
| Stills de control | Hecho: variante + expresiones por personaje |
| Revisión artística de Mateo, Doris y Bruno | **Pendiente** (siguen en `manual`) |
| Casting vocal, muestras y cadena de labios | Construido y medido (`VOCES_ELENCO.md`) |
| Primera escucha del casting | Hecha (2026-12-08, PO): 2/5, ninguna voz aprobada |
| Segunda escucha (variantes de prosodia y propuestas) | **Pendiente (humano)** |
| Guiones | Los aporta Alex en `guiones/*.md` |
