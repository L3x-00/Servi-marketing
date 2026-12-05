# Guion del anuncio — P1-D “Tu talento merece ser visto”

Cuarto prototipo de la campaña de captación general de proveedores (Junín). Es el único de los cuatro que tiene locución, música y efectos.

| Dato | Valor |
|---|---|
| Composición | `Servi-P1-D-Talento` |
| Duración | 28,10 s (840 frames a 30 fps) |
| Formato | Vertical 9:16, 1080 × 1920, H.264, AAC 48 kHz |
| Presupuesto | $0.00 |
| Código | `remotion/src/p1/ConceptoTalento.tsx` |
| Textos | `remotion/src/p1/copyTalento.ts` |
| Locución | `config/locucion-p1.json` |
| Export | `storage/exports/2026/12/2026-07-19_captacion-general-proveedores-junin/Servi-P1-D-Talento.mp4` |

## Idea

El anuncio no habla de la app: habla del oficio de quien lo ve. Primero le pregunta si tiene un oficio, una profesión o un negocio; después muestra seis oficios reales de Junín; recién entonces aparece Servi como el lugar donde ese trabajo se presenta. El cierre devuelve la frase que pidió Alex: **“Tu talento merece ser visto.”**

Recorrido: **oficio → visibilidad → servicios en Servi → “tu perfil también podría aparecer aquí” → panel → registro.**

## Locución

Voz sintética (`es_MX-claude-high`, Piper local). No es testimonio ni está asociada a un personaje con nombre.

| # | Entrada | Fin | Texto | Intención | Sobre qué imagen cae |
|---|---|---|---|---|---|
| 1 | 0,50 s | 3,48 s | ¿Tienes un oficio, una profesión o un negocio? | Segmentar en el primer segundo | Titular de apertura y primer personaje |
| 2 | 3,30 s | 5,25 s | Dale visibilidad a tu talento. | Promesa de marca: visibilidad, no clientes | Entrada de las seis tarjetas de oficios |
| 3 | 7,90 s | 9,85 s | Presenta tus servicios en Servi. | Afirmación segura del listado de funciones | Formulario real de registro |
| 4 | 12,90 s | 15,77 s | Tu perfil también podría aparecer aquí. | Hipótesis visual sobre un perfil existente | Perfil profesional señalado con un ring |
| 5 | 17,70 s | 20,00 s | Gestiona tus servicios desde tu panel. | Describe el panel real del proveedor | Panel y estadísticas (datos de demostración) |
| 6 | 23,20 s | 26,02 s | Regístrate hoy en Servi. Únete gratis. | CTA aprobado | Cierre con logo y botón |

La línea 2 empieza 0,43 s antes del corte a la escena de oficios: la voz “tira” del cambio de imagen. Es intencional y está medido sobre el timeline, no a ojo.

### Lo que la locución no dice

- No promete clientes, contactos, ingresos ni trabajo.
- No afirma que Servi sea la red más grande ni líder.
- No menciona App Store, cobertura nacional ni verificación universal.
- No usa cifras de proveedores ni de clientes.
- No dice “gratis” como si todo el producto lo fuera: dice “Únete gratis”, que es el plan gratuito confirmado.

## Guion por escena

### 1 · Planteamiento — 0,00 a 3,73 s

- **Imagen**: fondo tinta cálida con retícula tenue. Un gasfitero estilizado (gorra azul, llave inglesa) está de pie, a la derecha, con luz de borde. A la izquierda entra el titular en cuatro líneas.
- **Texto en pantalla**: “¿Tienes un oficio, una profesión o un negocio?” con las palabras clave en naranja.
- **Antetítulo**: `Planteamiento` y `Junín · Perú`.
- **Cámara**: leve acercamiento; el personaje respira y parpadea.
- **Audio**: impacto grave en el frame 0; música desde 0; locución 1.
- **Qué evita**: no dice “emprendedor”, no dice “trabajador independiente”, no pone nombre ni negocio al personaje.

### 2 · Oficios y profesiones — 3,73 a 7,53 s

- **Imagen**: la escena anterior se descubre con una cortina. Entra el titular “Dale visibilidad / a tu talento.” y debajo se acomodan **seis tarjetas** de 286 × 512 con un personaje cada una, en dos filas de tres.
- **Oficios**: gasfitería y electricidad, gastronomía, carpintería, diseño y servicios digitales, mecánica y transporte, belleza y estética.
- **Detalle**: cada tarjeta aparece con un `pop` escalonado; Rosa (gastronomía) saluda; las demás respiran.
- **Texto de apoyo**: “Para quienes ofrecen servicios en Junín.”
- **Audio**: whoosh de entrada y seis pops; locución 2 y 3.
- **Qué evita**: ninguna tarjeta tiene nombre, reseña, precio ni testimonio. Son categorías, no personas.

