import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { colors, weights, fonts } from '../brand/tokens';
import { EASE_OUT, range } from '../lib/motion';

type Props = {
  label: string;
  delayInSeconds?: number;
  fontSize?: number;
  color?: string;
  accentColor?: string;
  align?: 'left' | 'center';
  style?: React.CSSProperties;
};

/**
 * Placa de categoría: una etiqueta breve con una línea de acento que crece.
 *
 * Sirve para nombrar una categoría o una función real ("Registro de
 * proveedores"). No debe usarse para inventar nombres de negocios, teléfonos,
 * direcciones ni distintivos.
 */
export const TextPlate: React.FC<Props> = ({
  label,
  delayInSeconds = 0,
  fontSize = 34,
  color = colors.cream,
  accentColor = colors.amber,
  align = 'left',
  style
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const delay = Math.round(delayInSeconds * fps);

  const opacity = range({ frame, input: [delay, delay + 12], output: [0, 1], easing: EASE_OUT });
  const lineWidth = range({ frame, input: [delay + 4, delay + 24], output: [0, 96], easing: EASE_OUT });
  const translateX = range({ frame, input: [delay, delay + 16], output: [-16, 0], easing: EASE_OUT });

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: align === 'center' ? 'column' : 'row',
        alignItems: 'center',
        gap: fontSize * 0.5,
        opacity,
        transform: `translateX(${translateX}px)`,
        ...style
      }}
    >
      <span
        style={{
          width: lineWidth,
          height: Math.max(3, Math.round(fontSize * 0.1)),
          borderRadius: 999,
          backgroundColor: accentColor,
          display: 'block'
        }}
      />
      <span
        style={{
          fontSize,
          fontWeight: weights.semibold,
          letterSpacing: fontSize * 0.08,
          textTransform: 'uppercase',
          fontFamily: fonts.body,
          color
        }}
      >
        {label}
      </span>
    </div>
  );
};
