import React from 'react';
import { Audio, Sequence, staticFile, useVideoConfig } from 'remotion';
import { EASE_OUT, range } from '../lib/motion';
import { P2_BEATS } from './timeline';

/**
 * Sonido del piloto P2.
 *
 * Todo el material es síntesis propia del proyecto
 * (`remotion/public/audio/manifest.json`: «obra del proyecto, uso comercial
 * propio sin regalías»). No se descarga ni se licencia nada externo.
 *
 * Diseño: cama continua, tres clics del interruptor (los mismos frames del
 * parpadeo), brillo cuando la lámpara queda encendida, roce al bajar y
 * campaneo del logo. No hay locución: no existe una voz aprobada.
 */

const MUSIC = 'audio/music/p1-bed.wav';

const SFX = {
  click: 'audio/sfx/p1e-click.wav',
  shimmer: 'audio/sfx/p1e-shimmer.wav',
  cloth: 'audio/sfx/p1e-foley-cloth.wav',
  whoosh: 'audio/sfx/p1e-whoosh.wav',
  pop: 'audio/sfx/p1e-pop.wav',
  chime: 'audio/sfx/chime.wav'
} as const;

const Hit: React.FC<{ file: string; at: number; volume: number }> = ({ file, at, volume }) => (
  <Sequence from={at} name={`sfx ${file.split('/').pop()}`}>
    <Audio src={staticFile(file)} volume={volume} />
  </Sequence>
);

export const P2SoundTrack: React.FC<{ volume?: number }> = ({ volume = 0.26 }) => {
  const { durationInFrames } = useVideoConfig();
  const fadeOutStart = durationInFrames - 30;

  return (
    <>
      <Audio
        src={staticFile(MUSIC)}
        startFrom={20}
        volume={(frame) => {
          const fadeIn = range({ frame, input: [0, 16], output: [0, 1], easing: EASE_OUT });
          const fadeOut = range({ frame, input: [fadeOutStart, durationInFrames - 2], output: [1, 0], easing: EASE_OUT });
          return volume * Math.min(fadeIn, fadeOut);
        }}
      />

      {/* Interruptor: los tres intentos del parpadeo. */}
      <Hit file={SFX.click} at={P2_BEATS.light.at - 2} volume={0.42} />
      <Hit file={SFX.click} at={P2_BEATS.light.at + 6} volume={0.34} />
      <Hit file={SFX.click} at={P2_BEATS.light.at + 12} volume={0.3} />
      <Hit file={SFX.shimmer} at={P2_BEATS.light.at + 15} volume={0.3} />

      {/* Bajar de la escalerilla y aterrizar. */}
      <Hit file={SFX.cloth} at={134} volume={0.32} />
      <Hit file={SFX.whoosh} at={196} volume={0.18} />

      {/* Presentar el trabajo y cerrar con el logo. */}
      <Hit file={SFX.pop} at={248} volume={0.22} />
      <Hit file={SFX.chime} at={P2_BEATS.closingLogo.in} volume={0.34} />
    </>
  );
};
