import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';

type Props = {
  /** Ancho total de una copia del contenido, en píxeles. */
  distance: number;
  /** Velocidad en píxeles por segundo. */
  speed?: number;
  direction?: 'left' | 'right';
  children: React.ReactNode;
  style?: React.CSSProperties;
};

/**
 * Cinta continua.
 *
 * El desplazamiento se calcula desde el frame y se repite en módulo, así que el
 * loop es perfecto en cualquier duración. Se imprimen dos copias del contenido
 * para que nunca quede un hueco visible.
 */
export const Marquee: React.FC<Props> = ({ distance, speed = 120, direction = 'left', children, style }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const travelled = ((frame / fps) * speed) % distance;
  const offset = direction === 'left' ? -travelled : travelled - distance;

  return (
    <AbsoluteFill style={{ overflow: 'hidden', pointerEvents: 'none', ...style }}>
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          height: '100%',
          display: 'flex',
          alignItems: 'center',
          transform: `translateX(${offset}px)`,
          willChange: 'transform'
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', flexShrink: 0 }}>{children}</div>
        <div style={{ display: 'flex', alignItems: 'center', flexShrink: 0 }} aria-hidden>
          {children}
        </div>
      </div>
    </AbsoluteFill>
  );
};
