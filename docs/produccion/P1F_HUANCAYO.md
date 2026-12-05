# P1-F — «Huancayo, tu talento merece ser visto»

Fase 4.6. Sexto prototipo: la primera pieza de Servi que combina un personaje 3D real con fotos locales, capturas reales de la app y la narrativa de Huancayo. **Es una previsualización, no un export publicitario**: se revisa en Remotion Studio y no se publica.

- Maestra: `Servi-P1-F-Huancayo-3D` · 1065 frames · 35,5 s · 30 fps · 1080 × 1920.
- Escenas sueltas: `Servi-P1-F-Scene01-Huancayo` … `Servi-P1-F-Scene06-Cierre`.
- Piloto 3D aislado: `Servi-P1F-Piloto-3D` (150 frames, 5 s).
- Costo: $0.00. Sin servicios generativos, sin modelos comprados, sin Blender.

## Qué se construyó

| Pieza | Archivo | Qué hace |
|---|---|---|
| Línea de tiempo | `remotion/src/p1f/timeline.ts` | Duraciones, cortes, cámaras, locuciones, marcadores y recurso principal de cada escena. Una sola fuente de verdad. |
| Textos | `remotion/src/p1f/copy.ts` | Todo el copy de pantalla, revisable de una pasada. |
| Escenas | `remotion/src/p1f/scenes.tsx` | Las seis escenas independientes. |
| Maestra | `remotion/src/p1f/ConceptoHuancayo3D.tsx` | Monta las escenas con el barrido de banda de P1-E. |
| Audio | `remotion/src/p1f/audio.tsx` | Música de referencia + nueve locuciones con ducking por frame. |
| Personaje 3D | `remotion/src/p1f/three/Plumber.tsx` | Gasfitero procedural, poses y geometría compartida. |
| Set 3D | `remotion/src/p1f/three/Studio.tsx` | Ciclorama, banco, balón de gas, luces y niebla. |
| Interpolación | `remotion/src/p1f/three/pose.ts` | Poses, parpadeo y respiración derivados del frame. |

## Línea de tiempo

| Escena | Frames | Segundos | Locución | Recurso |
|---|---|---|---|---|
| `Scene01-Huancayo` | 0–89 | 0,00–2,97 | `huancayo` | Foto `constitucion.jpg` como postal |
| `Scene02-Personajes` | 89–228 | 2,97–7,60 | `oficios` | Piloto 3D del gasfitero |
| `Scene03-DescubreServi` | 228–381 | 7,60–12,70 | `conocer` | Capturas del cliente + rig 2D |
| `Scene04-PerfilPublico` | 381–657 | 12,70–21,90 | `espacio`, `perfil`, `aparece` | `proveedor_perfil.png` + rig 2D |
| `Scene05-PanelProveedor` | 657–876 | 21,90–29,20 | `panel` | `proveedor_panel.png` y `proveedor_estadisticas.png` |
| `Scene06-Cierre` | 876–1065 | 29,20–35,50 | `cierre`, `cta` | Logo oficial + tres rigs 2D |

Las escenas se tocan: el frame de entrada de una es el frame de salida de la anterior. La maestra mantiene la escena saliente 18 frames de más y la entrante la reemplaza con una cortina diagonal (el `ActReveal` de P1-E). No hay cortes secos, doble exposición de textos ni frames congelados.

### Cámaras

| Escena | Movimiento |
|---|---|
| 01 | Push-in de la postal 1,00 → 1,045 y deriva vertical de 12 px. |
| 02 | Dolly-in del 3D: z 3,85 → 3,50, fov 36. |
| 03 | Zoom 1,02 → 1,08 con paralaje y paneo de −20 a 16 px. |
| 04 | Zoom 1,02 → 1,06 y balanceo de −0,7° a 0,7°. |
| 05 | Zoom 1,03 → 1,08 y paneo de −30 a 22 px. |
| 06 | Zoom 1,03 → 1,00 y asentamiento vertical de 10 px. |

## Decisiones de copy

- **«puede», no «podría»**: la línea del perfil dice «Tu perfil también puede aparecer aquí». Piper pronunciaba «podrida» con «podría»; el cambio corrige sentido y pronunciación.
- **Sin promesas**: no se afirma que Servi consiga clientes, ingresos, resultados ni aprobación inmediata. La pregunta «¿Quieres que más personas conozcan tu trabajo?» es de deseo, no de resultado.
- **Sin App Store**: no se menciona Google Play ni la App Store. El CTA es «Regístrate hoy en Servi.».
- **Datos de demostración**: el panel y las estadísticas llevan la marca visible mientras se ven las cifras.
- **Sin interfaces inventadas**: las pantallas son capturas reales y saneadas. El teléfono del personaje 3D tiene la pantalla apagada.
- **Sin marcas de terceros como propias**: la foto de apertura es una postal del lugar; no se recorta una valla para hacerla pasar por Servi.

## Audio

