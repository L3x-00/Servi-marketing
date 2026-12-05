import React from 'react';
import { Audio, staticFile } from 'remotion';

type Props = {
  /** Archivo de audio dentro de remotion/public. Sin archivo, el componente no renderiza nada. */
  src?: string;
  volume?: number;
  /** Fundido de entrada en frames. */
  fadeIn?: number;
  loop?: boolean;
};

/**
 * Música de fondo.
 *
 * El sistema todavía no incluye música ni efectos con licencia: `assets/audio`
 * está vacío. Hasta que exista un archivo autorizado y registrado, el reel se
 * renderiza en silencio. Nunca descargar música de terceros sin licencia.
 */
export const MusicBed: React.FC<Props> = ({ src, volume = 0.35, fadeIn = 30, loop }) => {
  if (!src) return null;

  return (
    <Audio
      src={staticFile(src)}
      loop={loop}
      startFrom={0}
      volume={(frame) => {
        if (!fadeIn) return volume;
        const progress = Math.min(1, frame / fadeIn);
        return volume * progress;
      }}
      style={{ display: 'none' }}
    />
  );
};

export const AUDIO_NOTE = 'Sin pista musical autorizada: el render base es silencioso.';
