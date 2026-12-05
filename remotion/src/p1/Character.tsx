import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { colors } from '../brand/tokens';

/**
 * Biblioteca de personajes de Servi.
 *
 * Son figuras **estilizadas** construidas con SVG por capas: volumen por
 * gradientes, luz de borde, sombra de contacto y un rig mínimo de cabeza,
 * brazos y boca. No son personas reales ni representan proveedores concretos:
 * son personajes narrativos de categoría, según `docs/POLITICA_REALIDAD_IA.md`.
 *
 * El dibujo es 100 % código: no hay imágenes generadas por IA ni recursos de
 * terceros. Cuando se autoricen renders 3D, cada personaje se reemplaza por su
 * versión renderizada conservando paleta, vestuario y proporciones (ver
 * `docs/produccion/PERSONAJES.md`).
 */

export type CharacterKey =
  | 'gasfiteria'
  | 'gastronomia'
  | 'carpinteria'
  | 'diseno'
  | 'mecanica'
  | 'belleza';

type Triple = { light: string; base: string; shade: string };

export type CharacterSpec = {
  key: CharacterKey;
  name: string;
  trade: string;
  skin: Triple;
  shirt: Triple;
  pants: string;
  hair: string;
  hairStyle: 'short' | 'bun' | 'curly' | 'ponytail' | 'buzz' | 'waves';
  accessory?: 'cap' | 'chefHat' | 'glasses' | 'beard' | 'bandana' | 'earring';
  prop: 'wrench' | 'pan' | 'hammer' | 'tablet' | 'tire' | 'dryer';
  /** Rasgo que debe sobrevivir a cualquier versión 3D del personaje. */
  signature: string;
};

/** Seis oficios, seis siluetas distintas. La continuidad está en la paleta cálida. */
export const CHARACTERS: Record<CharacterKey, CharacterSpec> = {
  gasfiteria: {
    key: 'gasfiteria',
    name: 'Mateo',
    trade: 'Gasfitería y electricidad',
    skin: { light: '#D9A277', base: '#C08457', shade: '#9C6339' },
    shirt: { light: '#4E7FA6', base: '#3C6989', shade: '#2A4C66' },
    pants: '#2F3A45',
    hair: '#241A14',
    hairStyle: 'short',
    accessory: 'cap',
    prop: 'wrench',
    signature: 'Gorra azul de trabajo y llave inglesa en la mano derecha.'
  },
  gastronomia: {
    key: 'gastronomia',
    name: 'Rosa',
    trade: 'Gastronomía',
    skin: { light: '#E8B98E', base: '#D29A6C', shade: '#B0784C' },
    shirt: { light: '#F7F1E6', base: '#EFE5D6', shade: '#D6C8B4' },
    pants: '#3A3630',
    hair: '#1C1310',
    hairStyle: 'bun',
    accessory: 'chefHat',
    prop: 'pan',
    signature: 'Chaqueta blanca de cocina, gorro de chef y sartén.'
  },
  carpinteria: {
    key: 'carpinteria',
    name: 'Julio',
    trade: 'Carpintería',
    skin: { light: '#CE9569', base: '#B47A4E', shade: '#8C5A33' },
    shirt: { light: '#D9A25E', base: '#C2863F', shade: '#9A6528' },
    pants: '#4A3B2C',
    hair: '#3A2A1C',
    hairStyle: 'buzz',
    accessory: 'beard',
    prop: 'hammer',
    signature: 'Mandil de lona color ocre y martillo colgado del cinturón.'
  },
  diseno: {
    key: 'diseno',
    name: 'Camila',
    trade: 'Diseño y servicios digitales',
    skin: { light: '#B98257', base: '#9E6A42', shade: '#7A4E2C' },
    shirt: { light: '#E2B4A0', base: '#D09880', shade: '#A97058' },
    pants: '#2B2B33',
    hair: '#2A1B16',
    hairStyle: 'waves',
    accessory: 'glasses',
    prop: 'tablet',
    signature: 'Lentes de marco fino y tablet con lápiz en la mano izquierda.'
  },
  mecanica: {
    key: 'mecanica',
    name: 'Diego',
    trade: 'Mecánica y transporte',
    skin: { light: '#A9744A', base: '#8C5C36', shade: '#6B4225' },
    shirt: { light: '#7C7466', base: '#625B4F', shade: '#494337' },
    pants: '#3B3B3B',
    hair: '#1E1712',
    hairStyle: 'short',
    accessory: 'bandana',
    prop: 'tire',
    signature: 'Overol gris con pañuelo al cuello y neumático apoyado.'
  },
  belleza: {
    key: 'belleza',
    name: 'Lucía',
    trade: 'Belleza y estética',
    skin: { light: '#E3AE85', base: '#CC9166', shade: '#A97146' },
    shirt: { light: '#EFC2B4', base: '#DCA396', shade: '#B87C6F' },
    pants: '#33302E',
    hair: '#4A2A1C',
    hairStyle: 'ponytail',
    accessory: 'earring',
    prop: 'dryer',
    signature: 'Delantal largo color arena, coleta alta y secador en la mano.'
  }
};

