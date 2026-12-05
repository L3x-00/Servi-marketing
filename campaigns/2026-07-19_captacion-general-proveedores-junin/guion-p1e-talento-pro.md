# Guion del anuncio — P1-E “Tu talento merece ser visto · Pro”

Quinto prototipo de la campaña de captación general de proveedores (Junín). Parte del cuarto: mismos textos aprobados, mismas capturas reales, mismos seis personajes. Cambia la puesta en escena, la animación y el sonido.

| Dato | Valor |
|---|---|
| Composición | `Servi-P1-E-Talento-Pro` |
| Duración | 27,00 s (810 frames a 30 fps) |
| Formato | Vertical 9:16, 1080 × 1920, H.264, AAC 48 kHz |
| Presupuesto | $0.00 |
| Código | `remotion/src/p1e/ConceptoTalentoPro.tsx` |
| Escenas | `remotion/src/p1e/scenes.tsx` |
| Rig | `remotion/src/p1e/rig.tsx` |
| Textos | `remotion/src/p1/copyTalento.ts` (los mismos de P1-D) |
| Locución | `config/locucion-p1e.json` + `config/locucion-lexicon.json` |
| Export | `storage/exports/2026/12/2026-07-19_captacion-general-proveedores-junin/Servi-P1-E-Talento-Pro.mp4` |

## Idea

El cuarto prototipo **decía** que tu talento merece ser visto. El quinto lo **muestra**: los personajes dejan de posar frente a la cámara y empiezan a actuar sobre la interfaz. Mateo pregunta, Rosa recibe la luz, Camila toca el formulario, Julio señala un perfil, Mateo barre el panel y el trío cierra la frase.

Recorrido idéntico al de P1-D, para poder comparar: **oficio → visibilidad → servicios en Servi → “tu perfil también podría aparecer aquí” → panel → cierre.**

Lo que cambia no es el argumento: es que ahora hay alguien haciendo algo en cada plano.

## Estructura

| # | Acto | Entrada | Salida | Frames |
|---|---|---|---|---|
| 1 | Gancho | 0,00 s | 3,33 s | 0–99 |
| 2 | Talento | 3,33 s | 8,23 s | 100–246 |
| 3 | Registro | 8,23 s | 12,70 s | 247–380 |
| 4 | Perfil | 12,70 s | 17,23 s | 381–516 |
| 5 | Panel | 17,23 s | 21,70 s | 517–650 |
| 6 | Cierre | 21,70 s | 27,00 s | 651–809 |

Los actos 2 a 6 entran con un barrido diagonal de 18 frames (0,6 s). El gancho no lleva transición: la primera pregunta ya está en el frame 0.

## Locución

Voz sintética (`es_MX-claude-high`, Piper local). No es testimonio ni está asociada a un personaje con nombre.

| # | Entrada | Fin | Texto | Intención | Sobre qué imagen cae |
|---|---|---|---|---|---|
| 1 | 0,35 s | 3,28 s | ¿Tienes un oficio, una profesión o un negocio? | Segmentar en el primer segundo | Mateo, plano medio, pregunta a cámara |
| 2 | 4,00 s | 6,03 s | Dale visibilidad a tu talento. | Promesa de marca: visibilidad, no clientes | El haz de luz cae sobre Rosa |
| 3 | 8,55 s | 10,44 s | Presenta tus servicios en Servi. | Afirmación segura del listado de funciones | Camila señala el formulario real |
| 4 | 13,15 s | 16,30 s | Tu perfil también podría aparecer aquí. | Hipótesis visual sobre un perfil existente | Julio toca el borde del perfil |
| 5 | 17,55 s | 19,77 s | Gestiona tus servicios desde tu panel. | Describe el panel real del proveedor | Mateo señala las métricas (demostración) |
| 6 | 21,85 s | 24,67 s | Regístrate hoy en Servi. Únete gratis. | CTA aprobado | Cierre con logo, botón y el trío |

El lexicón de pronunciación (`config/locucion-lexicon.json`) se aplica **solo a la entrada del motor**: corrige cómo suena “Servi” y “Junín”, nunca cómo se escriben en pantalla. `scripts/pronunciation-audit.mjs` verifica que no se filtre ninguna grafía fonética al texto visible.

### Lo que la locución no dice

- No promete clientes, contactos, ingresos ni trabajo.
- No afirma que Servi sea la red más grande ni líder.
- No menciona App Store, cobertura nacional ni verificación universal.
- No usa cifras de proveedores ni de clientes.
- No dice “gratis” como si todo el producto lo fuera: dice “Únete gratis”, que es el plan gratuito confirmado.

## Guion por escena

### 1 · Gancho — 0,00 a 3,33 s

- **Imagen**: fondo tinta cálida, retícula tenue, marca de agua “oficio” recortada en el borde derecho. Mateo (gasfitería) en plano medio, grande, al centro-derecha. Entra abriendo los brazos, se toca el pecho y señala arriba con el índice.
- **Texto**: “¿Tienes un / oficio, una / profesión o / un negocio?”, con subrayados dibujados a mano en “oficio”, “profesión” y “negocio”.
- **Cámara**: zoom de 1,04 a 1,09 sobre la cara; la luz de estudio se mueve con el gesto.
- **Audio**: impacto en el frame 0; foley de tela 0,58 s; dos clics de interfaz cuando aparecen los subrayados.
- **Qué cambia respecto de P1-D**: el personaje ya no está quieto junto a las tarjetas; pregunta él.
- **Qué evita**: no dice “emprendedor”, no pone nombre ni negocio al personaje.

