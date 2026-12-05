import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// Escena 2 (5-12s): categorias de servicios entran una por una.
const CATS = [
  { icon: "⚡", label: "Electricistas", color: "#F4B740" },
  { icon: "🔧", label: "Gasfiteros", color: "#3B82F6" },
  { icon: "🎨", label: "Pintores", color: "#E07B39" },
];

export const Escena2_Categorias: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const titleIn = spring({ frame, fps, config: { damping: 16 } });

  return (
    <AbsoluteFill className="bg-[#1A1A1A] items-center justify-center font-sans px-16">
      <h2
        style={{
          opacity: titleIn,
          transform: `translateY(${interpolate(titleIn, [0, 1], [-30, 0])}px)`,
        }}
        className="text-[58px] font-extrabold text-white text-center mb-20"
      >
        Todo tipo de <span className="text-[#E07B39]">profesionales</span>
      </h2>

      <div className="flex flex-col gap-10 w-full items-center">
        {CATS.map((c, i) => {
          const s = spring({
            frame: frame - (18 + i * 26),
            fps,
            config: { damping: 13, mass: 0.7 },
          });
          const x = interpolate(s, [0, 1], [-560, 0]);
          return (
            <div
              key={c.label}
              style={{ transform: `translateX(${x}px)`, opacity: s }}
              className="flex items-center gap-8 bg-white rounded-3xl px-12 py-8 w-[820px] shadow-2xl"
            >
              <div
                className="flex items-center justify-center rounded-2xl w-[120px] h-[120px] text-[70px]"
                style={{ backgroundColor: c.color + "22" }}
              >
                {c.icon}
              </div>
              <span className="text-[52px] font-bold text-[#1A1A1A]">
                {c.label}
              </span>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
