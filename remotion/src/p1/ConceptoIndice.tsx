import React from 'react';
import { AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig } from 'remotion';
import { colors, fonts, weights } from '../brand/tokens';
import { EASE_IN_OUT, EASE_OUT, range, springProgress } from '../lib/motion';
import { Logo } from '../brand/Logo';
import { KineticText } from '../components/KineticText';
import { DeviceFrame } from '../components/DeviceFrame';
import { CropImage } from '../components/CropImage';
import { Grain } from '../components/Texture';
import { SectionReveal, Plate, ColorFlash } from './shared';
import { CROPS, p1Copy } from './copy';

/**
 * Concepto A — "Índice".
 *
 * Pieza editorial: tipografía grande, retícula y recortes del formulario real.
 * Contrasta una primera parte en crema (trabajo y oficios) con una segunda en
 * oscuro donde aparece la plataforma. Nada de diapositivas ni de personas
 * genéricas: el protagonista es el mensaje y la interfaz real.
 */

const MARGIN = 72;

const Header: React.FC<{ meta: string; color: string; ruleColor: string }> = ({ meta, color, ruleColor }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const rule = range({ frame, input: [0, 26], output: [0, 1], easing: EASE_OUT });

  return (
    <>
      <div style={{ position: 'absolute', top: 84, left: MARGIN, display: 'flex', alignItems: 'center' }}>
        <Logo width={64} delayInSeconds={0.15} />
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
          opacity: range({ frame, input: [Math.round(0.3 * fps), Math.round(0.55 * fps)], output: [0, 1] })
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
          opacity: 0.55
        }}
      />
    </>
  );
};

const IndiceA: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Deriva lenta: la página sigue leyendo mientras la lista se completa.
  const drift = -Math.min(frame, 240) * 0.085;

  return (
    <AbsoluteFill style={{ backgroundColor: colors.cream }}>
      <Header meta={p1Copy.indice.topRight} color={colors.warmDark} ruleColor={colors.warmDark} />

      <div
        style={{
          position: 'absolute',
          top: 300,
          left: MARGIN,
          right: MARGIN,
          transform: `translateY(${drift}px)`
        }}
      >
        <KineticText
          lines={p1Copy.indice.headline.map((text, index) => ({ text, accent: index === 2 }))}
          delayInSeconds={0.22}
          staggerInSeconds={0.1}
          fontSize={140}
          lineHeight={1.0}
          color={colors.warmDark}
          accentColor={colors.orange}
          weight={600}
          letterSpacing={-0.03}
        />

        <div
          style={{
            marginTop: 26,
            fontFamily: fonts.body,
            fontSize: 34,
            fontWeight: weights.regular,
            color: 'rgba(13,11,8,0.62)',
            opacity: range({ frame, input: [Math.round(1.05 * fps), Math.round(1.4 * fps)], output: [0, 1] }),
            transform: `translateY(${range({
              frame,
              input: [Math.round(1.05 * fps), Math.round(1.45 * fps)],
              output: [16, 0],
              easing: EASE_OUT
            })}px)`
          }}
        >
          {p1Copy.indice.caption}
        </div>
      </div>

      <div
        style={{
          position: 'absolute',
          top: 850,
          left: MARGIN,
          right: MARGIN,
          transform: `translateY(${drift}px)`
        }}
      >
        {p1Copy.indice.categories.map((label, index) => {
          const start = 46 + index * 11;
          const p = springProgress({ frame, fps, delayInFrames: start, preset: 'soft', from: 0, to: 1 });
          const reveal = range({ frame, input: [start, start + 18], output: [0, 1], easing: EASE_OUT });

          return (
            <div
              key={label}
              style={{
                display: 'flex',
                alignItems: 'baseline',
                gap: 26,
                height: 124,
                clipPath: `inset(0 ${(1 - reveal) * 100}% 0 0)`,
                transform: `translateY(${(1 - p) * 26}px)`
              }}
            >
              <span
                style={{
                  fontFamily: fonts.display,
                  fontSize: 50,
                  fontWeight: 500,
                  color: colors.warmDark,
                  letterSpacing: -0.01,
                  whiteSpace: 'nowrap'
                }}
              >
                {label}
              </span>
              <span
                style={{
                  flex: 1,
                  height: 2,
                  backgroundImage: `repeating-linear-gradient(90deg, rgba(13,11,8,0.28) 0 2px, transparent 2px 10px)`,
                  transform: 'translateY(-8px)'
                }}
              />
              <span
                style={{
                  width: 12,
                  height: 12,
                  borderRadius: '50%',
                  backgroundColor: colors.orange,
                  transform: `translateY(-4px) scale(${reveal})`
                }}
              />
            </div>
          );
        })}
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
          fontSize: 22,
          letterSpacing: 5,
          textTransform: 'uppercase',
          color: 'rgba(13,11,8,0.45)',
          opacity: range({ frame, input: [20, 50], output: [0, 1] })
        }}
      >
        <span>Servicios locales</span>
        <span>{p1Copy.brandLine}</span>
      </div>

      <Grain opacity={0.035} />
    </AbsoluteFill>
  );
};

