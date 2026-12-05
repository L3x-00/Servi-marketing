import React from 'react';
import * as THREE from 'three';

/**
 * Personaje 3D piloto del sistema P1-F: gasfitero estilizado, articulado por
 * grupos anidados (no es un GLB importado: es geometrÃ­a procedural, asÃ­ que
 * no depende de licencias de terceros ni de binarios externos).
 *
 * Convenciones:
 * - El personaje mira hacia +Z (la cÃ¡mara estÃ¡ en +Z).
 * - Y es arriba. Las suelas apoyan en y = 0.
 * - Los Ã¡ngulos se expresan en radianes en el tipo `Pose3D`.
 * - Todo el movimiento llega por props desde `useCurrentFrame()`: no hay
 *   estado, `useFrame` ni aleatoriedad. El render es determinista.
 *
 * Proporciones: 1,80 m, 5,5 cabezas. Cada extremidad es un cono truncado con
 * una esfera en la articulaciÃ³n: asÃ­ el codo y la rodilla no muestran costura.
 * El peto, el bolsillo y la correa son piezas con volumen y borde suave, no
 * lÃ¡minas pegadas al torso.
 */

export type Pose3D = {
  x?: number;
  y?: number;
  z?: number;
  yaw?: number;
  lean?: number;
  roll?: number;
  head?: number;
  headYaw?: number;
  headTilt?: number;
  /** AbducciÃ³n del brazo: 0 = colgando, 1.57 = horizontal, 3.0 = arriba. */
  armL?: number;
  armR?: number;
  /** Balanceo del brazo hacia adelante (positivo = hacia la cÃ¡mara). */
  armFwdL?: number;
  armFwdR?: number;
  /** FlexiÃ³n del codo (positivo = antebrazo hacia adelante). */
  elbowL?: number;
  elbowR?: number;
  wristL?: number;
  wristR?: number;
  /** Piernas: positivo = rodilla hacia adelante. */
  legL?: number;
  legR?: number;
  kneeL?: number;
  kneeR?: number;
  smile?: number;
  brow?: number;
  blink?: number;
  gazeX?: number;
  gazeY?: number;
  /** 0 = puÃ±o, 1 = mano abierta. */
  openL?: number;
  openR?: number;
  /** RotaciÃ³n extra de la muÃ±eca en radianes: permite girar el objeto que sostiene. */
  handRotL?: [number, number, number];
  handRotR?: [number, number, number];
};

export const POSE3D: Record<'idle' | 'greet' | 'holdPhone' | 'present' | 'lookUp' | 'listen', Pose3D> = {
  idle: { armL: 0.14, armR: 0.14, elbowL: 0.22, elbowR: 0.22, openL: 0.28, openR: 0.28, smile: 0.35 },
  greet: {
    armR: 2.62,
    armFwdR: 0.4,
    elbowR: 1.15,
    wristR: 0.1,
    openR: 0.95,
    armL: 0.14,
    elbowL: 0.2,
    openL: 0.28,
    smile: 0.9,
    brow: 0.55,
    head: -0.03,
    headYaw: 0.08
  },
  holdPhone: {
    armL: 0.34,
    armFwdL: 0.35,
    elbowL: 1.45,
    wristL: -0.28,
    handRotL: [1.4, 0, 0],
    openL: 0.1,
    armR: 0.16,
    elbowR: 0.3,
    smile: 0.55,
    head: 0.16,
    headYaw: -0.05,
    gazeY: -0.6
  },
  present: {
    armL: 0.5,
    armFwdL: 0.62,
    elbowL: 1.5,
    wristL: -0.08,
    openL: 0.12,
    armR: 0.28,
    elbowR: 0.3,
    smile: 0.62,
    head: 0.06,
    headYaw: 0.03
  },
  /** Mismo gesto de sostener el telÃ©fono, pero levanta la vista a cÃ¡mara. */
  lookUp: {
    armL: 0.34,
    armFwdL: 0.35,
    elbowL: 1.45,
    wristL: -0.28,
    handRotL: [1.4, 0, 0],
    openL: 0.1,
    armR: 0.16,
    elbowR: 0.3,
    smile: 0.75,
    head: -0.02,
    headYaw: 0.02
  },
  listen: { armL: 0.18, armR: 0.16, elbowL: 0.28, elbowR: 0.24, smile: 0.28, head: 0.04, headYaw: 0.14 }
};

