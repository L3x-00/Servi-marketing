/**
 * Línea de tiempo del piloto P1-G.
 *
 * El 3D no se renderiza dentro de Remotion: Blender entrega una secuencia PNG
 * fija y aquí solo se monta encima el texto, el logo y el sonido. Por eso la
 * composición es determinista y no depende de WebGL ni de códecs de vídeo.
 *
 * Los cortes coinciden con `SHOTS` de `blender/scripts/pilot/pilot.py`.
 */

export const PILOT_FPS = 30;
export const PILOT_TOTAL_FRAMES = 270; // 9 s

/** Fotogramas donde cambia la cámara en el render de Blender. */
export const CUTS = [0, 72, 132, 198, 270] as const;

/** Secuencia de imágenes dentro de `remotion/public`. */
export const FRAME_DIR = 'p1g/frames';
export const FRAME_PREFIX = 'PILOT_';
export const FRAME_PADDING = 4;

/**
 * Entradas y salidas de los rótulos, en frames absolutos.
 * Ningún texto entra o sale en el mismo frame que un corte.
 */
export const BEATS = {
  /** Plano de las manos: la frase de tono, sin datos comerciales. */
  opening: { in: 18, out: 66 },
  /** El teléfono: sin rótulo, la lectura tiene que verse en la actuación. */
  phone: { in: 138, out: 190 },
  /** Destello cálido cuando levanta la vista: pasa de oficio a marca. */
  bloom: { at: 188, length: 30 },
  /** Cierre: frase aprobada + logo. */
  closingLine: { in: 198 },
  closingLogo: { in: 226 },
  closingBrand: { in: 236 }
} as const;

/** Nombre de archivo de un fotograma (1-based, como los escribe Blender). */
export function frameFile(index: number): string {
  return `${FRAME_PREFIX}${String(index + 1).padStart(FRAME_PADDING, '0')}.png`;
}
