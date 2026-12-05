# Contexto completo del sistema de marketing de Servi

> Documento de referencia para retomar el proyecto sin perder contexto.
> Actualizado: 2026-12-05. Sustituye como vista general a
> `docs/contexto-proyecto/CONTEXTO_SISTEMA_MARKETING.md` (2026-07-29), que se
> conserva por historial.

## 1. Qué es este repositorio

`D:\servi-marketing` es el sistema **local y documental** con el que Servi
planifica, produce, revisa y registra su marketing audiovisual.

No es una plataforma web, no tiene base de datos, no llama APIs de pago y no
publica en redes. Todo lo que produce queda en disco, versionado como
documentación o guardado como binario en `storage/`.

Sirve para tres cosas:

1. Decidir qué comunicar y con qué evidencia (`brand/`, `knowledge/`,
   `strategy/`).
2. Producir la pieza (guion, storyboard, prompts, Blender, Remotion, audio).
3. Dejar rastro verificable de licencias, autorizaciones, costos y resultados.

## 2. Qué es Servi

Servi es una plataforma local que conecta clientes con proveedores,
profesionales, trabajadores independientes y negocios de servicios. El mercado
inicial es **Junín, Perú**.

- Se puede comunicar Junín y, cuando el brief lo confirme, Huancayo, El Tambo y
  Chilca.
- No se afirma cobertura nacional.
- Otras localidades se validan antes de aparecer en una pieza.

Tono: profesional, cercano, claro, confiable, peruano y local. Sin exageraciones
ni promesas absolutas. La identidad completa está en `docs/MARCA_SERVI.md`.

## 3. Los tres focos de marketing

| Foco | A quién habla | Qué busca | Límite |
|---|---|---|---|
| Captar proveedores | Oficios, técnicos, profesionales y negocios locales | Que creen perfil y publiquen sus servicios | Nunca prometer clientes, ingresos ni contratos |
| Captar clientes | Personas y negocios que buscan servicios | Que busquen, revisen perfiles y contacten | Sin respuesta inmediata, disponibilidad total ni seguridad absoluta |
| Marca y confianza | Público general | Reconocimiento, identidad y educación | Solo funciones confirmadas y capturas reales |

El detalle estratégico vive en `strategy/PLAN_ESTRATEGICO_3_FOCOS.md` y
`strategy/PORTAFOLIO_INICIAL_DE_REELS.md`.

## 4. Reglas no negociables

Estas reglas aplican a toda campaña, pieza y experimento:

- **No inventar** proveedores, testimonios, ubicaciones, cifras, resultados,
  certificaciones ni colaboraciones.
- **El logo oficial nunca se genera, redibuja, recolorea ni deforma con IA**;
  se inserta solo en edición desde `brand/`.
- **Toda imagen se clasifica** como `REAL`, `SINTETICO`, `MIXTO` o `STOCK`, y
  queda registrada en el `assets.csv` de su campaña.
- **Las personas sintéticas solo aparecen en escenas narrativas**; nunca se
  presentan como proveedores, clientes, testimonios ni trabajadores reales.
- **La interfaz de Servi siempre es una captura real**; no se generan pantallas,
  perfiles, reseñas ni estadísticas ficticias.
- **No usar datos sensibles** (DNI, teléfonos, correos, direcciones, placas,
  conversaciones privadas).
- **No promocionar App Store**, cobertura nacional, agenda, referidos,
  cotizaciones, subastas ni funciones no confirmadas.
- **Toda generación que consume créditos requiere autorización expresa** de
  Alex, mostrada antes de ejecutar: herramienta, modelo, formato, duración,
  variantes, objetivo y costo estimado.
- **No publicar automáticamente.** La publicación siempre es manual.
- **No sobrescribir originales.** Los binarios se copian, nunca se pisan.

El desarrollo de estas reglas está en `docs/POLITICA_REALIDAD_IA.md`,
`docs/FUNCIONES_PUBLICITABLES.md` y `docs/MARCA_SERVI.md`.

## 5. Estructura del repositorio