const SKIN = '#C4814F';
const SHIRT = '#6E8CA8';
const SHIRT_DARK = '#5A7691';
const OVERALL = '#33506E';
const OVERALL_DARK = '#29435E';
const POCKET = '#2E4A68';
const CAP = '#3E6288';
const CAP_DARK = '#31506F';
const HAIR = '#2E241D';
const BOOT = '#3A2E24';
const BOOT_DARK = '#241C15';
const BELT = '#8A5F38';
const LEATHER = '#9A6C3E';
const METAL = '#C2CAD2';
const METAL_DARK = '#8E99A3';

const deg = (value: number) => (value * Math.PI) / 180;

/** Rounded rect extruido: piezas de tela con canto suave, sin aristas de sierra. */
const panelGeometry = (width: number, height: number, radius: number, depth: number, bevel: number) => {
  const shape = new THREE.Shape();
  const left = -width / 2;
  const bottom = -height / 2;
  const right = width / 2;
  const top = height / 2;
  shape.moveTo(left + radius, bottom);
  shape.lineTo(right - radius, bottom);
  shape.quadraticCurveTo(right, bottom, right, bottom + radius);
  shape.lineTo(right, top - radius);
  shape.quadraticCurveTo(right, top, right - radius, top);
  shape.lineTo(left + radius, top);
  shape.quadraticCurveTo(left, top, left, top - radius);
  shape.lineTo(left, bottom + radius);
  shape.quadraticCurveTo(left, bottom, left + radius, bottom);
  const geometry = new THREE.ExtrudeGeometry(shape, {
    depth,
    bevelEnabled: true,
    bevelSize: bevel,
    bevelThickness: bevel,
    bevelSegments: 3,
    curveSegments: 14
  });
  geometry.translate(0, 0, -depth / 2);
  geometry.computeVertexNormals();
  return geometry;
};

/**
 * GeometrÃ­a compartida. Se construye una sola vez por bundle: son piezas que
 * no cambian con la pose y reconstruirlas por frame serÃ­a trabajo inÃºtil.
 */
const TORSO_GEOMETRY = new THREE.LatheGeometry(
  [
    new THREE.Vector2(0.156, 0),
    new THREE.Vector2(0.19, 0.05),
    new THREE.Vector2(0.201, 0.14),
    new THREE.Vector2(0.206, 0.26),
    new THREE.Vector2(0.209, 0.36),
    new THREE.Vector2(0.196, 0.45),
    new THREE.Vector2(0.148, 0.505),
    new THREE.Vector2(0.075, 0.535),
    new THREE.Vector2(0.02, 0.545)
  ],
  40
);

/** Peto: casquete del mismo perfil del torso, 4 mm por fuera, del cinturÃ³n al pecho. */
const BIB_GEOMETRY = new THREE.LatheGeometry(
  [
    new THREE.Vector2(0.1948, 0.063),
    new THREE.Vector2(0.1986, 0.12),
    new THREE.Vector2(0.2068, 0.18),
    new THREE.Vector2(0.2096, 0.24),
    new THREE.Vector2(0.2114, 0.3),
    new THREE.Vector2(0.2132, 0.36),
    new THREE.Vector2(0.2076, 0.4)
  ],
  26,
  -0.5,
  1.0
);

const POCKET_GEOMETRY = new THREE.LatheGeometry(
  [
    new THREE.Vector2(0.2196, 0.262),
    new THREE.Vector2(0.2202, 0.3),
    new THREE.Vector2(0.2196, 0.338)
  ],
  20,
  -0.26,
  0.52
);

