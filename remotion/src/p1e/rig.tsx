import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { colors } from '../brand/tokens';
import type { CharacterSpec } from '../p1/Character';

/**
 * Rig 2D reutilizable de Servi (P1-E).
 *
 * Diferencias con `p1/Character.tsx`:
 * - el cuerpo es un esqueleto: cadera, torso, cuello, cabeza, hombros, codos,
 *   manos, muslos, rodillas y pies se transforman por separado;
 * - la cabeza tiene giro y mirada independientes del torso;
 * - la respiración, el parpadeo, el peso y el seguimiento de manos se calculan
 *   aquí, así que cualquier escena hereda movimiento secundario;
 * - las poses son datos (`RigPose`), no una lista cerrada de cuatro poses.
 *
 * El dibujo sigue siendo SVG y conserva el lenguaje visual de P1-D: mismos
 * personajes, misma paleta, mismas señas (gorra, gorro, mandil, lentes...).
 * No hay imágenes generadas ni recursos de terceros.
 */

export type RigPose = {
  /** Desplazamiento del cuerpo completo, en píxeles del viewBox 400x640. */
  x?: number;
  y?: number;
  /** Inclinación del cuerpo completo. */
  rot?: number;
  /** Inclinación del torso sobre la cadera. */
  torso?: number;
  /** Cabeza: giro, inclinación y desplazamiento respecto del cuello. */
  head?: number;
  headX?: number;
  headY?: number;
  /** -1 mira a la izquierda del cuadro, +1 a la derecha. */
  headTurn?: number;
  /** Brazos: apertura respecto de la vertical (0 = colgando). */
  armL?: number;
  armR?: number;
  /** Codos: flexión positiva, siempre hacia el cuerpo. */
  elbowL?: number;
  elbowR?: number;
  /** Muñecas. */
  handL?: number;
  handR?: number;
  /** Forma de la mano: puño cerrado (por defecto) o índice extendido. */
  handShape?: 'fist' | 'point';
  /** Forma por mano, para que solo la mano que actúa señale. */
  handShapeL?: 'fist' | 'point';
  handShapeR?: 'fist' | 'point';
  /** Piernas: apertura y flexión de rodilla. */
  legL?: number;
  legR?: number;
  kneeL?: number;
  kneeR?: number;
  /** Expresión. */
  eyes?: 'auto' | 'open' | 'blink' | 'wide' | 'closed';
  mouth?: number;
  /** -1 ceño, 0 neutro, +1 cejas altas. */
  brow?: number;
  gazeX?: number;
  gazeY?: number;
  /** Objeto de oficio visible. */
  prop?: boolean;
  /** Giro del objeto en la mano. */
  propRot?: number;
  /** Escala y espejo. */
  scale?: number;
  flip?: boolean;
  /** Sombra de contacto: 0 pegada al piso, 1 elevada. */
  lift?: number;
  /** Oscurece al personaje para planos de fondo (perspectiva atmosférica). */
  dim?: number;
};

const D = {
  shoulderY: 318,
  shoulderX: 62,
  upperArm: 82,
  foreArm: 78,
  hipY: 452,
  hipX: 24,
  thigh: 64,
  shin: 70,
  neckY: 300,
  headY: 190
};

const smooth = (x: number) => x * x * (3 - 2 * x);

