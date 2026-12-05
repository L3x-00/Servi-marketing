import React from 'react';
import { AbsoluteFill, Sequence, Series } from 'remotion';
import { AppShowcaseScene, BrandIntro, EndCardScene, KineticHeadline } from './scenes';
import { Sweep } from '../components/Transition';
import { colors } from '../brand/tokens';

/**
 * Prueba técnica de renderizado (15 s).
 *
 * No usa ningún recurso generado por IA: logo oficial, capturas reales de la
 * aplicación y textos de `brand/approved-messages.md`. Sirve para validar el
 * flujo completo (bundler, navegador, codificación FFmpeg, formatos) antes de
 * producir la campaña P1.
 */

export const TEST_RENDER_DURATION_IN_FRAMES = 450;

const DURATIONS = {
  intro: 90,
  headline: 160,
  app: 130,
  end: 70
} as const;

const CUTS = {
  first: DURATIONS.intro - 6,
  second: DURATIONS.intro + DURATIONS.headline - 6,
  third: DURATIONS.intro + DURATIONS.headline + DURATIONS.app - 6
} as const;

export const TestRender: React.FC = () => {
  return (
    <AbsoluteFill>
      <Series>
        <Series.Sequence durationInFrames={DURATIONS.intro}>
          <BrandIntro />
        </Series.Sequence>
        <Series.Sequence durationInFrames={DURATIONS.headline}>
          <KineticHeadline />
        </Series.Sequence>
        <Series.Sequence durationInFrames={DURATIONS.app}>
          <AppShowcaseScene />
        </Series.Sequence>
        <Series.Sequence durationInFrames={DURATIONS.end}>
          <EndCardScene />
        </Series.Sequence>
      </Series>

      <Sequence from={CUTS.first} durationInFrames={1}>
        <Sweep color={colors.cream} accent={colors.orange} />
      </Sequence>
      <Sequence from={CUTS.second} durationInFrames={12}>
        <Sweep color={colors.warmDark} accent={colors.amber} />
      </Sequence>
      <Sequence from={CUTS.third} durationInFrames={12}>
        <Sweep color={colors.cream} accent={colors.orange} />
      </Sequence>
    </AbsoluteFill>
  );
};
