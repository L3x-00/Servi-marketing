# Hoja de personaje del electricista

Estado: **hoja generada y entregada para aprobación (2026-12-08)** · Autoridad:
Alex · Documento de producción.

La hoja de personaje es la referencia única del electricista Servi para
cualquier pieza futura: muestra el modelo aprobado completo, sus detalles, sus
expresiones y su rango de actuación. No rediseña al personaje ni produce arte
nuevo: **renderiza el AnimKit existente veinte veces** y lo ordena en una sola
lámina horizontal de 3840 × 2160 px.

## Archivo entregado

| Ruta | Contenido |
|---|---|
| `storage/blender/characters/electricista/approval/character_sheet_final.png` | Hoja final, 3840 × 2160 px, PNG |

`storage/` está excluido de Git (`.gitignore`): la imagen se entrega como
archivo de aprobación y no se versiona. Lo que sí se versiona es el código que
la produce y este documento.

## Origen: un solo modelo

| Dato | Valor |
|---|---|
| Fuente | `storage/library/quaternius/modular-men/variants/Servi-Electricista-AnimKit.blend` |
| Cadena | Worker Quaternius (CC0) → cartoon 4.6.4 → AnimKit 4.7 |
| Rig | 62 huesos; piezas de rostro `SRVC_*` / `SRVE_*` (`servi.expressions`) |
| Master intacto | `Servi-Electricista-Cartoon.blend` no se abre en modo escritura ni se sobrescribe |
| Retoque generativo | Ninguno: no hay sd-cli, ni DreamShaper, ni APIs pagadas |

Las veinte celdas salen de la misma geometría con el mismo material. La
consistencia de proporciones, cara, ropa y colores es por construcción, no por
prompt.

## Contenido de la lámina

**Fila 1 — Vistas generales (6, retrato 610 × 950).** Pose idle simétrica con
los pies en el piso, misma escala en las seis: frontal, tres cuartos izquierdo,
perfil izquierdo, posterior, perfil derecho, tres cuartos derecho.

**Fila 2 — Detalles (5, apaisado 736 × 400).** Primer plano del rostro, rostro
de perfil, manos abiertas, manos con herramienta y vestuario con accesorios.

**Fila 3 — Expresiones y actuación (9, 405 × 400).** Expresión natural,
sonrisa amigable, sorpresa, concentración, preocupación, boca abierta
(hablando), boca cerrada, pose de saludo y pose de satisfacción. Los siete
retratos comparten una única cobertura de cámara, así que la cabeza tiene el
mismo tamaño en todos; las dos poses de cuerpo entero comparten su propia
escala.

Las etiquetas están en español, en tipografía del sistema (Segoe UI) y se
ajustan solas para no desbordar la celda.

## Técnica

| Decisión | Motivo |
|---|---|
| Blender 5.2.5 + EEVEE, 96 muestras | Encaja con el equipo (GTX 1650) y con el resto del pipeline; ~1 s por celda |
| `Khronos PBR Neutral` como transformada de vista | Elegido tras comparar AgX Punchy y Standard: conserva el naranja del chaleco sin quemar la piel |
| Cove circular (piso → pared sin arista) | La vista posterior necesita fondo completo; un ciclorama de un solo lado dejaría el borde en cuadro |
| Cuatro luces de área suaves | Luz de estudio, sombras blandas, materiales mate |
| Encuadre por proyección (`fit_cov`) | Mide los vértices reales del personaje y corrige la cobertura en pantalla; sustituye al ajuste por caja envolvente, que divergía en encuadres descentrados |
| Composición con PIL | La lámina, tipografías y sombras de tarjeta se arman fuera de Blender, en `character_sheet_compose.py` |

Los scripts no guardan el `.blend`: trabajan sobre la escena abierta en modo
batch y salen sin escribir. El AnimKit y el master quedan intactos.

## Cómo regenerarla

Desde la raíz del repo (PowerShell):

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b `
    "storage\library\quaternius\modular-men\variants\Servi-Electricista-AnimKit.blend" `
    -P blender\scripts\character_sheet.py -- --out storage\qa\hoja-personaje\cells --samples 96

python blender\scripts\character_sheet_compose.py `
    --cells storage\qa\hoja-personaje\cells `
    --out storage\blender\characters\electricista\approval\character_sheet_final.png
```

`character_sheet.py` acepta además `--test` (una vista general y los cinco
detalles, para revisar encuadre rápido), `--samples N`, `--view` y `--look`.
Produce `cells.json` con el orden, las etiquetas y los tamaños de cada celda,
que es lo que consume el compositor. Salida de trabajo en `storage/qa/`,
excluida de Git.

## Decisiones y límites honestos

- **Herramienta de la celda 10**: el prop del AnimKit (`AK.add_screwdriver`)
  deja el vástago separado del mango y en primer plano se lee roto. La hoja usa
  una pieza de apoyo de una sola malla construida por el propio script
  (`build_tool`), emparentada a `Wrist.R`. `blender/scripts/servi/animakit.py`
  no se modificó.
- **Manos**: son las manoplas de bajo poligonaje del modelo aprobado. El agarre
  se lee a escala de hoja, no en macro; forzar más el puño deforma la palma.
- **Banda oscura de la nuca** en la vista posterior: es el pelo del propio
  modelo. No se retocó.
- **Boca**: la «boca» visible del diseño es `SRVC_Smile` (el bigote). Los
  estados de boca abierta/cerrada usan las piezas de `servi.expressions`, con
  la escala y el encuadre de la fila, no el preset de primer plano extremo.
- **Poses**: saludo y satisfacción se encuadran a cuerpo entero; por eso se ven
  más pequeños que los retratos de la misma fila. Es intencional: muestran el
  rango completo del cuerpo y la escala se comparte entre ambas.

## Integridad

- No se modificó `Servi-Electricista-Cartoon.blend` ni el AnimKit.
- No se consumieron créditos ni APIs pagadas; costo $0.00.
- No se publicó ni subió ninguna imagen.
- La aprobación de la hoja es el paso previo a cualquier pieza de campaña; nada
  avanza sin ella.
