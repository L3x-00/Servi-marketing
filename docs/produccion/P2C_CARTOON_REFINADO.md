# P2C — FASE 4.6.4: refinamiento cartoon y biblioteca de personajes Servi

Respuesta directa a la revisión del piloto P2: el escenario, la iluminación, la
composición, los elementos ambientales y la dirección audiovisual quedan
aprobados, así que esta fase trabaja **exclusivamente el personaje**.

Objetivo artístico: personajes cartoon 3D con apariencia de ilustración
animada 2D — suaves, redondeados, amigables, expresivos, coloridos,
profesionales, fáciles de animar y de reutilizar, aptos para publicidad a todo
público. No se busca realismo, hiperrealismo, perfección anatómica ni
simulaciones complejas; tampoco conservar la estética low poly angular del
pack original.

- Entrada: `Worker.blend` de Quaternius Modular Men (CC0), **intacto**.
- Salida: variantes derivadas en `storage/library/quaternius/modular-men/variants/`.
- Costo: $0.00 — Blender local, cero generación pagada, cero recursos externos nuevos.
- Base aprovechada: packs Quaternius ya catalogados, esqueletos y animaciones
  existentes (62 huesos, 24 acciones), pipeline Blender + Python, 16 skills
  instaladas (método de `docs/produccion/SKILLS.md`).

## Qué se construyó

| Pieza | Archivo | Estado |
|---|---|---|
| Toolkit de refinamiento cartoon (sombreado, subsurf selectivo, relajado, puntas de dedos, proporciones, rostro, materiales mate) | `blender/scripts/servi/cartoon.py` | Nuevo |
| Elenco Servi: fichas de derivación por oficio con paleta | `blender/scripts/servi/cast.py` | Nuevo |
| Builder: deriva variantes, rinde stills de control y registra manifiesto + catálogo | `blender/scripts/build_cartoon_cast.py` | Nuevo |
| P2 con personaje refinado y sombras suaves: `--worker` y `--soft` | `blender/scripts/p2/build_scene.py` | Extendido |
| Manifiesto de la variante electricista | `library/items/servi-cartoon-electricista.json` | Nuevo |
| Documentación de la fase (este archivo) | `docs/produccion/P2C_CARTOON_REFINADO.md` | Nuevo |

## El refinamiento, pieza por pieza

Todo lo que hace `cartoon.refine()` es reversible o vive en la variante: el
`.blend` original de Quaternius nunca se abre en modo escritura.

### Geometría y superficies

- **Sombreado suave global** en todas las mallas del personaje: la causa
  principal de la lectura «low poly» era el sombreado plano del pack.
- **Subdivisión selectiva** por región, como modificador y **antes del
  Armature** (el rig deforma la malla ya suavizada): cabeza y manos nivel 2;
  brazos, piernas y torso nivel 1. Las piezas pequeñas quedan sin subsurf y
  reciben **normales ponderadas**.
- **Relajado laplaciano** (con preservación de volumen) solo en cabeza y
  manos: redondea las formas angulares sin encoger la silueta y conservando
  los grupos de vértices.
- Presupuesto controlado: nada de subdividir a ciegas. El builder imprime
  `@@STATS` con los triángulos base → evaluados de cada malla; si alguna pieza
  se dispara, se baja un nivel en `cartoon.TREATMENT`.

### Rostro

- **Kit cartoon superpuesto** emparentado al hueso `Head`: ojos grandes
  (lente plana estilo 2D con iris, pupila y brillo), cejas amables, sonrisa
  reconocible (línea curva con comisuras arriba), nariz simple y mejillas
  suaves.
- Los rasgos originales del pack **se ocultan, no se borran**
  (`hide_render`): deshacer es des-ocultar.
- El kit se apoya en la superficie real medida por raycast sobre las mallas
  evaluadas (con subsurf), y **detecta los ojos originales** (geometría oscura
  frontal) para taparlos exactamente donde están.
- Si la visera del casco tapara la ceja, el rostro se baja solo hasta
  despejarla (máximo tres pasos, con aviso `@@FACE`).
- **Cabeza levemente mayor** (×1.06 por defecto): escalado por vértice según
  su peso en el hueso `Head`, así la costura con el cuello se funde sin
  abrirse. Ajustable con `--head-scale`.
- Sin rig facial ni visemas: la expresión es fija y clara, como en la
  referencia 2D. Ajustes: `--eye-scale`, `--smile`.

### Manos (prioridad visual)

