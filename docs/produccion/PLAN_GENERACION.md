# Plan de generación audiovisual — P1

Plan para pasar del prototipo actual a una versión con personajes 3D y, si Alex lo autoriza, algún plano generado. **Hoy no se ejecutó ninguna generación externa y el gasto es $0.00.** Este documento ordena qué se generaría, en qué orden y con qué controles para que el gasto —si alguna vez lo hay— sea mínimo.

- Prototipo vigente: `Servi-P1-D-Talento` (28,10 s, 1080 × 1920, 30 fps).
- Estado del gasto: Flovia en `$0.00`, `not_charged`; sin uso de Higgsfield ni MiniMax.
- Regla heredada de `AGENTS.md`: no se consume nada sin autorización expresa, y no se genera más de una variante paga por recurso.

## 1. Lo que ya está resuelto a costo cero

| Recurso | Cómo se resolvió | Reemplazable |
|---|---|---|
| Seis personajes | SVG por capas en `remotion/src/p1/Character.tsx` | Sí: mismos nombres de archivo y props |
| Música | Síntesis en `scripts/build-audio.mjs` | No hace falta |
| Efectos | Síntesis en el mismo script | No hace falta |
| Locución | Piper local, voz `es_MX-claude-high` | Sí, regenerando 6 líneas |
| Capturas de la app | Reales, saneadas en `storage/assets/capturas-app/saneadas/` | No se generan |
| Logo | Asset oficial | Nunca se genera |
| Animación, cámara, transiciones | Remotion | — |

El prototipo es publicable como está si Alex aprueba voz, música y personajes. La generación externa es una **mejora opcional**, no un requisito.

## 2. Principio de optimización

1. **Primero lo que más se ve.** Los personajes ocupan el 40 % del metraje (escena 02 completa y bordes del cierre). Es el único recurso donde un render 3D cambia la percepción.
2. **Una variante por recurso.** Nada de “probar cuatro y elegir”. Se aprueba el prompt, se genera una vez, se evalúa.
3. **Lo que ya funciona no se regenera.** Música, locución, capturas y logo quedan.
4. **Reutilizar antes de generar.** Los seis personajes se usan en tarjetas, en la portada y en el cierre: un set de seis rinde en tres escenas.
5. **El video generativo es el último gasto.** Aporta menos que un buen still con animación de cámara y cuesta más.

## 3. Etapas

### Etapa 0 — Base actual (hecha, $0.00)

Entrega el corte completo. No depende de nada externo. Sirve para aprobar guion, ritmo, claims y dirección de arte antes de gastar.

**Criterio de salida**: Alex aprueba guion y dirección, o pide cambios que se hacen en Remotion sin costo.

### Etapa 1 — Seis personajes 3D (mejora principal)

| Campo | Valor |
|---|---|
| Herramienta propuesta | Generación de imagen vía Flovia / MiniMax H3 Image, o el proveedor que Alex elija |
| Formato | Vertical 9:16 nativo (1536 × 2720 en MiniMax) |
| Cantidad | **6 imágenes**, una por oficio |
| Variantes | 1 por personaje |
| Fondo | Crema `#FAF7F2` liso, para recortar |
| Encuadre | Plano medio, de cintura hacia arriba, centrado, aire arriba |
| Salida esperada | PNG/JPEG con fondo plano; se recorta en posproducción |
| Integración | Reemplaza el `<Character>` de cada tarjeta; el resto del plano no se toca |
| Costo | Solo ventana gratuita; sin compra de créditos |

Prompts base y variantes por personaje: `docs/produccion/PERSONAJES.md`, sección “Prompts para una fase 3D autorizada”.

**Criterios de aceptación** (se revisan antes de generar el siguiente):

- Se reconoce el oficio por el vestuario y el objeto, sin leer la etiqueta.
- No hay logos, marcas de herramienta, uniformes oficiales ni texto.
- La piel y la tela tienen volumen, sin poros ni hiperrealismo.
- La luz viene de arriba a la izquierda y hay borde cálido a la derecha.
- El encuadre permite recortar a 252 px de ancho sin cortar la cara.
- Ningún personaje se parece a una persona real conocida.

**Riesgo**: los seis tienen que parecer del mismo set. Si el proveedor no mantiene estilo entre llamadas, se genera un “sheet” de referencia y se usa como descripción textual fija; si aun así deriva, se acepta el set SVG actual.

### Etapa 2 — Animación de los personajes (opcional)

No requiere IA: el rig SVG actual (respiración, parpadeo, boca, brazos) se aplica igual sobre un PNG recortado con capas separadas. Si el render 3D llega en una sola pieza, se anima por transformación (balanceo, escala, parallax) y se pierde el parpadeo.

| Opción | Costo | Resultado |
|---|---|---|
| A. PNG único + transformación | $0 | Correcto para tarjetas pequeñas |
| B. PNG con capas (cabeza, brazos, boca) | $0 | Parpadeo y saludo; requiere recorte manual |
| C. Video generado por personaje | ventana gratuita / a confirmar | Más vivo, pero sin control fino y con riesgo de deriva |

