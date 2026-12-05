import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { colors, radius, weights, fonts } from '../brand/tokens';
import { EASE_OUT, range, springProgress } from '../lib/motion';

type Props = {
  label: string;
  delayInSeconds?: number;
  fontSize?: number;
  background?: string;
  color?: string;
  /** 'solid' es la llamada principal; 'ghost' es la secundaria. */
  variant?: 'solid' | 'ghost';
  style?: React.CSSProperties;
};

/**
 * Llamada a la acción.
 *
 * Es una pieza gráfica de cierre, no una pantalla de la aplicación: no imita
 * botones reales de Servi ni simula interacción. El texto debe ser una llamada
 * aprobada ("Únete gratis.").
 */
export const CtaButton: React.FC<Props> = ({
  label,
  delayInSeconds = 0,
  fontSize = 40,
  background = colors.orange,
  color = colors.warmDark,
  variant = 'solid',
  style
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const delay = Math.round(delayInSeconds * fps);

  const scale = springProgress({ frame, fps, delayInFrames: delay, preset: 'snappy', from: 0.86, to: 1 });
  const opacity = range({ frame, input: [delay, delay + 10], output: [0, 1], easing: EASE_OUT });

  return (
    <div
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: `${fontSize * 0.62}px ${fontSize * 1.5}px`,
        borderRadius: radius.pill,
        backgroundColor: variant === 'solid' ? background : 'transparent',
        border: variant === 'ghost' ? `3px solid ${colors.cream}55` : 'none',
        color: variant === 'solid' ? color : colors.cream,
        fontSize,
        fontWeight: weights.bold,
        letterSpacing: 0.2,
        fontFamily: fonts.display,
        transform: `scale(${scale})`,
        opacity,
        ...style
      }}
    >
      {label}
    </div>
  );
};
