/**
 * Generado por scripts/build-voice.mjs desde config/locucion-p1f.json. No editar a mano.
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
    id: 'huancayo',
    text: "¿Eres de Huancayo y ofreces algún servicio?",
    at: 0.3,
    end: 2.82,
    duration: 2.52,
    file: 'audio/voice/p1f-huancayo.wav'
  },
  {
    id: 'oficios',
    text: "¿Eres gasfitero, cerrajero, electricista, profesional o tienes un negocio?",
    at: 2.95,
    end: 7.78,
    duration: 4.83,
    file: 'audio/voice/p1f-oficios.wav'
  },
  {
    id: 'conocer',
    text: "¿Quieres que más personas conozcan tu trabajo?",
    at: 7.6,
    end: 10.31,
    duration: 2.71,
    file: 'audio/voice/p1f-conocer.wav'
  },
  {
    id: 'espacio',
    text: "Con Servi tienes un espacio para mostrar tus servicios.",
    at: 12.7,
    end: 15.81,
    duration: 3.11,
    file: 'audio/voice/p1f-espacio.wav'
  },
  {
    id: 'perfil',
    text: "Crea tu perfil, muestra fotos de tu trabajo y presenta tus especialidades.",
    at: 15.5,
    end: 20.18,
    duration: 4.68,
    file: 'audio/voice/p1f-perfil.wav'
  },
  {
    id: 'aparece',
    text: "Tu perfil también puede aparecer aquí.",
    at: 19.3,
    end: 21.9,
    duration: 2.6,
    file: 'audio/voice/p1f-aparece.wav'
  },
  {
    id: 'panel',
    text: "Gestiona tus servicios y consulta la actividad de tu perfil desde tu panel.",
    at: 23.2,
    end: 27.87,
    duration: 4.67,
    file: 'audio/voice/p1f-panel.wav'
  },
  {
    id: 'cierre',
    text: "Huancayo, tu talento merece ser visto.",
    at: 29.2,
    end: 31.43,
    duration: 2.23,
    file: 'audio/voice/p1f-cierre.wav'
  },
  {
    id: 'cta',
    text: "Regístrate hoy en Servi.",
    at: 31.9,
    end: 33.61,
    duration: 1.71,
    file: 'audio/voice/p1f-cta.wav'
  }
];
