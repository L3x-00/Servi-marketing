# Motor de prompts de Servi

## 1. Propósito del documento

Este documento define el sistema oficial para crear prompts visuales y audiovisuales de Servi.

Debe utilizarse para preparar instrucciones destinadas a:

* ChatGPT Images;
* Higgsfield;
* herramientas de edición;
* herramientas de animación;
* generación de fondos;
* creación de escenas narrativas;
* adaptación de fotografías;
* composición de mockups;
* producción de Reels;
* generación de elementos secundarios.

El objetivo es evitar prompts improvisados, ambiguos o inconsistentes.

Cada prompt debe traducir una estrategia aprobada en una instrucción clara, verificable y ejecutable.

---

# 2. Alcance del motor

Este motor puede crear prompts para:

* fotografía comercial;
* fotografía documental;
* escenas urbanas;
* escenas domésticas;
* proveedores ficticios;
* clientes ficticios;
* fondos para publicaciones;
* composiciones publicitarias;
* edición de proveedores reales;
* mockups de celulares;
* videos verticales;
* clips cinematográficos;
* movimientos de cámara;
* transiciones;
* escenas humorísticas;
* contenido educativo;
* contenido de reconocimiento de marca.

Este motor no autoriza la generación.

Solo prepara las instrucciones necesarias para producir después de la aprobación de Alex.

---

# 3. Principio general

Un buen prompt no debe limitarse a describir una imagen atractiva.

Debe definir:

1. Objetivo.
2. Público.
3. Acción principal.
4. Tipo de contenido.
5. Contexto.
6. Sujeto.
7. Composición.
8. Iluminación.
9. Estilo.
10. Realismo.
11. Formato.
12. Restricciones.
13. Elementos que se añadirán después.
14. Elementos que nunca deben generarse.

---

# 4. Jerarquía de instrucciones

Todo prompt debe respetar este orden:

1. `AGENTS.md`
2. `../marca/DIRECCION_CREATIVA.md`
3. `../contenido/BIBLIOTECA_DE_CAMPAÑAS.md`
4. `facts.md`
5. `assets.csv`
6. `brief.md`
7. `script.md`
8. `storyboard.md`
9. `prompts.md`
10. Instrucción puntual de generación.

Cuando exista una contradicción, prevalece el documento ubicado más arriba.

---

# 5. Clasificación obligatoria

Antes de escribir un prompt, el contenido debe clasificarse.

## 5.1 REAL

Contenido basado únicamente en material real.

Ejemplos:

* fotografía de un proveedor;
* captura de la aplicación;
* fotografía del local;
* video grabado;
* logo oficial.

## 5.2 SYNTHETIC

Contenido completamente generado.

Ejemplos:

* cliente ficticio;
* hogar generado;
* problema doméstico representado;
* fondo urbano inventado;
* personaje narrativo.

## 5.3 MIXED

Contenido que combina elementos reales y generados.

Ejemplos:

* proveedor real con fondo extendido;
* captura real dentro de celular generado;
* fotografía real con elementos gráficos;
* persona sintética usando una pantalla real;
* escena generada con logo añadido después.

## 5.4 EDITED_REAL

Fotografía o video real con correcciones controladas.

Ejemplos:

* corrección de iluminación;
* limpieza de fondo;
* ajuste de ropa;
* ampliación de encuadre;
* mejora de color.

La clasificación debe registrarse en los archivos de campaña.

---

# 6. Regla de los assets reales

Ningún prompt debe pedir a la IA que reproduzca de memoria:

* el logo;
* el isotipo;
* la interfaz;
* un proveedor;
* un negocio;
* una fotografía;
* una pantalla;
* un documento;
* un uniforme real;
* un letrero;
* una herramienta específica.

Cuando exista un asset real, deberá usarse como referencia directa o añadirse durante la edición.

---

# 7. Regla del logo

El logo de Servi nunca debe describirse para que la IA lo genere.

Los prompts deben incluir una indicación como:

> Dejar una zona limpia y con suficiente contraste para insertar posteriormente el logo oficial de Servi durante la edición.

También deben incluir:

> No generar logos, marcas, isotipos, letras ni símbolos similares.

El logo se añadirá después en Canva o mediante una herramienta controlada.

