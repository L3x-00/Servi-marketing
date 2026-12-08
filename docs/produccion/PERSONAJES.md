# Personajes de Servi — biblioteca de oficios

Seis personajes narrativos que representan **categorías de oficio**, no proveedores reales. No tienen negocio, testimonio, reseñas ni nombre en pantalla: solo la etiqueta del rubro. La regla está en `docs/POLITICA_REALIDAD_IA.md` y en `docs/MARCA_SERVI.md`.

- Código: `remotion/src/p1/Character.tsx`
- Textos de las tarjetas: `remotion/src/p1/copyTalento.ts` (`craft.trades`)
- Uso en el corte: escena 01 (un personaje de portada) y escena 02 (seis tarjetas); dos figuras recortadas en el cierre.

## Dirección de arte

**Objetivo**: figuras 3D estilizadas, de lectura inmediata en un teléfono, con volumen y luz cálida, sin caer en hiperrealismo ni en caricatura infantil.

| Rasgo | Decisión |
|---|---|
| Proporción | Cabeza grande (≈ 1/4,5 del cuerpo), torso corto, extremidades simples. Silueta reconocible a 60 px. |
| Volumen | Gradientes de tres pasos (luz, base, sombra) en piel y ropa; luz de borde cálida en el lado derecho; sombra de contacto elíptica. |
| Materiales | Tela mate, piel suave, metal y madera con brillo bajo. Nada de plástico brillante ni de reflejos especulares fuertes. |
| Paleta | Pieles y ropas dentro de la gama cálida de Servi; el naranja `#FB6103` y el ámbar `#FEA521` se reservan para acentos y para la marca, nunca para la ropa principal. |
| Fondo | Siempre crema `#FAF7F2` o tinta cálida `#0D0B08`. Los personajes nunca flotan sobre blanco puro. |
| Cámara | Frontal, altura de pecho, sin contrapicados. En tarjetas, plano medio con aire arriba. |
| Lo que se evita | Rasgos faciales identificables de personas reales, uniformes oficiales, logos de terceros, herramientas de marcas. |

**Estado actual**: los seis personajes están construidos como SVG por capas dentro de Remotion. Es un sustituto honesto y a costo cero: conserva paleta, vestuario, proporción y firma de cada personaje. Los prompts de la sección final permiten reemplazarlos por renders 3D cuando Alex lo autorice, sin rehacer el guion.

## Fichas

| Clave | Nombre narrativo | Etiqueta en pantalla | Firma (debe sobrevivir a cualquier versión 3D) |
|---|---|---|---|
| `gasfiteria` | Mateo | Gasfitería y electricidad | Gorra azul de trabajo y llave inglesa en la mano derecha |
| `gastronomia` | Rosa | Gastronomía | Chaqueta blanca de cocina, gorro de chef y sartén |
| `carpinteria` | Julio | Carpintería | Mandil de lona ocre y martillo |
| `diseno` | Camila | Diseño y servicios digitales | Lentes de marco fino y tablet con lápiz |
| `mecanica` | Diego | Mecánica y transporte | Overol gris con pañuelo al cuello y neumático |
| `belleza` | Lucía | Belleza y estética | Delantal color arena, coleta alta y secador |

Los nombres son **internos**: sirven para hablar de los personajes en el equipo. No aparecen en pantalla ni se presentan como proveedores de Servi.

### 01 · Gasfitería y electricidad — Mateo

- **Apariencia**: hombre joven, piel trigueña, pelo negro corto, contextura media.
- **Vestuario**: polo de trabajo azul acero, pantalón gris oscuro, zapatos de seguridad, gorra azul con visera.
- **Personalidad**: resuelto, tranquilo, de los que explican antes de cobrar.
- **Expresiones**: media sonrisa; cejas que se levantan cuando escucha.
- **Poses**: idle con llave al costado; `present` para portada.
- **Paleta**: piel `#D9A277 / #C08457 / #9C6339`; polo `#4E7FA6 / #3C6989 / #2A4C66`; pantalón `#2F3A45`.
- **Objeto**: llave inglesa de acero mate.

### 02 · Gastronomía — Rosa

- **Apariencia**: mujer de unos treinta, piel cálida, pelo negro recogido en rodete.
- **Vestuario**: chaqueta blanca de cocina con doble botonadura, gorro de chef bajo, pantalón oscuro.
- **Personalidad**: cálida y enérgica; saluda con la mano.
- **Expresiones**: sonrisa abierta, ojos atentos.
- **Poses**: `wave` en la tarjeta (es la única que levanta la mano).
- **Paleta**: piel `#E8B98E / #D29A6C / #B0784C`; chaqueta `#F7F1E6 / #EFE5D6 / #D6C8B4`; pantalón `#3A3630`.
- **Objeto**: sartén de hierro.

### 03 · Carpintería — Julio

