import { AbsoluteFill, Audio, staticFile, interpolate } from "remotion";
import { TransitionSeries, linearTiming } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { slide } from "@remotion/transitions/slide";
import { Escena1_Logo } from "./escenas/Escena1_Logo";
import { Escena2_Categorias } from "./escenas/Escena2_Categorias";
import { Escena3_Mapa } from "./escenas/Escena3_Mapa";
import { Escena4_Pago } from "./escenas/Escena4_Pago";
import { Escena5_Final } from "./escenas/Escena5_Final";

// Secuencia completa del anuncio. Duraciones suman 980; las 4 transiciones de 20f
// se solapan (-80) => 900 frames netos = 30s exactos.
export const AnuncioComposicion: React.FC = () => {
  return (
    <AbsoluteFill className="bg-[#1A1A1A]">
      {/* Musica de fondo (placeholder generado). Reemplaza public/musica.mp3 por tu pista. */}
      <Audio
        src={staticFile("musica.mp3")}
        volume={(f) =>
          interpolate(f, [0, 45, 855, 900], [0, 0.55, 0.55, 0], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          })
        }
      />

      <TransitionSeries>
        <TransitionSeries.Sequence durationInFrames={160}>
          <Escena1_Logo />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={fade()}
          timing={linearTiming({ durationInFrames: 20 })}
        />

        <TransitionSeries.Sequence durationInFrames={220}>
          <Escena2_Categorias />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={slide({ direction: "from-right" })}
          timing={linearTiming({ durationInFrames: 20 })}
        />

        <TransitionSeries.Sequence durationInFrames={250}>
          <Escena3_Mapa />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={fade()}
          timing={linearTiming({ durationInFrames: 20 })}
        />

        <TransitionSeries.Sequence durationInFrames={165}>
          <Escena4_Pago />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={fade()}
          timing={linearTiming({ durationInFrames: 20 })}
        />

        <TransitionSeries.Sequence durationInFrames={185}>
          <Escena5_Final />
        </TransitionSeries.Sequence>
      </TransitionSeries>
    </AbsoluteFill>
  );
};
