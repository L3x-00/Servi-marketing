# Animación avanzada y personajes 3D

Investigación para subir el nivel de animación sin salir de la arquitectura actual (Remotion + React) y sin presupuesto.

## Diagnóstico: por qué el corte se siente estático

El problema tiene dos causas independientes y conviene no confundirlas.

**1. Diseño de movimiento, no tecnología.** En P1-D la animación es, en su mayoría, entrada y salida: cada elemento aparece con un resorte, se queda quieto y desaparece con una cortina. Falta lo que en animación se llama *movimiento secundario*:

| Ausencia | Efecto perceptual |
|---|---|
| Nada se mueve mientras nadie habla de eso | El cuadro "se congela" entre beats. |
| Sin cámara | No hay profundidad ni intención; todo ocurre en un plano. |
| Easing uniforme | Todo entra igual de rápido; no hay acentos. |
| Sin solapamiento de acciones | Los cortes se sienten como diapositivas. |
| Sin micro-vida (respiración, parpadeo, deriva) | Los personajes parecen recortes. |
| Sin reacción al audio | La imagen y la música van por carriles separados. |

Esto se corrige **sin 3D y sin instalar nada**: cámara virtual sobre el contenedor, parallax por capas, movimiento continuo de fondo, solapes de 6–10 frames entre acciones, y curvas distintas por tipo de elemento.

**2. Fidelidad del personaje.** Los SVG actuales son funcionales pero planos. Ahí sí hay un salto tecnológico posible: rigging 2D serio o modelos 3D reales.

## Las tres rutas posibles

| Ruta | Qué es | Costo | Esfuerzo | Riesgo | Veredicto |
|---|---|---|---|---|---|
| **A. Rig 2D avanzado** | Mejorar los SVG: pivotes, huesos, IK simple, biblioteca de poses, ciclos de caminata, visemas | $0 | Medio | Bajo | **Primera etapa.** |
| **B. 3D en navegador** | Three.js + React Three Fiber dentro de Remotion, con GLB articulados | $0 (licencias permisivas) | Alto | Medio (VRAM, tiempos) | **Segunda etapa, una escena piloto.** |
| **C. 3D generado por IA** | Imagen "3D" o malla generada por proveedor | Pago | Bajo | Alto (licencia, consistencia) | **Descartada para $0.** |

La ruta C no es una alternativa a B: son cosas distintas. Una imagen que *aparenta* 3D no se puede animar como un modelo.

### Imagen que aparenta 3D vs. modelo 3D animable

| | Imagen "3D" (render o IA) | Modelo 3D real (GLB) |
|---|---|---|
| Qué es | Píxeles con sombreado volumétrico | Malla + esqueleto + materiales |
| Se puede rotar | No | Sí |
| Se puede articular | No (o con recortes tipo marioneta) | Sí, por huesos |
| Iluminación | Fija en la imagen | Dinámica, responde a luces |
| Cámara | Falsa (zoom/parallax) | Real, con perspectiva |
| Consistencia entre tomas | Difícil | Total, es el mismo asset |
| Licencia | La del generador | La del modelo y sus texturas |
| Costo | Por imagen | $0 si el modelo es CC0 y lo articulás vos |

Para un anuncio donde el personaje saluda, señala y presenta, la diferencia se nota. Para un plano fijo, la imagen alcanza.

## Ruta B: 3D dentro de Remotion

### Compatibilidad verificada

| Paquete | Versión | Requisito | Estado en el proyecto |
|---|---|---|---|
| `@remotion/three` | 4.0.548 | `remotion@4.0.548`, `three>=0.137`, `@react-three/fiber>=8`, React ≥16.8 | **Compatible con la versión instalada.** |
| `three` | 0.187.0 | — | **Instalado y en uso.** |
| `@react-three/fiber` | 9.8.2 | React `>=19 <19.4` | Tenemos React 19.3.1: **entra**. |
| `@react-three/drei` | última | R3F 9 | Opcional (cámara, `useGLTF`, entorno). |

Conclusión: **no hace falta actualizar Remotion**. Sumar 3D es agregar tres dependencias, no migrar.

### Cómo se anima (y por qué es determinista)

`<ThreeCanvas>` fuerza `frameloop: 'never'` durante el render: la escena no se redibuja sola. Toda la animación se declara con `useCurrentFrame()`, igual que el resto del proyecto. Para animaciones esqueléticas importadas hay que avanzar el `AnimationMixer` a un **tiempo absoluto** (`mixer.setTime(frame / fps)`), nunca acumulando deltas: si se acumula, un *seek* hacia atrás en Remotion Studio devuelve un frame incorrecto.

Ese es el único cambio de disciplina real respecto de la documentación común de Three.js, que usa `useFrame()`.

### Rendimiento en este equipo

| Situación | Expectativa |
|---|---|
| `--gl=angle` (GPU) con escena simple (1–2 personajes, sin sombras dinámicas) | Uso normal; el render de 840 frames debería medirse en decenas de minutos, no horas. **Medido: ver abajo.** |
| Sin flag, con SwiftShader (software) | 5–20× más lento. Inviable para iterar. **Medido: ~4–5× más lento que ANGLE.** |
| Renders largos con `angle` | Fuga de memoria conocida en Remotion 4: conviene partir el render en tramos. |

Regla práctica: la escena 3D no debe ocupar todo el video. Un plano de 4–6 segundos con 3D real, rodeado de 2D excelente, da la sensación de producción alta sin pagar el costo de 24 segundos de WebGL.

