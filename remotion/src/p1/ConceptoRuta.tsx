import React from 'react';
import { AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig } from 'remotion';
import { colors, fonts, weights } from '../brand/tokens';
import { EASE_IN_OUT, EASE_OUT, range, springProgress } from '../lib/motion';
import { Logo } from '../brand/Logo';
import { KineticText } from '../components/KineticText';
import { DeviceFrame } from '../components/DeviceFrame';
import { Chip } from '../components/Chip';
import { RoutePath } from '../components/RoutePath';
import { Marquee } from '../components/Marquee';
import { GridBackdrop, Glow } from '../components/GridBackdrop';
import { Grain } from '../components/Texture';
import { SectionReveal, Plate, ColorFlash } from './shared';
import { p1Copy } from './copy';

/**
 * Concepto B — "Ruta".
 *
 * Una línea recorre la pantalla y ordena oficios, como un índice dibujado a
 * mano. Después esa línea se convierte en el recorrido de registro sobre la
 * captura real. Fondo oscuro, trazo de acento y cinta tipográfica: más
 * cinematográfico que el concepto A, sin perder la identidad de marca.
 */

const MARGIN = 72;

const RutaHeader: React.FC<{ meta: string; color: string; ruleColor: string }> = ({ meta, color, ruleColor }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const rule = range({ frame, input: [0, 26], output: [0, 1], easing: EASE_OUT });

  return (
    <>
      <div style={{ position: 'absolute', top: 84, left: MARGIN }}>
        <Logo width={64} delayInSeconds={0.12} />
      </div>
      <div
        style={{
          position: 'absolute',
          top: 108,
          right: MARGIN,
          fontFamily: fonts.body,
          fontSize: 22,
          fontWeight: weights.semibold,
          letterSpacing: 6,
          textTransform: 'uppercase',
          color,
          opacity: range({ frame, input: [Math.round(0.26 * fps), Math.round(0.5 * fps)], output: [0, 1] })
        }}
      >
        {meta}
      </div>
      <div
        style={{
          position: 'absolute',
          top: 186,
          left: MARGIN,
          width: (1080 - MARGIN * 2) * rule,
          height: 2,
          backgroundColor: ruleColor,
          opacity: 0.5
        }}
      />
    </>
  );
};

const RUTA_PATH =
  'M 150 800 C 470 796, 610 880, 760 976 S 330 1120, 240 1204 S 620 1318, 780 1400 S 470 1550, 610 1660';

const RUTA_NODES = [
  { x: 760, y: 976, label: 'Gasfitería', side: 'left' as const, at: 0.16 },
  { x: 240, y: 1204, label: 'Gastronomía', side: 'right' as const, at: 0.42 },
  { x: 780, y: 1400, label: 'Diseño', side: 'left' as const, at: 0.66 },
  { x: 610, y: 1660, label: 'Electricidad', side: 'right' as const, at: 0.9 }
];

const MARQUEE_WORDS = ['Gasfitería', 'Electricidad', 'Carpintería', 'Gastronomía', 'Diseño', 'Contabilidad', 'Mecánica', 'Transporte'];

