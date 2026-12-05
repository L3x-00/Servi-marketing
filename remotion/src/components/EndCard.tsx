import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { colors, weights, fonts } from '../brand/tokens';
import { useFormat } from '../lib/formats';
import { fadeWindow } from '../lib/motion';
import { Logo } from '../brand/Logo';
import { CtaButton } from './CtaButton';
import { AnimatedText } from './AnimatedText';

type Props = {
  headline?: string;
  cta?: string;
  footer?: string;
  logoWidth?: number;
  background?: 'cream' | 'dark';
};

/**
 * Cierre publicitario reutilizable: logo oficial, mensaje y llamada a la acción.
 *
 * No incluye datos de contacto, direcciones, precios ni promesas: esos datos
 * deben venir de facts.md y assets.csv de la campaña.
 */
export const EndCard: React.FC<Props> = ({
  headline = 'Tu trabajo merece visibilidad.',
  cta = 'Únete gratis.',
  footer = 'Servi · Junín',
  logoWidth = 240,
  background = 'cream'
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const format = useFormat();
  const opacity = fadeWindow({ frame, start: 0, end: durationInFrames, fadeIn: 10, fadeOut: 6 });
  const dark = background === 'dark';

  return (
    <AbsoluteFill
      style={{
        backgroundColor: dark ? colors.warmDark : colors.cream,
        opacity,
        alignItems: 'center',
        justifyContent: 'center',
        padding: format.safeArea.left,
        display: 'flex',
        flexDirection: 'column',
        gap: format.headline * 0.38,
        fontFamily: fonts.body
      }}
    >
      <Logo width={logoWidth * format.scale} delayInSeconds={0.1} />
      <AnimatedText
        text={headline}
        delayInSeconds={0.45}
        fontSize={format.headline * 0.58}
        color={dark ? colors.cream : colors.warmDark}
        accentWords={['Servi']}
        maxWidth={format.key === 'horizontal' ? 1180 : 820}
        align="center"
      />
      <CtaButton label={cta} delayInSeconds={1.05} fontSize={format.body * 0.95} />
      <span
        style={{
          fontSize: format.labelSize * 0.85,
          letterSpacing: format.labelSize * 0.06,
          textTransform: 'uppercase',
          fontWeight: weights.medium,
          color: dark ? `${colors.cream}99` : `${colors.warmDark}88`
        }}
      >
        {footer}
      </span>
    </AbsoluteFill>
  );
};
