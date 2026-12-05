/**
 * Textos del piloto P1-G (Mateo, gasfitero).
 *
 * Procedencia de cada frase — ninguna es inventada:
 * - «Tu talento merece ser visto» es la frase de cierre ya aprobada en la fase
 *   4.6 (`remotion/src/p1f/copy.ts`).
 * - «Junín» es el ámbito geográfico autorizado
 *   (`docs/FUNCIONES_PUBLICITABLES.md`).
 * - «Cada trabajo tiene su detalle» es una frase de tono: no afirma cobertura,
 *   precios, resultados ni funciones del producto.
 *
 * No hay teléfono, WhatsApp, dirección, precio ni captura de la app: esos datos
 * todavía no están autorizados, así que viven en `COMMERCIAL` apagados. La
 * composición los dibuja solo cuando reciben un valor aprobado.
 */

export type CommercialData = {
  /** Llamada a la acción. Debe ser una frase aprobada, no una inventada. */
  ctaLabel?: string | null;
  whatsapp?: string | null;
  phone?: string | null;
  location?: string | null;
};

/** Estado por defecto: nada comercial visible. */
export const COMMERCIAL: Required<CommercialData> = {
  ctaLabel: null,
  whatsapp: null,
  phone: null,
  location: null
};

/** ¿Hay algún dato comercial que dibujar? */
export function hasCommercialData(c: CommercialData): boolean {
  return Boolean(c.ctaLabel || c.whatsapp || c.phone || c.location);
}

export const COPY = {
  opening: {
    kicker: 'Junín',
    line: 'Cada trabajo tiene su detalle.'
  },
  closing: {
    /** Palabras de la frase aprobada, en dos líneas. */
    lineA: ['Tu', 'talento'],
    lineB: ['merece', 'ser', 'visto.'],
    /** Palabra que se pinta con el naranja de marca. */
    accent: 'visto.'
  },
  brand: {
    name: 'Servi',
    sub: 'Proveedores de servicios · Junín'
  },
  slate: 'Piloto 4.6.2 · Mateo · revisión interna'
} as const;
