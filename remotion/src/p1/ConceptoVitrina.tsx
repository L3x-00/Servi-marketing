import React from 'react';
import { AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig } from 'remotion';
import { colors, fonts, weights } from '../brand/tokens';
import { EASE_IN_OUT, EASE_OUT, range, springProgress } from '../lib/motion';
import { Logo } from '../brand/Logo';
import { KineticText } from '../components/KineticText';
import { CropImage } from '../components/CropImage';
import { Marquee } from '../components/Marquee';
import { GridBackdrop, Glow } from '../components/GridBackdrop';
import { Grain } from '../components/Texture';
import { SectionReveal, Plate, ColorFlash } from './shared';
import { CROPS, p1Copy } from './copy';

/**
 * Concepto C — "Vitrina".
 *
 * Catálogo en movimiento: tres recortes reales del formulario flotan como
 * piezas de exhibición sobre tipografía grande, con una cinta de oficios que
 * cruza la pantalla. Es el concepto más rítmico y social-native de los tres.
 */

const MARGIN = 72;

const VitrinaHeader = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const rule = range({ frame, input: [0, 24], output: [0, 1], easing: EASE_OUT });

  return (
    <>
      <div style={{ position: 'absolute', top: 84, left: MARGIN }}>
        <Logo width={64} delayInSeconds={0.1} />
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
          color: colors.warmDark,
          opacity: range({ frame, input: [Math.round(0.24 * fps), Math.round(0.48 * fps)], output: [0, 1] })
        }}
      >
        Junín · Perú
      </div>
      <div
        style={{
          position: 'absolute',
          top: 186,
          left: MARGIN,
          width: (1080 - MARGIN * 2) * rule,
          height: 2,
          backgroundColor: colors.warmDark,
          opacity: 0.45
        }}
      />
    </>
  );
};

type ShowcaseCard = {
  crop: { x: number; y: number; width: number; height: number };
  label: string;
  index: string;
  left: number;
  top: number;
  rotate: number;
  scale: number;
  /** Deriva vertical de parallax una vez que la ficha ya entró. */
  drift: number;
  delay: number;
};

const CARDS: ShowcaseCard[] = [
  {
    crop: CROPS.cardEspecialidades,
    label: p1Copy.vitrina.cards[0],
    index: '01',
    left: 40,
    top: 1088,
    rotate: -7,
    scale: 0.94,
    drift: -12,
    delay: 22
  },
  {
    crop: CROPS.cardDescripcion,
    label: p1Copy.vitrina.cards[1],
    index: '02',
    left: 540,
    top: 1118,
    rotate: 6,
    scale: 0.94,
    drift: -20,
    delay: 32
  },
  {
    crop: CROPS.cardFotos,
    label: p1Copy.vitrina.cards[2],
    index: '03',
    left: 255,
    top: 916,
    rotate: -2,
    scale: 1,
    drift: -30,
    delay: 42
  }
];

const Card: React.FC<{ card: ShowcaseCard; frame: number; fps: number }> = ({ card, frame, fps }) => {
  const enter = springProgress({ frame, fps, delayInFrames: card.delay, preset: 'soft', from: 0, to: 1 });
  const opacity = range({ frame, input: [card.delay, card.delay + 14], output: [0, 1] });
  const driftY = range({ frame, input: [card.delay + 24, 300], output: [0, card.drift], easing: EASE_IN_OUT });
  const width = 520;

  return (
    <div
      style={{
        position: 'absolute',
        left: card.left,
        top: card.top,
        width,
        borderRadius: 22,
        overflow: 'hidden',
        backgroundColor: colors.paper,
        boxShadow: '0 40px 90px rgba(13,11,8,0.22)',
        opacity,
        transform: `translateY(${(1 - enter) * 240 + driftY}px) rotate(${card.rotate}deg) scale(${
          card.scale * (0.94 + enter * 0.06)
        })`
      }}
    >
      <CropImage src="app/web_registro_proveedor2.jpg" crop={card.crop} width={width} />
      <div
        style={{
          height: 58,
          padding: '0 20px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          backgroundColor: colors.cream,
          borderTop: '1px solid rgba(13,11,8,0.1)'
        }}
      >
        <span
          style={{
            fontFamily: fonts.body,
            fontSize: 17,
            fontWeight: weights.semibold,
            letterSpacing: 2.4,
            textTransform: 'uppercase',
            color: colors.warmDark
          }}
        >
          {card.label}
        </span>
        <span style={{ fontFamily: fonts.mono, fontSize: 16, color: colors.orange }}>{card.index}</span>
      </div>
    </div>
  );
};

