import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { Logo } from '../brand/Logo';
import { colors, fonts, weights } from '../brand/tokens';
import { EASE_OUT, fadeWindow, range, springProgress } from '../lib/motion';
import { FORMATS } from '../lib/formats';
import { P2_BEATS } from './timeline';
import { P2_COPY, P2_COMMERCIAL, type P2CommercialData } from './copy';

/**
 * Capa gráfica del piloto P2.
 *
 * Todo se calcula desde el frame: sin CSS transitions, sin estado, sin azar.
 * El frame que se ve en Studio es el frame que se renderiza.
 */

const SAFE = FORMATS.vertical.safeArea;
const textShadow = '0 6px 26px rgba(13, 11, 8, 0.55)';

/** Línea de palabras con entrada escalonada y desenfoque decreciente. */
const WordLine: React.FC<{
  words: readonly string[];
  size: number;
  delay: number;
  stagger?: number;
  color?: string;
  accent?: string;
  accentColor?: string;
  align?: 'left' | 'center';
}> = ({ words, size, delay, stagger = 3, color = colors.cream, accent, accentColor = colors.amber, align = 'left' }) => {
  const frame = useCurrentFrame();

  return (
    <div
      style={{
        display: 'flex',
        flexWrap: 'wrap',
        justifyContent: align === 'center' ? 'center' : 'flex-start',
        gap: `0 ${size * 0.26}px`,
        fontFamily: fonts.display,
        fontSize: size,
        lineHeight: 1.06,
        fontWeight: weights.bold,
        letterSpacing: -0.6,
        textShadow
      }}
    >
      {words.map((word, index) => {
        const start = delay + index * stagger;
        const opacity = range({ frame, input: [start, start + 9], output: [0, 1], easing: EASE_OUT });
        const translateY = range({ frame, input: [start, start + 16], output: [size * 0.34, 0], easing: EASE_OUT });
        const blur = range({ frame, input: [start, start + 12], output: [9, 0], easing: EASE_OUT });

        return (
          <span
            key={`${word}-${index}`}
            style={{
              display: 'inline-block',
              transform: `translateY(${translateY}px)`,
              opacity,
              filter: blur > 0.05 ? `blur(${blur}px)` : undefined,
              color: accent && word === accent ? accentColor : color
            }}
          >
            {word}
          </span>
        );
      })}
    </div>
  );
};

/** Frase de tono sobre el plano abierto de la sala. */
export const P2OpeningCaption: React.FC = () => {
  const frame = useCurrentFrame();
  const opacity = fadeWindow({ frame, start: P2_BEATS.opening.in, end: P2_BEATS.opening.out, fadeIn: 12, fadeOut: 10 });

  if (opacity <= 0) return null;

  const rule = range({ frame, input: [P2_BEATS.opening.in, P2_BEATS.opening.in + 22], output: [0, 54], easing: EASE_OUT });
  const shift = range({ frame, input: [P2_BEATS.opening.in, P2_BEATS.opening.in + 30], output: [22, 0], easing: EASE_OUT });

  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          bottom: 0,
          height: 760,
          opacity,
          background: 'linear-gradient(180deg, rgba(13,11,8,0) 0%, rgba(13,11,8,0.28) 52%, rgba(13,11,8,0.62) 100%)'
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: SAFE.left,
          right: SAFE.right,
          bottom: SAFE.bottom + 96,
          opacity,
          transform: `translateY(${shift}px)`
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: 18, marginBottom: 22 }}>
          <div style={{ width: rule, height: 5, borderRadius: 3, backgroundColor: colors.orange }} />
          <div
            style={{
              fontSize: 30,
              fontWeight: weights.semibold,
              letterSpacing: 7,
              textTransform: 'uppercase',
              color: colors.amberLight,
              fontFamily: fonts.display,
              textShadow
            }}
          >
            {P2_COPY.opening.kicker}
          </div>
        </div>
        <div style={{ maxWidth: 800 }}>
          <WordLine words={P2_COPY.opening.line.split(' ')} size={58} delay={P2_BEATS.opening.in + 4} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

/**
 * Destello del encendido: se suma a la luz que ya hace Blender.
 *
 * Entra justo en el parpadeo (frames 78–108) y se va antes del corte a la
 * bajada, sin tapar la cara del personaje.
 */
export const P2LightBloom: React.FC = () => {
  const frame = useCurrentFrame();
  const envelope = fadeWindow({
    frame,
    start: P2_BEATS.light.at,
    end: P2_BEATS.light.at + P2_BEATS.light.length,
    fadeIn: 8,
    fadeOut: 18
  });

  if (envelope <= 0) return null;

  const pulse = 0.72 + 0.28 * Math.sin(frame * 0.55);

  return (
    <AbsoluteFill
      style={{
        pointerEvents: 'none',
        mixBlendMode: 'screen',
        opacity: envelope * 0.42 * pulse,
        background: `radial-gradient(58% 38% at 55% 26%, ${colors.amberLight} 0%, rgba(254, 165, 33, 0.30) 40%, rgba(254, 165, 33, 0) 76%)`
      }}
    />
  );
};

