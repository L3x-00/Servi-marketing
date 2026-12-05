import { AbsoluteFill, Audio, Sequence, staticFile } from "remotion";
import { TransitionSeries, linearTiming } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { Escena1_Logo } from "./escenas/presentacion/Escena1_Logo";
import { Escena2_Slogan } from "./escenas/presentacion/Escena2_Slogan";
import { Escena3_Beneficios } from "./escenas/presentacion/Escena3_Beneficios";
import { Escena4_PlayStore } from "./escenas/presentacion/Escena4_PlayStore";

// Presentacion de marca 15s (450f). Duraciones suman 504; 3 transiciones de 18f
// se solapan (-54) => 450f netos. Cada escena arranca en frame global 0/120/240/360.
//
// Voz en off: placeholder generado con Microsoft Helena (es-ES) con pitch bajado,
// porque Windows no tiene voz masculina instalada. Para la voz masculina real,
// reemplaza los archivos public/vo/*.wav (mismos nombres) por tus grabaciones.
const VO = [
  { src: "vo/seg1.wav", from: 24 }, // "Servi."
  { src: "vo/seg2.wav", from: 123 }, // "Servicios de confianza, cerca de ti."
  { src: "vo/seg3a.wav", from: 242 }, // "Profesionales verificados"
  { src: "vo/seg3b.wav", from: 297 }, // "Calificaciones reales"
  { src: "vo/seg3c.wav", from: 349 }, // "Pago facil con Yape"
  { src: "vo/seg4.wav", from: 398 }, // "Descarga Servi en Google Play"
];

export const ServiPresentacion: React.FC = () => {
  return (
    <AbsoluteFill className="bg-[#1A1A1A]">
      {/* Voz en off sincronizada (sin musica de fondo) */}
      {VO.map((v, i) => (
        <Sequence key={i} from={v.from}>
          <Audio src={staticFile(v.src)} />
        </Sequence>
      ))}

      <TransitionSeries>
        <TransitionSeries.Sequence durationInFrames={138}>
          <Escena1_Logo />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition
          presentation={fade()}
          timing={linearTiming({ durationInFrames: 18 })}
        />
        <TransitionSeries.Sequence durationInFrames={138}>
          <Escena2_Slogan />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition
          presentation={fade()}
          timing={linearTiming({ durationInFrames: 18 })}
        />
        <TransitionSeries.Sequence durationInFrames={138}>
          <Escena3_Beneficios />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition
          presentation={fade()}
          timing={linearTiming({ durationInFrames: 18 })}
        />
        <TransitionSeries.Sequence durationInFrames={90}>
          <Escena4_PlayStore />
        </TransitionSeries.Sequence>
      </TransitionSeries>
    </AbsoluteFill>
  );
};