| Ruta | Contenido | Se versiona |
|---|---|---|
| `campaigns/` | Campañas reales, borradores, estados y producción | Sí |
| `config/` | Marca, negocio, canales, estados, project.json | Sí |
| `brand/` | Voz, identidad visual, mensajes aprobados, claims prohibidos | Sí |
| `knowledge/` | Producto, audiencias, objeciones, aprendizajes | Sí |
| `strategy/` | Focos, portafolio, tablero, medición | Sí |
| `content-library/` | Hooks, CTA, copies, estructuras narrativas | Sí |
| `templates/` | Plantillas de campaña, escenas, personajes, autorización | Sí |
| `prompts/` | Prompts reutilizables de estrategia, imagen, video y copy | Sí |
| `scripts/` | Comandos Node.js locales; no llaman APIs ni publican | Sí |
| `docs/` | Reglas, contexto, producción y operación | Sí |
| `library/` | Catálogo y manifiestos de assets 3D (solo metadatos) | Sí |
| `blender/scripts/` | Escenas y animación reproducible en Blender | Sí |
| `remotion/` | Proyecto TypeScript + React de edición y render | Sí (`src/`) |
| `storage/` | Binarios, originales, frames y exportaciones | No (gitignored) |
| `reports/` | Estado, auditorías, renders y aprendizajes | Sí |

`storage/` es el único lugar para binarios pesados. Dentro se separa por
origen: `assets/`, `generations/`, `library/`, `blender/`, `exports/`.

## 6. Cómo funciona una campaña

El flujo obligatorio está en `docs/FLUJO_PRODUCCION.md` y se resume así:

1. Registrar objetivo, audiencia, ubicación, formato, mensaje, CTA, presupuesto
   y assets.
2. Validar hechos en `facts.md`; solo los `CONFIRMADO` pueden publicarse.
3. Registrar cada recurso en `assets.csv` con licencia y autorización.
4. Escribir tres conceptos distintos y esperar la elección de Alex.
5. Producir brief, guion, storyboard, continuidad, prompts y copies.
6. Revisión documental con `PASS`, `WARNING` y `BLOCKER`.
7. Mostrar la configuración de generación completa y esperar autorización.
8. Generar manualmente una variante autorizada por vez y registrarla en
   `generation-log.csv`.
9. Editar logo, textos, CTA, subtítulos y capturas reales.
10. Aprobación final y publicación manual.
11. Registrar métricas reales y aprendizajes.

Cada campaña vive en `campaigns/YYYY-MM-DD_tipo_slug/` y debe contener como
mínimo: `campaign.yaml`, `brief.md`, `facts.md`, `assets.csv`, `script.md`,
`storyboard.md`, `prompts.md`, `generation-log.csv`, `review.md`, `copies.md` y
`metrics.csv`.

El sistema **se detiene** en los puntos de decisión humana: elección de
concepto, autorización de gasto y aprobación de publicación.

## 7. Estados de una campaña

| Estado | Significado |
|---|---|
| `draft` | En construcción, no producible |
| `awaiting-concept-approval` | Esperando elección de concepto |
| `awaiting-alex-authorization` | Lista, esperando autorización de gasto |
| `in-production` | Generación o edición en curso |
| `awaiting-final-approval` | Pieza lista para revisión final |
| `published` | Publicada manualmente, con métricas |
| `ARCHIVED` | Conservada por historial; no eliminar |

Los estados y transiciones válidas están definidos en `config/` y se mueven con
`npm run campaign:move`.

## 8. Campañas registradas (2026-12-05)

| Campaña | Estado | Situación |
|---|---|---|
| `2026-07-19_reel_captacion-gasfiteros` | `ARCHIVED` | Se conserva para futura captación segmentada |
| `2026-07-19_captacion-general-proveedores-junin` | `AWAITING_ALEX_AUTHORIZATION` | P1 documentada y revisada; falta autorización de ejecución pagada |
| `2026-07-29_provider-acquisition_campana-de-prueba` | `draft` | Prueba del sistema; incompleta |

Ninguna campaña se publicó ni consumió créditos. El detalle vivo está en
`PROJECT_STATUS.md`, generado con `npm run project:status`.

## 9. Qué se hace a mano y por qué

