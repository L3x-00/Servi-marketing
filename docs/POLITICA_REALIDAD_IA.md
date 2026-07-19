# Política de realidad y uso de IA

## Clasificación obligatoria

Todo asset debe clasificarse como:

- `REAL`: captura, foto o video real.
- `SINTETICO`: generado completamente por IA.
- `MIXTO`: contiene material real y sintético.
- `STOCK`: recurso licenciado de terceros.

## Reglas

### Contenido real

Debe registrarse:

- propietario;
- origen;
- fecha;
- autorización;
- restricciones;
- vencimiento si aplica.

### Contenido sintético

Puede usarse para:

- escenas narrativas;
- fondos;
- conceptos;
- transiciones;
- visualización de situaciones hipotéticas.

No puede usarse para:

- inventar proveedores;
- inventar testimonios;
- inventar clientes satisfechos;
- inventar resultados;
- inventar ubicaciones;
- fingir una colaboración;
- fingir que una persona trabaja en Servi;
- representar una funcionalidad inexistente.

### Contenido mixto

Debe indicar qué partes son reales y cuáles sintéticas.

Ejemplo:

- foto real del proveedor;
- fondo extendido con IA;
- logo oficial agregado manualmente;
- texto agregado en Canva.

## Registro obligatorio

Cada generación debe quedar registrada en `generation-log.csv`.

Campos mínimos:

- fecha;
- campaña;
- herramienta;
- modelo;
- prompt;
- referencias usadas;
- clasificación;
- autorización;
- resultado;
- observaciones.

## Transparencia interna

No es obligatorio etiquetar públicamente toda pieza sintética, pero internamente siempre debe quedar identificada.
