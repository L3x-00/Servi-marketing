# Contexto integral del sistema de marketing de Servi

> Documento de referencia para retomar el trabajo sin perder contexto. Última actualización: 2026-07-29.

## 1. Qué es este sistema

`D:\servi-marketing` es el sistema local de planificación, preproducción, control y registro de marketing audiovisual de Servi. Organiza campañas, Reels, imágenes, copies, edición, publicación manual y medición, pero no es una plataforma web, no usa una base de datos, no llama APIs de pago y no publica automáticamente.

La producción audiovisual se hará manualmente en Higgsfield cuando exista plan activo y autorización explícita para cada campaña. El sistema queda preparado para que ese paso no dependa de improvisación.

## 2. Alcance de marca y mercado

Servi es una plataforma local que conecta clientes con proveedores, profesionales, trabajadores independientes y negocios de servicios. El mercado inicial es Junín, Perú.

Se puede comunicar Junín y, cuando el brief lo confirme, Huancayo, El Tambo y Chilca. No se debe afirmar cobertura nacional. Otras localidades —incluido San Carlos— se validan antes de aparecer en una pieza.

El tono es profesional, cercano, claro, confiable, peruano y local. La comunicación debe ser útil y directa, sin exageraciones ni promesas absolutas.

## 3. Los tres focos de marketing

### Foco 1: captar proveedores

Dirigido a personas independientes, oficios, técnicos, profesionales, especialistas, emprendedores y negocios locales que desean ofrecer servicios. El objetivo es que creen un perfil, presenten sus servicios y ganen visibilidad en Servi dentro de Junín.

Mensajes seguros: “Crea tu perfil en Servi”, “Presenta tus servicios” y “Únete gratis”. Nunca se promete conseguir clientes, ingresos, contratos o resultados.

### Foco 2: captar clientes

Dirigido a personas y negocios que buscan servicios profesionales, básicos, del hogar o apoyo general en Junín. Se puede explicar que el usuario puede buscar proveedores, revisar perfiles y contactarlos cuando el proveedor tiene ese canal habilitado.

No se afirma respuesta inmediata, disponibilidad total, seguridad absoluta ni cobertura fuera de Junín. Cuando se muestre la aplicación o web, se usan capturas reales.

### Foco 3: marca, confianza y educación

Construye reconocimiento de Servi, identidad visual, confianza y educación sobre funciones confirmadas. Incluye campañas institucionales, planes disponibles, lanzamientos ya validados y el asistente virtual Ofi.

Ofi puede presentarse como “el asistente virtual de Servi”. Antes de describir tareas concretas, disponibilidad, alcance o resultados, se necesita una descripción operativa aprobada y una captura real autorizada. No se inventan capacidades.

La estrategia completa y los nueve conceptos iniciales de Reels están en `strategy/PLAN_ESTRATEGICO_3_FOCOS.md` y `strategy/PORTAFOLIO_INICIAL_DE_REELS.md`.

## 4. Cómo funciona una campaña

1. Se registra el objetivo, audiencia, ubicación, formato, mensaje, CTA, presupuesto y assets.
2. Se validan los hechos en `facts.md`; únicamente los hechos `CONFIRMADO` pueden aparecer públicamente.
3. Se registran los recursos en `assets.csv`.
4. Se redactan tres conceptos creativos diferentes y Alex elige uno.
5. Se crean brief, guion, storyboard, personajes, continuidad, prompts y copies.
6. Se realiza una revisión documental con PASS, WARNING y BLOCKER.
7. Se muestra una configuración de generación completa y Alex autoriza o rechaza el gasto.
8. Se generan clips manualmente, una variante autorizada por vez, y se registra cada resultado.
9. Se editan manualmente logo, textos, CTA y capturas reales.
10. Alex aprueba la versión final y publica manualmente.
11. Se registran métricas reales y aprendizajes.

No se avanza automáticamente después de conceptos, guion, autorización de generación ni aprobación final de publicación.

## 5. Qué se hace manualmente

Estas acciones siempre requieren intervención humana:

- Contratar y usar Higgsfield; no existe integración ni automatización con esa herramienta.
- Revisar el modelo, formato, duración, variantes y consumo que Higgsfield muestre antes de generar.
- Autorizar cada campaña y cada nueva variante pagada.
- Subir referencias autorizadas a Higgsfield.
- Editar el video final, insertar el logo oficial, textos, CTA, subtítulos y capturas reales.
- Publicar en Facebook, Instagram, TikTok o WhatsApp.
- Confirmar funciones nuevas, datos de producto, condiciones de planes y métricas.

Contratar un plan de Higgsfield no autoriza automáticamente ninguna generación.

## 6. Dónde colocar imágenes, videos y archivos visuales

Los archivos binarios van en `storage/`, que está excluido de Git. No se deben pegar binarios dentro de documentación ni sobrescribir originales.

| Material | Carpeta manual | Registro obligatorio |
|---|---|---|
| Logo, iconos y documentos de marca | `storage/assets/brand/` | `assets.csv` de la campaña que lo use |
| Capturas reales de app o web | `storage/assets/app/screenshots/` | Origen, fecha, restricciones y datos ocultos |
| Fotos y videos de proveedores | `storage/assets/providers/` | Autorización del proveedor y restricciones |
| Referencias narrativas o visuales | `storage/assets/narrative/` o `assets/references/` | Origen y permiso/licencia |
| Originales de IA | `storage/generations/chatgpt-images/` o `storage/generations/higgsfield/` | `generation-log.csv` |
| Exportaciones finales | `storage/exports/YYYY/MM/<campaña>/` | Revisión y paquete de publicación |

Para cada asset, registrar: identificador, tipo, clasificación (`REAL`, `SINTETICO`, `MIXTO` o `STOCK`), fuente, propietario, autorización, fecha, restricciones, vencimiento si aplica y ruta.

