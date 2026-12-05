/**
 * Tokens de marca de Servi.
 *
 * Origen de cada valor:
 * - cream y warmDark: `docs/MARCA_SERVI.md` y `config/brand.yaml` (valores oficiales documentados).
 * - orange, amber, orangeDeep, amberLight: muestreados del logo oficial
 *   `storage/assets/brand/logos/Servi-logo-sin-fondo.png` (gradiente del isotipo).
 *   Método: píxeles con alfa > 240 y saturación HSV > 0.5, ordenados por valor;
 *   orange = percentil 25 (#FB6103), amber = percentil 90 (#FEA521).
 *   No se inventaron colores: si el archivo oficial de identidad define otros
 *   valores, este archivo debe actualizarse desde ese archivo.
 *
 * El verde de verificación no se define aquí a propósito: según
 * `docs/MARCA_SERVI.md` solo comunica estados reales de verificación y todavía
 * no existe un valor oficial confirmado.
 */

export const colors = {
  cream: '#FAF7F2',
  warmDark: '#0D0B08',
  orange: '#FB6103',
  orangeDeep: '#D95102',
  amber: '#FEA521',
  amberLight: '#FEDD57',
  ink: '#1A1A1A',
  paper: '#FFFFFF',
  shadow: 'rgba(13, 11, 8, 0.18)',
  shadowStrong: 'rgba(13, 11, 8, 0.32)'
} as const;

/**
 * Tipografías provisionales.
 *
 * Servi todavía no tiene un archivo tipográfico oficial en el repositorio.
 * - display: Bahnschrift (incluida en Windows). Aporta un tono técnico y
 *   editorial, con buen rendimiento en titulares grandes.
 * - body: Segoe UI Variable / Segoe UI para textos de apoyo.
 *
 * Ambas son pilas de sistema: no se descargan fuentes y el render es local.
 * Cuando exista la tipografía oficial se agrega el archivo en
 * `remotion/public/fonts` y se reemplazan estos tokens.
 */
export const fonts = {
  display: '"Bahnschrift", "Segoe UI Variable Display", "Segoe UI", system-ui, -apple-system, sans-serif',
  body: '"Segoe UI Variable Text", "Segoe UI", system-ui, -apple-system, sans-serif',
  mono: '"Cascadia Mono", "Consolas", ui-monospace, monospace'
} as const;

export const weights = {
  regular: 400,
  medium: 500,
  semibold: 600,
  bold: 700
} as const;

export const radius = {
  sm: 12,
  md: 24,
  lg: 36,
  pill: 999
} as const;

export const shadow = {
  card: `0 40px 90px ${colors.shadow}`,
  cardStrong: `0 60px 130px ${colors.shadowStrong}`,
  text: '0 4px 24px rgba(13, 11, 8, 0.35)'
} as const;

/** Gradiente de marca derivado del isotipo; se usa con moderación. */
export const gradients = {
  warm: `linear-gradient(135deg, ${colors.orange} 0%, ${colors.amber} 100%)`,
  dark: `linear-gradient(160deg, ${colors.warmDark} 0%, #1C1710 60%, #241C12 100%)`,
  cream: `linear-gradient(180deg, ${colors.cream} 0%, #F1EBE1 100%)`
} as const;
