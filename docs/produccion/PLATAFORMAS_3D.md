# Plataformas de recursos 3D — investigación

Fecha: 2026-12-03. Presupuesto: $0.00. Sin cuentas nuevas, sin APIs pagas.
Cada licencia se verificó en la página oficial citada; lo que no se pudo
verificar queda marcado como pendiente y **no se usa**.

## Matriz

| Plataforma | Qué aporta | Licencia verificada | Descarga | Veredicto |
|---|---|---|---|---|
| **Blender Studio** | Personajes de film riggeados, ropa, texturas, props | **CC BY 4.0** (`creativecommons.org/licenses/by/4.0/`) | Directa, sin cuenta | **Fuente principal de personajes** |
| **MakeHuman / MPFB2** | Malla humana base, targets de morph, rigs (incl. Mixamo) | **CC0 1.0** en assets; addon GPL | GitHub, sin cuenta | **Anatomía y proporciones** |
| **Quaternius** | Personajes estilizados game-ready, librería de animaciones | **CC0** | itch.io (nombre tu precio) | Sí, con paso manual |
| **Poly Haven** | HDRI, PBR, props | **CC0** | Directa, sin cuenta | **Biblioteca de props/HDRI** |
| **ambientCG** | Texturas PBR | **CC0**, sin atribución | Directa, sin cuenta | Biblioteca de materiales |
| **Kenney** | Props y kits de juego | **CC0**, sin atribución | Directa, sin cuenta | Props simples |
| **BlenderKit** | Materiales, props, escenas | CC0 y Royalty Free (comercial sí, no revender) | Addon + cuenta | Viable con cuenta |
| **Sketchfab** | Millones de modelos | CC BY, CC0, Free Standard, editorial | Requiere cuenta | **Descartado como base** |
| **CGTrader** | Mercado | Licencia por ítem | Cuenta | **Descartado** |
| **Poly Pizza** | Low-poly | CC0 / CC BY | Directa | Solo props, no personajes |
| **Mixamo** | Rigs y animaciones | No verificable desde aquí | Cuenta Adobe | **Pendiente de verificación** |

## Evidencia por plataforma

### Blender Studio — aceptada

- Licencia: CC BY 4.0. En la ficha de cada personaje: «The character is free to
  use, provided that you respect the CC-BY license and include the credit».
- Crédito exigido, por ejemplo: `Einar Rig (CC-BY) Blender Foundation | studio.blender.org`.
- Descarga directa por HTTP, sin sesión. Comprobado con Victoria (10,6 MB),
  Ellie (12,1 MB) y Einar (553 MB).
- Permite uso comercial y modificación; obliga a atribuir e indicar cambios.
- Personajes disponibles con rig y expresión facial: Einar, Rex, Phil, Jay,
  Ellie, Victoria.

Además de los personajes de film, Blender Studio publica **bundles de assets**
bajo otra licencia. El bundle **Human Base Meshes v1.4.1** (48,3 MB) es **CC0**:

- Ficha oficial en `blender.org/download/demo-files` (sección Asset Bundles):
  «49 MB - CC0», necesita Blender 4.2 LTS o superior.
- Verificación por pieza en Wikimedia Commons: las mallas están subidas con la
  plantilla `{{cc-zero}}` y autoría nominal — Julien Kaspar (cuerpos
  estilizados), Dan Ulrich (cuerpos realistas, cabeza, mano, pie), Paul
  Kotelevets y Tonatiuh de San Julián (cráneo).
- Contiene cuerpo hombre/mujer estilizado y realista, cabeza, mandíbula, ojo,
  mano y pie, con topología de producción y sin rig ni texturas.
- **La página de demo-files mezcla tarjetas CC0 y CC-BY**: el bundle de mallas
  base es CC0, pero *Ellie Pose Library*, en la misma sección, es CC-BY. Hay que
  comprobar la etiqueta de cada tarjeta, no la de la página.

