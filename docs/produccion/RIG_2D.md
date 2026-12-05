# Rig 2D articulado (sistema P1-E)

Sistema de animación de personajes para Remotion que sustituye al personaje "tarjeta" de P1-D: en lugar de una figura que se desplaza y escala, cada personaje tiene articulaciones independientes, capas de vida y un vocabulario de poses reutilizable.

- Código: `remotion/src/p1e/rig.tsx`, `camera.tsx`, `audio.tsx`, `ui.tsx`, `scenes.tsx`.
- Composición de referencia: `Servi-P1-E-Talento-Pro` (1080 × 1920, 810 frames).
- Costo: $0.00. Todo es SVG y matemática determinista; no hay modelos ni assets externos.

## Por qué existe

En P1-D los personajes se movían con `translate` + `scale` y un rebote. Eso produce la sensación de "presentación estática": el personaje decora la tarjeta, no actúa. El rig de P1-E resuelve tres cosas que el rebote no puede:

1. **Anticipación y seguimiento.** El brazo arranca antes que el torso, la cabeza llega después del gesto y se corrige. Se consigue con tracks de poses desfasados por articulación, no con una sola curva.
2. **Contacto creíble.** La mano se puede posicionar sobre el teléfono, el borde del cristal o el hombro de otro personaje porque el antebrazo es un segmento aparte.
3. **Reutilización.** El mismo rig sirve para los seis oficios y para cualquier acto nuevo: se cambia la pose, no el componente.

## Anatomía del rig

`RigCharacter` dibuja un `svg` con `viewBox="0 0 400 640"`. El tamaño en píxeles se controla con `size`; el alto renderizado es `size * 1.6`.

| Grupo | Pivote | Qué mueve |
|---|---|---|
| Raíz | pies (y = 612) | `x`, `y`, `rot`, `scale`, `lift` (sombra de contacto) |
| Torso | cadera | `torso` (inclinación), respiración |
| Cuello | base del cuello | `headY` |
| Cabeza | nuca | `head` (inclinación), `headX`, `headTurn` (giro), `gazeX`, `gazeY` |
| Brazo lejano | hombro izquierdo | `armL`, `elbowL`, `handL`, `handShapeL` |
| Brazo cercano | hombro derecho | `armR`, `elbowR`, `handR`, `handShapeR` |
| Piernas | cadera | `legL`, `legR`, `kneeL`, `kneeR` |

El brazo lejano se dibuja **detrás** del torso y el cercano **delante**, lo que da profundidad sin 3D. El objeto de oficio (`prop`) cuelga de la mano cercana y se puede apagar con `prop: false`.

### Convención de ángulos

- `armL`/`armR`: apertura respecto de la vertical. `0` = colgando, `90` = horizontal, `170` = por encima de la cabeza.
- Los ángulos son **positivos hacia afuera** en ambos brazos: el espejo lo aplica `side`.
- `elbowL`/`elbowR` **suman** al ángulo del brazo (el antebrazo gira en el mismo sentido). Por eso:
  - `armR: 92, elbowR: 0` → brazo extendido horizontal (señalar).
  - `armR: 45, elbowR: 140` → mano al pecho.
  - `armR: 50, elbowR: 130` → antebrazo vertical, mano a la altura de la cabeza.
- `handShape` ("fist" | "point") se puede dar por mano (`handShapeL` / `handShapeR`) para que solo la mano que actúa extienda el índice. Si se aplica a las dos, la mano que descansa también señala: es un error visible.

### Alcance

Medido en el encuadre: con `size = 760`, un brazo a 24° coloca la mano a ~235 px del hombro; a 90° llega a ~430 px. Regla práctica: **la mano puede salir del cuadro si el brazo supera 0.55 × size de apertura y el personaje está cerca del borde**. Antes de dar por buena una pose, medir el alcance contra los márgenes.

## Vocabulario de poses

`POSE` (en `rig.tsx`) es el diccionario compartido. `withPose(nombre, extra)` aplica la pose y encima ajustes de escena.

| Pose | Uso |
|---|---|
| `rest` | Quieto, brazos junto al cuerpo. Base de casi todo. |
| `present` | Presenta con las dos manos a media altura. |
| `pointRight` | Señala a su derecha (brazo cercano), índice extendido. |
| `pointLeft` | Señala a su izquierda (brazo lejano), índice extendido. |
| `pointUpRight` | Señala arriba y a su derecha. |
| `handToChest` | Mano al pecho: "yo", "mi oficio". |
| `wave` | Saludo con la mano en alto. |
| `offerHand` | Extiende la mano a media altura, invita a pasar. |
| `cheer` | Brazos abiertos, celebración contenida. |
| `receive` | Recibe algo con las dos manos a media altura. |

`poseTrack(frames, poses, frame, easing)` interpola entre poses clave. Cada pose puede llevar cualquier campo de `RigPose`; los que no se especifican se heredan del valor por defecto del rig.

