# Mateo — cadena de construcción

Todo se ejecuta en modo headless (`blender -b`) sobre Blender 5.2. El resultado de cada paso es un `.blend` que se puede abrir, editar a mano y volver a guardar; ningún paso depende de texturas externas.

```
build_real.py   → mateo_r01_base.blend      aísla el cuerpo realista, multires 1, 1,70 m, Z=0
chisel.py       → mateo_r03_chisel.blend    edad, oficio, asimetría (sobre la base)
materials.py    → mateo_r04_material.blend  piel, ojos, pelo; escribe hair_w y beard_w
groom.py        → mateo_r05_hair.blend      cabello, barba, cejas, pestañas como curvas
render.py       → renders_r01/*.png         estudio, cámaras y tomas
```

## Ejecutar

```powershell
$bl = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$base = "D:\servi-marketing\storage\blender\mateo"

& $bl -b "$base\mateo_r01_base.blend" -P blender\scripts\mateo\chisel.py -- --out "$base\mateo_r03_chisel.blend"
& $bl -b "$base\mateo_r03_chisel.blend" -P blender\scripts\mateo\materials.py -- --out "$base\mateo_r04_material.blend"
& $bl -b "$base\mateo_r04_material.blend" -P blender\scripts\mateo\groom.py -- --out "$base\mateo_r05_hair.blend"
& $bl -b "$base\mateo_r05_hair.blend" -P blender\scripts\mateo\render.py -- --outdir "$base\renders_r01" --shots face,face3q,profile --res 1400 1750
```

`build_real.py` solo se vuelve a ejecutar si hay que rehacer la base desde el bundle CC0; tarda más y reescribe `mateo_r01_base.blend`.

## Piezas

| Archivo | Responsabilidad |
|---|---|
| `build_real.py` | Aísla `GEO-body_male_realistic` del bundle, aplica multires nivel 1, escala a 1,700 m, centra en X/Y y apoya las suelas en Z=0. |
| `sculpt.py` | Motor de desplazamiento: `apply` (pasadas `move` / `normal` / `crease` / `scale`), `band_scale`, `z_warp`, `relax`, `shade_smooth`, `landmarks`. |
| `chisel.py` | Las pasadas concretas de Mateo: rostro, cuerpo y asimetría. Todas se anclan a los landmarks medidos, no a constantes. |
| `masks.py` | `hair()` y `beard()`: un solo campo analítico por azimut del cráneo. `write()` lo guarda como atributo de vértice. |
| `materials.py` | Piel, ojos y materiales de pelo. Llama a `masks.write()` antes de construir el shader. |
| `groom.py` | Mechones como curvas POLY con longitud métrica; lee `hair_w`/`beard_w` para la densidad y `ray_cast` para cejas y pestañas. |
| `render.py` | Encuadres calculados desde la geometría (coronilla, ojos, manos) y el estudio de `servi/studio.py`. |
| `measure.py` | Tabla de landmarks y anchos; sirve para verificar proporciones tras cambiar la base. |
| `probe_head.py` / `probe_body.py` | Renders de arcilla para comparar bases sin que el material tape los defectos. |
| `eval_head.py`, `shape.py`, `hair.py`, `build.py` | Cadena anterior (v22, base estilizada). Se conserva como referencia; no se usa. |

## Reglas que costó aprender

- `blender -b` no acepta Sculpt Mode: todo se modela desplazando vértices con campos de caída suave.
- Los sistemas de partículas crecen por tiempo, no por longitud: a los pocos segundos los mechones miden metros. Por eso el pelo son curvas.
- El engine se llama `BLENDER_EEVEE` (no `BLENDER_EEVEE_NEXT`).
- `SMOOTH_BY_ANGLE` no existe como modificador: `shade_smooth` marca `use_smooth` en todos los polígonos.
- La malla no se puede pintar por caras para el pelo: el borde sale escalonado al tamaño de la cara. Va por atributo de vértice.
- La línea de la boca no es el punto medio nariz-mentón: está a ~42 mm del mentón. Con la fórmula del punto medio, los labios quedaban sin máscara.
- Multires niveles 2 y 3 (169 k y 677 k vértices) no caben en 4 GB de VRAM.
- Una rugosidad que oscila 0,50–0,70 a escala de 1 cm no se lee como piel: se lee como manchas blancas de 5 cm, porque el reflejo del softbox cambia de tamaño. 0,545–0,615 y una escala más fina.
- Un bump con 4 mm de altura sombrea medio torso. Poro: 0,07 mm. Piel: 0,6 mm. Nada por encima de 1 mm.
- `ColorRamp` ordena los elementos por posición: si se insertan desordenados (0,238 antes de 0,236) el degradado sale con un anillo invertido. El iris se veía como una diana.
- Un mechón construido en línea recta se despega del cráneo y la coronilla lee como una seta. Hay que limitar la distancia con `closest_point_on_mesh` después de cada paso.
- Acentos: `Set-Content` en PowerShell 5.1 los rompe. Los scripts se escriben con la herramienta de archivos.
- No reusar `a` para otra cosa dentro de `main()`: `a = parse()` es el argparse y un `a = math.atan2(...)` lo pisa con un float.
- `S.lights()` crea cuatro luces nuevas cada vez. En un bucle de tomas hay que borrar las de la toma anterior o se acumulan: la décima toma recibía 40 luces y salía quemada.
- Un ruido hecho como **producto de senos** es una red regular: el borde de la barba salía con dientes de sierra cada 3 cm. Sumando senos en frecuencias no armónicas no hay periodo dominante.
- Un borde suave en el campo no basta para que el pelo deje de leerse como gorro: en la línea del pelo los mechones tienen que terminar a **alturas distintas** (unos enteros, otros a la mitad). Sin eso la silueta es un arco limpio por muy irregular que sea la máscara.
- La barba no se acorta en el borde: va rapada a una longitud y el borde lo hace la **densidad**. Acortar la última fila deja una línea pintada.
- `ColorRamp` con dos elementos en la **misma posición** (0,216) es un escalón duro y una rampa ambigua. Hay que ordenar los stops a mano al insertarlos.
- Un `move` con radio grande sobre la oreja aplasta su relieve: de frente se ve una masa grumosa. Las pasadas de oreja tienen que ser pequeñas y locales.
- El pelo crece donde hay malla: sin excluir la oreja en `masks.hair()` salen mechones sobre el hélice.
- Un corte duro de seguridad en la máscara (`if p.z < ey - 0.030`) puede ser el que deja la nuca rapada en la vista posterior. Si se cambia la línea del pelo trasera hay que bajar también ese piso.
- `matrix_world` se lee **antes** de que el depsgraph lo evalúe: recién creadas, las luces devolvían (0,0,0) y al rotarlas quedaban todas en el origen. La toma salía negra. Hay que llamar a `bpy.context.view_layer.update()` antes de leer o escribir transformaciones de objetos recién creados.
- El ciclorama tiene la pared detrás del personaje: una cámara a 180° queda fuera del plato. Para perfil y espalda hay que girar el set (pared + luces) con la cámara y usar una focal corta, o la cámara se sale del suelo y aparece una franja negra abajo.
