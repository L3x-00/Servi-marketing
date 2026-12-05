import React from 'react';
import { Audio, Sequence, staticFile, useVideoConfig } from 'remotion';
import { VOICE_LINES } from './voiceTimeline';

/**
 * Mezcla provisional de P1-F.
 *
 * No se rediseña el audio todavía: se mantiene el sistema de P1-E (música +
 * locución con ducking por frame) y se reutiliza la cama musical de P1-E como
 * referencia temporal. La única diferencia es que la cama dura 26,18 s y la
 * pieza 35,5 s, así que se reproduce en bucle y se apaga en el cierre.
 *
 * No hay efectos nuevos: la fase 4.6 no incluye diseño sonoro definitivo.
 */

const MUSIC = 'audio/music/p1e-bed.wav';
const MUSIC_VOLUME = 0.5;
/** Proporción de música que se conserva durante la locución. */
const DUCK_RATIO = 0.34;
const SMOOTH = (x: number) => x * x * (3 - 2 * x);

function duckFor(t: number): number {
  let factor = 1;
  for (const line of VOICE_LINES) {
    const start = line.at - 0.34;
    const end = line.end;
    const release = end + 0.5;
    let value = 1;
    if (t < start) value = 1;
    else if (t < line.at) value = 1 - (1 - DUCK_RATIO) * SMOOTH((t - start) / 0.34);
    else if (t <= end) value = DUCK_RATIO;
    else if (t < release) value = DUCK_RATIO + (1 - DUCK_RATIO) * SMOOTH((t - end) / 0.5);
    factor = Math.min(factor, value);
  }
  return factor;
}

export const P1FAudio: React.FC = () => {
  const { fps, durationInFrames } = useVideoConfig();
  const lastFrame = durationInFrames - 1;

  return (
    <>
      <Audio
        src={staticFile(MUSIC)}
        loop
        volume={(f) => MUSIC_VOLUME * duckFor(f / fps) * (f > lastFrame - 24 ? (lastFrame - f) / 24 : 1)}
        style={{ display: 'none' }}
      />
      {VOICE_LINES.map((line) => (
        <Sequence
          key={line.id}
          from={Math.round(line.at * fps)}
          durationInFrames={Math.ceil((line.duration + 0.4) * fps)}
        >
          <Audio src={staticFile(line.file)} volume={1} style={{ display: 'none' }} />
        </Sequence>
      ))}
    </>
  );
};
