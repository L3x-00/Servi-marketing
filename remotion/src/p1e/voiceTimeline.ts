/**
 * Generado por scripts/build-voice.mjs desde config/locucion-p1e.json. No editar a mano.
 * Voz: es_MX-claude-high (Piper local, es-MX). Cada línea normalizada a -16 LUFS.
 */

export type VoiceLine = {
  id: string;
  text: string;
  /** Segundo de entrada dentro de la composición. */
  at: number;
  /** Segundo en que termina la locución. */
  end: number;
  duration: number;
  /** Ruta dentro de remotion/public. */
  file: string;
};

export const VOICE_NAME = 'es_MX-claude-high';
export const VOICE_LINES: VoiceLine[] = [
  {
    id: 'gancho',
    text: "¿Tienes un oficio, una profesión o un negocio?",
    at: 0.35,
    end: 3.28,
    duration: 2.93,
    file: 'audio/voice/p1e-gancho.wav'
  },
  {
    id: 'talento',
    text: "Dale visibilidad a tu talento.",
    at: 4,
    end: 6.03,
    duration: 2.03,
    file: 'audio/voice/p1e-talento.wav'
  },
  {
    id: 'servi',
    text: "Presenta tus servicios en Servi.",
    at: 8.55,
    end: 10.44,
    duration: 1.89,
    file: 'audio/voice/p1e-servi.wav'
  },
  {
    id: 'perfil',
    text: "Tu perfil también podría aparecer aquí.",
    at: 13.15,
    end: 16.3,
    duration: 3.15,
    file: 'audio/voice/p1e-perfil.wav'
  },
  {
    id: 'panel',
    text: "Gestiona tus servicios desde tu panel.",
    at: 17.55,
    end: 19.77,
    duration: 2.22,
    file: 'audio/voice/p1e-panel.wav'
  },
  {
    id: 'cierre',
    text: "Regístrate hoy en Servi. Únete gratis.",
    at: 21.85,
    end: 24.67,
    duration: 2.82,
    file: 'audio/voice/p1e-cierre.wav'
  }
];
