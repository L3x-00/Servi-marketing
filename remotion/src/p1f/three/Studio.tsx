import React, { useMemo } from 'react';
import * as THREE from 'three';

/**
 * Set del piloto 3D: taller de gasfiterÃ­a domÃ©stico, con banco de trabajo,
 * balÃ³n de gas, cubeta y tuberÃ­as. Todo es geometrÃ­a procedural; no hay
 * texturas externas ni HDRI, asÃ­ que no hay licencias de terceros de por medio.
 *
 * El fondo es un ciclorama: un cilindro abierto que envuelve la escena y una
 * niebla cÃ¡lida que funde el piso con la pared. AsÃ­ no aparece la lÃ­nea dura
 * del horizonte que delata un decorado plano.
 */

const radial = (inner: string, outer: string, size = 256) => {
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');
  if (ctx) {
    const gradient = ctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
    gradient.addColorStop(0, inner);
    gradient.addColorStop(1, outer);
    ctx.fillStyle = gradient;
    ctx.fillRect(0, 0, size, size);
  }
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  return texture;
};

const vertical = (stops: Array<[number, string]>) => {
  const canvas = document.createElement('canvas');
  canvas.width = 4;
  canvas.height = 512;
  const ctx = canvas.getContext('2d');
  if (ctx) {
    const gradient = ctx.createLinearGradient(0, 0, 0, 512);
    stops.forEach(([offset, color]) => gradient.addColorStop(offset, color));
    ctx.fillStyle = gradient;
    ctx.fillRect(0, 0, 4, 512);
  }
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  return texture;
};

const ContactShadow: React.FC<{ x: number; z: number; scale?: number; opacity?: number }> = ({
  x,
  z,
  scale = 1,
  opacity = 0.5
}) => {
  const texture = useMemo(() => radial('rgba(48,28,14,0.8)', 'rgba(48,28,14,0)', 256), []);
  return (
    <mesh position={[x, 0.008, z]} rotation={[-Math.PI / 2, 0, 0]} scale={[scale, scale * 1.3, 1]}>
      <planeGeometry args={[1.5, 1.5]} />
      <meshBasicMaterial map={texture} transparent opacity={opacity} depthWrite={false} />
    </mesh>
  );
};

/** Ciclorama: cilindro abierto visto desde dentro. */
const Cyclorama: React.FC = () => {
  const wall = useMemo(
    () =>
      vertical([
        [0, '#E7C79C'],
        [0.34, '#F3DDBC'],
        [0.72, '#F9EDD9'],
        [1, '#FBF2E3']
      ]),
    []
  );
  return (
    <mesh position={[0, 3.4, 0]}>
      <cylinderGeometry args={[7, 7, 9, 48, 1, true]} />
      <meshBasicMaterial map={wall} side={THREE.BackSide} toneMapped={false} />
    </mesh>
  );
};

const Bench: React.FC = () => (
  <group position={[0.74, 0, -1.35]} rotation={[0, -0.16, 0]}>
    {/* Tablero */}
    <mesh castShadow receiveShadow position={[0, 0.56, 0]}>
      <boxGeometry args={[1.0, 0.07, 0.55]} />
      <meshStandardMaterial color="#AE7A4A" roughness={0.74} />
    </mesh>
    {/* Canto frontal */}
    <mesh position={[0, 0.53, 0.276]}>
      <boxGeometry args={[1.0, 0.05, 0.012]} />
      <meshStandardMaterial color="#8F6238" roughness={0.78} />
    </mesh>
    {/* Patas */}
    {[-0.42, 0.42].map((x) =>
      [-0.2, 0.2].map((z) => (
        <mesh key={`${x}-${z}`} castShadow position={[x, 0.27, z]}>
          <boxGeometry args={[0.06, 0.54, 0.06]} />
          <meshStandardMaterial color="#7C5232" roughness={0.82} />
        </mesh>
      ))
    )}
    {/* CajÃ³n de herramientas */}
    <group position={[-0.22, 0.645, 0.02]}>
      <mesh castShadow>
        <boxGeometry args={[0.34, 0.1, 0.2]} />
        <meshStandardMaterial color="#B23B2C" roughness={0.55} metalness={0.2} />
      </mesh>
      <mesh position={[0, 0.052, 0]}>
        <boxGeometry args={[0.3, 0.012, 0.16]} />
        <meshStandardMaterial color="#7E2A20" roughness={0.6} />
      </mesh>
      <mesh position={[0, 0.068, 0]}>
        <boxGeometry args={[0.11, 0.018, 0.028]} />
        <meshStandardMaterial color="#C9C2B8" roughness={0.35} metalness={0.7} />
      </mesh>
    </group>
    {/* Cubeta */}
    <group position={[0.3, 0.595, 0.02]}>
      <mesh castShadow position={[0, 0.1, 0]}>
        <cylinderGeometry args={[0.13, 0.105, 0.2, 24, 1, true]} />
        <meshStandardMaterial color="#5E7C8E" roughness={0.42} metalness={0.55} side={THREE.DoubleSide} />
      </mesh>
      <mesh position={[0, 0.005, 0]}>
        <cylinderGeometry args={[0.105, 0.105, 0.016, 24]} />
        <meshStandardMaterial color="#4E6A7A" roughness={0.5} metalness={0.45} />
      </mesh>
      <mesh position={[0, 0.2, 0]} rotation={[Math.PI / 2, 0, 0]}>
        <torusGeometry args={[0.13, 0.009, 8, 24, Math.PI]} />
        <meshStandardMaterial color="#3E4C56" roughness={0.4} metalness={0.6} />
      </mesh>
    </group>
    {/* TuberÃ­as apoyadas */}
    {[0, 1, 2].map((index) => (
      <mesh
        key={index}
        castShadow
        position={[-0.38 + index * 0.085, 0.615, 0.02]}
        rotation={[Math.PI / 2, 0, 0.08 + index * 0.05]}
      >
        <cylinderGeometry args={[0.026, 0.026, 0.46, 16]} />
        <meshStandardMaterial
          color={index === 1 ? '#B87333' : '#C08252'}
          roughness={0.34}
          metalness={0.78}
        />
      </mesh>
    ))}
  </group>
);