export const RigCharacter: React.FC<{
  spec: CharacterSpec;
  size: number;
  pose?: RigPose;
  seed?: number;
  /** Sincroniza la boca con la locución. */
  talk?: boolean;
  style?: React.CSSProperties;
}> = ({ spec, size, pose, seed = 0, talk = false, style }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps + seed * 0.37;

  const p = pose ?? {};
  const breathe = Math.sin(t * 1.55 + seed) * 0.5 + 0.5;
  const sway = Math.sin(t * 1.1 + seed * 0.7);

  const x = (p.x ?? 0) + sway * 1.1;
  const y = (p.y ?? 0) - breathe * 2.4;
  const rot = (p.rot ?? 0) + sway * 0.5;
  const torso = (p.torso ?? 0) + breathe * 0.7;
  const head = (p.head ?? 0) - breathe * 0.5 + Math.sin(t * 0.83 + seed) * 0.8;
  const headX = (p.headX ?? 0) + Math.sin(t * 0.62 + seed) * 1.2;
  const headY = (p.headY ?? 0) - breathe * 0.8;
  const headTurn = p.headTurn ?? 0;

  // Parpadeo: breve, cada ~3,4 s, con desfase por personaje.
  const cycle = (t + seed * 0.83) % 3.4;
  const autoBlink = cycle > 3.28 ? 1 - Math.abs((cycle - 3.34) / 0.06) : 0;
  const eyeState = p.eyes && p.eyes !== 'auto' ? p.eyes : autoBlink > 0.4 ? 'blink' : 'open';
  const eyeScale = eyeState === 'blink' ? 0.07 : eyeState === 'closed' ? 0.05 : eyeState === 'wide' ? 1.16 : 1;

  const mouthValue = p.mouth ?? (talk ? 0.28 + 0.55 * Math.abs(Math.sin(t * 9.1)) : 0);
  const brow = p.brow ?? 0;
  const gazeX = p.gazeX ?? 0;
  const gazeY = p.gazeY ?? 0;

  const armL = p.armL ?? 9;
  const armR = p.armR ?? 9;
  const elbowL = p.elbowL ?? 8;
  const elbowR = p.elbowR ?? 8;
  const legL = p.legL ?? 3;
  const legR = p.legR ?? -3;
  const kneeL = p.kneeL ?? 2;
  const kneeR = p.kneeR ?? 2;
  const lift = p.lift ?? 0;
  const scale = p.scale ?? 1;

  const uid = `r-${spec.key}`;
  const g = (name: string) => `${uid}-${name}`;

  const shadowScale = 1 - lift * 0.22;
  const shadowOpacity = 0.2 - lift * 0.12;

  return (
    <svg
      viewBox="0 0 400 640"
      width={size}
      height={size * 1.6}
      style={{ overflow: 'visible', ...style }}
      role="img"
      aria-label={`Personaje ilustrado de ${spec.trade}`}
    >
      <defs>
        <radialGradient id={g('skin')} cx="34%" cy="24%" r="80%">
          <stop offset="0%" stopColor={spec.skin.light} />
          <stop offset="56%" stopColor={spec.skin.base} />
          <stop offset="100%" stopColor={spec.skin.shade} />
        </radialGradient>
        <linearGradient id={g('shirt')} x1="14%" y1="0%" x2="88%" y2="100%">
          <stop offset="0%" stopColor={spec.shirt.light} />
          <stop offset="52%" stopColor={spec.shirt.base} />
          <stop offset="100%" stopColor={spec.shirt.shade} />
        </linearGradient>
        <linearGradient id={g('pants')} x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor={spec.pants} />
          <stop offset="100%" stopColor="#151310" />
        </linearGradient>
        <linearGradient id={g('hair')} x1="26%" y1="0%" x2="74%" y2="100%">
          <stop offset="0%" stopColor={spec.hair} />
          <stop offset="100%" stopColor="#000000" stopOpacity={0.88} />
        </linearGradient>
        <linearGradient id={g('rim')} x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stopColor={colors.amberLight} stopOpacity={0.62} />
          <stop offset="30%" stopColor={colors.amberLight} stopOpacity={0} />
          <stop offset="100%" stopColor={colors.orange} stopOpacity={0.38} />
        </linearGradient>
        {/* Sombra de giro: degradada, sin borde duro en medio de la cara. */}
        <linearGradient id={g('turn')} x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stopColor="#000000" stopOpacity="0.34" />
          <stop offset="68%" stopColor="#000000" stopOpacity="0" />
        </linearGradient>
        <filter id={g('soft')} x="-40%" y="-30%" width="180%" height="170%">
          <feDropShadow dx="0" dy="14" stdDeviation="13" floodColor="#0D0B08" floodOpacity="0.26" />
        </filter>
        <clipPath id={g('head')}>
          <path d="M-88 4c0-52 40-92 88-92s88 40 88 92c0 50-38 88-88 88S-88 54-88 4z" />
        </clipPath>
      </defs>

      {/* Sombra de contacto animada: se separa y se abre cuando el cuerpo sube. */}
      <ellipse cx="200" cy="612" rx={126 * shadowScale} ry={17 * shadowScale} fill="#0D0B08" opacity={shadowOpacity} />

      <g transform={`translate(${x.toFixed(2)} ${y.toFixed(2)}) rotate(${rot.toFixed(2)} 200 448)`}>
        <g filter={`url(#${g('soft')})`} transform={`translate(200 448) scale(${scale * (p.flip ? -1 : 1)} ${scale}) translate(-200 -448)`}>
          {/* Piernas */}
          <Leg spec={spec} id={g('pants')} side={-1} x={200 - D.hipX} angle={legL} knee={kneeL} />
          <Leg spec={spec} id={g('pants')} side={1} x={200 + D.hipX} angle={legR} knee={kneeR} />

          {/* Torso (todo lo que va encima de la cadera) */}
          <g transform={`translate(200 ${D.hipY}) rotate(${torso.toFixed(2)}) translate(-200 -${D.hipY})`}>
            <Torso spec={spec} id={g('shirt')} />

            <Neck spec={spec} skin={g('skin')} />

            {/* Brazo del lado lejano: detrás del torso. */}
            <Arm
              spec={spec}
              id={g('shirt')}
              skin={g('skin')}
              side={-1}
              x={200 - D.shoulderX}
              angle={armL}
              elbow={elbowL}
              hand={p.handL ?? 0}
              shape={p.handShapeL ?? p.handShape}
            />

            {/* Cabeza */}
            <g transform={`translate(${200 + headX} ${D.neckY}) rotate(${head})`}>
              <g transform={`translate(0 ${-(D.neckY - D.headY) + headY})`}>
                <Head
                  spec={spec}
                  skin={g('skin')}
                  hair={g('hair')}
                  rim={g('rim')}
                  headClip={g('head')}
                  turnShade={g('turn')}
                  eyeScale={eyeScale}
                  mouth={mouthValue}
                  brow={brow}
                  gazeX={gazeX}
                  gazeY={gazeY}
                  turn={headTurn}
                />
              </g>
            </g>

            {/* Brazo cercano: por delante, con el objeto de oficio. */}
            <Arm
              spec={spec}
              id={g('shirt')}
              skin={g('skin')}
              side={1}
              x={200 + D.shoulderX}
              angle={armR}
              elbow={elbowR}
              hand={p.handR ?? 0}
              shape={p.handShapeR ?? p.handShape}
              prop={p.prop === false ? null : spec.prop}
              propRot={p.propRot ?? 0}
            />
          </g>
        </g>
      </g>
    </svg>
  );
};

