# Mateo — base 3D reutilizable (r01)

Activo de personaje para las piezas de Servi. **No es una campaña ni una escena publicitaria**: es la base que se reutiliza en todas las piezas con el gasfitero, y sobre la que se montan después rig, vestuario y expresiones.

- Cadena: `blender/scripts/mateo/` (ver `README.md` de esa carpeta)
- Escena editable: `storage/blender/mateo/mateo_r05_hair.blend`
- Renders: `storage/blender/mateo/renders_r01/`
- Costo: **$0.00** (sin servicios generativos, sin compras, sin MiniMax ni Flovia)
- Fecha: 2026-12-03
- Estado: **APROBADO** (aprobación artística de Alex, 2026-12-03). Esta versión es la base reutilizable del personaje y no se vuelve a esculpir.

---

## 1. Decisión de base (declarada)

La primera cadena (`mateo_04_hair.blend`, "v22") se armó uniendo dos piezas del set estilizado de Blender Studio: un cuerpo estilizado y una cabeza suelta, más un puente de cuello. Esa cadena se descarta como base, por tres defectos medidos sobre los renders de arcilla (`storage/blender/mateo/probe/`):

| Defecto | Medición | Consecuencia |
|---|---|---|
| Ojos de la cabeza suelta | 77 mm de diámetro | 3× un ojo adulto; obliga a look caricaturesco y rompe cualquier plano cercano |
| Párpados y orejas | Facetados, sin grosor | Se leen como geometría de baja resolución al acercarse |
| Unión cabeza-cuello | Costura de malla + cambio de estilo | Dos escalas y dos lenguajes distintos en un mismo personaje |

La base que se usa en su lugar es `GEO-body_male_realistic`, **del mismo bundle CC0 `Human Base Meshes v1.4.1`** (Blender Studio), ya descargado y verificado. Es una malla continua con cabeza, manos y pies integrados: elimina la costura, el desajuste de estilo y el problema de los ojos.

- Origen: `storage/library/characters/bls-humanbase/` (intacto, no se modifica)
- Licencia: CC0 1.0
- Derivado: copia de trabajo a escala 1,700 m, multires aplicado a nivel 1

Esta decisión cambia la base anatómica del personaje, no su brief: sigue siendo Mateo, gasfitero de Junín, 45 años, contextura robusta.

---

## 2. Ficha técnica

| Dato | Valor |
|---|---|
| Altura total | 1,7000 m (suelas en Z = 0) |
| Vértices | 42 342 |
| Caras | 42 340 — **100 % quads**, 0 triángulos, 0 n-gons |
| Triángulos (render) | 84 680 |
| Aristas no manifold | 0 |
| Vértices sueltos | 0 |
| Modificadores | ninguno (todo aplicado: la escena es portable) |
| Materiales del cuerpo | 1 (`MAT-Mateo_skin`) |
| Ojos | 2 esferas de 23,8 mm, material `MAT-Mateo_eye` |
| Pelo | 76 000 mechones (cabello) + 88 000 (barba) + 2 880 (cejas) + 80 (pestañas), como curvas |
| UV | 1 mapa, del asset original |
| Atributos propios | `hair_w`, `beard_w` (float por vértice) |
| Orientación | mira a −Y; +X es el lado izquierdo del personaje |

**Proporción**: 7,2 cabezas (0,230 m de mentón a coronilla). Es la proporción del asset; el canon adulto es 7,5, así que la cabeza queda algo grande. Para un personaje estilizado-cinematográfico funciona; si se quiere más esbelto, se corrige escalando la cabeza 4 % y no el cuerpo.

**Landmarks** (`measure.py`): coronilla 1,700 · ojo 1,5886 · nariz 1,554 / y −0,1307 · boca 1,512 · mentón 1,470.

---

## 3. Topología

La malla es la del bundle CC0, sin retopologizar: viene con bucles que siguen la anatomía (órbita, boca, aleta nasal, párpado, dedos). Se conservaron tal cual.