---

# 8. Regla de la interfaz

Cuando se muestre la aplicación o la web:

* utilizar una captura real;
* no inventar botones;
* no cambiar textos;
* no crear perfiles;
* no modificar precios;
* no inventar notificaciones;
* no alterar funciones.

El prompt debe especificar:

> El celular debe mostrar una zona de pantalla limpia o utilizar la captura real proporcionada. No generar una interfaz ficticia.

---

# 9. Estructura oficial de prompt para imágenes

Toda instrucción visual debe seguir esta estructura:

```text
TIPO DE CONTENIDO:
OBJETIVO:
PÚBLICO:
ESCENA:
SUJETO PRINCIPAL:
ACCIÓN:
ENTORNO:
COMPOSICIÓN:
DISTANCIA DE CÁMARA:
ÁNGULO:
ILUMINACIÓN:
ESTILO VISUAL:
REALISMO:
VESTUARIO:
EXPRESIÓN:
ELEMENTOS SECUNDARIOS:
ESPACIO PARA TEXTO:
FORMATO:
CALIDAD:
RESTRICCIONES:
ELEMENTOS QUE SE AÑADIRÁN DESPUÉS:
```

No todos los campos deben ser visibles en la versión final, pero deben resolverse antes de generar.

---

# 10. Estructura oficial de prompt para video

```text
TIPO DE VIDEO:
OBJETIVO:
DURACIÓN:
FORMATO:
ESCENA INICIAL:
ACCIÓN PRINCIPAL:
SECUENCIA:
PERSONAJES:
ENTORNO:
MOVIMIENTO DE CÁMARA:
MOVIMIENTO DEL PERSONAJE:
RITMO:
ILUMINACIÓN:
ESTILO:
NARRACIÓN:
TEXTO EN PANTALLA:
MÚSICA:
TRANSICIONES:
FOTOGRAMA FINAL:
RESTRICCIONES:
ASSETS REALES:
CARPETA DE SALIDA:
```

---

# 11. Niveles de detalle

## 11.1 Prompt corto

Se utiliza para:

* variaciones simples;
* fondos;
* objetos;
* ampliaciones menores;
* correcciones puntuales.

## 11.2 Prompt completo

Se utiliza para:

* campañas;
* imágenes principales;
* escenas narrativas;
* fotografías comerciales;
* Reels;
* clips con personas.

## 11.3 Prompt técnico

Se utiliza cuando existe:

* composición compleja;
* integración de captura;
* edición real;
* movimiento de cámara;
* continuidad entre escenas;
* múltiples restricciones;
* riesgo de alterar un proveedor real.

---

# 12. Sistema de referencias

Cada prompt debe identificar claramente las referencias.

Ejemplo:

```text
REFERENCIA 1:
Fotografía real del proveedor.

REFERENCIA 2:
Captura real del perfil de Servi.

REFERENCIA 3:
Documento de identidad visual.

USO:
Mantener el rostro y la identidad de la referencia 1.
Insertar la referencia 2 en edición posterior.
Utilizar la referencia 3 solo para colores y estilo, no para recrear el logo.
```

---

# 13. Referencias de personas reales

Cuando se edite un proveedor real, el prompt debe indicar:

* mantener identidad;
* mantener proporciones faciales;
* mantener edad aparente;
* mantener tono de piel;
* mantener contextura corporal;
* mantener peinado base;
* conservar rasgos;
* no modificar expresión de forma extrema;
* no reemplazar manos si no es necesario;
* no cambiar su oficio.

Debe utilizarse una instrucción similar a:

> Mantener exactamente la identidad visual de la persona. No reinterpretar el rostro, no cambiar la estructura facial, no rejuvenecer, no alterar la contextura ni convertirla en una persona diferente.

---

# 14. Ediciones permitidas en personas reales

Se puede solicitar:

* mejora de iluminación;
* corrección de balance de blancos;
* eliminación de objetos distractores;
* limpieza del ambiente;
* mejora moderada de ropa;
* ajuste de postura;
* corrección de arrugas accidentales;
* mejora de cabello sin cambiar el corte;
* corrección mínima de ojos;
* reducción de brillo excesivo;
* ampliación del encuadre;
* adaptación a formato vertical;
* mejora de definición;
* mantenimiento de textura fotográfica.