const BRIM_GEOMETRY = panelGeometry(0.255, 0.125, 0.05, 0.012, 0.004);

/** Extremidad cÃ³nica: arranca en el pivote y crece hacia -Y. */
const Limb: React.FC<{
  top: number;
  bottom: number;
  length: number;
  color: string;
  roughness?: number;
  metalness?: number;
  segments?: number;
}> = ({ top, bottom, length, color, roughness = 0.72, metalness = 0.03, segments = 22 }) => (
  <mesh castShadow receiveShadow position={[0, -length / 2, 0]}>
    <cylinderGeometry args={[top, bottom, length, segments, 1, false]} />
    <meshStandardMaterial color={color} roughness={roughness} metalness={metalness} />
  </mesh>
);

const Joint: React.FC<{ radius: number; color: string; roughness?: number; position?: [number, number, number] }> = ({
  radius,
  color,
  roughness = 0.72,
  position
}) => (
  <mesh castShadow receiveShadow position={position} scale={[1, 0.94, 1]}>
    <sphereGeometry args={[radius, 20, 16]} />
    <meshStandardMaterial color={color} roughness={roughness} />
  </mesh>
);

/** Mano con cuatro dedos y pulgar, en bloque. */
const Hand: React.FC<{ side: 1 | -1; open: number; skin?: string }> = ({ side, open, skin = SKIN }) => {
  const curl = -0.4 - (1 - open) * 0.95;
  return (
    <group>
      <mesh castShadow position={[0, -0.04, 0.002]} scale={[1, 1.1, 0.62]}>
        <sphereGeometry args={[0.046, 20, 16]} />
        <meshStandardMaterial color={skin} roughness={0.58} />
      </mesh>
      <group position={[0, -0.08, 0.012]} rotation={[curl, 0, 0]}>
        {[-1.5, -0.5, 0.5, 1.5].map((slot) => (
          <mesh key={slot} castShadow position={[slot * 0.0175, -0.025, 0]} rotation={[slot * 0.03, 0, 0]}>
            <capsuleGeometry args={[0.0115, 0.05, 6, 10]} />
            <meshStandardMaterial color={skin} roughness={0.6} />
          </mesh>
        ))}
      </group>
      <mesh castShadow position={[side * -0.042, -0.032, 0.024]} rotation={[deg(-26), 0, deg(side * 44)]}>
        <capsuleGeometry args={[0.0135, 0.04, 6, 10]} />
        <meshStandardMaterial color={skin} roughness={0.6} />
      </mesh>
    </group>
  );
};

/** Llave Stillson simplificada: se cuelga del cinturÃ³n, no va en la mano. */
const Wrench: React.FC = () => (
  <group rotation={[0, 0, deg(12)]}>
    <mesh castShadow position={[0, -0.06, 0]}>
      <cylinderGeometry args={[0.013, 0.015, 0.24, 12]} />
      <meshStandardMaterial color={METAL} roughness={0.42} metalness={0.75} />
    </mesh>
    <mesh castShadow position={[0, 0.075, 0.004]} rotation={[0, 0, deg(-6)]}>
      <boxGeometry args={[0.03, 0.07, 0.038]} />
      <meshStandardMaterial color={METAL_DARK} roughness={0.5} metalness={0.65} />
    </mesh>
    <mesh castShadow position={[0.033, 0.108, 0.004]} rotation={[0, 0, deg(14)]}>
      <boxGeometry args={[0.024, 0.055, 0.034]} />
      <meshStandardMaterial color={METAL} roughness={0.48} metalness={0.7} />
    </mesh>
    <mesh castShadow position={[0, -0.005, 0.004]}>
      <cylinderGeometry args={[0.024, 0.024, 0.028, 14]} />
      <meshStandardMaterial color="#5A6470" roughness={0.6} metalness={0.5} />
    </mesh>
  </group>
);

