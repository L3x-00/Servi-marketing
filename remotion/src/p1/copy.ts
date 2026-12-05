/**
 * Textos de los tres conceptos de la campaña P1.
 *
 * Todo lo que aparece aquí proviene de:
 * - `brand/approved-messages.md`
 * - `facts.md` de la campaña (hechos CONFIRMADO)
 * - `brief.md` (patrón "Tu trabajo merece visibilidad")
 *
 * No se agregaron promesas, cifras, testimonios ni nombres de terceros.
 * Las categorías son genéricas y no identifican a ningún proveedor real.
 */

export const p1Copy = {
  brandLine: 'Servi · Junín',
  cta: 'Únete gratis.',
  /** Etiqueta del botón: sin punto final para que se lea como acción. */
  ctaButton: 'Únete gratis',

  indice: {
    topRight: 'Junín · Perú',
    headline: ['Tu trabajo', 'merece', 'visibilidad.'],
    caption: 'Para quienes ofrecen servicios en Junín.',
    categories: [
      'Gasfitería y electricidad',
      'Carpintería y cerrajería',
      'Gastronomía',
      'Contabilidad y diseño',
      'Mecánica y transporte'
    ],
    darkHeadline: ['Tu servicio', 'también tiene', 'un lugar', 'en Servi.'],
    deviceCaption: ['Crea tu perfil', 'y presenta tus servicios.'],
    crops: ['Especialidades', 'Tu descripción', 'Fotos de tu trabajo'],
    endHeadline: ['Crea tu perfil', 'en Servi.']
  },

  ruta: {
    location: 'Junín',
    nodes: ['Gasfitería', 'Gastronomía', 'Diseño', 'Electricidad'],
    headline: ['Tu servicio', 'también tiene', 'un lugar', 'en Servi.'],
    deviceCaption: ['Crea tu perfil', 'y presenta tus servicios.'],
    endHeadline: ['Haz visible', 'lo que sabes hacer.']
  },

  vitrina: {
    hook: ['Tu trabajo', 'en vitrina.'],
    cards: ['Especialidades', 'Tu descripción', 'Fotos de tu trabajo'],
    mid: ['Presenta', 'tus servicios', 'en Servi.'],
    endHeadline: ['Crea tu perfil', 'en Servi.']
  }
} as const;

/**
 * Ventanas de recorte sobre las capturas reales.
 *
 * Son encuadres, no ediciones: el archivo original no se modifica y no se tapa
 * ni se agrega ningún elemento de la interfaz.
 */
export const CROPS = {
  /** Formulario completo de "Crear Perfil Profesional". */
  registroFull: { x: 0, y: 0, width: 1080, height: 2115 },
  /** Bloque de especialidades del formulario. */
  especialidades: { x: 40, y: 250, width: 1000, height: 250 },
  /** Bloque "Describe tu servicio". */
  descripcion: { x: 40, y: 470, width: 1000, height: 420 },
  /** Bloque de fotos del trabajo. */
  fotos: { x: 40, y: 1470, width: 1000, height: 400 },
  /**
   * Barra de búsqueda del inicio de cliente. El recorte empieza por debajo del
   * saludo personal para no mostrar el nombre del usuario.
   */
  busqueda: { x: 0, y: 270, width: 1080, height: 280 },
  /** Recortes normalizados para la tira editorial de tres piezas. */
  montajeEspecialidades: { x: 40, y: 262, width: 1000, height: 270 },
  montajeDescripcion: { x: 40, y: 520, width: 1000, height: 270 },
  montajeFotos: { x: 40, y: 1500, width: 1000, height: 270 },
  /** Tarjetas 3:2 de la vitrina, alineadas a bloques reales del formulario. */
  cardEspecialidades: { x: 70, y: 300, width: 960, height: 620 },
  cardDescripcion: { x: 70, y: 505, width: 960, height: 620 },
  cardFotos: { x: 70, y: 1500, width: 960, height: 620 }
} as const;
