import React from 'react';
import { AbsoluteFill } from 'remotion';

type Props = {
  color?: string;
  gap?: number;
  opacity?: number;
  /** Máscara radial para que la retícula se desvanezca hacia los bordes. */
  fade?: boolean;
  style?: React.CSSProperties;
};

/**
 * Retícula de puntos.
 *
 * Es un fondo gráfico generado con SVG: no representa una interfaz ni un mapa.
 */
export const GridBackdrop: React.FC<Props> = ({ color = '#0D0B08', gap = 54, opacity = 0.16, fade = true, style }) => {
  return (
    <AbsoluteFill
      style={{
        backgroundImage: `radial-gradient(${color} 1.2px, transparent 1.2px)`,
        backgroundSize: `${gap}px ${gap}px`,
        opacity,
        maskImage: fade ? 'radial-gradient(circle at 50% 42%, #000 30%, transparent 78%)' : undefined,
        WebkitMaskImage: fade ? 'radial-gradient(circle at 50% 42%, #000 30%, transparent 78%)' : undefined,
        ...style
      }}
    />
  );
};

type GlowProps = {
  color?: string;
  size?: number;
  blur?: number;
  opacity?: number;
  x?: number;
  y?: number;
};

/** Mancha de luz suave para dar profundidad al fondo. */
export const Glow: React.FC<GlowProps> = ({ color = '#FB6103', size = 900, blur = 120, opacity = 0.55, x = 50, y = 40 }) => (
  <div
    style={{
      position: 'absolute',
      left: `${x}%`,
      top: `${y}%`,
      width: size,
      height: size,
      marginLeft: -size / 2,
      marginTop: -size / 2,
      borderRadius: '50%',
      background: `radial-gradient(circle, ${color} 0%, transparent 68%)`,
      filter: `blur(${blur}px)`,
      opacity,
      pointerEvents: 'none'
    }}
  />
);
