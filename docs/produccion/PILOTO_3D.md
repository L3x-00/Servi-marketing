# Piloto 3D — gasfitero de Huancayo

Fase 4.6. Primera pieza con un personaje 3D real renderizado dentro de Remotion. **No es una escena publicitaria**: es una prueba de calidad de cinco segundos para decidir si el nivel de modelado, articulación, materiales e iluminación alcanza para producirlo en serie.

- Composición: `Servi-P1F-Piloto-3D`
- Duración: 150 frames · 5 s a 30 fps
- Formato: 1080 × 1920 (vertical 9:16)
- Costo: $0.00 (sin servicios generativos, sin modelos comprados, sin Blender)

## Qué se quería comprobar

1. Que Three.js y React Three Fiber conviven con Remotion 4.0.548 sin romper el render determinista.
2. Que el equipo (i5-10300H, 16 GB, GTX 1650 de 4 GB) puede renderizar WebGL con sombras a 1080 × 1920 en un tiempo razonable.
3. Si un personaje construido por código, sin malla importada, alcanza una calidad presentable o si hace falta otra ruta.

## Arquitectura

| Archivo | Responsabilidad |
|---|---|
| `remotion/src/p1f/PilotoGasfitero.tsx` | Composición, claves de actuación, cámara, viñeta y rótulo interno. |
| `remotion/src/p1f/three/Plumber.tsx` | Personaje: jerarquía de grupos, geometría procedural, materiales y vocabulario de poses. |
| `remotion/src/p1f/three/Studio.tsx` | Set: ciclorama, piso, banco de trabajo, balón de gas, luces y niebla. |
| `remotion/src/p1f/three/pose.ts` | Interpolación de poses, parpadeo y respiración, todo derivado del frame. |

No se instaló `@react-three/drei`: no hacía falta cámara orbital, `useGLTF` ni entorno HDRI. Menos dependencias, menos superficie de licencias.

### Jerarquía del personaje

```
raíz
└─ cadera (y = 0,90)
   ├─ muslo → rodilla → pantorrilla → tobillo → bota
   ├─ torso (lathe) → peto, bolsillo, tirantes, cinturón, bolsa, llave
   │  ├─ cuello → cabeza → cráneo, mandíbula, ojos, cejas, nariz, boca, gorra
   │  └─ hombro → manga → brazo → codo → antebrazo → muñeca → mano → teléfono
```

Cada articulación es un grupo anidado con pivote propio: hombro, codo, muñeca, cadera, rodilla y tobillo. La muñeca admite una rotación extra (`handRotL`/`handRotR`) para orientar el objeto que sostiene.

### Poses

`POSE3D` define cinco poses base (`idle`, `greet`, `holdPhone`, `present`, `lookUp`, `listen`) como datos. La composición interpola entre claves con una curva de easing y añade micro-vida:

- parpadeo con pulsos deterministas en frames concretos;
- respiración de 6 mm que no despega los pies;
- saludo con oscilación de muñeca entre los frames 34 y 54.

Todo se calcula desde `useCurrentFrame()`: no hay `useFrame`, ni estado, ni azar. El mismo frame produce siempre la misma imagen, requisito para que lo que se ve en Studio sea exactamente lo que se renderiza.

### Materiales e iluminación

- Materiales `MeshStandardMaterial` con rugosidad por familia: piel 0,55–0,60; tela 0,78–0,82; cuero 0,72–0,76; metal 0,35–0,50 con metalness alto.
- Luz principal cálida desde la izquierda, relleno suave desde la derecha, contraluz ámbar detrás y un punto frontal que levanta la cara.
- Sombra direccional de 2048 × 2048 con `normalBias` para evitar el acné.
- Ciclorama cilíndrico y niebla cálida: el piso se funde con la pared y desaparece la línea de horizonte.
- Viñeta en CSS sobre el canvas, no en la escena, para que no cueste geometría.

### Detalles deliberados

- El teléfono tiene la pantalla apagada. **No se inventa ninguna interfaz**: el brief prohíbe recrear pantallas de la app.
- La gorra, el overol y el balón de gas ubican el oficio sin escribir marcas ni nombres.
- El logo de Servi no aparece ni se recrea.

## Rendimiento medido

Equipo: Intel Core i5-10300H (4 núcleos / 8 hilos), 15,9 GB de RAM, NVIDIA GTX 1650 4 GB (driver 32.0.16.1742), Intel UHD integrada, Windows.

| Prueba | Tiempo | Lectura |
|---|---|---|
| 150 frames, `--gl=angle`, 1080 × 1920, sombras 2048² | 101,3 s (incluye ~12 s de bundling) | ≈ 0,6 s por frame |
| 20 frames, `--gl=angle` | 16,7 s | ≈ 4,7 s de render tras descontar el bundle |
| 20 frames, `--gl=swangle` (software) | 32,1 s | ≈ 20 s de render tras descontar el bundle |

