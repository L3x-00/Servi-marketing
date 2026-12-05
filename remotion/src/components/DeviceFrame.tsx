import React from 'react';
import { colors } from '../brand/tokens';
import { CropImage, type CropRect } from './CropImage';

type Props = {
  src: string;
  crop: CropRect;
  /** Ancho del archivo original, para calcular la escala real del recorte. */
  sourceWidth?: number;
  /** Ancho de la pantalla, sin contar el marco. */
  width: number;
  /** Alto de la pantalla, sin contar el marco. */
  height: number;
  /** Grosor del marco en píxeles del lienzo. */
  bezel?: number;
  /** Radio de las esquinas de la pantalla. */
  radius?: number;
  /** Resplandor exterior. */
  glow?: string;
  style?: React.CSSProperties;
  children?: React.ReactNode;
};

/**
 * Marco de dispositivo para presentar una captura real.
 *
 * El marco es decorativo: no dibuja barra de estado, notificaciones, botones ni
 * pantallas. Todo lo que se ve dentro es la captura original de Servi.
 * La inclinación, el brillo y la profundidad se aplican desde el componente que
 * lo usa, para mantener este marco sin lógica de tiempo.
 */
export const DeviceFrame: React.FC<Props> = ({
  src,
  crop,
  sourceWidth = 1080,
  width,
  height,
  bezel = 14,
  radius = 44,
  glow,
  style,
  children
}) => {
  return (
    <div
      style={{
        width: width + bezel * 2,
        padding: bezel,
        borderRadius: radius + bezel,
        background: 'linear-gradient(160deg, #3A3228 0%, #171310 38%, #0B0906 100%)',
        boxShadow: glow ? `0 60px 140px ${glow}, 0 24px 60px rgba(13,11,8,0.55)` : '0 50px 120px rgba(13,11,8,0.45)',
        position: 'relative',
        ...style
      }}
    >
      <div
        style={{
          width,
          height,
          borderRadius: radius,
          overflow: 'hidden',
          backgroundColor: colors.paper,
          position: 'relative'
        }}
      >
        <CropImage
          src={src}
          crop={{ ...crop, height: (crop.width * height) / width }}
          width={width}
          sourceWidth={sourceWidth}
          style={{ display: 'block' }}
        />
        {/* Reflejo sutil sobre el vidrio. No oculta contenido: máximo 10%. */}
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background: 'linear-gradient(115deg, rgba(255,255,255,0.16) 0%, rgba(255,255,255,0) 34%, rgba(255,255,255,0) 62%, rgba(255,255,255,0.05) 100%)',
            pointerEvents: 'none'
          }}
        />
        {children}
      </div>
    </div>
  );
};
