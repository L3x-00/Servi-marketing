# Comandos locales

- `npm run campaign:new -- --name "Nombre" --type provider-acquisition`
- `npm run campaign:scenes -- --id <id> --count 3`
- `npm run campaign:validate -- --id <id>`
- `npm run campaign:production-list -- --id <id>`
- `npm run campaign:move -- --id <id> --to awaiting-concept-approval`
- `npm run production:readiness -- --id <id>`
- `npm run project:status`

Video local (Remotion + FFmpeg):

- `npm run video:readiness` — audita el entorno sin renderizar.
- `npm run video:assets` — sincroniza los assets oficiales con SHA-256 (`-- --check` para verificar).
- `npm run video:studio` — abre Remotion Studio.
- `npm run video:compositions` — lista las composiciones.
- `npm run video:check` — TypeScript + ESLint del proyecto Remotion.
- `npm run video:render` — renderiza la prueba técnica en los tres formatos.
- `npm run video:render -- --id <composicion> --campaign <id>` — renderiza una pieza concreta.

Los comandos de video no consumen créditos, no llaman APIs externas y no publican: renderizan localmente lo que ya está definido en código. La generación con IA sigue siendo manual y sujeta a autorización.