- **Apariencia**: hombre de cuarenta y tantos, piel morena, pelo corto al rape, barba cerrada.
- **Vestuario**: camisa ocre, mandil de lona marrón con bolsillo, pantalón de trabajo.
- **Personalidad**: pausado, artesano, mira la pieza antes de hablar.
- **Expresiones**: sonrisa corta, mirada fija.
- **Paleta**: piel `#CE9569 / #B47A4E / #8C5A33`; camisa `#D9A25E / #C2863F / #9A6528`; mandil `#8A6238`.
- **Objeto**: martillo de carpintero.

### 04 · Diseño y servicios digitales — Camila

- **Apariencia**: mujer joven, piel morena, pelo ondulado suelto, lentes de marco fino.
- **Vestuario**: blusa rosa palo, pantalón negro; sin delantal.
- **Personalidad**: curiosa, precisa, trabaja con la tablet en la mano.
- **Expresiones**: mirada concentrada; sonrisa leve.
- **Paleta**: piel `#B98257 / #9E6A42 / #7A4E2C`; blusa `#E2B4A0 / #D09880 / #A97058`; pantalón `#2B2B33`.
- **Objeto**: tablet con lápiz.

### 05 · Mecánica y transporte — Diego

- **Apariencia**: hombre de treinta y tantos, piel oscura, pelo corto negro, pañuelo naranja al cuello.
- **Vestuario**: overol gris con cierre, franja reflectante discreta.
- **Personalidad**: práctico, directo, siempre con las manos ocupadas.
- **Expresiones**: ceño leve, sonrisa de lado.
- **Paleta**: piel `#A9744A / #8C5C36 / #6B4225`; overol `#7C7466 / #625B4F / #494337`; pañuelo `#C4592E`.
- **Objeto**: neumático apoyado.

### 06 · Belleza y estética — Lucía

- **Apariencia**: mujer joven, piel clara cálida, pelo castaño en coleta alta, arete pequeño ámbar.
- **Vestuario**: delantal largo color arena sobre polo rosa, pantalón oscuro.
- **Personalidad**: cercana, detallista, ordenada.
- **Expresiones**: sonrisa amable, mirada directa.
- **Paleta**: piel `#E3AE85 / #CC9166 / #A97146`; delantal `#F2E2CE`; polo `#EFC2B4 / #DCA396 / #B87C6F`.
- **Objeto**: secador de mano.

## Elenco cartoon 3D de FASE 4.8 (referencia cruzada)

Desde la FASE 4.8 la producción audiovisual narrativa usa un elenco cartoon 3D
construido en Blender sobre packs CC0 de Quaternius. **No reemplaza** a los seis
personajes SVG de P1/P1-E: son dos líneas paralelas con el mismo criterio
narrativo.

| P1 / P1-E | FASE 4.8 | id del builder | Diferencia |
|---|---|---|---|
| `gasfiteria` — Mateo (gasfitería **y electricidad**) | Mateo, solo gasfitería | `gasfitero` | El mismo nombre cubre en P1 dos oficios; en 4.8 el electricista es Rafa |
| — | Rafa, electricista | `electricista` | Personaje master del sistema 3D |
| — | Doris, clienta civil | `doris` | No tiene equivalente en P1 |
| — | Bruno, cliente civil | `bruno` | No tiene equivalente en P1 |
| `gastronomia`, `carpinteria`, `diseno`, `mecanica`, `belleza` | — | — | Siguen solo en SVG; sus fichas 3D requieren vestuario y firma propios |

Reglas de convivencia entre líneas:

1. **Paleta y firma mandan en las dos.** Un cambio de vestuario se documenta acá
   y en `ELENCO_NARRATIVO.md` antes de tocar código.
2. **Mismos nombres internos**: Mateo es Mateo en ambas líneas; Rafa, Doris y
   Bruno existen solo en 4.8.
3. **La gorra de Mateo** es su firma en P1 (SVG). En 4.8 el casco azul es un
   sustituto declarado hasta modelar la prenda.
4. **Ningún personaje se presenta como proveedor real** en ninguna de las dos
   líneas.

Detalle completo del elenco 3D, personalidades, voces propuestas y límites:
`docs/produccion/ELENCO_NARRATIVO.md`.

## Reglas de continuidad

1. **Una sola paleta de pieles y ropas por personaje.** Si se cambia el vestuario, se actualiza la ficha y el token en `Character.tsx`.
2. **La firma no se toca**: gorra + llave, gorro + sartén, mandil + martillo, lentes + tablet, pañuelo + neumático, coleta + delantal + secador.
3. **Todos miran a cámara** en los planos de presentación; ninguno mira a otro personaje.
4. **Ninguno tiene nombre, logo, teléfono ni local** en el cuadro.
5. **El naranja de marca no se usa como color de ropa**: solo aparece en acentos (arete, pañuelo) y en la gráfica de campaña.
6. **Escala relativa**: los seis comparten altura de cabeza y ancho de hombros; no hay personajes “más grandes” que otros.
7. **Fondo**: crema o tinta cálida. Nunca una foto de un local real.

