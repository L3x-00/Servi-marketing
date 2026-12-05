import React from 'react';
import { Img, staticFile } from 'remotion';

export type CropRect = {
  /** Coordenada X del recorte, en píxeles del archivo original. */
  x: number;
  /** Coordenada Y del recorte, en píxeles del archivo original. */
  y: number;
  /** Ancho del recorte, en píxeles del archivo original. */
  width: number;
  /** Alto del recorte, en píxeles del archivo original. */
  height: number;
};

type Props = {
  src: string;
  crop: CropRect;
  /** Ancho renderizado del recorte, en píxeles del lienzo. */
  width: number;
  /** Ancho del archivo original. Todas las capturas de Servi son 1080. */
  sourceWidth?: number;
  style?: React.CSSProperties;
};

/**
 * Muestra una ventana de una captura real.
 *
 * El recorte es solo de encuadre: no se agregan, borran, tapan ni redibujan
 * elementos de la interfaz. El archivo original no se modifica.
 */
export const CropImage: React.FC<Props> = ({ src, crop, width, sourceWidth = 1080, style }) => {
  const scale = width / crop.width;
  const height = crop.height * scale;

  return (
    <div style={{ width, height, overflow: 'hidden', position: 'relative', ...style }}>
      <Img
        src={staticFile(src)}
        style={{
          position: 'absolute',
          left: -crop.x * scale,
          top: -crop.y * scale,
          width: sourceWidth * scale,
          height: 'auto',
          display: 'block'
        }}
      />
    </div>
  );
};
