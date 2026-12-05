import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { colors, weights, fonts } from '../brand/tokens';
import { EASE_OUT, range, springProgress } from '../lib/motion';

type Props = {
  text: string;
  /** Retardo de entrada en segundos. */
  delayInSeconds?: number;
  /** Separación entre palabras en segundos. */
  staggerInSeconds?: number;
  fontSize?: number;
  color?: string;
  accentColor?: string;
  /** Palabras que se resaltan con el color de acento (comparación sin tildes ni mayúsculas). */
  accentWords?: string[];
  align?: 'left' | 'center';
  weight?: number;
  lineHeight?: number;
  letterSpacing?: number;
  uppercase?: boolean;
  maxWidth?: number | string;
  style?: React.CSSProperties;
};

function normalize(word: string): string {
  return word
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[.,;:!?¡¿"'()]/g, '')
    .toLowerCase();
}

/**
 * Titular animado palabra por palabra.
 *
 * Entrada: opacidad, desplazamiento vertical y desenfoque decreciente.
 * Todo el movimiento se calcula desde el frame, sin animaciones CSS.
 */
export const AnimatedText: React.FC<Props> = ({
  text,
  delayInSeconds = 0,
  staggerInSeconds = 0.06,
  fontSize = 96,
  color = colors.cream,
  accentColor = colors.orange,
  accentWords = [],
  align = 'center',
  weight = weights.semibold,
  lineHeight = 1.08,
  letterSpacing = -0.5,
  uppercase = false,
  maxWidth,
  style
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const delay = Math.round(delayInSeconds * fps);
  const stagger = Math.max(1, Math.round(staggerInSeconds * fps));
  const accents = new Set(accentWords.map(normalize));
  const words = text.split(' ').filter(Boolean);

  return (
    <div
      style={{
        display: 'flex',
        flexWrap: 'wrap',
        gap: `0 ${fontSize * 0.26}px`,
        justifyContent: align === 'center' ? 'center' : 'flex-start',
        textAlign: align,
        maxWidth,
        fontSize,
        fontWeight: weight,
        lineHeight,
        letterSpacing,
        textTransform: uppercase ? 'uppercase' : 'none',
        fontFamily: fonts.display,
        ...style
      }}
    >
      {words.map((word, index) => {
        const start = delay + index * stagger;
        const progress = springProgress({ frame, fps, delayInFrames: start, preset: 'snappy' });
        const opacity = range({ frame, input: [start, start + 10], output: [0, 1], easing: EASE_OUT });
        const translateY = range({ frame, input: [start, start + 18], output: [fontSize * 0.42, 0], easing: EASE_OUT });
        const blur = range({ frame, input: [start, start + 14], output: [10, 0], easing: EASE_OUT });

        return (
          <span
            key={`${word}-${index}`}
            style={{
              display: 'inline-block',
              transform: `translateY(${translateY * (1 - progress * 0.35)}px)`,
              opacity,
              filter: blur > 0.05 ? `blur(${blur}px)` : undefined,
              color: accents.has(normalize(word)) ? accentColor : color
            }}
          >
            {word}
          </span>
        );
      })}
    </div>
  );
};