## Rig y animación de P1-D (versión SVG)

| Recurso | Cómo funciona |
|---|---|
| Respiración | Escala vertical del torso 1 ± 0,008 a 1,5 Hz. |
| Balanceo | Traslación vertical ± 3,4 px a 1,9 Hz, con fase distinta por `seed`. |
| Cabeza | Rotación ± 1,2° a 1,25 Hz. |
| Parpadeo | Ciclo de 104 frames con 3 frames de cierre; desfasado por `seed`. |
| Boca | Si `talk`, elipse que abre con `sin(t · 8,4)`; se usa solo cuando hay locución. |
| Brazos | Rotación por pose (`idle`, `wave`, `present`, `point`) con sway. |
| Objeto | Cuelga de la mano derecha; rota parcialmente para no salir de cuadro. |

Poses disponibles: `idle`, `wave`, `present`, `point`. En el corte final se usan `idle`, `wave` (solo Rosa) y `present` (reservada).

## Rig articulado de P1-E

P1-E conserva **el mismo diseño** de los seis personajes (vestuario, paleta, proporciones) y cambia el esqueleto: articulaciones con pivote propio y poses con anticipación y seguimiento, en lugar de escalado y rebote.

- Código: `remotion/src/p1e/rig.tsx`; no reemplaza `remotion/src/p1/Character.tsx`.
- Poses: 10 (`rest`, `present`, `pointRight`, `pointLeft`, `pointUpRight`, `handToChest`, `wave`, `offerHand`, `cheer`, `receive`).
- Convención de ángulos, alcance de brazos, límites de encuadre y errores ya cometidos: `docs/produccion/RIG_2D.md`.
- Regla de continuidad: si se agrega un oficio nuevo, primero se documenta acá y después se implementa en ambos rigs con la misma paleta.

## Prompts para una fase 3D autorizada

No se ejecutaron. Quedan listos para cuando Alex autorice el gasto, con el mismo criterio que `docs/produccion/PLAN_GENERACION.md`.

Base común (inglés, para modelos de imagen/video):

```text
stylized 3D character, soft matte clay-plastic render, Pixar-like proportions,
large head, warm key light from upper left, warm rim light on the right,
cream background #FAF7F2, no text, no logo, no brand marks, waist-up,
35mm equivalent, centered, calm expression, vertical composition
```

Negativos:

```text
photorealistic, hyperrealistic skin pores, uncanny, extra fingers,
brand logos, uniforms with official insignia, text, watermark,
harsh specular highlights, cold blue lighting, busy background, real storefront
```

Variantes por personaje:

| Clave | Prompt |
|---|---|
| `gasfiteria` | …male plumber in a steel-blue work polo and navy cap, holding an adjustable wrench at his side, short black hair, tan skin, confident half-smile |
| `gastronomia` | …female cook in a white double-breasted chef jacket and low chef hat, holding a cast-iron pan, dark hair in a bun, warm open smile |
| `carpinteria` | …male carpenter in an ochre shirt and brown canvas apron, hammer in hand, buzz cut, short beard, calm gaze |
| `diseno` | …female designer in a dusty pink blouse and thin-frame glasses, holding a tablet with a stylus, wavy brown hair, focused look |
| `mecanica` | …male mechanic in a grey coverall with an orange neckerchief, a tire resting beside him, short black hair, friendly side-smile |
| `belleza` | …female stylist in a sand-colored long apron over a pink top, high ponytail, holding a hairdryer, warm smile, small amber earring |

## Evaluación de Ofi

Ofi es la mascota oficial de Servi. **Hoy no se puede usar como personaje independiente**: solo aparece dentro de las capturas del panel y de estadísticas (esquina inferior derecha), como parte de la interfaz.

| Punto | Estado |
|---|---|
| ¿Existe un asset oficial aislado de Ofi (PNG/SVG con transparencia)? | No en `storage/assets/brand/` |
| ¿Se puede recortar de las capturas? | Técnicamente sí, pero quedaría a 150 px con fondo de interfaz: no sirve para pantalla completa |
| ¿Se puede redibujar? | No: implicaría recrear un elemento de marca |
| Decisión | Ofi no participa en este corte. Si Alex entrega el asset oficial (SVG o PNG ≥ 2000 px), se puede sumar como “guía” en la escena 02 o en el cierre |

Cuando exista el asset, el uso previsto es: Ofi pequeño (≈ 120 px) junto a la etiqueta “Seis oficios · un mismo lugar”, sin hablar ni gesticular, para no competir con los personajes.
