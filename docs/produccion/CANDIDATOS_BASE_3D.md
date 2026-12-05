# Candidatos de personaje base 3D

Fecha: 2026-12-03. Presupuesto ejecutado: **$0.00**.
Ocho recursos descargados, inspeccionados y renderizados con el mismo estudio
(`blender/scripts/preview_asset.py`): mismo ciclorama, mismas tres luces, misma
cámara de 50 mm, EEVEE, AgX.

Fichas y licencias: `library/items/*.json`.
Validación: `python blender/scripts/library_index.py --verify --write` → 8 recursos, 0 errores.

## 1. Criterio de descarte

Un candidato se descarta si falla cualquiera de estas cuatro puertas:

1. **Licencia**: sin texto escrito que permita publicidad, modificación y uso
   comercial. Sin licencia verificada no hay descarga.
2. **Anatomía**: sin manos de cinco dedos con falanges, sin pies, sin cuello, o
   con articulaciones esféricas visibles.
3. **Rostro**: sin párpados, boca y cejas que se puedan deformar. Un rostro
   tallado en la malla y sin topología de expresión no se puede animar.
4. **Neutralidad**: si la cara es una caricatura concreta (mentón enorme, cuello
   de jirafa), no se puede convertir en un gasfitero de 45 años sin volver a
   esculpirla, y entonces la base no aporta nada.

## 2. Matriz

| # | Candidato | Licencia | Tris | Rig | Texturas | Expresiones | Alto | Estado |
|---|---|---|---|---|---|---|---|---|
| 1 | **Human Base Meshes** (cuerpo M estilizado) | **CC0** | 28 200 | no | 0 | 0 | 1,798 m | `preview` |
| 2 | MPFB2 `base.obj` (hm08) | **CC0** | 26 756 | externo | 0 | morphs | 1,666 m | `preview` |
| 3 | Phil | CC BY 4.0 | 69 326 | CloudRig 1 383 h | 8 | 24 SK | 1,599 m | `preview` |
| 4 | Victoria | CC BY 4.0 | 59 840 | CloudRig 1 618 h | 9 | 12 SK | 1,639 m | `preview` |
| 5 | Ellie | CC BY 4.0 | 132 186 | CloudRig 1 887 h | 11 | 66 SK | — | `preview` |
| 6 | Jay | CC BY 4.0 | 94 538 | CloudRig 1 605 h | 5 | 25 SK | 1,257 m | `rejected` |
| 7 | Rex | CC BY 4.0 | 101 396 | CloudRig 1 556 h | 6 | 34 SK | 1,713 m | `rejected` |
| 8 | Einar | CC BY 4.0 | 479 015 | roto sin addon | 50 TIF | acciones | — | `reference` |

`SK` = shape keys.

Renders comparables en `storage/library/previews/`:

- `_compare/cuerpos.png` — cuerpos completos, misma cámara
- `_compare/rostros.png` — primer plano de rostro
- `bls-hb-male-stylized/` — front, three_quarter, side, face, hands
- `bls-hb-female-stylized/`, `bls-hb-head-stylized/`, `bls-hb-hand-stylized/`, `bls-hb-male-realistic/`
- `cc0-mpfb2/`, `bls-phil/`, `bls-victoria/`, `bls-ellie/`
- `_incoming/quat_universal.jpg` (Quaternius, sin descargar)

## 3. Diagnóstico

### 3.1 Human Base Meshes — la base que faltaba

Bundle oficial de Blender Studio, **48,3 MB, CC0**, versión 1.4.1 (2025-01-20).

Contiene, como piezas independientes:

| Pieza | Tris |
|---|---|
| Cuerpo masculino estilizado + ojos | 28 200 |
| Cuerpo femenino estilizado + ojos | 28 200 |
| Cuerpo masculino realista + ojos | 23 336 |
| Cabeza estilizada + ojos | 11 432 |
| Cabeza realista de esculpido | 10 386 |
| Mano estilizada | 1 738 |
| Mano realista | 1 658 |
| Pie estilizado / realista | 1 568 / 2 990 |
| Mandíbula estilizada / realista | 12 616 / 10 472 |
| Ojo estilizado / realista | 1 600 / 1 888 |
| Cráneo realista | 23 268 |

Lo que sí tiene:

- Topología de producción: bucles concéntricos alrededor del párpado, del
  labio, de la fosa nasal y del pabellón de la oreja. Es la diferencia entre
  «una cabeza con forma de cabeza» y «una cabeza que se puede animar».
- Manos con cinco dedos y falanges separadas, pies con dedos.
- Silueta estilizada redondeada (cuerpo M 1,80 m; F 1,62 m) que rinde mejor en
  publicidad que la anatomía realista.
- Variante realista con musculatura marcada, para esculpir encima con Multires.

Lo que **no** tiene, y hay que hacer:

- Rig. Cero armaduras en el archivo.
- Texturas y materiales: cero.
- Shape keys y expresiones: cero.
- Ropa, pelo, calzado.
- Cara terminada: la cabeza estilizada está en blanco, con cuencas, nariz y
  boca neutras.

Trabajo de adaptación: **alto**, pero es trabajo propio y reutilizable durante
años. Es la única opción que produce un personaje original con licencia CC0.

Rendimiento medido: cinco vistas a 700 × 933 y 16 muestras en **18,5 s** de
proceso completo, es decir ~3 s por vista incluyendo arranque de Blender.

### 3.2 MPFB2 — anatomía CC0, rostro sin tallar

26 756 tris, 1,666 m, dedos y pies correctos, proporciones realistas de adulto.
Trae `rig.mixamo.json` y `weights.mixamo.json` (2,3 MB de pesos), de modo que se
puede montar un esqueleto Mixamo y heredar el skinning sin pintar pesos desde
cero. Trae además cientos de targets de morph.