- **Lo que se hizo**: aplicar multires a nivel 1 (de 10 582 a 42 342 vértices), escalar a 1,70 m, centrar, apoyar en Z = 0, y desplazar vértices con campos de caída suave para dar edad y oficio.
- **Lo que no se hizo**: no se unieron mallas, no se cortó, no se remalló. No hay costuras nuevas.
- Se descartaron los niveles 2 y 3 del multires (169 k y 677 k vértices): no caben en 4 GB de VRAM para EEVEE ni en las pasadas de Python de esta máquina.
- El modelado es 100 % headless (campo de caída sobre elipsoides). Sculpt Mode cuelga en modo `-b`, así que no se usa.
- Lado de cara en el pecho: **8,7 mm**. Es el dato que explica casi todos los límites de este documento.

**Pasadas de escultura** (`chisel.py`, todas en metros reales): mandíbula y mentón con masa, nariz más rotunda, arco superciliar, párpados relajados con bolsa, pómulos, surcos nasogenianos y frontales, orejas pegadas al cráneo y sin punta, cuello y trapecio contenidos, pectoral y flancos, vientre, bíceps, antebrazo, gemelo. Cierra con cinco asimetrías pequeñas (nariz desviada 1 mm, ceja izquierda más alta, una comisura, un hombro caído) para matar la simetría de maniquí.

Las pasadas de oreja van con radio chico a propósito: con un radio grande el hélice se aplastaba entero y de frente la oreja se veía como una masa grumosa. Se bajó la punta y se redujo el desplazamiento hacia el cráneo a 2,2 mm.

---

## 4. Materiales

Todo procedural, sin texturas de imagen: se edita en el `.blend` y no depende de archivos externos.

**Piel** (`MAT-Mateo_skin`)
- Base morena cálida con mancha fina (escala 150, peso 10 %). Las zonas calientes de mejilla, nariz y oreja van por elipsoides.
- Subsuperficie 0,10 con radio (0,9 / 0,28 / 0,12) y escala 9 mm. Se anula bajo el pelo y en los labios: sin eso el negro del cuero se vuelve gris y el labio se ilumina.
- Rugosidad 0,545–0,615. **Este rango es deliberado**: con 0,50–0,70 la variación de brillo a 1 cm hacía que el reflejo del softbox se leyera como manchas blancas de 5 cm sobre el torso (se ve en `check_r/diag_skin_now.png`).
- Dos bump: poro a 0,07 mm de altura y piel a 0,6 mm. Con 4 mm el torso entero salía sombreado en nubes.
- Labios, línea de la boca, barba y cuero cabelludo van por máscaras; la barba y el pelo usan **los mismos atributos de vértice que los mechones** (`hair_w`, `beard_w`, calculados en `masks.py`). Es la corrección clave: pintar por caras dejaba escalones del tamaño de la malla y dejaba ver la piel entre los pelos.
- Pezón y ombligo: **solo color** (areola 17 mm, pezón 5,5 mm, ombligo 8,5 mm). La malla no tiene densidad para modelarlos — a 8,7 mm por cara una protuberancia sale como un bulto blando, no como un pezón.

**Ojos** (`MAT-Mateo_eye`)
- Iris, limbo, pupila y esclerótica por rampa lineal sobre coordenadas del globo; sin textura. La rampa anterior tenía los stops desordenados y producía un anillo claro tipo diana.
- **Anillo límbico**: sin el borde oscuro del iris, el disco se lee como una moneda clara pegada en la esfera. Es el detalle que más ayuda a que el ojo parezca un ojo.
- Córnea sin coat y rugosidad 0,55 con especular 0,035: el relleno azul del estudio se reflejaba en el globo y la esclerótica salía gris azulada. Con la superficie más mate conserva su color cálido.
- Esclerótica oscurecida hacia las comisuras (0,232 en adelante): tapa el borde visible del globo donde el párpado no llega a envolverlo.
- El globo se ajusta 4,5 % más chico y 1,8 mm más adentro al construir el material (`fit_eyes`), para que el párpado lo tape.