---

# 15. Ediciones prohibidas en personas reales

No pedir:

* cambiar identidad;
* modificar etnia;
* adelgazar o engordar drásticamente;
* cambiar edad;
* aumentar musculatura;
* cambiar rostro;
* modificar oficio;
* añadir tatuajes no autorizados;
* añadir uniformes falsos;
* poner herramientas que no utiliza;
* cambiar local por uno inexistente;
* crear clientes falsos;
* añadir premios;
* inventar certificados;
* simular resultados;
* modificar contacto;
* inventar testimonios.

---

# 16. Personas sintéticas

Los personajes generados deben representar personas creíbles del contexto peruano.

Se deben definir:

* edad aproximada;
* género;
* ocupación;
* vestimenta;
* actitud;
* contexto;
* ubicación general;
* acción;
* relación con la historia.

Ejemplo:

> Mujer peruana de aproximadamente 32 años, apariencia natural, cabello oscuro recogido, ropa cotidiana, dentro de una cocina familiar de Huancayo, preocupada por una fuga de agua.

No deben describirse de forma estereotipada.

---

# 17. Contexto local

Las escenas de Servi deben reflejar:

* arquitectura peruana;
* interiores creíbles;
* herramientas reales;
* vestimenta cotidiana;
* luz natural;
* negocios locales;
* talleres;
* viviendas;
* calles urbanas;
* clima y materiales coherentes;
* contexto de Junín cuando corresponda.

Evitar:

* casas estadounidenses genéricas;
* ambientes de lujo sin justificación;
* señalización extranjera;
* vehículos con placas irreales;
* enchufes de otros países;
* herramientas futuristas;
* uniformes caricaturescos;
* arquitectura incompatible.

---

# 18. Realismo fotográfico

Las imágenes deben parecer fotografías reales.

Los prompts pueden incluir:

* fotografía tomada con celular moderno;
* iluminación natural;
* profundidad de campo moderada;
* textura de piel real;
* sombras creíbles;
* ruido fotográfico sutil;
* colores naturales;
* enfoque imperfecto controlado;
* composición espontánea;
* reflejos realistas;
* ropa con pliegues naturales.

Evitar abusar de:

* ultra HD;
* hiperdefinición;
* piel plástica;
* enfoque excesivo;
* brillo cinematográfico artificial;
* desenfoque extremo;
* perfección facial;
* simetría irreal;
* estética de banco de imágenes.

---

# 19. Estilo visual de Servi

Los prompts deben priorizar:

* urbano;
* local peruano;
* tecnológico;
* cálido;
* comercial;
* moderno;
* dinámico;
* cercano;
* accesible.

La pieza puede ser cinematográfica, pero no debe parecer una película desconectada de la realidad local.

---

# 20. Iluminación

## Para proveedores reales

Priorizar:

* luz natural lateral;
* iluminación suave;
* contraste moderado;
* rostro claramente visible;
* entorno legible;
* piel natural.

## Para escenas domésticas

Priorizar:

* luz natural de ventana;
* luz cálida interior;
* sombras coherentes;
* ambiente cotidiano.

## Para publicidad

Se permite:

* iluminación comercial;
* luz de contorno;
* contraste;
* fondo ligeramente separado;
* acentos cálidos.

Evitar:

* luces de neón excesivas;
* iluminación azul sin motivo;
* reflejos imposibles;
* múltiples fuentes incoherentes.

---

# 21. Composición

Toda imagen debe tener un punto de atención principal.

El prompt debe definir:

* posición del sujeto;
* dirección de la mirada;
* acción;
* objetos secundarios;
* espacio para texto;
* espacio para logo;
* profundidad;
* fondo.

Ejemplo:

> Colocar al proveedor ligeramente hacia la derecha, dejando el tercio izquierdo limpio para añadir el título y el CTA.

---

# 22. Distancia de cámara

## Primer plano

Para:

* emociones;
* rostro;
* atención inmediata.

## Plano medio

Para:

* proveedor;
* herramientas;
* celular;
* conversación.

## Plano americano

Para:

* proveedor trabajando;
* postura;
* entorno.

## Plano general

Para:

* hogar;
* taller;
* escena narrativa;
* local.

