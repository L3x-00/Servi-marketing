# Estado actual y stack tecnológico

> Foto del proyecto al **2026-12-05**. Qué se está produciendo, con qué
> herramientas, qué se midió y qué falta. Complementa
> `docs/CONTEXTO_SISTEMA_SERVI.md`; no repite las reglas de marca.

## 1. Resumen ejecutivo

- La línea activa de producción es **P2, cartoon 3D reutilizable**.
- El piloto es un anuncio vertical de **12 s** (360 frames a 30 fps,
  1080 × 1920): un electricista repara una lámpara en una sala amueblada,
  la enciende, baja y presenta; cierra con la marca Servi.
- Costo de producción: **$0.00**. Sin Higgsfield, Flovia ni MiniMax.
- Estado: **listo para revisión humana**; no publicado, no commiteado antes de
  hoy, sin push.
- La línea realista de Mateo queda en pausa y archivada como rama cerrada.

## 2. Stack y versiones verificadas

| Componente | Versión / valor | Uso |
|---|---|---|
| Windows | 11 Home Single Language 10.0.26300 | Sistema base |
| CPU | Intel Core i5-10300H, 4 núcleos / 8 hilos | Render 2D, audio, TTS |
| RAM | 16 GB (15,9 reales) | Techo del equipo |
| GPU | NVIDIA GeForce GTX 1650, 4 GB VRAM | Render EEVEE y WebGL |
| Node.js | 24.14.0 | Scripts y Remotion |
| Python | 3.14.6 | Catálogo, utilidades, TTS |
| Blender | **5.2.5 LTS** (`C:\Program Files\Blender Foundation\Blender 5.2`) | Escena, animación y render 3D |
| Remotion | 4.0.548 | Composición y export MP4 |
| React / React DOM | 19.3.1 | Componentes de Remotion |
| Three.js | 0.187.0 | Escenas WebGL heredadas |
| TypeScript | 5.9.3 | Tipado del proyecto Remotion |
| FFmpeg / FFprobe | winget | Codificación, normalización y QA |
| numpy | 2.4.6 | Análisis de frames (luminancia) |
| onnxruntime / Piper | 1.32.0 / 1.8.0 | Voz local (no usada en P2) |

Notas de vigencia:

- `docs/produccion/HARDWARE.md` (auditoría 2026-12-02) decía que Blender no
  estaba instalado. **Ya está instalado** (5.2.5 LTS) y es la herramienta
  principal de la línea cartoon.
- No hay `torch` ni modelos de video/imagen locales; la GTX 1650 de 4 GB no
  alcanza para generación local. Por eso el 3D se modela y anima a mano.
- Node 24 es obligatorio para Remotion 4.0.548.

## 3. Biblioteca 3D

### Packs incorporados

Los tres packs de Quaternius se descargaron el **2026-12-04** y declaran
**CC0 1.0 Universal**: uso comercial, modificación y redistribución sin
atribución obligatoria.

| Pack | Uso | Estado | Registro |
|---|---|---|---|
| Modular Men | Personaje `Worker` (casco + chaleco) | `approved` | `library/items/cc0-quaternius-modular-men.json` |
| House Interior | 123 piezas de mobiliario y decoración | `approved` | `library/items/cc0-quaternius-house-interior.json` |
| Animated Characters | Figurantes y futuras profesiones | `preview` | `library/items/cc0-quaternius-animated-characters.json` |

### Dónde viven

| Ruta | Contenido | Git |
|---|---|---|
| `storage/library/quaternius/` | Packs descomprimidos (≈ 527,5 MB) | No |
| `storage/library/_incoming/quaternius/` | ZIP originales | No |
| `library/items/*.json` | Manifiestos y licencias | Sí |
| `library/catalog.json` | Índice de 11 recursos | Sí |

El catálogo completo tiene **11 recursos**: 3 de Quaternius, 7 personajes de
Blender Studio (CC BY 4.0) y la malla base MPFB2 (CC0). Los estados posibles son
`approved`, `preview`, `reference` y `rejected`.

