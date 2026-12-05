import React, { createContext, useContext } from 'react';
import { AbsoluteFill } from 'remotion';

/**
 * Cámara virtual del sistema P1-E.
 *
 * No es un zoom de CSS: la escena entera se mueve sobre un punto de foco, y
 * cada capa se desplaza una fracción distinta según su profundidad. Eso produce
 * paralaje real entre fondo, personajes y objetos, y permite acercamientos sin
 * reescribir las coordenadas de la escena.
 *
 * Convención: `zoom` 1 = encuadre base 1080×1920. `x`/`y` en píxeles de ese
 * encuadre; `rot` en grados; el foco es el punto que queda quieto al hacer zoom.
 */

export type CameraState = {
  x: number;
  y: number;
  zoom: number;
  rot: number;
  focusX: number;
  focusY: number;
};

const BASE: CameraState = { x: 0, y: 0, zoom: 1, rot: 0, focusX: 540, focusY: 960 };

const CameraContext = createContext<CameraState>(BASE);

export const Camera: React.FC<Partial<CameraState> & { children: React.ReactNode; style?: React.CSSProperties }> = ({
  x = 0,
  y = 0,
  zoom = 1,
  rot = 0,
  focusX = 540,
  focusY = 960,
  children,
  style
}) => {
  const state: CameraState = { x, y, zoom, rot, focusX, focusY };
  const transform = [
    `translate(${(focusX + x).toFixed(2)}px, ${(focusY + y).toFixed(2)}px)`,
    `scale(${zoom.toFixed(4)})`,
    `rotate(${rot.toFixed(3)}deg)`,
    `translate(${(-focusX).toFixed(2)}px, ${(-focusY).toFixed(2)}px)`
  ].join(' ');

  return (
    <CameraContext.Provider value={state}>
      <AbsoluteFill style={{ overflow: 'hidden' }}>
        <AbsoluteFill style={{ transform, transformOrigin: '0 0', ...style }}>{children}</AbsoluteFill>
      </AbsoluteFill>
    </CameraContext.Provider>
  );
};

/**
 * Capa con paralaje.
 *
 * `depth` = 1 → se mueve con la cámara (primer plano).
 * `depth` < 1 → se mueve menos (fondo lejano).
 * `depth` > 1 → se adelanta (elemento muy cercano, fuera de foco).
 */
export const Parallax: React.FC<{ depth?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({
  depth = 1,
  children,
  style
}) => {
  const cam = useContext(CameraContext);
  const dx = -cam.x * (depth - 1);
  const dy = -cam.y * (depth - 1);
  return (
    <AbsoluteFill
      style={{
        transform: `translate(${dx.toFixed(2)}px, ${dy.toFixed(2)}px)`,
        transformOrigin: '0 0',
        ...style
      }}
    >
      {children}
    </AbsoluteFill>
  );
};

/** Luz de estudio que se mueve con la cámara pero no con los personajes. */
export const MovingKeyLight: React.FC<{ x: number; y: number; size?: number; color?: string; opacity?: number }> = ({
  x,
  y,
  size = 1100,
  color = '#FB6103',
  opacity = 0.28
}) => (
  <div
    style={{
      position: 'absolute',
      left: x - size / 2,
      top: y - size / 2,
      width: size,
      height: size,
      borderRadius: '50%',
      background: `radial-gradient(circle, ${color} 0%, transparent 66%)`,
      filter: 'blur(60px)',
      opacity,
      pointerEvents: 'none'
    }}
  />
);
