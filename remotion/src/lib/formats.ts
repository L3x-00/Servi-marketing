import { useVideoConfig } from 'remotion';

/**
 * Formatos de exportación de Servi.
 *
 * Los tamaños salen de `docs/produccion/FORMATOS.md`:
 * - vertical 9:16 1080x1920 (Reel, TikTok, Shorts, WhatsApp Estados)
 * - cuadrado 1:1 1080x1080 (feed)
 * - horizontal 16:9 1920x1080 (YouTube, presentaciones)
 * - feed 4:5 1080x1350 (se conserva la definición aunque la fase 1 no lo exporte)
 */

export type FormatKey = 'vertical' | 'square' | 'horizontal' | 'feed';

export type SafeArea = {
  top: number;
  bottom: number;
  left: number;
  right: number;
};

export type FormatDefinition = {
  key: FormatKey;
  label: string;
  suffix: string;
  width: number;
  height: number;
  fps: number;
  safeArea: SafeArea;
  /** Escala tipográfica base del formato. */
  scale: number;
  headline: number;
  body: number;
  labelSize: number;
  exported: boolean;
};

export const FORMATS: Record<FormatKey, FormatDefinition> = {
  vertical: {
    key: 'vertical',
    label: 'Vertical 9:16',
    suffix: 'Vertical',
    width: 1080,
    height: 1920,
    fps: 30,
    safeArea: { top: 220, bottom: 320, left: 72, right: 72 },
    scale: 1,
    headline: 96,
    body: 44,
    labelSize: 34,
    exported: true
  },
  square: {
    key: 'square',
    label: 'Cuadrado 1:1',
    suffix: 'Cuadrada',
    width: 1080,
    height: 1080,
    fps: 30,
    safeArea: { top: 96, bottom: 96, left: 82, right: 82 },
    scale: 0.78,
    headline: 78,
    body: 40,
    labelSize: 30,
    exported: true
  },
  horizontal: {
    key: 'horizontal',
    label: 'Horizontal 16:9',
    suffix: 'Horizontal',
    width: 1920,
    height: 1080,
    fps: 30,
    safeArea: { top: 96, bottom: 96, left: 180, right: 180 },
    scale: 0.9,
    headline: 92,
    body: 42,
    labelSize: 30,
    exported: true
  },
  feed: {
    key: 'feed',
    label: 'Vertical 4:5',
    suffix: 'Feed',
    width: 1080,
    height: 1350,
    fps: 30,
    safeArea: { top: 120, bottom: 140, left: 76, right: 76 },
    scale: 0.86,
    headline: 84,
    body: 42,
    labelSize: 30,
    exported: false
  }
};

/** Formatos que se exportan en la fase 1: vertical, cuadrado y horizontal. */
export const EXPORT_FORMATS: FormatDefinition[] = Object.values(FORMATS).filter((format) => format.exported);

/**
 * Devuelve la definición del formato que corresponde al lienzo activo.
 * Si el lienzo no coincide con ningún formato conocido se deriva una
 * definición proporcional para que los componentes no se rompan.
 */
export function resolveFormat(width: number, height: number): FormatDefinition {
  const exact = Object.values(FORMATS).find((format) => format.width === width && format.height === height);
  if (exact) return exact;

  const scale = Math.min(width / FORMATS.vertical.width, height / FORMATS.vertical.height);
  return {
    key: 'vertical',
    label: `Personalizado ${width}x${height}`,
    suffix: 'Custom',
    width,
    height,
    fps: 30,
    scale,
    safeArea: {
      top: Math.round(height * 0.11),
      bottom: Math.round(height * 0.16),
      left: Math.round(width * 0.067),
      right: Math.round(width * 0.067)
    },
    headline: Math.round(96 * scale),
    body: Math.round(44 * scale),
    labelSize: Math.round(34 * scale),
    exported: false
  };
}

export function useFormat(): FormatDefinition {
  const { width, height } = useVideoConfig();
  return resolveFormat(width, height);
}