/** Halo suave de lámpara encendida en el plano final. */
export const P2LampGlow: React.FC = () => {
  const frame = useCurrentFrame();
  const opacity = range({ frame, input: [196, 216], output: [0, 0.3], easing: EASE_OUT });

  if (opacity <= 0) return null;

  return (
    <AbsoluteFill
      style={{
        pointerEvents: 'none',
        mixBlendMode: 'screen',
        opacity,
        background: `radial-gradient(34% 24% at 60% 20%, rgba(255, 214, 150, 0.9) 0%, rgba(254, 165, 33, 0.18) 46%, rgba(254, 165, 33, 0) 78%)`
      }}
    />
  );
};

const Icon: React.FC<{ kind: 'chat' | 'phone' | 'pin' }> = ({ kind }) => {
  const common = {
    width: 34,
    height: 34,
    viewBox: '0 0 24 24',
    fill: 'none',
    stroke: colors.amberLight,
    strokeWidth: 1.7,
    strokeLinecap: 'round' as const,
    strokeLinejoin: 'round' as const
  };

  if (kind === 'phone') {
    return (
      <svg {...common}>
        <path d="M6.5 3.5h3l1.5 4-2 1.5a12 12 0 0 0 5.5 5.5l1.5-2 4 1.5v3a2 2 0 0 1-2.2 2A16.5 16.5 0 0 1 4.5 5.7 2 2 0 0 1 6.5 3.5Z" />
      </svg>
    );
  }

  if (kind === 'pin') {
    return (
      <svg {...common}>
        <path d="M12 21s6.5-6.1 6.5-10.5a6.5 6.5 0 1 0-13 0C5.5 14.9 12 21 12 21Z" />
        <circle cx="12" cy="10.4" r="2.4" />
      </svg>
    );
  }

  return (
    <svg {...common}>
      <path d="M20.5 11.6c0 4-3.9 7.2-8.7 7.2a10 10 0 0 1-2.6-.34L4.5 20l1.1-3.5A6.9 6.9 0 0 1 3.5 11.6c0-4 3.9-7.2 8.7-7.2s8.3 3.2 8.3 7.2Z" />
    </svg>
  );
};

/** Pieza comercial opcional. Sin datos aprobados no dibuja nada. */
const CommercialRow: React.FC<{ data: P2CommercialData }> = ({ data }) => {
  const rows = [
    { kind: 'chat' as const, value: data.whatsapp },
    { kind: 'phone' as const, value: data.phone },
    { kind: 'pin' as const, value: data.location }
  ].filter((row) => Boolean(row.value));

  if (rows.length === 0) return null;

  return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 30, marginTop: 26 }}>
      {rows.map((row) => (
        <div key={row.kind} style={{ display: 'flex', alignItems: 'center', gap: 11 }}>
          <Icon kind={row.kind} />
          <span style={{ fontSize: 30, fontFamily: fonts.body, color: colors.cream, letterSpacing: 0.4 }}>{row.value}</span>
        </div>
      ))}
    </div>
  );
};

