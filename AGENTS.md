# Instrucciones para agentes

## Ámbito

Este repositorio es independiente de `oficio_app`.

No modificar, copiar ni ejecutar cambios dentro del repositorio principal de Servi salvo instrucción explícita del usuario.

## Inicio obligatorio

Antes de trabajar:

1. Leer `README.md`.
2. Leer `docs/MARCA_SERVI.md`.
3. Leer `docs/POLITICA_REALIDAD_IA.md`.
4. Leer `docs/FUNCIONES_PUBLICITABLES.md`.
5. Leer `docs/FLUJO_PRODUCCION.md`.
6. Revisar `config/project.json`.

## Reglas de seguridad operativa

- No consumir créditos sin autorización expresa.
- No generar más de una variante pagada salvo autorización.
- No sobrescribir originales.
- No publicar automáticamente.
- No inventar datos.
- No recrear el logo.
- No usar fotos reales sin registro de autorización.
- No presentar una persona sintética como proveedor real.
- No promocionar App Store.
- No promocionar funciones ocultas o no activas.
- No afirmar cobertura fuera de Junín sin evidencia.

## Archivos pesados

Los binarios se guardan en `storage/`, excluido de Git.

Git solo debe versionar:

- documentación;
- briefs;
- prompts;
- copies;
- manifiestos;
- metadatos;
- plantillas;
- scripts.

## Flujo obligatorio por campaña

Cada campaña debe tener:

- `campaign.yaml`
- `brief.md`
- `facts.md`
- `assets.csv`
- `script.md`
- `storyboard.md`
- `prompts.md`
- `generation-log.csv`
- `review.md`
- `copies.md`
- `metrics.csv`

## Autorización

Antes de ejecutar Higgsfield o cualquier herramienta pagada, mostrar:

- herramienta;
- modelo;
- formato;
- duración;
- cantidad de variantes;
- objetivo;
- costo o consumo estimado si está disponible.

Esperar autorización expresa.

## Resultado

Guardar todo en una carpeta de campaña con nombre:

`YYYY-MM-DD_tipo_slug`

Ejemplo:

`2026-07-18_reel_captacion-gasfiteros`
