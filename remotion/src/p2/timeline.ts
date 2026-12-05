/**
 * Línea de tiempo del piloto P2 — cartoon, electricista.
 *
 * Blender entrega 360 fotogramas PNG (12 s a 30 fps) de 1080 × 1920. Aquí solo
 * se calculan rótulos y sonido sobre esa secuencia fija. Los cortes coinciden
 * con los marcadores de cámara de `blender/scripts/p2/anim.py`:
 *
 *   plano A  1–72    sala completa, lámpara apagada
 *   plano B  73–131  detalle de la reparación y encendido
 *   plano C  132–201 bajada de la escalerilla
 *   plano D  202–360 reacción, presentación y cierre de marca
 */

export const P2_FPS = 30;
export const P2_TOTAL_FRAMES = 360; // 12 s

/** Fotogramas donde cambia la cámara en el render de Blender. */
export const P2_CUTS = [0, 72, 131, 201, 360] as const;

/** Secuencia de imágenes dentro de `remotion/public`. */
export const P2_FRAME_DIR = 'p2/frames';
export const P2_FRAME_PREFIX = 'f_';
export const P2_FRAME_PADDING = 4;

/**
 * Entradas y salidas de los rótulos, en frames absolutos.
 * Ningún texto entra o sale en el mismo frame que un corte.
 */
export const P2_BEATS = {
  /** Plano abierto: la frase de tono, sin datos comerciales. */
  opening: { in: 16, out: 64 },
  /** Parpadeo de la lámpara: el destello acompaña el encendido real. */
  light: { at: 78, length: 30 },
  /** Cierre: frase aprobada + logo + disponibilidad en Google Play. */
  closingLine: { in: 246 },
  closingLogo: { in: 272 },
  closingBrand: { in: 288 },
  closingStore: { in: 302 }
} as const;

/** Nombre de archivo de un fotograma (1-based, como los escribe Blender). */
export function p2FrameFile(index: number): string {
  return `${P2_FRAME_PREFIX}${String(index + 1).padStart(P2_FRAME_PADDING, '0')}.png`;
}
