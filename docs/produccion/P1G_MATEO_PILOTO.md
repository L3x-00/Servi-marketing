# P1-G · Piloto de Mateo (fase 4.6.2)

Pieza de 9 s, vertical 9:16, para revisar si el personaje con ropa, el rig y el
set alcanzan para producir en serie. **No es una campaña**: la entrega se detiene
aquí hasta que haya una revisión explícita de la actuación.

- Composición: `Servi-P1G-Mateo-Piloto`
- Duración: 270 frames · 30 fps · 1080 × 1920
- Costo: $0.00 (sin servicios generativos, sin assets comprados)
- Personaje: Mateo, base realista CC0 aprobada (`mateo_r05_hair.blend`)

## Qué se construyó

| Pieza | Archivo | Estado |
|---|---|---|
| Ropa de trabajo (camiseta, peto, pantalón, botas, cinturón, bolsas, llave) | `blender/scripts/pilot/mateo_wardrobe.py` | Aprobable con reservas (ver límites) |
| Rig con IK, dedos, mirada, parpadeo y visemas básicos | `blender/scripts/pilot/mateo_rig.py` | Cerrado |
| Biblioteca de animación y reproducción de claves | `blender/scripts/pilot/anim.py` | Cerrado |
| Actuación del piloto (4 planos, una sola toma) | `blender/scripts/pilot/pilot.py` | En revisión |
| Set de baño procedural | `blender/scripts/pilot/stage.py` | Suficiente para el piloto |
| Montaje, rótulos, logo, sonido | `remotion/src/p1g/*` | En revisión |

## Cómo se reconstruye

```powershell
$bl = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$base = "D:\servi-marketing\storage\blender\mateo"

# 1. Ropa sobre el rig aprobado (no toca el original)
& $bl -b "$base\mateo_r07b_rig.blend" -P blender\scripts\pilot\mateo_wardrobe.py -- --out "$base\mateo_r09_dressed.blend"

# 2. Un still suelto para revisar encuadre
& $bl -b "$base\mateo_r09_dressed.blend" -P blender\scripts\pilot\pilot.py -- --mode stills --outdir "$base\revision" --frames 30,110,206 --res 1080 1920 --samples 24 --exposure -2.8

# 2b. Guardar la pose de un frame para diagnosticar contactos tela/piel
& $bl -b "$base\mateo_r09_dressed.blend" -P blender\scripts\pilot\pilot.py -- --mode stills --outdir "$base\revision" --frames 60 --save-pose "$base\pose60.blend"

# 3. Secuencia completa (unos 25 min en el equipo de referencia)
& $bl -b "$base\mateo_r09_dressed.blend" -P blender\scripts\pilot\pilot.py -- --mode frames --outdir "$base\pilot_frames" --res 1080 1920 --samples 24 --exposure -2.8

# 3b. Si el render se corta, se reanuda sin repetir trabajo
& $bl -b "$base\mateo_r09_dressed.blend" -P blender\scripts\pilot\pilot.py -- --mode frames --outdir "$base\pilot_frames" --res 1080 1920 --samples 24 --exposure -2.8 --range 109 270

# 4. Copiar la secuencia a Remotion (no se versiona)
robocopy "$base\pilot_frames" remotion\public\p1g\frames *.png /NFL /NDL /NJH /NJS /NP

# 5. Studio
cd remotion; npm run dev
```

La composición tiene cuatro interruptores en `defaultProps`:
| Prop | Para qué |
|---|---|
| `showCopy` | Apaga rótulos y cierre para ver el 3D limpio |
| `showSlate` | Rótulo interno de revisión |
| `showGuides` | Zonas seguras de plataforma (top 220, bottom 320) |
| `commercial` | WhatsApp, teléfono, ubicación y CTA. Vacío por defecto |

## Artefactos para revisar