- Subsurf nivel 2 + relajado: dedos y nudillos suaves.
- **Puntas de dedos redondeadas**: los vértices de la última falange se
  acercan a la punta del hueso (`round_fingertips`), sin tocar el esqueleto.
- La capacidad de sujetar se **verifica**, no se asume: el still
  `hand_grip.png` posa la mano cerrada alrededor de un cilindro de prueba con
  el mismo emparentado del destornillador de P2.

### Vestuario

- Bordes suavizados con **Bevel** por ángulo (chaleco, botas) antes del
  subsurf: es el antialias geométrico del low poly.
- El casco acompaña el escalado de la cabeza (misma región, mismo factor).
- La identificación del oficio se conserva: chaleco naranja + casco crema,
  los colores aprobados en P2 (`build_scene.py` los re-aplica igual sobre la
  variante; es idempotente).

### Materiales y sombras

- **Acabado mate y uniforme**: rugosidad acotada 0,62–0,88, especular ≤ 0,32,
  colores planos sin texturas (el pack no usa ninguna). Las herramientas
  metálicas (metallic ≥ 0,85) quedan intactas.
- Kit facial con materiales propios `SRVC_*` mate; el brillo del ojo es un
  disco emisivo pequeño (lectura 2D).
- **Sombras suaves**: `build_scene.py --soft` agranda las fuentes (sol 8°→14°,
  áreas ×1,3, bombilla `shadow_soft_size` 0,10→0,16) sin cambiar energías.
  Los stills de control ya usan el estudio de `servi/studio.py` (áreas suaves).

## Biblioteca de personajes Servi

Elenco en `blender/scripts/servi/cast.py`; cada ficha deriva una variante con
el mismo pipeline. Regla: `build = "default"` se construye con `--all`
(producción); `build = "manual"` solo con `--character <id>` (borrador para
revisión de arte, nunca para campaña).

| id | Base | Paleta | Estado |
|---|---|---|---|
| `electricista` | Modular Men `Worker` | Chaleco naranja + casco crema (aprobado P2) | **En producción** (`--all`) |
| `gasfitero` | `Worker` | Polo azul acero + casco azul (ficha 01 Mateo, `PERSONAJES.md`) | Borrador (`manual`) |
| `tecnico` | `Worker` | Chaleco verde azulado + casco grafito | Borrador (`manual`) |

- Rosa, Camila y Lucía (`PERSONAJES.md`) requieren una base femenina: los 53
  personajes del pack Animated Characters quedan como reserva para cuando se
  apruebe la selección. El builder acepta cualquier base cambiando `base` en
  la ficha.
- La firma de cada personaje (gorra + llave, mandil + martillo…) **sobrevive**
  a cualquier versión, como exige `PERSONAJES.md`. El casco recolorado del
  gasfitero es un sustituto declarado; la gorra de Mateo requiere prenda propia.
- El naranja de marca sigue reservado a acentos; la única excepción es el
  chaleco de seguridad del electricista, aprobado en P2 (es ropa de trabajo).

**Añadir un oficio**: 1) ficha en `servi/cast.py` (id, base, paleta, face);
2) fila en la tabla de este documento; 3) `--character <id> --qa`; 4) revisión
de arte; 5) aprobar cambiando `build` a `default`.

## Cómo se reconstruye

```powershell
$bl = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$var = "D:\servi-marketing\storage\library\quaternius\modular-men\variants\Servi-Electricista-Cartoon.blend"
$base = "D:\servi-marketing\storage\blender\p2"

# 1. Variante cartoon del electricista + stills de control (turnaround,
#    rostro, mano cerrada, saludo y agachado) en 540 x 960
& $bl -b -P blender\scripts\build_cartoon_cast.py -- --character electricista --qa

# 1b. Ajuste de taller (opcional, regenerar con otros valores)
& $bl -b -P blender\scripts\build_cartoon_cast.py -- --character electricista --qa --eye-scale 1.15 --head-scale 1.08

# 2. Sala P2 con el personaje refinado y sombras suaves
& $bl -b -P blender\scripts\p2\build_scene.py -- --out "$base\p2_scene.blend" --worker $var --soft

# 3 y 4. Poses/cámaras y secuencia: sin cambios (anim.py y render.py funcionan
#    igual: la armadura sigue llamándose CharacterArmature y los materiales
#    Worker_Vest / Worker_Yellow / Brown conservan su nombre)
& $bl -b -P blender\scripts\p2\anim.py -- --blend "$base\p2_scene.blend" --save --out "$base\p2_anim.blend"
& $bl -b -P blender\scripts\p2\render.py -- --blend "$base\p2_anim.blend" --out "$base\frames" --start 1 --end 360 --res 1080 --samples 16

# 5. Validar biblioteca y dejar el catálogo al día
python blender\scripts\library_index.py --verify --write
```

