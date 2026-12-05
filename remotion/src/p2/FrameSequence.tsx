import React from 'react';
import { AbsoluteFill, Img, Sequence, staticFile } from 'remotion';
import { P2_FRAME_DIR, P2_TOTAL_FRAMES, p2FrameFile } from './timeline';

/**
 * Secuencia de fotogramas renderizada por Blender (1080 × 1920, 360 frames).
 *
 * Cada fotograma se monta en su propio `Sequence` de un frame: en cualquier
 * instante hay una sola imagen viva, así el navegador no retiene 360 texturas
 * de 1080 × 1920 en memoria. `<Img>` bloquea la captura hasta que el archivo
 * está cargado, de modo que el frame exportado siempre es el correcto.
 *
 * Si la secuencia no está en disco, Remotion muestra el fondo oscuro: la pieza
 * se reconstruye copiando los PNG (ver `docs/produccion/P2_CARTOON_PILOTO.md`).
 */
export const P2FrameSequence: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: '#0D0B08' }}>
      {Array.from({ length: P2_TOTAL_FRAMES }, (_, index) => (
        <Sequence key={index} from={index} durationInFrames={1} name={`p2 frame ${index + 1}`}>
          <Img
            src={staticFile(`${P2_FRAME_DIR}/${p2FrameFile(index)}`)}
            style={{ width: '100%', height: '100%', objectFit: 'cover' }}
          />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