/** TelÃ©fono con la pantalla apagada: no se inventa ninguna interfaz. */
const Phone: React.FC = () => (
  <group position={[0, -0.05, 0.036]} rotation={[deg(-12), deg(4), deg(6)]}>
    <mesh castShadow>
      <boxGeometry args={[0.082, 0.16, 0.011]} />
      <meshStandardMaterial color="#2B2F36" roughness={0.32} metalness={0.42} />
    </mesh>
    <mesh position={[0, 0, 0.0065]}>
      <planeGeometry args={[0.07, 0.144]} />
      <meshStandardMaterial color="#1B2026" roughness={0.16} metalness={0.2} />
    </mesh>
    <mesh position={[0, 0.006, 0.0078]} rotation={[0, 0, deg(-18)]}>
      <planeGeometry args={[0.046, 0.0022]} />
      <meshStandardMaterial color="#FB6103" emissive="#FB6103" emissiveIntensity={0.45} roughness={0.4} />
    </mesh>
    {/* MÃ³dulo de cÃ¡mara en la cara trasera: ayuda a leer el objeto como telÃ©fono */}
    <mesh position={[-0.022, 0.052, -0.0075]} rotation={[Math.PI / 2, 0, 0]}>
      <cylinderGeometry args={[0.011, 0.011, 0.004, 16]} />
      <meshStandardMaterial color="#15181C" roughness={0.35} metalness={0.5} />
    </mesh>
    <mesh position={[-0.022, 0.086, -0.0075]} rotation={[Math.PI / 2, 0, 0]}>
      <cylinderGeometry args={[0.011, 0.011, 0.004, 16]} />
      <meshStandardMaterial color="#15181C" roughness={0.35} metalness={0.5} />
    </mesh>
  </group>
);

/**
 * Cabeza: crÃ¡neo, mandÃ­bula, ojos, cejas, nariz, boca y gorra.
 * La boca es el arco inferior de un torus, por eso sonrÃ­e. La gorra se apoya
 * por encima de las cejas, con la visera hacia adelante.
 */
