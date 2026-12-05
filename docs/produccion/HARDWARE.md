# Hardware disponible para producción audiovisual

Auditoría del equipo de producción. Todos los valores se midieron en la máquina de trabajo el **2026-12-02**; no son estimaciones de catálogo.

## Resumen

| Componente | Valor medido | Lectura para producción |
|---|---|---|
| Sistema | Windows 11 Home Single Language 10.0.26300 | Compatible con Remotion, FFmpeg, Piper y Blender. |
| CPU | Intel Core i5-10300H @ 2,50 GHz · 4 núcleos / 8 hilos | Suficiente para 2D, audio y TTS liviano. Limitante para render 3D y para IA generativa local. |
| RAM | 15,9 GB totales · 1,2 GB libres en la medición | El equipo estaba cargado al medir. 16 GB es el techo real; condiciona modelos grandes. |
| GPU 1 | Intel UHD Graphics (integrada) · 1 GB compartidos | Solo salida de pantalla. No se usa para compute. |
| GPU 2 | NVIDIA GeForce GTX 1650 · 4 GB VRAM · driver 32.0.16.1742 | Turing, compute capability 7.5. Sin tensor cores. Es la GPU de trabajo. |
| CUDA | UMD 13.4 (driver 617.42) | El driver está actualizado; el límite es la VRAM, no el driver. |
| Disco C: | 36,6 GB libres de 194,3 GB | Alcanza para dependencias y cachés, no para bibliotecas de modelos. |
| Disco D: | 121,2 GB libres de 251,8 GB | Destino natural de modelos, assets y exports. |

Herramientas presentes: Node 24.14.0, Python 3.14.6, FFmpeg/FFprobe (winget), Git, `numpy` 2.4.6, `onnxruntime` 1.32.0, `piper-tts` 1.8.0.
Herramientas ausentes: Blender, ImageMagick, SoX, FluidSynth, `torch`.

## Qué se puede hacer con este equipo

### Sí, con holgura

- **Remotion 2D a 1080 × 1920**: el corte de 840 frames se renderiza en minutos. Es el terreno donde el equipo rinde.
- **Audio**: síntesis, mezcla, `loudnorm` y procesamiento por FFmpeg son baratos en CPU.
- **TTS liviano por ONNX en CPU**: Piper (60 MB de modelo) y Kokoro 82M corren sin GPU dedicada.
- **Three.js / React Three Fiber vía WebGL**: la GTX 1650 mueve escenas simples a 1080p. Con `--gl=angle` Remotion usa la GPU; sin ese flag cae a SwiftShader (software) y el render se multiplica.

### Sí, con condiciones

- **TTS neuronal mediano por PyTorch** (Chatterbox 500M, Qwen3-TTS 1.7B): entran en 4 GB con `fp16`, pero comparten VRAM con el escritorio y con Chrome. Hay que cerrar el navegador antes de sintetizar y aceptar síntesis de segundos por frase, no tiempo real.
- **Blender headless para modelar y exportar GLB**: sí, pero **Blender no está instalado**. Modelar personajes a mano es la parte más cara en horas-persona, no en hardware.
- **Render 3D pre-renderizado a PNG con alpha y composición en 2D**: buena válvula de escape cuando la escena 3D es pesada.

### No, o solo de forma experimental

- **Generación musical local** (ACE-Step 3.5B, YuE, Stable Audio Open): 4 GB de VRAM no alcanzan para una inferencia cómoda. Con descarga a CPU y cuantización se puede intentar, pero cada clip de 30 s puede tardar decenas de minutos y el resultado no es determinista. No es un camino de producción con este equipo.
- **Generación de video local** (Wan, Hunyuan, LTX): fuera de alcance por VRAM y por tiempo.
- **Modelos 3D generativos locales** (Hunyuan3D): fuera de alcance por VRAM.

## Límites que hay que respetar

| Límite | Consecuencia práctica |
|---|---|
| 4 GB de VRAM | Un solo modelo mediano a la vez. Nada de pipelines que carguen TTS + 3D + navegador juntos. |
| 16 GB de RAM con el equipo cargado | Medir con el escritorio limpio. Un render 3D con Chrome y Blender abiertos compite por memoria. |
| Sin tensor cores | `fp16` acelera, pero no hay `bf16` rápido ni aceleración de atención. Los modelos grandes se sienten lentos. |
| 36 GB libres en C: | No instalar bibliotecas de modelos en C:. `storage/models/` en D: ya es la convención del proyecto. |
| Remotion 4 con `angle` | Fuga de memoria conocida en renders largos: conviene partir el render en tramos. |

## Cómo se vuelve a medir

```powershell
Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors
Get-CimInstance Win32_VideoController | Select-Object Name,AdapterRAM,DriverVersion
nvidia-smi
Get-PSDrive -PSProvider FileSystem | Where-Object { $_.Name -match '^[CD]$' }
python -m pip list
```

## Conclusión

El equipo es **suficiente para un sistema 2D/2.5D de nivel profesional con 3D liviano en WebGL**, y **insuficiente para IA generativa local de música, video o modelos 3D**. Cualquier propuesta que dependa de inferencia pesada local va a fallar por hardware, no por licencia.

Eso ordena las prioridades: primero exprimir Remotion (2D, 2.5D, Three.js simple), después sumar 3D real vía GLB de biblioteca, y dejar la generación por IA para la ventana gratuita de proveedores externos, con autorización.
