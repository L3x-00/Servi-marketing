import "./index.css";
import { Composition } from "remotion";
import { AnuncioComposicion } from "./AnuncioComposicion";
import { ServiPresentacion } from "./ServiPresentacion";

// Dos videos verticales 1080x1920 @30fps.
export const RemotionRoot: React.FC = () => {
  return (
    <>
      {/* Anuncio 30s (categorias + mapa + estrellas) */}
      <Composition
        id="AnuncioServi"
        component={AnuncioComposicion}
        durationInFrames={900}
        fps={30}
        width={1080}
        height={1920}
      />
      {/* Presentacion de marca 15s (logo + slogan + beneficios + Play Store) */}
      <Composition
        id="ServiPresentacion"
        component={ServiPresentacion}
        durationInFrames={450}
        fps={30}
        width={1080}
        height={1920}
      />
    </>
  );
};
