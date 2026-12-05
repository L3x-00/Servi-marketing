import React from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { Logo } from '../brand/Logo';
import { colors, fonts, weights } from '../brand/tokens';
import { DeviceFrame } from '../components/DeviceFrame';
import { Glow, GridBackdrop } from '../components/GridBackdrop';
import { EASE_IN_OUT, EASE_OUT, range, springProgress } from '../lib/motion';
import { CHARACTERS, type CharacterKey } from '../p1/Character';
import { CAPS, ZONAS, talentoCopy as C } from '../p1/copyTalento';
import { Camera, MovingKeyLight, Parallax } from './camera';
import { poseTrack, RigCharacter, walkCycle, withPose, type RigPose } from './rig';
import { Caption, DemoBadge, Grain, RevealLine, TopBar, Vignette, ActReveal, Sweep } from './ui';

/**
 * Seis actos de P1-E.
 *
 * Cada escena se compone con la cámara virtual y el rig: los personajes actúan
 * sobre el texto, el teléfono y los gráficos; no son decoración de tarjeta.
 * Todos los textos provienen de `talentoCopy.ts` (frases aprobadas).
 */

const W = 1080;

/* ------------------------------------------------------------------ */
/* Utilidades                                                          */
/* ------------------------------------------------------------------ */

function keyframes(frame: number, frames: number[], values: number[], easing = EASE_IN_OUT): number {
  for (let i = 0; i < frames.length - 1; i += 1) {
    if (frame <= frames[i + 1]) {
      return range({ frame, input: [frames[i], frames[i + 1]], output: [values[i], values[i + 1]], easing });
    }
  }
  return values[values.length - 1];
}

/** Ciclo de caminata: piernas y rodillas, sin traslación. */
const step = (frame: number, speed = 0.55) => walkCycle(frame, speed, 1);