/* ------------------------------------------------------------------ */
/* Piezas                                                             */
/* ------------------------------------------------------------------ */

const Neck: React.FC<{ spec: CharacterSpec; skin: string }> = ({ spec, skin }) => (
  <g>
    <path d="M176 258h48v44h-48z" fill={`url(#${skin})`} />
    <path d="M176 258h48v16h-48z" fill="#000000" opacity="0.14" />
    <path d="M176 292c14 10 34 10 48 0v12h-48z" fill={spec.skin.shade} opacity="0.5" />
  </g>
);

const Torso: React.FC<{ spec: CharacterSpec; id: string }> = ({ spec, id }) => (
  <g>
    {/* Cadera: tapa la unión con los muslos. */}
    <path d="M152 424h96c8 0 14 6 14 14v22h-124v-22c0-8 6-14 14-14z" fill={`url(#${id})`} />
    {/* Camisa */}
    <path
      d="M128 314c0-24 22-40 52-40h40c30 0 52 16 52 40v96c0 26-20 44-46 44h-52c-26 0-46-18-46-44z"
      fill={`url(#${id})`}
    />
    {/* Cuello de la camisa */}
    <path d="M176 274l24 30 24-30 14 8-26 34h-24l-26-34z" fill="#000000" opacity="0.14" />
    <path d="M128 326c22 14 42 18 72 18s50-4 72-18" stroke="#000000" strokeWidth="3" opacity="0.1" fill="none" />
    {/* Pliegues de tela */}
    <path d="M156 366c14 8 30 12 44 12s30-4 44-12" stroke="#000000" strokeWidth="3" opacity="0.07" fill="none" />
    <path d="M160 396c12 6 26 9 40 9s28-3 40-9" stroke="#FFFFFF" strokeWidth="3" opacity="0.1" fill="none" />

    {spec.key === 'carpinteria' ? (
      <g>
        <path d="M176 272h48l-6 34h-36z" fill="#7A5A34" opacity="0.9" />
        <path d="M157 306h86l15 116c1 10-7 18-17 18h-82c-10 0-18-8-17-18z" fill="#8A6238" />
        <path d="M196 306h8l4 134h-16z" fill="#6E4C29" opacity="0.5" />
        <rect x="188" y="404" width="24" height="12" rx="4" fill="#5E3F22" opacity="0.7" />
      </g>
    ) : null}
    {spec.key === 'belleza' ? (
      <g>
        <path d="M170 276h60l-4 30h-52z" fill="#F0DFCB" opacity="0.9" />
        <path d="M152 306h96l10 130c1 12-8 22-20 22h-76c-12 0-21-10-20-22z" fill="#F2E2CE" />
        <path d="M200 320v130" stroke="#DCC7AF" strokeWidth="4" opacity="0.6" />
      </g>
    ) : null}
    {spec.key === 'gastronomia' ? (
      <g>
        <path d="M168 268l32 38 32-38 22 16-32 44h-44l-32-44z" fill="#FFFFFF" opacity="0.76" />
        <circle cx="182" cy="352" r="3.4" fill="#C9B79E" />
        <circle cx="218" cy="352" r="3.4" fill="#C9B79E" />
        <circle cx="200" cy="382" r="3.4" fill="#C9B79E" />
      </g>
    ) : null}
    {spec.key === 'mecanica' ? (
      <g>
        <path d="M176 262l24 26 24-26 16 10-24 40h-32l-24-40z" fill="#D9C7A8" />
        <rect x="172" y="304" width="56" height="96" rx="10" fill="#4A443A" />
        <rect x="180" y="272" width="12" height="46" rx="4" fill="#4A443A" />
        <rect x="208" y="272" width="12" height="46" rx="4" fill="#4A443A" />
      </g>
    ) : null}
    {spec.key === 'gasfiteria' ? (
      <g>
        <rect x="176" y="330" width="48" height="24" rx="6" fill="#F2E9DA" opacity="0.92" />
        <path d="M184 338h32M184 346h20" stroke="#B9AC97" strokeWidth="2" />
      </g>
    ) : null}
    {spec.key === 'diseno' ? (
      <g>
        <path d="M176 274l24 26 24-26 12 6-24 32h-24l-24-32z" fill="#F6EDE2" opacity="0.6" />
        <rect x="158" y="352" width="84" height="52" rx="8" fill="#1F1C1A" opacity="0.16" />
      </g>
    ) : null}

    {/* Luz de borde del hombro */}
    <path d="M130 318c4-20 24-34 50-34" stroke="#FFFFFF" strokeWidth="3" opacity="0.14" fill="none" />
  </g>
);

