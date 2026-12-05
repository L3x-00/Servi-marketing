import {
  AbsoluteFill,
  Img,
  staticFile,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// Escena 1 (0-5s): logo Servi entra con degradado naranja->blanco + hook de texto.
export const Escena1_Logo: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const logoIn = spring({ frame, fps, config: { damping: 12, mass: 0.8 } });
  const logoScale = interpolate(logoIn, [0, 1], [0.4, 1]);
  const float = Math.sin(frame / 18) * 10;

  const textIn = spring({ frame: frame - 22, fps, config: { damping: 16 } });
  const textY = interpolate(textIn, [0, 1], [40, 0]);

  return (
    <AbsoluteFill className="bg-gradient-to-b from-[#E07B39] to-white items-center justify-center font-sans">
      <div
        style={{
          transform: `translateY(${float}px) scale(${logoScale})`,
          opacity: logoIn,
        }}
      >
        <Img
          src={staticFile("servi.png")}
          className="w-[440px] h-[440px] object-contain drop-shadow-2xl"
        />
      </div>

      <div
        style={{ transform: `translateY(${textY}px)`, opacity: textIn }}
        className="mt-10 px-20 text-center"
      >
        <h1 className="text-[66px] leading-tight font-extrabold text-[#1A1A1A]">
          ¿Necesitas un profesional de confianza?
        </h1>
      </div>
    </AbsoluteFill>
  );
};
