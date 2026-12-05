# Catálogo de capturas de la app — campaña P1

Registro de las once capturas entregadas para la campaña de captación general de proveedores (Junín), de sus copias saneadas y de lo que se puede y no se puede publicitar con cada una.

- Originales: `storage/assets/capturas-app/` — **no se modifican nunca**.
- Derivados: `storage/assets/capturas-app/saneadas/` — copias recortadas y/o difuminadas.
- Manifiesto con SHA-256 de origen y destino: `storage/assets/capturas-app/saneadas/manifest.json`.
- Copias de trabajo para Remotion: `remotion/public/capturas/` (fuera de Git, generadas por `npm run video:assets`).

## Reglas aplicadas

1. Ningún original se sobrescribe: el saneamiento escribe archivos nuevos con otro nombre.
2. El recorte y el difuminado son **solo de encuadre y privacidad**. No se agrega, borra ni redibuja interfaz.
3. Un dato personal (nombre, teléfono, dirección, descripción escrita por una persona) se difumina o se recorta fuera.
4. Una pantalla con métricas se acompaña siempre de la marca visible **“Datos de demostración”**.
5. Una captura con identidad de un tercero (negocio real, local, teléfono, reseñas) **no se usa** aunque exista.

## Capturas originales

| # | Archivo | Dimensiones | Qué muestra | Utilidad publicitaria | Restricción |
|---|---|---|---|---|---|
| 1 | `cliente/01_inicio_explora.jpg` | 623 × 1280 | Inicio del cliente: buscador, filtros por oficio y grilla de proveedores | Muy alta: es la puerta de entrada que ve el cliente | Saludo con nombre y tarjetas de proveedores reales → solo se usa la cabecera |
| 2 | `cliente/02_lista_oficios.jpg` | 623 × 1280 | Lista de oficios y servicios profesionales | Alta: muestra el catálogo de rubros | Debajo aparecen proveedores reales → se recorta solo la fila de filtros |
| 3 | `cliente/03_perfil_proveedo1.jpg` | 623 × 1280 | Perfil público de un taller mecánico real (portada, teléfono, dirección, reseñas) | Alta, pero **no publicable** | Negocio real identificable, teléfono y dirección reales, fotos del local |
| 4 | `cliente/03_perfil_proveedo2.jpg` | 623 × 1280 | Segunda vista del mismo perfil público | Ninguna | Mismo problema que la anterior |
| 5 | `proveedor/01_panel_principal.png` | 875 × 1798 | Panel del proveedor: visitas, contactos, favoritos, calificación, vista pública y servicios | Muy alta: es el “panel” que pide el guion | Métricas de demostración + nombre de cuenta y “Consultar precio” → se difuminan y se marca “datos de demostración” |
| 6 | `proveedor/02_estadisticas.png` | 875 × 1798 | Estadísticas: contactos, calificación, desglose por canal, contactos por día | Muy alta: demuestra seguimiento | Métricas de demostración → se marca igual que el panel |
| 7 | `proveedor/03_perfil_profesional.jpg` | 623 × 1280 | Edición del perfil profesional (datos, especialidades, visibilidad, disponibilidad) | Muy alta: “presenta tus servicios” | Nombre, contacto y descripción personales → difuminados |
| 8 | `proveedor/04_publicacion_servicios.jpg` | 623 × 1280 | “Mis Servicios”: plan activo, cupo y listado de servicios publicados | Alta: gestionar servicios | Contiene “Cotizaciones”, que la campaña no promociona → se recorta |
| 9 | `registro/01_inicio_sesion.jpg` | 623 × 1280 | Inicio de sesión | Media | Sin datos personales |
| 10 | `registro/02_registro_usuario.jpg` | 623 × 1280 | Creación de cuenta (nombre, correo, contraseña) | Media-alta: el paso previo al registro | Formulario vacío, sin datos personales |
| 11 | `registro/03_registro_proveedor.jpg` | 623 × 1280 | Formulario “Crear Perfil Profesional”: especialidades, descripción, domicilio, ubicación, redes, fotos | Muy alta: es el corazón del mensaje | Formulario vacío: se usa tal cual |