Es la base recomendada: ver `docs/produccion/CANDIDATOS_BASE_3D.md`.

### MakeHuman / MPFB2 — aceptada

- `LICENSE.ASSETS.md` del repositorio: **CC0 1.0 Universal**.
- El propio `base.obj` declara en cabecera: «This asset was explicitly released
  as CC0 in september 2020».
- Trae rigs con pesos (incluido Mixamo) y targets de morph por separado.
- El addon es GPL: afecta al código, no a la malla que genera.

### Quaternius — aceptada con paso manual

- La ficha del pack indica «License CC0» y «Can be used in personal, educational
  and commercial projects».
- La descarga pasa por itch.io («name your own price»): el POST automatizado
  devuelve «Please select a valid payment method». **Requiere cuenta itch.io**;
  es un paso manual del usuario, no un bloqueo de licencia.

### Poly Haven y ambientCG — aceptadas para biblioteca

- Poly Haven: «All assets … are licensed as CC0, which is effectively Public
  Domain».
- ambientCG: «All assets are released under the Creative Commons CC0 license,
  making them free to use without attribution — even in commercial
  circumstances».
- Prop concreto útil: **Adjustable Wrench** de Mateusz Sadek, 5 390 polys,
  254 mm, CC0.

### Kenney — aceptada

- «All game assets on the asset pages are public domain licensed (CC0)».
- Sin atribución obligatoria.

### BlenderKit — viable con cuenta

- Dos licencias: CC0 y Royalty Free. «Everything you download is available for
  commercial use», pero Royalty Free no permite revender el modelo como modelo.
- Requiere addon y cuenta; no se usó en esta etapa.

### Sketchfab — descartada como base

- Licencias por modelo: CC BY, CC0, «Free Standard» y «editorial». La editorial
  prohíbe uso comercial y promocional.
- Requiere cuenta para descargar.
- Riesgo dominante: la búsqueda de «man character rigged» devuelve
  principalmente **IP de videojuegos y películas** (Fortnite, Spider-Man,
  Iron-Man) y **escaneos de personas reales**.
- Caso concreto evaluado y descartado: «Rigged T-Pose Human Male w 50 Face
  Blendshapes» de Mike Alger (CC BY, 54 683 caras). Es un escaneo del propio
  autor: la licencia cubre el copyright, **no los derechos de imagen** de la
  persona escaneada. No sirve para publicidad.
- Segundo caso: «BLACKSMITH» de Vaibhav Nigam (CC BY, 69 112 caras). Excelente
  calidad, pero es un personaje medieval concreto y **no está riggeado**; sirve
  como referencia, no como base multi-oficio.

### CGTrader — descartada

- Términos: el uso gratuito del sitio es «for your personal, non-commercial
  internal use only, unless specifically licensed to do otherwise».
- La licencia es por ítem y muchas fichas no aclaran uso publicitario.

### Poly Pizza — solo props

- Los modelos se distribuyen bajo la licencia Creative Commons indicada en cada
  ficha (CC0 o CC BY).
- Catálogo declaradamente low-poly: útil para atrezo de fondo, no para el
  personaje.

### Mixamo — pendiente

- Requiere cuenta Adobe. La FAQ oficial (`helpx.adobe.com/creative-cloud/faq/mixamo-faq.html`)
  devuelve 403 desde este entorno, así que **no se pudo verificar el texto**.
- Sin licencia verificada no se usa como base ni como fuente de animaciones.
- Si el usuario confirma la licencia en su cuenta, se incorpora a la biblioteca
  como fuente de animaciones humanoides.

## Reglas derivadas

1. Solo entra lo que tenga licencia escrita y enlazable.
2. CC BY exige crédito visible; CC0 no, pero se registra igual.
3. Nada de IP de juegos, películas o marcas.
4. Nada de escaneos de personas reales sin consentimiento documentado.
5. No se redistribuye el archivo original como asset, aunque la licencia lo
   permita: el recurso se usa dentro de piezas de Servi.
