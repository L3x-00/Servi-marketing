"""Elenco cartoon Servi sobre bases Quaternius CC0 (FASE 4.6.4 · 4.8).

Cada ficha alimenta `blender/scripts/build_cartoon_cast.py`, que abre la base
original, aplica el refinamiento cartoon (`servi.cartoon`) y guarda SOLO la
variante derivada en `storage/library/quaternius/<pack>/variants/`.
Los originales nunca se escriben.

- `build = "default"`: se construye con `--all` (personaje en producción).
- `build = "manual"`: se construye solo con `--character <id>`, para revisión.

Campos:

- `pack`: carpeta del pack en `storage/library/quaternius/` (por defecto
  `modular-men`). El builder resuelve `Individual Characters/Blends` y, si no
  existe, `Humanoid Rigs/Individual Characters/Blends`.
- `name`: nombre interno de la biblia narrativa (`ELENCO_NARRATIVO.md`). Nunca
  se muestra en pantalla ni se presenta como proveedor real.
- `face_style`: `original` (extrae ojos, cejas y boca del propio pack, como el
  electricista aprobado) u `overlay` (kit cartoon geométrico de 4.6.4, para
  bases cuyo pack no trae materiales de rostro separados).

La paleta respeta las fichas de `docs/produccion/PERSONAJES.md`; el naranja de
marca queda reservado a acentos, salvo el chaleco de seguridad del electricista
aprobado en la revisión P2 (es ropa de trabajo, no vestimenta de marca).

Añadir un personaje nuevo = añadir una ficha acá y documentarla en
`docs/produccion/ELENCO_NARRATIVO.md` antes de producirlo.
"""
from . import materials as _M


def _lin(hex_color):
    """Hex sRGB -> RGB lineal (lo que espera Base Color)."""
    return _M._srgb(hex_color)