const Head: React.FC<{
  turn: number;
  tilt: number;
  nod: number;
  smile: number;
  brow: number;
  blink: number;
  gazeX: number;
  gazeY: number;
}> = ({ turn, tilt, nod, smile, brow, blink, gazeX, gazeY }) => {
  const eyeOpen = 1 - blink * 0.95;
  const browLift = brow * 0.012;
  const mouthWidth = 1 + smile * 0.12;
  return (
    <group rotation={[nod, turn, tilt]}>
      {/* CrÃ¡neo */}
      <mesh castShadow scale={[1, 1.05, 0.97]}>
        <sphereGeometry args={[0.163, 32, 24]} />
        <meshStandardMaterial color={SKIN} roughness={0.55} />
      </mesh>
      {/* MandÃ­bula y mentÃ³n */}
      <mesh castShadow position={[0, -0.075, 0.03]} scale={[0.79, 0.62, 0.83]}>
        <sphereGeometry args={[0.142, 24, 18]} />
        <meshStandardMaterial color={SKIN} roughness={0.57} />
      </mesh>
      {/* PÃ³mulos: mismo tono, apenas un volumen suave */}
      {[-1, 1].map((side) => (
        <mesh key={`cheek-${side}`} position={[side * 0.09, -0.028, 0.098]} scale={[1, 0.62, 0.42]}>
          <sphereGeometry args={[0.03, 14, 12]} />
          <meshStandardMaterial color={SKIN} roughness={0.58} />
        </mesh>
      ))}

      {/* Orejas */}
      {[-1, 1].map((side) => (
        <mesh key={`ear-${side}`} castShadow position={[side * 0.158, 0.0, -0.004]} scale={[0.44, 1, 0.7]}>
          <sphereGeometry args={[0.032, 16, 12]} />
          <meshStandardMaterial color={SKIN} roughness={0.6} />
        </mesh>
      ))}

      {/* Ojos */}
      <group position={[gazeX * 0.004, gazeY * 0.003, 0]}>
        {[-1, 1].map((side) => (
          <group key={`eye-${side}`} position={[side * 0.059, 0.014, 0.126]}>
            <mesh scale={[1, eyeOpen, 0.55]}>
              <sphereGeometry args={[0.034, 20, 16]} />
              <meshStandardMaterial color="#F8F2E8" roughness={0.3} />
            </mesh>
            <mesh position={[side * gazeX * 0.003, gazeY * 0.003, 0.021]} scale={[1, eyeOpen, 0.5]}>
              <sphereGeometry args={[0.0192, 18, 14]} />
              <meshStandardMaterial color="#6B4526" roughness={0.34} />
            </mesh>
            <mesh position={[side * gazeX * 0.003, gazeY * 0.003, 0.028]} scale={[1, eyeOpen, 0.5]}>
              <sphereGeometry args={[0.0105, 14, 12]} />
              <meshStandardMaterial color="#171010" roughness={0.3} />
            </mesh>
            <mesh position={[side * 0.006, 0.009, 0.0305]} scale={[1, eyeOpen, 0.5]}>
              <sphereGeometry args={[0.0034, 10, 8]} />
              <meshStandardMaterial color="#FFFFFF" roughness={0.2} />
            </mesh>
            {/* LÃ­nea de pestaÃ±as: da definiciÃ³n y tapa el corte al parpadear */}
            <mesh position={[0, 0.026 * eyeOpen, 0.006]} rotation={[0, 0, 0]}>
              <torusGeometry args={[0.032, 0.0035, 6, 16, Math.PI * 0.95]} />
              <meshStandardMaterial color="#2A1C14" roughness={0.8} />
            </mesh>
          </group>
        ))}
      </group>

      {/* Cejas: horizontales, con la inclinaciÃ³n justa para no parecer enfadado */}
      {[-1, 1].map((side) => (
        <mesh
          key={`brow-${side}`}
          castShadow
          position={[side * 0.062, 0.072 + browLift, 0.132]}
          rotation={[0, 0, Math.PI / 2 + side * (0.16 - brow * 0.22)]}
        >
          <capsuleGeometry args={[0.0092, 0.042, 4, 8]} />
          <meshStandardMaterial color={HAIR} roughness={0.82} />
        </mesh>
      ))}

      {/* Nariz */}
      <mesh castShadow position={[0, -0.014, 0.146]} scale={[0.82, 1.1, 1]}>
        <sphereGeometry args={[0.023, 18, 14]} />
        <meshStandardMaterial color={SKIN} roughness={0.55} />
      </mesh>

      {/* Boca: arco inferior del torus (sonrisa) con labio inferior */}
      <group position={[0, -0.032, 0.138]} scale={[mouthWidth, 1, 1]}>
        <mesh rotation={[0, 0, Math.PI]} scale={[1, 0.82 + smile * 0.42, 1]}>
          <torusGeometry args={[0.042, 0.009, 8, 26, Math.PI * (0.5 + smile * 0.34)]} />
          <meshStandardMaterial color="#6E332C" roughness={0.62} />
        </mesh>
        <mesh position={[0, -0.024, 0.004]} scale={[1, 0.55, 0.55]}>
          <sphereGeometry args={[0.034, 18, 12]} />
          <meshStandardMaterial color="#C07A54" roughness={0.6} />
        </mesh>
      </group>

      {/* Pelo: sienes y nuca; la gorra cubre el resto */}
      {[-1, 1].map((side) => (
        <mesh key={`sideburn-${side}`} castShadow position={[side * 0.151, 0.0, 0.008]} scale={[0.3, 0.72, 0.42]}>
          <sphereGeometry args={[0.048, 14, 12]} />
          <meshStandardMaterial color={HAIR} roughness={0.88} />
        </mesh>
      ))}
      <mesh castShadow position={[0, -0.04, -0.078]} scale={[1, 0.6, 0.72]}>
        <sphereGeometry args={[0.126, 20, 14]} />
        <meshStandardMaterial color={HAIR} roughness={0.9} />
      </mesh>

      {/* Gorra: copa que nace en la lÃ­nea del pelo, banda y visera */}
      <group>
        <mesh castShadow position={[0, 0.0159, 0]}>
          <sphereGeometry args={[0.1691, 32, 18, 0, Math.PI * 2, 0, 1.117]} />
          <meshStandardMaterial color={CAP} roughness={0.74} />
        </mesh>
        <mesh position={[0, 0.09, 0]}>
          <cylinderGeometry args={[0.1525, 0.1535, 0.03, 32, 1, true]} />
          <meshStandardMaterial color={CAP_DARK} roughness={0.78} side={THREE.DoubleSide} />
        </mesh>
        <mesh castShadow geometry={BRIM_GEOMETRY} position={[0, 0.094, 0.128]} rotation={[-Math.PI / 2 + 0.34, 0, 0]}>
          <meshStandardMaterial color={CAP_DARK} roughness={0.72} />
        </mesh>
        <mesh position={[0, 0.183, 0]}>
          <sphereGeometry args={[0.015, 12, 10]} />
          <meshStandardMaterial color={CAP_DARK} roughness={0.6} />
        </mesh>
      </group>
    </group>
  );
};

