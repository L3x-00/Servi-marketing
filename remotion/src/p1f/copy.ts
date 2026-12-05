/**
 * Textos de `Servi-P1-F-Huancayo-3D`.
 *
 * Todo el copy de pantalla vive aquí para que se revise de una sola pasada.
 * Reglas aplicadas:
 * - ninguna promesa de clientes, ingresos o resultados;
 * - «puede», no «podría» (corrección de pronunciación y de sentido);
 * - no se menciona App Store ni Google Play;
 * - las capturas con cifras llevan siempre «Datos de demostración»;
 * - la frase local de cierre es la aprobada: «Huancayo, tu talento merece ser visto.»
 */

export const p1fCopy = {
  location: 'Huancayo · Junín',

  scene01: {
    headline: ['¿Eres de Huancayo', 'y ofreces algún', 'servicio?'],
    caption: 'Huancayo · Junín',
    plate: 'Planteamiento local',
    photoNote: 'Uso interno · foto pendiente de autorización'
  },

  scene02: {
    headline: ['Gasfitero, cerrajero,', 'electricista, profesional', 'o tu negocio.'],
    trades: ['Gasfitería', 'Electricidad', 'Gastronomía', 'Carpintería', 'Diseño', 'Belleza'],
    tag: 'Piloto 3D · gasfitero',
    caption: 'Oficios y profesiones de la ciudad.',
    plate: 'Oficios y profesiones'
  },

  scene03: {
    headline: ['¿Quieres que más', 'personas conozcan', 'tu trabajo?'],
    caption: 'Dale visibilidad a tu talento.',
    plate: 'Descubre Servi'
  },

  scene04: {
    headline: ['Tu perfil también', 'puede', 'aparecer aquí.'],
    ring: 'Perfil profesional',
    caption: 'Crea tu perfil profesional.',
    plate: 'Perfil público'
  },

  scene05: {
    headline: ['Gestiona tus servicios', 'y consulta la actividad', 'desde tu panel.'],
    demoBadge: 'Datos de demostración',
    demoNote: 'Las cifras de estas pantallas son de demostración.',
    caption: 'Servicios publicados en tu perfil.',
    plate: 'Panel del proveedor'
  },

  scene06: {
    headline: ['Huancayo,', 'tu talento', 'merece ser visto.'],
    cta: 'Regístrate hoy en Servi.',
    brandLine: 'Servi · Huancayo'
  }
} as const;
