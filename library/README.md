# Biblioteca 3D de Servi

Recursos reutilizables para campañas: personajes, vestuario, props, escenarios,
materiales PBR, HDRI y animaciones.

## Regla de oro

- **Metadatos versionados**: `library/items/*.json` y `library/catalog.json`.
- **Binarios fuera de Git**: `storage/library/` (excluido).
- Ningún recurso entra sin licencia verificada y sin `sha256`.

## Estructura

```
library/
  README.md            esta guía
  catalog.json         índice generado (no editar a mano)
  items/<id>.json      manifiesto por recurso

storage/library/
  characters/<id>/source/    archivo original tal como se descargó
  characters/<id>/work/      .blend adaptado (ropa, rig, materiales)
  characters/<id>/previews/  renders comparables
  props/ environments/ materials/ hdri/ animations/ rigs/
  _incoming/                 descargas en curso (temporal)
```

## Alta de un recurso

1. Verificar la licencia en la página oficial y guardar la URL.
2. Descargar a `storage/library/_incoming/`.
3. Inspeccionar: `blender -b <archivo> -P blender/scripts/probe_asset.py`.
4. Previsualizar: `blender -b <archivo> -P blender/scripts/preview_asset.py -- --slug <id>`.
5. Crear `library/items/<id>.json` (ver manifiestos existentes).
6. Validar: `python blender/scripts/library_index.py --verify --write`.
7. Aprobar el recurso antes de usarlo en una campaña.

## Estados

| Estado | Significado |
|---|---|
| `incoming` | descargado, sin evaluar |
| `preview` | previsualizado, pendiente de aprobación |
| `approved` | aprobado para producción |
| `rejected` | descartado (licencia o calidad), se conserva la ficha |
| `reference` | solo referencia visual, no se usa en piezas |

## Créditos

Si `license.attribution_required` es `true`, el texto de `license.credit` debe
aparecer en la descripción del video o en los créditos finales. La ficha del
recurso guarda el crédito exacto para no improvisarlo.