export const Plumber: React.FC<{ pose: Pose3D }> = ({ pose }) => {
  const p = pose;

  const armL = p.armL ?? 0.14;
  const armR = p.armR ?? 0.14;
  const fwdL = p.armFwdL ?? 0;
  const fwdR = p.armFwdR ?? 0;
  const elbowL = p.elbowL ?? 0.22;
  const elbowR = p.elbowR ?? 0.22;
  const wristL = p.wristL ?? 0;
  const wristR = p.wristR ?? 0;
  const openL = p.openL ?? 0.3;
  const openR = p.openR ?? 0.3;
  const lean = p.lean ?? 0;

  return (
    <group position={[p.x ?? 0, p.y ?? 0, p.z ?? 0]} rotation={[0, p.yaw ?? 0, 0]}>
      <group position={[0, 0.9, 0]} rotation={[0, 0, p.roll ?? 0]}>
        {/* Cadera: cierra la uniÃ³n entre torso y piernas */}
        <mesh castShadow receiveShadow position={[0, 0.015, -0.005]} scale={[1, 0.62, 0.8]}>
          <sphereGeometry args={[0.168, 26, 18]} />
          <meshStandardMaterial color={OVERALL} roughness={0.8} />
        </mesh>

        {/* Piernas */}
        {([-1, 1] as const).map((side) => {
          const leg = side < 0 ? p.legL ?? 0 : p.legR ?? 0;
          const knee = side < 0 ? p.kneeL ?? 0.04 : p.kneeR ?? 0.04;
          return (
            <group key={`leg-${side}`} position={[side * 0.096, -0.02, 0]} rotation={[-leg, 0, 0]}>
              <Limb top={0.086} bottom={0.068} length={0.34} color={OVERALL} roughness={0.8} />
              <group position={[0, -0.34, 0]} rotation={[knee, 0, 0]}>
                <Joint radius={0.068} color={OVERALL} roughness={0.8} />
                <Limb top={0.066} bottom={0.052} length={0.33} color={OVERALL_DARK} roughness={0.8} />
                {/* Bota: caÃ±a, empeine, puntera y suela, unidas */}
                <group position={[0, -0.33, 0]}>
                  {/* Bota: caÃ±a, empeine, talÃ³n y suela, unidas */}
                  <group position={[0, -0.33, 0]}>
                    <mesh castShadow position={[0, -0.06, 0.004]}>
                      <cylinderGeometry args={[0.068, 0.063, 0.15, 20]} />
                      <meshStandardMaterial color={BOOT} roughness={0.62} metalness={0.06} />
                    </mesh>
                    <mesh castShadow position={[0, -0.135, 0.075]} rotation={[Math.PI / 2, 0, 0]}>
                      <capsuleGeometry args={[0.055, 0.1, 8, 18]} />
                      <meshStandardMaterial color={BOOT} roughness={0.6} metalness={0.06} />
                    </mesh>
                    <mesh castShadow position={[0, -0.145, -0.02]}>
                      <boxGeometry args={[0.112, 0.095, 0.1]} />
                      <meshStandardMaterial color={BOOT} roughness={0.6} metalness={0.06} />
                    </mesh>
                    <mesh castShadow position={[0, -0.195, 0.05]}>
                      <boxGeometry args={[0.128, 0.03, 0.295]} />
                      <meshStandardMaterial color={BOOT_DARK} roughness={0.85} />
                    </mesh>
                    {[0, 1, 2].map((row) => (
                      <mesh key={row} position={[0, -0.03 - row * 0.026, 0.063]}>
                        <boxGeometry args={[0.072, 0.008, 0.008]} />
                        <meshStandardMaterial color="#B9A98F" roughness={0.9} />
                      </mesh>
                    ))}
                  </group>
                </group>
              </group>
            </group>
          );
        })}

        {/* Torso */}
        <group rotation={[lean, 0, 0]}>
          <mesh castShadow receiveShadow geometry={TORSO_GEOMETRY} scale={[1, 1, 0.78]}>
            <meshStandardMaterial color={SHIRT} roughness={0.82} />
          </mesh>

          {/* Peto: casquete que sigue la curva del pecho */}
          <mesh castShadow receiveShadow geometry={BIB_GEOMETRY} scale={[1, 1, 0.78]}>
            <meshStandardMaterial color={OVERALL} roughness={0.78} side={THREE.DoubleSide} />
          </mesh>
          <mesh geometry={POCKET_GEOMETRY} scale={[1, 1, 0.78]}>
            <meshStandardMaterial color={POCKET} roughness={0.76} side={THREE.DoubleSide} />
          </mesh>
          {/* Tirantes */}
          {[-1, 1].map((side) => (
            <group key={`strap-${side}`}>
              <mesh castShadow position={[side * 0.083, 0.455, 0.086]} rotation={[-0.92, 0, side * 0.05]}>
                <boxGeometry args={[0.05, 0.2, 0.015]} />
                <meshStandardMaterial color={OVERALL} roughness={0.78} />
              </mesh>
              <mesh position={[side * 0.083, 0.398, 0.163]} rotation={[deg(-4), 0, 0]}>
                <cylinderGeometry args={[0.014, 0.014, 0.012, 16]} />
                <meshStandardMaterial color="#E4C58C" roughness={0.42} metalness={0.4} />
              </mesh>
            </group>
          ))}

          {/* CinturÃ³n */}
          <mesh position={[0, 0.04, 0]} scale={[1, 1, 0.8]}>
            <cylinderGeometry args={[0.204, 0.208, 0.062, 32, 1, true]} />
            <meshStandardMaterial color={BELT} roughness={0.72} side={THREE.DoubleSide} />
          </mesh>
          <mesh position={[0, 0.04, 0.166]}>
            <boxGeometry args={[0.068, 0.048, 0.012]} />
            <meshStandardMaterial color={METAL_DARK} roughness={0.4} metalness={0.8} />
          </mesh>
          <mesh position={[0, 0.04, 0.173]}>
            <boxGeometry args={[0.03, 0.02, 0.01]} />
            <meshStandardMaterial color="#2C2A26" roughness={0.7} />
          </mesh>

          {/* Bolsa de herramientas a la izquierda del personaje */}
          <group position={[-0.212, -0.02, 0.05]} rotation={[0, 0, 0.12]}>
            <mesh castShadow>
              <boxGeometry args={[0.1, 0.135, 0.082]} />
              <meshStandardMaterial color={LEATHER} roughness={0.76} />
            </mesh>
            <mesh castShadow position={[0, 0.072, 0.002]}>
              <boxGeometry args={[0.106, 0.03, 0.088]} />
              <meshStandardMaterial color="#7F5630" roughness={0.75} />
            </mesh>
            <mesh position={[0, 0.042, 0.044]}>
              <boxGeometry args={[0.028, 0.02, 0.008]} />
              <meshStandardMaterial color={METAL_DARK} roughness={0.45} metalness={0.7} />
            </mesh>
          </group>

          {/* Llave colgada del cinturÃ³n, a la derecha del personaje */}
          <group position={[0.208, 0.0, 0.06]} scale={[0.9, 0.9, 0.9]}>
            <Wrench />
          </group>

          {/* Cuello y cuello de la camisa */}
          <mesh castShadow position={[0, 0.545, 0.004]}>
            <cylinderGeometry args={[0.066, 0.082, 0.12, 20]} />
            <meshStandardMaterial color={SKIN} roughness={0.58} />
          </mesh>
          <mesh position={[0, 0.522, 0]} rotation={[-Math.PI / 2, 0, 0]} scale={[1, 0.84, 1]}>
            <torusGeometry args={[0.076, 0.018, 8, 26]} />
            <meshStandardMaterial color={SHIRT_DARK} roughness={0.82} />
          </mesh>

          {/* Cabeza */}
          <group position={[0, 0.7, 0]}>
            <Head
              turn={p.headYaw ?? 0}
              tilt={p.headTilt ?? 0}
              nod={p.head ?? 0}
              smile={p.smile ?? 0.3}
              brow={p.brow ?? 0.2}
              blink={p.blink ?? 0}
              gazeX={p.gazeX ?? 0}
              gazeY={p.gazeY ?? 0}
            />
          </group>

          {/* Brazos */}
          {([-1, 1] as const).map((side) => {
            const abduct = side < 0 ? armL : armR;
            const forward = side < 0 ? fwdL : fwdR;
            const elbow = side < 0 ? elbowL : elbowR;
            const wrist = side < 0 ? wristL : wristR;
            const open = side < 0 ? openL : openR;
            const handRot = (side < 0 ? p.handRotL : p.handRotR) ?? [0, 0, 0];
            return (
              <group
                key={`arm-${side}`}
                position={[side * 0.198, 0.44, 0]}
                rotation={[-forward, 0, side * abduct]}
              >
                {/* Hombro y manga corta */}
                <Joint radius={0.079} color={SHIRT} roughness={0.82} />
                <Limb top={0.079} bottom={0.068} length={0.12} color={SHIRT} roughness={0.82} />
                <mesh position={[0, -0.12, 0]} rotation={[Math.PI / 2, 0, 0]}>
                  <torusGeometry args={[0.068, 0.012, 8, 20]} />
                  <meshStandardMaterial color={SHIRT_DARK} roughness={0.82} />
                </mesh>
                {/* Brazo desnudo: cubre del hombro al codo, la manga tapa el resto */}
                <Limb top={0.056} bottom={0.047} length={0.3} color={SKIN} roughness={0.58} />
                <group position={[0, -0.3, 0]} rotation={[-elbow, 0, 0]}>
                  <Joint radius={0.056} color={SKIN} roughness={0.58} />
                  <Limb top={0.046} bottom={0.036} length={0.24} color={SKIN} roughness={0.58} />
                  <group position={[0, -0.25, 0]} rotation={[handRot[0] - wrist, handRot[1], handRot[2]]}>
                    <Hand side={side} open={open} />
                    {side < 0 ? <Phone /> : null}
                  </group>
                </group>
              </group>
            );
          })}
        </group>
      </group>
    </group>
  );
};

