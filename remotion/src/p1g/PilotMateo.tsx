import React from 'react';
import { AbsoluteFill } from 'remotion';
import { FrameSequence } from './FrameSequence';
import { Bloom, ClosingLockup, FadeIn, OpeningCaption, SafeGuides, Slate, Vignette } from './Overlays';
import { SoundTrack } from './sound';
import { COMMERCIAL, type CommercialData } from './copy';

/**
 * Piloto P1-G — Mateo, gasfitero. 9 s, vertical 9:16.
 *
 * Reparto de responsabilidades:
 * - Blender hace la actuación (personaje con ropa, rig, cámara, set y luz) y
 *   entrega una secuencia PNG de 1080 × 1920.
 * - Remotion monta la pieza: rótulos, destello, logo, zonas seguras y, cuando
 *   exista material autorizado, la fila comercial y el sonido.
 *
 * La captura de la app no aparece: no hay permiso ni pantalla aprobada para
 * esta pieza. El teléfono se ve apagado en la mano, que es lo que pide el brief.
 */

export type PilotMateoProps = {
  /** Rótulo interno de revisión. Fuera de la exportación final. */
  showSlate?: boolean;
  /** Zonas seguras de plataforma. Solo para revisar encuadres. */
  showGuides?: boolean;
  /** Permite ver el 3D limpio, sin texto encima. */
  showCopy?: boolean;
  /** Datos comerciales aprobados. Vacío = no se dibuja nada. */
  commercial?: CommercialData;
  /** Sonido: cama musical y efectos propios del proyecto. */
  withAudio?: boolean;
};

export const PilotMateo: React.FC<PilotMateoProps> = ({
  showSlate = false,
  showGuides = false,
  showCopy = true,
  commercial = COMMERCIAL,
  withAudio = true
}) => {
  return (
    <AbsoluteFill style={{ backgroundColor: '#0D0B08' }}>
      <FrameSequence />

      <Vignette />
      <Bloom />

      {showCopy ? <OpeningCaption /> : null}
      {showCopy ? <ClosingLockup commercial={commercial} /> : null}

      <FadeIn />

      {showGuides ? <SafeGuides /> : null}
      {showSlate ? <Slate /> : null}
      {withAudio ? <SoundTrack /> : null}
    </AbsoluteFill>
  );
};