const Leg: React.FC<{ spec: CharacterSpec; id: string; side: -1 | 1; x: number; angle: number; knee: number }> = ({
  spec,
  id,
  side,
  x,
  angle,
  knee
}) => (
  <g transform={`translate(${x} ${D.hipY}) rotate(${(angle * side).toFixed(2)})`}>
    <path d={`M-22 0h44l-4 ${D.thigh}h-36z`} fill={`url(#${id})`} />
    <g transform={`translate(0 ${D.thigh}) rotate(${(-knee * side).toFixed(2)})`}>
      <path d={`M-20 0h40l-2 ${D.shin}h-36z`} fill={`url(#${id})`} />
      <path d={`M-22 ${D.shin - 4}h46l6 16h-54z`} fill="#241F1A" />
      <path d={`M${-22} ${D.shin - 4}h20l2 16h-24z`} fill="#000000" opacity="0.25" />
      {/* Bota de trabajo: suela clara y puntera. */}
      <path d={`M-30 ${D.shin + 10}h62v6h-62z`} fill="#C9B79E" opacity="0.55" />
    </g>
    {spec.key === 'mecanica' ? <rect x="-24" y="18" width="48" height="10" rx="4" fill="#000000" opacity="0.16" /> : null}
  </g>
);

const Arm: React.FC<{
  spec: CharacterSpec;
  id: string;
  skin: string;
  side: -1 | 1;
  x: number;
  angle: number;
  elbow: number;
  hand: number;
  shape?: 'fist' | 'point';
  prop?: CharacterSpec['prop'] | null;
  propRot?: number;
}> = ({ spec, id, skin, side, x, angle, elbow, hand, shape, prop = null, propRot = 0 }) => (
  <g transform={`translate(${x} ${D.shoulderY}) rotate(${(-angle * side).toFixed(2)})`}>
    <circle cx="0" cy="2" r="27" fill={`url(#${id})`} />
    <path d={`M-24 4c8-6 40-6 48 0l-4 72c0 8-9 12-20 12s-20-4-20-12z`} fill={`url(#${id})`} />
    <path d="M-23 66h46l-1 12c0 7-9 11-22 11s-22-4-22-11z" fill="#000000" opacity="0.16" />
    <path d="M-18 12c0-3 36-3 36 0" stroke="#FFFFFF" strokeWidth="4" strokeLinecap="round" fill="none" opacity="0.16" />
    <g transform={`translate(0 ${D.upperArm}) rotate(${(-elbow * side).toFixed(2)})`}>
      <path d={`M-15 0c0-8 30-8 30 0l-3 58c0 7-6 10-12 10s-12-3-12-10z`} fill={`url(#${skin})`} />
      <g transform={`translate(0 ${D.foreArm}) rotate(${(-hand * side).toFixed(2)})`}>
        <Hand spec={spec} skin={skin} shape={shape} />
        {prop ? (
          <g transform={`translate(0 22) rotate(${propRot.toFixed(2)})`}>
            <Prop kind={prop} />
          </g>
        ) : null}
      </g>
    </g>
  </g>
);

