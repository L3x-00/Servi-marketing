import React from 'react';
import { AbsoluteFill, Sequence, Series } from 'remotion';
import { AppShowcaseScene, BrandIntro, EndCardScene, KineticHeadline } from './scenes';
import { Sweep } from '../components/Transition';
import { colors } from '../brand/tokens';

/**
 * Plantilla de reel reutilizable.
 *
 * Es la base para las campañas: recibe los textos y la captura real como props
 * y conserva la estructura 3 + 1 escenas con transiciones de marca. No incluye
 * datos inventados; los valores por defecto son mensajes aprobados y capturas
 * reales registradas.
 */

export type ReelProps = {
  introTagline: string;
  plate: string;
  headline: string;
  accentWords: string[];
  screenshot: string;
  subline: string;
  endHeadline: string;
  cta: string;
  footer: string;
  background: 'cream' | 'dark';
};

export const reelDefaults: ReelProps = {
  introTagline: 'Todo lo que necesitas, aquí.',
  plate: 'Proveedores · Junín',
  headline: 'Tu servicio también tiene un lugar en Servi.',
  accentWords: ['Servi'],
  screenshot: 'app/web_registro_proveedor2.jpg',
  subline: 'Crea tu perfil en Servi y presenta tus servicios.',
  endHeadline: 'Haz visible lo que sabes hacer.',
  cta: 'Únete gratis.',
  footer: 'Servi · Junín',
  background: 'cream'
};

export const REEL_DURATION_IN_FRAMES = 450;

const DURATIONS = { intro: 90, headline: 160, app: 130, end: 70 } as const;

export const ReelTemplate: React.FC<ReelProps> = (props) => {
  return (
    <AbsoluteFill>
      <Series>
        <Series.Sequence durationInFrames={DURATIONS.intro}>
          <BrandIntro tagline={props.introTagline} />
        </Series.Sequence>
        <Series.Sequence durationInFrames={DURATIONS.headline}>
          <KineticHeadline plate={props.plate} headline={props.headline} accentWords={props.accentWords} />
        </Series.Sequence>
        <Series.Sequence durationInFrames={DURATIONS.app}>
          <AppShowcaseScene plate={props.plate} screenshot={props.screenshot} subline={props.subline} />
        </Series.Sequence>
        <Series.Sequence durationInFrames={DURATIONS.end}>
          <EndCardScene headline={props.endHeadline} cta={props.cta} footer={props.footer} background={props.background} />
        </Series.Sequence>
      </Series>

      <Sequence from={DURATIONS.intro - 6} durationInFrames={12}>
        <Sweep color={colors.cream} accent={colors.orange} />
      </Sequence>
      <Sequence from={DURATIONS.intro + DURATIONS.headline - 6} durationInFrames={12}>
        <Sweep color={colors.warmDark} accent={colors.amber} />
      </Sequence>
      <Sequence from={DURATIONS.intro + DURATIONS.headline + DURATIONS.app - 6} durationInFrames={12}>
        <Sweep color={colors.cream} accent={colors.orange} />
      </Sequence>
    </AbsoluteFill>
  );
};