### Assets pendientes conocidos

- Capturas reales de búsqueda, categorías y perfiles de proveedores para Reels de clientes.
- Captura real autorizada y descripción operativa exacta de Ofi.
- Condiciones oficiales actuales de los planes antes de comunicar precios o beneficios concretos.
- Autorizaciones de cualquier proveedor, cliente o testimonio real que se vaya a mostrar.

El detalle está en `strategy/REGISTRO_DE_ASSETS_FALTANTES.md`.

## 7. Reglas de realidad, marca y privacidad

- El logo oficial nunca se genera, redibuja, recolorea ni deforma con IA; se añade solo en edición.
- Las personas sintéticas solo se usan en escenas narrativas; no se presentan como proveedores, clientes, testimonios ni trabajadores reales de Servi.
- La interfaz de Servi siempre proviene de capturas reales; no se generan pantallas, perfiles, reseñas, verificaciones ni estadísticas ficticias.
- No usar DNI, teléfonos, correos, direcciones, placas, conversaciones privadas ni otros datos sensibles visibles.
- No inventar ubicaciones, proveedores, testimonios, cifras, resultados, certificaciones o colaboraciones.
- No promover App Store, cobertura nacional, agenda, referidos, cotizaciones, subastas, ofertas ni otras funciones no confirmadas.

## 8. Generación con Higgsfield

Antes de abrir Higgsfield, la campaña debe tener hechos confirmados, concepto y guion aprobados, escenas simples, continuidad, assets autorizados y una configuración con:

- herramienta y modelo;
- formato, duración y número de clips;
- cantidad de variantes;
- objetivo y referencias;
- costo o consumo estimado que la herramienta muestre.

La secuencia manual es: abrir el prompt de escena, cargar solo referencias aprobadas, verificar la configuración visible, generar una variante autorizada, guardar el original sin sobrescribir y registrar el resultado en `generation-log.csv`.

El manual detallado está en `docs/produccion/HIGGSFIELD_ACTIVACION_MANUAL.md`. La auditoría se ejecuta con:

```powershell
npm run production:readiness -- --id <id-de-campaña>
```

La auditoría no genera media ni consume créditos: solo identifica faltantes y bloqueos.

## 9. Roles que cubre el sistema

El sistema opera como un equipo de estrategia, investigación de producto, dirección creativa, guion/storyboard, producción IA, edición, copy/comunidad, calidad/cumplimiento y analítica. Cada rol tiene entregables y límites definidos en `docs/operacion/EQUIPO_MARKETING_OPERATIVO.md`.

## 10. Estructura principal del repositorio

| Ruta | Contenido |
|---|---|
| `campaigns/` | Campañas reales, borradores, estados y archivos de producción |
| `config/` | Marca, negocio, canales, reglas, estados y Higgsfield |
| `brand/` | Voz, identidad visual, mensajes aprobados y claims prohibidos |
| `knowledge/` | Contexto de producto, audiencias, objeciones y aprendizajes |
| `strategy/` | Tres focos, portafolio de Reels, tablero y medición |
| `content-library/` | Hooks, CTA, copies, estructuras narrativas y estilos |
| `templates/` | Plantillas de campañas, escenas, personajes, checklists y autorización |
| `prompts/` | Prompts reutilizables para estrategia, guion, imagen, Higgsfield y copy |
| `scripts/` | Comandos locales Node.js; no llaman APIs ni publican |
| `storage/` | Binarios y originales locales, excluidos de Git |
| `reports/` | Estado, auditorías, producción, publicación y aprendizaje |

## 11. Comandos disponibles

```powershell
npm run campaign:new -- --name "Nombre" --type provider-acquisition
npm run campaign:scenes -- --id <id> --count 3
npm run campaign:validate -- --id <id>
npm run campaign:production-list -- --id <id>
npm run campaign:move -- --id <id> --to awaiting-concept-approval
npm run production:readiness -- --id <id>
npm run project:status
```

Estos comandos crean documentación o validan estado. No generan media, no llaman APIs y no publican.

## 12. Estado actual

Hay tres campañas registradas:

| Campaña | Estado | Situación |
|---|---|---|
| `2026-07-19_reel_captacion-gasfiteros` | `ARCHIVED` | Se conserva para futura captación segmentada; no eliminar. |
| `2026-07-19_captacion-general-proveedores-junin` | `AWAITING_ALEX_AUTHORIZATION` | Pieza P1 documentada; configuración revisada, pero ejecución pagada aún no autorizada. |
| `2026-07-29_provider-acquisition_campana-de-prueba` | `draft` | Prueba del sistema; incompleta y no producible. |

El tablero de prioridad está en `strategy/TABLERO_LISTO_PARA_PRODUCCION.md`. P1 es el primer candidato recomendado porque ya tiene brief, guion, storyboard, prompt y configuración de revisión.

## 13. Qué falta antes de generar el primer Reel

Para P1 únicamente falta una autorización separada de ejecución pagada. Debe incluir la herramienta acordada, la configuración revisada y el límite de una variante.

Para las demás piezas, antes hay que elegir el concepto correspondiente, completar su brief y resolver los assets pendientes del tablero. Para Ofi y planes se requieren además los datos operativos/condiciones oficiales indicados arriba.

## 14. Documentos que siempre se deben consultar primero

1. `AGENTS.md`.
2. `docs/MARCA_SERVI.md`.
3. `docs/POLITICA_REALIDAD_IA.md`.
4. `docs/FUNCIONES_PUBLICITABLES.md`.
5. `docs/FLUJO_PRODUCCION.md`.
6. `config/project.json`.

Este documento complementa esas reglas; no las reemplaza.
