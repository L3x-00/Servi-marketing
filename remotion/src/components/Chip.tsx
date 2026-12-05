import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { colors, fonts, radius, weights } from '../brand/tokens';
import { EASE_OUT, range } from '../lib/motion';

type Props = {
  label: string;
  delayInSeconds?: number;
  fontSize?: number;
  color?: string;
  background?: string;
  border?: string;
  dot?: boolean;
  dotColor?: string;
  style?: React.CSSProperties;
};

/**
 * Etiqueta de categoría o estado.
 *
 * Es una pieza gráfica de la campaña, no un componente de la interfaz de Servi:
 * no imita botones ni badges reales de la app.
 */
export const Chip: React.FC<Props> = ({
  label,
  delayInSeconds = 0,
  fontSize = 30,
  color = colors.cream,
  background = 'rgba(250,247,242,0.08)',
  border = 'rgba(250,247,242,0.22)',
  dot = false,
  dotColor = colors.amber,
  style
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const delay = Math.round(delayInSeconds * fps);

  const opacity = range({ frame, input: [delay, delay + 9], output: [0, 1], easing: EASE_OUT });
  const translateY = range({ frame, input: [delay, delay + 16], output: [18, 0], easing: EASE_OUT });

  return (
    <div
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: fontSize * 0.45,
        padding: `${fontSize * 0.42}px ${fontSize * 0.95}px`,
        borderRadius: radius.pill,
        backgroundColor: background,
        border: `1px solid ${border}`,
        color,
        fontFamily: fonts.body,
        fontSize,
        fontWeight: weights.medium,
        letterSpacing: 0.2,
        opacity,
        transform: `translateY(${translateY}px)`,
        whiteSpace: 'nowrap',
        ...style
      }}
    >
      {dot ? (
        <span
          style={{
            width: fontSize * 0.3,
            height: fontSize * 0.3,
            borderRadius: '50%',
            backgroundColor: dotColor,
            display: 'block'
          }}
        />
      ) : null}
      {label}
    </div>
  );
};
