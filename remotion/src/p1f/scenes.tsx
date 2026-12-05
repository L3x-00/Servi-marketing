import React from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { Logo } from '../brand/Logo';
import { colors, fonts, weights } from '../brand/tokens';
import { DeviceFrame } from '../components/DeviceFrame';
import { Glow, GridBackdrop } from '../components/GridBackdrop';
import { EASE_IN_OUT, EASE_OUT, range, springProgress } from '../lib/motion';
import { CHARACTERS, type CharacterKey } from '../p1/Character';
import { CAPS } from '../p1/copyTalento';
import { Camera, Parallax } from '../p1e/camera';
import { p1fCopy as C } from './copy';
import { PilotoGasfitero } from './PilotoGasfitero';
import { poseTrack, RigCharacter, withPose, type RigPose } from '../p1e/rig';
import { Caption, DemoBadge, Grain, RevealLine, TopBar, Vignette } from '../p1e/ui';

/**
 * Seis escenas de `Servi-P1-F-Huancayo-3D`.
 *
 * Cada export se registra como composición independiente y también se monta
 * dentro de la maestra. Las duraciones viven en `timeline.ts`; aquí solo se
 * escribe la puesta en escena.
 *
 * Honestidad de materiales:
 * - las fotos de Huancayo no tienen autorización de publicación (ver
 *   `docs/produccion/FOTOS_HUANCAYO.md`), por eso la apertura lleva un rótulo
 *   de uso interno;
 * - la escena 2 usa el piloto 3D real, sin inventar otros personajes 3D;
 * - las capturas de la app son reales y las cifras llevan la marca de
 *   demostración;
 * - no se recrea el logo ni se dibuja ninguna pantalla que no exista.
 */

function keyframes(frame: number, frames: number[], values: number[], easing = EASE_IN_OUT): number {
  for (let i = 0; i < frames.length - 1; i += 1) {
    if (frame <= frames[i + 1]) {
      return range({ frame, input: [frames[i], frames[i + 1]], output: [values[i], values[i + 1]], easing });
    }
  }
  return values[values.length - 1];
}

const Actor: React.FC<{
  k: CharacterKey;
  size: number;
  x: number;
  ground: number;
  pose?: RigPose;
  seed?: number;
  talk?: boolean;
  dim?: number;
  style?: React.CSSProperties;
}> = ({ k, size, x, ground, pose, seed = 0, talk = false, dim = 0, style }) => (
  <div
    style={{
      position: 'absolute',
      left: x,
      top: ground - size * 1.53,
      width: size,
      filter: dim > 0 ? `brightness(${(1 - dim * 0.55).toFixed(3)}) saturate(${(1 - dim * 0.35).toFixed(3)})` : undefined,
      ...style
    }}
  >
    <RigCharacter spec={CHARACTERS[k]} size={size} pose={pose} seed={seed} talk={talk} />
  </div>
);