En la mayoría de campañas de proveedores se recomienda un plano medio o americano con distancia aproximada de cámara `+0.5`.

---

# 23. Ángulos

Priorizar:

* altura de ojos;
* ligero ángulo lateral;
* perspectiva natural;
* encuadre documental.

Usar ángulos bajos solo para transmitir autoridad de manera moderada.

Evitar:

* gran angular extremo;
* distorsión;
* cámara demasiado baja;
* cámara cenital sin función;
* poses heroicas exageradas.

---

# 24. Espacio para texto

El prompt debe reservar una zona limpia.

Ejemplos:

* tercio izquierdo;
* parte superior;
* zona inferior;
* fondo desenfocado;
* pared libre;
* área de cielo;
* espacio negativo.

No se debe pedir que la IA genere el texto principal dentro de la imagen.

---

# 25. Formatos oficiales

## Vertical

`9:16`

Uso:

* TikTok;
* Reels;
* historias;
* WhatsApp Estado.

Resolución recomendada:

`1080 × 1920`

## Publicación vertical

`4:5`

Uso:

* Facebook;
* Instagram.

Resolución recomendada:

`1080 × 1350`

## Cuadrado

`1:1`

Resolución:

`1080 × 1080`

## Horizontal

`16:9`

Uso:

* YouTube;
* presentaciones;
* videos web.

## Banner

Definir medidas exactas según necesidad.

---

# 26. Calidad de salida

Se debe solicitar:

* alta resolución;
* anatomía natural;
* manos correctas;
* textura real;
* perspectiva coherente;
* iluminación consistente;
* objetos completos;
* fondo sin artefactos;
* espacio de edición.

No debe pedirse nitidez extrema cuando perjudique el realismo.

---

# 27. Restricciones negativas generales

Cada prompt puede incluir un bloque como:

```text
Evitar:
texto generado,
logos inventados,
marcas,
marcas de agua,
manos deformes,
dedos adicionales,
rostros duplicados,
piel plástica,
proporciones irreales,
herramientas flotantes,
objetos fusionados,
perspectiva incorrecta,
fondos extranjeros,
colores neón excesivos,
ropa con letras falsas,
interfaz inventada,
datos personales,
números telefónicos,
sellos falsos,
certificaciones,
testimonios,
estética infantil.
```

---

# 28. Regla sobre texto generado

La IA no debe generar:

* títulos;
* slogans;
* teléfonos;
* URL;
* nombres;
* botones;
* etiquetas;
* logo;
* precios;
* direcciones;
* testimonios.

Todo texto se añadirá durante la edición.

Excepción:

Texto ambiental irrelevante y no identificable puede tolerarse si no afecta la pieza, pero debe evitarse.

---

# 29. Prompts para captación de proveedores

## Plantilla general

```text
Crear una fotografía comercial realista para una campaña de captación de proveedores de Servi.

Mostrar a un proveedor peruano de [oficio], de aproximadamente [edad], realizando [actividad real] dentro de [entorno].

La escena debe transmitir experiencia, orgullo por su oficio, cercanía y oportunidad de crecimiento digital.

Usar composición vertical 9:16, plano medio o americano, cámara a la altura de los ojos y distancia ligeramente abierta.

Iluminación cálida y natural, ambiente urbano peruano, herramientas reales y ropa funcional.

Colocar al proveedor hacia [lado], dejando espacio limpio en [zona] para añadir después un título, CTA y el logo oficial de Servi.

No generar logo, texto, marcas, números de contacto ni interfaz.

Estilo comercial moderno, cálido, tecnológico y local.

Evitar estética genérica de banco de imágenes, piel artificial, manos deformes, herramientas irreales y ambientes extranjeros.
```

---

# 30. Prompts para captación de clientes

## Plantilla general

```text
Crear una escena narrativa realista para una campaña de Servi dirigida a clientes.

Mostrar a [persona] dentro de [entorno] enfrentando [problema cotidiano].

La expresión debe mostrar [emoción], sin exageración caricaturesca.

Incluir señales visuales claras del problema, manteniendo una escena segura y realista.

La composición debe permitir una transición posterior hacia una captura real de la aplicación Servi.

Formato vertical 9:16, iluminación natural, contexto peruano, ambiente cálido y cotidiano.

Dejar una zona limpia para añadir texto y logo durante la edición.

No generar aplicación, interfaz, logo, texto, marcas, teléfonos ni proveedores identificables.

Evitar dramatismo excesivo, peligro, anatomía incorrecta y apariencia de imagen artificial.
```

