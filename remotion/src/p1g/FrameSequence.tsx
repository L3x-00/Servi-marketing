import React from 'react';
import { AbsoluteFill, Img, Sequence, staticFile } from 'remotion';
import { FRAME_DIR, PILOT_TOTAL_FRAMES, frameFile } from './timeline';

/**
 * Secuencia de fotogramas renderizada por Blender.
 *
 * Cada fotograma se monta en su propio `Sequence` de un frame: en cualquier
 * instante hay una sola imagen viva, de modo que el navegador no retiene 270
 * texturas de 1080 × 1920 en memoria. `<Img>` bloquea la captura hasta que el
 * archivo está cargado, así que el frame renderizado siempre es el correcto.
 *
 * Si la secuencia no está en disco, Remotion muestra el hueco: la pieza se
 * reconstruye copiando los PNG (ver `docs/produccion/P1G_MATEO_PILOTO.md`).
 */
export const FrameSequence: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: '#0D0B08' }}>
      {Array.from({ length: PILOT_TOTAL_FRAMES }, (_, index) => (
        <Sequence key={index} from={index} durationInFrames={1} name={`frame ${index + 1}`}>
          <Img
            src={staticFile(`${FRAME_DIR}/${frameFile(index)}`)}
            style={{ width: '100%', height: '100%', objectFit: 'cover' }}
          />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
