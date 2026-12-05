import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { Logo } from '../brand/Logo';
import { colors, fonts, weights } from '../brand/tokens';
import { EASE_IN_OUT, EASE_OUT, range, springProgress } from '../lib/motion';

/**
 * Piezas de interfaz de P1-E.
 *
 * Todas son función del frame: nada depende de transiciones CSS ni de estado.
 * Se mantienen fuera de la composición para que el mismo lenguaje (línea de
 * avance, antetítulo, marca de demostración) se reutilice en otros cortes.
 */

/** Línea que sube desde detrás de una máscara. */
export const RevealLine: React.FC<{
  delay?: number;
  children: React.ReactNode;
  style?: React.CSSProperties;
  /** 0 = solo opacidad, 1 = desplazamiento completo. */
  travel?: number;
}> = ({ delay = 0, children, style, travel = 108 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = springProgress({ frame, fps, delayInFrames: delay, preset: 'soft' });
  return (
    <span style={{ display: 'block', overflow: 'hidden', paddingBottom: 6 }}>
      <span
        style={{
          display: 'block',
          transform: `translateY(${(1 - p) * travel}%)`,
          opacity: Math.min(1, p * 2.6),
          ...style
        }}
      >
        {children}
      </span>
    </span>
  );
};

/** Aparición por barrido lateral con línea de avance (para antetítulos). */
export const Sweep: React.FC<{ delay?: number; width: number; color?: string; children: React.ReactNode }> = ({
  delay = 0,
  width,
  color = colors.orange,
  children
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const d = Math.round(delay * fps);
  const p = range({ frame, input: [d, d + 18], output: [0, 1], easing: EASE_OUT });
  return (
    <span style={{ position: 'relative', display: 'inline-block' }}>
      <span style={{ position: 'relative', zIndex: 1, opacity: Math.min(1, p * 2) }}>{children}</span>
      <span
        style={{
          position: 'absolute',
          left: -8,
          bottom: 2,
          height: 14,
          width: width * p,
          backgroundColor: color,
          opacity: 0.22,
          borderRadius: 2
        }}
      />
    </span>
  );
};

export const TopBar: React.FC<{ label: string; dark?: boolean; delay?: number; counter?: string }> = ({
  label,
  dark = false,
  delay = 0,
  counter
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const inFrame = Math.round(delay * fps);
  const opacity = range({ frame, input: [inFrame, inFrame + 10], output: [0, 1], easing: EASE_OUT });
  const rule = range({ frame, input: [inFrame, inFrame + 20], output: [0, 1], easing: EASE_OUT });
  const ink = dark ? colors.warmDark : colors.cream;

  return (
    <div style={{ position: 'absolute', top: 76, left: 64, right: 64, opacity }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <Logo width={104} delayInSeconds={delay} />
        <div style={{ display: 'flex', alignItems: 'center', gap: 26 }}>
          <span
            style={{
              fontFamily: fonts.mono,
              fontSize: 18,
              letterSpacing: 3,
              textTransform: 'uppercase',
              color: ink,
              opacity: 0.62
            }}
          >
            {label}
          </span>
          {counter ? (
            <span
              style={{
                fontFamily: fonts.mono,
                fontSize: 16,
                letterSpacing: 2,
                color: ink,
                opacity: 0.34
              }}
            >
              {counter}
            </span>
          ) : null}
        </div>
      </div>
      <div
        style={{
          marginTop: 13,
          height: 1,
          backgroundColor: ink,
          opacity: 0.16,
          transform: `scaleX(${rule})`,
          transformOrigin: 'left center'
        }}
      />
    </div>
  );
};

export const Caption: React.FC<{
  delay: number;
  children: React.ReactNode;
  dark?: boolean;
  accent?: string;
  style?: React.CSSProperties;
}> = ({ delay, children, dark = false, accent = colors.orange, style }) => {
  const frame = useCurrentFrame();
  const p = range({ frame, input: [delay, delay + 16], output: [0, 1], easing: EASE_OUT });
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 14, opacity: p, ...style }}>
      <span style={{ width: 42 * p, height: 3, backgroundColor: accent, borderRadius: 2 }} />
      <span style={{ fontFamily: fonts.body, fontSize: 29, letterSpacing: 0.3, color: dark ? colors.warmDark : colors.cream, opacity: 0.88 }}>
        {children}
      </span>
    </div>
  );
};

export const DemoBadge: React.FC<{ label: string; delay?: number }> = ({ label, delay = 0 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const d = Math.round(delay * fps);
  const appear = range({ frame, input: [d, d + 12], output: [0, 1], easing: EASE_OUT });
  return (
    <div
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: 12,
        padding: '12px 24px',
        borderRadius: 999,
        backgroundColor: 'rgba(13,11,8,0.82)',
        border: '1px solid rgba(250,247,242,0.28)',
        opacity: appear,
        transform: `translateY(${(1 - appear) * 14}px)`
      }}
    >
      <span
        style={{
          width: 22,
          height: 22,
          borderRadius: 11,
          border: `2px solid ${colors.amber}`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontFamily: fonts.mono,
          fontSize: 13,
          color: colors.amber
        }}
      >
        i
      </span>
      <span
        style={{
          fontFamily: fonts.body,
          fontSize: 22,
          letterSpacing: 1.4,
          textTransform: 'uppercase',
          color: colors.cream,
          fontWeight: weights.semibold
        }}
      >
        {label}
      </span>
    </div>
  );
};

