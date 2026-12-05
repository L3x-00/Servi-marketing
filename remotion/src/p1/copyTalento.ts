/**
 * Textos del cuarto concepto (P1-D "Tu talento merece ser visto").
 *
 * Fuentes:
 * - `brand/approved-messages.md`
 * - `facts.md` de la campaña (solo filas CONFIRMADO)
 * - guion y concepto solicitados por Alex en la Fase 3
 *
 * Reglas aplicadas:
 * - ninguna promesa de clientes, ingresos o resultados;
 * - ninguna cifra de proveedores;
 * - ninguna persona sintética con nombre, negocio ni testimonio;
 * - las capturas del panel y de estadísticas se acompañan siempre de la
 *   marca de datos de demostración.
 */

export const talentoCopy = {
  location: 'Junín · Perú',
  plate: {
    question: 'Planteamiento',
    craft: 'Oficios y profesiones',
    register: 'Registro de proveedores',
    profile: 'Perfil profesional',
    panel: 'Panel del proveedor',
    close: 'Cierre'
  },

  question: {
    lines: ['¿Tienes un', 'oficio, una', 'profesión o', 'un negocio?'],
    caption: 'Plataforma local · Junín'
  },

  craft: {
    headline: ['Dale visibilidad', 'a tu talento.'],
    caption: 'Para quienes ofrecen servicios en Junín.',
    trades: [
      'Gasfitería y electricidad',
      'Gastronomía',
      'Carpintería',
      'Diseño y servicios digitales',
      'Mecánica y transporte',
      'Belleza y estética'
    ]
  },

  register: {
    headline: ['Presenta', 'tus servicios', 'en Servi.'],
    callouts: ['Especialidades', 'Tu descripción', 'Fotos de tu trabajo'],
    caption: 'Crea tu perfil en Servi.'
  },

  profile: {
    headline: ['Tu perfil también', 'podría', 'aparecer aquí.'],
    ringLabel: 'Perfil profesional',
    caption: 'Crea tu perfil profesional.'
  },

  panel: {
    headline: ['Gestiona tus', 'servicios', 'desde tu panel.'],
    /** Obligatoria cuando se muestran métricas del panel o estadísticas. */
    demoBadge: 'Datos de demostración',
    demoNote: 'Las cifras de estas pantallas son de demostración.',
    caption: 'Servicios publicados en tu perfil.'
  },

  end: {
    headline: ['Tu talento', 'merece', 'ser visto.'],
    cta: 'Únete gratis',
    store: 'Disponible en Google Play',
    brandLine: 'Servi · Junín'
  }
} as const;

/**
 * Ventanas de recorte sobre las capturas saneadas.
 *
 * Los archivos viven en `storage/assets/capturas-app/saneadas/`; el manifiesto
 * de saneamiento está en esa misma carpeta. Nunca se recorta sobre el original.
 */
export const CAPS = {
  registro: { file: 'capturas/registro_proveedor.png', width: 623, height: 1280 },
  perfil: { file: 'capturas/proveedor_perfil.png', width: 623, height: 1280 },
  panel: { file: 'capturas/proveedor_panel.png', width: 875, height: 1798 },
  estadisticas: { file: 'capturas/proveedor_estadisticas.png', width: 875, height: 1798 },
  inicio: { file: 'capturas/cliente_inicio_top.png', width: 622, height: 254 },
  categorias: { file: 'capturas/cliente_categorias.png', width: 622, height: 64 }
} as const;

/** Zonas del formulario real, medidas sobre la captura de 623x1280. */
export const ZONAS = {
  especialidades: { x: 44, y: 196, width: 536, height: 430 },
  descripcion: { x: 44, y: 336, width: 536, height: 430 },
  fotos: { x: 44, y: 892, width: 536, height: 348 }
} as const;
