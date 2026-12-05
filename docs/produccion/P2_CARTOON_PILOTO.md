# P2 — Piloto cartoon: electricista (línea reutilizable)

Pieza de 12 s, vertical 9:16, para comprobar si la línea cartoon permite
producir en serie con personajes, oficios, sets y animaciones reutilizables.
**No es una campaña**: se detiene aquí hasta que haya una revisión explícita.

- Composición: `Servi-P2-Cartoon-Electricista`
- Duración: 360 frames · 30 fps · 1080 × 1920
- Costo: $0.00 (assets CC0, Blender y Remotion locales; cero generación pagada)
- Personaje: `Worker.blend` de Quaternius Modular Men (CC0 1.0)
- Set: Quaternius House Interior (CC0 1.0)

## Qué se construyó

| Pieza | Archivo | Estado |
|---|---|---|
| Sala modular (6,4 × 8,0 × 2,95 m), sofá, mesa, alfombra, estantería, mueble, planta, ventana, lámpara, escalerilla y caja de herramientas | `blender/scripts/p2/build_scene.py` | Suficiente para el piloto |
| Personaje modular recoloreado (chaleco naranja, casco crema) + destornillador | `blender/scripts/p2/anim.py` | En revisión |
| Biblioteca de poses (trabajo, sorpresa, orgullo, bajada, presentación) y tiempo de actuación | `blender/scripts/p2/anim.py` | En revisión |
| Cuatro cámaras con marcadores y corte en timeline | `blender/scripts/p2/anim.py` | Funciona |
| Secuencia PNG 1080 × 1920 | `blender/scripts/p2/render.py` | Funciona |
| Montaje, rótulos, destello, cierre y sonido | `remotion/src/p2/*` | En revisión |

## Procedencia y licencia

Los tres packs se descargaron el 2026-12-04 y su `License.txt` declara
**CC0 1.0 Universal** (dominio público): uso comercial, modificación y
redistribución permitidos, sin atribución obligatoria.

| Pack | Uso en el piloto | Registro |
|---|---|---|
| Modular Men | Personaje `Worker.blend` (casco + chaleco) | `cc0-quaternius-modular-men` (`approved`) |
| House Interior | 123 piezas de mobiliario y decoración | `cc0-quaternius-house-interior` (`approved`) |
| Animated Characters | Reserva de figurantes y futuras profesiones | `cc0-quaternius-animated-characters` (`preview`) |

Los binarios viven en `storage/library/quaternius/` (fuera de Git). Los ZIP
originales quedan en `storage/library/_incoming/quaternius/`. Los manifiestos
versionados están en `library/items/` y validan con:

```powershell
python blender\scripts\library_index.py --verify --write
```

## Cómo se reconstruye

```powershell
$bl = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$base = "D:\servi-marketing\storage\blender\p2"

# 1. Sala + personaje + materiales + luces
& $bl -b -P blender\scripts\p2\build_scene.py -- --out "$base\p2_scene.blend"

# 2. Poses, cámaras, marcadores, lámpara y props
& $bl -b -P blender\scripts\p2\anim.py -- --blend "$base\p2_scene.blend" --save --out "$base\p2_anim.blend"

# 2b. Stills de control (rápido, 540 × 960)
& $bl -b -P blender\scripts\p2\anim.py -- --blend "$base\p2_scene.blend" --stills "1,40,120,158,240,300"

# 3. Secuencia completa (1080 × 1920, 16 muestras)
& $bl -b -P blender\scripts\p2\render.py -- --blend "$base\p2_anim.blend" --out "$base\frames" --start 1 --end 360 --res 1080 --samples 16

# 4. Copiar la secuencia a Remotion (no se versiona)
robocopy "$base\frames" remotion\public\p2\frames *.png /NFL /NDL /NJH /NJS /NP

# 5. Studio
cd remotion; npm run dev   # composición Servi-P2-Cartoon-Electricista
```

La composición expone cuatro interruptores en `defaultProps`:

