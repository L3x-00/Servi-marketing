import React from 'react';
import { AbsoluteFill } from 'remotion';

/** Viñeta suave para dar profundidad sin alterar el contenido. */
export const Vignette: React.FC<{ strength?: number }> = ({ strength = 0.42 }) => (
  <AbsoluteFill
    style={{
      background: `radial-gradient(circle at 50% 45%, rgba(0,0,0,0) 38%, rgba(13,11,8,${strength}) 100%)`,
      pointerEvents: 'none'
    }}
  />
);

/**
 * Grano de película determinista.
 *
 * Usa un filtro SVG estático: el mismo frame produce siempre el mismo ruido, así
 * que el render es reproducible. Mantener la opacidad baja para no ensuciar la
 * legibilidad del texto.
 */
export const Grain: React.FC<{ opacity?: number }> = ({ opacity = 0.06 }) => (
  <AbsoluteFill style={{ opacity, pointerEvents: 'none', mixBlendMode: 'overlay' }}>
    <svg width="100%" height="100%" preserveAspectRatio="none" viewBox="0 0 100 100">
      <filter id="servi-grain">
        <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" stitchTiles="stitch" />
        <feColorMatrix type="saturate" values="0" />
      </filter>
      <rect width="100" height="100" filter="url(#servi-grain)" />
    </svg>
  </AbsoluteFill>
);