**Pelo** (`MAT-Mateo_hair`, `MAT-Mateo_hair_grey`, `MAT-Mateo_beard`, `MAT-Mateo_brow`)
- Mechón a mechón, con material propio para la ceja (el negro del pelo la convertía en una calcomanía).
- Las canas se asignan por índice de material (8 % del cabello, con el doble en las sienes), no por manchas de textura.
- El mechón se pega al cráneo: después de cada paso se busca el punto más cercano de la malla y se limita la separación a 2–6 mm (`hug` en `groom.py`). Sin eso el pelo vuela en línea recta y la coronilla se lee como una seta.
- Los mechones se agrupan con un campo de interferencia a ~3 cm (largo, dirección y volumen). Sin grumos el pelo es una superficie de terciopelo.
- **Línea del pelo con entradas**: la tabla `HAIRLINE` sube 9 mm en las entradas (24–36° de azimut) y baja en el pico de la frente. Una línea recta a la misma altura es el borde de un gorro; además, a los 45 las entradas ya se notan.
- **El borde lo rompe el largo, no solo la densidad**: en la línea del pelo los mechones terminan a alturas distintas — unos casi enteros, otros a la mitad. Sin eso la silueta es un arco limpio por muy irregular que sea la máscara.
- **La barba no se acorta en el borde**: va rapada a una longitud y el borde lo hace la densidad. Acortar la última fila deja una línea pintada.
- El borde de ambas máscaras lleva ruido 3D de ~3 mm (suma de senos, no producto: un producto es una red regular y deja dientes de sierra).
- La oreja queda excluida de la máscara de pelo con un elipsoide: el pelo crece donde hay malla, y sin eso salían mechones sobre el hélice.

**Iluminación**: ciclorama y estudio de tres luces de `blender/scripts/servi/studio.py`, EEVEE, view transform AgX.

---

## 5. Calidad: qué alcanza y qué no

**Alcanza para**: planos medios y primeros planos de campaña, tarjetas de oficio, escenas con vestuario, comparativas antes/después. El rostro lee como hombre adulto de 45 años, con ojos, nariz, labios, mandíbula y barba reales, a 1400 × 1750.

**No alcanza para**:

1. **Macro de rostro (< 20 cm de encuadre)**. La malla es de 42 k vértices y el lado de cara en el rostro ronda los 3–5 mm: en macro se ven los planos del pómulo, la barba se lee como cerdas rectas y las pestañas como alambre. `eyes.png` está a 15 cm justamente para mostrar el techo.
2. **Boca abierta o expresión**. La malla no tiene interior de boca; el hueco entre labios se disimula por shader y a distancia funciona, pero no se puede abrir.
3. **Torso desnudo en primer plano**. Pezón y ombligo son color, no geometría. Con vestuario no se nota; sin camisa y de cerca, sí.
4. **Manos en primer plano**. La malla no tiene uñas ni pliegues de nudillo; a 30 cm se notan. A distancia de campaña (plano medio) no.
5. **Rig, expresiones y vestuario**. No existen: son la siguiente fase, y no se tocan hasta aprobar esta.

**Limitaciones conocidas y aceptadas en esta entrega**
- **Manos**: la malla del CC0 trae las manos sin uñas y sin pliegues de nudillo; a 30 cm se leen como manos de maniquí. Para campañas sirven en plano medio o con guantes/herramienta en mano; un plano de detalle exige esculpir manos o cambiar de asset.
- El borde del corte de pelo es densidad + largo irregular + ruido de 3 mm, no un degradado real de piel a pelo: a menos de 40 cm se nota más limpio de lo que sería en una foto.
- La barba es corta y uniforme; el borde ya no es una curva pintada, pero no tiene calvas ni direcciones locales.
- La esclerótica se lee algo plana: es una rampa de color sobre una esfera, sin venas.
- En el vértice de la boca queda una cuña iluminada de la ranura original; se ve solo a menos de 20 cm de encuadre.
- Orejas: el hélice se redondeó con desplazamiento, no se reesculpió; a 8 mm por cara el relieve de la oreja es de baja resolución y de frente se nota.
- La edad se apoya más en el peso del cuerpo y en la barba canosa que en arrugas: a 8 mm por cara, las líneas de frente no se pueden modelar con más de 1 mm de profundidad.