Recomendación: **B**. C se reserva para el gancho si Alex quiere un plano de apertura con movimiento real.

### Etapa 3 — Plano generado del gancho (opcional, último)

| Campo | Valor |
|---|---|
| Herramienta | MiniMax H3 Video vía Flovia (solo texto, sin imagen inicial) |
| Duración | 4 s (el mínimo; alcanza para el gancho) |
| Formato | 768P vertical; se escala a 1080 × 1920 |
| Cantidad | 1 clip |
| Audio | No trae; música y voz van en Remotion |
| Integración | Fondo de la escena 01, detrás del titular; el personaje SVG/3D queda delante |
| Riesgo | Deriva de identidad y de cámara; un solo movimiento por clip |

Si el clip no coincide con el personaje de la escena, se descarta y el gancho sigue como está. No se reintenta con otro `operation_id` sin autorización: eso se factura de nuevo.

### Etapa 4 — Nada más

No se genera: logo, interfaz, capturas, testimonios, reseñas, precios, fotos de locales, voz clonada, Ofi. Cualquiera de esos puntos está prohibido por `docs/POLITICA_REALIDAD_IA.md`, `docs/MARCA_SERVI.md` o `facts.md`.

## 4. Orden de ejecución

```text
0. Aprobación de Alex (guion + dirección + voz + música)   ← estamos acá
1. Set de 6 personajes (1 variante c/u)
2. Revisión y recorte
3. Reemplazo en Remotion + render de prueba
4. ¿Hace falta movimiento real en el gancho?
   ├─ No → publicar el corte con stills animados
   └─ Sí → 1 clip de 4 s + revisión
5. Render final normalizado + revisión de Alex
```

Cada paso se detiene si el anterior no cumple los criterios. No se generan los seis personajes de golpe: primero uno, se evalúa el estilo, y recién entonces los cinco restantes.

## 5. Control de gasto

| Regla | Cómo se aplica |
|---|---|
| Presupuesto | $0.00. Solo ventana gratuita; no se compran créditos ni planes |
| Variantes | 1 por recurso; el re-roll necesita autorización nueva |
| Idempotencia | `operation_id` fijo y registrado antes de enviar; si queda `pending`, se consulta, no se regenera |
| Registro | Cada intento va a `generation-log.csv` con `operation_id`, `lookup_id`, ruta y consumo |
| Rechazo previsto | Si la cuota no cubre la llamada, el proveedor rechaza antes de cobrar (`free_only_exhausted`); no se insiste |
| Medición | Después de cada clip se lee el porcentaje de ventana usado y se decide si se sigue |

## 6. Autorización

Antes de ejecutar cualquier herramienta paga, se muestra a Alex:

- herramienta y modelo;
- formato y duración;
- cantidad de variantes;
- objetivo de la pieza;
- costo o consumo estimado, cuando el proveedor lo publica (Flovia no lo publica antes de enviar; se informa después);
- qué pasa si el resultado no sirve.

Y se espera un “sí” explícito. Este documento **no** constituye autorización.

## 7. Recursos que faltan (no se pueden generar)

| Recurso | Por qué falta | Qué desbloquea |
|---|---|---|
| Asset oficial aislado de Ofi (SVG o PNG ≥ 2000 px) | Solo existe dentro de las capturas del panel | Sumar a Ofi como guía en la escena 02 o el cierre |
| Perfil público real con permiso escrito | Los perfiles disponibles son de un negocio identificable | Mostrar la tarjeta tal como la ve el cliente, en lugar de la pantalla de edición |
| Testimonio de un proveedor | No hay autorización registrada | Una variante con voz real; hoy prohibido |
| Voz aprobada | Falta decisión de Alex sobre timbre y acento | Cerrar la locución definitiva |

## 8. Riesgos

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Los seis personajes no comparten estilo | Se nota el collage | Generar uno, aprobar, fijar descripción; si falla, quedarse con el set SVG |
| El video generado no coincide con el personaje | Ruptura de continuidad | Usarlo solo como fondo, nunca como sujeto |
| Deriva de cámara en el clip | Mareo o corte sucio | Un movimiento por clip; clip de 4 s |
| Consumo no previsto | Gasto fuera de presupuesto | Solo cuota gratuita; registro y lectura de estado después de cada llamada |
| Promesa inadvertida en el copy | Riesgo de marca | El copy ya está congelado en `copyTalento.ts` y respaldado en `facts.md` |

## 9. Costo del plan

| Etapa | Costo |
|---|---|
| 0 · Base actual | $0.00, ya ejecutado |
| 1 · Seis imágenes | $0.00 dentro de la ventana gratuita; a confirmar si se agota |
| 2 · Animación | $0.00 (trabajo en Remotion) |
| 3 · Un clip de 4 s | $0.00 dentro de la ventana gratuita; a confirmar |
| 4 · Render y normalización | $0.00 (local) |

El plan no se ejecuta hasta que Alex lo apruebe.
