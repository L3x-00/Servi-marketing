"""Elenco cartoon Servi sobre bases Quaternius CC0 (FASE 4.6.4).

Cada ficha alimenta `blender/scripts/build_cartoon_cast.py`, que abre la base
original, aplica el refinamiento cartoon (`servi.cartoon`) y guarda SOLO la
variante derivada en `storage/library/quaternius/modular-men/variants/`.
Los originales nunca se escriben.

- `build = "default"`: se construye con `--all` (personaje en producción).
- `build = "manual"`: se construye solo con `--character <id>`, para revisión.

La paleta respeta las fichas de `docs/produccion/PERSONAJES.md`; el naranja de
marca queda reservado a acentos, salvo el chaleco de seguridad del electricista
aprobado en la revisión P2 (es ropa de trabajo, no vestimenta de marca).

Añadir un oficio nuevo = añadir una ficha acá y documentarla en
`docs/produccion/P2C_CARTOON_REFINADO.md` antes de producirlo.
"""
from . import materials as _M


def _lin(hex_color):
    """Hex sRGB -> RGB lineal (lo que espera Base Color)."""
    return _M._srgb(hex_color)


CAST = {
    "electricista": {
        "id": "electricista",
        "label": "Electricista",
        "build": "default",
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
        "campaigns": ["p2-cartoon-electricista"],
        "notes": ("Variante cartoon del Worker de Modular Men. La revisión P2 "
                  "aprobó escenario, iluminación, composición y dirección; la "
                  "fase 4.6.4 refina el personaje (superficies, rostro, manos, "
                  "vestuario y materiales mate)."),
    },
    "gasfitero": {
        "id": "gasfitero",
        "label": "Gasfitero (Mateo 3D)",
        "build": "manual",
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
        "build": "manual",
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
}