CAST = {
    "electricista": {
        "id": "electricista",
        "label": "Electricista",
        "name": "Rafa",
        "build": "default",
        "pack": "modular-men",
        "base": "Worker",
        "blend_out": "Servi-Electricista-Cartoon.blend",
        # Valores aprobados en el piloto P2 (blender/scripts/p2/build_scene.py)
        "palette": [
            ("Worker_Vest", (0.86, 0.24, 0.012), 0.78),   # chaleco naranja
            ("Worker_Yellow", (0.80, 0.73, 0.62), 0.65),  # casco crema
            ("Brown", (0.045, 0.075, 0.105), 0.85),       # pantalón azul noche
            ("Brown2", (0.03, 0.05, 0.07), 0.85),         # botas / detalle oscuro
        ],
        "face": {"eye_scale": 1.0, "smile": 1.0, "head_scale": 1.06,
                 "cheeks": True},
        "roles": ["personaje", "electricista"],
        "campaigns": ["p2-cartoon-electricista", "p3-gag-pilotos"],
        "notes": ("Variante cartoon del Worker de Modular Men. La revisión P2 "
                  "aprobó escenario, iluminación, composición y dirección; la "
                  "fase 4.6.4 refina el personaje (superficies, rostro, manos, "
                  "vestuario y materiales mate)."),
    },
    "gasfitero": {
        "id": "gasfitero",
        "label": "Gasfitero (Mateo 3D)",
        "name": "Mateo",
        "build": "manual",
        "pack": "modular-men",
        "base": "Worker",
        "blend_out": "Servi-Gasfitero-Cartoon.blend",
        # PERSONAJES.md · ficha 01 Mateo: polo azul acero, gorra azul, pantalón gris
        "palette": [
            ("Worker_Vest", _lin("#4E7FA6"), 0.80),
            ("Worker_Yellow", _lin("#3C6989"), 0.65),
            ("Brown", _lin("#2F3A45"), 0.85),
            ("Brown2", _lin("#1F242B"), 0.85),
        ],
        "face": {"eye_scale": 1.05, "smile": 1.0, "head_scale": 1.06,
                 "cheeks": False},
        "roles": ["personaje", "gasfitero"],
        "campaigns": [],
        "notes": ("Borrador 3D de Mateo (PERSONAJES.md 01): casco recolorado "
                  "en azul acero a falta de gorra en el pack; su firma final "
                  "(gorra + llave) requiere una prenda propia. Requiere "
                  "revisión de arte antes de producir."),
    },
    "tecnico": {
        "id": "tecnico",
        "label": "Técnico",
        "name": "Técnico",
        "build": "manual",
        "pack": "modular-men",
        "base": "Worker",
        "blend_out": "Servi-Tecnico-Cartoon.blend",
        "palette": [
            ("Worker_Vest", _lin("#3E7C74"), 0.80),
            ("Worker_Yellow", _lin("#43484E"), 0.65),
            ("Brown", _lin("#2A2E34"), 0.85),
            ("Brown2", _lin("#20242A"), 0.85),
        ],
        "face": {"eye_scale": 1.0, "smile": 1.0, "head_scale": 1.06,
                 "cheeks": False},
        "roles": ["personaje", "tecnico"],
        "campaigns": [],
        "notes": ("Borrador: técnico de servicio con chaleco verde azulado y "
                  "casco grafito, siguiendo la recomendación de reutilización "
                  "del documento P2. Requiere revisión de arte antes de "
                  "producir."),
    },
    "doris": {
        "id": "doris",
        "label": "Clienta (Doris)",
        "name": "Doris",
        "build": "manual",
        "pack": "modular-women",
        "base": "Casual",
        "blend_out": "Servi-Doris-Cartoon.blend",
        # Clienta civil: ciruela cálido, prenda clara y calzado grafito.
        # Evita el naranja de marca y el azul de trabajo de Rafa y Mateo.
        "palette": [
            ("Orange", _lin("#8C4A5C"), 0.80),     # blusa / prenda principal
            ("White", _lin("#EFE4D4"), 0.75),      # prenda clara
            ("Grey", _lin("#3C4148"), 0.85),       # calzado
            ("Hair_Blond", _lin("#3A2A22"), 0.80),  # pelo
            ("Hair_Brown", _lin("#3A2A22"), 0.80),  # cejas (mismo tono)
        ],
        "face": {"eye_scale": 1.05, "smile": 1.0, "head_scale": 1.08,
                 "cheeks": True,
                 # El pack no usa los nombres convencionales: los ojos son
                 # `Brown` y las cejas `Hair_Brown` (el pelo es `Hair_Blond`).
                 "materials": {"Brown": "eye", "Hair_Brown": "brow"}},
        # El pelo va modelado como conchas dentro de la malla de la cabeza.
        # Se separa para suavizar el cráneo sin hundir los mechones en la cara.
        "hair": ["Hair_Blond"],
        # El pack femenino trae ojos y cejas como islas propias pero con nombres
        # no convencionales y no modela boca: se extraen los originales y se
        # añade la sonrisa procedural sobre la superficie del rostro.
        "roles": ["personaje", "clienta"],
        "campaigns": [],
        "notes": ("Clienta civil sobre Ultimate Modular Women (CC0), rig de 62 "
                  "huesos compatible con AnimKit. Ojos y cejas se extraen del "
                  "pack (materiales `Brown` y `Hair_Brown`); la boca se añade "
                  "como `SRVC_Smile` porque el pack no la modela. Pendiente de "
                  "revisión artística antes de producción."),
    },
    "bruno": {
        "id": "bruno",
        "label": "Cliente (Bruno)",
        "name": "Bruno",
        "build": "manual",
        "pack": "modular-men",
        "base": "Casual_2",
        "blend_out": "Servi-Bruno-Cartoon.blend",
        # Cliente civil: verde oliva, pantalón gris azulado, zapatos oscuros.
        "palette": [
            ("LightBrown", _lin("#5F7F5C"), 0.80),  # polo
            ("LightBlue", _lin("#39444F"), 0.85),   # pantalón
            ("Red_Dark", _lin("#2A2622"), 0.85),    # zapatos
            ("White", _lin("#E8E2D6"), 0.75),       # suela / detalle
            ("Hair", _lin("#33261E"), 0.80),        # pelo
            ("Eyebrows", _lin("#33261E"), 0.80),    # cejas (mismo tono)
        ],
        "face": {"eye_scale": 1.08, "smile": 1.05, "head_scale": 1.07,
                 "cheeks": True},
        # Pelo corto modelado como conchas dentro de la cabeza: se separa para
        # poder suavizar el cráneo sin hundir el peinado en la frente.
        "hair": ["Hair"],
        "roles": ["personaje", "cliente"],
        "campaigns": [],
        "notes": ("Cliente civil sobre Modular Men `Casual_2` (CC0), mismo rig "
                  "de 62 huesos que el electricista. Rostro extraído del pack. "
                  "Pendiente de revisión artística antes de producción."),
    },
}
