import React from 'react';
import { AbsoluteFill } from 'remotion';
import { P2FrameSequence } from './FrameSequence';
import {
  P2ClosingLockup,
  P2FadeIn,
  P2FadeOut,
  P2LampGlow,
  P2LightBloom,
  P2OpeningCaption,
  P2SafeGuides,
  P2Slate,
  P2Vignette
} from './Overlays';
import { P2SoundTrack } from './sound';
import { P2_COMMERCIAL, type P2CommercialData } from './copy';

/**
 * Piloto P2 — cartoon, electricista. 12 s, vertical 9:16.
 *
 * Reparto de responsabilidades:
 * - Blender hace la actuación (personaje modular, sala, luz, cámara y corte
 *   entre cuatro planos) y entrega una secuencia PNG de 1080 × 1920.
 * - Remotion monta la pieza: rótulos, destello del encendido, cierre de marca,
 *   zonas seguras, datos comerciales aprobados y sonido.
 *
 * Esta composición es independiente de P1-G y del resto del registro: no toca
 * `ReelTemplate` ni ninguna pieza maestra. El texto solo usa frases aprobadas.
 */

export type PilotElectricistaProps = {
  /** Rótulo interno de revisión. Fuera de la exportación final. */
  showSlate?: boolean;
  /** Zonas seguras de plataforma. Solo para revisar encuadres. */
  showGuides?: boolean;
  /** Permite ver el 3D limpio, sin texto encima. */
  showCopy?: boolean;
  /** Datos comerciales aprobados. Vacío = no se dibuja nada. */
  commercial?: P2CommercialData;
  /** Sonido: cama musical y efectos propios del proyecto. */
  withAudio?: boolean;
};

export const PilotElectricista: React.FC<PilotElectricistaProps> = ({
  showSlate = false,
  showGuides = false,
  showCopy = true,
  commercial = P2_COMMERCIAL,
  withAudio = true
}) => {
  return (
    <AbsoluteFill style={{ backgroundColor: '#0D0B08' }}>
      <P2FrameSequence />

      <P2Vignette />
      <P2LightBloom />
      <P2LampGlow />

      {showCopy ? <P2OpeningCaption /> : null}
      {showCopy ? <P2ClosingLockup commercial={commercial} /> : null}

      <P2FadeIn />
      <P2FadeOut />

      {showGuides ? <P2SafeGuides /> : null}
      {showSlate ? <P2Slate /> : null}
      {withAudio ? <P2SoundTrack /> : null}
    </AbsoluteFill>
  );
};