Verificación:

```powershell
python blender\scripts\library_index.py --verify
# 11 recursos, 0 errores
```

### Personaje elegido

`modular-men/Individual Characters/Blends/Worker.blend`:

- 1,84 m de alto, 3.088 triángulos, 11 materiales.
- 62 huesos, 24 acciones de librería.
- Casco y chaleco naranja; piernas IK (`LowerLeg.L/R` → `Foot.L/R`, pole
  `PT.L/R`), brazos FK con huesos de dedos.
- Se usa **solo el personaje**: no se modela anatomía, cara, pelo ni esqueleto.
  La adaptación es de color y del destornillador.

## 4. Pipeline de producción P2

```
Quaternius (CC0)
   │
   ├─ build_scene.py  → sala modular + personaje + materiales + luces
   │                    (storage/blender/p2/p2_scene.blend)
   ├─ anim.py         → poses, cámaras, marcadores, lámpara, props
   │                    (storage/blender/p2/p2_anim.blend)
   ├─ render.py       → 360 PNG 1080 × 1920
   │                    (storage/blender/p2/frames/)
   └─ Remotion        → rótulos, destello, cierre, audio, MP4
                        (storage/blender/p2/p2_remotion.mp4)
```

### Reconstrucción completa

```powershell
$bl = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$base = "D:\servi-marketing\storage\blender\p2"

# 1. Sala + personaje + materiales + luces
& $bl -b -P blender\scripts\p2\build_scene.py -- --out "$base\p2_scene.blend"

# 2. Poses, cámaras, marcadores, lámpara y props
& $bl -b -P blender\scripts\p2\anim.py -- --blend "$base\p2_scene.blend" --save --out "$base\p2_anim.blend"

# 3. Secuencia (1080 × 1920, 16 muestras)
& $bl -b -P blender\scripts\p2\render.py -- --blend "$base\p2_anim.blend" --out "$base\frames" --start 1 --end 360 --res 1080 --samples 16

# 4. Copiar a Remotion y montar
robocopy "$base\frames" remotion\public\p2\frames *.png /NFL /NDL /NJH /NJS /NP
cd remotion
npx remotion render src/index.ts Servi-P2-Cartoon-Electricista "$base\p2_remotion.mp4" --codec=h264 --crf=18
```

`render.py` usa `use_overwrite = False`: si el render se corta, se relanza y
continúa desde el primer frame faltante.

### Decisiones técnicas

| Tema | Decisión | Motivo |
|---|---|---|
| Escala | `ESC = 0.5` para el pack de interior | El pack está a escala de casa; así el personaje de 1,84 m queda coherente |
| Actuación | Claves propias, no clips de librería | Estilo cartoon expresivo, poses claras y algo exageradas |
| Brazos | IK analítico de dos huesos (`Rig.arms`) | La mano llega al objetivo sin tocar el rig original |
| Piernas | IK del propio rig | Bajada de escalerilla estable |
| Cortes | Marcadores de timeline + 4 cámaras | Reordenar planos sin rehacer la actuación |
| Render | EEVEE, AgX, 16 muestras TAA | Equilibrio calidad/tiempo en 4 GB de VRAM |
| Montaje | `<Img>` bloqueante en Remotion | Sin WebGL ni códec de video dentro de Remotion |
| Logo | Solo el isotipo oficial en el cierre | El nombre se compone en tipografía; el logo no se recrea |

### Rig y poses

- Poses disponibles: `pose_work`, `pose_recoil`, `pose_proud`, `pose_crouch`,
  `pose_step`, `pose_land`, `pose_stand`, `pose_present`, `pose_thumbs`.
- La cabeza usa *bends* de pitch/yaw, nunca `aim`.
- `Root` y `Foot` son objetivos IK; la escalerilla de tres peldaños deja el pie
  a 0,745 m y el `Root` sube a esa altura.