const IndiceB: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enter = springProgress({ frame, fps, delayInFrames: 56, preset: 'calm', from: 0, to: 1 });
  const deviceY = (1 - enter) * 220;
  const deviceRotate = (1 - enter) * -7;
  const deviceOpacity = range({ frame, input: [56, 80], output: [0, 1] });

  const headlineLift = range({ frame, input: [56, 86], output: [0, -64], easing: EASE_IN_OUT });
  const headlineScale = range({ frame, input: [56, 86], output: [1, 0.9], easing: EASE_IN_OUT });
  const plateOpacity = range({ frame, input: [60, 82], output: [1, 0] });

  const pan = range({ frame, input: [86, 176], output: [0, 300], easing: EASE_IN_OUT });
  const sheen = range({ frame, input: [94, 128], output: [-130, 130], easing: EASE_IN_OUT });

  return (
    <AbsoluteFill>
      <SectionReveal edgeColor={colors.orange} direction="down">
        <AbsoluteFill style={{ backgroundColor: colors.warmDark }}>
          <div
            style={{
              position: 'absolute',
              top: '18%',
              left: '-10%',
              width: 900,
              height: 900,
              borderRadius: '50%',
              background: `radial-gradient(circle, ${colors.amber} 0%, transparent 66%)`,
              opacity: 0.22,
              filter: 'blur(90px)'
            }}
          />

          <div style={{ position: 'absolute', top: 206, left: MARGIN, opacity: plateOpacity }}>
            <Plate label="En Servi" delayInSeconds={0.1} color={colors.amber} lineColor={colors.orange} />
          </div>

          <div
            style={{
              position: 'absolute',
              top: 288,
              left: MARGIN,
              right: MARGIN,
              transform: `translateY(${headlineLift}px) scale(${headlineScale})`,
              transformOrigin: 'left top'
            }}
          >
            <KineticText
              lines={p1Copy.indice.darkHeadline.map((text, index) => ({
                text,
                accent: index === 3
              }))}
              delayInSeconds={0.16}
              staggerInSeconds={0.1}
              fontSize={112}
              lineHeight={1.04}
              color={colors.cream}
              accentColor={colors.orange}
              weight={600}
              letterSpacing={-0.02}
            />
          </div>

          <div
            style={{
              position: 'absolute',
              top: 810,
              left: 0,
              right: 0,
              display: 'flex',
              justifyContent: 'center',
              perspective: 1600,
              opacity: deviceOpacity,
              transform: `translateY(${deviceY}px)`
            }}
          >
            <div style={{ transform: `rotateX(${(1 - enter) * 8}deg) rotateY(${deviceRotate}deg)`, transformStyle: 'preserve-3d' }}>
              <DeviceFrame
                src="app/web_registro_proveedor2.jpg"
                crop={{ x: 0, y: pan, width: 1080, height: 0 }}
                width={470}
                height={752}
                radius={44}
                glow="rgba(251,97,3,0.3)"
              >
                <div
                  style={{
                    position: 'absolute',
                    top: 0,
                    bottom: 0,
                    width: '55%',
                    left: `${sheen}%`,
                    background: 'linear-gradient(100deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.24) 50%, rgba(255,255,255,0) 100%)',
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
              top: 1600,
              left: MARGIN,
              right: MARGIN,
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'flex-start',
              opacity: range({ frame, input: [102, 126], output: [0, 1], easing: EASE_OUT })
            }}
          >
            <KineticText
              lines={p1Copy.indice.deviceCaption.map((text) => ({ text }))}
              delayInSeconds={3.3}
              staggerInSeconds={0.08}
              fontSize={40}
              lineHeight={1.18}
              color={colors.cream}
              accentColor={colors.orange}
              weight={400}
              letterSpacing={0}
              fontFamily={fonts.body}
            />
            <span
              style={{
                fontFamily: fonts.body,
                fontSize: 20,
                letterSpacing: 5,
                textTransform: 'uppercase',
                color: colors.amber,
                paddingTop: 10
              }}
            >
              Perfil profesional
            </span>
          </div>

          <Grain opacity={0.05} />
          <ColorFlash color={colors.orange} at={0} duration={14} opacity={0.18} />
        </AbsoluteFill>
      </SectionReveal>
    </AbsoluteFill>
  );
};