/** Grano fino: quita el aspecto de vector plano sin tocar la marca. */
export const Grain: React.FC<{ opacity?: number; seed?: number }> = ({ opacity = 0.05, seed = 3 }) => {
  const raw = React.useId();
  const filterId = `grain-${seed}-${raw.replace(/[^a-zA-Z0-9]/g, '')}`;
  return (
    <AbsoluteFill style={{ opacity, mixBlendMode: 'overlay', pointerEvents: 'none' }}>
      <svg width="100%" height="100%" style={{ display: 'block' }}>
        <filter id={filterId} x="0" y="0" width="100%" height="100%">
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed={seed} />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#${filterId})`} opacity="0.55" />
      </svg>
    </AbsoluteFill>
  );
};

/** Viñeta suave para dirigir la mirada al centro. */
export const Vignette: React.FC<{ strength?: number }> = ({ strength = 0.42 }) => (
  <AbsoluteFill
    style={{
      pointerEvents: 'none',
      background: `radial-gradient(ellipse at 50% 46%, rgba(0,0,0,0) 42%, rgba(0,0,0,${strength}) 100%)`
    }}
  />
);

/**
 * Transición entre actos.
 *
 * Una banda diagonal de luz barre el cuadro mientras la escena nueva entra
 * desplazada en el mismo sentido. La escena anterior sigue viva hasta que la
 * banda la tapa, así no hay un frame congelado en el corte.
 */
export const ActReveal: React.FC<{
  edgeColor?: string;
  bandColor?: string;
  direction?: 'left' | 'right';
  frames?: number;
  children: React.ReactNode;
}> = ({ edgeColor = colors.orange, bandColor = '#14100B', direction = 'right', frames = 18, children }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const length = Math.min(frames, durationInFrames);
  const p = range({ frame, input: [0, length], output: [0, 1], easing: EASE_IN_OUT });
  const start = direction === 'right' ? -30 : 130;
  const end = direction === 'right' ? 130 : -30;
  const x = start + (end - start) * p;
  const bandWidth = 46;

  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ clipPath: `polygon(0 0, ${x + 30}% 0, ${x - 30}% 100%, 0 100%)` }}>{children}</AbsoluteFill>
      <div
        style={{
          position: 'absolute',
          top: -60,
          bottom: -60,
          left: `${x}%`,
          width: `${bandWidth}%`,
          transform: 'translateX(-50%) skewX(-14deg)',
          background: `linear-gradient(90deg, rgba(20,16,11,0) 0%, ${bandColor} 22%, ${bandColor} 78%, rgba(20,16,11,0) 100%)`,
          opacity: p > 0.02 && p < 0.98 ? 1 : 0
        }}
      >
        <div style={{ position: 'absolute', left: '50%', top: 0, bottom: 0, width: 8, marginLeft: -4, backgroundColor: edgeColor, opacity: 0.9 }} />
      </div>
    </AbsoluteFill>
  );
};