const CINTA_WORDS = ['Gasfitería', 'Electricidad', 'Diseño', 'Gastronomía', 'Transporte'];

const VitrinaA: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const bandReveal = range({ frame, input: [52, 84], output: [0, 1], easing: EASE_OUT });

  return (
    <AbsoluteFill style={{ backgroundColor: colors.cream }}>
      <AbsoluteFill style={{ background: 'linear-gradient(185deg, #FAF7F2 0%, #F3ECE1 70%, #EFE6D9 100%)' }} />
      <GridBackdrop color={colors.warmDark} opacity={0.08} gap={58} />
      <Glow color={colors.amber} size={820} x={50} y={34} opacity={0.26} blur={120} />

      <VitrinaHeader />

      <div
        style={{
          position: 'absolute',
          top: 286,
          left: MARGIN,
          right: MARGIN,
          transform: `translateY(${0}px)`,
          opacity: 1
        }}
      >
        <KineticText
          lines={[{ text: 'Tu trabajo' }, { text: 'en vitrina.', accent: true }]}
          delayInSeconds={0.12}
          staggerInSeconds={0.14}
          fontSize={158}
          lineHeight={1.0}
          color={colors.warmDark}
          accentColor={colors.orange}
          weight={600}
          letterSpacing={-0.035}
          preset="snappy"
        />
        <div
          style={{
            marginTop: 26,
            fontFamily: fonts.body,
            fontSize: 34,
            color: 'rgba(13,11,8,0.6)',
            opacity: range({ frame, input: [Math.round(1.1 * fps), Math.round(1.45 * fps)], output: [0, 1] })
          }}
        >
          Para quienes ofrecen servicios en Junín.
        </div>
      </div>

      <div
        style={{
          position: 'absolute',
          top: 782,
          left: MARGIN,
          right: MARGIN,
          opacity: range({ frame, input: [Math.round(1.35 * fps), Math.round(1.7 * fps)], output: [0, 1] })
        }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
            <span style={{ width: 9, height: 9, borderRadius: '50%', backgroundColor: colors.orange, display: 'block' }} />
            <span style={{ width: 9, height: 9, borderRadius: '50%', backgroundColor: colors.amber, display: 'block' }} />
            <span style={{ width: 9, height: 9, borderRadius: '50%', backgroundColor: colors.amberLight, display: 'block' }} />
            <span
              style={{
                marginLeft: 10,
                fontFamily: fonts.body,
                fontSize: 20,
                fontWeight: weights.semibold,
                letterSpacing: 4,
                textTransform: 'uppercase',
                color: 'rgba(13,11,8,0.5)'
              }}
            >
              Las piezas de tu perfil
            </span>
          </div>
          <span style={{ fontFamily: fonts.mono, fontSize: 18, letterSpacing: 2, color: 'rgba(13,11,8,0.45)' }}>
            01 — 03
          </span>
        </div>
        <div style={{ marginTop: 18, height: 1, backgroundColor: 'rgba(13,11,8,0.18)' }} />
      </div>

      {CARDS.map((card) => (
        <Card key={card.index} card={card} frame={frame} fps={fps} />
      ))}

      <div
        style={{
          position: 'absolute',
          top: 1558,
          left: -60,
          width: 1200,
          height: 132,
          transform: `rotate(-3.5deg)`,
          backgroundColor: colors.warmDark,
          clipPath: `inset(0 ${(1 - bandReveal) * 100}% 0 0)`,
          boxShadow: '0 30px 70px rgba(13,11,8,0.28)',
          overflow: 'hidden',
          display: 'flex',
          alignItems: 'center'
        }}
      >
        <Marquee distance={CINTA_WORDS.length * 340} speed={70}>
          {CINTA_WORDS.map((word, index) => (
            <span
              key={word}
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                justifyContent: 'center',
                width: 340,
                fontFamily: fonts.display,
                fontSize: 40,
                fontWeight: 500,
                letterSpacing: 3,
                textTransform: 'uppercase',
                color: index % 2 === 0 ? colors.cream : colors.orange
              }}
            >
              {word}
            </span>
          ))}
        </Marquee>
      </div>

      <div
        style={{
          position: 'absolute',
          bottom: 86,
          left: MARGIN,
          right: MARGIN,
          display: 'flex',
          justifyContent: 'space-between',
          fontFamily: fonts.body,
          fontSize: 21,
          letterSpacing: 5,
          textTransform: 'uppercase',
          color: 'rgba(13,11,8,0.45)',
          opacity: range({ frame, input: [40, 70], output: [0, 1] })
        }}
      >
        <span>Registro de proveedores</span>
        <span>01 / 03</span>
      </div>

      <Grain opacity={0.035} />
      <ColorFlash color={colors.orange} at={0} duration={10} opacity={0.14} />
    </AbsoluteFill>
  );
};