/** BalÃ³n de gas domÃ©stico: contexto local inmediato, sin texto de marca. */
const GasCylinder: React.FC = () => (
  <group position={[-0.66, 0, -0.72]} rotation={[0, 0.22, 0]}>
    <mesh castShadow position={[0, 0.3, 0]}>
      <cylinderGeometry args={[0.145, 0.145, 0.56, 28]} />
      <meshStandardMaterial color="#C9762A" roughness={0.52} metalness={0.35} />
    </mesh>
    <mesh castShadow position={[0, 0.585, 0]} scale={[1, 0.55, 1]}>
      <sphereGeometry args={[0.145, 28, 16, 0, Math.PI * 2, 0, Math.PI * 0.5]} />
      <meshStandardMaterial color="#C9762A" roughness={0.52} metalness={0.35} />
    </mesh>
    <mesh position={[0, 0.02, 0]}>
      <cylinderGeometry args={[0.15, 0.15, 0.04, 28]} />
      <meshStandardMaterial color="#8A4F1C" roughness={0.6} metalness={0.3} />
    </mesh>
    <mesh castShadow position={[0, 0.645, 0]}>
      <cylinderGeometry args={[0.032, 0.038, 0.07, 16]} />
      <meshStandardMaterial color="#B9A88F" roughness={0.4} metalness={0.75} />
    </mesh>
    <mesh castShadow position={[0, 0.685, 0]} rotation={[Math.PI / 2, 0, 0]}>
      <torusGeometry args={[0.045, 0.01, 8, 18, Math.PI]} />
      <meshStandardMaterial color="#8E7C64" roughness={0.45} metalness={0.7} />
    </mesh>
    <mesh position={[0, 0.2, 0]}>
      <cylinderGeometry args={[0.1475, 0.1475, 0.03, 28]} />
      <meshStandardMaterial color="#A85E1F" roughness={0.55} metalness={0.3} />
    </mesh>
  </group>
);

export const StudioLights: React.FC = () => (
  <>
    <ambientLight intensity={0.38} color="#F8E9D4" />
    <directionalLight
      position={[-2.5, 3.5, 2.8]}
      intensity={2.5}
      color="#FFEEDB"
      castShadow
      shadow-mapSize-width={2048}
      shadow-mapSize-height={2048}
      shadow-camera-near={0.5}
      shadow-camera-far={14}
      shadow-camera-left={-2.2}
      shadow-camera-right={2.2}
      shadow-camera-top={2.6}
      shadow-camera-bottom={-0.6}
      shadow-bias={-0.00035}
      shadow-normalBias={0.02}
    />
    <directionalLight position={[2.7, 1.9, 2.2]} intensity={0.55} color="#FFD9B2" />
    <directionalLight position={[0.7, 2.7, -3.1]} intensity={2.2} color="#FFB878" />
    <pointLight position={[0.15, 1.55, 2.6]} intensity={3.2} distance={5.5} decay={2} color="#FFE7CD" />
  </>
);

export const Studio: React.FC = () => (
  <>
    <fog attach="fog" args={['#F6E4C8', 4.6, 11]} />
    <Cyclorama />
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
      <planeGeometry args={[30, 30]} />
      <meshStandardMaterial color="#E4C59C" roughness={0.93} metalness={0.02} />
    </mesh>
    <ContactShadow x={-0.02} z={0.02} scale={1.2} opacity={0.5} />
    <ContactShadow x={-1.16} z={-0.16} scale={0.5} opacity={0.4} />
    <Bench />
    <GasCylinder />
  </>
);

