import {
  AbsoluteFill,
  Img,
  staticFile,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// Homenaje al badge "Disponible en Google Play" (SVG inline, sin assets externos).
const GooglePlayBadge: React.FC = () => (
  <div className="flex items-center gap-5 bg-black rounded-2xl px-10 py-5 border border-white/20 shadow-2xl">
    <svg width="58" height="64" viewBox="0 0 512 512">
      <polygon points="48,40 300,256 48,256" fill="#00D95F" />
      <polygon points="48,256 300,256 48,472" fill="#F5413D" />
      <polygon points="48,40 468,256 300,256" fill="#00C3FF" />
      <polygon points="48,472 468,256 300,256" fill="#FFCE00" />
    </svg>
    <div className="text-left leading-tight">
      <div className="text-white/70 text-[22px] tracking-wide">DISPONIBLE EN</div>
      <div className="text-white text-[42px] font-bold -mt-1">Google Play</div>
    </div>
  </div>
);

// Escena 5 (25-30s): logo final + tagline + badge de Google Play.
export const Escena5_Final: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const logoIn = spring({ frame, fps, config: { damping: 12, mass: 0.8 } });
  const textIn = spring({ frame: frame - 18, fps, config: { damping: 16 } });
  const badgeIn = spring({ frame: frame - 40, fps, config: { damping: 14 } });
  const float = Math.sin(frame / 20) * 8;

  return (
    <AbsoluteFill className="bg-[#1A1A1A] font-sans items-center justify-center px-16">
      <div className="absolute w-[900px] h-[900px] rounded-full bg-[#E07B39] blur-[180px] opacity-40" />

      <div className="relative flex flex-col items-center">
        <div
          style={{
            transform: `translateY(${float}px) scale(${interpolate(logoIn, [0, 1], [0.6, 1])})`,
            opacity: logoIn,
          }}
        >
          <Img
            src={staticFile("servi.png")}
            className="w-[360px] h-[360px] object-contain drop-shadow-2xl"
          />
        </div>

        <h1
          style={{
            opacity: textIn,
            transform: `translateY(${interpolate(textIn, [0, 1], [30, 0])}px)`,
          }}
          className="text-[54px] font-extrabold text-white text-center leading-tight mt-2 max-w-[900px]"
        >
          Todo lo que necesitas
          <br />
          en un solo lugar
        </h1>

        <div
          style={{
            opacity: badgeIn,
            transform: `scale(${interpolate(badgeIn, [0, 1], [0.8, 1])})`,
          }}
          className="mt-14"
        >
          <GooglePlayBadge />
        </div>
      </div>
    </AbsoluteFill>
  );
};
