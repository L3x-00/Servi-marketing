import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { Logo } from '../brand/Logo';
import { colors, fonts, weights } from '../brand/tokens';
import { EASE_OUT, fadeWindow, range, springProgress } from '../lib/motion';
import { FORMATS } from '../lib/formats';
import { BEATS } from './timeline';
import { COPY, hasCommercialData, type CommercialData } from './copy';

/**
 * Capa gráfica del piloto: rótulos, viñeta, destello y guías de revisión.
 *
 * Todo se calcula desde el frame. No hay animaciones CSS, ni estado, ni azar:
 * el frame que se ve en Studio es el frame que se renderiza.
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
  weight?: number;
  align?: 'left' | 'center';
}> = ({
  words,
  size,
  delay,
  stagger = 4,
  color = colors.cream,
  accent,
  accentColor = colors.orange,
  weight = weights.semibold,
  align = 'left'
}) => {
  const frame = useCurrentFrame();

  return (
    <div
      style={{
        display: 'flex',
        flexWrap: 'wrap',
        gap: `0 ${size * 0.24}px`,
        justifyContent: align === 'center' ? 'center' : 'flex-start',
        fontSize: size,
        fontWeight: weight,
        lineHeight: 1.04,
        letterSpacing: -1,
        fontFamily: fonts.display,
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

/** Frase de tono sobre el plano de las manos. */
export const OpeningCaption: React.FC = () => {
  const frame = useCurrentFrame();
  const opacity = fadeWindow({ frame, start: BEATS.opening.in, end: BEATS.opening.out, fadeIn: 12, fadeOut: 12 });

  if (opacity <= 0) return null;

  const rule = range({ frame, input: [BEATS.opening.in, BEATS.opening.in + 22], output: [0, 54], easing: EASE_OUT });
  const shift = range({ frame, input: [BEATS.opening.in, BEATS.opening.in + 30], output: [22, 0], easing: EASE_OUT });

  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      {/* Base tenue bajo el rótulo: el plano de apertura tiene la válvula y
          el tubo justo detrás del texto y el naranja se perdía. */}
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          bottom: 0,
          height: 700,
          opacity,
          background: 'linear-gradient(180deg, rgba(13,11,8,0) 0%, rgba(13,11,8,0.30) 52%, rgba(13,11,8,0.62) 100%)'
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
            {COPY.opening.kicker}
          </div>
        </div>
        <div style={{ maxWidth: 760 }}>
          <WordLine words={COPY.opening.line.split(' ')} size={58} delay={BEATS.opening.in + 4} stagger={3} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** Destello cálido al levantar la vista: separa el oficio del cierre. */
export const Bloom: React.FC = () => {
  const frame = useCurrentFrame();
  const envelope = fadeWindow({
    frame,
    start: BEATS.bloom.at,
    end: BEATS.bloom.at + BEATS.bloom.length,
    fadeIn: 10,
    fadeOut: 18
  });

  if (envelope <= 0) return null;

  return (
    <AbsoluteFill
      style={{
        pointerEvents: 'none',
        mixBlendMode: 'screen',
        opacity: envelope * 0.5,
        background: `radial-gradient(70% 46% at 50% 34%, ${colors.amber} 0%, rgba(254, 165, 33, 0.28) 42%, rgba(254, 165, 33, 0) 74%)`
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
const CommercialRow: React.FC<{ data: CommercialData }> = ({ data }) => {
  if (!hasCommercialData(data)) return null;

  const rows = [
    { kind: 'chat' as const, value: data.whatsapp },
    { kind: 'phone' as const, value: data.phone },
    { kind: 'pin' as const, value: data.location }
  ].filter((row) => Boolean(row.value));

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

/** Cierre: frase aprobada, filete naranja, logo oficial y bajada de marca. */
export const ClosingLockup: React.FC<{ commercial?: CommercialData }> = ({ commercial = {} }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const rule = range({
    frame,
    input: [BEATS.closingLine.in + 12, BEATS.closingLine.in + 34],
    output: [0, 96],
    easing: EASE_OUT
  });
  const logoDelay = Math.round(BEATS.closingLogo.in);
  const logoScale = springProgress({ frame, fps, delayInFrames: logoDelay, preset: 'calm', from: 0.97, to: 1 });
  const logoOpacity = range({ frame, input: [logoDelay, logoDelay + 12], output: [0, 1], easing: EASE_OUT });
  const brandOpacity = range({ frame, input: [BEATS.closingBrand.in, BEATS.closingBrand.in + 12], output: [0, 1], easing: EASE_OUT });
  const ctaOpacity = range({ frame, input: [BEATS.closingBrand.in + 8, BEATS.closingBrand.in + 20], output: [0, 1], easing: EASE_OUT });

  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      {/* Base oscura: asegura contraste del texto sin apagar la escena. */}
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          bottom: 0,
          height: 900,
          opacity: range({ frame, input: [BEATS.closingLine.in - 6, BEATS.closingLine.in + 16], output: [0, 1], easing: EASE_OUT }),
          background: 'linear-gradient(180deg, rgba(13,11,8,0) 0%, rgba(13,11,8,0.42) 46%, rgba(13,11,8,0.72) 100%)'
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: SAFE.left,
          right: SAFE.right,
          bottom: SAFE.bottom + 24,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          textAlign: 'center'
        }}
      >
        <WordLine words={COPY.closing.lineA} size={80} delay={BEATS.closingLine.in} stagger={4} align="center" />
        <WordLine
          words={COPY.closing.lineB}
          size={80}
          delay={BEATS.closingLine.in + 8}
          stagger={4}
          accent={COPY.closing.accent}
          align="center"
        />

        <div style={{ width: rule, height: 6, borderRadius: 3, backgroundColor: colors.orange, marginTop: 30 }} />

        <div
          style={{
            marginTop: 34,
            opacity: logoOpacity,
            transform: `scale(${logoScale})`,
            filter: `drop-shadow(0 18px 40px rgba(13, 11, 8, 0.45))`
          }}
        >
          <Logo width={286} />
        </div>

        <div
          style={{
            marginTop: 16,
            opacity: brandOpacity,
            fontSize: 30,
            fontWeight: weights.medium,
            letterSpacing: 1.6,
            color: 'rgba(250, 247, 242, 0.82)',
            fontFamily: fonts.body
          }}
        >
          {COPY.brand.sub}
        </div>

        <div style={{ opacity: ctaOpacity }}>
          <CommercialRow data={commercial} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** Viñeta fija: enmarca el render sin coste de escena. */
export const Vignette: React.FC = () => (
  <AbsoluteFill
    style={{
      pointerEvents: 'none',
      background:
        'radial-gradient(118% 78% at 50% 40%, rgba(0,0,0,0) 44%, rgba(58,32,12,0.18) 78%, rgba(30,16,6,0.42) 100%)'
    }}
  />
);

/** Entrada desde negro: evita que el primer frame aparezca de golpe. */
export const FadeIn: React.FC = () => {
  const frame = useCurrentFrame();
  const opacity = range({ frame, input: [0, 12], output: [1, 0], easing: EASE_OUT });
  if (opacity <= 0) return null;
  return <AbsoluteFill style={{ pointerEvents: 'none', backgroundColor: '#0D0B08', opacity }} />;
};

/** Guías de zonas seguras para la revisión (no van en la exportación). */
export const SafeGuides: React.FC = () => (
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
export const Slate: React.FC = () => (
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
    {COPY.slate}
  </div>
);
