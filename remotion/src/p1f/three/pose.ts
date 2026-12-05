import { Easing } from 'remotion';
import type { Pose3D } from './Plumber';

/**
 * Interpolación de poses para el piloto 3D.
 *
 * El movimiento se define con fotogramas clave y se evalúa en función del
 * frame actual. No hay estado ni acumuladores: el mismo frame produce siempre
 * la misma pose, requisito para que el render sea determinista y las
 * previsualizaciones coincidan con el vídeo final.
 */

const clamp01 = (value: number) => (value < 0 ? 0 : value > 1 ? 1 : value);

const ease = Easing.bezier(0.42, 0, 0.58, 1);

/** Mezcla dos poses. Las claves ausentes se heredan y, si faltan en ambas, valen 0. */
export const blendPoses = (a: Pose3D, b: Pose3D, t: number): Pose3D => {
  const out: Record<string, number | number[]> = {};
  const keys = new Set<string>([...Object.keys(a), ...Object.keys(b)]);
  keys.forEach((key) => {
    const from = (a as Record<string, number | number[] | undefined>)[key];
    const to = (b as Record<string, number | number[] | undefined>)[key];
    if (Array.isArray(from) || Array.isArray(to)) {
      const start = (from as number[] | undefined) ?? (to as number[]);
      const end = (to as number[] | undefined) ?? (from as number[]);
      out[key] = start.map((value, index) => {
        const target = end[index] ?? value;
        return value + (target - value) * t;
      });
      return;
    }
    const start = from ?? to ?? 0;
    const end = to ?? from ?? 0;
    out[key] = (start as number) + ((end as number) - (start as number)) * t;
  });
  return out as Pose3D;
};

export type PoseKey = { at: number; pose: Pose3D };

/** Pose resultante en el frame indicado, con easing entre claves. */
export const poseAt = (frame: number, keys: PoseKey[]): Pose3D => {
  if (keys.length === 0) return {};
  if (frame <= keys[0].at) return keys[0].pose;
  for (let index = 0; index < keys.length - 1; index += 1) {
    const from = keys[index];
    const to = keys[index + 1];
    if (frame <= to.at) {
      const span = Math.max(1, to.at - from.at);
      return blendPoses(from.pose, to.pose, ease(clamp01((frame - from.at) / span)));
    }
  }
  return keys[keys.length - 1].pose;
};

/** Parpadeo: pulso corto y determinista dentro de una ventana de frames. */
export const blinkAt = (frame: number, frames: number[], length = 5): number => {
  let value = 0;
  frames.forEach((start) => {
    if (frame >= start && frame <= start + length) {
      const t = (frame - start) / length;
      value = Math.max(value, Math.sin(Math.PI * t));
    }
  });
  return value;
};

/** Respiración sutil: sube y baja sin cambiar la pose base. */
export const breathAt = (frame: number, fps: number, amplitude = 0.006): number =>
  Math.sin((frame / fps) * Math.PI * 0.9) * amplitude;
