import React from 'react';
import { AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { Logo } from '../brand/Logo';
import { colors, fonts, weights } from '../brand/tokens';
import { DeviceFrame } from '../components/DeviceFrame';
import { Glow, GridBackdrop } from '../components/GridBackdrop';
import { EASE_IN_OUT, EASE_OUT, range, springProgress } from '../lib/motion';
import { Character, CHARACTERS, type CharacterKey } from './Character';
import { P1DAudio, type SfxCue } from './audio';
import { CAPS, ZONAS, talentoCopy as C } from './copyTalento';
import { CurtainReveal } from './shared';

/**
 * P1-D — "Tu talento merece ser visto".
 *
 * Cuarto prototipo de la campaña. Combina:
 * - la retícula editorial y la numeración de "Índice" (A);
 * - la ruta naranja y la profundidad de "Ruta" (B);
 * - las fichas inclinadas y el color pleno de "Vitrina" (C);
 * y suma lo que faltaba: personajes, capturas nuevas de la app y sonido.
 *
 * Todos los textos salen de `talentoCopy.ts`. Las capturas son reales y están
 * saneadas; el panel y las estadísticas llevan la marca de datos de
 * demostración mientras se ven en pantalla.
 */

const ACT = {
  question: 0,
  craft: 112,
  register: 226,
  profile: 380,
  panel: 520,
  end: 690
} as const;

export const P1_TALENTO_DURATION = 840; // 28 s

/** Efectos colocados sobre los cortes, los remates y la identidad sonora. */
const SFX: SfxCue[] = [
  { at: 0.06, file: 'audio/sfx/impact.wav', volume: 0.45 },
  { at: 3.72, file: 'audio/sfx/whoosh.wav', volume: 0.32 },
  { at: 4.07, file: 'audio/sfx/pop.wav', volume: 0.3 },
  { at: 4.24, file: 'audio/sfx/pop.wav', volume: 0.26 },
  { at: 4.4, file: 'audio/sfx/pop.wav', volume: 0.24 },
  { at: 4.57, file: 'audio/sfx/pop.wav', volume: 0.22 },
  { at: 4.73, file: 'audio/sfx/pop.wav', volume: 0.2 },
  { at: 4.9, file: 'audio/sfx/pop.wav', volume: 0.18 },
  { at: 7.52, file: 'audio/sfx/whoosh.wav', volume: 0.32 },
  { at: 9.25, file: 'audio/sfx/ui-tap.wav', volume: 0.34 },
  { at: 10.45, file: 'audio/sfx/ui-tap.wav', volume: 0.34 },
  { at: 11.72, file: 'audio/sfx/ui-tap.wav', volume: 0.34 },
  { at: 12.65, file: 'audio/sfx/whoosh.wav', volume: 0.32 },
  { at: 14.0, file: 'audio/sfx/pop.wav', volume: 0.3 },
  { at: 17.32, file: 'audio/sfx/whoosh.wav', volume: 0.32 },
  { at: 18.4, file: 'audio/sfx/swipe.wav', volume: 0.26 },
  { at: 22.95, file: 'audio/sfx/whoosh.wav', volume: 0.36 },
  { at: 24.75, file: 'audio/sfx/chime.wav', volume: 0.42 },
  { at: 25.0, file: 'audio/sfx/impact.wav', volume: 0.18 }
];

/* ------------------------------------------------------------------ */
/* Piezas reutilizadas                                                 */
/* ------------------------------------------------------------------ */

/** Línea de texto que sube desde detrás de una máscara. */
const RevealLine: React.FC<{
  delay: number;
  children: React.ReactNode;
  style?: React.CSSProperties;
}> = ({ delay, children, style }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = springProgress({ frame, fps, delayInFrames: delay, preset: 'soft' });
  return (
    <span style={{ display: 'block', overflow: 'hidden', paddingBottom: 4 }}>
      <span
        style={{
          display: 'block',
          transform: `translateY(${(1 - p) * 108}%)`,
          opacity: Math.min(1, p * 2.4),
          ...style
        }}
      >
        {children}
      </span>
    </span>
  );
};

const TopBar: React.FC<{ label: string; dark?: boolean; delay?: number }> = ({ label, dark = false, delay = 0 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const inFrame = Math.round(delay * fps);
  const opacity = range({ frame, input: [inFrame, inFrame + 10], output: [0, 1], easing: EASE_OUT });
  const rule = range({ frame, input: [inFrame, inFrame + 18], output: [0, 1], easing: EASE_OUT });
  const ink = dark ? colors.warmDark : colors.cream;

  return (
    <div style={{ position: 'absolute', top: 96, left: 64, right: 64, opacity }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <Logo width={132} delayInSeconds={delay} />
        <span
          style={{
            fontFamily: fonts.mono,
            fontSize: 20,
            letterSpacing: 3.2,
            textTransform: 'uppercase',
            color: ink,
            opacity: 0.66
          }}
        >
          {label}
        </span>
      </div>
      <div
        style={{
          marginTop: 18,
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

/** Composición de teclado: interpola entre varios valores con clamp. */
function keyframes(frame: number, frames: number[], values: number[], easing = EASE_IN_OUT): number {
  for (let i = 0; i < frames.length - 1; i += 1) {
    if (frame <= frames[i + 1]) {
      return range({ frame, input: [frames[i], frames[i + 1]], output: [values[i], values[i + 1]], easing });
    }
  }
  return values[values.length - 1];
}

/* ------------------------------------------------------------------ */
/* 01 · Pregunta                                                       */
/* ------------------------------------------------------------------ */

const SceneQuestion: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const charIn = springProgress({ frame, fps, delayInFrames: 8, preset: 'calm' });
  const charOpacity = range({ frame, input: [8, 32], output: [0, 1] });
  const drift = range({ frame, input: [24, 112], output: [0, -18] });

  const lineStyle: React.CSSProperties = {
    fontFamily: fonts.display,
    fontSize: 104,
    lineHeight: 1.02,
    fontWeight: weights.semibold,
    letterSpacing: -2.6,
    color: colors.cream
  };

  return (
    <AbsoluteFill style={{ background: `linear-gradient(165deg, #100D09 0%, #191309 58%, #241A0E 100%)` }}>
      <Glow color={colors.orange} size={1050} blur={160} opacity={0.34} x={86} y={22} />
      <Glow color={colors.amber} size={720} blur={140} opacity={0.2} x={8} y={92} />
      <GridBackdrop color="#F6E9D6" opacity={0.09} gap={62} />

      <TopBar label={C.location} />

      {/* Personaje de portada, cortado por el borde derecho */}
      <div
        style={{
          position: 'absolute',
          right: -110,
          bottom: -96,
          width: 700,
          opacity: charOpacity,
          transform: `translateY(${(1 - charIn) * 70 + drift}px)`
        }}
      >
        <Character spec={CHARACTERS.gasfiteria} size={700} seed={2} pose="idle" />
      </div>

      <div style={{ position: 'absolute', top: 300, left: 64, width: 880 }}>
        <div style={{ ...lineStyle, marginBottom: 10 }}>
          <RevealLine delay={3}>{C.question.lines[0]}</RevealLine>
        </div>
        <div style={lineStyle}>
          <RevealLine delay={9}>
            <span style={{ color: colors.orange }}>oficio</span>, una
          </RevealLine>
        </div>
        <div style={lineStyle}>
          <RevealLine delay={16}>
            <span style={{ color: colors.amber }}>profesión</span> o
          </RevealLine>
        </div>
        <div style={lineStyle}>
          <RevealLine delay={23}>
            un <span style={{ color: colors.orange }}>negocio</span>?
          </RevealLine>
        </div>
      </div>

      {/* Ruta que inicia el recorrido de la pieza */}
      <div
        style={{
          position: 'absolute',
          left: 64,
          top: 852,
          width: 430,
          opacity: range({ frame, input: [50, 70], output: [0, 1] })
        }}
      >
        <div
          style={{
            height: 1,
            backgroundColor: colors.cream,
            opacity: 0.22,
            transform: `scaleX(${range({ frame, input: [50, 74], output: [0, 1], easing: EASE_OUT })})`,
            transformOrigin: 'left center'
          }}
        />
        <div style={{ marginTop: 26, display: 'flex', alignItems: 'center', gap: 14 }}>
          <span style={{ width: 9, height: 9, borderRadius: 5, backgroundColor: colors.orange }} />
          <span style={{ fontFamily: fonts.body, fontSize: 27, letterSpacing: 0.8, color: colors.cream, opacity: 0.86 }}>
            {C.question.caption}
          </span>
        </div>
        <div
          style={{
            marginTop: 22,
            fontFamily: fonts.mono,
            fontSize: 18,
            letterSpacing: 3.2,
            color: colors.cream,
            opacity: 0.4
          }}
        >
          01 / 04
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** Segmento de ruta naranja: hilo conductor entre secciones. */
const RouteSeam: React.FC<{ start: number; delay: number; height: number; dark?: boolean }> = ({
  start,
  delay,
  height,
  dark = false
}) => {
  const frame = useCurrentFrame();
  const p = range({ frame, input: [delay, delay + 26], output: [0, 1], easing: EASE_OUT });
  const x = 40;
  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: start - height,
        width: 3,
        height,
        borderRadius: 2,
        background: `linear-gradient(180deg, ${dark ? 'rgba(251,97,3,0)' : 'rgba(13,11,8,0)'} 0%, ${colors.orange} 30%, ${colors.orange} 100%)`,
        transform: `scaleY(${p})`,
        transformOrigin: 'bottom center',
        opacity: 0.9
      }}
    />
  );
};

/* ------------------------------------------------------------------ */
/* 02 · Oficios                                                        */
/* ------------------------------------------------------------------ */

const CraftCard: React.FC<{ item: CharacterKey; index: number }> = ({ item, index }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const delay = 10 + index * 5;
  const p = springProgress({ frame, fps, delayInFrames: delay, preset: 'soft' });
  const rotate = (index % 2 === 0 ? -1 : 1) * 3.2 * (1 - p);
  const float = Math.sin((frame / fps) * 0.8 + index) * 3;

  return (
    <div
      style={{
        width: 286,
        height: 512,
        borderRadius: 30,
        background: 'linear-gradient(180deg, #FFFDF8 0%, #F4EBDD 100%)',
        border: `1px solid rgba(13,11,8,0.07)`,
        boxShadow: '0 28px 60px rgba(13,11,8,0.13)',
        overflow: 'hidden',
        position: 'relative',
        transform: `translateY(${(1 - p) * 96 + float}px) rotate(${rotate}deg) scale(${0.94 + p * 0.06})`,
        opacity: Math.min(1, p * 2)
      }}
    >
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: `radial-gradient(circle at 50% 34%, rgba(254,165,33,0.26), rgba(250,247,242,0) 64%)`
        }}
      />
      <div style={{ position: 'absolute', left: 12, top: 2 }}>
        <Character spec={CHARACTERS[item]} size={252} seed={index + 1} pose={index === 1 ? 'wave' : 'idle'} />
      </div>
      <div
        style={{
          position: 'absolute',
          top: 16,
          right: 20,
          fontFamily: fonts.mono,
          fontSize: 17,
          letterSpacing: 2,
          color: colors.warmDark,
          opacity: 0.4
        }}
      >
        {String(index + 1).padStart(2, '0')}
      </div>
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          bottom: 0,
          height: 96,
          padding: '16px 22px',
          backgroundColor: '#FAF7F2',
          borderTop: `1px solid rgba(13,11,8,0.08)`
        }}
      >
        <div
          style={{
            height: 2,
            width: 30,
            backgroundColor: colors.orange,
            marginBottom: 9,
            borderRadius: 1
          }}
        />
        <div
          style={{
            fontFamily: fonts.body,
            fontSize: 18,
            lineHeight: 1.16,
            fontWeight: weights.semibold,
            letterSpacing: 0.5,
            textTransform: 'uppercase',
            color: colors.warmDark
          }}
        >
          {C.craft.trades[index]}
        </div>
      </div>
    </div>
  );
};

const SceneCraft: React.FC = () => {
  const frame = useCurrentFrame();
  const rise = range({ frame, input: [50, 108], output: [18, 0] });

  return (
    <AbsoluteFill style={{ background: 'linear-gradient(180deg, #FAF7F2 0%, #F2EADD 100%)' }}>
      <GridBackdrop color={colors.warmDark} opacity={0.055} gap={58} />
      <Glow color={colors.amber} size={760} blur={150} opacity={0.18} x={88} y={12} />
      <TopBar label={C.plate.craft} dark delay={0.05} />

      <div style={{ position: 'absolute', top: 244, left: 64 }}>
        <div
          style={{
            fontFamily: fonts.display,
            fontSize: 112,
            lineHeight: 1.0,
            fontWeight: weights.semibold,
            letterSpacing: -3,
            color: colors.warmDark
          }}
        >
          <RevealLine delay={4}>{C.craft.headline[0]}</RevealLine>
          <RevealLine delay={11}>
            <span style={{ color: colors.orange }}>{C.craft.headline[1]}</span>
          </RevealLine>
        </div>
        <div style={{ marginTop: 22, opacity: range({ frame, input: [24, 40], output: [0, 0.72] }) }}>
          <span style={{ fontFamily: fonts.body, fontSize: 30, color: colors.warmDark, letterSpacing: 0.4 }}>
            {C.craft.caption}
          </span>
        </div>
      </div>

      <div
        style={{
          position: 'absolute',
          top: 556,
          left: 64,
          width: 952,
          display: 'flex',
          flexWrap: 'wrap',
          gap: 26,
          transform: `translateY(${rise}px)`
        }}
      >
        {(Object.keys(CHARACTERS) as CharacterKey[]).map((item, index) => (
          <CraftCard key={item} item={item} index={index} />
        ))}
      </div>

      <RouteSeam start={1900} delay={30} height={210} />
      <div
        style={{
          position: 'absolute',
          left: 64,
          bottom: 150,
          fontFamily: fonts.mono,
          fontSize: 19,
          letterSpacing: 3,
          textTransform: 'uppercase',
          color: colors.warmDark,
          opacity: 0.42
        }}
      >
        Seis oficios · un mismo lugar
      </div>
      <div style={{ position: 'absolute', right: 64, bottom: 150, opacity: 0.4 }}>
        <span style={{ fontFamily: fonts.mono, fontSize: 19, letterSpacing: 2 }}>02 / 04</span>
      </div>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* 03 · Registro                                                       */
/* ------------------------------------------------------------------ */

const K = 400 / CAPS.registro.width;

const ZONE_LIST = [
  { key: 'especialidades' as const, label: C.register.callouts[0] },
  { key: 'descripcion' as const, label: C.register.callouts[1] },
  { key: 'fotos' as const, label: C.register.callouts[2] }
];

const SceneRegister: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const phoneIn = springProgress({ frame, fps, delayInFrames: 4, preset: 'calm' });
  const phoneOpacity = range({ frame, input: [4, 22], output: [0, 1] });

  // Cámara: se acerca y recorre el formulario hasta las fotos.
  const scale = keyframes(frame, [26, 44, 88, 104, 126, 144], [1, 1.16, 1.16, 1.22, 1.22, 1], EASE_IN_OUT);
  const shiftY = keyframes(frame, [26, 44, 88, 104, 126, 144], [0, 0, -70, -104, -150, 0], EASE_IN_OUT);

  const active = frame < 52 ? 0 : frame < 88 ? 1 : frame < 126 ? 2 : 0;
  const zone = ZONAS[ZONE_LIST[active].key];

  return (
    <AbsoluteFill style={{ background: 'linear-gradient(180deg, #FBF5EC 0%, #F6EBDC 100%)' }}>
      <div
        style={{
          position: 'absolute',
          left: 0,
          top: 0,
          bottom: 0,
          width: 46,
          background: `linear-gradient(180deg, ${colors.orange} 0%, ${colors.amber} 100%)`,
          opacity: 0.9
        }}
      />
      <GridBackdrop color={colors.warmDark} opacity={0.05} gap={60} />
      <Glow color={colors.orange} size={780} blur={150} opacity={0.16} x={78} y={78} />
      <TopBar label={C.plate.register} dark delay={0.05} />

      <div style={{ position: 'absolute', top: 248, left: 64, width: 900 }}>
        <div
          style={{
            fontFamily: fonts.display,
            fontSize: 72,
            lineHeight: 1.05,
            fontWeight: weights.semibold,
            letterSpacing: -1.8,
            color: colors.warmDark
          }}
        >
          {C.register.headline.map((line, index) => (
            <RevealLine key={line} delay={3 + index * 5}>
              {index === 2 ? <span style={{ color: colors.orange }}>{line}</span> : line}
            </RevealLine>
          ))}
        </div>
      </div>

      {/* Teléfono con el formulario real */}
      <div
        style={{
          position: 'absolute',
          left: 330,
          top: 700,
          opacity: phoneOpacity,
          transform: `translateY(${(1 - phoneIn) * 130 + shiftY}px) scale(${scale})`,
          transformOrigin: '50% 0%'
        }}
      >
        <DeviceFrame
          src={CAPS.registro.file}
          crop={{ x: 0, y: 0, width: CAPS.registro.width, height: CAPS.registro.height }}
          sourceWidth={CAPS.registro.width}
          width={396}
          height={806}
          bezel={12}
          radius={40}
          glow="rgba(251,97,3,0.22)"
        >
          {/* Foco de campaña sobre el bloque que se está nombrando */}
          <div
            style={{
              position: 'absolute',
              left: zone.x * K,
              top: zone.y * K,
              width: zone.width * K,
              height: zone.height * K,
              border: `3px solid ${colors.orange}`,
              borderRadius: 14,
              boxShadow: '0 0 0 9999px rgba(13,11,8,0.34)',
              opacity: range({ frame, input: [26, 38], output: [0, 1] })
            }}
          />
        </DeviceFrame>
      </div>

      {/* Lista de lo que se registra */}
      <div style={{ position: 'absolute', right: 30, top: 700, width: 214, display: 'flex', flexDirection: 'column', gap: 34 }}>
        {ZONE_LIST.map((item, index) => {
          const isActive = index === active;
          const enter = range({ frame, input: [34 + index * 8, 48 + index * 8], output: [0, 1], easing: EASE_OUT });
          return (
            <div key={item.key} style={{ opacity: enter * (isActive ? 1 : 0.55), transform: `translateX(${(1 - enter) * 24}px)` }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 8 }}>
                <span
                  style={{
                    width: isActive ? 11 : 7,
                    height: isActive ? 11 : 7,
                    borderRadius: 6,
                    backgroundColor: isActive ? colors.orange : colors.warmDark
                  }}
                />
                <span style={{ fontFamily: fonts.mono, fontSize: 16, letterSpacing: 2, color: colors.warmDark }}>
                  0{index + 1}
                </span>
              </div>
              <div
                style={{
                  fontFamily: fonts.body,
                  fontSize: 26,
                  lineHeight: 1.18,
                  fontWeight: weights.semibold,
                  color: isActive ? colors.warmDark : '#4A4038'
                }}
              >
                {item.label}
              </div>
            </div>
          );
        })}
      </div>

      <div
        style={{
          position: 'absolute',
          left: 64,
          bottom: 168,
          opacity: range({ frame, input: [116, 132], output: [0, 1] })
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
          <span style={{ width: 42, height: 3, backgroundColor: colors.orange, borderRadius: 2 }} />
          <span style={{ fontFamily: fonts.body, fontSize: 30, color: colors.warmDark, letterSpacing: 0.3 }}>
            {C.register.caption}
          </span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* 04 · Perfil                                                         */
/* ------------------------------------------------------------------ */

const SceneProfile: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cardIn = springProgress({ frame, fps, delayInFrames: 8, preset: 'soft' });
  const searchIn = springProgress({ frame, fps, delayInFrames: 2, preset: 'soft' });
  const ringPulse = 1 + Math.sin((frame / fps) * 3) * 0.006;

  return (
    <AbsoluteFill style={{ background: 'linear-gradient(165deg, #0F0C08 0%, #1A1309 60%, #231809 100%)' }}>
      <Glow color={colors.orange} size={980} blur={170} opacity={0.3} x={50} y={70} />
      <Glow color={colors.amber} size={620} blur={140} opacity={0.16} x={12} y={12} />
      <GridBackdrop color="#F6E9D6" opacity={0.08} gap={60} />
      <TopBar label={C.plate.profile} />

      <div style={{ position: 'absolute', top: 252, left: 64, width: 930 }}>
        <div
          style={{
            fontFamily: fonts.display,
            fontSize: 78,
            lineHeight: 1.05,
            fontWeight: weights.semibold,
            letterSpacing: -2,
            color: colors.cream
          }}
        >
          <RevealLine delay={3}>{C.profile.headline[0]}</RevealLine>
          <RevealLine delay={10}>
            <span style={{ color: colors.amber }}>{C.profile.headline[1]}</span>
          </RevealLine>
          <RevealLine delay={16}>{C.profile.headline[2]}</RevealLine>
        </div>
      </div>

      {/* Buscador real del cliente: tarjeta lateral, segundo plano */}
      <div
        style={{
          position: 'absolute',
          left: 24,
          top: 896,
          width: 480,
          borderRadius: 22,
          overflow: 'hidden',
          border: '1px solid rgba(250,247,242,0.18)',
          boxShadow: '0 40px 90px rgba(0,0,0,0.55)',
          transform: `translateY(${(1 - searchIn) * 70}px) rotate(-5deg) scale(0.98)`,
          opacity: Math.min(1, searchIn * 1.6)
        }}
      >
        <Img src={staticFile(CAPS.inicio.file)} style={{ display: 'block', width: 480 }} />
      </div>

      {/* Perfil real, con anillo de señalización */}
      <div
        style={{
          position: 'absolute',
          left: 424,
          top: 706,
          width: 420,
          transform: `translateY(${(1 - cardIn) * 120}px) scale(${(0.94 + cardIn * 0.06) * ringPulse})`,
          opacity: Math.min(1, cardIn * 1.5)
        }}
      >
        <div
          style={{
            borderRadius: 30,
            overflow: 'hidden',
            border: `4px solid ${colors.orange}`,
            boxShadow: `0 0 0 10px rgba(251,97,3,0.16), 0 50px 110px rgba(0,0,0,0.55)`
          }}
        >
          <Img src={staticFile(CAPS.perfil.file)} style={{ display: 'block', width: 420 }} />
        </div>
        <div
          style={{
            position: 'absolute',
            top: -22,
            left: 18,
            padding: '8px 18px',
            borderRadius: 999,
            backgroundColor: colors.orange,
            fontFamily: fonts.mono,
            fontSize: 17,
            letterSpacing: 2,
            textTransform: 'uppercase',
            color: colors.cream,
            opacity: range({ frame, input: [40, 52], output: [0, 1] })
          }}
        >
          {C.profile.ringLabel}
        </div>
      </div>

      <div style={{ position: 'absolute', left: 64, bottom: 148, opacity: range({ frame, input: [56, 72], output: [0, 1] }) }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
          <span style={{ width: 42, height: 3, backgroundColor: colors.amber, borderRadius: 2 }} />
          <span style={{ fontFamily: fonts.body, fontSize: 30, color: colors.cream, opacity: 0.86 }}>{C.profile.caption}</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* 05 · Panel                                                          */
/* ------------------------------------------------------------------ */

const DemoBadge: React.FC<{ label: string; delay?: number }> = ({ label, delay = 0 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const delayFrames = Math.round(delay * fps);
  const appear = range({ frame, input: [delayFrames, delayFrames + 12], output: [0, 1], easing: EASE_OUT });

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
          fontSize: 23,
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

const ScenePanel: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const leftIn = springProgress({ frame, fps, delayInFrames: 5, preset: 'soft' });
  const rightIn = springProgress({ frame, fps, delayInFrames: 12, preset: 'soft' });

  // Acercamiento al panel: la cámara crece sobre la columna de métricas.
  const zoom = keyframes(frame, [30, 58, 118, 150], [1, 1.14, 1.14, 1], EASE_IN_OUT);
  const panY = keyframes(frame, [30, 58, 118, 150], [0, -28, -68, 0], EASE_IN_OUT);

  return (
    <AbsoluteFill style={{ background: 'linear-gradient(180deg, #FAF7F2 0%, #F3EADB 100%)' }}>
      <GridBackdrop color={colors.warmDark} opacity={0.05} gap={58} />
      <Glow color={colors.orange} size={820} blur={150} opacity={0.15} x={70} y={30} />
      <TopBar label={C.plate.panel} dark delay={0.05} />

      <div style={{ position: 'absolute', top: 252, left: 64, width: 930 }}>
        <div
          style={{
            fontFamily: fonts.display,
            fontSize: 76,
            lineHeight: 1.06,
            fontWeight: weights.semibold,
            letterSpacing: -2,
            color: colors.warmDark
          }}
        >
          {C.panel.headline.map((line, index) => (
            <RevealLine key={line} delay={3 + index * 5}>
              {index === 2 ? <span style={{ color: colors.orange }}>{line}</span> : line}
            </RevealLine>
          ))}
        </div>
      </div>

      <div
        style={{
          position: 'absolute',
          left: 92,
          top: 566,
          transform: `translateY(${(1 - leftIn) * 150 + panY}px) scale(${zoom}) rotate(-2deg)`,
          transformOrigin: '50% 0%',
          opacity: Math.min(1, leftIn * 1.6)
        }}
      >
        <DeviceFrame
          src={CAPS.panel.file}
          crop={{ x: 22, y: 90, width: 831, height: 1708 }}
          sourceWidth={CAPS.panel.width}
          width={372}
          height={764}
          bezel={11}
          radius={36}
          glow="rgba(251,97,3,0.18)"
        />
      </div>

      <div
        style={{
          position: 'absolute',
          left: 556,
          top: 676,
          transform: `translateY(${(1 - rightIn) * 190}px) rotate(2.4deg)`,
          opacity: Math.min(1, rightIn * 1.6)
        }}
      >
        <DeviceFrame
          src={CAPS.estadisticas.file}
          crop={{ x: 22, y: 90, width: 831, height: 1708 }}
          sourceWidth={CAPS.estadisticas.width}
          width={372}
          height={764}
          bezel={11}
          radius={36}
          glow="rgba(254,165,33,0.16)"
        />
      </div>

      <div style={{ position: 'absolute', left: 0, right: 0, bottom: 236, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14 }}>
        <DemoBadge label={C.panel.demoBadge} delay={0.55} />
        <span
          style={{
            fontFamily: fonts.body,
            fontSize: 21,
            color: colors.warmDark,
            opacity: range({ frame, input: [18, 30], output: [0, 0.6] })
          }}
        >
          {C.panel.demoNote}
        </span>
      </div>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* 06 · Cierre                                                         */
/* ------------------------------------------------------------------ */

const SceneEnd: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cta = springProgress({ frame, fps, delayInFrames: 52, preset: 'snappy' });
  const rule = range({ frame, input: [68, 88], output: [0, 1], easing: EASE_OUT });
  const glow = 0.16 + Math.sin((frame / fps) * 1.1) * 0.03;

  return (
    <AbsoluteFill style={{ background: 'linear-gradient(180deg, #FBF6EE 0%, #F4E9D9 100%)' }}>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: `radial-gradient(circle at 50% 40%, rgba(251,97,3,${glow}) 0%, rgba(250,247,242,0) 58%)`
        }}
      />
      <GridBackdrop color={colors.warmDark} opacity={0.045} gap={58} />

      {/* Personajes en los bordes, parcialmente fuera de cuadro */}
      <div style={{ position: 'absolute', left: -110, bottom: -140, width: 400, opacity: range({ frame, input: [14, 34], output: [0, 1] }) }}>
        <Character spec={CHARACTERS.gastronomia} size={400} seed={5} pose="idle" hideProp />
      </div>
      <div style={{ position: 'absolute', right: -110, bottom: -140, width: 400, opacity: range({ frame, input: [20, 40], output: [0, 1] }) }}>
        <Character spec={CHARACTERS.diseno} size={400} seed={9} pose="idle" hideProp />
      </div>

      <div style={{ position: 'absolute', top: 296, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
        <Logo width={216} delayInSeconds={0.08} />
      </div>

      <div style={{ position: 'absolute', top: 636, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
        <div
          style={{
            fontFamily: fonts.display,
            fontSize: 108,
            lineHeight: 1.0,
            fontWeight: weights.semibold,
            letterSpacing: -3,
            color: colors.warmDark,
            textAlign: 'center'
          }}
        >
          <RevealLine delay={8}>{C.end.headline[0]}</RevealLine>
          <RevealLine delay={14}>{C.end.headline[1]}</RevealLine>
          <RevealLine delay={20}>
            <span style={{ color: colors.orange }}>{C.end.headline[2]}</span>
          </RevealLine>
        </div>
      </div>

      <div style={{ position: 'absolute', top: 1064, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
        <div
          style={{
            padding: '30px 64px',
            borderRadius: 999,
            background: `linear-gradient(135deg, ${colors.orange} 0%, ${colors.amber} 100%)`,
            boxShadow: '0 30px 70px rgba(251,97,3,0.36)',
            transform: `scale(${0.86 + cta * 0.14})`,
            opacity: Math.min(1, cta * 3)
          }}
        >
          <span
            style={{
              fontFamily: fonts.body,
              fontSize: 42,
              fontWeight: weights.bold,
              letterSpacing: 0.4,
              color: '#FFFFFF'
            }}
          >
            {C.end.cta}
          </span>
        </div>
      </div>

      <div
        style={{
          position: 'absolute',
          top: 1210,
          left: 0,
          right: 0,
          textAlign: 'center',
          opacity: range({ frame, input: [64, 80], output: [0, 0.78] })
        }}
      >
        <span style={{ fontFamily: fonts.body, fontSize: 29, letterSpacing: 0.6, color: colors.warmDark }}>
          {C.end.store}
        </span>
      </div>

      <div
        style={{
          position: 'absolute',
          top: 1294,
          left: 0,
          right: 0,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: 22,
          opacity: range({ frame, input: [70, 86], output: [0, 1] })
        }}
      >
        <div style={{ width: 54, height: 1, backgroundColor: colors.warmDark, opacity: 0.24 * rule }} />
        <span style={{ fontFamily: fonts.mono, fontSize: 20, letterSpacing: 3.4, textTransform: 'uppercase', color: colors.warmDark, opacity: 0.62 }}>
          {C.end.brandLine}
        </span>
        <div style={{ width: 54, height: 1, backgroundColor: colors.warmDark, opacity: 0.24 * rule }} />
      </div>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* Composición                                                         */
/* ------------------------------------------------------------------ */

/** Solapamiento entre secciones: la cortina revela contenido ya en movimiento. */
const OVERLAP = 26;

const Act: React.FC<{
  from: number;
  to: number;
  edge?: string;
  direction?: 'up' | 'down';
  curtainColor?: string;
  children: React.ReactNode;
}> = ({ from, to, edge, direction = 'up', curtainColor, children }) => (
  <Sequence from={from} durationInFrames={to - from + OVERLAP}>
    <CurtainReveal edgeColor={edge} direction={direction} curtainColor={curtainColor}>
      {children}
    </CurtainReveal>
  </Sequence>
);

export const ConceptoTalento: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: colors.cream }}>
      {/* El primer acto no lleva cortina: el gancho tiene que estar en el frame 0. */}
      <Sequence from={ACT.question} durationInFrames={ACT.craft - ACT.question + OVERLAP}>
        <SceneQuestion />
      </Sequence>
      <Act from={ACT.craft} to={ACT.register} edge={colors.orange} direction="down">
        <SceneCraft />
      </Act>
      <Act from={ACT.register} to={ACT.profile} edge={colors.orange}>
        <SceneRegister />
      </Act>
      <Act from={ACT.profile} to={ACT.panel} edge={colors.amber}>
        <SceneProfile />
      </Act>
      <Act from={ACT.panel} to={ACT.end} edge={colors.orange}>
        <ScenePanel />
      </Act>
      <Act
        from={ACT.end}
        to={P1_TALENTO_DURATION}
        edge={colors.amber}
        curtainColor="linear-gradient(180deg, #FBF6EE 0%, #F4E9D9 100%)"
      >
        <SceneEnd />
      </Act>

      <P1DAudio cues={SFX} />
    </AbsoluteFill>
  );
};