const RutaA: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <AbsoluteFill style={{ backgroundColor: colors.warmDark }}>
      <AbsoluteFill style={{ background: 'linear-gradient(165deg, #100D09 0%, #17120C 55%, #0B0907 100%)' }} />
      <GridBackdrop color={colors.cream} opacity={0.1} gap={64} />
      <Glow color={colors.orange} size={960} x={12} y={30} opacity={0.34} blur={130} />
      <Glow color={colors.amber} size={620} x={92} y={86} opacity={0.16} blur={110} />

      <RutaHeader meta="Junín · Perú" color={colors.cream} ruleColor={colors.cream} />

      <div style={{ position: 'absolute', top: 214, left: MARGIN }}>
        <Plate label="Plataforma local" delayInSeconds={0.34} color={colors.amber} lineColor={colors.orange} />
      </div>

      <div style={{ position: 'absolute', top: 286, left: MARGIN, right: MARGIN }}>
        <KineticText
          lines={[
            { text: 'Tu servicio' },
            { text: 'también tiene' },
            { text: 'un lugar' },
            { text: 'en Servi.', accent: true }
          ]}
          delayInSeconds={0.12}
          staggerInSeconds={0.09}
          fontSize={110}
          lineHeight={1.02}
          color={colors.cream}
          accentColor={colors.orange}
          weight={600}
          letterSpacing={-0.025}
          preset="snappy"
        />
      </div>

      <RoutePath
        path={RUTA_PATH}
        nodes={RUTA_NODES}
        startFrame={26}
        endFrame={Math.round(5.8 * fps)}
        color={colors.orange}
        nodeColor={colors.amber}
        labelColor={colors.cream}
        labelSize={29}
        strokeWidth={5}
      />

      <div style={{ position: 'absolute', top: 1738, left: 0, right: 0, height: 150 }}>
        <div
          style={{
            position: 'absolute',
            left: MARGIN,
            top: 0,
            fontFamily: fonts.body,
            fontSize: 18,
            fontWeight: weights.semibold,
            letterSpacing: 5,
            textTransform: 'uppercase',
            color: 'rgba(250,247,242,0.42)',
            opacity: range({ frame, input: [30, 60], output: [0, 1] })
          }}
        >
          Especialidades
        </div>
        <Marquee distance={MARQUEE_WORDS.length * 360} speed={62}>
          {MARQUEE_WORDS.map((word) => (
            <span
              key={word}
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                justifyContent: 'center',
                width: 360,
                fontFamily: fonts.display,
                fontSize: 46,
                fontWeight: 500,
                letterSpacing: 3,
                textTransform: 'uppercase',
                color: 'transparent',
                WebkitTextStroke: `1.2px rgba(250,247,242,0.62)`
              }}
            >
              {word}
            </span>
          ))}
        </Marquee>
        <div
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            bottom: 0,
            height: 2,
            background: 'linear-gradient(90deg, transparent, rgba(251,97,3,0.7), transparent)',
            opacity: range({ frame, input: [40, 70], output: [0, 1] })
          }}
        />
      </div>

      <Grain opacity={0.05} />
      <ColorFlash color={colors.orange} at={0} duration={12} opacity={0.22} />
    </AbsoluteFill>
  );
};

const RutaB: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enter = springProgress({ frame, fps, delayInFrames: 16, preset: 'calm', from: 0, to: 1 });
  const deviceY = (1 - enter) * 260;
  const deviceOpacity = range({ frame, input: [16, 42], output: [0, 1] });
  const pan = range({ frame, input: [66, 196], output: [0, 258], easing: EASE_IN_OUT });
  const sheen = range({ frame, input: [74, 118], output: [-120, 130], easing: EASE_IN_OUT });

  return (
    <AbsoluteFill>
      <SectionReveal edgeColor={colors.orange} direction="down">
        <AbsoluteFill style={{ background: 'linear-gradient(200deg, #16110B 0%, #0D0B08 62%, #191208 100%)' }}>
          <Glow color={colors.orange} size={820} x={78} y={26} opacity={0.28} blur={120} />
          <Glow color={colors.amber} size={560} x={18} y={84} opacity={0.14} blur={100} />
          <GridBackdrop color={colors.cream} opacity={0.07} gap={64} />

          <div style={{ position: 'absolute', top: 200, left: MARGIN }}>
            <Plate label="En Servi" delayInSeconds={0.12} color={colors.amber} lineColor={colors.orange} />
          </div>

          <div style={{ position: 'absolute', top: 264, left: MARGIN, right: MARGIN }}>
            <KineticText
              lines={[{ text: 'Crea tu perfil' }, { text: 'y presenta' }, { text: 'tus servicios.', accent: true }]}
              delayInSeconds={0.18}
              staggerInSeconds={0.09}
              fontSize={86}
              lineHeight={1.04}
              color={colors.cream}
              accentColor={colors.orange}
              weight={600}
              letterSpacing={-0.02}
              preset="soft"
            />
          </div>

          <div
            style={{
              position: 'absolute',
              top: 660,
              left: 0,
              right: 0,
              display: 'flex',
              justifyContent: 'center',
              perspective: 1800,
              opacity: deviceOpacity,
              transform: `translateY(${deviceY}px)`
            }}
          >
            <div style={{ transform: `rotateX(${(1 - enter) * 7}deg)`, transformStyle: 'preserve-3d' }}>
              <DeviceFrame
                src="app/web_registro_proveedor2.jpg"
                crop={{ x: 0, y: pan, width: 1080, height: 0 }}
                width={460}
                height={780}
                radius={42}
                glow="rgba(251,97,3,0.3)"
              >
                <div
                  style={{
                    position: 'absolute',
                    top: 0,
                    bottom: 0,
                    width: '55%',
                    left: `${sheen}%`,
                    background:
                      'linear-gradient(100deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.22) 50%, rgba(255,255,255,0) 100%)',
                    transform: 'skewX(-12deg)',
                    pointerEvents: 'none'
                  }}
                />
              </DeviceFrame>
            </div>
          </div>

          <div
            style={{
              position: 'absolute',
              top: 1556,
              left: MARGIN,
              right: MARGIN,
              display: 'flex',
              justifyContent: 'center',
              gap: 14,
              flexWrap: 'wrap'
            }}
          >
            <Chip label="Especialidades" delayInSeconds={3.4} fontSize={26} dot dotColor={colors.orange} />
            <Chip label="Tu descripción" delayInSeconds={3.62} fontSize={26} dot dotColor={colors.amber} />
            <Chip label="Fotos de tu trabajo" delayInSeconds={3.84} fontSize={26} dot dotColor={colors.amberLight} />
          </div>

          <div
            style={{
              position: 'absolute',
              bottom: 96,
              left: MARGIN,
              right: MARGIN,
              display: 'flex',
              justifyContent: 'space-between',
              fontFamily: fonts.body,
              fontSize: 21,
              letterSpacing: 5,
              textTransform: 'uppercase',
              color: 'rgba(250,247,242,0.4)',
              opacity: range({ frame, input: [100, 130], output: [0, 1] })
            }}
          >
            <span>Perfil profesional</span>
            <span>Servi · Junín</span>
          </div>

          <Grain opacity={0.05} />
          <ColorFlash color={colors.orange} at={0} duration={12} opacity={0.16} />
        </AbsoluteFill>
      </SectionReveal>
    </AbsoluteFill>
  );
};