---

# 31. Prompts para escenas humorísticas

## Plantilla general

```text
Crear una escena humorística realista y cotidiana ambientada en Perú.

Mostrar a [personaje] intentando [acción], mientras ocurre [situación].

La expresión debe ser divertida y comprensible, pero no infantil ni exagerada.

El humor debe surgir de la situación, no de ridiculizar a la persona, su oficio o su apariencia.

Formato vertical 9:16, ritmo visual claro, composición simple y espacio para texto.

No generar diálogo escrito, logos, marcas, teléfonos ni interfaz.

Evitar caricatura, slapstick peligroso, objetos deformados, gestos extremos y estética de meme genérico.
```

---

# 32. Prompts para educación

## Plantilla general

```text
Crear una composición visual educativa para explicar [función de Servi].

Utilizar la captura real proporcionada como elemento central, sin modificar su contenido.

Colocar la captura dentro de un celular realista o mockup limpio.

Usar fondo cálido, moderno y tecnológico, con elementos mínimos.

Reservar espacio para títulos y pasos numerados que se añadirán posteriormente.

Formato [9:16 / 4:5].

No generar botones nuevos, no alterar la interfaz, no inventar notificaciones, perfiles, precios o funciones.

No generar texto, logo ni marcas.
```

---

# 33. Prompts para confianza

## Plantilla general

```text
Crear una fotografía comercial-documental basada en la fotografía real del proveedor proporcionada.

Mantener exactamente su identidad, rostro, contextura, edad aparente y características personales.

Mejorar únicamente iluminación, composición, presentación del entorno y calidad fotográfica.

Mostrar claramente su oficio mediante herramientas y contexto real, sin inventar actividades, uniformes, certificaciones o clientes.

Formato vertical 4:5.

Dejar espacio limpio para añadir nombre, servicio, ubicación y logo oficial.

No generar texto, teléfono, documentos, sellos, insignias ni elementos de verificación.

La imagen debe transmitir autenticidad, cercanía, experiencia y confianza.
```

---

# 34. Prompts para fondos

## Plantilla general

```text
Crear un fondo publicitario limpio para Servi.

Estilo urbano peruano, moderno, tecnológico y cálido.

Incluir referencias visuales sutiles a distintos servicios locales mediante ambientes y objetos, sin usar texto, íconos flotantes, marcos ni cajas.

Debe funcionar detrás de contenido claro u oscuro.

Mantener bajo contraste en las zonas destinadas a texto.

No generar personas protagonistas, logos, letras, marcas, números ni interfaces.

Formato [indicar].
```

---

# 35. Prompts para integración de celulares

```text
Mostrar a una persona sosteniendo un celular de forma natural.

La pantalla debe estar completamente visible, frontal o con una perspectiva leve que permita insertar posteriormente una captura real.

Los dedos no deben cubrir la pantalla.

La mano debe tener anatomía natural.

No generar contenido en la pantalla.

Usar reflejos moderados y brillo bajo para facilitar la composición posterior.
```

---

# 36. Prompts para extender fotografías

```text
Extender la fotografía proporcionada hacia [dirección].

Mantener continuidad exacta de iluminación, perspectiva, profundidad, textura, arquitectura y color.

No alterar a la persona ni los objetos originales.

Generar únicamente el espacio adicional necesario para adaptar la imagen al formato [9:16 / 4:5].

Dejar una zona limpia para contenido gráfico.
```

---

# 37. Prompts para cambiar fondo de proveedor real

Solo se permite cuando el nuevo entorno sea compatible con su actividad real.

```text
Mantener exactamente a la persona de referencia.

Reemplazar únicamente el fondo por un entorno realista de [taller / obra / negocio] coherente con el servicio real del proveedor.

No crear un local ficticio de lujo.

No añadir nombres comerciales, certificados, empleados, clientes ni maquinaria que el proveedor no posea.

Mantener luz, sombra y perspectiva coherentes.
```

