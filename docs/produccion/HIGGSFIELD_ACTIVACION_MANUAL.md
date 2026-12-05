# Activación manual de Higgsfield

## Cuándo usar este documento

Úsalo solo después de contratar el plan y cuando una campaña tenga autorización explícita de ejecución. Contratar un plan no sustituye la autorización de cada campaña ni permite múltiples variantes por defecto.

## Checklist antes de abrir Higgsfield

- [ ] `facts.md` tiene únicamente claims confirmados.
- [ ] El concepto y guion están aprobados por Alex.
- [ ] Cada escena tiene una sola acción, prompt, negative prompt y continuidad.
- [ ] Se seleccionaron referencias autorizadas y se registraron en `assets.csv`.
- [ ] Está definido el número de clips y una sola variante por clip.
- [ ] Se mostró a Alex herramienta, modelo, formato, duración, variantes, objetivo y costo/consumo visible.
- [ ] Alex autorizó explícitamente la ejecución de esa campaña.

## Secuencia por clip

1. Abrir `scenes/scene-XX/higgsfield-prompt.md` y verificar continuidad con la escena anterior.
2. Cargar solo referencias aprobadas; no subir logos para que la IA los recree.
3. Confirmar modelo, relación 9:16, duración y consumo mostrado por Higgsfield.
4. Generar una variante autorizada manualmente.
5. Guardar el original sin sobrescribir con `higgsfield_model_YYYY-MM-DD_HHMM_scene-XX_v01.ext`.
6. Registrar el resultado, consumo y observaciones en `generation-log.csv`.
7. Marcar PASS/WARNING/BLOCKER de la escena antes de continuar.

## Después de la generación

- Seleccionar el clip por continuidad, anatomía, realismo, encuadre y ausencia de texto/logos falsos.
- Si falla, registrar el fallo. Solicitar nueva autorización antes de otra variante pagada.
- Editar después: logo oficial, texto, CTA y capturas reales; clasificar la pieza final como `MIXTO` cuando corresponda.
- Publicar únicamente de forma manual tras aprobación final.

## Prohibiciones permanentes

No automatizar Higgsfield, usar API, guardar credenciales, generar testimonios, crear pantallas de app, atribuir identidades reales a personas sintéticas ni convertir el pago del plan en una autorización automática.