const Actor: React.FC<{
  k: CharacterKey;
  size: number;
  x: number;
  ground: number;
  pose?: RigPose;
  seed?: number;
  talk?: boolean;
  style?: React.CSSProperties;
}> = ({ k, size, x, ground, pose, seed = 0, talk = false, style }) => {
  const dim = pose?.dim ?? 0;
  return (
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
};

/** Subrayado dibujado a mano, con entrada por escala. `delay` en frames. */
const Marker: React.FC<{ delay: number; color: string; children: React.ReactNode }> = ({ delay, color, children }) => {
  const frame = useCurrentFrame();
  const d = delay;
  const p = range({ frame, input: [d, d + 15], output: [0, 1], easing: EASE_OUT });
  return (
    <span style={{ position: 'relative', display: 'inline-block' }}>
      <span
        style={{
          position: 'absolute',
          left: '-2%',
          right: '-2%',
          bottom: '0.02em',
          height: '0.13em',
          backgroundColor: color,
          opacity: 0.9,
          transform: `scaleX(${p}) rotate(-1.1deg)`,
          transformOrigin: 'left center',
          borderRadius: 3
        }}
      />
      <span style={{ position: 'relative' }}>{children}</span>
    </span>
  );
};

/** Halo de luz que respira sobre un punto del cuadro. */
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
/* 01 · Gancho                                                         */
/* ------------------------------------------------------------------ */

export const SceneHook: React.FC = () => {
  const frame = useCurrentFrame();

  const camZoom = keyframes(frame, [0, 62, 108], [1.04, 1.02, 1.09]);
  const camX = keyframes(frame, [0, 108], [-2, -12]);
  const camY = keyframes(frame, [0, 108], [4, 18]);

  const mateo = poseTrack(
    [0, 10, 22, 34, 46, 60, 76, 92, 108],
    [
      withPose('rest', { headTurn: 0.15, brow: 0.1 }),
      withPose('rest', { y: 9, brow: 0.15, mouth: 0.1 }),
      withPose('present', { y: -4, headTurn: 0.2, brow: 0.3, mouth: 0.2 }),
      withPose('present', { headTurn: 0.25, brow: 0.35, mouth: 0.28 }),
      withPose('handToChest', { headTurn: 0.4, brow: 0.5, head: 1, mouth: 0.2 }),
      withPose('pointUpRight', { headTurn: 0.5, brow: 0.55, mouth: 0.3, head: 2 }),
      withPose('pointRight', { armR: 74, elbowR: 12, headTurn: 0.45, brow: 0.25, mouth: 0.15, head: 1 }),
      withPose('present', { headTurn: 0.3, brow: 0.15 }),
      withPose('rest', { headTurn: 0.2, scale: 1.035, brow: 0.1 })
    ],
    frame
  );

  const shake = frame > 84 ? Math.sin(frame * 2.4) * 1.6 : 0;

  return (
    <AbsoluteFill style={{ background: 'linear-gradient(160deg, #0F0C08 0%, #1A1309 52%, #241A0E 100%)' }}>
      <GridBackdrop color="#F6E9D6" opacity={0.075} gap={62} />
      <MovingKeyLight x={870 + shake * 6} y={360} size={1200} color={colors.orange} opacity={0.3} />
      <MovingKeyLight x={120} y={1180} size={820} color={colors.amber} opacity={0.14} />

      <Camera zoom={camZoom} x={camX} y={camY} rot={-0.4}>
        <Parallax depth={0.72}>
          <div
            style={{
              position: 'absolute',
              right: -90,
              top: 300,
              fontFamily: fonts.display,
              fontSize: 270,
              lineHeight: 0.9,
              fontWeight: weights.bold,
              letterSpacing: -12,
              color: 'transparent',
              WebkitTextStroke: '2px rgba(250,247,242,0.055)',
              transform: 'rotate(-8deg)',
              whiteSpace: 'nowrap'
            }}
          >
            oficio
          </div>
        </Parallax>

        <Parallax depth={0.9}>
          <svg viewBox="0 0 900 900" width={1000} style={{ position: 'absolute', left: 470, top: 330, opacity: 0.22 }}>
            <circle
              cx="450"
              cy="450"
              r="330"
              fill="none"
              stroke={colors.orange}
              strokeWidth="2"
              strokeDasharray="2 16"
              transform={`rotate(${frame * 0.35} 450 450)`}
            />
            <circle cx="450" cy="450" r="252" fill="none" stroke={colors.amber} strokeWidth="1.4" opacity="0.55" />
          </svg>
        </Parallax>

        {/* Piso: una sola franja de luz separa a Mateo del fondo. Sin figuras
            detrás para que el gancho no compita con el rostro. */}
        <Parallax depth={0.92}>
          <div
            style={{
              position: 'absolute',
              left: 60,
              top: 1760,
              width: 820,
              height: 150,
              borderRadius: '50%',
              background: 'radial-gradient(ellipse, rgba(254,165,33,0.16) 0%, rgba(254,165,33,0) 70%)',
              filter: 'blur(28px)'
            }}
          />
        </Parallax>

        <Parallax depth={1.08}>
          <Actor k="gasfiteria" size={760} x={190} ground={1850} seed={2} pose={{ ...mateo, prop: false }} talk={frame > 4 && frame < 90} />
        </Parallax>

      </Camera>

      {/* Titular fijo: no escala con la cámara, así el margen nunca se recorta. */}
      <div style={{ position: 'absolute', top: 286, left: 64, width: 680 }}>
            <div
              style={{
                fontFamily: fonts.display,
                fontSize: 96,
                lineHeight: 1.02,
                fontWeight: weights.semibold,
                letterSpacing: -2.6,
                color: colors.cream
              }}
            >
              <RevealLine delay={0} travel={80}>
                ¿Tienes un
              </RevealLine>
              <RevealLine delay={5}>
                <Marker delay={26} color={colors.orange}>
                  oficio
                </Marker>
                , una
              </RevealLine>
              <RevealLine delay={11}>
                <Marker delay={40} color={colors.amber}>
                  profesión
                </Marker>{' '}
                o
              </RevealLine>
              <RevealLine delay={17}>
                un{' '}
                <Marker delay={54} color={colors.orange}>
                  negocio
                </Marker>
                ?
              </RevealLine>
            </div>

            <div style={{ marginTop: 54 }}>
              <Caption delay={44}>{C.question.caption}</Caption>
            </div>
      </div>

      <TopBar label={C.location} counter="01" />

      {/* Destello del gancho: un solo frame de luz, no un flash de color. */}
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at 76% 52%, ${colors.amberLight} 0%, rgba(254,221,87,0) 46%)`,
          opacity:
            frame < 8
              ? range({ frame, input: [0, 3], output: [0, 0.5] })
              : range({ frame, input: [3, 16], output: [0.5, 0] }),
          pointerEvents: 'none'
        }}
      />
      <Vignette strength={0.5} />
      <Grain opacity={0.055} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* 02 · Talento                                                        */
/* ------------------------------------------------------------------ */

export const SceneCraft: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const camZoom = keyframes(frame, [0, 40, 120, 152], [1.1, 1.03, 1.04, 1.0]);
  const camY = keyframes(frame, [0, 60, 152], [-64, -10, 6]);
  const camX = keyframes(frame, [0, 152], [-18, 14]);
  const camRot = keyframes(frame, [0, 152], [0.8, -0.5]);

  const walking = frame < 40;
  const rosa = poseTrack(
    [0, 18, 40, 58, 82, 104, 128, 152],
    [
      withPose('rest', { x: -80, y: 8, torso: 6, ...step(frame, 0.62) }),
      withPose('rest', { x: -8, y: 2, torso: 2, ...step(frame, 0.62) }),
      withPose('rest', { x: 0, y: 0, torso: 0, ...(walking ? step(frame, 0.62) : {}) }),
      withPose('rest', { y: -2, head: 2, brow: 0.2, headTurn: 0.1 }),
      withPose('receive', { head: -9, gazeY: -5, brow: 0.8, mouth: 0.28, armL: 46, armR: 42, elbowL: 106, elbowR: 102 }),
      withPose('receive', { head: -6, gazeY: -4, brow: 0.6, mouth: 0.38, armL: 54, armR: 50, elbowL: 126, elbowR: 122 }),
      withPose('receive', { head: -2, gazeY: 0, brow: 0.2, mouth: 0.2, armL: 24, armR: 20, elbowL: 26, elbowR: 22 }),
      withPose('rest', { head: 0, brow: 0.1, mouth: 0.1 })
    ],
    frame
  );

  const beam = range({ frame, input: [30, 62], output: [0, 1], easing: EASE_OUT });
  const beamPulse = 0.86 + 0.14 * Math.sin((frame / fps) * 2.2);
  const touch = range({ frame, input: [120, 136], output: [0, 1], easing: EASE_OUT });

  return (
    <AbsoluteFill style={{ background: 'linear-gradient(180deg, #FAF7F2 0%, #F2E8D9 62%, #EFE2CE 100%)' }}>
      <GridBackdrop color={colors.warmDark} opacity={0.05} gap={58} />
      <BreathingGlow x={30} y={10} size={900} color={colors.amber} opacity={0.2} />
      <BreathingGlow x={86} y={86} size={700} color={colors.orange} opacity={0.1} speed={0.8} />

      <Camera zoom={camZoom} x={camX} y={camY} rot={camRot} focusX={420} focusY={1100}>
        {/* Haz de luz que sale de la palabra y cae sobre el personaje. */}
        <Parallax depth={0.82}>
          <div
            style={{
              position: 'absolute',
              left: 240,
              top: 400,
              width: 760,
              height: 1200,
              opacity: beam * beamPulse,
              clipPath: 'polygon(44% 0%, 54% 0%, 88% 100%, 12% 100%)',
              background: `linear-gradient(180deg, rgba(254,165,33,0.62) 0%, rgba(254,165,33,0.22) 44%, rgba(254,165,33,0) 86%)`,
              filter: 'blur(46px)',
              WebkitMaskImage: 'linear-gradient(180deg, rgba(0,0,0,0) 0%, #000 20%, #000 100%)',
              maskImage: 'linear-gradient(180deg, rgba(0,0,0,0) 0%, #000 20%, #000 100%)',
              transform: `rotate(${2 + Math.sin((frame / fps) * 0.7) * 1.2}deg)`,
              transformOrigin: '46% 0%'
            }}
          />
        </Parallax>

        {/* Personajes de fondo, en un plano más profundo y más apagados. */}
        <Parallax depth={0.88}>
          <Actor
            k="carpinteria"
            size={470}
            x={-195}
            ground={1734}
            seed={4}
            pose={withPose('rest', {
              dim: 0.5,
              prop: false,
              headTurn: 0.35,
              ...(frame < 60 ? walkCycle(frame + 14, 0.5, 0.7) : {})
            })}
          />
          <Actor
            k="mecanica"
            size={390}
            x={250}
            ground={1640}
            seed={7}
            pose={withPose('rest', { dim: 0.58, prop: false, headTurn: 0.3, brow: 0.1 })}
          />
        </Parallax>

        {/* Sombra larga: se acorta cuando el haz se abre. */}
        <Parallax depth={0.94}>
          <div
            style={{
              position: 'absolute',
              left: 500,
              top: 1690,
              width: 520,
              height: 70,
              borderRadius: '50%',
              background: 'radial-gradient(ellipse, rgba(13,11,8,0.24) 0%, rgba(13,11,8,0) 70%)',
              transform: `rotate(-8deg) scaleX(${1 + beam * 0.25})`,
              filter: 'blur(6px)'
            }}
          />
          {/* Charco de luz en el suelo: cierra el cono del reflector */}
          <div
            style={{
              position: 'absolute',
              left: 310,
              top: 1694,
              width: 760,
              height: 130,
              borderRadius: '50%',
              background: 'radial-gradient(ellipse, rgba(254,165,33,0.42) 0%, rgba(254,165,33,0.12) 46%, rgba(254,165,33,0) 74%)',
              opacity: beam * beamPulse,
              filter: 'blur(14px)'
            }}
          />
        </Parallax>

        <Parallax depth={1.02}>
          <Actor k="gastronomia" size={820} x={190} ground={1840} seed={1} pose={{ ...rosa, prop: false }} talk={frame > 46 && frame < 96} />
        </Parallax>

      </Camera>

      {/* Titular fijo: el texto no escala con la cámara. */}
      <div style={{ position: 'absolute', top: 272, left: 64, width: 960 }}>
            <div
              style={{
                fontFamily: fonts.display,
                fontSize: 118,
                lineHeight: 0.98,
                fontWeight: weights.semibold,
                letterSpacing: -3.4,
                color: colors.warmDark
              }}
            >
              <RevealLine delay={4}>
                Dale{' '}
                <Sweep delay={0.5} width={430} color={colors.amber}>
                  <span
                    style={{
                      color: colors.orange,
                      display: 'inline-block',
                      transform: `scale(${1 + touch * 0.02})`,
                      transformOrigin: 'left center'
                    }}
                  >
                    visibilidad
                  </span>
                </Sweep>
              </RevealLine>
              <RevealLine delay={12}>
                a tu <Marker delay={20} color={colors.amber}>talento</Marker>.
              </RevealLine>
            </div>

            <div style={{ marginTop: 26 }}>
              <Caption delay={26} dark accent={colors.orange}>
                {C.craft.caption}
              </Caption>
            </div>
      </div>

      {/* El haz remata en un destello sobre la mano cuando ella lo recibe. */}
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at 62% 62%, ${colors.amberLight} 0%, rgba(254,221,87,0) 34%)`,
          opacity: touch * 0.55,
          pointerEvents: 'none'
        }}
      />

      <TopBar label={C.plate.craft} dark counter="02" delay={0.08} />
      <Vignette strength={0.3} />
      <Grain opacity={0.04} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* 03 · Registro                                                       */
