# P1-E — paquete de revisión visual y auditiva

Corte listo para revisar. **No está aprobado y no se publicó.** Esta es la parada previa al pilotaje 3D y a la integración de nuevos motores de voz.

## Qué escuchar

| # | Archivo | Qué es | Duración |
|---|---|---|---:|
| 1 | `remotion/public/audio/music/p1e-comparison.wav` | Las tres propuestas musicales en un solo archivo: A, B y C, con microfundido | 23,30 s |
| 2 | `remotion/public/audio/music/p1e-bed-a.wav` | A · Pulso comercial (la elegida para el corte) | 26,18 s |
| 3 | `remotion/public/audio/music/p1e-bed-b.wav` | B · Electro cálido | 26,18 s |
| 4 | `remotion/public/audio/music/p1e-bed-c.wav` | C · Orgánica | 26,18 s |

Orden sugerido: primero la comparativa completa, después la que haya gustado, después el corte final con esa cama.

Para cambiar la música del corte se reemplaza `p1e-bed.wav` por la propuesta elegida (renombrada) o se pasa `music` a `P1EAudio` en `remotion/src/p1e/ConceptoTalentoPro.tsx`. No hay que tocar la locución ni los efectos.

## Qué mirar

| Archivo | Qué es |
|---|---|
| `storage/exports/2026/12/2026-07-19_captacion-general-proveedores-junin/Servi-P1-E-Talento-Pro.mp4` | Corte final, 1080 × 1920, 27,10 s, −14 LUFS |
| `storage/exports/2026/12/2026-07-19_captacion-general-proveedores-junin/Servi-P1-D-Talento.mp4` | Versión anterior, para comparar |

Puntos de control (segundos): 0,6 · 2,6 · 3,3 · 5,8 · 7,7 · 9,6 · 11,5 · 13,2 · 15,0 · 17,0 · 18,6 · 20,6 · 22,4 · 24,2 · 26,6.

## Qué se corrigió en esta ronda

1. El gancho quedó sin figurante detrás: la mano de Mateo ya no cae sobre otra persona.
2. Solo la mano que actúa extiende el índice.
3. Los objetos de oficio no cuelgan hasta el piso en el acto 2.
4. El haz de luz tiene borde suave (46 px de desenfoque) y ya no cruza la cara como una cinta.
5. El carpintero del fondo se corrió a la izquierda: la mano de Rosa no le tapa la cara.
6. En el cierre, Mateo levanta el puño al costado de la cabeza, no sobre la visera.
7. La sombra de giro de la cabeza es un degradado, sin borde duro en medio de la cara.
8. El grano de película se dibuja con SVG (regla de Remotion), no con `background-image`.

## Qué decidir

1. **Música**: A, B o C. La recomendación técnica es A por pulso y claridad bajo la voz.
2. **Acto 2**: se pierden cinco oficios del catálogo de P1-D y se gana una idea (la luz sobre el oficio). ¿Se acepta o se quiere una versión de 30 s con catálogo?
3. **Cierre**: trío de tres personajes en lugar de seis. ¿Alcanza?
4. **Duración**: 27,10 s. ¿Se recorta a 25 s o se mantiene?
5. **Voz**: se mantiene Piper. El lexicón corrige “Servi” y “Junín” sin ensuciar el texto en pantalla.

## Lo que no se toca sin autorización

- No se publica nada.
- No se reemplaza P1-D.
- No se generan variantes pagadas.
- No se cambia el logo.
- No se agregan funciones no activas ni promesas de resultados.

Después de esta revisión se decide si se avanza al pilotaje 3D y a la prueba de nuevos motores de voz.