const Hand: React.FC<{ spec: CharacterSpec; skin: string; shape?: 'fist' | 'point' }> = ({ spec, skin, shape }) => (
  <g>
    {shape === 'point' ? (
      <>
        {/* Índice extendido en el eje del antebrazo: lee como seña, no como puño. */}
        <rect x="-5.5" y="2" width="11" height="42" rx="5.5" fill={`url(#${skin})`} />
        <path d="M-5.5 36c3.6 2.2 7.4 2.2 11 0" stroke={spec.skin.shade} strokeWidth="2" opacity="0.38" fill="none" />
      </>
    ) : null}
    <path d="M-19 -8c0-9 38-9 38 0v14c0 12-8 20-19 20S-19 18-19 6z" fill={`url(#${skin})`} />
    <path d="M-19 4c-8 2-9 12-1 14 5 1 8-2 8-6z" fill={spec.skin.shade} opacity="0.85" />
    <path d="M-14 12c8 4 20 4 28 0" stroke={spec.skin.shade} strokeWidth="2.4" opacity="0.5" fill="none" />
  </g>
);

const Head: React.FC<{
  spec: CharacterSpec;
  skin: string;
  hair: string;
  rim: string;
  headClip: string;
  turnShade: string;
  eyeScale: number;
  mouth: number;
  brow: number;
  gazeX: number;
  gazeY: number;
  turn: number;
}> = ({ spec, skin, hair, rim, headClip, turnShade, eyeScale, mouth, brow, gazeX, gazeY, turn }) => {
  const turnX = turn * 9;
  const farEar = Math.abs(turn) > 0.35;
  return (
    <g>
      {/* Orejas */}
      {!farEar || turn > 0 ? <ellipse cx="-86" cy="6" rx="13" ry="18" fill={spec.skin.shade} /> : null}
      {!farEar || turn < 0 ? <ellipse cx="86" cy="6" rx="13" ry="18" fill={spec.skin.shade} /> : null}

      {/* Cráneo */}
      <path
        d="M-88 4c0-52 40-92 88-92s88 40 88 92c0 50-38 88-88 88S-88 54-88 4z"
        fill={`url(#${skin})`}
      />
      {/* Sombra lateral según el giro: uniforme + borde suave del lado opuesto */}
      <g clipPath={`url(#${headClip})`}>
        <rect x={-90 + turnX} y="-96" width="180" height="200" fill="#000000" opacity={Math.abs(turn) * 0.1} />
        {Math.abs(turn) > 0.02 ? (
          <rect
            x="-90"
            y="-96"
            width="180"
            height="200"
            fill={`url(#${turnShade})`}
            opacity={Math.abs(turn)}
            transform={turn > 0 ? 'translate(180 0) scale(-1 1)' : undefined}
          />
        ) : null}
      </g>

      {spec.hairStyle === 'short' ? (
        <path d="M-90 8c-3-56 38-98 90-98s93 42 90 98c-6-30-16-44-28-52-18 12-38 16-62 16-24 0-44-4-62-16-12 8-22 22-28 52z" fill={`url(#${hair})`} />
      ) : null}
      {spec.hairStyle === 'buzz' ? (
        <path d="M-87 6c-2-50 36-88 87-88s89 38 87 88c-10-30-40-46-87-46S-77-24-87 6z" fill={`url(#${hair})`} opacity="0.94" />
      ) : null}
      {spec.hairStyle === 'bun' ? (
        <>
          <circle cx="0" cy="-104" r="30" fill={`url(#${hair})`} />
          <path d="M-90 6c-2-54 38-96 90-96s92 42 90 96c-8-34-24-48-40-54-22 10-78 10-100 0-16 6-32 20-40 54z" fill={`url(#${hair})`} />
        </>
      ) : null}
      {spec.hairStyle === 'waves' ? (
        <path d="M-92 16c-6-62 40-106 92-106s98 44 92 106c-4-26-12-40-20-48-10 14-26 20-42 16-14 20-40 26-60 22-20-4-34-14-42-26-12 10-18 22-20 36z" fill={`url(#${hair})`} />
      ) : null}
      {spec.hairStyle === 'ponytail' ? (
        <>
          <path d="M-90 6c-2-54 38-96 90-96s92 42 90 96c-8-34-24-48-40-54-22 10-78 10-100 0-16 6-32 20-40 54z" fill={`url(#${hair})`} />
          <path d="M72 -34c34 2 46 30 40 58-6 28-26 44-44 40 16-20 20-44 4-98z" fill={`url(#${hair})`} />
        </>
      ) : null}

      {spec.accessory === 'cap' ? (
        <g>
          <path d="M-92 4c-4-52 40-94 92-94s96 42 92 94c-8-38-42-58-92-58s-84 20-92 58z" fill="#2F6C8F" />
          <path d="M-6 -84h96c14 0 24 12 24 24v6H-6z" fill="#245571" transform="rotate(4)" />
        </g>
      ) : null}
      {spec.accessory === 'chefHat' ? (
        <g>
          <path d="M-64 -84c-22-8-30-40-8-56 20-14 44-4 48 10 8-18 36-24 52-8 16-14 42-4 44 16 22 6 26 34 6 44z" fill="#FFFFFF" />
          <rect x="-64" y="-84" width="128" height="22" rx="8" fill="#F3EDE2" />
        </g>
      ) : null}
      {spec.accessory === 'bandana' ? (
        <path d="M-90 4c-2-46 32-84 90-84s92 38 90 84c-14-26-44-40-90-40S-76-22-90 4z" fill="#C4592E" opacity="0.95" />
      ) : null}

      {/* Rasgos: se desplazan con el giro para dar volumen. */}
      <g transform={`translate(${turnX} ${-brow * 4})`}>
        <path
          d={`M-58 ${-18 - brow * 5}q16 ${-10 + brow * 2} 32 -3`}
          stroke="#2A1F17"
          strokeWidth="7"
          strokeLinecap="round"
          fill="none"
          opacity="0.85"
        />
        <path
          d={`M26 ${-21 - brow * 5}q16 ${-7 + brow * 2} 32 3`}
          stroke="#2A1F17"
          strokeWidth="7"
          strokeLinecap="round"
          fill="none"
          opacity="0.85"
        />
      </g>

      <g transform={`translate(${turnX + gazeX} ${gazeY})`}>
        <g transform={`translate(0 ${(1 - eyeScale) * 7}) scale(1 ${eyeScale})`}>
          <ellipse cx="-42" cy="6" rx="12" ry="14" fill="#2A1D15" />
          <ellipse cx="42" cy="6" rx="12" ry="14" fill="#2A1D15" />
          <circle cx={-38 + gazeX * 0.4} cy={1 + gazeY * 0.5} r="4" fill="#FFFFFF" opacity="0.88" />
          <circle cx={46 + gazeX * 0.4} cy={1 + gazeY * 0.5} r="4" fill="#FFFFFF" opacity="0.88" />
        </g>
      </g>

      <path d={`M${turnX} 18q8 12 -2 16`} stroke={spec.skin.shade} strokeWidth="5" strokeLinecap="round" fill="none" opacity="0.55" />
      {mouth > 0.06 ? (
        <ellipse cx={turnX} cy="48" rx={14 + mouth * 5} ry={3.5 + mouth * 12} fill="#5A2A22" />
      ) : (
        <path d={`M${turnX - 16} 46q16 ${8 + brow * 6} 32 0`} stroke="#5A2A22" strokeWidth="6" strokeLinecap="round" fill="none" />
      )}

      {spec.accessory === 'beard' ? (
        <path d="M-54 32c2 40 26 62 54 62s52-22 54-62c-8 26-30 40-54 40s-46-14-54-40z" fill="#3A2A1C" opacity="0.92" />
      ) : null}
      {spec.accessory === 'glasses' ? (
        <g stroke="#3B2E26" strokeWidth="5" fill="none" transform={`translate(${turnX} 0)`}>
          <rect x="-66" y="-8" width="46" height="30" rx="12" />
          <rect x="20" y="-8" width="46" height="30" rx="12" />
          <path d="M-20 4h40" />
        </g>
      ) : null}
      {spec.accessory === 'earring' ? <circle cx="86" cy="20" r="7" fill={colors.amber} /> : null}

      <path d="M-88 4c0-52 40-92 88-92s88 40 88 92" fill="none" stroke={`url(#${rim})`} strokeWidth="8" opacity="0.5" />
    </g>
  );
};

