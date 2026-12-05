/**
 * Textos del piloto P2 (cartoon, electricista).
 *
 * Procedencia de cada frase — ninguna es inventada:
 * - «Cada trabajo tiene su detalle» es una frase de tono ya usada en P1-G: no
 *   afirma cobertura, precios, resultados ni funciones del producto.
 * - «Tu talento merece ser visto» es la frase de cierre aprobada en la fase 4.6
 *   (`remotion/src/p1f/copy.ts`).
 * - «Servi · Junín» usa el ámbito geográfico autorizado
 *   (`docs/FUNCIONES_PUBLICITABLES.md`).
 * - «Disponible en Google Play» corresponde a la función publicable
 *   «Servi está disponible en Google Play». No se enlaza ni se promete nada más.
 *
 * No hay teléfono, WhatsApp, dirección, precio ni captura de la app: esos datos
 * siguen sin autorización. La fila comercial existe pero está apagada.
 */

export type P2CommercialData = {
  ctaLabel?: string | null;
  whatsapp?: string | null;
  phone?: string | null;
  location?: string | null;
};

/** Estado por defecto: nada comercial visible salvo lo aprobado arriba. */
export const P2_COMMERCIAL: Required<P2CommercialData> = {
  ctaLabel: null,
  whatsapp: null,
  phone: null,
  location: null
};

export const P2_COPY = {
  opening: {
    kicker: 'Oficio · Junín',
    line: 'Cada trabajo tiene su detalle'
  },
  closing: {
    line: 'Tu talento merece ser visto'
  },
  brand: {
    sub: 'Junín',
    store: 'Disponible en Google Play'
  },
  slate: 'P2 · cartoon electricista · 12 s · 1080×1920 · 30 fps'
} as const;
