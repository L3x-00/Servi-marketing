import React from 'react';
import { Audio, Sequence, staticFile, useVideoConfig } from 'remotion';
import { VOICE_LINES } from './voiceTimeline';

/**
 * Mezcla de P1-E.
 *
 * Tres capas, igual que en P1-D, pero con la música del motor nuevo:
 *
 * 1. música (`audio/music/p1e-bed.wav`): 110 BPM, 12 compases, con intro,
 *    desarrollo, pico y resolución. Entra completa y se apaga sola;
 * 2. locución (`audio/voice/p1e-*.wav`): una pista por línea, normalizada a
 *    −16 LUFS, para poder mover el texto sin volver a sintetizar;
 * 3. efectos (`audio/sfx/p1e-*.wav`): golpes, barridos, clics de interfaz,
 *    foley de tela y la identidad sonora de Servi.
 *
 * El ducking se calcula por frame a partir de la ventana de cada línea. No hay
 * estado: el mismo frame da siempre el mismo volumen.
 */

export type SfxCue = {
  /** Segundo exacto de la composición. */
  at: number;
  file: string;
  volume?: number;
  /** Desplazamiento fino en milisegundos, para clavar el efecto al frame. */
  offsetMs?: number;
};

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

export const P1EAudio: React.FC<{ cues: SfxCue[]; music?: string }> = ({ cues, music = 'audio/music/p1e-bed.wav' }) => {
  const { fps, durationInFrames } = useVideoConfig();
  const lastFrame = durationInFrames - 1;

  return (
    <>
      <Audio
        src={staticFile(music)}
        volume={(f) => MUSIC_VOLUME * duckFor(f / fps) * (f > lastFrame - 12 ? (lastFrame - f) / 12 : 1)}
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
      {cues.map((cue, index) => {
        const start = Math.max(0, Math.round((cue.at + (cue.offsetMs ?? 0) / 1000) * fps));
        return (
          <Sequence key={`${cue.file}-${cue.at}-${index}`} from={start} durationInFrames={Math.ceil(fps * 2.4)}>
            <Audio src={staticFile(cue.file)} volume={cue.volume ?? 0.5} style={{ display: 'none' }} />
          </Sequence>
        );
      })}
    </>
  );
};
