import React from 'react';
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import { ThreeCanvas } from '@remotion/three';
import { useThree } from '@react-three/fiber';
import { Plumber, POSE3D, type Pose3D } from './three/Plumber';
import { Studio, StudioLights } from './three/Studio';
import { blinkAt, breathAt, poseAt, type PoseKey } from './three/pose';

/**
 * Piloto 3D — gasfitero de Huancayo.
 *
 * Objetivo de esta pieza: decidir si el nivel de modelado, articulación,
 * materiales e iluminación alcanza para producirlo en serie. No es una escena
 * publicitaria: es una prueba de calidad de 5 segundos, sin texto de campaña.
 *
 * Restricciones cumplidas:
 * - geometría procedural propia, sin GLB ni texturas de terceros;
 * - animación derivada del frame, sin `useFrame` ni azar;
 * - el teléfono se muestra con pantalla apagada: no se inventa interfaz.
 */

export const PILOTO_DURATION = 150; // 5 s a 30 fps

/** Las botas apoyan en y = 0; la respiración aporta milímetros, no flotación. */
const GROUND = 0;

const KEYS: PoseKey[] = [
  { at: 0, pose: { ...POSE3D.idle, smile: 0.32, head: 0.02 } },
  { at: 16, pose: { ...POSE3D.idle, smile: 0.38, head: 0.01 } },
  { at: 34, pose: { ...POSE3D.greet } },
  { at: 54, pose: { ...POSE3D.greet, smile: 0.95 } },
  { at: 64, pose: { ...POSE3D.holdPhone } },
  { at: 100, pose: { ...POSE3D.holdPhone, head: 0.06, headYaw: -0.12 } },
  { at: 118, pose: { ...POSE3D.holdPhone, head: 0.1, headYaw: -0.06 } },
  { at: 134, pose: { ...POSE3D.lookUp } },
  { at: 150, pose: { ...POSE3D.lookUp, smile: 0.85 } }
];

const Camera: React.FC = () => {
  const frame = useCurrentFrame();
  const { camera } = useThree();
  const curve = Easing.bezier(0.4, 0, 0.2, 1);
  const x = interpolate(frame, [0, 45, 95, 150], [0.24, 0.07, -0.05, -0.12], {
    easing: curve,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp'
  });
  const y = interpolate(frame, [0, 70, 150], [0.96, 1.02, 1.05], {
    easing: curve,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp'
  });
  const z = interpolate(frame, [0, 90, 150], [3.85, 3.6, 3.5], {
    easing: curve,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp'
  });
  camera.position.set(x, y, z);
  camera.lookAt(-0.12, 0.98, 0);
  return null;
};

const Vignette: React.FC = () => (
  <AbsoluteFill
    style={{
      pointerEvents: 'none',
      background:
        'radial-gradient(120% 80% at 50% 42%, rgba(0,0,0,0) 42%, rgba(58,32,12,0.16) 78%, rgba(42,22,8,0.34) 100%)'
    }}
  />
);

export const PilotoGasfitero: React.FC<{ showSlate?: boolean }> = ({ showSlate = true }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const base = poseAt(frame, KEYS);
  const blink = blinkAt(frame, [14, 56, 92, 122], 5);
  /** Saludo: la mano oscila entre los frames 34 y 54. */
  const wave = frame >= 34 && frame <= 54 ? Math.sin(((frame - 34) / 20) * Math.PI * 2.1) : 0;
  const handR = base.handRotR ?? [0, 0, 0];

  const pose: Pose3D = {
    ...base,
    y: GROUND + breathAt(frame, fps),
    blink,
    handRotR: [handR[0], handR[1], handR[2] + wave * 0.45],
    headYaw: (base.headYaw ?? 0) + wave * 0.03
  };

  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#F3E3CA'
      }}
    >
      <ThreeCanvas
        width={1080}
        height={1920}
        camera={{ fov: 36, near: 0.1, far: 60 }}
        shadows
        gl={{ antialias: true, alpha: false }}
        style={{ width: 1080, height: 1920 }}
      >
        <color attach="background" args={['#F6E7CE']} />
        <StudioLights />
        <Studio />
        <Plumber pose={pose} />
        <Camera />
      </ThreeCanvas>

      <Vignette />

      {showSlate ? (
        <div
          style={{
            position: 'absolute',
            left: 56,
            bottom: 64,
            fontFamily: 'Inter, system-ui, sans-serif',
            fontSize: 22,
            letterSpacing: 3,
            textTransform: 'uppercase',
            color: 'rgba(70,44,22,0.55)'
          }}
        >
          Piloto 3D · fase 4.6 · uso interno
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
