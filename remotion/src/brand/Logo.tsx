import React from 'react';
import { Img, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { range, springProgress } from '../lib/motion';

type Props = {
  /** Archivo dentro de remotion/public. Por defecto, el logo oficial con transparencia. */
  src?: string;
  /** Ancho en píxeles del lienzo. */
  width?: number;
  delayInSeconds?: number;
  /** Si se indica, el logo se desvanece al final de esa ventana. */
  durationInSeconds?: number;
  opacity?: number;
  style?: React.CSSProperties;
};

/**
 * Logo oficial de Servi.
 *
 * Regla de marca: el logo se inserta como asset original. Este componente solo
 * anima opacidad y escala uniforme; nunca rota, recorta, recolorea, deforma ni
 * vectoriza el archivo. No usar para generar ni redibujar el logo.
 */
export const Logo: React.FC<Props> = ({
  src = 'brand/servi-logo.png',
  width,
  delayInSeconds = 0,
  durationInSeconds,
  opacity = 1,
  style
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const delay = Math.round(delayInSeconds * fps);

  const scale = springProgress({ frame, fps, delayInFrames: delay, preset: 'calm', from: 0.96, to: 1 });
  const enter = range({ frame, input: [delay, delay + 10], output: [0, 1] });
  const exit =
    durationInSeconds === undefined
      ? 1
      : range({
          frame,
          input: [Math.round(durationInSeconds * fps) - 8, Math.round(durationInSeconds * fps)],
          output: [1, 0]
        });

  return (
    <Img
      src={staticFile(src)}
      style={{
        width,
        height: 'auto',
        display: 'block',
        transform: `scale(${scale})`,
        opacity: enter * exit * opacity,
        ...style
      }}
    />
  );
};
