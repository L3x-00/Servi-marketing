import {
  AbsoluteFill,
  Img,
  staticFile,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

const LETTERS = ["S", "e", "r", "v", "i"];

// Escena 1 (0-4s): fondo oscuro, logo fade-in + scale, nombre "Servi" letra por letra.
export const Escena1_Logo: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const logoIn = spring({ frame, fps, config: { damping: 14, mass: 0.9 } });
  const logoScale = interpolate(logoIn, [0, 1], [0.6, 1]);

  return (
    <AbsoluteFill className="bg-[#1A1A1A] items-center justify-center font-sans">
      <div style={{ opacity: logoIn, transform: `scale(${logoScale})` }}>
        <Img
          src={staticFile("servi.png")}
          className="w-[420px] h-[420px] object-contain drop-shadow-2xl"
        />
      </div>

      <div className="flex mt-6">
        {LETTERS.map((l, i) => {
          const s = spring({
            frame: frame - (30 + i * 6),
            fps,
            config: { damping: 16 },
          });
          const y = interpolate(s, [0, 1], [24, 0]);
          return (
            <span
              key={i}
              style={{ opacity: s, transform: `translateY(${y}px)` }}
              className="text-[96px] font-extrabold text-white tracking-tight"
            >
              {l}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