- Contratar y usar Higgsfield: no hay integración ni automatización.
- Revisar modelo, formato, duración, variantes y consumo antes de generar.
- Autorizar cada campaña y cada variante pagada.
- Subir referencias autorizadas.
- Editar el video final e insertar logo, textos, CTA y subtítulos.
- Publicar en Facebook, Instagram, TikTok o WhatsApp.
- Confirmar funciones nuevas, precios, condiciones y métricas.

Tener un plan contratado no autoriza ninguna generación.

## 10. Comandos del sistema

```powershell
npm run campaign:new -- --name "Nombre" --type provider-acquisition
npm run campaign:scenes -- --id <id> --count 3
npm run campaign:validate -- --id <id>
npm run campaign:production-list -- --id <id>
npm run campaign:move -- --id <id> --to awaiting-concept-approval
npm run production:readiness -- --id <id>
npm run project:status

npm run video:readiness
npm run video:assets
npm run video:studio
npm run video:compositions
npm run video:check
npm run video:render
```

Los comandos de campaña crean documentación o validan estado. Los de video
renderizan en local. Ninguno genera con IA, llama APIs de pago ni publica.

## 11. Dónde va cada asset

| Material | Carpeta | Registro |
|---|---|---|
| Logo, iconos, documentos de marca | `storage/assets/brand/` | `assets.csv` |
| Capturas reales de app o web | `storage/assets/app/screenshots/` | Origen, fecha y datos ocultos |
| Fotos y videos de proveedores | `storage/assets/providers/` | Autorización del proveedor |
| Referencias narrativas | `storage/assets/narrative/` | Origen y licencia |
| Originales generados con IA | `storage/generations/<herramienta>/` | `generation-log.csv` |
| Biblioteca 3D | `storage/library/<pack>/` | `library/items/*.json` |
| Exportaciones finales | `storage/exports/YYYY/MM/<campaña>/` | Revisión y paquete |
| Frames y escenas de Blender | `storage/blender/<piloto>/` | Documento de producción |

Para cada asset se registra: identificador, tipo, clasificación, fuente,
propietario, autorización, fecha, restricciones, vencimiento y ruta.

## 12. Documentos que se leen primero

Orden obligatorio al iniciar cualquier trabajo:

1. `AGENTS.md`
2. `README.md`
3. `docs/MARCA_SERVI.md`
4. `docs/POLITICA_REALIDAD_IA.md`
5. `docs/FUNCIONES_PUBLICITABLES.md`
6. `docs/FLUJO_PRODUCCION.md`
7. `config/project.json`

Después, según el trabajo:

- `docs/INDICE_DOCUMENTACION.md` — mapa completo.
- `docs/ESTADO_ACTUAL_Y_TECNOLOGIAS.md` — qué se está produciendo y con qué.
- `docs/produccion/P2_CARTOON_PILOTO.md` — piloto cartoon vigente.
- `docs/operacion/workflow.md` — flujo operativo detallado.
- `docs/produccion/REMOTION.md` — motor de edición.
- `docs/produccion/BIBLIOTECA_3D.md` — biblioteca de assets 3D.

## 13. Costos y herramientas pagadas

Estado al 2026-12-05:

- **Gasto acumulado en producción: $0.00.**
- Higgsfield: sin plan activo, sin generaciones.
- Flovia: no se usa.
- MiniMax: no se usa.
- Toda la producción del piloto cartoon se hizo con assets CC0, Blender y
  Remotion, en local.

Cualquier cambio de este estado requiere autorización expresa y previa.

## 14. Qué está resuelto y qué falta

Resuelto:

- Sistema documental de campañas, estados y validaciones.
- Motor Remotion con composiciones en 9:16, 1:1 y 16:9.
- Biblioteca 3D catalogada con licencias verificadas.
- Piloto cartoon de 12 s listo para revisión (ver documento de estado).

Pendiente:

- Revisión humana del piloto cartoon (actuación, encuadre, cierre, paleta).
- Autorización de ejecución para P1 (captación de proveedores).
- Fotos de Huancayo con autorización de uso público.
- Datos comerciales (WhatsApp, teléfono, ubicación) autorizados.
- Música con licencia propia para piezas finales.
- Subtítulos y versiones sin audio.

Nada de lo pendiente bloquea el trabajo documental ni el render local.