### 3 · Registro de proveedores — 7,53 a 12,67 s

- **Imagen**: teléfono con la captura real del formulario “Crear Perfil Profesional” (`registro/03_registro_proveedor.jpg`, saneada). La cámara hace tres acercamientos sucesivos y un contorno naranja enmarca la zona activa, con un velo sobre el resto.
- **Zonas**: especialidades (0–1,7 s), descripción (1,7–2,9 s), fotos del trabajo (2,9–4,2 s).
- **Texto en pantalla**: “Presenta / tus servicios / en Servi.” y tres llamadas: “Especialidades”, “Tu descripción”, “Fotos de tu trabajo”.
- **Pie**: “Crea tu perfil en Servi.”
- **Audio**: tres toques de interfaz al cambiar de zona; locución 3.
- **Qué evita**: el contorno es gráfica de campaña, no un botón de la app. No se dibuja interfaz falsa ni se agregan campos que el formulario no tenga.

### 4 · Perfil profesional — 12,67 a 17,33 s

- **Imagen**: fondo crema. A la izquierda, una tarjeta de búsqueda del cliente (captura real del buscador). Al centro-derecha, la tarjeta de perfil profesional con datos personales difuminados. Un **anillo naranja** señala la tarjeta y gira lentamente; una etiqueta dice “Perfil profesional”.
- **Texto en pantalla**: “Tu perfil también / podría / aparecer aquí.”
- **Pie**: “Crea tu perfil profesional.”
- **Audio**: whoosh y un pop; locución 4.
- **Qué evita**: la frase es “podría aparecer”, no “aparecerá”. No se promete exposición ni contactos. La captura del perfil es la pantalla de edición, no un perfil de un tercero.

### 5 · Panel del proveedor — 17,33 a 23,00 s

- **Imagen**: teléfono con la captura real del panel; la cámara recorre visitas, contactos, favoritos, calificación y servicios; después un deslizamiento lateral lleva a estadísticas (contactos por canal y por día).
- **Marca obligatoria**: cápsula **“Datos de demostración”** visible durante toda la escena, más la nota “Las cifras de estas pantallas son de demostración.”
- **Texto en pantalla**: “Gestiona tus / servicios / desde tu panel.”
- **Pie**: “Servicios publicados en tu perfil.”
- **Audio**: whoosh de entrada, swipe en el cambio panel → estadísticas; locución 5.
- **Qué evita**: las cifras no se leen como reales. No se dice “mira cuántos clientes te llegan”.

### 6 · Cierre — 23,00 a 28,00 s

- **Imagen**: fondo crema con halo naranja. Logo oficial arriba, sin recolorear. Titular en tres líneas: “Tu talento / merece / ser visto.” con “ser visto” en naranja. Botón “Únete gratis”. Al pie: “Disponible en Google Play” y “Servi · Junín”. Dos personajes recortados asoman por los bordes inferiores, sin objeto de oficio, para no tapar el CTA.
- **Audio**: whoosh de entrada, `chime` de identidad sonora a 24,75 s y apoyo de impacto; locución 6.
- **Qué evita**: un solo canal de tienda (Google Play), sin App Store. El botón no es un enlace real: es gráfica.

## Claims y respaldo

| Frase | Respaldo |
|---|---|
| “¿Tienes un oficio, una profesión o un negocio?” | Pregunta, no afirmación |
| “Dale visibilidad a tu talento.” | Mensaje de marca; no promete resultados |
| “Presenta tus servicios en Servi.” | `facts.md`: registro de proveedores y perfil profesional CONFIRMADO |
| “Tu perfil también podría aparecer aquí.” | Hipótesis sobre una pantalla real; no promete aparición |
| “Gestiona tus servicios desde tu panel.” | `facts.md`: panel del proveedor CONFIRMADO |
| “Regístrate hoy en Servi. Únete gratis.” | CTA aprobado + plan GRATIS CONFIRMADO |
| “Disponible en Google Play” | `facts.md` CONFIRMADO; único canal de tienda |

“Tu talento merece ser visto” es la frase solicitada por Alex. **Todavía no está en `brand/approved-messages.md`**: se usa por pedido directo, queda registrada acá y pendiente de incorporar al listado de marca.

## Versiones

| Versión | Duración | Estado |
|---|---|---|
| Completa | 28,10 s | Renderizada y normalizada. Es la que se presenta |
| 15 s (futura) | — | No construida. Cortaría en el compás 6 de la música y conservaría gancho, una tarjeta de oficio, registro y cierre |

## Reproducir

```bash
cd D:\servi-marketing
node scripts/render-video.mjs --id Servi-P1-D-Talento \
  --campaign 2026-07-19_captacion-general-proveedores-junin --normalize
```

Para verla con la barra de tiempo: `node node_modules/@remotion/cli/remotion-cli.js studio` y elegir `Servi-P1-D-Talento`.
