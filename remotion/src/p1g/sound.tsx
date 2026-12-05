import React from 'react';
import { Audio, Sequence, staticFile, useVideoConfig } from 'remotion';
import { EASE_OUT, range } from '../lib/motion';
import { BEATS } from './timeline';

/**
 * Sonido del piloto.
 *
 * Todo el material es síntesis propia del proyecto
 * (`remotion/public/audio/manifest.json`: «obra del proyecto, uso comercial
 * propio sin regalías»). No se descarga ni se licencia nada externo.
 *
 * El diseño es deliberadamente sobrio: una cama musical continua, el roce de
 * la tela al incorporarse, dos toques reales del pulgar en el teléfono, un
 * riser hacia el cierre y el campaneo del logo. La voz queda pendiente: no hay
 * locución aprobada para esta pieza y no se improvisa.
 */

const MUSIC = 'audio/music/p1-bed.wav';

const SFX = {
  cloth: 'audio/sfx/p1e-foley-cloth.wav',
  riser: 'audio/sfx/p1e-riser.wav',
  tap: 'audio/sfx/ui-tap.wav',
  chime: 'audio/sfx/chime.wav',
  whoosh: 'audio/sfx/p1e-whoosh.wav'
} as const;

const Hit: React.FC<{ file: string; at: number; volume: number }> = ({ file, at, volume }) => (
  <Sequence from={at} name={`sfx ${file.split('/').pop()}`}>
    <Audio src={staticFile(file)} volume={volume} />
  </Sequence>
);

export const SoundTrack: React.FC<{ volume?: number }> = ({ volume = 0.3 }) => {
  const { durationInFrames } = useVideoConfig();
  const fadeOutStart = durationInFrames - 34;

  return (
    <>
      <Audio
        src={staticFile(MUSIC)}
        startFrom={15} // 0,5 s: entra cuando la cama ya tiene cuerpo
        volume={(frame) => {
          const fadeIn = range({ frame, input: [0, 14], output: [0, 1], easing: EASE_OUT });
          const fadeOut = range({ frame, input: [fadeOutStart, durationInFrames - 2], output: [1, 0], easing: EASE_OUT });
          return volume * Math.min(fadeIn, fadeOut);
        }}
      />

      {/* Soltar la llave y erguirse. */}
      <Hit file={SFX.cloth} at={74} volume={0.5} />
      <Hit file={SFX.whoosh} at={130} volume={0.22} />

      {/* Dos toques del pulgar: los mismos frames que la actuación. */}
      <Hit file={SFX.tap} at={152} volume={0.5} />
      <Hit file={SFX.tap} at={164} volume={0.45} />

      {/* Levantar la vista: el riser aterriza en el corte y abre el cierre. */}
      <Hit file={SFX.riser} at={BEATS.bloom.at - 24} volume={0.26} />
      <Hit file={SFX.chime} at={BEATS.closingLogo.in} volume={0.4} />
    </>
  );
};