| Prop | Para qué |
|---|---|
| `showCopy` | Apaga rótulos y cierre para ver el 3D limpio |
| `showSlate` | Rótulo interno de revisión |
| `showGuides` | Zonas seguras de plataforma (top 220, bottom 320) |
| `commercial` | WhatsApp, teléfono, ubicación y CTA. Vacío por defecto |

## Línea de tiempo

| frames | Plano | Contenido |
|---|---|---|
| 0–72 | A · abierto | Sala completa, lámpara apagada. Rótulo «Cada trabajo tiene su detalle» |
| 72–131 | B · medio | Repara la pantalla, parpadeo y encendido; la sala se calienta |
| 131–201 | C · medio | Baja de la escalerilla y aterriza |
| 201–360 | D · abierto | Se gira, presenta la lámpara encendida; cierre de marca y logo |

Los cortes están en dos sitios que deben coincidir: los marcadores de
`anim.py` y `P2_CUTS` / `P2_BEATS` en `remotion/src/p2/timeline.ts`.

## Decisiones técnicas

### Rig y actuación

- `Worker.blend` mide 1,84 m, tiene 62 huesos y 24 acciones. Se usa **solo** el
  personaje: no se modela anatomía, cara, pelo ni esqueleto.
- Piernas IK (`LowerLeg.L/R` → `Foot.L/R`, pole `PT.L/R`); brazos FK con dedos.
- Los brazos se resuelven con un IK analítico de dos huesos (`Rig.arms`) que
  recibe muñeca y polo: la mano llega al objetivo sin tocar el rig original.
- La actuación se compone con claves propias (`pose_work`, `pose_recoil`,
  `pose_proud`, `pose_crouch`, `pose_step`, `pose_land`, `pose_stand`,
  `pose_present`). No se mezclan clips de la librería: el estilo del piloto es
  cartoon expresivo, con poses claras y algo exageradas.
- La lámpara tiene tres estados animados: pantalla exterior en tono cálido
  medio, emisión de la pantalla (0 → 2,4) y emisión del vidrio del bulbo
  (0 → 14). Apagada se lee gris; encendida brilla y la sala gana luz (techo,
  ventana, relleno y mundo) entre los frames 78 y 101.

### Escala y composición

- El pack de interior está modelado a escala de casa; se importa con
  `ESC = 0.5` para que el personaje de 1,84 m quede coherente.
- Escalerilla de tres peldaños: pie a 0,745 m. El `Root` del rig sube a esa
  altura y los pies IK se compensan al agacharse.
- Cuatro cámaras fijas con pequeño movimiento; el corte se hace con marcadores
  de timeline, no con un solo travelling.

### Render

- EEVEE, AgX, 1080 × 1920, 16 muestras TAA, PNG RGB.
- `render.py` usa `use_overwrite = False`: si se corta, se relanza y continúa.
- En la GTX 1650, la secuencia completa ronda los 15–25 min.
- Control de encendido sobre el render final: la media de luminancia de la sala
  sube de 141,5 (frame 75, lámpara apagada) a 162,9 (frame 100, encendida);
  el escalón se lee sin rótulo.

### Remotion

- La secuencia se monta frame a frame con `<Img>` bloqueante: no hay WebGL ni
  códec de vídeo dentro de Remotion.
- El destello del encendido y el halo de la lámpara son capas `screen` que se
  suman a la luz de Blender; no sustituyen la iluminación de la escena.
- El cierre usa el logo oficial (`brand/servi-logo.png`), sin recrearlo ni
  recolorearlo.

## Textos y datos

Frases usadas, todas con origen documentado:

- «Cada trabajo tiene su detalle» — frase de tono, ya usada en P1-G; no afirma
  cobertura, precios ni resultados.
- «Tu talento merece ser visto» — aprobada en la fase 4.6
  (`remotion/src/p1f/copy.ts`).
- «Servi · Junín» — ámbito autorizado (`docs/FUNCIONES_PUBLICITABLES.md`).
- «Disponible en Google Play» — función publicable «Servi está disponible en
  Google Play». Sin enlace ni promesa adicional.

No hay teléfono, WhatsApp, dirección, precio ni captura de la app. La fila
comercial existe pero está apagada (`P2_COMMERCIAL` con todo en `null`).

