# Biblioteca 3D de Servi

Sistema para reutilizar personajes, props, escenarios y materiales en varias
campañas sin volver a modelar desde cero.

## 1. Principios

1. **Licencia primero**: ninguna malla entra sin licencia escrita y enlazable.
2. **Metadatos versionados, binarios fuera de Git**: el repositorio guarda
   fichas JSON; los `.blend`, texturas y renders viven en `storage/library/`.
3. **Una ficha por recurso**: el crédito y la licencia viajan con el archivo.
4. **Reutilizar antes que modelar**: si un recurso cubre el 80 % del requisito,
   se adapta; solo se modela lo que falta.
5. **Nada se publica sin aprobación**: `approved` es un estado explícito.

## 2. Estructura

```
library/
  README.md              guía de uso
  catalog.json           índice generado por library_index.py
  items/<id>.json        manifiesto por recurso

storage/library/         (fuera de Git)
  characters/<id>/source/    archivo original descargado
  characters/<id>/work/      .blend adaptado (ropa, rig, materiales)
  characters/<id>/previews/  renders comparables
  props/<id>/
  environments/<id>/
  materials/<id>/
  hdri/<id>/
  animations/<id>/
  rigs/<id>/
  _incoming/                descargas temporales
```

## 3. Manifiesto

`library/items/<id>.json`:

| Campo | Contenido |
|---|---|
| `id` | slug único, minúsculas (`bls-einar`) |
| `name` | nombre legible |
| `kind` | `character`, `prop`, `environment`, `material`, `hdri`, `animation`, `rig`, `texture`, `reference` |
| `status` | `incoming`, `preview`, `approved`, `rejected`, `reference` |
| `source` | `platform`, `url`, `author`, `project`, `downloaded_at` |
| `license` | `name`, `url`, `commercial`, `modification`, `redistribution`, `attribution_required`, `share_alike`, `credit`, `notes` |
| `files` | `source` (ruta relativa a `storage/library/`), `sha256`, `bytes`, `format` |
| `technical` | `tris`, `materials`, `textures`, `bones`, `shape_keys`, `height_m`, `rigged`, `faces`, `hands`, `clothing` |
| `previews` | carpeta con los renders comparables |
| `use` | `roles`, `campaigns` |
| `notes` | limitaciones y decisiones |

Validación:

```bash
python blender/scripts/library_index.py --verify --write
```

El script comprueba campos obligatorios, estados, licencia con crédito cuando
corresponde, existencia del archivo, tamaño y SHA-256.

## 4. Criterios de licencia

**Aceptado sin reservas**

- CC0 / dominio público.
- CC BY 4.0 (con crédito y nota de cambios).

**Aceptado con condiciones**

- Licencia comercial explícita del autor que permita publicidad y derivados
  (p. ej. BlenderKit Royalty Free), siempre que no exija revender el asset.

**Rechazado**

- CC BY-NC, CC BY-ND, «editorial», «solo uso personal».
- Licencia por ítem sin texto claro (CGTrader, Free Standard de Sketchfab).
- IP de videojuegos, películas, marcas o personajes protegidos.
- Escaneos de personas reales sin consentimiento de imagen.
- Packs cuyo origen no se puede rastrear.

## 5. Criterios técnicos

| Medida | Objetivo | Límite |
|---|---|---|
| Triángulos por personaje | 60 000–120 000 | 200 000 |
| Materiales por personaje | ≤ 8 | 16 |
| Texturas | 1K–2K | 4K solo primer plano |
| VRAM en EEVEE (GTX 1650) | < 2,5 GB | 3,5 GB |
| Render 1080×1920, 32 muestras | < 4 s | 8 s |
| Topología | continua, sin costuras visibles | — |
| Manos | 5 dedos con falanges | — |
| Rostro | párpados, boca, cejas articuladas | — |
| Rig | humanoide + expresiones | — |

Un recurso que no cumpla se marca `rejected` y se conserva la ficha con el
motivo: sirve para no repetir la búsqueda.

## 6. Flujo de alta

1. Buscar y **leer la licencia en la página oficial**.
2. Descargar a `storage/library/_incoming/`.
3. Inspeccionar:
   `blender -b <archivo> -P blender/scripts/probe_asset.py`
4. Previsualizar con el estudio común:
   `blender -b <archivo> -P blender/scripts/preview_asset.py -- --slug <id>`
5. Escribir `library/items/<id>.json` con SHA-256.
6. `python blender/scripts/library_index.py --verify --write`
7. Aprobar (`approved`) antes de usarlo en una campaña.

## 7. Atribución

- `license.credit` es el texto exacto que debe aparecer.
- En video vertical: descripción del post y créditos finales.
- En piezas sin texto visible: página de créditos de la campaña.
- Los recursos CC0 también se registran, aunque no exijan crédito.

## 8. Prohibiciones

- Publicar un recurso antes de `approved`.
- Presentar una persona sintética como proveedor real.
- Usar la cara de una persona real escaneada sin autorización.
- Redistribuir packs descargados como si fueran propios.
- Mezclar assets de licencias incompatibles en un mismo archivo entregable.

## 9. Línea cartoon (Quaternius, CC0)

Los tres packs de Quaternius son la base de la línea cartoon del piloto P2. Se
registran como recursos independientes aunque compartan autor y licencia:

| id | Pack | Rol | Estado |
|---|---|---|---|
| `cc0-quaternius-modular-men` | Modular Men | Personaje principal con ropa intercambiable | `approved` |
| `cc0-quaternius-house-interior` | House Interior | 123 piezas de mobiliario y decoración | `approved` |
| `cc0-quaternius-animated-characters` | Animated Characters | Figurantes y futuras profesiones | `preview` |

- Licencia: CC0 1.0 Universal, verificada en el `License.txt` de cada ZIP.
- Binarios: `storage/library/quaternius/` (fuera de Git); los ZIP originales,
  en `storage/library/_incoming/quaternius/`.
- Escala de trabajo: `ESC = 0.5` para el pack de interior.
- Rig de referencia: `Individual Characters/Blends/Worker.blend`, 1,84 m,
  62 huesos, piernas IK, brazos FK con dedos, 24 acciones.
- El pack está pensado para intercambiar mallas de ropa: no se modela anatomía
  nueva. Cualquier prenda específica de campaña se crea aparte.

Ver `docs/produccion/P2_CARTOON_PILOTO.md` para el flujo completo y las
decisiones de actuación, cámara y montaje.