- El destornillador es un prop emparentado a `Wrist.R`.

### Lámpara

Tres estados animados:

1. Pantalla exterior en tono cálido medio (apagada se lee gris).
2. Emisión de la pantalla: 0 → 2,4 entre frames 78 y 101.
3. Emisión del vidrio del bulbo: 0 → 14 en el mismo tramo.

La sala gana luz en techo, ventana, relleno y mundo. Verificación numérica sobre
el render final: luminancia media **141,5** en frame 75 (apagada) y **162,9** en
frame 100 (encendida). El escalón se lee sin rótulo.

## 5. Estructura de la pieza

| Frames | Plano | Contenido |
|---|---|---|
| 0–72 | A · abierto | Sala completa, lámpara apagada. Rótulo «Cada trabajo tiene su detalle» |
| 72–131 | B · medio | Repara la pantalla, parpadeo y encendido; la sala se calienta |
| 131–201 | C · medio | Baja de la escalerilla y aterriza |
| 201–360 | D · abierto | Se gira, presenta la lámpara encendida; cierre de marca y logo |

Los cortes deben coincidir en dos sitios: los marcadores de `anim.py` y
`P2_CUTS` / `P2_BEATS` en `remotion/src/p2/timeline.ts`.

### Textos y datos

| Texto | Origen | Afirma |
|---|---|---|
| «Cada trabajo tiene su detalle» | Frase de tono usada en P1-G | Nada comercial |
| «Tu talento merece ser visto» | Aprobada en fase 4.6 (`remotion/src/p1f/copy.ts`) | Nada comercial |
| «Servi · Junín» | Ámbito autorizado | Solo mercado |
| «Disponible en Google Play» | Función publicable | Sin enlace ni promesa |

No hay teléfono, WhatsApp, dirección, precio ni captura de la app. La fila
comercial existe apagada: `P2_COMMERCIAL` con todos los campos en `null`.

## 6. Composiciones Remotion

Registradas en `remotion/src/Root.tsx`:

- `Servi-Reel-9x16` (prueba técnica)
- `Servi-P1-A-Indice`, `Servi-P1-B-Ruta`, `Servi-P1-C-Vitrina`,
  `Servi-P1-D-Talento`, `Servi-P1-E-Talento-Pro`
- `Servi-Debug-Rig`
- `Servi-P1F-Piloto-3D`, `Servi-P1-F-Huancayo-3D`
- `Servi-P1G-Mateo-Piloto` (rama realista en pausa)
- `Servi-P2-Cartoon-Electricista` (línea activa)

La composición P2 expone cuatro interruptores en `defaultProps`:

| Prop | Para qué |
|---|---|
| `showCopy` | Apaga rótulos y cierre para ver el 3D limpio |
| `showSlate` | Rótulo interno de revisión |
| `showGuides` | Zonas seguras de plataforma (top 220, bottom 320) |
| `commercial` | WhatsApp, teléfono, ubicación y CTA; vacío por defecto |

## 7. Artefactos del piloto

| Archivo | Contenido |
|---|---|
| `storage/blender/p2/p2_remotion.mp4` | Pieza final: 12,01 s, 1080 × 1920, 30 fps, h264 + aac (7,0 MB) |
| `storage/blender/p2/p2_cartoon_1080.mp4` | Solo 3D, misma secuencia (5,0 MB) |
| `storage/blender/p2/frames/` | 360 PNG 1080 × 1920 |
| `storage/blender/p2/p2_anim.blend` | Escena animada editable |
| `storage/blender/p2/p2_scene.blend` | Solo set, para reutilizar la sala |
| `storage/blender/p2/sheet_final2.png` | Hoja de contacto de la pieza montada |
| `storage/blender/p2/sheet_check.png` | Cuatro fotogramas clave |

Ninguno de estos binarios se versiona; se regeneran con los comandos del
apartado 4.

