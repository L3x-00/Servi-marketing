"""Pipeline 3D de Servi.

Paquete que corre *dentro* de Blender (bpy). No importar desde Node ni desde
Python de sistema: `blender --background --python <script>`.

Módulos:

- `paths`      rutas canónicas del proyecto (storage, renders, exports).
- `meshkit`    construcción de malla por barrido de perfiles (quads reales).
- `materials`  materiales PBR procedurales para EEVEE.
- `character`  el gasfitero piloto: cuerpo, rostro, vestuario, herramientas.
- `rig`        esqueleto, pesos analíticos y pruebas de deformación.
- `studio`     luces, cámaras y ajustes de render EEVEE.
- `qa`         métricas y validaciones propias (complementa blender-asset-qa).
"""

__all__ = ["paths", "meshkit", "materials", "character", "rig", "studio", "qa"]
