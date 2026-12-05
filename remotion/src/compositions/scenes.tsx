import React from 'react';
import { useVideoConfig } from 'remotion';
import { Stage } from '../components/Stage';
import { Logo } from '../brand/Logo';
import { AnimatedText } from '../components/AnimatedText';
import { TextPlate } from '../components/TextPlate';
import { ScreenshotCard } from '../components/ScreenshotCard';
import { EndCard } from '../components/EndCard';
import { Grain } from '../components/Texture';
import { colors, weights } from '../brand/tokens';
import { useFormat } from '../lib/formats';

/**
 * Escenas base del sistema audiovisual de Servi.
 *
 * Todo el texto de ejemplo proviene de `brand/approved-messages.md`. Las
 * capturas son reales (`storage/assets/app/screenshots`) y el logo es el asset
 * oficial. No hay material generado por IA en estas escenas.
 */

type BrandIntroProps = {
  tagline?: string;
  logoWidth?: number;
};

/** Apertura de marca: logo oficial y mensaje principal. 3 s. */
export const BrandIntro: React.FC<BrandIntroProps> = ({ tagline = 'Todo lo que necesitas, aquí.', logoWidth = 420 }) => {
  const format = useFormat();

  return (
    <Stage background="cream" align="center">
      <Logo width={logoWidth * format.scale} delayInSeconds={0.15} />
      <div style={{ height: format.headline * 0.3 }} />
      <AnimatedText
        text={tagline}
        delayInSeconds={0.75}
        fontSize={format.headline * 0.5}
        color={colors.warmDark}
        accentWords={['aquí']}
        maxWidth={format.key === 'horizontal' ? 1100 : 760}
        align="center"
      />
    </Stage>
  );
};

type KineticHeadlineProps = {
  plate?: string;
  headline?: string;
  accentWords?: string[];
};

/** Titular animado sobre fondo oscuro. 5 s. */
export const KineticHeadline: React.FC<KineticHeadlineProps> = ({
  plate = 'Proveedores · Junín',
  headline = 'Tu servicio también tiene un lugar en Servi.',
  accentWords = ['Servi']
}) => {
  const format = useFormat();

  return (
    <Stage background="dark" align="center" vignette>
      <TextPlate label={plate} delayInSeconds={0.15} fontSize={format.labelSize} align="center" color={colors.amber} />
      <div style={{ height: format.headline * 0.35 }} />
      <AnimatedText
        text={headline}
        delayInSeconds={0.55}
        fontSize={format.headline}
        color={colors.cream}
        accentWords={accentWords}
        maxWidth={format.key === 'horizontal' ? 1320 : 880}
        align="center"
      />
      <Grain />
    </Stage>
  );
};

type AppShowcaseProps = {
  plate?: string;
  screenshot?: string;
  subline?: string;
};

/** Presentación de la aplicación con captura real. ~4,3 s. */
export const AppShowcaseScene: React.FC<AppShowcaseProps> = ({
  plate = 'Registro de proveedores',
  screenshot = 'app/web_registro_proveedor2.jpg',
  subline = 'Crea tu perfil en Servi y presenta tus servicios.'
}) => {
  const format = useFormat();
  const { height } = useVideoConfig();

  const available = height - format.safeArea.top - format.safeArea.bottom;
  const plateBlock = format.labelSize * 1.8 + format.headline * 0.3;
  const sublineBlock = format.body * 1.6 + format.headline * 0.3;
  const maxShotHeight = Math.max(320, available - plateBlock - sublineBlock - format.headline * 0.35);
  const shotWidth = Math.min(format.width * 0.68, maxShotHeight * (1080 / 2115));

  return (
    <Stage background="cream" align="center">
      <TextPlate
        label={plate}
        delayInSeconds={0.1}
        fontSize={format.labelSize}
        color={colors.warmDark}
        accentColor={colors.orange}
        align="center"
      />
      <div style={{ height: format.headline * 0.3 }} />
      <ScreenshotCard src={screenshot} width={shotWidth} delayInSeconds={0.35} fit="contain" />
      <div style={{ height: format.headline * 0.3 }} />
      <AnimatedText
        text={subline}
        delayInSeconds={1.15}
        fontSize={format.body}
        color={colors.warmDark}
        accentWords={['Servi']}
        maxWidth={format.key === 'horizontal' ? 900 : 720}
        align="center"
        weight={weights.medium}
      />
    </Stage>
  );
};

type EndCardSceneProps = {
  headline?: string;
  cta?: string;
  footer?: string;
  background?: 'cream' | 'dark';
};

/** Cierre publicitario. 3 s. */
export const EndCardScene: React.FC<EndCardSceneProps> = ({
  headline = 'Haz visible lo que sabes hacer.',
  cta = 'Únete gratis.',
  footer = 'Servi · Junín',
  background = 'cream'
}) => (
  <EndCard headline={headline} cta={cta} footer={footer} background={background} />
);
