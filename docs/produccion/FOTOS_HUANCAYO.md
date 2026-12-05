# Fotos de Huancayo — catálogo y estado de autorización

Inventario de las tres fotografías locales disponibles para la campaña P1-F. **Ninguna está autorizada para publicación todavía.** Este documento existe para que la limitación quede registrada antes de que alguien las use en una pieza.

## Inventario

Ruta: `storage/assets/huancayo/` (binarios fuera de Git, originales intactos).

| Archivo | Dimensiones | Peso | SHA-256 | Qué muestra |
|---|---|---|---|---|
| `calle.jpg` | 625 × 415 | 69 090 B | `5CB0BCAD9F7853A32C201DA28C57DDE9212DF4B11C3DBE1A26835A2E13C582A9` | Avenida de Huancayo en picado: pistas, autos, peatones, edificios y vallas publicitarias de terceros. |
| `chilca.jpg` | 447 × 447 | 37 435 B | `8B24358788DEF1625E0B8F827B869BE1EDBE4C5197857E0C9CC548F8968BDF1A` | Plaza con columnas conmemorativas, áreas verdes, mototaxis, personas sentadas y locales con avisos. |
| `constitucion.jpg` | 716 × 428 | 49 647 B | `250B5DD99257F7AEE0370B18E137B9C36440D8B273C85FDAA5F9E8AA27463144` | Plaza Huancayo: catedral, letras volumétricas «HUANCAYO», cerros al fondo, personas y postes. |

## Procedencia

- Los tres archivos llegaron sin ficha de autor, sin URL de origen y sin licencia declarada.
- No tienen metadatos EXIF de cámara ni de autor.
- No existe autorización firmada, cesión de derechos ni permiso de uso comercial registrado.
- Fecha de incorporación al repositorio: 2026-12-02.

Estado: **sin autorización**. Clasificación `REAL` pendiente de gobierno de assets.

## Riesgos detectados en la imagen

| Riesgo | Dónde | Qué implica |
|---|---|---|
| Personas identificables | Las tres fotos | Requieren consentimiento o desenfoque antes de publicar. |
| Matrículas de vehículos | `calle.jpg`, `chilca.jpg` | Dato personal; hay que difuminarlas. |
| Vallas y avisos de terceros | `calle.jpg` (varias), `chilca.jpg` (locales) | Marcas de terceros: no se pueden usar como si fueran propias ni sugerir alianza. |
| Rostros en publicidad ajena | `calle.jpg` | Además de la marca, hay retratos de terceros en las vallas. |
| Resolución baja | Las tres | 447–716 px de ancho: a 1080 px se amplían entre 1,5 y 2,4 veces. Sirven como fondo con tratamiento, no como plano detalle. |

## Reglas de uso mientras no haya autorización

1. **No publicar.** Se pueden usar en pruebas internas y en el piloto de laboratorio, con rótulo de uso interno.
2. **No alterar elementos reconocibles** de forma engañosa: no mover la catedral, no borrar las letras, no inventar calles.
3. **No afirmar cobertura** en zonas que las fotos no muestran.
4. **No recortar una marca de terceros para hacerla pasar por Servi.**
5. Si se aprueba su uso público: registrar autor en `docs/produccion/GOBIERNO_DE_ASSETS.md`, con licencia, fecha y restricciones; desenfocar rostros y matrículas; revisar cada aviso visible.

## Uso previsto en la maestra P1-F

- `Scene01-Huancayo`: `constitucion.jpg` se muestra como postal completa, con las letras «HUANCAYO», la catedral y los cerros. La postal hace un push-in lento y lleva el rótulo «Uso interno · foto pendiente de autorización». No se recorta a un plano vertical: eso ampliaría la imagen cuatro veces y borraría lo reconocible del lugar.
- `calle.jpg`: no se usa. Las vallas publicitarias y las matrículas obligarían a un trabajo de desenfoque que todavía no está hecho.
- `chilca.jpg`: no se usa. Su encuadre cuadrado y la densidad de personas la hacen menos versátil para los planos previstos.

Implementación: copia de previsualización en `remotion/public/huancayo/` (excluida de Git). Los originales siguen intactos en `storage/assets/huancayo/`. La integración se hizo después de aprobar el piloto 3D; la publicación sigue condicionada a la autorización.

## Qué falta para poder publicarlas

- [ ] Ficha de origen: autor, fecha, lugar exacto y URL.
- [ ] Autorización de uso comercial firmada, o licencia libre verificable.
- [ ] Versión con rostros y matrículas desenfocados.
- [ ] Registro en `assets.csv` y en `GOBIERNO_DE_ASSETS.md`.
- [ ] Revisión de marcas de terceros visibles.
