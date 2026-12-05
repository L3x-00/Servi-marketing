import React from 'react';
import { Img, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { colors, radius, shadow } from '../brand/tokens';
import { EASE_OUT, range } from '../lib/motion';

type Props = {
  /** Captura real dentro de remotion/public. */
  src: string;
  width?: number;
  /** 'contain' muestra la captura completa; 'cover' la recorta al marco. */
  fit?: 'contain' | 'cover';
  delayInSeconds?: number;
  /** Deriva lenta durante la toma, en píxeles. */
  drift?: number;
  frameStyle?: 'none' | 'card';
  style?: React.CSSProperties;
};

/**
 * Captura real de la app o de la web.
 *
 * Regla del sistema: la interfaz de Servi siempre proviene de capturas reales.
 * Este componente solo presenta la imagen (marco, sombra y deriva); no dibuja
 * barras de estado, notificaciones, badges ni pantallas falsas.
 */
export const ScreenshotCard: React.FC<Props> = ({
  src,
  width = 720,
  fit = 'contain',
  delayInSeconds = 0,
  drift = 18,
  frameStyle = 'card',
  style
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const delay = Math.round(delayInSeconds * fps);

  const opacity = range({ frame, input: [delay, delay + 14], output: [0, 1], easing: EASE_OUT });
  const translateY = range({ frame, input: [delay, delay + 26], output: [72, -drift / 2], easing: EASE_OUT });
  const scale = range({ frame, input: [delay, durationInFrames], output: [1.03, 1.0], easing: EASE_OUT });

  return (
    <div
      style={{
        width,
        borderRadius: frameStyle === 'card' ? radius.lg : 0,
        overflow: 'hidden',
        boxShadow: frameStyle === 'card' ? shadow.cardStrong : undefined,
        backgroundColor: frameStyle === 'card' ? colors.paper : 'transparent',
        opacity,
        transform: `translateY(${translateY}px) scale(${scale})`,
        ...style
      }}
    >
      <Img
        src={staticFile(src)}
        style={{
          width: '100%',
          height: '100%',
          display: 'block',
          objectFit: fit,
          objectPosition: 'top center'
        }}
      />
    </div>
  );
};