## Copias saneadas

Diez derivados, todos en PNG. La columna “acción” describe exactamente qué se hizo.

| Derivado | Origen | Acción | Uso |
|---|---|---|---|
| `cliente_inicio_top.png` | 1 | Dos ventanas apiladas (0–100 y 205–360); se descarta el saludo personal y se corta antes de la grilla de proveedores | Escena de perfil (buscador del cliente) |
| `cliente_categorias.png` | 2 | Recorte de la fila de filtros (0, 300, 623 × 65) | Reserva; no se usa en el corte final |
| `proveedor_panel.png` | 5 | Recorte completo 875 × 1798 + difuminado del nombre de cuenta y de la línea “Consultar precio” | Escena de panel |
| `proveedor_estadisticas.png` | 6 | Recorte completo, sin difuminados | Escena de panel |
| `proveedor_perfil.png` | 7 | Difuminado de nombre, teléfono y descripción | Escena de perfil |
| `proveedor_plan.png` | 8 | Cabecera (0–300): plan activo y cupo | Reserva |
| `proveedor_servicios.png` | 8 | Lista de servicios (400–1280), sin “Cotizaciones” | Reserva: los servicios incluyen miniaturas de terceros |
| `registro_login.png` | 9 | Sin cambios | Reserva |
| `registro_cuenta.png` | 10 | Sin cambios | Reserva |
| `registro_proveedor.png` | 11 | Sin cambios | Escena de registro (con acercamientos por zonas) |

## Zonas del formulario de registro

Medidas sobre la captura de 623 × 1280 y usadas para el foco animado de la escena 03 (`ZONAS` en `remotion/src/p1/copyTalento.ts`):

| Zona | x, y, ancho, alto | Qué enmarca |
|---|---|---|
| `especialidades` | 44, 196, 536, 430 | Bloque de especialidades y descripción |
| `descripcion` | 44, 336, 536, 430 | Campo “Describe tu servicio” |
| `fotos` | 44, 892, 536, 348 | Bloque de fotos del trabajo |

El foco es un recurso de campaña: un contorno naranja y un velo sobre el resto de la pantalla. No es interfaz de Servi y no se presenta como tal.

## Capturas descartadas y por qué

- **`cliente/03_perfil_proveedo1.jpg` y `03_perfil_proveedo2.jpg`**: identidad completa de un negocio real con teléfono, dirección y fotos del local. Publicarlas exigiría autorización escrita del negocio. Se descartan.
- **Grilla de proveedores del inicio del cliente**: aparece en `01_inicio_explora.jpg` por debajo de la fila de filtros. Se recorta.
- **`mobile_busqueda_proveedores.jpg`** (material anterior): lista con nombres, teléfonos y fotos de terceros; el saneamiento necesario la dejaría irreconocible. Se descarta definitivamente para esta campaña.

## Cómo se regeneran

```bash
node scripts/sanitize-capturas.mjs          # escribe las 10 copias y el manifiesto
node scripts/sanitize-capturas.mjs --check  # verifica que existan
npm run video:assets                        # copia a remotion/public y firma con SHA-256
```

Los trabajos de saneamiento están declarados en `scripts/sanitize-capturas.mjs` (`JOBS`). Para sumar una captura se agrega un trabajo, se documenta en este catálogo y se vuelve a sincronizar.

## Estado

| Punto | Estado |
|---|---|
| Originales intactos | Sí, verificados por SHA-256 en el manifiesto |
| Copias saneadas | 10 de 10 |
| Capturas usadas en el corte final | 5 (inicio, registro, perfil, panel y estadísticas) |
| Capturas reservadas | 5 (categorías, plan, servicios, login y cuenta) |
| Capturas descartadas | 2 (perfiles públicos de terceros) |

Pendiente de decisión de Alex: si se autoriza mostrar un perfil público real con permiso escrito del negocio, la escena 04 podría usar una tarjeta de perfil tal como la ve el cliente, en lugar de la pantalla de edición actual. Hoy no hay autorización registrada y por eso no se usa.