---

# 38. Prompts para video de 10 segundos

```text
Crear un video vertical de 10 segundos para TikTok y Reels.

Objetivo:
[objetivo]

Secuencia:

0–2 segundos:
[gancho visual]

2–6 segundos:
[problema, deseo o actividad]

6–8 segundos:
[aparición conceptual de Servi o espacio para insertar captura real]

8–10 segundos:
[cierre limpio para CTA y logo]

Movimiento de cámara:
[movimiento sencillo]

Estilo:
Comercial, dinámico, cálido y peruano.

Personajes:
[descripción]

No generar texto, logo, interfaz, teléfonos ni marcas.

Evitar movimientos bruscos, deformación facial, cambios de identidad, manos incorrectas y objetos que aparezcan o desaparezcan.
```

---

# 39. Prompts para video de 15 segundos

```text
Crear un video vertical de 15 segundos.

0–3 segundos:
Gancho visual claro.

3–7 segundos:
Desarrollo de la situación.

7–11 segundos:
Descubrimiento o demostración de Servi.

11–15 segundos:
Beneficio y espacio para CTA.

La escena debe tener continuidad visual, personajes estables y movimientos naturales.

Usar estilo comercial dinámico, iluminación cálida y contexto local peruano.

No generar texto, logo, interfaz, teléfonos ni marcas.
```

---

# 40. Movimiento de cámara

Movimientos recomendados:

* acercamiento lento;
* paneo lateral;
* cámara fija con movimiento del personaje;
* seguimiento suave;
* ligera aproximación;
* cambio de foco;
* transición mediante objeto.

Evitar:

* giros extremos;
* zoom rápido sin función;
* cámara flotante;
* movimientos imposibles;
* temblores;
* cambios bruscos de perspectiva.

---

# 41. Movimiento de personajes

Los prompts deben definir acciones simples.

Ejemplos:

* cerrar una llave de agua;
* tomar el celular;
* mirar una pantalla;
* caminar hacia una herramienta;
* trabajar en una estructura;
* servir un plato;
* revisar una instalación;
* abrir una aplicación;
* sonreír ligeramente.

No combinar demasiadas acciones en un clip corto.

---

# 42. Continuidad visual

Cuando una campaña use varias escenas:

* mantener vestuario;
* mantener edad;
* mantener rostro;
* mantener iluminación;
* mantener objetos;
* mantener ubicación;
* mantener momento del día;
* mantener dirección de movimiento;
* mantener color.

Cada escena debe incluir referencias explícitas a la anterior.

---

# 43. Narración

La narración se escribe fuera del prompt visual, pero debe coordinarse con la escena.

Reglas:

* una idea por frase;
* frases cortas;
* ritmo natural;
* lenguaje peruano claro;
* beneficio verificable;
* CTA final.

Ejemplo:

```text
Narración:
“¿Tu trabajo todavía depende solo de recomendaciones?
Crea tu perfil en Servi y muestra tus servicios.
Únete gratis.”
```

---

# 44. Texto en pantalla

El prompt no debe pedir a la IA que genere texto.

En cambio, `prompts.md` debe registrar:

```text
TEXTO 1:
¿Más personas conocen tu trabajo?

TIEMPO:
0:00–0:02

POSICIÓN:
Superior izquierda.

TEXTO 2:
Crea tu perfil en Servi.

TIEMPO:
0:06–0:09

POSICIÓN:
Centro inferior.
```

---

# 45. Música

El prompt de video puede describir el estilo:

* ritmo urbano;
* música comercial;
* energía positiva;
* percusión ligera;
* instrumental moderno;
* sonido cálido;
* música dinámica para TikTok.

No se debe solicitar una canción comercial específica sin verificar derechos.

---

# 46. Sonido ambiental

Se pueden incorporar:

* agua;
* herramientas;
* taller;
* tráfico suave;
* pasos;
* notificación genérica;
* puerta;
* cocina;
* ambiente de negocio.

Los sonidos deben reforzar la escena.

---

# 47. Transiciones

Transiciones recomendadas:

* corte directo;
* movimiento de cámara;
* objeto que cubre el lente;
* cambio mediante celular;
* paneo;
* match cut;
* acercamiento;
* desenfoque breve.

