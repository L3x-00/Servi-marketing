import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// Escena 3 (8-12s): fondo blanco con acentos naranjas; 3 beneficios con check animado.
const ITEMS = [
  { t: "Profesionales verificados", start: 2 }, // ~8s
  { t: "Calificaciones reales", start: 57 }, // ~9.9s
  { t: "Pago fácil con Yape", start: 109 }, // ~11.6s
];

export const Escena3_Beneficios: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <AbsoluteFill className="bg-white items-center justify-center font-sans px-20 overflow-hidden">
      {/* acentos naranjas sutiles */}
      <div className="absolute -top-40 -right-40 w-[400px] h-[400px] rounded-full bg-[#E07B39]/10" />
      <div className="absolute -bottom-52 -left-40 w-[520px] h-[520px] rounded-full bg-[#E07B39]/10" />
      <div className="absolute top-[12%] left-[12%] w-[70px] h-[70px] rounded-full border-[7px] border-[#E07B39]/20" />
      <div className="absolute bottom-[14%] right-[14%] w-[46px] h-[46px] rounded-full bg-[#E07B39]/20" />

      <div className="flex flex-col gap-16 relative z-10">
        {ITEMS.map((it, i) => {
          const s = spring({
            frame: frame - it.start,
            fps,
            config: { damping: 14, mass: 0.7 },
          });
          const check = spring({
            frame: frame - it.start,
            fps,
            config: { damping: 10, mass: 0.5 },
          });
          const x = interpolate(s, [0, 1], [60, 0]);
          return (
            <div
              key={i}
              style={{ opacity: s, transform: `translateX(${x}px)` }}
              className="flex items-center gap-8"
            >
              <div
                style={{ transform: `scale(${check})` }}
                className="flex items-center justify-center w-[100px] h-[100px] rounded-full bg-[#E07B39] shrink-0"
              >
                <span className="text-white text-[54px] font-black leading-none">
                  ✓
                </span>
              </div>
              <span className="text-[58px] font-bold text-[#1A1A1A]">
                {it.t}
              </span>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