const Prop: React.FC<{ kind: CharacterSpec['prop'] }> = ({ kind }) => {
  switch (kind) {
    case 'wrench':
      return (
        <g transform="translate(0 34)">
          <rect x="-8" y="-42" width="16" height="96" rx="7" fill="#B9BEC4" />
          <path d="M-24 -74a24 24 0 1 0 48 0v-8h-16v10a8 8 0 0 1-16 0v-10h-16z" fill="#9AA1A8" />
        </g>
      );
    case 'pan':
      return (
        <g transform="translate(0 40) rotate(-12)">
          <ellipse cx="0" cy="0" rx="34" ry="12" fill="#3B3B3B" />
          <path d="M-34 0h68" stroke="#2C2C2C" strokeWidth="10" strokeLinecap="round" />
          <rect x="30" y="-5" width="62" height="10" rx="5" fill="#2C2C2C" />
          <ellipse cx="0" cy="-3" rx="30" ry="9" fill="#4A4A4A" />
        </g>
      );
    case 'hammer':
      return (
        <g transform="translate(0 36) rotate(-8)">
          <rect x="-5" y="-30" width="10" height="86" rx="4" fill="#B98A55" />
          <rect x="-26" y="-46" width="52" height="20" rx="6" fill="#8E9AA3" />
        </g>
      );
    case 'tablet':
      return (
        <g transform="translate(0 30) rotate(-6)">
          <rect x="-34" y="-34" width="68" height="94" rx="10" fill="#2A2A30" />
          <rect x="-28" y="-28" width="56" height="82" rx="6" fill="#FAF7F2" />
          <rect x="-20" y="-18" width="30" height="6" rx="3" fill="#FB6103" />
          <rect x="-20" y="-4" width="40" height="4" rx="2" fill="#C9C2B6" />
          <rect x="-20" y="6" width="34" height="4" rx="2" fill="#C9C2B6" />
        </g>
      );
    case 'tire':
      return (
        <g transform="translate(0 26)">
          <circle cx="0" cy="10" r="34" fill="#232323" />
          <circle cx="0" cy="10" r="17" fill="#C9C2B6" />
          <circle cx="0" cy="10" r="7" fill="#8E9AA3" />
        </g>
      );
    case 'dryer':
      return (
        <g transform="translate(0 30) rotate(-10)">
          <rect x="-18" y="-30" width="36" height="60" rx="14" fill="#33302E" />
          <path d="M-18 -30h36v-18a10 10 0 0 0-10-10h-16a10 10 0 0 0-10 10z" fill="#4A4642" />
          <rect x="-8" y="28" width="16" height="20" rx="6" fill="#33302E" />
        </g>
      );
    default:
      return null;
  }
};