Se mantiene el sistema de P1-E y no se rediseña el sonido todavía:

- nueve locuciones en `remotion/public/audio/voice/p1f-*.wav`, normalizadas a −16 LUFS;
- la cama musical de P1-E (`audio/music/p1e-bed.wav`, 26,18 s) se reproduce en bucle como referencia temporal y se apaga en el cierre;
- ducking calculado por frame a partir de la ventana de cada línea: el mismo frame produce siempre el mismo volumen;
- sin efectos nuevos: el diseño sonoro definitivo queda para después de aprobar las escenas.

Los avisos de solape entre `conocer`/`espacio`, `espacio`/`perfil` y `perfil`/`aparece` siguen registrados en `config/locucion-p1f.json`; no se corrigieron para no alterar el ritmo de la previsualización.

## Fotos de Huancayo

Las tres fotos están catalogadas en `docs/produccion/FOTOS_HUANCAYO.md`. **Ninguna tiene autorización de publicación.**

- `constitucion.jpg` se usa en `Scene01` como postal completa, no como fondo recortado: así se conservan la catedral, los cerros y las letras «HUANCAYO» sin ampliar la imagen cuatro veces.
- La postal lleva el rótulo «Uso interno · foto pendiente de autorización» en pantalla.
- Las copias de previsualización viven en `remotion/public/huancayo/` y están excluidas de Git; los originales siguen intactos en `storage/assets/huancayo/`.
- `calle.jpg` y `chilca.jpg` no se usan en esta versión: la primera por las vallas y matrículas, la segunda por su encuadre cuadrado y la densidad de personas.

Antes de publicar hay que resolver autor, licencia, consentimiento de las personas y desenfoque de rostros y matrículas.

## Rendimiento medido

Equipo: Intel Core i5-10300H, 15,9 GB de RAM, NVIDIA GTX 1650 4 GB (driver 32.0.16.1742), Windows.

| Prueba | Tiempo | Lectura |
|---|---|---|
| 30 frames de `Scene02` (3D) en la maestra | 42,8 s con bundling | ≈ 1,0 s/frame tras descontar el bundle |
| 30 frames de `Scene05` (2D) en la maestra | 16,9 s con bundling | ≈ 0,16 s/frame tras descontar el bundle |
| Piloto aislado, 150 frames, `--gl=angle` | 101,3 s | ≈ 0,6 s/frame |
| Piloto aislado, 20 frames, `--gl=swangle` | 32,1 s | Software, 4–5× más lento por frame |

Extrapolación para la maestra completa: 139 frames con 3D + 926 frames en 2D ≈ 5 minutos en este equipo. Es viable, pero el 3D debe seguir limitado a un plano corto: llenar 35 segundos de WebGL multiplicaría el costo por diez.

## Cómo previsualizarlo

Las fotos de previsualización no están versionadas. Antes de abrir Studio, si `remotion/public/huancayo/` está vacío, copiarlas desde `storage/`:

```powershell
New-Item -ItemType Directory -Force remotion/public/huancayo | Out-Null
Copy-Item storage/assets/huancayo/*.jpg remotion/public/huancayo/ -Force
```

```bash
cd remotion
npm run dev
```

En Remotion Studio:

1. abrir `Servi-P1-F-Huancayo-3D` para ver el corte completo con audio;
2. abrir `Servi-P1-F-Scene01-Huancayo` … `Scene06-Cierre` para revisar cada escena sola y sin locución;
3. abrir `Servi-P1F-Piloto-3D` para revisar el personaje aislado.

Still suelto:

```bash
node node_modules/@remotion/cli/remotion-cli.js still src/index.ts Servi-P1-F-Huancayo-3D salida.png --frame=520 --scale=1 --license-key=free-license --is-production=false
```

## Qué no está hecho

- No hay export MP4 publicitario. La pieza se revisa en Studio.
- No hay biblioteca de oficios 3D: solo existe el gasfitero piloto. Cerrajero, electricista, cocinera, estilista y profesional digital siguen en 2D hasta que se apruebe el estilo 3D.
- No hay autorización de las fotos de Huancayo.
- No hay diseño sonoro definitivo ni mezcla final.
- No hay publicación ni campaña activa.

## Qué se pide revisar

1. **Escala local**: ¿la apertura con la foto de la plaza y la frase «¿Eres de Huancayo…?» ubica la pieza sin prometer cobertura?
2. **Integración 3D/2D**: ¿el gasfitero 3D convive con los rigs 2D y las capturas, o se siente un cambio de lenguaje?
3. **Ritmo**: 35,5 s con seis escenas y nueve líneas. ¿Sobra o falta aire?
4. **Perfil y panel**: ¿las capturas reales se entienden con la marca de datos de demostración?
5. **Cierre**: ¿«Huancayo, tu talento merece ser visto» + «Regístrate hoy en Servi.» cierra sin prometer resultados?

Hasta que haya aprobación explícita no se construye la biblioteca de oficios ni se pule la versión final.