| Archivo | Para qué |
|---|---|
| `storage/blender/mateo/p1g_pilot.mp4` | 9 s, 540 × 960, con rótulos y audio. Se abre sin Studio |
| `storage/blender/mateo/p1g_stills/COMP_60.png` (y 150 / 240) | Fotogramas de control a 1080 × 1920 |
| `storage/blender/mateo/pilot_frames/` | Secuencia PNG completa (fuente del montaje) |

Para verla en Studio, con la carpeta `remotion/public/p1g/frames` poblada:

```powershell
cd remotion; npm run dev   # composición Servi-P1G-Mateo-Piloto
```

## Línea de tiempo

| frames | Plano | Contenido |
|---|---|---|
| 0–72 | cerrado | Aprieta la válvula. Entra el rótulo «Cada trabajo tiene su detalle» |
| 72–132 | medio | Suelta, se incorpora, se seca la frente |
| 132–198 | medio corto | Saca el teléfono, dos toques del pulgar, mira la pantalla |
| 198–270 | retrato | Levanta la vista a cámara, sonríe. Entra el cierre y el logo |

Los cortes de cámara y los frames de los rótulos están declarados en dos sitios
que deben coincidir: `SHOTS` en `pilot.py` y `CUTS`/`BEATS` en
`remotion/src/p1g/timeline.ts`.

## Decisiones técnicas

### Render: Blender → PNG → Remotion

Se evaluaron tres rutas:

1. **GLB + Three.js dentro de Remotion.** Descartada: el pelo son 76 000 hebras
   y los materiales son nodos procedurales; ninguna de las dos cosas sobrevive a
   la exportación glTF. El resultado sería un maniquí calvo con materiales planos.
2. **Blender renderiza el vídeo completo y Remotion lo envuelve.** Válida, pero
   obliga a recomprimir dos veces y a mover cortes dentro de un MP4.
3. **Blender entrega secuencia PNG; Remotion monta.** Elegida: el 3D conserva
   toda la calidad, el montaje es frame-exacto y los rótulos se pueden cambiar
   sin volver a renderizar el 3D.

Cada fotograma se monta en su propio `Sequence` de un frame
(`remotion/src/p1g/FrameSequence.tsx`), así que en memoria solo hay una imagen
de 1080 × 1920 a la vez.

### Exposición

La escena se renderizaba a exposición 0 y el resultado quedaba quemado: albedo
`#33302C` salía como gris claro y el naranja perdía saturación. Se añadió
`--exposure` a `pilot.py` y el piloto se renderiza a **−2,8 EV**. Es el cambio
que más mejoró la pieza y no cuesta nada de tiempo.

### Ropa: revisión del 2026-12-03

Tres correcciones salieron de mirar la secuencia renderizada, no del visor:

- **Bolsillo de pecho retirado.** El panel proyectado sobre la camiseta se leía
  como una placa pegada y su filo naranja como una tira suelta. El acento de
  marca pasó a los pasadores del cinturón (`lib["trim"]`), que van atados al
  hueso de la cadera y por eso no se deforman.
- **Puño de la manga.** Resaltaba 7 mm sobre la manga con 4 mm de grosor y en el
  plano medio se leía como un aro flotante. Ahora resalta 2-3 mm y baja a 3 mm
  de grosor.
- **Cierre del piloto.** El último plano miraba por debajo del cinturón y dejaba
  ver el cierre de la entrepierna del pantalón; el objetivo subió 6 cm
  (`SHOTS[3]`) y el encuadre termina en la hebilla.
- **Holgura del pecho.** La camiseta tocaba la piel en la axila (0–1 mm) y la
  mancha se leía como una tira marrón sobre el pecho. Los aros de 1,17–1,33 m
  ganaron 4 mm de radio y 8 mm de frente, con lo que el contacto desaparece sin
  cambiar la silueta. La base de la manga se dejó como estaba: engordarla
  resolvía la axila pero, al subir el brazo para secarse la frente, el canto de
  la manga asomaba sobre el hombro.

### Pesos de las mangas y del torso