### Blender

Blender es la herramienta correcta para **modelar y articular**, no para renderizar el anuncio. Flujo propuesto:

1. Modelar o adaptar un personaje estilizado de biblioteca (baja poligonización, estilo juguete/clay).
2. Articular con un esqueleto simple (16–24 huesos alcanzan para saludo, señalar y presentar).
3. Exportar **GLB** con la animación horneada o con clips nombrados.
4. Consumir el GLB en R3F con `useGLTF` y reproducir clips por frame.

Blender es GPL: los modelos y renders que produce son del proyecto, sin obligación sobre el resto del sistema. **No está instalado** (requiere autorización; ~400 MB de descarga, funciona bien con 4 GB de VRAM para mallas de baja poligonización).

Alternativa sin Blender: modelar por código con primitivas de Three.js (cilindros, esferas, cápsulas) y animar por transformaciones. Es lo que ya hace `Character.tsx` en 2D, llevado a volumen. Menos expresivo, cero instalación, determinista.

### Fuentes de modelos con licencia comercial

| Fuente | Licencia | Notas |
|---|---|---|
| Kenney | CC0 | Assets de juego, estilo low-poly; muchos packs humanos. |
| Quaternius | CC0 | Personajes animados low-poly con clips incluidos. **La opción más directa para un piloto.** |
| Poly Haven | CC0 | HDRI, materiales y algunos modelos; útil para iluminación. |
| Blender Studio | CC-BY / CC0 según asset | Requiere atribución en los CC-BY. |
| Khronos glTF Sample Assets | Varía por modelo | Referencia técnica y de validación. |
| Mixamo (Adobe) | Gratis, uso comercial permitido | Animaciones y personajes humanos; **no se puede redistribuir el asset suelto** y requiere cuenta Adobe. Verificar términos al momento de descargar. |
| Sketchfab (filtro CC0) | CC0 | Calidad despareja; revisar autoría. |

Criterio: **nada entra al proyecto sin registrar autor, licencia, URL y fecha en `docs/produccion/GOBIERNO_DE_ASSETS.md`**.

## Ruta A: qué mejorar en los personajes 2D mientras tanto

Aplicando el método de rigging 2D (skill `2d-character-rig-animation`), el salto se consigue con:

1. **Jerarquía real**: cadera → torso → cuello → cabeza; hombro → brazo → antebrazo → mano. Hoy hay transformaciones sueltas.
2. **Pivotes correctos**: el antebrazo rota en el codo, no en el centro del brazo.
3. **Biblioteca de poses**: idle, escucha, saluda, señala, presenta, celebra. Cada pose como datos, no como código repetido.
4. **Ciclos**: respiración de 3–4 s desfasada por personaje (nunca sincronizada), parpadeo con distribución irregular.
5. **Solapamiento y arrastre**: la cabeza llega 2–4 frames después del torso; la mano, 3 frames después del brazo.
6. **Visemas**: 4 formas de boca (cerrada, semi, abierta, redonda) alcanzan para lectura emocional sin lip-sync.

Esto es lo que hace que un personaje plano se sienta vivo. Es más barato que el 3D y se nota más por segundo invertido.

## Recomendación

| Etapa | Alcance | Resultado esperado |
|---|---|---|
| 1 | Rig 2D + biblioteca de poses + micro-vida + cámara virtual y parallax | El corte deja de sentirse estático sin cambiar de tecnología. |
| 2 | Piloto 3D: una escena de 4–6 s con un GLB CC0 articulado en R3F | Validar rendimiento real y calidad antes de comprometer el resto. |
| 3 | Biblioteca de 3–6 personajes 3D coherentes (mismo estilo, misma escala) | Solo si el piloto convence y hay presupuesto de horas. |
| 4 | 3D generado por IA | Solo con autorización expresa y costo aceptado; hoy descartado. |

No conviene empezar por la etapa 3: sin el piloto no hay dato de rendimiento, y sin la etapa 1 el 3D hereda la misma dirección de movimiento pobre.

## Estado implementado (fase 4.6)

La ruta B ya tiene su primer piloto: `Servi-P1F-Piloto-3D`, un gasfitero estilizado construido **por código**, sin GLB ni Blender.

| Decisión | Motivo |
|---|---|
| Geometría procedural en lugar de GLB | Evita descargas, licencias y binarios; el asset queda versionado como código. |
| Poses como datos + interpolación por frame | Determinismo total y reutilización entre personajes. |
| Sin `@react-three/drei` | No hacía falta cámara orbital, `useGLTF` ni HDRI; menos dependencias. |
| Ciclorama + niebla en vez de HDRI | Iluminación propia, sin texturas de terceros. |

Rendimiento medido en el equipo del proyecto (i5-10300H, 16 GB, GTX 1650 4 GB):

| Prueba | Tiempo | Lectura |
|---|---|---|
| 150 frames, 1080 × 1920, sombras 2048², `--gl=angle` | 101,3 s (con bundling) | ≈ 0,6 s/frame |
| 20 frames, `--gl=angle` | 16,7 s | GPU activa |
| 20 frames, `--gl=swangle` | 32,1 s | Software, ~4–5× más lento por frame |

Conclusión: el 3D en navegador es viable para planos cortos, no para llenar 30 segundos. La master debe alternar 3D con 2D y capturas reales.

Detalle técnico, límites y criterios de aprobación en `docs/produccion/PILOTO_3D.md`.
