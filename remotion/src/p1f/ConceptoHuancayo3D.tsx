import React from 'react';
import { AbsoluteFill, Sequence } from 'remotion';
import { colors } from '../brand/tokens';
import { ActReveal } from '../p1e/ui';
import { P1FAudio } from './audio';
import { SCENE_COMPONENTS } from './scenes';
import { P1F_DURATION, P1F_SCENES, P1F_TRANSITION } from './timeline';

/**
 * Maestra `Servi-P1-F-Huancayo-3D`.
 *
 * Monta las seis escenas según `timeline.ts`. Cada escena es independiente y
 * también se registra por separado en `Root.tsx`, así se puede previsualizar
 * sola o dentro del corte completo sin duplicar código.
 *
 * La transición es el barrido de banda de P1-E: la escena saliente se mantiene
 * montada 18 frames de más y la entrante la reemplaza con una cortina diagonal.
 * Así no hay doble exposición de textos ni frames congelados.
 *
 * El audio va solo en la maestra. Las escenas sueltas son mudas a propósito:
 * así se revisa la puesta en escena sin pelear con la locución.
 */

export const ConceptoHuancayo3D: React.FC = () => {
  const last = P1F_SCENES.length - 1;

  return (
    <AbsoluteFill style={{ backgroundColor: colors.cream }}>
      {P1F_SCENES.map((scene, index) => {
        const Component = SCENE_COMPONENTS[scene.id];
        const extra = index < last ? P1F_TRANSITION : 0;
        const body = <Component />;
        return (
          <Sequence key={scene.id} from={scene.from} durationInFrames={scene.duration + extra}>
            {index === 0 ? (
              <AbsoluteFill>{body}</AbsoluteFill>
            ) : (
              <ActReveal
                bandColor="#14100B"
                edgeColor={index % 2 === 0 ? colors.amber : colors.orange}
                direction={index % 2 === 0 ? 'left' : 'right'}
                frames={P1F_TRANSITION}
              >
                {body}
              </ActReveal>
            )}
          </Sequence>
        );
      })}

      <P1FAudio />
    </AbsoluteFill>
  );
};

export const P1F_SCENE_DEFS: { id: string; duration: number; component: React.ComponentType }[] = P1F_SCENES.map(
  (scene) => ({
    id: scene.id,
    duration: scene.duration,
    component: SCENE_COMPONENTS[scene.id]
  })
);

export { P1F_DURATION };