const IndiceC: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const pageTop = 400;
  const pageWidth = 620;
  const pageHeight = (pageWidth * 2115) / 1080;
  const pageLeft = 64;

  const pageExit = range({ frame, input: [78, 96], output: [0, -240], easing: EASE_IN_OUT });
  const pageOpacity = range({ frame, input: [78, 96], output: [1, 0] });

  const annotations = [
    { label: p1Copy.indice.crops[0], sourceY: 365 },
    { label: p1Copy.indice.crops[1], sourceY: 700 },
    { label: p1Copy.indice.crops[2], sourceY: 1650 }
  ];

  const annotationY = (sourceY: number) => pageTop + (sourceY / 2115) * pageHeight;

  return (
    <AbsoluteFill>
      <SectionReveal edgeColor={colors.orange} direction="down">
        <AbsoluteFill style={{ backgroundColor: colors.cream }}>
          <div
            style={{
              position: 'absolute',
              top: 0,
              left: 0,
              right: 0,
              opacity: pageOpacity,
              transform: `translateY(${pageExit}px)`
            }}
          >
            <div
              style={{
                position: 'absolute',
                top: 250,
                left: MARGIN,
                right: MARGIN,
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'baseline',
                borderBottom: `2px solid ${colors.warmDark}`,
                paddingBottom: 16
              }}
            >
              <span
                style={{
                  fontFamily: fonts.display,
                  fontSize: 42,
                  fontWeight: 600,
                  letterSpacing: -0.6,
                  color: colors.warmDark
                }}
              >
                Tu perfil, paso a paso
              </span>
              <span style={{ fontFamily: fonts.body, fontSize: 20, letterSpacing: 4, color: 'rgba(13,11,8,0.5)' }}>
                3 PASOS
              </span>
            </div>

            <div
              style={{
                position: 'absolute',
                top: pageTop,
                left: pageLeft,
                width: pageWidth,
                borderRadius: 20,
                overflow: 'hidden',
                border: '1px solid rgba(13,11,8,0.12)',
                boxShadow: '0 40px 90px rgba(13,11,8,0.14)',
                backgroundColor: colors.paper
              }}
            >
              <CropImage src="app/web_registro_proveedor2.jpg" crop={CROPS.registroFull} width={pageWidth} />
            </div>

            <div
              style={{
                position: 'absolute',
                top: pageTop + 8,
                height: pageHeight - 16,
                left: pageLeft + pageWidth + 58,
                width: 1,
                backgroundColor: 'rgba(13,11,8,0.14)'
              }}
            />

            {annotations.map((item, index) => {
              const start = 8 + index * 10;
              const reveal = range({ frame, input: [start, start + 16], output: [0, 1], easing: EASE_OUT });
              const lineWidth = range({ frame, input: [start, start + 20], output: [0, 54], easing: EASE_OUT });
              const shift = range({ frame, input: [start, start + 18], output: [14, 0], easing: EASE_OUT });

              return (
                <div
                  key={item.label}
                  style={{
                    position: 'absolute',
                    top: annotationY(item.sourceY) - 16,
                    left: pageLeft + pageWidth + 18,
                    display: 'flex',
                    alignItems: 'center',
                    gap: 14,
                    width: 1080 - MARGIN - (pageLeft + pageWidth + 18),
                    opacity: reveal,
                    transform: `translateX(${shift}px)`
                  }}
                >
                  <span style={{ width: lineWidth, height: 1, backgroundColor: colors.orange, display: 'block' }} />
                  <span
                    style={{
                      width: 9,
                      height: 9,
                      borderRadius: '50%',
                      backgroundColor: colors.orange,
                      flexShrink: 0
                    }}
                  />
                  <span
                    style={{
                      fontFamily: fonts.body,
                      fontSize: 23,
                      fontWeight: weights.semibold,
                      letterSpacing: 2.2,
                      textTransform: 'uppercase',
                      color: colors.warmDark,
                      lineHeight: 1.25
                    }}
                  >
                    {item.label}
                  </span>
                </div>
              );
            })}

            <div
              style={{
                position: 'absolute',
                top: pageTop + pageHeight + 44,
                left: MARGIN,
                right: MARGIN,
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'baseline',
                borderTop: '1px solid rgba(13,11,8,0.16)',
                paddingTop: 18,
                opacity: range({ frame, input: [24, 44], output: [0, 1] })
              }}
            >              <span style={{ fontFamily: fonts.body, fontSize: 22, color: 'rgba(13,11,8,0.6)' }}>
                Todo desde el registro de proveedores.
              </span>
              <span
                style={{
                  fontFamily: fonts.body,
                  fontSize: 19,
                  letterSpacing: 4,
                  textTransform: 'uppercase',
                  color: colors.orange
                }}
              >
                Servi · Junín
              </span>
            </div>
          </div>

          <div
            style={{
              position: 'absolute',
              inset: 0,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              gap: 46,
              opacity: range({ frame, input: [98, 116], output: [0, 1], easing: EASE_OUT })
            }}
          >
            <div
              style={{
                position: 'absolute',
                top: '30%',
                left: '50%',
                width: 760,
                height: 760,
                marginLeft: -380,
                marginTop: -380,
                borderRadius: '50%',
                background: `radial-gradient(circle, ${colors.amber} 0%, transparent 66%)`,
                opacity: 0.24,
                filter: 'blur(80px)'
              }}
            />
            <Logo width={150} delayInSeconds={0} />
            <KineticText
              lines={p1Copy.indice.endHeadline.map((text, index) => ({ text, accent: index === 1 }))}
              delayInSeconds={3.5}
              staggerInSeconds={0.1}
              fontSize={94}
              lineHeight={1.06}
              color={colors.warmDark}
              accentColor={colors.orange}
              weight={600}
              align="center"
              letterSpacing={-0.025}
            />
            <div
              style={{
                marginTop: 8,
                padding: '30px 66px',
                borderRadius: 999,
                backgroundColor: colors.orange,
                color: colors.warmDark,
                fontFamily: fonts.display,
                fontSize: 42,
                fontWeight: 600,
                letterSpacing: -0.01,
                opacity: range({ frame, input: [Math.round(5.1 * fps), Math.round(5.35 * fps)], output: [0, 1] }),
                transform: `scale(${range({
                  frame,
                  input: [Math.round(5.1 * fps), Math.round(5.4 * fps)],
                  output: [0.9, 1],
                  easing: EASE_OUT
                })})`
              }}
            >
              {p1Copy.ctaButton}
            </div>
            <span
              style={{
                fontFamily: fonts.body,
                fontSize: 22,
                letterSpacing: 7,
                textTransform: 'uppercase',
                color: 'rgba(13,11,8,0.45)',
                opacity: range({ frame, input: [Math.round(5.7 * fps), Math.round(5.95 * fps)], output: [0, 1] })
              }}
            >
              {p1Copy.brandLine}
            </span>
          </div>

          <Grain opacity={0.03} />
        </AbsoluteFill>
      </SectionReveal>
    </AbsoluteFill>
  );
};

export const P1_INDICE_DURATION = 624;

export const ConceptoIndice: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: colors.cream }}>
      <Sequence durationInFrames={240}>
        <IndiceA />
      </Sequence>
      <Sequence from={216} durationInFrames={224}>
        <IndiceB />
      </Sequence>
      <Sequence from={414} durationInFrames={210}>
        <IndiceC />
      </Sequence>
    </AbsoluteFill>
  );
};
