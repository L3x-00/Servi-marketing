import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { colors, fonts, weights } from '../brand/tokens';
import { EASE_IN_OUT, EASE_OUT, range } from '../lib/motion';

type RevealProps = {
  children: React.ReactNode;
  /** Color de la línea de avance en el borde del revelado. */
  edgeColor?: string;
  edgeWidth?: number;
  /** 'up': el contenido aparece desde abajo creciendo hacia arriba. */
  direction?: 'up' | 'down';
  /** Fondo de la cortina. Por defecto, tinta cálida. */
  curtainColor?: string;
};

/**
 * Revelado de sección completa.
 *
 * El contenido nuevo se descubre con clip-path y una línea de acento marca el
 * borde del avance. No es una transición CSS: todo depende del frame.
 */
export const SectionReveal: React.FC<RevealProps> = ({ children, edgeColor, edgeWidth = 6, direction = 'up' }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const length = Math.min(22, durationInFrames);
  const p = range({ frame, input: [0, length], output: [0, 1], easing: EASE_IN_OUT });
  const covered = (1 - p) * 100;

  return (
    <AbsoluteFill>
      <AbsoluteFill
        style={{
          clipPath: direction === 'up' ? `inset(${covered}% 0 0 0)` : `inset(0 0 ${covered}% 0)`
        }}
      >
        {children}
      </AbsoluteFill>
      {edgeColor && p > 0 && p < 1 ? (
        <div
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            height: edgeWidth,
            top: direction === 'up' ? `${covered}%` : undefined,
            bottom: direction === 'down' ? `${covered}%` : undefined,
            backgroundColor: edgeColor
          }}
        />
      ) : null}
    </AbsoluteFill>
  );
};

/**
 * Revelado con cortina para el concepto D.
 *
 * La escena nueva se descubre con una cortina opaca que entra, cubre el cuadro
 * y sale por el lado opuesto. Así el corte nunca deja dos titulares a medio
 * dibujar: la cortina tapa la costura entre escena y escena.
 *
 * `v` es la fracción tapada: 1 → 0 (la cortina ya llenó el cuadro) → 1.
 * Se mantiene aparte de `SectionReveal` para no alterar los conceptos A, B y C.
 */
export const CurtainReveal: React.FC<RevealProps> = ({
  children,
  edgeColor,
  edgeWidth = 6,
  direction = 'up',
  curtainColor = 'linear-gradient(180deg, #14100B 0%, #0D0B08 100%)'
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const length = Math.min(14, durationInFrames);
  const p = range({ frame, input: [0, length], output: [0, 1], easing: EASE_IN_OUT });
  const v = p < 0.5 ? 1 - 2 * p : 2 - 2 * p;
  const shift = direction === 'up' ? (1 - 2 * p) * 100 : (2 * p - 1) * 100;

  return (
    <AbsoluteFill>
      <AbsoluteFill
        style={{
          clipPath:
            direction === 'up' ? `inset(${(v * 100).toFixed(2)}% 0 0 0)` : `inset(0 0 ${(v * 100).toFixed(2)}% 0)`
        }}
      >
        {children}
      </AbsoluteFill>

      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          height: '100%',
          transform: `translateY(${shift.toFixed(2)}%)`,
          background: curtainColor
        }}
      >
        {edgeColor ? (
          <div
            style={{
              position: 'absolute',
              left: 0,
              right: 0,
              height: edgeWidth,
              top: direction === 'up' ? 0 : undefined,
              bottom: direction === 'down' ? 0 : undefined,
              backgroundColor: edgeColor
            }}
          />
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

type PlateProps = {
  label: string;
  delayInSeconds?: number;
  color?: string;
  lineColor?: string;
  fontSize?: number;
  align?: 'left' | 'center';
};

/** Antetítulo con línea corta. No es parte de la interfaz. */
export const Plate: React.FC<PlateProps> = ({
  label,
  delayInSeconds = 0,
  color = colors.amber,
  lineColor = colors.orange,
  fontSize = 26,
  align = 'left'
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const delay = Math.round(delayInSeconds * fps);
  const opacity = range({ frame, input: [delay, delay + 10], output: [0, 1], easing: EASE_OUT });
  const width = range({ frame, input: [delay, delay + 20], output: [0, 56], easing: EASE_OUT });

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: align === 'center' ? 'column' : 'row',
        alignItems: 'center',
        gap: fontSize * 0.6,
        opacity
      }}
    >
      <span style={{ width: align === 'center' ? width : width, height: 3, backgroundColor: lineColor, borderRadius: 2 }} />
      <span
        style={{
          fontFamily: fonts.body,
          fontSize,
          fontWeight: weights.semibold,
          letterSpacing: fontSize * 0.18,
          textTransform: 'uppercase',
          color
        }}
      >
        {label}
      </span>
    </div>
  );
};

/** Franja de color que cruza la pantalla una sola vez. */
export const ColorFlash: React.FC<{ color: string; at: number; duration?: number; opacity?: number }> = ({
  color,
  at,
  duration = 10,
  opacity = 0.6
}) => {
  const frame = useCurrentFrame();
  const value = range({ frame, input: [at, at + duration], output: [opacity, 0], easing: EASE_OUT });
  if (frame < at) return null;
  return <AbsoluteFill style={{ backgroundColor: color, opacity: value, pointerEvents: 'none' }} />;
};
