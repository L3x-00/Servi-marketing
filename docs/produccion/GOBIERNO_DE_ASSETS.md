# Gobierno de assets

## Registro mínimo

Todo asset debe aparecer en `assets.csv` con identificador, tipo, clasificación, origen, propietario, autorización, fecha, restricciones y vencimiento si aplica.

## Rutas

- Logos y recursos de marca: `storage/assets/brand/` o `assets/brand/` como referencia.
- Capturas reales: `storage/assets/app/screenshots/`.
- Fotos o videos de proveedores: `storage/assets/providers/` con su autorización.
- Originales generados: `storage/generations/`.
- Exportaciones: `storage/exports/`.

Los binarios permanecen fuera de Git. Nunca se sobreescribe un original y nunca se mueve un asset real sin documentar la decisión.

## Recursos 3D de terceros

Los modelos 3D descargados no usan `assets.csv`: tienen su propia ficha en
`library/items/<id>.json` y se validan con `blender/scripts/library_index.py`.

Cada ficha registra autor, URL original, licencia exacta, permisos de uso
comercial, modificación y redistribución, crédito exigido, SHA-256 del archivo y
estado (`incoming`, `preview`, `approved`, `rejected`, `reference`).

- Clasificación de la pieza: `STOCK` cuando el personaje o prop viene de un
  tercero, aunque esté modificado.
- Un recurso entra en una campaña solo si su estado es `approved`.
- Si la licencia exige crédito, el texto de `license.credit` se copia tal cual
  en la descripción o en los créditos finales.

Detalle del sistema: `docs/produccion/BIBLIOTECA_3D.md`.

## Clasificación de la pieza

- `REAL`: foto, video o captura sin partes sintéticas.
- `SINTETICO`: generación completa, solo narrativa.
- `MIXTO`: composición que incorpora material real y sintético; detallar cada parte.
- `STOCK`: recurso licenciado de tercero; registrar licencia y vencimiento.
