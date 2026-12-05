import { Easing, interpolate, spring } from 'remotion';

/**
 * Presets de movimiento del sistema audiovisual de Servi.
 *
 * Buenas prácticas aplicadas:
 * - todo el movimiento se deriva del frame actual, nunca de CSS transitions;
 * - las interpolaciones usan extrapolate clamp;
 * - los springs usan el fps real del lienzo.
 */

export const EASE_OUT = Easing.bezier(0.16, 1, 0.3, 1);
export const EASE_IN_OUT = Easing.bezier(0.65, 0, 0.35, 1);

export const SPRINGS = {
  /** Entradas suaves para bloques de contenido. */
  soft: { damping: 200, mass: 0.9, stiffness: 90 },
  /** Entradas con un poco de energía para titulares. */
  snappy: { damping: 26, mass: 0.8, stiffness: 170 },
  /** Asentamiento del logo: sin rebote, sin deformación. */
  calm: { damping: 200, mass: 1, stiffness: 60 }
} as const;

export type SpringPreset = keyof typeof SPRINGS;

type SpringOptions = {
  frame: number;
  fps: number;
  delayInFrames?: number;
  preset?: SpringPreset;
  from?: number;
  to?: number;
};

/** Progreso 0..1 de un spring, con retardo opcional en frames. */
export function springProgress({
  frame,
  fps,
  delayInFrames = 0,
  preset = 'soft',
  from = 0,
  to = 1
}: SpringOptions): number {
  const value = spring({
    frame: frame - delayInFrames,
    fps,
    config: SPRINGS[preset]
  });
  return from + (to - from) * value;
}

type RangeOptions = {
  frame: number;
  input: [number, number];
  output: [number, number];
  easing?: (input: number) => number;
};

/** Interpolación corta con clamp en ambos extremos. */
export function range({ frame, input, output, easing }: RangeOptions): number {
  return interpolate(frame, input, output, {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing
  });
}

/** Opacidad de entrada y salida dentro de una ventana de frames. */
export function fadeWindow({
  frame,
  start,
  end,
  fadeIn = 8,
  fadeOut = 8
}: {
  frame: number;
  start: number;
  end: number;
  fadeIn?: number;
  fadeOut?: number;
}): number {
  const enter = range({ frame, input: [start, start + fadeIn], output: [0, 1] });
  const exit = range({ frame, input: [end - fadeOut, end], output: [1, 0] });
  return Math.min(enter, exit);
}