/** Valores de reposo de las claves numéricas: evitan interpolar desde 0. */
const POSE_DEFAULTS: Partial<Record<keyof RigPose, number>> = {
  armL: 9,
  armR: 9,
  elbowL: 8,
  elbowR: 8,
  legL: 3,
  legR: -3,
  kneeL: 2,
  kneeR: 2,
  scale: 1
};

/**
 * Vocabulario de poses verificadas.
 *
 * Convención: los ángulos son siempre positivos hacia afuera del cuerpo. Un
 * valor de 90 deja el brazo horizontal a su lado; 170 lo levanta sobre la
 * cabeza; 0 lo deja colgando. El codo dobla hacia adentro (hacia el pecho).
 * Con `flip` la pose se refleja completa.
 */
export const POSE = {
  /** Quieto, con los brazos junto al cuerpo. */
  rest: { armL: 9, armR: 9, elbowL: 10, elbowR: 10 },
  /** Presenta con las dos manos abiertas a media altura. */
  present: { armL: 34, armR: 34, elbowL: 48, elbowR: 48 },
  /** Señala algo a su derecha (lado del brazo cercano). */
  pointRight: { armL: 8, armR: 92, elbowL: 8, elbowR: 0, handShapeR: 'point' },
  /** Señala algo a su izquierda (lado del brazo lejano). */
  pointLeft: { armL: 92, armR: 8, elbowL: 0, elbowR: 8, handShapeL: 'point' },
  /** Señala arriba y a su derecha. */
  pointUpRight: { armL: 8, armR: 138, elbowL: 8, elbowR: 0, handShapeR: 'point' },
  /** Mano al pecho: "yo", "mi oficio". */
  handToChest: { armL: 9, armR: 45, elbowL: 10, elbowR: 140, handR: 20 },
  /** Saluda con la mano derecha en alto. */
  wave: { armL: 8, armR: 150, elbowL: 8, elbowR: 26 },
  /** Extiende la mano derecha a media altura, como quien invita a pasar. */
  offerHand: { armL: 10, armR: 46, elbowL: 10, elbowR: 22 },
  /** Brazos abiertos, celebración contenida. */
  cheer: { armL: 128, armR: 132, elbowL: 18, elbowR: 22 },
  /** Recibe algo con las dos manos a media altura. */
  receive: { armL: 58, armR: 58, elbowL: 34, elbowR: 34 }
} satisfies Record<string, RigPose>;