### 2 · Talento — 3,33 a 8,23 s

- **Imagen**: fondo crema. Rosa (gastronomía) camina desde la izquierda, se detiene y levanta las manos: un haz de luz sale de la palabra “visibilidad” y le cae encima. Dos figuras de oficio, apagadas y más lejanas, dan profundidad.
- **Texto**: “Dale **visibilidad** / a tu talento.”; pie: “Para quienes ofrecen servicios en Junín.”
- **Cámara**: entra con zoom 1,10 y afloja a 1,00; paneo lateral y rotación leve.
- **Audio**: whoosh de entrada, shimmer cuando se abre el haz, foley en el gesto de las manos.
- **Qué cambia**: la luz ya no es un degradado decorativo: es un objeto de escena que el personaje recibe.
- **Qué evita**: ninguna figura tiene nombre, reseña, precio ni testimonio.

### 3 · Registro — 8,23 a 12,70 s

- **Imagen**: teléfono con la captura real del formulario “Crear Perfil Profesional”. Camila (diseño) entra desde la izquierda y señala con el índice cada campo mientras el foco salta de zona en zona: especialidades → descripción → fotos del trabajo.
- **Texto**: “Presenta / tus servicios / en Servi.” y tres llamadas: “Especialidades · Tu descripción · Fotos de tu trabajo”.
- **Cámara**: zoom 1,00 → 1,09 → 1,11 → 1,13 → 1,02; el teléfono se inclina en perspectiva.
- **Audio**: whoosh, tap en el cristal y un clic por cada salto de campo.
- **Qué cambia**: la mano de Camila acompaña el foco. El gesto y el sonido caen en el mismo frame.

### 4 · Perfil — 12,70 a 17,23 s

- **Imagen**: fondo oscuro. El perfil real flota inclinado a la izquierda con un barrido de luz; Julio (carpintería) entra desde el borde derecho y apoya la mano en el borde del teléfono.
- **Texto**: “Tu perfil también / **podría** / aparecer aquí.”; etiqueta “Perfil profesional” sobre el teléfono.
- **Cámara**: zoom 1,02 → 1,055 → 1,01 con rotación de −0,7° a 0,7° (respiración de cámara).
- **Audio**: whoosh, shimmer y pop cuando aparece la etiqueta.
- **Qué evita**: el perfil es una cuenta de demostración; nombre y contacto ya vienen difuminados desde el catálogo de capturas.

### 5 · Panel — 17,23 a 21,70 s

- **Imagen**: fondo claro. Mateo entra caminando, se planta y señala con el índice las métricas del panel. La insignia “Datos de demostración” está visible desde el primer frame del acto.
- **Texto**: “Gestiona tus / servicios / desde tu **panel**.”
- **Cámara**: zoom 1,03 → 1,08 → 1,02 y paneo hacia la derecha, siguiendo el brazo.
- **Audio**: whoosh, tap en el cristal, swipe al cambiar de tarjeta.
- **Qué evita**: no se muestran cotizaciones ni datos reales; la nota aclara que las cifras son de demostración.

### 6 · Cierre — 21,70 a 27,00 s

- **Imagen**: fondo crema con halo. Logo oficial, “Tu talento / merece / **ser visto.**”, botón “Únete gratis”, “Disponible en Google Play” y la línea “Servi · Junín”. Abajo, el trío (Rosa, Camila, Mateo) se toma de las manos; Mateo levanta el brazo.
- **Cámara**: zoom 1,03 → 1,00, sin paneo: el cierre se queda quieto.
- **Audio**: whoosh de entrada el 21,68 s, riser el 22,06 s, pop en el botón, **sting con el motivo de marca el 24,55 s** y un impacto muy bajo el 26,35 s para cerrar.
- **Qué evita**: no hay promesa de resultados, ni cifras, ni “descarga la app” con enlace.

## Diseño sonoro

- Música: propuesta **A · pulso comercial** (110 BPM, 12 compases, cuatro secciones, sidechain). Comparativa en `p1e-comparison.wav`.
- Veinticuatro efectos ubicados en gestos concretos, no en cortes arbitrarios.
- Ducking por frame: la música baja a 0,34 durante la locución y libera en 0,5 s.
- Master a −14,05 LUFS, TP −1,35 dBTP (objetivo −1,5; el AAC agrega ~0,15 dB).

## Cumplimiento

| Regla | Estado |
|---|---|
| 9:16, 1080 × 1920, 25–30 s, 30 fps | Cumple (27,00 s) |
| $0.00, sin generaciones externas | Cumple |
| Textos aprobados de P1-D | Se reutilizan sin cambios |
| Capturas reales saneadas | Sí; mismos derivados que P1-D |
| Panel y estadísticas marcados como demostración | Sí, visible todo el acto |
| Sin promesas de clientes, ingresos ni resultados | Cumple |
| Logo sin alterar | Sí; asset oficial |
| Prototipos A–D intactos | Sí; audio y código propios de P1-E con prefijo `p1e-` |
| Nada publicado | Cumple |
