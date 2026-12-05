import React from 'react';
import { Audio, Sequence, staticFile, useVideoConfig } from 'remotion';
import { VOICE_LINES } from './voiceTimeline';

/**
 * Sistema de audio de la campaña P1-D.
 *
 * Tres capas separadas y mezcladas por el propio render:
 * 1. música (`audio/music/p1-bed.wav`), original, con descenso automático
 *    mientras hay locución;
 * 2. locución (`audio/voice/*.wav`), una pista por línea para poder mover el
 *    texto sin volver a sintetizar;
 * 3. efectos (`audio/sfx/*.wav`), colocados en los cortes y en los remates.
 *
 * El ducking no usa estado: se calcula por frame a partir de la ventana de cada
 * línea, así el volumen es determinista y reproducible en cualquier render.
 */

export type SfxCue = {
  /** Segundo exacto de la composición. */
  at: number;
  file: string;
  volume?: number;
};

const MUSIC_VOLUME = 0.34;
/** Proporción del volumen musical que se conserva durante la locución. */
const DUCK_RATIO = 0.42;
const SMOOTH = (x: number) => x * x * (3 - 2 * x);

function duckFor(t: number): number {
  let factor = 1;
  for (const line of VOICE_LINES) {
    const start = line.at - 0.3;
    const end = line.end;
    const release = end + 0.45;
    let value = 1;
    if (t < start) value = 1;
    else if (t < line.at) value = 1 - (1 - DUCK_RATIO) * SMOOTH((t - start) / 0.3);
    else if (t <= end) value = DUCK_RATIO;
    else if (t < release) value = DUCK_RATIO + (1 - DUCK_RATIO) * SMOOTH((t - end) / 0.45);
    factor = Math.min(factor, value);
  }
  return factor;
}

type Props = {
  cues: SfxCue[];
};

export const P1DAudio: React.FC<Props> = ({ cues }) => {
  const { fps } = useVideoConfig();

  return (
    <>
      <Audio
        src={staticFile('audio/music/p1-bed.wav')}
        loop
        volume={(f) => MUSIC_VOLUME * duckFor(f / fps)}
        style={{ display: 'none' }}
      />
      {VOICE_LINES.map((line) => (
        <Sequence
          key={line.id}
          from={Math.round(line.at * fps)}
          durationInFrames={Math.ceil((line.duration + 0.35) * fps)}
        >
          <Audio src={staticFile(line.file)} volume={1} style={{ display: 'none' }} />
        </Sequence>
      ))}
      {cues.map((cue) => (
        <Sequence key={`${cue.file}-${cue.at}`} from={Math.round(cue.at * fps)} durationInFrames={Math.ceil(fps * 2)}>
          <Audio src={staticFile(cue.file)} volume={cue.volume ?? 0.55} style={{ display: 'none' }} />
        </Sequence>
      ))}
    </>
  );
};
