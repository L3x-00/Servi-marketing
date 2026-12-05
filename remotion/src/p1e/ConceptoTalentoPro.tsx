import React from 'react';
import { AbsoluteFill, Sequence } from 'remotion';
import { colors } from '../brand/tokens';
import { P1EAudio, type SfxCue } from './audio';
import { ActReveal } from './ui';
import { SceneCraft, SceneEnd, SceneHook, ScenePanel, SceneProfile, SceneRegister } from './scenes';

/**
 * P1-E — "Tu talento merece ser visto · Pro".
 *
 * Quinto prototipo. Parte del cuarto (mismos textos aprobados, mismas capturas
 * reales, mismos seis personajes) y cambia la puesta en escena:
 *
 * - rig articulado con cabeza, brazos, manos, torso y piernas independientes;
 * - cámara virtual con paralaje y foco, en lugar de zoom plano;
 * - personajes que tocan el formulario, señalan el perfil y barren el panel;
 * - música comercial de 12 compases con tres propuestas (A/B/C) y efectos
 *   sincronizados a cada gesto;
 * - duración 27 s (810 frames), sin cola muerta.
 *
 * Nada de esto reemplaza a P1-D: `Servi-P1-D-Talento` sigue registrado con sus
 * propios recursos de audio.
 */

export const P1E_DURATION = 810; // 27 s a 30 fps

const ACT = {
  hook: 0,
  craft: 100,
  register: 247,
  profile: 381,
  panel: 517,
  end: 651
} as const;

/** Solapamiento entre actos: la banda de luz tapa la costura. */
const OVERLAP = 18;

/**
 * Efectos: cada uno cae en un gesto concreto.
 * `offsetMs` ajusta el ataque al frame exacto del contacto.
 */
const SFX: SfxCue[] = [
  // 01 · gancho
  { at: 0.02, file: 'audio/sfx/p1e-impact.wav', volume: 0.5 },
  { at: 0.58, file: 'audio/sfx/p1e-foley-cloth.wav', volume: 0.32 },
  { at: 1.3, file: 'audio/sfx/p1e-click.wav', volume: 0.26 },
  { at: 1.92, file: 'audio/sfx/p1e-click.wav', volume: 0.22 },
  // 02 · talento
  { at: 3.3, file: 'audio/sfx/p1e-whoosh.wav', volume: 0.34 },
  { at: 4.02, file: 'audio/sfx/p1e-shimmer.wav', volume: 0.32 },
  { at: 5.62, file: 'audio/sfx/p1e-foley-cloth.wav', volume: 0.24 },
  // 03 · registro
  { at: 8.22, file: 'audio/sfx/p1e-whoosh.wav', volume: 0.34 },
  { at: 8.5, file: 'audio/sfx/p1e-tap-glass.wav', volume: 0.3 },
  { at: 9.2, file: 'audio/sfx/p1e-click.wav', volume: 0.34 },
  { at: 10.14, file: 'audio/sfx/p1e-click.wav', volume: 0.34 },
  { at: 11.12, file: 'audio/sfx/p1e-click.wav', volume: 0.32 },
  { at: 11.5, file: 'audio/sfx/p1e-pop.wav', volume: 0.24 },
  // 04 · perfil
  { at: 12.7, file: 'audio/sfx/p1e-whoosh.wav', volume: 0.34 },
  { at: 13.3, file: 'audio/sfx/p1e-shimmer.wav', volume: 0.36 },
  { at: 13.95, file: 'audio/sfx/p1e-pop.wav', volume: 0.26 },
  // 05 · panel
  { at: 17.22, file: 'audio/sfx/p1e-whoosh.wav', volume: 0.34 },
  { at: 17.6, file: 'audio/sfx/p1e-tap-glass.wav', volume: 0.28 },
  { at: 19.2, file: 'audio/sfx/p1e-swipe.wav', volume: 0.26 },
  // 06 · cierre
  { at: 21.68, file: 'audio/sfx/p1e-whoosh.wav', volume: 0.36 },
  { at: 22.06, file: 'audio/sfx/p1e-riser.wav', volume: 0.24 },
  { at: 23.2, file: 'audio/sfx/p1e-pop.wav', volume: 0.3 },
  { at: 24.55, file: 'audio/sfx/p1e-sting.wav', volume: 0.5 },
  { at: 26.35, file: 'audio/sfx/p1e-impact.wav', volume: 0.16 }
];

const Act: React.FC<{
  from: number;
  duration: number;
  bandColor: string;
  edgeColor: string;
  children: React.ReactNode;
}> = ({ from, duration, bandColor, edgeColor, children }) => (
  <Sequence from={from} durationInFrames={duration}>
    <ActReveal bandColor={bandColor} edgeColor={edgeColor} direction="right" frames={OVERLAP}>
      {children}
    </ActReveal>
  </Sequence>
);

export const ConceptoTalentoPro: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: colors.cream }}>
      {/* El gancho no lleva transición: la primera pregunta ya está en el frame 0. */}
      <Sequence from={ACT.hook} durationInFrames={ACT.craft - ACT.hook + OVERLAP}>
        <SceneHook />
      </Sequence>

      <Act from={ACT.craft} duration={ACT.register - ACT.craft + OVERLAP} bandColor="#FBF5EC" edgeColor={colors.orange}>
        <SceneCraft />
      </Act>

      <Act from={ACT.register} duration={ACT.profile - ACT.register + OVERLAP} bandColor="#FBF5EC" edgeColor={colors.orange}>
        <SceneRegister />
      </Act>

      <Act from={ACT.profile} duration={ACT.panel - ACT.profile + OVERLAP} bandColor="#16110B" edgeColor={colors.amber}>
        <SceneProfile />
      </Act>

      <Act from={ACT.panel} duration={ACT.end - ACT.panel + OVERLAP} bandColor="#FAF7F2" edgeColor={colors.orange}>
        <ScenePanel />
      </Act>

      <Act from={ACT.end} duration={P1E_DURATION - ACT.end} bandColor="#FBF6EE" edgeColor={colors.amber}>
        <SceneEnd />
      </Act>

      <P1EAudio cues={SFX} />
    </AbsoluteFill>
  );
};

export { ACT as P1E_ACTS };
