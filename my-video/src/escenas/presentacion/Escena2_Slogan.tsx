import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// Escena 2 (4-8s): degradado naranja->blanco. Slogan frase por frase, fade-in desde abajo.
export const Escena2_Slogan: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const p1 = spring({ frame: frame - 4, fps, config: { damping: 18 } }); // 4-6s
  const p2 = spring({ frame: frame - 62, fps, config: { damping: 18 } }); // 6-8s

  return (
    <AbsoluteFill className="bg-gradient-to-b from-[#E07B39] to-white items-center justify-center font-sans px-20 text-center">
      <h1
        style={{
          opacity: p1,
          transform: `translateY(${interpolate(p1, [0, 1], [40, 0])}px)`,
        }}
        className="text-[74px] font-extrabold text-[#1A1A1A] leading-tight"
      >
        Servicios de confianza,
      </h1>
      <h1
        style={{
          opacity: p2,
          transform: `translateY(${interpolate(p2, [0, 1], [40, 0])}px)`,
        }}
        className="text-[74px] font-extrabold text-[#1A1A1A] leading-tight mt-4"
      >
        cerca de ti
      </h1>
    </AbsoluteFill>
  );
};
