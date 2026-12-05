import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import { colors } from '../brand/tokens';
import { EASE_IN_OUT, range } from '../lib/motion';

type SweepProps = {
  color?: string;
  accent?: string;
  /** 'left' barre de izquierda a derecha; 'right' al revés. */
  direction?: 'left' | 'right';
  /** Grosor del borde de acento, en píxeles del lienzo. */
  accentWidth?: number;
};

/**
 * Transición de barrido.
 *
 * Se monta dentro de un <Sequence> que define su ventana. El panel y su borde
 * de acento viven en el mismo contenedor transformado, así que se mueven juntos
 * a la misma velocidad. No deforma imágenes ni logos: solo cubre y descubre.
 */
export const Sweep: React.FC<SweepProps> = ({
  color = colors.cream,
  accent = colors.orange,
  direction = 'left',
  accentWidth = 48
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const sign = direction === 'left' ? 1 : -1;

  const travel = range({ frame, input: [0, durationInFrames], output: [-110 * sign, 110 * sign], easing: EASE_IN_OUT });

  return (
    <AbsoluteFill style={{ pointerEvents: 'none', overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: `translateX(${travel}%) skewX(${sign * -5}deg)` }}>
        <AbsoluteFill style={{ backgroundColor: color }} />
        <div
          style={{
            position: 'absolute',
            top: 0,
            bottom: 0,
            [sign === 1 ? 'right' : 'left']: 0,
            width: accentWidth,
            backgroundColor: accent
          }}
        />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Velo breve para separar cortes secos entre escenas del mismo fondo. */
export const Flash: React.FC<{ color?: string }> = ({ color = colors.warmDark }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const opacity = interpolate(frame, [0, durationInFrames * 0.35, durationInFrames], [0, 0.55, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp'
  });

  return <AbsoluteFill style={{ backgroundColor: color, opacity, pointerEvents: 'none' }} />;
};