`walkCycle(frame, speed, amount)` devuelve solo piernas y rodillas; se mezcla con `rest` para caminar sin desplazar el personaje (`x` se anima aparte).

## Capas de vida

Todo se calcula por frame, sin estado, así que el render es determinista:

| Capa | Fórmula | Efecto |
|---|---|---|
| Respiración | `sin(t * 1.55)` | Sube 2,4 px el cuerpo, abre 0,7° el torso, baja 0,5° la cabeza |
| Balanceo | `sin(t * 1.1)` | 1,1 px lateral + 0,5° de rotación |
| Micro-cabeza | `sin(t * 0.83)` y `sin(t * 0.62)` | 0,8° de inclinación y 1,2 px de desplazamiento |
| Parpadeo | ciclo de 3,4 s por personaje | Cierre de ~5 frames con desfase por `seed` |
| Boca | `talk` o `mouth` | Apertura rítmica cuando habla; valor fijo cuando actúa |

`seed` desfasa respiración, balanceo y parpadeo entre personajes: dos figuras nunca respiran al mismo tiempo.

## Cámara virtual y paralaje

`Camera` no es un zoom de CSS: traslada, escala y rota la escena alrededor de un punto de foco fijo.

```tsx
<Camera zoom={1.06} x={12} y={-8} rot={0.4} focusX={500} focusY={1080}>
```

- `zoom` 1 = encuadre base 1080 × 1920.
- El foco es el punto que queda quieto al hacer zoom.
- **Regla de márgenes:** con `focusY` entre 1040 y 1120 y `zoom` > 1.05, todo lo que quede por debajo de y ≈ 1860 se sale del cuadro. Los `ground` de los personajes deben quedar ≤ 1860.
- `Parallax depth`: `1` se mueve con la cámara, `< 1` se queda atrás (fondo), `> 1` se adelanta (primer plano).
- `MovingKeyLight` es una luz de estudio que acompaña la cámara y no los personajes: cambia el modelado de la cara sin mover al actor.

Los titulares, pies y contadores **no** van dentro de `Camera`: se dibujan fijos por encima, para que el zoom nunca recorte el margen del texto.

## Cómo se compone un acto

1. Elegir el encuadre: `zoom`, `x`, `y`, `rot`, foco. Amplitud recomendada ≤ 1.09 para no cortar dispositivos ni pies.
2. Colocar los personajes con `Actor` (`size`, `x`, `ground`). `ground` = línea de piso; el alto es `size * 1.53` hacia arriba.
3. Escribir la actuación como `poseTrack` con 3–9 poses: anticipación, gesto, seguimiento, reposo.
4. Poner los objetos (teléfono, haz, tarjeta) en capas de paralaje distintas.
5. Verificar contactos: mano–objeto, pies–piso, hombro–hombro.
6. Extraer stills del MP4 final (no del Studio) antes de aprobar.

## Errores ya cometidos (evitarlos)

| Síntoma | Causa | Corrección |
|---|---|---|
| La mano descansa con el índice extendido | `handShape` global | Usar `handShapeL` / `handShapeR` |
| El objeto de oficio queda flotando o colgando hasta el piso | `prop` activo en poses de reposo o brazos altos | `prop: false` cuando no hay gesto de oficio |
| Pies rozando el borde inferior | `ground` 1900 con zoom 1.09 | Bajar a 1850 o menos |
| Manos cortadas a los lados | Pose `receive` con codos 70–90 y personaje grande | Subir el codo (>100) para cerrar el antebrazo, o reducir `size` |
| La mano tapa la cara de un figurante | Figurante detrás del brazo que actúa | Mover al figurante fuera del arco del gesto |
| El dedo entra en la pantalla del teléfono | Brazo recto hacia un objeto cercano | Aceptar contacto en el borde del cristal o separar al personaje |
| Dos titulares a medio dibujar en el corte | Falta solape entre actos | `ActReveal` con 18 frames de barrido |
| El brazo levantado cruza la visera de la gorra y la mano queda sobre la cabeza | `armR 150` + `elbowR 26` = 176°, el antebrazo gira hacia dentro | Bajar a `armR 140`, `elbowR 8`: la mano sube al costado de la cabeza |
| El haz de luz marca bordes duros sobre la cara | `blur` 30 px con 0,72 de opacidad inicial | `blur` 46 px y 0,62 de opacidad; el borde se lee como luz, no como cinta |

## Verificación

| Prueba | Cómo |
|---|---|
| Tipos | `npx tsc --noEmit` en `remotion/` |
| Rig aislado | Composición `Servi-Debug-Rig` (poses y ángulos en una sola pantalla) |
| Frames | `remotion-cli still … --frame=N` y revisión de encuadre, contacto y expresión |
| Video | `node scripts/render-video.mjs --id Servi-P1-E-Talento-Pro --normalize` |

`Servi-Debug-Rig` no se exporta al cliente: es una herramienta de revisión y puede quitarse del registro sin afectar P1-E.