type Row = {
  index: string;
  title: string;
  crop: { x: number; y: number; width: number; height: number };
  size: number;
};

const ROWS: Row[] = [
  { index: '01', title: 'Especialidades', crop: CROPS.cardEspecialidades, size: 72 },
  { index: '02', title: 'Tu descripción', crop: CROPS.cardDescripcion, size: 68 },
  { index: '03', title: 'Fotos de tu trabajo', crop: CROPS.cardFotos, size: 60 }
];

const VitrinaB: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <AbsoluteFill>
      <SectionReveal edgeColor={colors.orangeDeep} direction="down">
        <AbsoluteFill style={{ background: 'linear-gradient(160deg, #FB6103 0%, #F4711A 46%, #FEA521 100%)' }}>
          <GridBackdrop color={colors.warmDark} opacity={0.1} gap={62} fade={false} />

          <div
            style={{
              position: 'absolute',
              top: 96,
              left: MARGIN,
              right: MARGIN,
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'baseline',
              borderBottom: '2px solid rgba(13,11,8,0.3)',
              paddingBottom: 18
            }}
          >
            <span
              style={{
                fontFamily: fonts.body,
                fontSize: 22,
                fontWeight: weights.semibold,
                letterSpacing: 6,
                textTransform: 'uppercase',
                color: colors.warmDark
              }}
            >
              Perfil profesional
            </span>
            <span
              style={{
                fontFamily: fonts.body,
                fontSize: 20,
                letterSpacing: 4,
                textTransform: 'uppercase',
                color: 'rgba(13,11,8,0.62)'
              }}
            >
              02 / 03
            </span>
          </div>

          {ROWS.map((row, index) => {
            const start = index * 15;
            const enter = springProgress({ frame, fps, delayInFrames: start, preset: 'soft', from: 0, to: 1 });
            const reveal = range({ frame, input: [start, start + 20], output: [0, 1], easing: EASE_OUT });
            const line = range({ frame, input: [start, start + 30], output: [0, 1], easing: EASE_OUT });
            const thumbScale = range({ frame, input: [start + 8, start + 34], output: [0.88, 1], easing: EASE_OUT });
            const top = 334 + index * 400;

            return (
              <div
                key={row.index}
                style={{
                  position: 'absolute',
                  top,
                  left: MARGIN,
                  right: MARGIN,
                  height: 400,
                  borderTop: `2px solid rgba(13,11,8,${0.24 * line})`,
                  opacity: reveal,
                  transform: `translateX(${(1 - enter) * 90}px)`
                }}
              >
                <div
                  style={{
                    position: 'absolute',
                    top: 28,
                    left: 0,
                    display: 'flex',
                    alignItems: 'center',
                    gap: 16
                  }}
                >
                  <span
                    style={{
                      fontFamily: fonts.mono,
                      fontSize: 22,
                      fontWeight: 600,
                      letterSpacing: 3,
                      color: colors.warmDark
                    }}
                  >
                    {row.index}
                  </span>
                  <span style={{ width: 64, height: 1, backgroundColor: 'rgba(13,11,8,0.45)', display: 'block' }} />
                </div>

                <div
                  style={{
                    position: 'absolute',
                    top: 78,
                    left: 0,
                    width: 620,
                    fontFamily: fonts.display,
                    fontSize: row.size,
                    fontWeight: 600,
                    lineHeight: 0.98,
                    letterSpacing: -0.035,
                    textTransform: 'uppercase',
                    color: colors.warmDark
                  }}
                >
                  {row.title}
                </div>

                <div
                  style={{
                    position: 'absolute',
                    top: 56,
                    right: 0,
                    width: 300,
                    borderRadius: 14,
                    overflow: 'hidden',
                    border: '2px solid rgba(13,11,8,0.55)',
                    transform: `rotate(${index % 2 === 0 ? 2 : -2}deg) scale(${thumbScale})`,
                    boxShadow: '0 24px 50px rgba(13,11,8,0.22)'
                  }}
                >
                  <CropImage src="app/web_registro_proveedor2.jpg" crop={row.crop} width={300} />
                </div>
              </div>
            );
          })}

          <div
            style={{
              position: 'absolute',
              top: 1604,
              left: MARGIN,
              right: MARGIN,
              fontFamily: fonts.display,
              fontSize: 46,
              fontWeight: 600,
              letterSpacing: -0.02,
              color: colors.warmDark,
              opacity: range({ frame, input: [78, 108], output: [0, 1], easing: EASE_OUT })
            }}
          >
            Haz visible lo que sabes hacer.
          </div>

          <div
            style={{
              position: 'absolute',
              bottom: 92,
              left: MARGIN,
              right: MARGIN,
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'baseline',
              borderTop: '2px solid rgba(13,11,8,0.3)',
              paddingTop: 22,
              opacity: range({ frame, input: [98, 128], output: [0, 1] })
            }}
          >
            <span
              style={{
                fontFamily: fonts.body,
                fontSize: 24,
                fontWeight: weights.medium,
                color: colors.warmDark
              }}
            >
              Todo desde el registro de proveedores.
            </span>
            <span
              style={{
                fontFamily: fonts.body,
                fontSize: 19,
                letterSpacing: 4,
                textTransform: 'uppercase',
                color: 'rgba(13,11,8,0.62)'
              }}
            >
              Servi · Junín
            </span>
          </div>

          <Grain opacity={0.04} />
          <ColorFlash color={colors.cream} at={0} duration={14} opacity={0.3} />
        </AbsoluteFill>
      </SectionReveal>
    </AbsoluteFill>
  );
};

