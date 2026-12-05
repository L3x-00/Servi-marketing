import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// Escena 3 (12-20s): mapa estilizado de Huancayo con pines que caen + pulso.
const PINS = [
  { x: 0.26, y: 0.28, delay: 8 },
  { x: 0.63, y: 0.22, delay: 18 },
  { x: 0.45, y: 0.47, delay: 28 },
  { x: 0.72, y: 0.6, delay: 38 },
  { x: 0.33, y: 0.68, delay: 48 },
];

export const Escena3_Mapa: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const textIn = spring({ frame, fps, config: { damping: 16 } });

  // pulso ciclico compartido
  const pulse = (frame % 40) / 40;
  const pulseScale = interpolate(pulse, [0, 1], [0.6, 1.9]);
  const pulseOp = interpolate(pulse, [0, 1], [0.5, 0]);

  return (
    <AbsoluteFill className="bg-white font-sans items-center">
      <div
        style={{
          opacity: textIn,
          transform: `translateY(${interpolate(textIn, [0, 1], [-30, 0])}px)`,
        }}
        className="pt-24 px-16 text-center z-10"
      >
        <h2 className="text-[58px] font-extrabold text-[#1A1A1A]">
          Encuentra servicios <span className="text-[#E07B39]">cerca de ti</span>
        </h2>
        <p className="text-[38px] text-neutral-500 mt-3 font-semibold">
          📍 Huancayo
        </p>
      </div>

      <div className="relative mt-14 w-[900px] h-[1120px] rounded-[48px] overflow-hidden bg-[#EAF3EA] shadow-2xl border-[6px] border-white">
        {/* calles */}
        <div className="absolute top-[20%] left-0 w-full h-[26px] bg-white/70 -rotate-3" />
        <div className="absolute top-[55%] left-0 w-full h-[30px] bg-white/70 rotate-2" />
        <div className="absolute top-[78%] left-0 w-full h-[20px] bg-white/60 rotate-1" />
        <div className="absolute top-0 left-[30%] h-full w-[26px] bg-white/70 rotate-3" />
        <div className="absolute top-0 left-[68%] h-full w-[22px] bg-white/70 -rotate-2" />
        {/* rio */}
        <div className="absolute top-0 left-[48%] h-full w-[40px] bg-[#9CC4E4]/70 rotate-6" />

        {PINS.map((p, i) => {
          const s = spring({
            frame: frame - p.delay,
            fps,
            config: { damping: 11, mass: 0.6 },
          });
          const drop = interpolate(s, [0, 1], [-280, 0]);
          return (
            <div
              key={i}
              className="absolute"
              style={{ left: `${p.x * 100}%`, top: `${p.y * 100}%` }}
            >
              {/* pulso en la punta */}
              <div
                className="absolute rounded-full bg-[#E07B39]"
                style={{
                  width: 60,
                  height: 60,
                  left: -30,
                  top: -30,
                  transform: `scale(${pulseScale})`,
                  opacity: s > 0.85 ? pulseOp : 0,
                }}
              />
              {/* pin que cae */}
              <div
                className="absolute text-[80px] leading-none"
                style={{
                  left: -34,
                  top: -86,
                  transform: `translateY(${drop}px)`,
                  opacity: s,
                }}
              >
                📍
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
