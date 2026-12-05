import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// Escena 4 (20-25s): estrellas de calificacion que aparecen con pop.
// Nota: nombre de archivo "Pago" segun la lista solicitada; el contenido es
// calificaciones/reseñas conforme a la descripcion de la Escena 4.
export const Escena4_Pago: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const textIn = spring({ frame: frame - 70, fps, config: { damping: 16 } });

  return (
    <AbsoluteFill className="bg-gradient-to-b from-white to-[#FDECDD] font-sans items-center justify-center px-16">
      <div className="bg-white rounded-[48px] shadow-2xl px-16 py-20 w-[860px] flex flex-col items-center">
        <div className="flex gap-4 mb-12">
          {[0, 1, 2, 3, 4].map((i) => {
            const s = spring({
              frame: frame - (12 + i * 14),
              fps,
              config: { damping: 9, mass: 0.5 },
            });
            const rot = interpolate(s, [0, 1], [-90, 0]);
            return (
              <span
                key={i}
                style={{
                  transform: `scale(${s}) rotate(${rot}deg)`,
                  opacity: s,
                }}
                className="text-[110px] leading-none"
              >
                ⭐
              </span>
            );
          })}
        </div>
        <h2
          style={{
            opacity: textIn,
            transform: `translateY(${interpolate(textIn, [0, 1], [30, 0])}px)`,
          }}
          className="text-[56px] font-extrabold text-[#1A1A1A] text-center leading-tight"
        >
          Califica y comparte
          <br />
          tu experiencia
        </h2>
      </div>
    </AbsoluteFill>
  );
};
