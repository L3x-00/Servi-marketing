# Revisión

## Estado

Clip B (S2, cocinera) fue generado y descartado como **prueba creativa rechazada**. No se usa en la pieza final y no se generan más variantes hasta nueva autorización de Alex.
Clip A, Clip C y Clip D: no generados.

La generación de video con IA queda en pausa. La fase activa es la integración del sistema de edición y renderizado local (Remotion), documentada en `docs/produccion/REMOTION.md`.

### Clip B — datos de la generación (evidencia)

- Archivo: `storage/generations/flovia/2026-07-19_captacion-general-proveedores-junin/s02/mm_h3video_20261202-001738_s02_v1.mp4`
- Bytes: 1 497 013 · SHA-256: `0BDCFEE1D12B92C50B3B71C61D6857A0C13A881908DA114C2AE5F52DD74E7AA8`
- Video: `avc1` 768×1344 · 4.459 s · 107 fotogramas
- Audio: pista `mp4a` de 4.482 s presente (contenido sin verificar)
- `generation_id`: `79fcbc68-ea2b-4e6f-96d2-5694de6f33fe`
- Costo: $0.00 (ventana gratuita). Log: `FLV-2026-12-01-003`.
- Clasificación: `SINTETICO`. Uso: solo como referencia histórica del proveedor; no se publica.

### Desviaciones técnicas observadas

- Duración real 4.46 s, no 4.00 s.
- Proporción entregada 768×1344 (0.571), no 9:16 exacta (0.5625).
- Pista de audio no solicitada.

Estas desviaciones quedan registradas como aprendizaje del proveedor, no como tareas pendientes: el clip no se edita.

## Datos

- [ ] Hechos verificados.
- [ ] Público correcto: proveedores generales de la región Junín.
- [ ] Ubicación correcta.
- [ ] Funciones disponibles.

## Visual

- [ ] Variedad de servicios.
- [ ] Realista.
- [ ] Natural.
- [ ] Sin artefactos.
- [ ] Logo original agregado en edición.
- [ ] Captura real agregada en edición si corresponde.
- [ ] Legibilidad correcta.

## Legal y autorización

- [ ] Sin datos privados.
- [ ] Sin teléfonos visibles.
- [ ] Sin DNI.
- [ ] Sin testimonios.
- [ ] Sin promesas de clientes.
- [ ] Sin App Store.

## Aprobación

- Estado: rechazado como prueba creativa
- Aprobado por:
- Fecha:
- Cambios solicitados: no se continúa con este enfoque; la generación queda en pausa.

---

## Revisión técnica del corte P1-D (2026-12-02)

El cuarto prototipo (`Servi-P1-D-Talento`) está renderizado y normalizado, pero **no aprobado**: la revisión creativa es de Alex.

| Punto | Resultado técnico |
|---|---|
| Hechos | Solo filas CONFIRMADO de `facts.md`; sin cifras ni testimonios |
| Público y ubicación | Proveedores de Junín; “Junín · Perú” en pantalla |
| Funciones | Registro, perfil profesional, panel y estadísticas reales |
| Capturas | Reales y saneadas; panel y estadísticas con “Datos de demostración” |
| Datos privados | Sin teléfonos, DNI ni nombres; perfiles de terceros descartados |
| Logo | Oficial, sin recolorear |
| Promesas | Sin clientes, ingresos, resultados ni liderazgo |
| Tienda | Solo Google Play |
| Audio | −14,1 LUFS, voz sintética local, música original |
| Legibilidad | Revisada en frames del MP4 final (2, 5, 7, 11, 16, 21, 23, 26 y 27 s) |

Documentos de esta revisión:

- `guion-p1d-talento.md`
- `storyboard-p1d-talento.md`
- `docs/produccion/CAPTURAS_APP_CATALOGO.md`
- `docs/produccion/PERSONAJES.md`
- `docs/produccion/AUDIO.md`
- `reports/2026-12-02_p1d-talento-implementacion.md`

Pendiente de Alex: voz, música, personajes y la frase “Tu talento merece ser visto” en `brand/approved-messages.md`.

---

## Revisión técnica del corte P1-E (2026-12-02)

El quinto prototipo (`Servi-P1-E-Talento-Pro`) está renderizado y normalizado, pero **no aprobado**: la revisión visual y auditiva es de Alex. No reemplaza a P1-D.

| Punto | Resultado técnico |
|---|---|
| Hechos | Mismos textos aprobados de P1-D; sin cifras ni testimonios |
| Público y ubicación | Proveedores de Junín; “Junín · Perú” en pantalla |
| Funciones | Registro, perfil profesional, panel y estadísticas reales |
| Capturas | Los mismos diez derivados saneados; panel y estadísticas con “Datos de demostración” |
| Datos privados | Sin teléfonos, DNI ni nombres; perfiles de terceros descartados |
| Logo | Oficial, sin recolorear; 230 px en el cierre |
| Promesas | Sin clientes, ingresos, resultados ni liderazgo |
| Tienda | Solo Google Play |
| Audio | −14 LUFS, voz sintética local, música original con tres propuestas y diez efectos |
| Animación | Rig articulado: cabeza, brazos, manos, torso y piernas independientes |
| Legibilidad | Revisada en frames del MP4 final (0,6 a 26,6 s) |
| Duración | 27,10 s (810 frames) |

Documentos de esta revisión:

- `guion-p1e-talento-pro.md`
- `storyboard-p1e-talento-pro.md`
- `docs/produccion/RIG_2D.md`
- `docs/produccion/AUDIO_EVOLUCION.md`
- `reports/2026-12-02_p1e-comparativa-p1d.md`
- `reports/2026-12-02_p1e-pruebas-rendimiento.md`

Pendiente de Alex: elegir la música definitiva entre A, B y C, y aprobar la puesta en escena de los seis actos.