El rostro es una superficie neutra con cuencas: sin párpados modelados ni
bucles de boca. No hay forma de cerrar los ojos ni de abrir la boca sin
esculpir. La silueta es realista, no estilizada, y los hombros quedan rígidos.

Es un buen **donante de esqueleto y de pesos**, no un personaje.

### 3.3 Phil, Victoria, Ellie — completos pero caricaturescos

Son los tres únicos assets del lote con todo: malla, ropa, texturas, rig de
1 400–1 900 huesos, rig facial por lattices y drivers, y decenas de shape keys.

El problema es que son personajes de *Sprite Fright*, no tipos humanos:

- **Phil**: turista británico, nariz y mentón desproporcionados.
- **Victoria**: adolescente, ojos de un tercio de la cara.
- **Ellie**: niña, 66 shape keys, 52 materiales.

Convertir cualquiera en un gasfitero peruano de 45 años exige re-esculpir la
cara entera, y en ese punto la base deja de aportar. Además el rig de CloudRig
está generado *para esa malla*: no se trasplanta a otra sin reconstruirlo, así
que tampoco sirven como donantes de rig.

Sí aportan dos cosas concretas:

- **Referencia de expresión**: `bls-ellie` es el mejor catálogo de cómo se lee
  una cara a tamaño de reel vertical.
- **Referencia de vestuario**: cómo resuelven costuras, cuellos y telas.

### 3.4 Jay y Rex — descartados

- **Jay**: cuello de 40 cm, gafas de persiana, gorra de cubo. Es un gag.
- **Rex**: cráneo alargado y mentón enorme. Caricatura extrema.

Ambos son válidos legalmente; se descartan por lectura de persona común.

### 3.5 Einar — no es una base, es un almacén de atrezo

Le falta el brazo izquierdo: lo sustituye una prótesis robótica de 36 608 tris.
Con 479 015 tris, 95 materiales y 50 texturas TIF de hasta 70 MB, tampoco se
pudo previsualizar: sin el addon CloudRig, los modificadores de desplazamiento
facial con más de 1 500 drivers se quedan evaluando y consumen 6,5 GB de RAM sin
llegar a renderizar.

Se conserva por su atrezo (llave de tubo, cinturón, botas, motor de hombro) y
por su set de acciones `Face_*`, que documenta un vocabulario de expresiones
para CloudRig.

### 3.6 Quaternius — pendiente manual

CC0 confirmado, pero la descarga pasa por itch.io («name your own price») y el
POST automatizado exige método de pago. Las miniaturas muestran un estilo
low-poly de bloques: **no cumple el criterio de calidad**, así que no se insiste.

## 4. Recomendación

### Opción A — Human Base Meshes CC0 (recomendada)

Base: `GEO-body_male_stylized` (25 000 tris) + `GEO-head_stylized` (8 232) +
`Jaw - Stylized` + `Eye - Stylized`.

Por qué:

1. **Licencia CC0**: sin crédito obligatorio, sin caducidad, sin restricción de
   publicidad. Un personaje de campaña no debería depender de un CC-BY ajeno.
2. **Topología correcta**: es la única base del lote con bucles de párpado y
   boca, es decir, la única que admite expresiones sin re-topología.
3. **Presupuesto gráfico**: 28 200 tris y cero texturas de partida dejan margen
   de sobra para ropa, pelo y atrezo dentro del objetivo de < 120 000 tris y
   < 2,5 GB de VRAM en la GTX 1650.
4. **Neutralidad**: hombre adulto sin rasgos de caricatura. Se puede esculpir a
   Mateo sin pelearse con la forma de partida.

Coste de trabajo, por etapas:

| Etapa | Trabajo |
|---|---|
| 1. Proporción y silueta | ajustar a 1,70 m, edad 45, complexión de oficio |
| 2. Rostro | esculpir rasgos, cerrar párpados, modelar boca y dientes |
| 3. Textura | piel, barba de tres días, sudor, manos con callos |
| 4. Rig | metarig propio + skin; usar MPFB2/Mixamo como referencia de pesos |
| 5. Expresiones | 16–24 shape keys (parpadeo, sonrisa, cansancio, duda) |
| 6. Ropa | polo, pantalón de trabajo, botas, cinturón; simulación a malla |
| 7. Atrezo | llave inglesa y balón de gas (Poly Haven CC0) |

### Opción B — MPFB2 como esqueleto y Human Base Meshes como malla

Usar la malla estilizada de Blender Studio y montar encima el esqueleto Mixamo
cuyos pesos ya vienen resueltos en `weights.mixamo.json`, corrigiendo a mano las
zonas donde la topología no coincide.

Ventaja: ahorra el pintado de pesos. Riesgo: los pesos de una malla no
transferidos uno a uno producen deformaciones sucias en hombro y cadera, y la
corrección manual puede costar más que pintar desde cero.

**Recomiendo A**, y dejar B como plan de contingencia si el skinning se atasca.

### Lo que no recomiendo

- Empezar desde Phil o Victoria: la cara hay que rehacerla igual y se arrastra
  un CC-BY ajeno y 1 600 huesos de CloudRig que no se necesitan.
- Quaternius o cualquier low-poly de bloques: es exactamente la estética que el
  proyecto quiere abandonar.

## 5. Decisión pendiente

Nada se adapta hasta que se apruebe la base. En concreto, falta autorización
para:

1. Elegir **Opción A** (o A con el esqueleto de B).
2. Empezar la etapa 1–2 sobre el cuerpo estilizado para producir un primer
   retrato de Mateo con la cámara de primer plano del estudio.
3. Fijar la edad y la complexión definitivas del personaje.

Hasta entonces el personaje procedural `v22` sigue siendo la referencia técnica
y no se toca.