export type CharacterPose = 'idle' | 'wave' | 'present' | 'point';

type Props = {
  spec: CharacterSpec;
  /** Ancho en píxeles del lienzo; el alto se deriva de la proporción 400x620. */
  size: number;
  pose?: CharacterPose;
  /** Hace que la boca se mueva, para acompañar la locución. */
  talk?: boolean;
  /** Retardo de fase para que seis personajes no respiren al unísono. */
  seed?: number;
  /** Oculta el objeto de oficio cuando el personaje se usa como figura de cierre. */
  hideProp?: boolean;
  style?: React.CSSProperties;
};

const ARM = { left: 128, right: 272, y: 314 };

const poseAngle: Record<CharacterPose, { left: number; right: number }> = {
  idle: { left: 10, right: -10 },
  wave: { left: 8, right: -152 },
  present: { left: 34, right: -74 },
  point: { left: 12, right: -104 }
};

export const Character: React.FC<Props> = ({ spec, size, pose = 'idle', talk = false, seed = 0, hideProp = false, style }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = (frame + seed * 17) / fps;

  const bob = Math.sin(t * 1.9) * 3.4;
  const breath = 1 + Math.sin(t * 1.5) * 0.008;
  const tilt = Math.sin(t * 1.25) * 1.2;

  const blinkCycle = (frame + seed * 31) % 104;
  const eyeOpen = blinkCycle < 3 ? 0.08 : 1;

  const mouth = talk ? 0.3 + 0.55 * Math.abs(Math.sin(t * 8.4)) : 0;

  const angles = poseAngle[pose];
  const sway = Math.sin(t * 1.7) * 3;
  const rightAngle =
    pose === 'wave' ? angles.right + Math.sin(t * 9) * 9 : pose === 'present' ? angles.right + Math.sin(t * 1.8) * 2.5 : angles.right + sway * 0.6;
  const leftAngle = angles.left - sway * 0.4;

  const uid = `c-${spec.key}`;
  const g = (name: string) => `${uid}-${name}`;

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
        <radialGradient id={g('skin')} cx="34%" cy="26%" r="78%">
          <stop offset="0%" stopColor={spec.skin.light} />
          <stop offset="58%" stopColor={spec.skin.base} />
          <stop offset="100%" stopColor={spec.skin.shade} />
        </radialGradient>
        <linearGradient id={g('shirt')} x1="18%" y1="0%" x2="86%" y2="100%">
          <stop offset="0%" stopColor={spec.shirt.light} />
          <stop offset="55%" stopColor={spec.shirt.base} />
          <stop offset="100%" stopColor={spec.shirt.shade} />
        </linearGradient>
        <linearGradient id={g('hair')} x1="30%" y1="0%" x2="70%" y2="100%">
          <stop offset="0%" stopColor={spec.hair} stopOpacity={1} />
          <stop offset="100%" stopColor="#000000" stopOpacity={0.86} />
        </linearGradient>
        <linearGradient id={g('rim')} x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stopColor={colors.amberLight} stopOpacity={0.55} />
          <stop offset="26%" stopColor={colors.amberLight} stopOpacity={0} />
          <stop offset="100%" stopColor={colors.orange} stopOpacity={0.34} />
        </linearGradient>
        <filter id={g('soft')} x="-30%" y="-30%" width="160%" height="160%">
          <feDropShadow dx="0" dy="14" stdDeviation="14" floodColor="#0D0B08" floodOpacity="0.28" />
        </filter>
      </defs>

      {/* Sombra de contacto */}
      <ellipse cx="200" cy="606" rx="126" ry="17" fill="#0D0B08" opacity="0.16" />

      <g transform={`translate(0 ${bob.toFixed(2)})`} filter={`url(#${g('soft')})`}>
        {/* Piernas */}
        <rect x="150" y="452" width="44" height="126" rx="20" fill={spec.pants} />
        <rect x="206" y="452" width="44" height="126" rx="20" fill={spec.pants} />
        <path d="M138 566h68a10 10 0 0 1 10 10v14h-78z" fill="#2A2521" />
        <path d="M194 566h68v24h-78v-14a10 10 0 0 1 10-10z" fill="#2A2521" />

        {/* Torso */}
        <g transform={`translate(200 372) scale(${breath.toFixed(4)} 1) translate(-200 -372)`}>
          <path
            d="M126 300c0-26 24-44 56-44h36c32 0 56 18 56 44v120c0 22-18 40-40 40H166c-22 0-40-18-40-40z"
            fill={`url(#${g('shirt')})`}
          />
          {/* Cuello y escote */}
          <path d="M176 262h48v30h-48z" fill={`url(#${g('skin')})`} />
          <path d="M176 262h48v14h-48z" fill="#000000" opacity="0.12" />

          {/* Delantal / mandil */}
          {spec.key === 'carpinteria' ? (
            <g>
              <path d="M176 272h48l-6 34h-36z" fill="#7A5A34" opacity="0.9" />
              <path d="M157 306h86l15 116c1 10-7 18-17 18h-82c-10 0-18-8-17-18z" fill="#8A6238" />
              <path d="M196 306h8l4 134h-16z" fill="#6E4C29" opacity="0.55" />
            </g>
          ) : null}
          {spec.key === 'belleza' ? (
            <g>
              <path d="M170 276h60l-4 30h-52z" fill="#F0DFCB" opacity="0.9" />
              <path d="M152 306h96l10 130c1 12-8 22-20 22h-76c-12 0-21-10-20-22z" fill="#F2E2CE" />
            </g>
          ) : null}
          {spec.key === 'gastronomia' ? (
            <path d="M168 268l32 38 32-38 22 16-32 44h-44l-32-44z" fill="#FFFFFF" opacity="0.72" />
          ) : null}
          {spec.key === 'mecanica' ? (
            <>
              <path d="M176 262l24 26 24-26 16 10-24 40h-32l-24-40z" fill="#D9C7A8" />
              <rect x="172" y="304" width="56" height="96" rx="10" fill="#4A443A" />
              <rect x="180" y="272" width="12" height="46" rx="4" fill="#4A443A" />
              <rect x="208" y="272" width="12" height="46" rx="4" fill="#4A443A" />
            </>
          ) : null}
          {spec.key === 'gasfiteria' ? <rect x="176" y="330" width="48" height="22" rx="6" fill="#F2E9DA" opacity="0.9" /> : null}
        </g>

        {/* Brazo izquierdo (detrás del torso) */}
        <g transform={`translate(${ARM.left} ${ARM.y}) rotate(${leftAngle.toFixed(2)})`}>
          <Sleeve id={g('shirt')} />
          <circle cx="0" cy="150" r="24" fill={`url(#${g('skin')})`} />
        </g>

        {/* Cabeza */}
        <g transform={`translate(200 190) rotate(${tilt.toFixed(2)})`}>
          {/* Orejas */}
          <ellipse cx="-86" cy="6" rx="13" ry="18" fill={spec.skin.shade} />
          <ellipse cx="86" cy="6" rx="13" ry="18" fill={spec.skin.shade} />

          {/* Cráneo */}
          <path
            d="M-88 4c0-52 40-92 88-92s88 40 88 92c0 50-38 88-88 88S-88 54-88 4z"
            fill={`url(#${g('skin')})`}
          />

          {/* Pelo por variante */}
          {spec.hairStyle === 'short' ? (
            <path d="M-90 8c-3-56 38-98 90-98s93 42 90 98c-6-30-16-44-28-52-18 12-38 16-62 16-24 0-44-4-62-16-12 8-22 22-28 52z" fill={`url(#${g('hair')})`} />
          ) : null}
          {spec.hairStyle === 'buzz' ? (
            <path d="M-87 6c-2-50 36-88 87-88s89 38 87 88c-10-30-40-46-87-46S-77-24-87 6z" fill={`url(#${g('hair')})`} opacity="0.92" />
          ) : null}
          {spec.hairStyle === 'bun' ? (
            <>
              <circle cx="0" cy="-104" r="30" fill={`url(#${g('hair')})`} />
              <path d="M-90 6c-2-54 38-96 90-96s92 42 90 96c-8-34-24-48-40-54-22 10-78 10-100 0-16 6-32 20-40 54z" fill={`url(#${g('hair')})`} />
            </>
          ) : null}
          {spec.hairStyle === 'waves' ? (
            <path d="M-92 16c-6-62 40-106 92-106s98 44 92 106c-4-26-12-40-20-48-10 14-26 20-42 16-14 20-40 26-60 22-20-4-34-14-42-26-12 10-18 22-20 36z" fill={`url(#${g('hair')})`} />
          ) : null}
          {spec.hairStyle === 'ponytail' ? (
            <>
              <path d="M-90 6c-2-54 38-96 90-96s92 42 90 96c-8-34-24-48-40-54-22 10-78 10-100 0-16 6-32 20-40 54z" fill={`url(#${g('hair')})`} />
              <path d="M72 -34c34 2 46 30 40 58-6 28-26 44-44 40 16-20 20-44 4-98z" fill={`url(#${g('hair')})`} />
            </>
          ) : null}

          {/* Accesorios de cabeza */}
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

          {/* Cejas */}
          <path d={`M-58 ${-18}q16 -10 32 -3`} stroke="#2A1F17" strokeWidth="7" strokeLinecap="round" fill="none" opacity="0.85" />
          <path d={`M26 ${-21}q16 -7 32 3`} stroke="#2A1F17" strokeWidth="7" strokeLinecap="round" fill="none" opacity="0.85" />

          {/* Ojos */}
          <g transform={`translate(0 ${(1 - eyeOpen) * 6}) scale(1 ${eyeOpen})`}>
            <ellipse cx="-42" cy="6" rx="12" ry="14" fill="#2A1D15" />
            <ellipse cx="42" cy="6" rx="12" ry="14" fill="#2A1D15" />
            <circle cx="-38" cy="1" r="4" fill="#FFFFFF" opacity="0.85" />
            <circle cx="46" cy="1" r="4" fill="#FFFFFF" opacity="0.85" />
          </g>

          {/* Nariz y boca */}
          <path d="M0 18q8 12 -2 16" stroke={spec.skin.shade} strokeWidth="5" strokeLinecap="round" fill="none" opacity="0.55" />
          {mouth > 0.06 ? (
            <ellipse cx="0" cy="48" rx={16 + mouth * 4} ry={4 + mouth * 12} fill="#5A2A22" />
          ) : (
            <path d="M-16 46q16 14 32 0" stroke="#5A2A22" strokeWidth="6" strokeLinecap="round" fill="none" />
          )}

          {/* Barba y lentes */}
          {spec.accessory === 'beard' ? (
            <path d="M-54 32c2 40 26 62 54 62s52-22 54-62c-8 26-30 40-54 40s-46-14-54-40z" fill="#3A2A1C" opacity="0.9" />
          ) : null}
          {spec.accessory === 'glasses' ? (
            <g stroke="#3B2E26" strokeWidth="5" fill="none">
              <rect x="-66" y="-8" width="46" height="30" rx="12" />
              <rect x="20" y="-8" width="46" height="30" rx="12" />
              <path d="M-20 4h40" />
            </g>
          ) : null}
          {spec.accessory === 'earring' ? <circle cx="86" cy="20" r="7" fill={colors.amber} /> : null}

          {/* Luz de borde */}
          <path
            d="M-88 4c0-52 40-92 88-92s88 40 88 92"
            fill="none"
            stroke={`url(#${g('rim')})`}
            strokeWidth="8"
            opacity="0.5"
          />
        </g>

        {/* Brazo derecho con objeto */}
        <g transform={`translate(${ARM.right} ${ARM.y}) rotate(${rightAngle.toFixed(2)})`}>
          <Sleeve id={g('shirt')} />
          <circle cx="0" cy="150" r="24" fill={`url(#${g('skin')})`} />
          <g transform={`translate(0 158) rotate(${(-rightAngle * 0.35).toFixed(2)})`}>
            {hideProp ? null : <Prop kind={spec.prop} />}
          </g>
        </g>
      </g>
    </svg>
  );
};

const Sleeve: React.FC<{ id: string }> = ({ id }) => (
  <g>
    {/* Hombro: tapa la unión con el torso */}
    <circle cx="0" cy="4" r="28" fill={`url(#${id})`} />
    {/* Manga afilada hacia el puño */}
    <path
      d="M-26 6c9-7 43-7 52 0l-5 100c0 8-10 13-21 13s-21-5-21-13z"
      fill={`url(#${id})`}
    />
    {/* Puño y sombra de pliegue */}
    <path d="M-25 104h50l-2 16c0 8-10 12-23 12s-23-4-23-12z" fill="#0D0B08" opacity="0.14" />
    <path d="M-19 14c0-3 38-3 38 0" stroke="#FFFFFF" strokeWidth="4" strokeLinecap="round" fill="none" opacity="0.18" />
  </g>
);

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
