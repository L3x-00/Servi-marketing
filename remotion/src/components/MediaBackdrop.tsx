import React from 'react';
import { AbsoluteFill, Img, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { colors } from '../brand/tokens';
import { EASE_OUT, range } from '../lib/motion';

type Props = {
  src: string;
  kind?: 'video' | 'image';
  /** Intensidad del velo oscuro para que el texto tenga contraste. */
  overlay?: number;
  /** Deriva de la imagen de fondo en píxeles (efecto ken burns). */
  drift?: number;
  startFrom?: number;
};

/**
 * Fondo audiovisual a sangre.
 *
 * Acepta video real o imagen real. No genera contenido: solo compone material
 * existente y aplica un velo para legibilidad. El material sintético debe
 * clasificarse como SINTETICO en assets.csv antes de usarse aquí.
 */
export const MediaBackdrop: React.FC<Props> = ({ src, kind = 'image', overlay = 0.45, drift = 40, startFrom = 0 }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const scale = range({ frame, input: [0, durationInFrames], output: [1.06, 1.0], easing: EASE_OUT });
  const translateY = range({ frame, input: [0, durationInFrames], output: [drift, -drift], easing: EASE_OUT });

  return (
    <AbsoluteFill style={{ overflow: 'hidden', backgroundColor: colors.warmDark }}>
      <AbsoluteFill style={{ transform: `scale(${scale}) translateY(${translateY}px)` }}>
        {kind === 'video' ? (
          <OffthreadVideo
            src={staticFile(src)}
            startFrom={startFrom}
            muted
            style={{ width: '100%', height: '100%', objectFit: 'cover' }}
          />
        ) : (
          <Img src={staticFile(src)} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
        )}
      </AbsoluteFill>
      <AbsoluteFill
        style={{
          background: `linear-gradient(180deg, rgba(13,11,8,${overlay * 0.65}) 0%, rgba(13,11,8,${overlay}) 55%, rgba(13,11,8,${Math.min(0.92, overlay + 0.25)}) 100%)`
        }}
      />
    </AbsoluteFill>
  );
};