## 8. Rendimiento medido

| Tarea | Equipo | Tiempo |
|---|---|---|
| Secuencia completa P2 (360 frames, 1080 × 1920, 16 muestras) | GTX 1650, 4 GB | 15–25 min |
| Preview de control (540 × 960, 8 muestras) | GTX 1650 | ≈ 142 s |
| Render Remotion de 360 frames | CPU + PNG en disco | minutos |
| `tsc --noEmit` del proyecto Remotion | i5-10300H | sin errores |

Blender headless puede salir con código 1 aunque termine bien: la señal válida
es la línea `@@RENDERED@@` / `@@SAVED@@` en la salida.

## 9. Qué está hecho, pendiente y bloqueado

Hecho:

- Biblioteca 3D catalogada y verificada (11 recursos, 0 errores).
- Personaje adaptado, sala modular y 12 s de animación con cuatro planos.
- Escena Blender editable y composición Remotion independiente.
- MP4 final con rótulos, cierre y audio.
- Documentación de producción y de reutilización.

Pendiente de revisión humana:

1. ¿La actuación se lee sin explicación: repara, enciende, baja y presenta?
2. ¿El gesto final comunica «quedó listo» o parece un saludo?
3. ¿El plano A aporta o conviene abrir más cerca del personaje?
4. ¿El cierre entra demasiado pronto (frame 246)?
5. ¿La paleta cartoon representa a Servi?

Bloqueado por autorización o licencia:

- Fotos reales de Huancayo sin autorización de uso público.
- Datos comerciales (WhatsApp, teléfono, ubicación) sin autorizar.
- Música definitiva sin licencia propia (la cama actual es del proyecto).
- Mateo (línea realista) esperando respuestas de revisión; no bloquea cartoon.

## 10. Próximos pasos

1. Cerrar la revisión del piloto con las cinco preguntas del apartado 9.
2. Aplicar ajustes de actuación/encuadre si la revisión los pide.
3. Convertir P2 en una campaña real: `campaigns/YYYY-MM-DD_reel_<slug>/` con
   `facts.md`, `assets.csv` y `campaign.yaml`.
4. Reutilizar la línea cartoon: otro oficio (cambiar mallas y colores),
   otro set (mismas 123 piezas) u otra animación (poses son funciones puras).
5. Resolver música con licencia y subtítulos antes de publicar.
6. Publicación manual, solo con aprobación final de Alex.

## 11. Reutilización de la línea cartoon

- **Otro oficio**: en Modular Men hay 10 personajes (`Farmer`, `Suit`,
  `Casual`, `Swat`…). Se cambia el conjunto de mallas visible y se recolorean
  materiales; el rig y las poses no cambian.
- **Otro set**: las piezas de House Interior se importan por nombre
  (`Couch_Large1`, `Bookshelf`, `Houseplant_3`…). Cocina, baño y dormitorio usan
  las mismas piezas.
- **Otra animación**: las poses son funciones puras sobre el rig; se pueden
  combinar en una secuencia nueva sin volver a modelar.
- **Otro formato**: se cambia la cámara y el encuadre; el render sigue siendo
  PNG por frame, así que 1:1 y 16:9 no requieren rehacer el montaje.

La guía completa está en `docs/produccion/P2_CARTOON_PILOTO.md` y la sección 9
de `docs/produccion/BIBLIOTECA_3D.md`.

## 12. Límites conocidos del piloto

- El plano A deja bastante techo: es el plano más débil.
- La pantalla de la lámpara es un disco simple; de cerca se nota el low-poly.
- La cara es la del pack: sin expresiones faciales ni visemas.
- No hay locución porque no hay voz aprobada.
- La ropa se recolorea, no se modela; un uniforme con logo requiere prenda
  aparte.
- La línea cartoon no sustituye el estilo de `docs/MARCA_SERVI.md`; es una línea
  exploratoria. Cualquier uso público requiere revisión de marca.
