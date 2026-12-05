# P1-E vs. P1-D — comparativa técnica y creativa

Quinto prototipo frente al cuarto. Mismo argumento, mismos textos aprobados, mismas capturas, mismos seis personajes. La diferencia está en cómo se cuenta y en cómo suena.

- Fecha: 2026-12-02
- P1-D: `Servi-P1-D-Talento` — 840 frames, 28,10 s
- P1-E: `Servi-P1-E-Talento-Pro` — 810 frames, 27,10 s
- Presupuesto ejecutado en ambos: **$0.00**

## Resumen

P1-D **dice** que tu talento merece ser visto. P1-E **lo muestra**: los personajes dejan de acompañar la tarjeta y empiezan a actuar sobre la interfaz. Es el mismo mensaje con puesta en escena.

| Eje | P1-D | P1-E |
|---|---|---|
| Personajes | SVG por capas con rebote, escala y desplazamiento | Rig articulado: cabeza, brazos, manos, torso y piernas con pivotes propios |
| Actuación | Poses fijas (`idle`, `wave`, `present`, `point`) | Vocabulario de 10 poses + tracks con anticipación y seguimiento |
| Cámara | Zoom CSS y paneo por keyframes | Cámara virtual con foco, rotación y paralaje por capas |
| Profundidad | Fondos planos, halos | 3–4 planos de paralaje por acto, luz de estudio que se mueve |
| Interacción | Los personajes están al lado de los objetos | Manos sobre el formulario, el borde del perfil y las métricas |
| Música | 92 BPM, 12 compases, arpegio continuo | 110 BPM, 12 compases con intro, desarrollo, clímax y resolución; tres propuestas |
| Efectos | 6 (whoosh, tap, pop, swipe, impact, chime) | 10 con intención declarada, 24 cues clavados a gestos |
| Voz | Piper, 6 líneas | Piper, 6 líneas + lexicón de pronunciación |
| Duración | 28,10 s | 27,10 s (−1,0 s de cola muerta) |

## Lo que se conserva a propósito

1. **Los textos.** `copyTalento.ts` no se tocó. Si cambia una palabra, hay que aprobarla otra vez.
2. **Las capturas.** Los mismos diez derivados saneados, con los mismos recortes y las mismas zonas.
3. **Los seis personajes.** Mismo vestuario, misma paleta, mismos oficios. El rig es nuevo; el diseño no.
4. **La estructura en seis actos** y el orden del relato.
5. **Los archivos de P1-D.** `p1-bed.wav`, `p1-*.wav`, `ConceptoTalento.tsx` y `Character.tsx` quedaron intactos. Todo lo nuevo usa prefijo `p1e-`.

## Comparativa creativa

### Gancho

- **P1-D**: el gasfitero está de pie junto a la pregunta; el titular entra por líneas. La cámara hace un zoom lento. El personaje respira y parpadea, pero no hace nada.
- **P1-E**: Mateo ocupa el plano, abre los brazos, se toca el pecho y señala arriba mientras la pregunta se subraya palabra por palabra. La luz de estudio acompaña el gesto. Se eliminó la figura de fondo: el gancho necesita una cara, no un decorado.
- **Efecto**: en P1-D el primer segundo es una tarjeta con texto. En P1-E es alguien hablándote.

### Talento

- **P1-D**: seis tarjetas de 286 × 512, dos filas de tres, cada personaje con su oficio. Rosa saluda. Es un catálogo, y funciona como catálogo.
- **P1-E**: una sola protagonista. Rosa entra caminando, se detiene, levanta las manos y **recibe un haz de luz que nace de la palabra “visibilidad”**. Dos oficios apagados al fondo dan escala. La idea de “visibilidad” deja de ser una metáfora escrita y pasa a ser un objeto de escena.
- **Costo**: se pierden cinco oficios en pantalla; se gana una idea.

### Registro

- **P1-D**: el teléfono entra y el foco salta de zona en zona con un contorno naranja. Correcto y claro.
- **P1-E**: además, Camila entra desde la izquierda y señala con el índice cada campo. El foco, el gesto y el clic caen en el mismo frame.
- **Decisión técnica**: la mano **no** toca el cristal. En un rig frontal sin laterales, el contacto exacto es ambiguo; el pulso de contacto se movió al borde del teléfono, donde la geometría sí lo permite.