/** Cierre: frase aprobada, logo oficial y nombre de marca. */
export const P2ClosingLockup: React.FC<{ commercial?: P2CommercialData }> = ({ commercial = P2_COMMERCIAL }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const backdrop = range({
    frame,
    input: [P2_BEATS.closingLine.in - 12, P2_BEATS.closingLine.in + 18],
    output: [0, 1],
    easing: EASE_OUT
  });
  const rule = range({
    frame,
    input: [P2_BEATS.closingLine.in + 14, P2_BEATS.closingLine.in + 36],
    output: [0, 96],
    easing: EASE_OUT
  });
  const logoDelay = Math.round(P2_BEATS.closingLogo.in);
  const logoScale = springProgress({ frame, fps, delayInFrames: logoDelay, preset: 'calm', from: 0.97, to: 1 });
  const logoOpacity = range({ frame, input: [logoDelay, logoDelay + 12], output: [0, 1], easing: EASE_OUT });
  const brandOpacity = range({
    frame,
    input: [P2_BEATS.closingBrand.in, P2_BEATS.closingBrand.in + 12],
    output: [0, 1],
    easing: EASE_OUT
  });
  const storeOpacity = range({
    frame,
    input: [P2_BEATS.closingStore.in, P2_BEATS.closingStore.in + 12],
    output: [0, 1],
    easing: EASE_OUT
  });

  if (backdrop <= 0) return null;

  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      {/* Velo pleno: el cierre es una tarjeta de marca, no compite con la sala. */}
      <div style={{ position: 'absolute', inset: 0, opacity: backdrop * 0.88, backgroundColor: colors.warmDark }} />
      <div
        style={{
          position: 'absolute',
          inset: 0,
          opacity: backdrop,
          background: 'radial-gradient(80% 50% at 50% 46%, rgba(254,165,33,0.20) 0%, rgba(13,11,8,0) 68%)'
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: SAFE.left,
          right: SAFE.right,
          top: 0,
          bottom: 0,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          textAlign: 'center',
          paddingBottom: 90,
          opacity: backdrop
        }}
      >
        <WordLine
          words={P2_COPY.closing.line.split(' ')}
          size={78}
          delay={P2_BEATS.closingLine.in}
          stagger={4}
          accent="visto"
          accentColor={colors.amber}
          align="center"
        />

        <div style={{ width: rule, height: 6, borderRadius: 3, backgroundColor: colors.orange, marginTop: 34 }} />

        <div
          style={{
            marginTop: 42,
            opacity: logoOpacity,
            transform: `scale(${logoScale})`,
            filter: 'drop-shadow(0 26px 60px rgba(0, 0, 0, 0.55))'
          }}
        >
          <Logo width={360} />
        </div>

        <div
          style={{
            marginTop: 22,
            opacity: brandOpacity,
            fontFamily: fonts.display,
            fontSize: 74,
            fontWeight: weights.bold,
            letterSpacing: -1,
            color: colors.cream,
            textShadow
          }}
        >
          Servi
        </div>

        <div
          style={{
            marginTop: 10,
            opacity: brandOpacity,
            fontSize: 32,
            fontWeight: weights.medium,
            letterSpacing: 2.2,
            textTransform: 'uppercase',
            color: 'rgba(250, 247, 242, 0.72)',
            fontFamily: fonts.body
          }}
        >
          {P2_COPY.brand.sub}
        </div>

        <div
          style={{
            marginTop: 26,
            opacity: storeOpacity,
            fontSize: 26,
            fontWeight: weights.regular,
            letterSpacing: 0.6,
            color: 'rgba(250, 247, 242, 0.58)',
            fontFamily: fonts.body
          }}
        >
          {P2_COPY.brand.store}
        </div>

        <CommercialRow data={commercial} />
      </div>
    </AbsoluteFill>
  );
};

/** Viñeta fija: enmarca el render sin coste de escena. */
export const P2Vignette: React.FC = () => (
  <AbsoluteFill
    style={{
      pointerEvents: 'none',
      background:
        'radial-gradient(118% 78% at 50% 40%, rgba(0,0,0,0) 46%, rgba(58,32,12,0.16) 80%, rgba(30,16,6,0.38) 100%)'
    }}
  />
);

/** Entrada desde negro: evita que el primer frame aparezca de golpe. */
export const P2FadeIn: React.FC = () => {
  const frame = useCurrentFrame();
  const opacity = range({ frame, input: [0, 12], output: [1, 0], easing: EASE_OUT });
  if (opacity <= 0) return null;
  return <AbsoluteFill style={{ pointerEvents: 'none', backgroundColor: '#0D0B08', opacity }} />;
};

/** Salida a negro en el último medio segundo. */
export const P2FadeOut: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const opacity = range({ frame, input: [durationInFrames - 14, durationInFrames - 1], output: [0, 1], easing: EASE_OUT });
  if (opacity <= 0) return null;
  return <AbsoluteFill style={{ pointerEvents: 'none', backgroundColor: '#0D0B08', opacity }} />;
};

/** Guías de zonas seguras para la revisión (no van en la exportación). */
export const P2SafeGuides: React.FC = () => (
  <AbsoluteFill style={{ pointerEvents: 'none', fontFamily: fonts.mono, fontSize: 20, color: 'rgba(250,247,242,0.55)' }}>
    <div
      style={{
        position: 'absolute',
        top: SAFE.top,
        bottom: SAFE.bottom,
        left: SAFE.left,
        right: SAFE.right,
        border: '1px dashed rgba(254,165,33,0.75)'
      }}
    />
    <div style={{ position: 'absolute', top: 0, bottom: 0, left: '50%', width: 1, backgroundColor: 'rgba(250,247,242,0.22)' }} />
    <div style={{ position: 'absolute', left: 0, right: 0, top: '50%', height: 1, backgroundColor: 'rgba(250,247,242,0.22)' }} />
    <div style={{ position: 'absolute', top: SAFE.top + 8, left: SAFE.left + 10 }}>safe top {SAFE.top}</div>
    <div style={{ position: 'absolute', bottom: SAFE.bottom + 8, left: SAFE.left + 10 }}>safe bottom {SAFE.bottom}</div>
  </AbsoluteFill>
);

/** Rótulo interno del piloto; se apaga en la exportación. */
export const P2Slate: React.FC = () => (
  <div
    style={{
      position: 'absolute',
      left: SAFE.left,
      bottom: 40,
      fontFamily: fonts.mono,
      fontSize: 22,
      letterSpacing: 2.4,
      textTransform: 'uppercase',
      color: 'rgba(250,247,242,0.52)'
    }}
  >
    {P2_COPY.slate}
  </div>
);