/* ------------------------------------------------------------------ */

const K = 440 / CAPS.registro.width;

const ZONE_LIST = [
  { key: 'especialidades' as const, label: C.register.callouts[0] },
  { key: 'descripcion' as const, label: C.register.callouts[1] },
  { key: 'fotos' as const, label: C.register.callouts[2] }
];

export const SceneRegister: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const phoneIn = springProgress({ frame, fps, delayInFrames: 2, preset: 'calm' });
  const phoneOpacity = range({ frame, input: [2, 18], output: [0, 1] });

  const camZoom = keyframes(frame, [0, 34, 82, 106, 140], [1.0, 1.09, 1.11, 1.13, 1.02]);
  const camX = keyframes(frame, [0, 40, 140], [0, 26, 8]);
  const camY = keyframes(frame, [0, 40, 106, 140], [0, -18, -34, 0]);

  const active = frame < 30 ? 0 : frame < 58 ? 1 : frame < 88 ? 2 : 0;
  const zone = ZONAS[ZONE_LIST[active].key];

  const camila = poseTrack(
    [0, 16, 30, 44, 58, 72, 88, 104, 140],
    [
      withPose('pointRight', { armR: 118, elbowR: 22, torso: 4, headTurn: 0.55, head: -2, gazeX: 3, gazeY: -3 }),
      withPose('pointRight', { armR: 130, elbowR: 16, torso: 5, headTurn: 0.62, head: -3, gazeX: 4, gazeY: -4, y: 2 }),
      withPose('pointRight', { armR: 140, elbowR: 10, torso: 6, headTurn: 0.68, head: -4, gazeX: 5, gazeY: -5 }),
      withPose('pointRight', { armR: 134, elbowR: 13, torso: 5, headTurn: 0.62, head: -3, gazeX: 4, gazeY: -4 }),
      withPose('pointRight', { armR: 143, elbowR: 8, torso: 6, headTurn: 0.68, head: -4, gazeX: 5, gazeY: -5, y: 2 }),
      withPose('pointRight', { armR: 134, elbowR: 13, torso: 5, headTurn: 0.62, head: -3, gazeX: 4, gazeY: -4 }),
      withPose('pointRight', { armR: 145, elbowR: 6, torso: 7, headTurn: 0.7, head: -5, gazeX: 5, gazeY: -5 }),
      withPose('pointRight', { armR: 120, elbowR: 20, torso: 4, headTurn: 0.55, head: -2, gazeX: 3, gazeY: -3 }),
      withPose('rest', { torso: 3, headTurn: 0.35, head: 0 })
    ],
    frame
  );

  return (
    <AbsoluteFill style={{ background: 'linear-gradient(180deg, #FBF5EC 0%, #F6EADA 100%)' }}>
      <div
        style={{
          position: 'absolute',
          left: 0,
          top: 0,
          bottom: 0,
          width: 34,
          background: `linear-gradient(180deg, ${colors.orange} 0%, ${colors.amber} 100%)`,
          opacity: 0.92
        }}
      />
      <GridBackdrop color={colors.warmDark} opacity={0.045} gap={60} />
      <BreathingGlow x={76} y={64} size={820} color={colors.orange} opacity={0.14} />

      <Camera zoom={camZoom} x={camX} y={camY} focusX={640} focusY={1040}>
        <Parallax depth={0.9}>
          <div style={{ position: 'absolute', left: 40, top: 1220, width: 420, opacity: 0.22 }}>
            <div style={{ fontFamily: fonts.mono, fontSize: 200, fontWeight: weights.bold, color: colors.warmDark, lineHeight: 1 }}>
              +
            </div>
          </div>
        </Parallax>

        {/* Teléfono con perspectiva real */}
        <Parallax depth={1}>
          <div
            style={{
              position: 'absolute',
              left: 540,
              top: 700,
              opacity: phoneOpacity,
              transform: `translateY(${(1 - phoneIn) * 120}px) perspective(1500px) rotateY(-13deg) rotateX(3deg) rotateZ(-2.2deg)`,
              transformOrigin: '50% 0%'
            }}
          >
            <DeviceFrame
              src={CAPS.registro.file}
              crop={{ x: 0, y: 0, width: CAPS.registro.width, height: CAPS.registro.height }}
              sourceWidth={CAPS.registro.width}
              width={440}
              height={904}
              bezel={12}
              radius={42}
              glow="rgba(251,97,3,0.24)"
            >
              <div
                style={{
                  position: 'absolute',
                  left: zone.x * K,
                  top: zone.y * K,
                  width: zone.width * K,
                  height: zone.height * K,
                  border: `3px solid ${colors.orange}`,
                  borderRadius: 16,
                  boxShadow: '0 0 0 9999px rgba(13,11,8,0.36)',
                  opacity: range({ frame, input: [6, 20], output: [0, 1] })
                }}
              />
            </DeviceFrame>

          </div>
        </Parallax>

        <Parallax depth={1.06}>
          <Actor k="diseno" size={660} x={-160} ground={2000} seed={3} pose={{ ...camila, prop: false }} talk={frame > 4 && frame < 60} />
        </Parallax>

      </Camera>

      {/* Titular, indicadores y pie fijos: el texto no escala con la cámara. */}
      <div style={{ position: 'absolute', top: 276, left: 64, width: 900 }}>
            <div
              style={{
                fontFamily: fonts.display,
                fontSize: 72,
                lineHeight: 1.04,
                fontWeight: weights.semibold,
                letterSpacing: -1.9,
                color: colors.warmDark
              }}
            >
              <RevealLine delay={2}>Presenta</RevealLine>
              <RevealLine delay={7}>tus servicios</RevealLine>
              <RevealLine delay={12}>
                en <span style={{ color: colors.orange }}>Servi</span>.
              </RevealLine>
            </div>
          </div>

          <div
            style={{
              position: 'absolute',
              left: 64,
              top: 536,
              display: 'flex',
              alignItems: 'center',
              gap: 16
            }}
          >
            {ZONE_LIST.map((item, index) => {
              const enter = range({ frame, input: [16 + index * 10, 30 + index * 10], output: [0, 1], easing: EASE_OUT });
              const isActive = index === active;
              return (
                <React.Fragment key={item.key}>
                  {index > 0 ? (
                    <span style={{ width: 5, height: 5, borderRadius: 3, backgroundColor: colors.warmDark, opacity: 0.3 }} />
                  ) : null}
                  <span
                    style={{
                      fontFamily: fonts.body,
                      fontSize: 23,
                      fontWeight: weights.semibold,
                      letterSpacing: 0.2,
                      color: isActive ? colors.orange : colors.warmDark,
                      opacity: enter * (isActive ? 1 : 0.55),
                      borderBottom: isActive ? `3px solid ${colors.amber}` : '3px solid transparent',
                      paddingBottom: 3
                    }}
                  >
                    {item.label}
                  </span>
                </React.Fragment>
              );
            })}
          </div>

          <div style={{ position: 'absolute', left: 64, bottom: 118 }}>
            <Caption delay={112} dark accent={colors.orange}>
              {C.register.caption}
            </Caption>
          </div>

      <TopBar label={C.plate.register} dark counter="03" delay={0.06} />
      <Vignette strength={0.24} />
      <Grain opacity={0.038} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* 04 · Perfil                                                         */
/* ------------------------------------------------------------------ */

export const SceneProfile: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cardIn = springProgress({ frame, fps, delayInFrames: 4, preset: 'calm' });
  const camZoom = keyframes(frame, [0, 60, 142], [1.02, 1.055, 1.01]);
  const camX = keyframes(frame, [0, 142], [-8, 12]);
  const camRot = keyframes(frame, [0, 142], [-0.7, 0.7]);

  const float = Math.sin((frame / fps) * 1.05) * 7;
  const tilt = keyframes(frame, [0, 34, 142], [-14, -5, -8]);

  const sweep = (frame % 96) / 96;
  const sweepX = -40 + sweep * 140;

  const julio = poseTrack(
    [0, 20, 60, 100, 142],
    [
      withPose('pointLeft', { armL: 46, elbowL: 16, torso: 4, headTurn: -0.55, head: -3, gazeX: -4, brow: 0.3 }),
      withPose('pointLeft', { armL: 58, elbowL: 10, torso: 6, headTurn: -0.62, head: -4, gazeX: -5, brow: 0.4 }),
      withPose('pointLeft', { armL: 64, elbowL: 6, torso: 7, headTurn: -0.6, head: -2, gazeX: -5, brow: 0.2 }),
      withPose('pointLeft', { armL: 56, elbowL: 12, torso: 5, headTurn: -0.5, head: 0, gazeX: -3, brow: 0.1 }),
      withPose('pointLeft', { armL: 52, elbowL: 14, torso: 4, headTurn: -0.55, head: -1, gazeX: -4, brow: 0.2 })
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
          {/* Perfil real con inclinación en perspectiva y flotación */}
          <div
            style={{
              position: 'absolute',
              left: 60,
              top: 700 + float,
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
                border: `3px solid rgba(250,247,242,0.85)`,
                boxShadow: `0 60px 130px rgba(0,0,0,0.62), 0 0 0 12px rgba(251,97,3,0.12)`
              }}
            >
              <Img src={staticFile(CAPS.perfil.file)} style={{ display: 'block', width: 470 }} />
              {/* Barrido de luz sobre el cristal */}
              <div
                style={{
                  position: 'absolute',
                  inset: 0,
                  background: `linear-gradient(102deg, rgba(255,255,255,0) 30%, rgba(255,255,255,0.34) 48%, rgba(255,255,255,0) 62%)`,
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
                opacity: range({ frame, input: [28, 42], output: [0, 1] })
              }}
            >
              {C.profile.ringLabel}
            </div>

            {/* Línea de señalización que dibuja el vínculo con el rótulo */}
            <svg viewBox="0 0 470 966" width={470} style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}>
              <path
                d="M120 0 L120 -40 L300 -40"
                fill="none"
                stroke={colors.amber}
                strokeWidth="3"
                strokeDasharray="340"
                strokeDashoffset={340 - 340 * range({ frame, input: [34, 56], output: [0, 1], easing: EASE_OUT })}
                opacity="0.7"
              />
            </svg>
          </div>
        </Parallax>

        <Parallax depth={1.08}>
          <Actor k="carpinteria" size={620} x={560} ground={2010} seed={5} pose={{ ...julio, prop: false }} />
        </Parallax>

      </Camera>

      {/* Titular y pie fijos */}
      <div style={{ position: 'absolute', top: 268, left: 64, width: 880 }}>
            <div
              style={{
                fontFamily: fonts.display,
                fontSize: 76,
                lineHeight: 1.03,
                fontWeight: weights.semibold,
                letterSpacing: -2,
                color: colors.cream
              }}
            >
              <RevealLine delay={3}>Tu perfil también</RevealLine>
              <RevealLine delay={10}>
                <span style={{ color: colors.amber }}>podría</span>
              </RevealLine>
              <RevealLine delay={16}>aparecer aquí.</RevealLine>
            </div>
          </div>

          <div style={{ position: 'absolute', left: 64, bottom: 148 }}>
            <Caption delay={96} accent={colors.amber}>
              {C.profile.caption}
            </Caption>
          </div>

      <TopBar label={C.plate.profile} counter="04" delay={0.06} />
      <Vignette strength={0.46} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* 05 · Panel                                                          */
/* ------------------------------------------------------------------ */

export const ScenePanel: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const camZoom = keyframes(frame, [0, 46, 96, 140], [1.03, 1.07, 1.08, 1.02]);
  const camX = keyframes(frame, [0, 70, 140], [-30, 22, 52]);

  const mateo = poseTrack(
    [0, 22, 44, 66, 92, 118, 140],
    [
      withPose('rest', { x: -80, y: 10, torso: 5, headTurn: 0.35, ...walkCycle(frame, 0.5, 0.9) }),
      withPose('rest', { x: 0, y: 0, torso: 2, headTurn: 0.45 }),
      withPose('pointRight', { armR: 78, elbowR: 12, headTurn: 0.55, head: -2, gazeX: 4, brow: 0.2 }),
      withPose('pointRight', { armR: 92, elbowR: 4, headTurn: 0.62, head: -3, gazeX: 5, brow: 0.35 }),
      withPose('pointRight', { armR: 96, elbowR: 2, headTurn: 0.66, head: -2, gazeX: 5, brow: 0.2 }),
      withPose('pointRight', { armR: 84, elbowR: 10, headTurn: 0.5, head: 0, gazeX: 3, brow: 0.1 }),
      withPose('present', { armL: 26, armR: 30, elbowL: 30, elbowR: 26, headTurn: 0.35, head: 1 })
    ],
    frame
  );

  const rightIn = springProgress({ frame, fps, delayInFrames: 11, preset: 'soft' });
  const drift = Math.sin((frame / fps) * 0.9) * 4;
  return (
    <AbsoluteFill style={{ background: 'linear-gradient(180deg, #FAF7F2 0%, #F2E9DA 100%)' }}>
      <GridBackdrop color={colors.warmDark} opacity={0.05} gap={58} />
      <BreathingGlow x={26} y={70} size={860} color={colors.orange} opacity={0.16} />
      <BreathingGlow x={78} y={20} size={680} color={colors.amber} opacity={0.14} speed={0.7} />

      <Camera zoom={camZoom} x={camX} focusX={500} focusY={1120}>
        <Parallax depth={0.9}>
          {/* Plano de apoyo: la luz de los teléfonos se refleja en el suelo */}
          <div
            style={{
              position: 'absolute',
              left: 60,
              top: 1500,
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
              left: 566,
              top: 700 + drift,
              transform: `translateY(${(1 - rightIn) * 180}px) perspective(1600px) rotateY(-9deg) rotateZ(1.6deg)`,
              opacity: Math.min(1, rightIn * 1.6)
            }}
          >
            <DeviceFrame
              src={CAPS.panel.file}
              crop={{ x: 22, y: 90, width: 831, height: 1708 }}
              sourceWidth={CAPS.panel.width}
              width={384}
              height={790}
              bezel={12}
              radius={38}
              glow="rgba(251,97,3,0.22)"
            />
            {/* Sombra de contacto del dispositivo, separada del cristal */}
            <div
              style={{
                position: 'absolute',
                left: 30,
                right: 30,
                bottom: -36,
                height: 42,
                background: 'radial-gradient(ellipse, rgba(13,11,8,0.34) 0%, rgba(13,11,8,0) 72%)',
                filter: 'blur(8px)'
              }}
            />
          </div>
        </Parallax>

        <Parallax depth={1.1}>
          <Actor
            k="gasfiteria"
            size={660}
            x={-90}
            ground={1800}
            seed={2}
            pose={{ ...mateo, prop: false }}
            talk={frame > 4 && frame < 80}
          />
        </Parallax>

      </Camera>

      {/* Titular, insignia y nota fijos */}
      <div style={{ position: 'absolute', top: 278, left: 64, width: 900 }}>
            <div
              style={{
                fontFamily: fonts.display,
                fontSize: 80,
                lineHeight: 1.03,
                fontWeight: weights.semibold,
                letterSpacing: -2.1,
                color: colors.warmDark
              }}
            >
              <RevealLine delay={2}>Gestiona tus</RevealLine>
              <RevealLine delay={7}>servicios</RevealLine>
              <RevealLine delay={12}>
                desde tu <span style={{ color: colors.orange }}>panel</span>.
              </RevealLine>
            </div>
          </div>

          <div
            style={{
              position: 'absolute',
              left: 64,
              top: 590,
              width: 470,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'flex-start',
              gap: 14
            }}
          >
            <DemoBadge label={C.panel.demoBadge} delay={0.9} />
            <span
              style={{
                fontFamily: fonts.body,
                fontSize: 20,
                lineHeight: 1.35,
                color: colors.warmDark,
                opacity: range({ frame, input: [26, 40], output: [0, 0.62] })
              }}
            >
              {C.panel.demoNote}
            </span>
          </div>

      <TopBar label={C.plate.panel} dark counter="05" delay={0.06} />
      <Vignette strength={0.26} />
      <Grain opacity={0.038} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* 06 · Cierre                                                         */
/* ------------------------------------------------------------------ */

export const SceneEnd: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cta = springProgress({ frame, fps, delayInFrames: 44, preset: 'snappy' });
  const rule = range({ frame, input: [64, 86], output: [0, 1], easing: EASE_OUT });
  const glow = 0.18 + Math.sin((frame / fps) * 1.05) * 0.03;

  const camZoom = keyframes(frame, [0, 60, 160], [1.03, 1.02, 1.0]);
  const camY = keyframes(frame, [0, 160], [10, 0]);

  const rosa = poseTrack(
    [0, 10, 22, 34, 48, 70, 160],
    [
      withPose('rest', { y: 70, torso: 4, headTurn: 0.25 }),
      withPose('rest', { y: -14, torso: -2, headTurn: 0.3 }),
      withPose('rest', { y: 6, torso: 2 }),
      withPose('rest', { y: 0, torso: 0 }),
      withPose('receive', { armL: 52, armR: 48, head: -2, brow: 0.3, mouth: 0.2 }),
      withPose('receive', { armL: 44, armR: 40, head: 0, brow: 0.15, mouth: 0.12 }),
      withPose('receive', { armL: 26, armR: 24, head: 0 })
    ],
    frame
  );

  const mateo = poseTrack(
    [0, 16, 30, 44, 58, 76, 96, 120, 160],
    [
      withPose('rest', { y: 80, torso: 5 }),
      withPose('rest', { y: -16, torso: -3 }),
      withPose('rest', { y: 8, torso: 3 }),
      withPose('rest', { y: 0, torso: 0 }),
      withPose('wave', { armR: 140, elbowR: 8, head: -3, brow: 0.6, mouth: 0.25, headTurn: 0.15 }),
      withPose('wave', { armR: 144, elbowR: 12, head: -2, brow: 0.5, mouth: 0.2 }),
      withPose('wave', { armR: 136, elbowR: 6, head: 0, brow: 0.3 }),
      withPose('wave', { armR: 141, elbowR: 10, brow: 0.4 }),
      withPose('present', { armL: 24, armR: 26, elbowL: 30, elbowR: 28, brow: 0.1 })
    ],
    frame
  );

  const camila = poseTrack(
    [0, 20, 36, 52, 80, 160],
    [
      withPose('rest', { y: 60, torso: 4, headTurn: -0.2 }),
      withPose('rest', { y: -10, torso: -2 }),
      withPose('rest', { y: 4, torso: 1 }),
      withPose('rest', { y: 0, torso: 0, headTurn: -0.1 }),
      withPose('present', { head: -2, brow: 0.25, mouth: 0.15 }),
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
          background: `radial-gradient(circle at 50% 38%, rgba(251,97,3,${glow}) 0%, rgba(250,247,242,0) 60%)`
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
          <Actor k="diseno" size={470} x={310} ground={1830} seed={9} pose={{ ...camila, dim: 0.08, prop: false }} />
        </Parallax>

        <Parallax depth={1.04}>
          <Actor k="gastronomia" size={520} x={60} ground={1840} seed={1} pose={{ ...rosa, prop: false }} talk={frame > 44 && frame < 74} />
          <Actor k="gasfiteria" size={545} x={480} ground={1860} seed={2} pose={{ ...mateo, prop: false }} talk={frame > 44 && frame < 74} />
        </Parallax>

        <Parallax depth={1}>
          <div style={{ position: 'absolute', top: 206, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
            <Logo width={230} delayInSeconds={0.06} />
          </div>

          <div
            style={{
              position: 'absolute',
              top: 424,
              left: 0,
              right: 0,
              textAlign: 'center',
              fontFamily: fonts.display,
              fontSize: 100,
              lineHeight: 1.0,
              fontWeight: weights.semibold,
              letterSpacing: -3,
              color: colors.warmDark
            }}
          >
            <RevealLine delay={6}>{C.end.headline[0]}</RevealLine>
            <RevealLine delay={12}>{C.end.headline[1]}</RevealLine>
            <RevealLine delay={18}>
              <span style={{ color: colors.orange }}>{C.end.headline[2]}</span>
            </RevealLine>
          </div>

          <div
            style={{
              position: 'absolute',
              top: 800,
              left: 0,
              right: 0,
              display: 'flex',
              justifyContent: 'center',
              zIndex: 3
            }}
          >
            <div
              style={{
                padding: '28px 60px',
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
                  fontSize: 42,
                  fontWeight: weights.bold,
                  letterSpacing: 0.3,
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
              top: 930,
              left: 0,
              right: 0,
              textAlign: 'center',
              opacity: range({ frame, input: [56, 72], output: [0, 0.78] })
            }}
          >
            <span style={{ fontFamily: fonts.body, fontSize: 28, letterSpacing: 0.6, color: colors.warmDark }}>{C.end.store}</span>
          </div>

          <div
            style={{
              position: 'absolute',
              top: 1006,
              left: 0,
              right: 0,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: 22,
              opacity: range({ frame, input: [70, 88], output: [0, 1] })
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
              {C.end.brandLine}
            </span>
            <div style={{ width: 54, height: 1, backgroundColor: colors.warmDark, opacity: 0.24 * rule }} />
          </div>
        </Parallax>
      </Camera>

      {/* Barrido de luz final sobre el grupo */}
      <AbsoluteFill
        style={{
          background: `linear-gradient(104deg, rgba(255,255,255,0) 38%, rgba(255,255,255,0.5) 50%, rgba(255,255,255,0) 62%)`,
          transform: `translateX(${-60 + range({ frame, input: [30, 96], output: [0, 140] })}%)`,
          mixBlendMode: 'screen',
          pointerEvents: 'none'
        }}
      />
      <Vignette strength={0.22} />
      <Grain opacity={0.036} />
    </AbsoluteFill>
  );
};

export { ActReveal };
export const SCENE_WIDTH = W;