### Perfil

- **P1-D**: el perfil flota solo, con un anillo naranja y la etiqueta.
- **P1-E**: Julio entra desde el borde derecho, apoya la mano en el borde del teléfono y mira el perfil. La cámara respira (rotación de −0,7° a 0,7°) y el “04” se mueve en paralaje detrás.
- **Efecto**: el perfil deja de ser una captura y pasa a ser algo que alguien está mirando.

### Panel

- **P1-D**: el teléfono con el panel entra a la derecha; la insignia de demostración aparece arriba.
- **P1-E**: Mateo entra caminando, se planta y **señala una fila concreta** del panel. La insignia está visible desde el primer frame del acto.
- **Efecto**: la frase “gestiona tus servicios” tiene un dedo apuntando a lo que se gestiona.

### Cierre

- **P1-D**: logo, frase, botón y los seis personajes en fila con sus objetos. En la revisión se detectó que los objetos tapaban el CTA.
- **P1-E**: tres personajes se toman de las manos, Mateo levanta el brazo y no hay ni un solo objeto de oficio. El logo crece a 230 px y el sting cae exactamente cuando el botón termina de entrar.
- **Efecto**: el cierre es una despedida, no un catálogo.

## Comparativa técnica

### Animación

| Dato | P1-D | P1-E |
|---|---|---|
| Articulaciones | 6 capas fijas | 12 grupos con pivote (raíz, torso, cuello, cabeza, 2 brazos, 2 antebrazos, 2 manos, 2 piernas) |
| Poses | 4 | 10 + `withPose` para derivar |
| Interpolación | Muelles (`springProgress`) sobre transform | `poseTrack` con easing por segmento y desfase entre articulaciones |
| Vida | Respiración + parpadeo | Respiración, balanceo, micro-cabeza, parpadeo desfasado por `seed`, boca al hablar |
| Cámara | `transform: scale/translate` | `Camera` con foco, rotación y `Parallax` por profundidad |
| Determinismo | Sí | Sí: todo se calcula con `useCurrentFrame()`, sin estado ni aleatoriedad |

### Audio

| Dato | P1-D | P1-E |
|---|---|---|
| Música | 92 BPM, arpegio continuo, 1 cama | 110 BPM, 4 secciones, motivo de 3 notas, sidechain, 3 camas + comparativa |
| Loudness de la cama | — | A −16,1 · B −16,5 · C −16,7 LUFS |
| Efectos | 6 | 10 |
| Cues | 12 | 24 |
| Ducking | Por frame, 0,34 | Por frame, 0,34, ataque 0,34 s, liberación 0,5 s |
| Pronunciación | Sin lexicón | `locucion-lexicon.json` aplicado solo a la entrada del motor + auditoría |
| Master | −14,16 LUFS / −1,29 dBTP | −14,05 LUFS / −1,35 dBTP |

### Rendimiento de render

| Dato | P1-D | P1-E |
|---|---|---|
| Frames | 840 | 810 |
| Peso del MP4 | 9,67 MB | 14,30 MB |
| Bitrate de video | 2,70 Mbps | más alto: el grano, los degradados y los desenfoques cuestan bits |
| Concurrencia | 4 | 4 |

## Qué se aprendió

1. **El rebote no es actuación.** Un personaje que sube y baja se lee como tarjeta animada. Un brazo que anticipa y sigue se lee como intención.
2. **El contacto hay que ganarlo.** La mano solo toca lo que la geometría permite. Donde no se puede, se insinúa con luz o con pulso, y se dice en el documento.
3. **Los figurantes son peligrosos.** Cualquier figura detrás del brazo que actúa termina con una mano en la cara. Mejor una protagonista que un coro.
4. **La música necesita forma.** La diferencia entre “pista” y “aviso” es la estructura: entrada, desarrollo, clímax y resolución, no un loop más largo.
5. **La duración se gana quitando.** 27 s con seis actos se sienten más rápidos que 28 s con seis actos y cola.

## Recomendación

P1-E es el corte que debería revisarse primero. P1-D queda como referencia de contenido: si en P1-E se echa de menos el catálogo de oficios, la solución es una versión de 30 s con un acto 2 ampliado, no volver al rebote.

Nada de esto se publica ni se reemplaza: los cinco prototipos siguen disponibles.