const BreathingGlow: React.FC<{ x: number; y: number; size: number; color: string; opacity: number; speed?: number }> = ({
  x,
  y,
  size,
  color,
  opacity,
  speed = 1.2
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const v = opacity * (0.82 + 0.18 * Math.sin((frame / fps) * speed));
  return <Glow color={color} size={size} blur={150} opacity={v} x={x} y={y} />;
};

/* ------------------------------------------------------------------ */
/* 01 · Huancayo                                                       */
/* ------------------------------------------------------------------ */

export const Scene01Huancayo: React.FC = () => {
  const frame = useCurrentFrame();

  const push = range({ frame, input: [0, 89], output: [0, 1], easing: EASE_IN_OUT });
  const scale = 1 + push * 0.045;
  const drift = -push * 12;

  return (
    <AbsoluteFill style={{ background: 'linear-gradient(165deg, #120D08 0%, #1C130A 56%, #2A1B0C 100%)', overflow: 'hidden' }}>
      <GridBackdrop color="#F6E9D6" opacity={0.06} gap={60} />
      <BreathingGlow x={18} y={16} size={900} color={colors.orange} opacity={0.18} />
      <BreathingGlow x={86} y={74} size={700} color={colors.amber} opacity={0.1} speed={0.9} />

      <TopBar label={C.scene01.plate} counter="01" delay={0.04} />

      {/* La foto va como postal: se conserva el encuadre completo (incluidas las
          letras «HUANCAYO») en lugar de recortarla a un plano vertical que la
          ampliaría 4× y borraría lo reconocible del lugar. */}
      <div
        style={{
          position: 'absolute',
          left: 64,
          right: 64,
          top: 452,
          height: 569,
          borderRadius: 28,
          overflow: 'hidden',
          border: '2px solid rgba(250,247,242,0.28)',
          boxShadow: '0 70px 160px rgba(0,0,0,0.62), 0 0 0 12px rgba(251,97,3,0.08)',
          transform: `translateY(${drift}px) scale(${scale})`,
          transformOrigin: '50% 55%',
          backgroundColor: '#0D0B08'
        }}
      >
        <Img
          src={staticFile('huancayo/constitucion.jpg')}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            filter: 'saturate(1.12) contrast(1.04) brightness(1.04)'
          }}
        />
        <AbsoluteFill
          style={{
            background:
              'linear-gradient(180deg, rgba(255,170,80,0.12) 0%, rgba(255,150,60,0.04) 42%, rgba(13,11,8,0.16) 78%, rgba(13,11,8,0.42) 100%)'
          }}
        />
        <div
          style={{
            position: 'absolute',
            left: 26,
            top: 22,
            fontFamily: fonts.mono,
            fontSize: 16,
            letterSpacing: 2.6,
            textTransform: 'uppercase',
            color: 'rgba(250,247,242,0.78)',
            textShadow: '0 2px 10px rgba(13,11,8,0.55)'
          }}
        >
          {C.scene01.caption}
        </div>
      </div>

      <div style={{ position: 'absolute', top: 1136, left: 64, width: 952 }}>
        <div
          style={{
            fontFamily: fonts.display,
            fontSize: 88,
            lineHeight: 1.01,
            fontWeight: weights.semibold,
            letterSpacing: -2.6,
            color: colors.cream
          }}
        >
          <RevealLine delay={4}>{C.scene01.headline[0]}</RevealLine>
          <RevealLine delay={10}>{C.scene01.headline[1]}</RevealLine>
          <RevealLine delay={16}>
            <span style={{ color: colors.amber }}>{C.scene01.headline[2]}</span>
          </RevealLine>
        </div>

        <div style={{ marginTop: 30 }}>
          <Caption delay={26} accent={colors.amber}>
            Oficios, profesiones y negocios de la ciudad.
          </Caption>
        </div>
      </div>

      <div
        style={{
          position: 'absolute',
          left: 64,
          bottom: 48,
          fontFamily: fonts.mono,
          fontSize: 17,
          letterSpacing: 2.4,
          textTransform: 'uppercase',
          color: 'rgba(250,247,242,0.5)'
        }}
      >
        {C.scene01.photoNote}
      </div>

      <Vignette strength={0.4} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* 02 · Personajes (piloto 3D)                                         */
/* ------------------------------------------------------------------ */

export const Scene02Personajes: React.FC = () => {
  const frame = useCurrentFrame();

  return (
    <AbsoluteFill style={{ backgroundColor: '#F3E3CA' }}>
      <PilotoGasfitero showSlate={false} />

      {/* Banda inferior: el texto no compite con el rostro del personaje. */}
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(180deg, rgba(13,11,8,0) 46%, rgba(13,11,8,0.42) 62%, rgba(13,11,8,0.82) 78%, rgba(13,11,8,0.95) 92%, rgba(13,11,8,0.98) 100%)',
          pointerEvents: 'none'
        }}
      />

      <div style={{ position: 'absolute', top: 76, left: 64, right: 64, display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <Logo width={104} delayInSeconds={0.06} />
        <span
          style={{
            fontFamily: fonts.mono,
            fontSize: 18,
            letterSpacing: 3,
            textTransform: 'uppercase',
            color: colors.warmDark,
            opacity: 0.6
          }}
        >
          {C.scene02.plate}
        </span>
      </div>

      <div style={{ position: 'absolute', left: 64, right: 64, top: 1236 }}>
        <div
          style={{
            fontFamily: fonts.display,
            fontSize: 68,
            lineHeight: 1.04,
            fontWeight: weights.semibold,
            letterSpacing: -1.8,
            color: colors.cream
          }}
        >
          <RevealLine delay={8}>{C.scene02.headline[0]}</RevealLine>
          <RevealLine delay={13}>{C.scene02.headline[1]}</RevealLine>
          <RevealLine delay={18}>
            {C.scene02.headline[2].replace('negocio.', '')}
            <span style={{ color: colors.amber }}>negocio.</span>
          </RevealLine>
        </div>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10, marginTop: 30 }}>
          {C.scene02.trades.map((trade, index) => {
            const p = range({ frame, input: [34 + index * 4, 46 + index * 4], output: [0, 1], easing: EASE_OUT });
            return (
              <span
                key={trade}
                style={{
                  padding: '9px 18px',
                  borderRadius: 999,
                  border: '1px solid rgba(250,247,242,0.34)',
                  backgroundColor: 'rgba(250,247,242,0.08)',
                  fontFamily: fonts.body,
                  fontSize: 21,
                  color: colors.cream,
                  opacity: p,
                  transform: `translateY(${(1 - p) * 10}px)`
                }}
              >
                {trade}
              </span>
            );
          })}
        </div>

        <div
          style={{
            marginTop: 26,
            fontFamily: fonts.mono,
            fontSize: 16,
            letterSpacing: 2.6,
            textTransform: 'uppercase',
            color: 'rgba(250,247,242,0.58)'
          }}
        >
          {C.scene02.tag}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* 03 · Descubre Servi                                                 */
/* ------------------------------------------------------------------ */

export const Scene03DescubreServi: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const camZoom = keyframes(frame, [0, 60, 153], [1.02, 1.05, 1.08]);
  const camX = keyframes(frame, [0, 153], [-20, 16]);

  const rosa = poseTrack(
    [0, 26, 60, 96, 130, 153],
    [
      withPose('pointLeft', { armL: 54, elbowL: 10, headTurn: -0.42, head: -2, gazeX: -3, brow: 0.25 }),
      withPose('pointLeft', { armL: 66, elbowL: 6, headTurn: -0.5, head: -3, gazeX: -4, brow: 0.4 }),
      withPose('pointLeft', { armL: 62, elbowL: 8, headTurn: -0.48, head: -2, gazeX: -4, brow: 0.3 }),
      withPose('present', { armL: 44, armR: 40, elbowL: 44, elbowR: 40, headTurn: -0.3, brow: 0.3 }),
      withPose('present', { armL: 50, armR: 46, elbowL: 52, elbowR: 48, headTurn: -0.36, brow: 0.2 }),
      withPose('present', { armL: 40, armR: 38, elbowL: 38, elbowR: 36, headTurn: -0.3, brow: 0.1 })
    ],
    frame
  );

  const cardsIn = springProgress({ frame, fps, delayInFrames: 8, preset: 'calm' });
  const stripIn = springProgress({ frame, fps, delayInFrames: 20, preset: 'soft' });

  return (
    <AbsoluteFill style={{ background: 'linear-gradient(160deg, #0F0C08 0%, #1A1309 56%, #231809 100%)' }}>
      <GridBackdrop color="#F6E9D6" opacity={0.07} gap={60} />
      <BreathingGlow x={18} y={18} size={900} color={colors.orange} opacity={0.22} />
      <BreathingGlow x={88} y={72} size={700} color={colors.amber} opacity={0.12} speed={0.9} />

      <div style={{ position: 'absolute', top: 268, left: 64, width: 900 }}>
        <div
          style={{
            fontFamily: fonts.display,
            fontSize: 84,
            lineHeight: 1.01,
            fontWeight: weights.semibold,
            letterSpacing: -2.4,
            color: colors.cream
          }}
        >
          <RevealLine delay={3}>{C.scene03.headline[0]}</RevealLine>
          <RevealLine delay={9}>{C.scene03.headline[1]}</RevealLine>
          <RevealLine delay={15}>
            {C.scene03.headline[2].replace('trabajo?', '')}
            <span style={{ color: colors.amber }}>trabajo?</span>
          </RevealLine>
        </div>
      </div>

      <Camera zoom={camZoom} x={camX} focusX={520} focusY={1080}>
        <Parallax depth={0.94}>
          <div
            style={{
              position: 'absolute',
              left: 64,
              top: 760,
              width: 560,
              borderRadius: 26,
              overflow: 'hidden',
              border: '2px solid rgba(250,247,242,0.22)',
              boxShadow: '0 50px 120px rgba(0,0,0,0.55)',
              opacity: cardsIn,
              transform: `translateY(${(1 - cardsIn) * 80}px) perspective(1400px) rotateY(7deg)`
            }}
          >
            <Img src={staticFile(CAPS.inicio.file)} style={{ display: 'block', width: 560 }} />
          </div>

          <div
            style={{
              position: 'absolute',
              left: 64,
              top: 1030,
              width: 560,
              borderRadius: 18,
              overflow: 'hidden',
              border: '2px solid rgba(250,247,242,0.18)',
              opacity: stripIn,
              transform: `translateY(${(1 - stripIn) * 40}px)`
            }}
          >
            <Img src={staticFile(CAPS.categorias.file)} style={{ display: 'block', width: 560 }} />
          </div>
        </Parallax>

        <Parallax depth={1.06}>
          <Actor k="gastronomia" size={640} x={520} ground={1980} seed={1} pose={{ ...rosa, prop: false }} talk={frame > 6 && frame < 70} />
        </Parallax>
      </Camera>

      <div style={{ position: 'absolute', left: 64, bottom: 140 }}>
        <Caption delay={40} accent={colors.amber}>
          {C.scene03.caption}
        </Caption>
      </div>

      <TopBar label={C.scene03.plate} counter="03" delay={0.06} />
      <Vignette strength={0.46} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* 04 · Perfil público                                                 */
/* ------------------------------------------------------------------ */

export const Scene04PerfilPublico: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cardIn = springProgress({ frame, fps, delayInFrames: 4, preset: 'calm' });
  const camZoom = keyframes(frame, [0, 90, 276], [1.02, 1.05, 1.06]);
  const camX = keyframes(frame, [0, 276], [-8, 12]);
  const camRot = keyframes(frame, [0, 276], [-0.7, 0.7]);

  const float = Math.sin((frame / fps) * 1.05) * 7;
  const tilt = keyframes(frame, [0, 44, 276], [-14, -6, -8]);
  const sweep = (frame % 96) / 96;
  const sweepX = -40 + sweep * 140;

  const julio = poseTrack(
    [0, 30, 90, 160, 220, 276],
    [
      withPose('pointLeft', { armL: 48, elbowL: 14, torso: 4, headTurn: -0.55, head: -3, gazeX: -4, brow: 0.3 }),
      withPose('pointLeft', { armL: 60, elbowL: 10, torso: 6, headTurn: -0.62, head: -4, gazeX: -5, brow: 0.4 }),
      withPose('pointLeft', { armL: 64, elbowL: 6, torso: 7, headTurn: -0.6, head: -2, gazeX: -5, brow: 0.2 }),
      withPose('pointLeft', { armL: 56, elbowL: 12, torso: 5, headTurn: -0.5, head: 0, gazeX: -3, brow: 0.1 }),
      withPose('pointLeft', { armL: 58, elbowL: 10, torso: 5, headTurn: -0.55, head: -1, gazeX: -4, brow: 0.2 }),
      withPose('pointLeft', { armL: 52, elbowL: 14, torso: 4, headTurn: -0.5, head: 0, gazeX: -3, brow: 0.1 })
    ],
    frame
  );

  return (
    <AbsoluteFill style={{ background: 'linear-gradient(165deg, #0F0C08 0%, #1A1309 58%, #231809 100%)' }}>
      <GridBackdrop color="#F6E9D6" opacity={0.07} gap={60} />
      <BreathingGlow x={56} y={54} size={980} color={colors.orange} opacity={0.26} />
      <BreathingGlow x={12} y={16} size={620} color={colors.amber} opacity={0.14} speed={0.9} />

      <Camera zoom={camZoom} x={camX} rot={camRot} focusX={470} focusY={1080}>
        <Parallax depth={0.86}>
          <div
            style={{
              position: 'absolute',
              left: 700,
              top: 1500,
              fontFamily: fonts.mono,
              fontSize: 240,
              fontWeight: weights.bold,
              letterSpacing: -10,
              color: 'transparent',
              WebkitTextStroke: '2px rgba(250,247,242,0.06)'
            }}
          >
            04
          </div>
        </Parallax>

        <Parallax depth={1}>
          <div
            style={{
              position: 'absolute',
              left: 56,
              top: 640 + float,
              width: 470,
              opacity: Math.min(1, cardIn * 1.4),
              transform: `translateY(${(1 - cardIn) * 150}px) perspective(1700px) rotateY(${tilt}deg) rotateX(3deg)`,
              transformOrigin: '50% 50%'
            }}
          >
            <div
              style={{
                position: 'relative',
                borderRadius: 28,
                overflow: 'hidden',
                border: '3px solid rgba(250,247,242,0.85)',
                boxShadow: '0 60px 130px rgba(0,0,0,0.62), 0 0 0 12px rgba(251,97,3,0.12)'
              }}
            >
              <Img src={staticFile(CAPS.perfil.file)} style={{ display: 'block', width: 470 }} />
              <div
                style={{
                  position: 'absolute',
                  inset: 0,
                  background:
                    'linear-gradient(102deg, rgba(255,255,255,0) 30%, rgba(255,255,255,0.34) 48%, rgba(255,255,255,0) 62%)',
                  transform: `translateX(${sweepX}%)`,
                  mixBlendMode: 'screen'
                }}
              />
            </div>

            <div
              style={{
                position: 'absolute',
                top: -58,
                left: 20,
                padding: '9px 20px',
                borderRadius: 999,
                backgroundColor: colors.orange,
                fontFamily: fonts.mono,
                fontSize: 17,
                letterSpacing: 2,
                textTransform: 'uppercase',
                color: colors.cream,
                boxShadow: '0 14px 30px rgba(251,97,3,0.4)',
                opacity: range({ frame, input: [32, 48], output: [0, 1] })
              }}
            >
              {C.scene04.ring}
            </div>
          </div>
        </Parallax>

        <Parallax depth={1.08}>
          <Actor k="carpinteria" size={640} x={560} ground={2030} seed={5} pose={{ ...julio, prop: false }} />
        </Parallax>
      </Camera>

      <div style={{ position: 'absolute', top: 262, left: 64, width: 900 }}>
        <div
          style={{
            fontFamily: fonts.display,
            fontSize: 82,
            lineHeight: 1.02,
            fontWeight: weights.semibold,
            letterSpacing: -2.2,
            color: colors.cream
          }}
        >
          <RevealLine delay={3}>{C.scene04.headline[0]}</RevealLine>
          <RevealLine delay={10}>
            <span style={{ color: colors.amber }}>{C.scene04.headline[1]}</span>
          </RevealLine>
          <RevealLine delay={16}>{C.scene04.headline[2]}</RevealLine>
        </div>
      </div>

      <div style={{ position: 'absolute', left: 64, bottom: 150 }}>
        <Caption delay={118} accent={colors.amber}>
          {C.scene04.caption}
        </Caption>
      </div>

      <TopBar label={C.scene04.plate} counter="04" delay={0.06} />
      <Vignette strength={0.46} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* 05 · Panel del proveedor                                            */
/* ------------------------------------------------------------------ */

export const Scene05PanelProveedor: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const camZoom = keyframes(frame, [0, 70, 150, 219], [1.03, 1.07, 1.08, 1.02]);
  const camX = keyframes(frame, [0, 110, 219], [-30, 20, 42]);

  const panelIn = springProgress({ frame, fps, delayInFrames: 6, preset: 'calm' });
  const statsIn = springProgress({ frame, fps, delayInFrames: 22, preset: 'soft' });
  const drift = Math.sin((frame / fps) * 0.9) * 4;

  return (
    <AbsoluteFill style={{ background: 'linear-gradient(180deg, #FAF7F2 0%, #F2E9DA 100%)' }}>
      <GridBackdrop color={colors.warmDark} opacity={0.05} gap={58} />
      <BreathingGlow x={24} y={66} size={860} color={colors.orange} opacity={0.16} />
      <BreathingGlow x={80} y={20} size={680} color={colors.amber} opacity={0.14} speed={0.7} />

      <div style={{ position: 'absolute', top: 250, left: 64, width: 940 }}>
        <div
          style={{
            fontFamily: fonts.display,
            fontSize: 76,
            lineHeight: 1.03,
            fontWeight: weights.semibold,
            letterSpacing: -2,
            color: colors.warmDark
          }}
        >
          <RevealLine delay={2}>{C.scene05.headline[0]}</RevealLine>
          <RevealLine delay={7}>{C.scene05.headline[1]}</RevealLine>
          <RevealLine delay={12}>
            desde tu <span style={{ color: colors.orange }}>panel</span>.
          </RevealLine>
        </div>
      </div>

      <div style={{ position: 'absolute', left: 64, top: 556, width: 560, display: 'flex', flexDirection: 'column', gap: 12 }}>
        <DemoBadge label={C.scene05.demoBadge} delay={0.8} />
        <span
          style={{
            fontFamily: fonts.body,
            fontSize: 20,
            lineHeight: 1.35,
            color: colors.warmDark,
            opacity: range({ frame, input: [24, 40], output: [0, 0.62] })
          }}
        >
          {C.scene05.demoNote}
        </span>
      </div>

      <Camera zoom={camZoom} x={camX} focusX={500} focusY={1120}>
        <Parallax depth={0.9}>
          <div
            style={{
              position: 'absolute',
              left: 60,
              top: 1450,
              width: 960,
              height: 300,
              background: 'radial-gradient(ellipse at 50% 0%, rgba(251,97,3,0.16) 0%, rgba(251,97,3,0) 66%)',
              filter: 'blur(20px)'
            }}
          />
        </Parallax>

        <Parallax depth={1}>
          <div
            style={{
              position: 'absolute',
              left: 64,
              top: 752 + drift,
              opacity: Math.min(1, panelIn * 1.5),
              transform: `translateY(${(1 - panelIn) * 150}px) perspective(1600px) rotateY(8deg)`
            }}
          >
            <DeviceFrame
              src={CAPS.panel.file}
              crop={{ x: 22, y: 90, width: 831, height: 1708 }}
              sourceWidth={CAPS.panel.width}
              width={352}
              height={724}
              bezel={12}
              radius={38}
              glow="rgba(251,97,3,0.22)"
            />
          </div>

          <div
            style={{
              position: 'absolute',
              left: 560,
              top: 800 + drift,
              opacity: Math.min(1, statsIn * 1.5),
              transform: `translateY(${(1 - statsIn) * 160}px) perspective(1600px) rotateY(-9deg)`
            }}
          >
            <DeviceFrame
              src={CAPS.estadisticas.file}
              crop={{ x: 22, y: 90, width: 831, height: 1708 }}
              sourceWidth={CAPS.estadisticas.width}
              width={352}
              height={724}
              bezel={12}
              radius={38}
              glow="rgba(251,97,3,0.14)"
            />
          </div>
        </Parallax>
      </Camera>

      <div style={{ position: 'absolute', left: 64, bottom: 138 }}>
        <Caption delay={70} dark accent={colors.orange}>
          {C.scene05.caption}
        </Caption>
      </div>

      <TopBar label={C.scene05.plate} dark counter="05" delay={0.06} />
      <Vignette strength={0.26} />
      <Grain opacity={0.038} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* 06 · Cierre                                                         */
/* ------------------------------------------------------------------ */

export const Scene06Cierre: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cta = springProgress({ frame, fps, delayInFrames: 60, preset: 'snappy' });
  const rule = range({ frame, input: [88, 110], output: [0, 1], easing: EASE_OUT });
  const glow = 0.18 + Math.sin((frame / fps) * 1.05) * 0.03;

  const camZoom = keyframes(frame, [0, 90, 189], [1.03, 1.02, 1.0]);
  const camY = keyframes(frame, [0, 189], [10, 0]);

  const rosa = poseTrack(
    [0, 18, 40, 70, 189],
    [
      withPose('rest', { y: 24, torso: 3, headTurn: 0.2 }),
      withPose('rest', { y: -8, torso: -1 }),
      withPose('rest', { y: 0, torso: 0 }),
      withPose('present', { armL: 30, armR: 28, elbowL: 40, elbowR: 38, head: -1, brow: 0.3, mouth: 0.18 }),
      withPose('present', { armL: 24, armR: 22, elbowL: 30, elbowR: 28, head: 0, brow: 0.15 })
    ],
    frame
  );

  const mateo = poseTrack(
    [0, 20, 44, 76, 110, 189],
    [
      withPose('rest', { y: 26, torso: 4 }),
      withPose('rest', { y: -10, torso: -2 }),
      withPose('rest', { y: 0, torso: 0 }),
      withPose('wave', { armR: 146, elbowR: 10, head: -2, brow: 0.55, mouth: 0.22, headTurn: 0.12 }),
      withPose('wave', { armR: 140, elbowR: 14, head: 0, brow: 0.35 }),
      withPose('present', { armL: 22, armR: 24, elbowL: 28, elbowR: 26, brow: 0.1 })
    ],
    frame
  );

  const camila = poseTrack(
    [0, 24, 52, 90, 189],
    [
      withPose('rest', { y: 18, torso: 3, headTurn: -0.18 }),
      withPose('rest', { y: -6, torso: -1 }),
      withPose('rest', { y: 0, torso: 0, headTurn: -0.1 }),
      withPose('present', { head: -1, brow: 0.25, mouth: 0.12 }),
      withPose('present', { head: 0, brow: 0.1 })
    ],
    frame
  );

  return (
    <AbsoluteFill style={{ background: 'linear-gradient(180deg, #FBF6EE 0%, #F4E9D9 100%)' }}>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: `radial-gradient(circle at 50% 36%, rgba(251,97,3,${glow}) 0%, rgba(250,247,242,0) 60%)`
        }}
      />
      <GridBackdrop color={colors.warmDark} opacity={0.042} gap={58} />

      <Camera zoom={camZoom} y={camY} focusX={540} focusY={880}>
        <Parallax depth={0.9}>
          <div
            style={{
              position: 'absolute',
              left: -40,
              top: 1320,
              fontFamily: fonts.display,
              fontSize: 380,
              fontWeight: weights.bold,
              color: 'transparent',
              WebkitTextStroke: '2px rgba(13,11,8,0.06)',
              letterSpacing: -14,
              whiteSpace: 'nowrap'
            }}
          >
            servi
          </div>
        </Parallax>

        <Parallax depth={0.96}>
          <Actor k="diseno" size={450} x={690} ground={1880} seed={9} pose={{ ...camila, prop: false }} dim={0.06} />
        </Parallax>

        <Parallax depth={1.04}>
          <Actor k="gastronomia" size={470} x={-30} ground={1880} seed={1} pose={{ ...rosa, prop: false }} talk={frame > 58 && frame < 92} />
          <Actor k="gasfiteria" size={520} x={330} ground={1890} seed={2} pose={{ ...mateo, prop: false }} talk={frame > 58 && frame < 92} />
        </Parallax>

        <Parallax depth={1}>
          <div style={{ position: 'absolute', top: 200, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
            <Logo width={210} delayInSeconds={0.06} />
          </div>

          <div
            style={{
              position: 'absolute',
              top: 410,
              left: 0,
              right: 0,
              textAlign: 'center',
              fontFamily: fonts.display,
              fontSize: 94,
              lineHeight: 1.0,
              fontWeight: weights.semibold,
              letterSpacing: -2.8,
              color: colors.warmDark
            }}
          >
            <RevealLine delay={6}>{C.scene06.headline[0]}</RevealLine>
            <RevealLine delay={12}>{C.scene06.headline[1]}</RevealLine>
            <RevealLine delay={18}>
              <span style={{ color: colors.orange }}>{C.scene06.headline[2]}</span>
            </RevealLine>
          </div>

          <div
            style={{
              position: 'absolute',
              top: 820,
              left: 0,
              right: 0,
              display: 'flex',
              justifyContent: 'center',
              zIndex: 3
            }}
          >
            <div
              style={{
                padding: '28px 56px',
                borderRadius: 999,
                background: `linear-gradient(135deg, ${colors.orange} 0%, ${colors.amber} 100%)`,
                boxShadow: `0 26px 64px rgba(251,97,3,${0.3 + cta * 0.12})`,
                transform: `scale(${0.86 + cta * 0.14})`,
                opacity: Math.min(1, cta * 3)
              }}
            >
              <span
                style={{
                  fontFamily: fonts.body,
                  fontSize: 40,
                  fontWeight: weights.bold,
                  letterSpacing: 0.2,
                  color: '#FFFFFF'
                }}
              >
                {C.scene06.cta}
              </span>
            </div>
          </div>

          <div
            style={{
              position: 'absolute',
              top: 968,
              left: 0,
              right: 0,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: 22,
              opacity: range({ frame, input: [80, 100], output: [0, 1] })
            }}
          >
            <div style={{ width: 54, height: 1, backgroundColor: colors.warmDark, opacity: 0.24 * rule }} />
            <span
              style={{
                fontFamily: fonts.mono,
                fontSize: 20,
                letterSpacing: 3.4,
                textTransform: 'uppercase',
                color: colors.warmDark,
                opacity: 0.62
              }}
            >
              {C.scene06.brandLine}
            </span>
            <div style={{ width: 54, height: 1, backgroundColor: colors.warmDark, opacity: 0.24 * rule }} />
          </div>
        </Parallax>
      </Camera>

      <AbsoluteFill
        style={{
          background:
            'linear-gradient(104deg, rgba(255,255,255,0) 38%, rgba(255,255,255,0.5) 50%, rgba(255,255,255,0) 62%)',
          transform: `translateX(${-60 + range({ frame, input: [36, 110], output: [0, 140] })}%)`,
          mixBlendMode: 'screen',
          pointerEvents: 'none'
        }}
      />
      <Vignette strength={0.22} />
      <Grain opacity={0.036} />
    </AbsoluteFill>
  );
};

export const SCENE_COMPONENTS = {
  'Scene01-Huancayo': Scene01Huancayo,
  'Scene02-Personajes': Scene02Personajes,
  'Scene03-DescubreServi': Scene03DescubreServi,
  'Scene04-PerfilPublico': Scene04PerfilPublico,
  'Scene05-PanelProveedor': Scene05PanelProveedor,
  'Scene06-Cierre': Scene06Cierre
} as const;
