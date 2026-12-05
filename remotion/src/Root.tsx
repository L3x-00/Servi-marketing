import React from 'react';
import { Composition } from 'remotion';
import { EXPORT_FORMATS, FORMATS } from './lib/formats';
import { TEST_RENDER_DURATION_IN_FRAMES, TestRender } from './compositions/TestRender';
import { AppShowcaseScene, BrandIntro, EndCardScene, KineticHeadline } from './compositions/scenes';
import { REEL_DURATION_IN_FRAMES, ReelTemplate, reelDefaults } from './compositions/ReelTemplate';
import { ConceptoIndice, P1_INDICE_DURATION } from './p1/ConceptoIndice';
import { ConceptoRuta, P1_RUTA_DURATION } from './p1/ConceptoRuta';
import { ConceptoVitrina, P1_VITRINA_DURATION } from './p1/ConceptoVitrina';
import { ConceptoTalento, P1_TALENTO_DURATION } from './p1/ConceptoTalento';
import { ConceptoTalentoPro, P1E_DURATION } from './p1e/ConceptoTalentoPro';
import { RigDebug } from './p1e/RigDebug';
import { PILOTO_DURATION, PilotoGasfitero } from './p1f/PilotoGasfitero';
import { ConceptoHuancayo3D, P1F_DURATION, P1F_SCENE_DEFS } from './p1f/ConceptoHuancayo3D';
import { PilotMateo } from './p1g/PilotMateo';
import { PILOT_TOTAL_FRAMES } from './p1g/timeline';
import { PilotElectricista } from './p2/PilotElectricista';
import { P2_TOTAL_FRAMES } from './p2/timeline';

/**
 * Registro de composiciones del sistema audiovisual de Servi.
 *
 * - Cada pieza de demostración se registra en los tres formatos exportables
 *   (vertical 9:16, cuadrado 1:1 y horizontal 16:9).
 * - `Servi-Prueba` es la prueba técnica de renderizado, sin material de IA.
 * - `Servi-Reel-9x16` es la plantilla que usarán las campañas.
 */

type DemoEntry = {
  id: string;
  component: React.ComponentType;
  durationInFrames: number;
};

const demos: DemoEntry[] = [
  { id: 'Servi-Prueba', component: TestRender, durationInFrames: TEST_RENDER_DURATION_IN_FRAMES },
  { id: 'Servi-Intro-Marca', component: BrandIntro, durationInFrames: 90 },
  { id: 'Servi-Titular', component: KineticHeadline, durationInFrames: 160 },
  { id: 'Servi-App', component: AppShowcaseScene, durationInFrames: 130 },
  { id: 'Servi-Cierre', component: EndCardScene, durationInFrames: 90 }
];

export const RemotionRoot: React.FC = () => {
  return (
    <>
      {demos.flatMap((demo) =>
        EXPORT_FORMATS.map((format) => (
          <Composition
            key={`${demo.id}-${format.suffix}`}
            id={`${demo.id}-${format.suffix}`}
            component={demo.component}
            durationInFrames={demo.durationInFrames}
            fps={format.fps}
            width={format.width}
            height={format.height}
          />
        ))
      )}
      <Composition
        id="Servi-Reel-9x16"
        component={ReelTemplate}
        durationInFrames={REEL_DURATION_IN_FRAMES}
        fps={FORMATS.vertical.fps}
        width={FORMATS.vertical.width}
        height={FORMATS.vertical.height}
        defaultProps={reelDefaults}
      />

      {/* Campaña P1 — tres conceptos creativos, solo vertical 9:16. */}
      <Composition
        id="Servi-P1-A-Indice"
        component={ConceptoIndice}
        durationInFrames={P1_INDICE_DURATION}
        fps={FORMATS.vertical.fps}
        width={FORMATS.vertical.width}
        height={FORMATS.vertical.height}
      />
      <Composition
        id="Servi-P1-B-Ruta"
        component={ConceptoRuta}
        durationInFrames={P1_RUTA_DURATION}
        fps={FORMATS.vertical.fps}
        width={FORMATS.vertical.width}
        height={FORMATS.vertical.height}
      />
      <Composition
        id="Servi-P1-C-Vitrina"
        component={ConceptoVitrina}
        durationInFrames={P1_VITRINA_DURATION}
        fps={FORMATS.vertical.fps}
        width={FORMATS.vertical.width}
        height={FORMATS.vertical.height}
      />
      {/* Fase 3 — concepto definitivo con personajes, capturas nuevas y sonido. */}
      <Composition
        id="Servi-P1-D-Talento"
        component={ConceptoTalento}
        durationInFrames={P1_TALENTO_DURATION}
        fps={FORMATS.vertical.fps}
        width={FORMATS.vertical.width}
        height={FORMATS.vertical.height}
      />
      {/* Fase 4 — quinto prototipo: rig, cámara y música comercial. */}
      <Composition
        id="Servi-P1-E-Talento-Pro"
        component={ConceptoTalentoPro}
        durationInFrames={P1E_DURATION}
        fps={FORMATS.vertical.fps}
        width={FORMATS.vertical.width}
        height={FORMATS.vertical.height}
      />
      <Composition
        id="Servi-Debug-Rig"
        component={RigDebug}
        durationInFrames={60}
        fps={30}
        width={1080}
        height={1920}
      />
      {/* Fase 4.6 — piloto 3D de personaje: prueba de calidad, no campaña. */}
      <Composition
        id="Servi-P1F-Piloto-3D"
        component={PilotoGasfitero}
        durationInFrames={PILOTO_DURATION}
        fps={FORMATS.vertical.fps}
        width={FORMATS.vertical.width}
        height={FORMATS.vertical.height}
        defaultProps={{ showSlate: true }}
      />
      {/* Fase 4.6 — maestra P1-F y sus seis escenas independientes. */}
      <Composition
        id="Servi-P1-F-Huancayo-3D"
        component={ConceptoHuancayo3D}
        durationInFrames={P1F_DURATION}
        fps={FORMATS.vertical.fps}
        width={FORMATS.vertical.width}
        height={FORMATS.vertical.height}
      />
      {P1F_SCENE_DEFS.map((scene) => (
        <Composition
          key={scene.id}
          id={`Servi-P1-F-${scene.id}`}
          component={scene.component}
          durationInFrames={scene.duration}
          fps={FORMATS.vertical.fps}
          width={FORMATS.vertical.width}
          height={FORMATS.vertical.height}
        />
      ))}
      {/* Fase 4.6.2 — piloto de personaje con ropa, rig y set: Blender renderiza
          la actuación y esta composición monta rótulos, logo y cierre. */}
      <Composition
        id="Servi-P1G-Mateo-Piloto"
        component={PilotMateo}
        durationInFrames={PILOT_TOTAL_FRAMES}
        fps={FORMATS.vertical.fps}
        width={FORMATS.vertical.width}
        height={FORMATS.vertical.height}
        defaultProps={{ showSlate: false, showGuides: false, showCopy: true }}
      />
      {/* P2 — linea cartoon: personaje modular Quaternius (CC0), sala modular
          y actuacion animada en Blender; Remotion monta rotulos y cierre. */}
      <Composition
        id="Servi-P2-Cartoon-Electricista"
        component={PilotElectricista}
        durationInFrames={P2_TOTAL_FRAMES}
        fps={FORMATS.vertical.fps}
        width={FORMATS.vertical.width}
        height={FORMATS.vertical.height}
        defaultProps={{ showSlate: false, showGuides: false, showCopy: true }}
      />
    </>
  );
};