Evitar:

* efectos de presentación;
* transiciones infantiles;
* exceso de destellos;
* cambios aleatorios;
* efectos que dificulten la lectura.

---

# 48. Fotograma final

El último plano debe:

* ser estable;
* durar suficiente;
* dejar espacio para logo;
* dejar espacio para CTA;
* tener buen contraste;
* cerrar la historia;
* permitir edición.

No se debe generar el logo dentro del video.

---

# 49. Plantilla de prompt maestro

```text
NOMBRE DE CAMPAÑA:
[Nombre]

OBJETIVO:
[Objetivo]

PÚBLICO:
[Público]

CLASIFICACIÓN:
[REAL / SYNTHETIC / MIXED / EDITED_REAL]

FORMATO:
[9:16 / 4:5 / 1:1 / 16:9]

HERRAMIENTA:
[ChatGPT Images / Higgsfield]

ASSETS:
[Listado]

ESCENA:
[Descripción]

SUJETO:
[Descripción]

ACCIÓN:
[Descripción]

ENTORNO:
[Descripción]

COMPOSICIÓN:
[Descripción]

CÁMARA:
[Plano, ángulo, distancia]

ILUMINACIÓN:
[Descripción]

ESTILO:
[Descripción]

ESPACIO PARA EDICIÓN:
[Zona]

REALISMO:
[Descripción]

RESTRICCIONES:
[Listado]

ELEMENTOS POSTERIORES:
[Logo, texto, captura, CTA]

SALIDA:
[Ruta]
```

---

# 50. Ejemplo: captación de gasfiteros

```text
NOMBRE:
Tu trabajo merece visibilidad.

OBJETIVO:
Captar gasfiteros independientes de Junín.

PÚBLICO:
Proveedores de gasfitería.

CLASIFICACIÓN:
EDITED_REAL.

ASSET:
storage/assets/providers/photos/david-servicios-generales.jpg

FORMATO:
9:16.

INSTRUCCIÓN:
Crear una fotografía comercial realista basada en la imagen real de David.

Mantener exactamente su identidad, rostro, edad aparente, tono de piel, cabello y contextura corporal.

Mostrarlo dentro de un entorno realista relacionado con servicios generales y gasfitería, utilizando únicamente elementos coherentes con sus servicios confirmados.

Mejorar iluminación, composición, presentación de ropa y orden visual del ambiente.

Usar plano americano, cámara a la altura de los ojos y distancia ligeramente abierta.

Colocarlo en el lado derecho, dejando el lado izquierdo limpio para añadir el gancho.

Iluminación natural cálida, estilo urbano peruano, profesional y cercano.

No generar textos, logos, teléfonos, insignias, certificaciones ni clientes.

No cambiar su identidad, oficio, uniforme o herramientas.

Dejar espacio inferior para CTA y logo.
```

---

# 51. Ejemplo: cliente con fuga de agua

```text
Crear una escena narrativa vertical 9:16.

Mostrar una cocina familiar en Huancayo.

Una mujer peruana de aproximadamente 32 años intenta controlar una fuga de agua bajo el lavadero mientras sostiene un trapo.

Un balde recoge el agua.

La expresión debe mostrar preocupación natural.

Un niño observa desde la puerta, sin estar cerca del agua.

Colocar un celular apagado sobre una mesa, visible y fácil de reemplazar posteriormente por una pantalla real de Servi.

Usar iluminación natural de mañana, colores cálidos, hogar modesto y creíble.

Composición ligeramente abierta, cámara a la altura de los ojos.

Dejar espacio superior derecho para texto.

No generar logo, texto, marcas, interfaz ni números.

Evitar peligro, inundación extrema, herramientas incorrectas, manos deformes y apariencia artificial.
```

---

# 52. Ejemplo: video humorístico

```text
Crear un video vertical de 10 segundos.

Escena:
Un joven necesita un electricista.

0–2 segundos:
Mira su celular mientras escucha un audio de un familiar que promete enviar un contacto.

2–6 segundos:
Espera, mira el reloj y revisa el celular varias veces.

6–8 segundos:
Hace una expresión de resignación y abre una pantalla vacía preparada para insertar Servi.

8–10 segundos:
Plano limpio del celular con espacio para CTA y logo.

Estilo comercial y humorístico, actuación natural, contexto peruano urbano.

Movimiento de cámara fijo con ligero acercamiento.

No generar texto, interfaz, logo, teléfono ni marcas.

No usar humor ofensivo ni exageración caricaturesca.
```