const RutaC: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cta = springProgress({ frame, fps, delayInFrames: Math.round(2.0 * fps), preset: 'snappy', from: 0, to: 1 });

  return (
    <AbsoluteFill>
      <SectionReveal edgeColor={colors.orange} direction="down">
        <AbsoluteFill style={{ background: 'linear-gradient(180deg, #FAF7F2 0%, #F2ECE2 100%)' }}>
          <GridBackdrop color={colors.warmDark} opacity={0.1} gap={58} />
          <Glow color={colors.amber} size={820} x={50} y={40} opacity={0.3} blur={110} />
          <Glow color={colors.orange} size={560} x={50} y={96} opacity={0.12} blur={100} />

          <div
            style={{
              position: 'absolute',
              inset: 0,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              gap: 44
            }}
          >
            <Logo width={148} delayInSeconds={0.1} />
            <KineticText
              lines={[{ text: 'Haz visible' }, { text: 'lo que sabes' }, { text: 'hacer.', accent: true }]}
              delayInSeconds={0.16}
              staggerInSeconds={0.1}
              fontSize={100}
              lineHeight={1.04}
              color={colors.warmDark}
              accentColor={colors.orange}
              weight={600}
              align="center"
              letterSpacing={-0.028}
              preset="soft"
            />
            <span
              style={{
                fontFamily: fonts.body,
                fontSize: 26,
                fontWeight: weights.medium,
                color: 'rgba(13,11,8,0.62)',
                opacity: range({ frame, input: [Math.round(1.2 * fps), Math.round(1.55 * fps)], output: [0, 1] })
              }}
            >
              Crea tu perfil en Servi.
            </span>
            <div
              style={{
                marginTop: 10,
                padding: '30px 68px',
                borderRadius: 999,
                backgroundColor: colors.orange,
                color: colors.warmDark,
                fontFamily: fonts.display,
                fontSize: 42,
                fontWeight: 600,
                letterSpacing: -0.01,
                opacity: Math.min(1, cta * 1.4),
                transform: `scale(${0.9 + cta * 0.1})`,
                boxShadow: '0 24px 60px rgba(251,97,3,0.28)'
              }}
            >
              {p1Copy.ctaButton}
            </div>
            <div
              style={{
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: 12,
                opacity: range({ frame, input: [Math.round(2.8 * fps), Math.round(3.15 * fps)], output: [0, 1] })
              }}
            >
              <span
                style={{
                  fontFamily: fonts.body,
                  fontSize: 22,
                  letterSpacing: 7,
                  textTransform: 'uppercase',
                  color: 'rgba(13,11,8,0.5)'
                }}
              >
                {p1Copy.brandLine}
              </span>
              <span style={{ fontFamily: fonts.body, fontSize: 22, color: 'rgba(13,11,8,0.55)' }}>
                Disponible en Google Play
              </span>
            </div>
          </div>

          <Grain opacity={0.035} />
        </AbsoluteFill>
      </SectionReveal>
    </AbsoluteFill>
  );
};

export const P1_RUTA_DURATION = 660;

export const ConceptoRuta: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: colors.warmDark }}>
      <Sequence durationInFrames={306}>
        <RutaA />
      </Sequence>
      <Sequence from={282} durationInFrames={240}>
        <RutaB />
      </Sequence>
      <Sequence from={510} durationInFrames={150}>
        <RutaC />
      </Sequence>
    </AbsoluteFill>
  );
};
