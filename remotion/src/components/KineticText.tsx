import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { colors, fonts } from '../brand/tokens';
import { springProgress, type SpringPreset } from '../lib/motion';

export type KineticLine = {
  text: string;
  /** Pinta la línea completa con el color de acento. */
  accent?: boolean;
};

type Props = {
  lines: KineticLine[];
  delayInSeconds?: number;
  staggerInSeconds?: number;
  fontSize: number;
  lineHeight?: number;
  color?: string;
  accentColor?: string;
  align?: 'left' | 'center';
  weight?: number;
  letterSpacing?: number;
  uppercase?: boolean;
  maxWidth?: number | string;
  fontFamily?: string;
  /** Curva del spring: 'soft' para texto, 'calm' para cierres. */
  preset?: SpringPreset;
  style?: React.CSSProperties;
};

/**
 * Titular con revelado por líneas.
 *
 * Cada línea sube desde detrás de una máscara con un spring calmado. El
 * movimiento se calcula por frame; no hay transiciones CSS.
 */
export const KineticText: React.FC<Props> = ({
  lines,
  delayInSeconds = 0,
  staggerInSeconds = 0.12,
  fontSize,
  lineHeight = 1.02,
  color = colors.cream,
  accentColor = colors.orange,
  align = 'left',
  weight = 600,
  letterSpacing = -0.02,
  uppercase = false,
  maxWidth,
  fontFamily = fonts.display,
  preset = 'soft',
  style
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const delay = Math.round(delayInSeconds * fps);
  const stagger = Math.max(1, Math.round(staggerInSeconds * fps));

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: align === 'center' ? 'center' : 'flex-start',
        textAlign: align,
        maxWidth,
        fontFamily,
        fontSize,
        fontWeight: weight,
        lineHeight,
        letterSpacing: `${letterSpacing}em`,
        textTransform: uppercase ? 'uppercase' : 'none',
        ...style
      }}
    >
      {lines.map((line, index) => {
        const start = delay + index * stagger;
        const progress = springProgress({ frame, fps, delayInFrames: start, preset, from: 0, to: 1 });
        const translateY = (1 - progress) * 115;

        return (
          <span
            key={`${line.text}-${index}`}
            style={{
              display: 'block',
              overflow: 'hidden',
              // Reserva el espacio de los descendentes para que la máscara no los corte.
              paddingBottom: '0.12em',
              marginBottom: '-0.12em'
            }}
          >
            <span
              style={{
                display: 'block',
                transform: `translateY(${translateY}%)`,
                color: line.accent ? accentColor : color,
                whiteSpace: 'pre-wrap'
              }}
            >
              {line.text}
            </span>
          </span>
        );
      })}
    </div>
  );
};