Conclusión: **la aceleración gráfica está activa**. Descontando el bundling, ANGLE rinde entre 4 y 5 veces más que el render por software, que es la firma de estar usando la GPU. Una escena de 5 s tarda menos de dos minutos; una master de 35 s con 3D en todas las escenas rondaría los 10–12 minutos, lo que es viable pero obliga a renderizar por tramos.

La escena tiene un solo personaje y unas 120 mallas. El cuello de botella es la resolución de sombra y el tamaño del canvas, no la cantidad de objetos.

## Licencias

| Componente | Licencia | Uso |
|---|---|---|
| Three.js 0.187.0 | MIT | Render 3D. |
| @react-three/fiber 9.8.2 | MIT | Puente React ↔ Three. |
| @remotion/three 4.0.548 | Remotion License (gratuita para uso individual/empresa pequeña) | Integración con Remotion. |
| Personaje, set y luces | Producción propia | Geometría procedural escrita en el repositorio. |

No hay GLB, texturas, HDRI ni animaciones de terceros. Por eso no hay atribución pendiente ni riesgo de licencia sobre el asset principal.

## Límites de esta versión

Es honesto decirlo antes de que alguien lo note en la revisión:

- **Estilo**: juguete de estudio, no realismo. Funciona como lenguaje propio, pero no compite con un personaje de estudio de animación.
- **Manos y gorra** son los puntos más débiles del modelo: la mano resuelve el gesto, no la anatomía; la gorra se lee como gorra de trabajo, no como gorra de béisbol.
- **Sin tela ni pelo simulados**: el overol es una superficie rígida y el pelo se insinúa con dos piezas.
- **Rostro limitado**: sonrisa, cejas, mirada y parpadeo por parámetros; no hay visemas ni labios.
- **Un solo personaje**: la biblioteca de oficios no está construida y no debe construirse sin aprobación visual.

## Cómo previsualizarlo

```bash
cd remotion
npm run dev
```

En Remotion Studio, abrir `Servi-P1F-Piloto-3D`. La escena corre sola en el timeline y se puede navegar frame a frame.

Still suelto:

```bash
node node_modules/@remotion/cli/remotion-cli.js still src/index.ts Servi-P1F-Piloto-3D salida.png --frame=100 --scale=1 --license-key=free-license --is-production=false
```

## Qué se pide aprobar

1. **Estilo general**: ¿el registro de juguete de estudio sirve para Servi o se busca otra dirección?
2. **Personaje**: ¿el gasfitero es creíble y amable sin caer en caricatura?
3. **Puesta en escena**: ¿el set, la luz y la cámara sostienen un plano de 4–6 s dentro de una pieza mayor?
4. **Inversión**: si se aprueba, el siguiente paso es la biblioteca de oficios sobre el mismo rig, la arquitectura de escenas y la integración de las fotos de Huancayo.

Hasta que haya aprobación explícita no se construyen más personajes 3D ni se pule la biblioteca completa.

## Mapa de escenas implementado (previsualización)

La locución ya está sintetizada y medida (`remotion/src/p1f/voiceTimeline.ts`, 9 líneas, 33,61 s). La maestra `Servi-P1-F-Huancayo-3D` está montada sobre estos cortes, con 35,5 s y 1065 frames. No es un export publicitario: es la previsualización que se revisa en Studio.

| Escena | Desde | Hasta | Contenido | Recurso |
|---|---|---|---|---|
| `Scene01-Huancayo` | 0,00 s | 2,97 s | «¿Eres de Huancayo y ofreces algún servicio?» | Foto `constitucion.jpg` como postal, con push-in |
| `Scene02-Personajes` | 2,97 s | 7,60 s | Oficios de la ciudad | **Piloto 3D** + rótulos de oficios |
| `Scene03-DescubreServi` | 7,60 s | 12,70 s | «¿Quieres que más personas conozcan tu trabajo?» | Capturas reales del cliente + rig 2D |
| `Scene04-PerfilPublico` | 12,70 s | 21,90 s | «Con Servi tienes un espacio…», perfil, «puede aparecer aquí» | Captura `proveedor_perfil.png` + rig 2D |
| `Scene05-PanelProveedor` | 21,90 s | 29,20 s | Panel y actividad (datos de demostración) | Capturas `proveedor_panel` y `proveedor_estadisticas` |
| `Scene06-Cierre` | 29,20 s | 35,50 s | «Huancayo, tu talento merece ser visto» + CTA | Logo + tres rigs 2D |

Cada escena está registrada como composición independiente (`Servi-P1-F-SceneNN-…`) además de la maestra. Duraciones, cortes, cámaras, locuciones y marcadores viven en `remotion/src/p1f/timeline.ts`; los textos, en `remotion/src/p1f/copy.ts`. Cambiar una escena no obliga a reconstruir las demás.

Detalle de la maestra, audio, fotos y criterios de revisión en `docs/produccion/P1F_HUANCAYO.md`.