---

## 6. Comparación con v22

| | v22 (cadena estilizada) | r01 (esta entrega) |
|---|---|---|
| Base | Cuerpo estilizado + cabeza suelta | `GEO-body_male_realistic` (continuo) |
| Ojos | 77 mm | 23,8 mm |
| Costura de cuello | Sí, visible | No existe |
| Estilo | Caricatura | Realismo estilizado |
| Párpados y orejas | Facetados | Modelados con grosor |
| Topología | Mezcla de dos mallas | 100 % quads, manifold |
| Pelo | 14 000 + 4 200 mechones | 76 000 + 88 000, con canas por mechón |
| Resultado | No apto para primer plano | Apto para plano medio y primer plano, no macro |

Comparativa visual: `renders_r01/compare_v22.png` (rostro, cuerpo y cuello) y `renders_r01/compare_base.png` (arcilla: cabeza estilizada vs realista).

La cadena v22 se conserva intacta en `mateo_04_hair.blend` y `check/` como referencia. No se borra.

---

## 7. Entregables

| Pieza | Archivo |
|---|---|
| Escena editable | `storage/blender/mateo/mateo_r05_hair.blend` |
| Base sin materiales | `storage/blender/mateo/mateo_r01_base.blend` |
| Base esculpida | `storage/blender/mateo/mateo_r03_chisel.blend` |
| Retrato frontal | `renders_r01/face.png` |
| Tres cuartos de rostro | `renders_r01/face3q.png` |
| Perfil | `renders_r01/profile.png` |
| Detalle de ojos (15 cm) | `renders_r01/eyes.png` |
| Cuello y hombros | `renders_r01/neck.png` |
| Cuerpo frontal | `renders_r01/front.png` |
| Cuerpo tres cuartos | `renders_r01/three_quarter.png` |
| Cuerpo lateral | `renders_r01/side.png` |
| Cuerpo posterior | `renders_r01/back.png` |
| Cuerpo completo | `renders_r01/full.png` |
| Manos | `renders_r01/hands.png`, `renders_r01/hand_close.png` |
| Comparativa con v22 | `renders_r01/compare_v22.png` |
| Comparativa de base | `renders_r01/compare_base.png` |

---

## 8. Aprobación y puerta cerrada

**Decisión (2026-12-03):** Alex revisó los renders de `renders_r01/` y aprobó la base artística actual. La base anatómica queda **cerrada**.

Consecuencias operativas:

1. **No se continúa refinando anatomía.** El objetivo del proyecto no es el hiperrealismo, sino producir piezas animadas profesionales y atractivas.
2. **`mateo_r05_hair.blend` es la base reutilizable.** Toda la fase siguiente (rig, vestuario, animación, escenario, piloto) trabaja sobre copias derivadas de ese archivo.
3. **Solo se corrigen defectos que bloqueen vestuario, rigging o animación** — no mejoras estéticas de la anatomía.
4. **Se conservan las versiones anteriores y su documentación.** v22 y las bases intermedias quedan como referencia histórica, no se borran.
5. El cuerpo **no se engrosa**: cambiar la silueta ahora obligaría a rehacer el vestuario. Se resuelve con la caída de la ropa de trabajo.

Los puntos abiertos de la puerta anterior (oreja de frente, vello corporal, boca con interior, pezones/ombligo, uñas) quedan **descartados como deuda de anatomía**. Si alguno llega a impedir una actuación concreta (por ejemplo, una mano que necesita uñas en un primer plano de herramienta), se evalúa en ese momento y solo para esa toma.