---

# 53. Proceso de elaboración

Codex debe seguir este orden:

1. Leer la campaña.
2. Validar hechos.
3. Revisar assets.
4. Revisar autorizaciones.
5. Seleccionar patrón.
6. Definir clasificación.
7. Definir herramienta.
8. Crear prompt maestro.
9. Crear restricciones.
10. Definir salida.
11. Presentar para revisión.
12. Esperar autorización.
13. Generar una variante.
14. Registrar resultado.
15. Evaluar.
16. Crear corrección si es necesaria.

---

# 54. Control de créditos

Antes de usar Higgsfield debe registrarse:

* modelo;
* duración;
* cantidad de generaciones;
* resolución;
* assets;
* prompt;
* propósito;
* carpeta de salida;
* autorización.

Por defecto:

* una escena;
* una variante;
* duración mínima viable;
* sin generación simultánea de alternativas.

---

# 55. Registro de generación

Toda generación debe registrarse en:

```text
generation-log.csv
```

Campos recomendados:

```csv
generation_id,date,tool,model,type,prompt_version,asset_reference,output_path,status,credits_used,approved,notes
```

Estados:

* `PLANNED`
* `AUTHORIZED`
* `GENERATED`
* `REJECTED`
* `APPROVED`
* `ARCHIVED`

---

# 56. Revisión de resultados

Cada resultado debe evaluarse según:

* identidad;
* anatomía;
* manos;
* herramientas;
* contexto local;
* realismo;
* composición;
* iluminación;
* formato;
* espacio para texto;
* continuidad;
* restricciones;
* coherencia con Servi.

---

# 57. Motivos de rechazo

Rechazar si:

* modifica un rostro real;
* inventa el logo;
* genera texto;
* muestra teléfono;
* inventa interfaz;
* crea una función inexistente;
* parece extranjero;
* presenta manos incorrectas;
* fusiona herramientas;
* cambia el oficio;
* muestra peligro;
* exagera emociones;
* parece caricatura;
* tiene exceso de elementos;
* no deja espacio para edición;
* no respeta formato;
* no coincide con la campaña.

---

# 58. Corrección de prompts

Cuando el resultado falle, no se debe reescribir todo sin análisis.

Registrar:

1. Qué salió mal.
2. Qué instrucción faltó.
3. Qué instrucción fue ambigua.
4. Qué elemento debe mantenerse.
5. Qué elemento debe cambiar.
6. Qué restricciones deben reforzarse.

Ejemplo:

```text
Mantener:
rostro, postura, herramientas y fondo.

Corregir:
mano derecha, color de zapatillas y espacio superior.

No modificar:
identidad, ropa, iluminación y encuadre.
```

---

# 59. Versionado

Cada prompt debe tener versión.

Ejemplo:

```text
prompt-image-v1
prompt-image-v2
prompt-video-v1
prompt-video-v2
```

La versión siguiente debe indicar los cambios.

---

# 60. Criterio de finalización

Un prompt está listo cuando:

* tiene un objetivo;
* tiene un público;
* corresponde a un patrón;
* usa datos reales;
* identifica assets;
* define formato;
* define composición;
* define estilo;
* define restricciones;
* reserva espacio de edición;
* no solicita texto;
* no solicita logo;
* no inventa interfaz;
* no promete resultados;
* tiene carpeta de salida;
* fue aprobado.

---

# 61. Regla final

El prompt debe controlar la herramienta, no depender de que la herramienta interprete libremente la marca.

Cuando exista una referencia real, debe conservarse.

Cuando un elemento pueda añadirse de forma precisa durante la edición, no debe generarse.

Cuando una generación implique riesgo de falsedad, debe reemplazarse por una representación conceptual.

La calidad no depende de añadir más adjetivos.

Depende de definir con claridad:

* qué debe aparecer;
* qué debe permanecer;
* qué debe cambiar;
* qué nunca debe generarse;
* para qué será utilizada la pieza.
