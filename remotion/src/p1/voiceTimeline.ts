/**
 * Generado por scripts/build-voice.mjs. No editar a mano: se sobrescribe.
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
    at: 0.5,
    end: 3.48,
    duration: 2.98,
    file: 'audio/voice/p1-gancho.wav'
  },
  {
    id: 'talento',
    text: "Dale visibilidad a tu talento.",
    at: 3.3,
    end: 5.25,
    duration: 1.95,
    file: 'audio/voice/p1-talento.wav'
  },
  {
    id: 'servi',
    text: "Presenta tus servicios en Servi.",
    at: 7.9,
    end: 9.85,
    duration: 1.95,
    file: 'audio/voice/p1-servi.wav'
  },
  {
    id: 'perfil',
    text: "Tu perfil también podría aparecer aquí.",
    at: 12.9,
    end: 15.77,
    duration: 2.87,
    file: 'audio/voice/p1-perfil.wav'
  },
  {
    id: 'panel',
    text: "Gestiona tus servicios desde tu panel.",
    at: 17.7,
    end: 20,
    duration: 2.3,
    file: 'audio/voice/p1-panel.wav'
  },
  {
    id: 'cierre',
    text: "Regístrate hoy en Servi. Únete gratis.",
    at: 23.2,
    end: 26.02,
    duration: 2.82,
    file: 'audio/voice/p1-cierre.wav'
  }
];
