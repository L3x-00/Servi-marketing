import React from 'react';
import { AbsoluteFill } from 'remotion';
import { colors, fonts, gradients } from '../brand/tokens';
import { useFormat } from '../lib/formats';

type Background = 'cream' | 'dark' | 'warm' | 'none';

type Props = {
  background?: Background;
  align?: 'center' | 'start' | 'end';
  children: React.ReactNode;
  vignette?: boolean;
  style?: React.CSSProperties;
};

const backgroundImage: Record<Background, string | undefined> = {
  cream: gradients.cream,
  dark: gradients.dark,
  warm: gradients.warm,
  none: undefined
};

const textColor: Record<Background, string> = {
  cream: colors.warmDark,
  dark: colors.cream,
  warm: colors.warmDark,
  none: colors.cream
};

/**
 * Lienzo base de todas las piezas.
 *
 * Aplica el fondo de marca y respeta la zona segura del formato activo
 * (definida en lib/formats.ts a partir de docs/produccion/FORMATOS.md).
 */
export const Stage: React.FC<Props> = ({ background = 'cream', align = 'center', children, vignette = false, style }) => {
  const format = useFormat();
  const { safeArea } = format;

  return (
    <AbsoluteFill style={{ backgroundColor: background === 'dark' ? colors.warmDark : colors.cream }}>
      {background !== 'none' ? <AbsoluteFill style={{ backgroundImage: backgroundImage[background] }} /> : null}
      {vignette ? (
        <AbsoluteFill
          style={{
            background: 'radial-gradient(circle at 50% 45%, rgba(0,0,0,0) 40%, rgba(13,11,8,0.45) 100%)'
          }}
        />
      ) : null}
      <AbsoluteFill
        style={{
          paddingTop: safeArea.top,
          paddingBottom: safeArea.bottom,
          paddingLeft: safeArea.left,
          paddingRight: safeArea.right,
          display: 'flex',
          flexDirection: 'column',
          alignItems: align === 'start' ? 'flex-start' : 'center',
          justifyContent: align === 'center' ? 'center' : align === 'start' ? 'flex-start' : 'flex-end',
          color: textColor[background],
          textAlign: align === 'start' ? 'left' : 'center',
          fontFamily: fonts.body,
          ...style
        }}
      >
        {children}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
