import {
  AbsoluteFill,
  Img,
  staticFile,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// Escena 4 (12-15s): fondo oscuro; logo + slogan pequeño + Google Play.
// Todo con fade-in suave en los ultimos 2s (frame local 30-60 => global 390-420).
export const Escena4_PlayStore: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const appear = interpolate(frame, [30, 60], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const logoIn = spring({ frame: frame - 30, fps, config: { damping: 16 } });

  return (
    <AbsoluteFill className="bg-[#1A1A1A] items-center justify-between font-sans py-44">
      <div className="flex-1 flex flex-col items-center justify-center">
        <div
          style={{
            opacity: logoIn,
            transform: `scale(${interpolate(logoIn, [0, 1], [0.8, 1])})`,
          }}
        >
          <Img
            src={staticFile("servi.png")}
            className="w-[300px] h-[300px] object-contain drop-shadow-2xl"
          />
        </div>
        <p
          style={{ opacity: appear }}
          className="text-[38px] text-white/80 font-semibold mt-2 text-center px-16"
        >
          Servicios de confianza, cerca de ti
        </p>
      </div>

      {/* Google Play minimalista (blanco) */}
      <div style={{ opacity: appear }} className="flex items-center gap-5 pb-8">
        <svg width="46" height="52" viewBox="0 0 512 512">
          <path
            d="M56 44 L300 256 L56 468 Z"
            stroke="white"
            strokeWidth="34"
            strokeLinejoin="round"
            fill="none"
          />
        </svg>
        <span className="text-white text-[34px] font-medium tracking-wide">
          Disponible en Google Play
        </span>
      </div>
    </AbsoluteFill>
  );
};