export type PoseName = keyof typeof POSE;

/** Aplica una pose del vocabulario y encima los ajustes de la escena. */
export function withPose(name: PoseName, extra: RigPose = {}): RigPose {
  return { ...POSE[name], ...extra };
}

/** Ciclo de paso para un plano frontal: una rodilla sube mientras la otra carga. */
export function walkCycle(frame: number, speed = 0.55, amount = 1) {
  const s = Math.sin(frame * speed);
  return {
    kneeL: 2 + amount * 13 * Math.max(0, s),
    kneeR: 2 + amount * 13 * Math.max(0, -s),
    legL: 3 + amount * 5 * s,
    legR: -3 - amount * 5 * s
  };
}

/** Interpola poses con clamp; evita repetir `range` en cada escena. */
export function poseTrack(frames: number[], poses: RigPose[], frame: number, easing?: (input: number) => number): RigPose {
  if (frame <= frames[0]) return poses[0];
  for (let i = 0; i < frames.length - 1; i += 1) {
    if (frame <= frames[i + 1]) {
      const raw = (frame - frames[i]) / (frames[i + 1] - frames[i]);
      const p = easing ? easing(raw) : smooth(raw);
      const a = poses[i];
      const b = poses[i + 1];
      const out: Record<string, unknown> = {};
      const keys = new Set([...Object.keys(a), ...Object.keys(b)]);
      keys.forEach((key) => {
        const va = a[key as keyof RigPose];
        const vb = b[key as keyof RigPose];
        if (typeof va === 'number' || typeof vb === 'number') {
          const base = POSE_DEFAULTS[key as keyof RigPose] ?? 0;
          const na = typeof va === 'number' ? va : base;
          const nb = typeof vb === 'number' ? vb : base;
          out[key] = na + (nb - na) * p;
        } else {
          out[key] = p < 0.5 ? va : vb;
        }
      });
      return out as RigPose;
    }
  }
  return poses[poses.length - 1];
}
