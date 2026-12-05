/**
 * Línea de tiempo central de `Servi-P1-F-Huancayo-3D`.
 *
 * Esta es la única fuente de verdad de la maestra: duraciones, cortes,
 * transiciones, movimientos de cámara, locuciones y marcadores. Las escenas no
 * repiten estas cifras; las reciben de aquí. Para mover un corte se edita este
 * archivo y tanto la maestra como las composiciones independientes se ajustan.
 *
 * Reglas:
 * - 30 fps, 1080 × 1920.
 * - La duración total (1065 frames = 35,5 s) coincide con el final de la última
 *   locución (33,61 s) más un margen de cierre.
 * - Las escenas se tocan: `from` de una es igual a `from + duration` de la
 *   anterior. La maestra superpone 12 frames de fundido para que la costura no
 *   se vea como un corte seco.
 */

export const P1F_FPS = 30;
export const P1F_DURATION = 1065; // 35,5 s
/** Frames de barrido entre escenas en la maestra. */
export const P1F_TRANSITION = 18;

export type P1FSceneId =
  | 'Scene01-Huancayo'
  | 'Scene02-Personajes'
  | 'Scene03-DescubreServi'
  | 'Scene04-PerfilPublico'
  | 'Scene05-PanelProveedor'
  | 'Scene06-Cierre';

export type P1FScene = {
  id: P1FSceneId;
  /** Nombre corto para el menú de Studio y la documentación. */
  label: string;
  /** Frame de entrada en la maestra. */
  from: number;
  /** Duración propia de la escena, sin el fundido de la maestra. */
  duration: number;
  /** Segundos de entrada y salida, para leer el guion sin dividir a mano. */
  at: number;
  end: number;
  /** Movimiento de cámara, en lenguaje de dirección. */
  camera: string;
  /** Cómo entra respecto de la escena anterior. */
  entry: 'cut' | 'crossfade';
  /** Locuciones que suenan sobre la escena. */
  voice: string[];
  /** Qué debe entenderse en un vistazo. */
  beat: string;
  /** Recurso principal. */
  asset: string;
};

export const P1F_SCENES: P1FScene[] = [
  {
    id: 'Scene01-Huancayo',
    label: '01 · Huancayo',
    from: 0,
    duration: 89,
    at: 0,
    end: 2.967,
    camera: 'Push-in lento 1,06 → 1,16 con deriva vertical de 24 px.',
    entry: 'cut',
    voice: ['huancayo'],
    beat: 'Segmentación local: ¿eres de Huancayo y ofreces un servicio?',
    asset: 'Foto constitucion.jpg (uso interno, pendiente de autorización).'
  },
  {
    id: 'Scene02-Personajes',
    label: '02 · Personajes',
    from: 89,
    duration: 139,
    at: 2.967,
    end: 7.6,
    camera: 'Dolly-in del piloto 3D, z 3,85 → 3,50, fov 36.',
    entry: 'crossfade',
    voice: ['oficios'],
    beat: 'Los oficios de la ciudad, con el gasfitero 3D como prueba de calidad.',
    asset: 'Piloto 3D `Servi-P1F-Piloto-3D` (geometría procedural).'
  },
  {
    id: 'Scene03-DescubreServi',
    label: '03 · Descubre Servi',
    from: 228,
    duration: 153,
    at: 7.6,
    end: 12.7,
    camera: 'Zoom 1,02 → 1,08 con paralaje y paneo lateral de -20 a 16 px.',
    entry: 'crossfade',
    voice: ['conocer'],
    beat: '¿Quieres que más personas conozcan tu trabajo?',
    asset: 'Capturas reales del cliente + rig 2D de gastronomía.'
  },
  {
    id: 'Scene04-PerfilPublico',
    label: '04 · Perfil público',
    from: 381,
    duration: 276,
    at: 12.7,
    end: 21.9,
    camera: 'Zoom 1,02 → 1,06 y balanceo de -0,7° a 0,7°.',
    entry: 'crossfade',
    voice: ['espacio', 'perfil', 'aparece'],
    beat: 'Con Servi tienes un espacio; tu perfil también puede aparecer aquí.',
    asset: 'Captura real `proveedor_perfil.png` + rig 2D de carpintería.'
  },
  {
    id: 'Scene05-PanelProveedor',
    label: '05 · Panel del proveedor',
    from: 657,
    duration: 219,
    at: 21.9,
    end: 29.2,
    camera: 'Zoom 1,03 → 1,08 con paneo lateral de -30 a 22 px.',
    entry: 'crossfade',
    voice: ['panel'],
    beat: 'Gestiona tus servicios y consulta la actividad desde tu panel.',
    asset: 'Capturas reales `proveedor_panel.png` y `proveedor_estadisticas.png` (datos de demostración).'
  },
  {
    id: 'Scene06-Cierre',
    label: '06 · Cierre',
    from: 876,
    duration: 189,
    at: 29.2,
    end: 35.5,
    camera: 'Zoom 1,03 → 1,00 con asentamiento vertical de 10 px.',
    entry: 'crossfade',
    voice: ['cierre', 'cta'],
    beat: 'Huancayo, tu talento merece ser visto. Regístrate hoy en Servi.',
    asset: 'Logo oficial (sin recrear) + rig 2D de tres oficios.'
  }
];

/** Marcadores para el timeline de Studio y para los informes. */
export const P1F_MARKERS: { frame: number; label: string }[] = [
  ...P1F_SCENES.map((scene) => ({ frame: scene.from, label: scene.label })),
  { frame: Math.round(0.3 * P1F_FPS), label: 'Voz · huancayo' },
  { frame: Math.round(2.95 * P1F_FPS), label: 'Voz · oficios' },
  { frame: Math.round(7.6 * P1F_FPS), label: 'Voz · conocer' },
  { frame: Math.round(12.7 * P1F_FPS), label: 'Voz · espacio' },
  { frame: Math.round(15.5 * P1F_FPS), label: 'Voz · perfil' },
  { frame: Math.round(19.3 * P1F_FPS), label: 'Voz · aparece' },
  { frame: Math.round(23.2 * P1F_FPS), label: 'Voz · panel' },
  { frame: Math.round(29.2 * P1F_FPS), label: 'Voz · cierre' },
  { frame: Math.round(31.9 * P1F_FPS), label: 'Voz · cta' }
];

export const sceneById = (id: P1FSceneId): P1FScene => {
  const found = P1F_SCENES.find((scene) => scene.id === id);
  if (!found) throw new Error(`Escena desconocida: ${id}`);
  return found;
};

/** Convierte segundos del guion a frames de la composición. */
export const frameAt = (seconds: number): number => Math.round(seconds * P1F_FPS);