Notas de ruta: el builder busca el pack en `storage\library\quaternius`
(convención de manifiestos) y después en `library\quaternius` (la ruta que
usa `build_scene.py`); se puede forzar con `--quaternius <ruta>`. Si el
original vive en otra carpeta, pasar `--worker` a `build_scene.py` es lo único
que cambia.

## Presupuesto de polígonos y rendimiento

- Regla de la fase: la variante completa (todas las mallas, con modificadores)
  debe mantenerse cómoda para EEVEE en la GTX 1650. El builder imprime
  `@@STATS` con base → evaluados por malla y el total; el manifiesto registra
  ambos valores en `technical`.
- El base del Worker son ~3 k tris; la envolvente de tratamiento (subsurf 1–2
  solo donde aporta) está pensada para quedar en el rango de decenas de miles
  de tris — muy por debajo de cualquier apuro en EEVEE. Si una malla se pasa,
  bajar un nivel en `cartoon.TREATMENT` y regenerar.
- Los stills de control (5 renders 540 × 960 a 24 muestras) toman pocos
  minutos; la secuencia completa de P2 no cambia su costo (15–25 min).

## Control de calidad

Stills generados con `--qa` en `storage/blender/characters/electricista/renders/`:

| Still | Qué se revisa |
|---|---|
| `rest_front.png` / `rest_3q.png` | Silueta redondeada, vestuario, proporción de cabeza, paleta |
| `face_rest.png` | Ojos amables y tamaño moderado, cejas, sonrisa, nariz, casco despejado |
| `hand_grip.png` | Dedos suaves, puntas redondeadas, agarre sin atravesar el cilindro |
| `deform_wave.png` | Brazo en alto: hombro y manga deforman aceptable |
| `deform_crouch.png` | Agachado: cadera, rodillas y botas deforman aceptable |

Criterios de aprobación (de la fase): suave y redondeado, amigable,
expresivo, colorido, profesional, apto para todo público; sin aristas
visibles ni brillitos plásticos; el oficio se reconoce a 60 px. Cualquier
rechazo se resuelve regenerando con `--eye-scale`, `--head-scale`, `--smile`
o ajustando `servi/cast.py`; el original nunca se toca.

## Procedencia y licencia

- Base: `cc0-quaternius-modular-men` (Worker, CC0 1.0, aprobado). La variante
  hereda CC0: uso comercial, modificación y redistribución permitidos.
- La variante se registra como `servi-cartoon-electricista` en
  `library/items/` con `derived_from` apuntando a la base. El manifiesto
  committed usa `source_pending` para que `library_index.py --verify` siga
  verde antes de generar; el builder completa `source`, `sha256` y `bytes` al
  ejecutarse y actualiza `library/catalog.json`.
- Binarios en `storage/` (fuera de Git, regla de `AGENTS.md`); en Git solo
  scripts, manifiestos y documentación.

## Límites conocidos

- Si los ojos originales del pack están **fundidos en la malla de la cabeza**
  y son claros (no oscuros), la detección puede no taparlos: revisar
  `face_rest.png`. Escape: `--keep-eyes` (conserva los del pack) o `--no-face`.
- Sin rig facial: la expresión es fija. Parpadeo o visemas son una fase aparte
  (referencia: `bls-ellie`, 66 shape keys).
- El gasfitero usa casco recolorado como sustituto de la gorra de Mateo: la
  firma completa exige modelar la prenda.
- El brief de la fase llegó cortado en «Materiales — Som…»; se asumió
  «sombras suaves» y se cubrió con materiales mate + `--soft`. Si el resto del
  brief traía más secciones, se documentan y ejecutan en la siguiente iteración.

## Estado de la entrega

- **Hecho**: toolkit de refinamiento, elenco con fichas, builder con QA y
  registro de biblioteca, P2 extendido (`--worker`, `--soft`), manifiesto,
  catálogo, documentación e índice actualizados.
- **Pendiente de revisión**: los stills `--qa` del electricista (rostro,
  manos, deformaciones) y la paleta del elenco en borrador.
- **No incluido**: publication, voz, datos comerciales ni gasto alguno. Nada
  se publica sin autorización expresa de Alex.