## Reutilización

- **Otro oficio**: en Modular Men hay 10 personajes (`Farmer`, `Suit`, `Casual`,
  `Swat`…). Se abre el `Worker.blend`, se cambia el conjunto de mallas visible
  y se recolorean los materiales; el rig y las poses no cambian. Para oficios
  sin personaje (gasfitero, técnico) el `Worker` con otro color de casco y
  chaleco funciona como base.
- **Otro set**: las 123 piezas de House Interior se importan por nombre
  (`Couch_Large1`, `Bookshelf`, `Houseplant_3`…). La sala del piloto es solo una
  combinación; cocina, baño y dormitorio usan las mismas piezas.
- **Otra animación**: las poses son funciones puras sobre el rig; se pueden
  encadenar de otra forma o exportar como acción NLA sin tocar el personaje.
- **Otra cámara**: las cuatro cámaras están en la escena editable; los
  marcadores permiten reordenar planos sin volver a actuar.

## Límites conocidos

- El plano A deja bastante techo: es el plano más débil del piloto.
- La pantalla de la lámpara es un disco simple; de cerca se nota el low-poly.
- La cara del personaje es la del pack: no hay expresiones faciales ni visemas.
  El cierre no lleva locución porque no hay voz aprobada.
- La ropa se recolorea, no se modela: si una campaña necesita un uniforme
  específico (polo con logo, por ejemplo) hay que crear esa prenda aparte.
- La línea cartoon no sustituye el estilo realista de `docs/MARCA_SERVI.md`;
  es una línea exploratoria para comparar. Cualquier uso público requiere
  revisión de marca.

## Pendiente antes de publicar

1. Revisión de la actuación y del encuadre (usuario).
2. Validar `facts.md` de la campaña concreta.
3. Autorización de datos comerciales si se quieren mostrar.
4. Música con licencia propia para la pieza final (la cama actual es del
   proyecto y sirve para revisión).
5. Subtítulos y versión sin audio.

## Artefactos para revisar

| Archivo | Para qué |
|---|---|
| `storage/blender/p2/p2_remotion.mp4` | 12 s, 1080 × 1920, con rótulos, cierre y sonido. Se abre sin Studio |
| `storage/blender/p2/p2_cartoon_1080.mp4` | 12 s, 3D limpio sin gráficos, misma secuencia |
| `storage/blender/p2/frames/` | 360 PNG 1080 × 1920 (fuente del montaje) |
| `storage/blender/p2/sheet_final2.png` | Hoja de contacto de la pieza montada (render final) |
| `storage/blender/p2/sheet_check.png` | Cuatro fotogramas clave: plano A, plano B, transición y cierre |
| `storage/blender/p2/p2_anim.blend` | Escena editable: sala, personaje, poses, cámaras y luces |
| `storage/blender/p2/p2_scene.blend` | Solo set (sin actuación), para reutilizar la sala |

Para verla en Studio, con `remotion/public/p2/frames` poblada:

```powershell
cd remotion; npm run dev   # Servi-P2-Cartoon-Electricista
```

## Estado de la entrega

- **Hecho**: biblioteca catalogada, personaje adaptado (color de ropa y
  destornillador), sala modular, animación de 12 s con cuatro planos, escena
  editable, piloto MP4 y composición Remotion independiente.
- **Pendiente de revisión**: la actuación (especialmente el gesto final y el
  plano A), el tiempo del cierre y el encuadre del plano D.
- **No incluido**: datos comerciales, voz, subtítulos, publicación y push.
  Nada de esto se hizo ni se hará sin autorización expresa.

## Preguntas para la revisión

1. ¿La actuación se lee sin explicación: repara, enciende, baja y presenta?
2. ¿El gesto final (mano abierta hacia la lámpara) comunica «quedó listo» o
   parece un saludo?
3. ¿El plano A (sala completa) aporta o conviene abrir más cerca del personaje?
4. ¿El cierre de marca entra demasiado pronto (frame 246) o está bien?
5. ¿La paleta cartoon (paredes crema, sofá verde azulado, chaleco naranja)
   representa a Servi o hay que acercarla a la marca?