const VitrinaC: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cta = springProgress({ frame, fps, delayInFrames: Math.round(1.6 * fps), preset: 'snappy', from: 0, to: 1 });
  const card = springProgress({ frame, fps, delayInFrames: 14, preset: 'soft', from: 0, to: 1 });
  const rule = range({ frame, input: [0, 26], output: [0, 1], easing: EASE_OUT });

  return (
    <AbsoluteFill>
      <SectionReveal edgeColor={colors.orange} direction="down">
        <AbsoluteFill style={{ background: 'linear-gradient(170deg, #FAF7F2 0%, #F4EDE3 100%)' }}>
          <Glow color={colors.amber} size={760} x={82} y={22} opacity={0.3} blur={110} />
          <GridBackdrop color={colors.warmDark} opacity={0.08} gap={58} />

          {/* Marco editorial fino, coherente con la vitrina. */}
          <div
            style={{
              position: 'absolute',
              inset: 40,
              border: '1px solid rgba(13,11,8,0.14)',
              borderRadius: 6,
              opacity: rule
            }}
          />

          <div style={{ position: 'absolute', top: 96, left: MARGIN + 8 }}>
            <Logo width={120} delayInSeconds={0.3} />
          </div>
          <div
            style={{
              position: 'absolute',
              top: 120,
              right: MARGIN + 8,
              fontFamily: fonts.body,
              fontSize: 20,
              letterSpacing: 5,
              textTransform: 'uppercase',
              color: 'rgba(13,11,8,0.5)',
              opacity: range({ frame, input: [Math.round(0.6 * fps), Math.round(0.9 * fps)], output: [0, 1] })
            }}
          >
            Servi · Junín
          </div>

          {/* La pieza de vitrina acompaña al cierre sin tapar el mensaje. */}
          <div
            style={{
              position: 'absolute',
              top: 850,
              left: 500,
              width: 520,
              borderRadius: 22,
              overflow: 'hidden',
              backgroundColor: colors.paper,
              boxShadow: '0 46px 100px rgba(13,11,8,0.22)',
              opacity: range({ frame, input: [18, 40], output: [0, 1] }),
              transform: `translateY(${(1 - card) * 220}px) rotate(${5 - card * 1.5}deg) scale(${0.94 + card * 0.06})`
            }}
          >
            <CropImage src="app/web_registro_proveedor2.jpg" crop={CROPS.cardFotos} width={520} />
            <div
              style={{
                height: 58,
                padding: '0 20px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                backgroundColor: colors.cream,
                borderTop: '1px solid rgba(13,11,8,0.1)'
              }}
            >
              <span
                style={{
                  fontFamily: fonts.body,
                  fontSize: 17,
                  fontWeight: weights.semibold,
                  letterSpacing: 2.4,
                  textTransform: 'uppercase',
                  color: colors.warmDark
                }}
              >
                {p1Copy.vitrina.cards[2]}
              </span>
              <span style={{ fontFamily: fonts.mono, fontSize: 16, color: colors.orange }}>03</span>
            </div>
          </div>

          <div style={{ position: 'absolute', top: 340, left: MARGIN, width: 720 }}>
            <Plate label="Crea tu perfil" delayInSeconds={0.5} color={colors.orange} lineColor={colors.orange} fontSize={24} />
            <div style={{ marginTop: 34 }}>
              <KineticText
                lines={[
                  { text: 'Crea tu perfil', accent: false },
                  { text: 'en Servi.', accent: true }
                ]}
                delayInSeconds={0.34}
                staggerInSeconds={0.14}
                fontSize={116}
                lineHeight={1.02}
                color={colors.warmDark}
                accentColor={colors.orange}
                weight={600}
                letterSpacing={-0.03}
                preset="soft"
              />
            </div>
            <div
              style={{
                marginTop: 30,
                maxWidth: 620,
                fontFamily: fonts.body,
                fontSize: 30,
                lineHeight: 1.35,
                color: 'rgba(13,11,8,0.6)',
                opacity: range({ frame, input: [Math.round(1.1 * fps), Math.round(1.45 * fps)], output: [0, 1] })
              }}
            >
              Muestra tus servicios dentro de una plataforma local.
            </div>
          </div>

          <div
            style={{
              position: 'absolute',
              top: 1108,
              left: MARGIN,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'flex-start',
              gap: 26,
              opacity: Math.min(1, cta * 1.4),
              transform: `translateY(${(1 - cta) * 24}px)`
            }}
          >
            <div
              style={{
                padding: '30px 68px',
                borderRadius: 999,
                backgroundColor: colors.orange,
                color: colors.warmDark,
                fontFamily: fonts.display,
                fontSize: 42,
                fontWeight: 600,
                letterSpacing: -0.01,
                boxShadow: '0 24px 60px rgba(251,97,3,0.26)'
              }}
            >
              {p1Copy.ctaButton}
            </div>
            <span
              style={{
                fontFamily: fonts.body,
                fontSize: 21,
                letterSpacing: 5,
                textTransform: 'uppercase',
                color: 'rgba(13,11,8,0.48)'
              }}
            >
              Disponible en Google Play
            </span>
          </div>

          <div
            style={{
              position: 'absolute',
              top: 1690,
              left: MARGIN,
              right: MARGIN,
              display: 'flex',
              justifyContent: 'space-between',
              fontFamily: fonts.body,
              fontSize: 19,
              letterSpacing: 4,
              textTransform: 'uppercase',
              color: 'rgba(13,11,8,0.42)',
              borderTop: '1px solid rgba(13,11,8,0.2)',
              paddingTop: 20,
              opacity: range({ frame, input: [Math.round(1.9 * fps), Math.round(2.2 * fps)], output: [0, 1] })
            }}
          >
            <span>Únete gratis</span>
            <span>03 / 03</span>
          </div>

          <Grain opacity={0.03} />
        </AbsoluteFill>
      </SectionReveal>
    </AbsoluteFill>
  );
};

export const P1_VITRINA_DURATION = 630;

export const ConceptoVitrina: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: colors.cream }}>
      <Sequence durationInFrames={294}>
        <VitrinaA />
      </Sequence>
      <Sequence from={270} durationInFrames={236}>
        <VitrinaB />
      </Sequence>
      <Sequence from={480} durationInFrames={150}>
        <VitrinaC />
      </Sequence>
    </AbsoluteFill>
  );
};