Los pesos automáticos de la piel arrastraban el costado del torso con el
húmero: al levantar el brazo aparecía una aleta de tela. Se añadieron dos
correcciones en `mateo_wardrobe.py`:

- `limit_arm()` rebaja la influencia del brazo en el costado de la camiseta con
  una máscara suave y devuelve la diferencia al pecho.
- `follow_arm()` obliga a la manga a seguir al húmero (con algo de clavícula en
  el primer anillo); antes la manga se quedaba atrás y el brazo salía por debajo.

### Rótulos

Los rótulos se dibujan en Remotion, no en el 3D, y llevan una base en degradado
para asegurar contraste: en apertura, porque la válvula y el tubo caen justo
detrás del texto; en el cierre, porque el logo y la frase necesitan un fondo
estable. Es un recurso de montaje, no un cambio de escena.

### Sonido

`remotion/src/p1g/sound.tsx` usa solo material sintetizado por el proyecto
(`remotion/public/audio/manifest.json`): cama musical, roce de tela al
incorporarse, dos toques reales del pulgar, riser hacia el cierre y campaneo del
logo. No hay locución: no existe una voz aprobada para esta pieza y no se
improvisa.

## Licencias y procedencia

| Recurso | Origen | Licencia |
|---|---|---|
| Base del personaje | `mateo_r05_hair.blend`, escaneo/base CC0 retocada en casa | CC0 + producción propia |
| Ropa, rig, set, animación | Scripts del repositorio | Producción propia |
| Música y efectos | `scripts/build-audio.mjs` | Obra del proyecto |
| Logo | `remotion/public/brand/servi-logo.png` | Asset oficial, sin retocar |

No hay texturas de imagen, HDRI, mocap ni modelos de terceros. El logo nunca se
recrea: se inserta el archivo original y solo se anima opacidad y escala.

## Límites conocidos (revisar antes de aprobar)

Estos defectos están a la vista y conviene decidirlos ahora, no después de
extender la biblioteca:

1. **Costura del hombro.** La manga y el torso son dos volúmenes; en el borde
   superior se ve una cresta que puede leerse como hombrera. Con el brazo en
   alto (plano 2, secarse la frente) la axila se comprime en un pliegue duro
   que en un primer plano no aguantaría. La solución real es modelar una sisa
   cosida (manga montada), no dos cáscaras.
2. **Axila — corregido.** Con el brazo adelantado para sujetar la válvula se
   veía una tira de piel sobre el pecho. Se midió con un lanzamiento de rayos
   desde la cámara y resultó ser contacto de 0–1 mm entre la camiseta y el
   pliegue de la axila: la mancha era la piel ganando el z-fighting. Se
   añadieron 8 mm de holgura frontal en los aros del pecho. Ya no se ve.
3. **Cinturón.** Es un tubo de sección constante: en tres cuartos se lee grueso
   y algo rígido.
4. **Tela.** No hay simulación: los pliegues son procedurales y no responden al
   movimiento. A esta escala funciona; en un primer plano aguantaría poco.
5. **App.** El teléfono se ve apagado. No hay captura autorizada para esta
   pieza y no se inventa interfaz.
6. **Voz.** Sin locución; solo música y efectos.
7. **Cierre del pantalón.** El tiro se cierra con anillos en gota; en el plano
   medio se adivina un bulto entre las piernas. En el plano final ya no se ve
   porque se corrigió el encuadre, pero el volumen sigue ahí.

## Qué se pide revisar

1. ¿La actuación se lee como una historia pequeña (trabaja → termina → mira el
   teléfono → sonríe a cámara) o parece una demostración técnica?
2. ¿La ropa ubica el oficio sin disfrazar al personaje?
3. ¿La luz y el set sostienen el plano, o el baño se lee vacío?
4. ¿Los cuatro planos y sus duraciones funcionan a 9 s?
5. ¿Se corrige la sisa del hombro antes de producir el resto de oficios?

Hasta que haya respuesta, no se construyen más personajes, escenas ni variantes.
