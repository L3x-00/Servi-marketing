"""El gasfitero piloto de Servi (Mateo).

Dirección de arte (ver `docs/produccion/DIRECCION_ARTE_3D.md`):

- Estilizado, no realista: 5 cabezas de alto, cabeza grande, manos grandes,
  pies anchos, hombros anchos. Silueta reconocible a 60 px.
- Formas construidas por barrido de perfiles con quads, subdivididas. Nada de
  "esfera + cilindro": brazos, piernas, torso y cabeza son superficies
  continuas con loops que siguen la forma.
- Vestuario de trabajo real: polo azul acero de manga corta, pantalón de
  faena, botas de seguridad, cinturón con bolsa de herramientas y gorra.
- Firma del personaje (no se toca): gorra azul + llave inglesa.
- Nada de logo, nombre, teléfono ni uniforme oficial en el modelo.

Convención: mira hacia -Y; su izquierda es +X; pies en Z = 0.
"""
import math

import bpy
from mathutils import Euler, Quaternion, Vector

from . import meshkit as mk
from . import materials as M

TAU = math.tau

# --------------------------------------------------------------------------- #
# esqueleto de referencia: las mismas coordenadas alimentan malla y rig
# --------------------------------------------------------------------------- #
J = {
    "sole": 0.000,
    "ankle": 0.105,
    "knee": 0.415,
    "crotch": 0.715,
    "hip": 0.800,
    "waist": 0.945,
    "chest": 1.135,
    "shoulder": 1.225,
    "neck": 1.285,
    "chin": 1.385,
    "mouth": 1.427,
    "nose": 1.438,
    "eye": 1.482,
    "brow": 1.512,
    "crown": 1.655,
    "hip_x": 0.088,
    "shoulder_x": 0.165,
    "elbow": (0.250, -0.015, 0.995),
    "wrist": (0.325, -0.038, 0.775),
}

N_TORSO = 32
N_LIMB = 18
N_HEAD = 36


# --------------------------------------------------------------------------- #
# torso: el polo es el torso
# --------------------------------------------------------------------------- #
TORSO_RINGS = [
    # z,     rx,    ry,    cy,     e
    (0.898, 0.139, 0.099, 0.000, 2.50),   # dentro del pantalón
    (0.945, 0.147, 0.104, 0.000, 2.55),   # cintura
    (0.992, 0.155, 0.109, 0.000, 2.60),
    (1.042, 0.164, 0.114, -0.002, 2.65),
    (1.092, 0.173, 0.118, -0.004, 2.75),
    (1.138, 0.182, 0.119, -0.004, 2.85),  # pecho
    (1.182, 0.193, 0.117, -0.002, 2.95),
    (1.216, 0.199, 0.112, 0.000, 3.00),   # línea de hombros
    (1.246, 0.180, 0.104, 0.002, 2.88),   # trapecio
    (1.270, 0.127, 0.092, 0.004, 2.60),
    (1.286, 0.093, 0.080, 0.004, 2.40),   # abertura de cuello
]


def torso(lib, coll):
    path, radii, exps = [], [], []
    for z, rx, ry, cy, e in TORSO_RINGS:
        path.append((0.0, cy, z))
        radii.append((rx, ry))
        exps.append(e)
    ob = mk.sweep("SRV_Torso", path, radii, n=N_TORSO, e=exps,
                  cap_start="ngon", cap_end="ngon",
                  material=lib["polo"], collection=coll, part="torso")
    mk.subsurf(ob, 1)
    return ob


def collar(lib, coll):
    rings = mk.rings_along([(0, 0.004, 1.268), (0, 0.004, 1.296), (0, 0.004, 1.316)],
                           [(0.083, 0.071), (0.081, 0.070), (0.079, 0.069)],
                           n=28, e=2.4)
    ob = mk.shell(rings, thickness=0.007, offset=1.0, name="SRV_Collar",
                  material=lib["polo_dark"], collection=coll, part="torso")
    mk.subsurf(ob, 1)
    return ob


def placket(lib, coll):
    """Tapeta de botones del polo: una tira y dos botones."""
    obs = []
    obs.append(mk.rounded_box("SRV_Placket", (0.0, -0.112, 1.238), (0.015, 0.007, 0.056),
                              radius=0.004, segments=2,
                              material=lib["polo_dark"], collection=coll, part="torso"))
    for z in (1.256, 1.220):
        obs.append(mk.ellipsoid(f"SRV_Button_{z:.3f}", (0.0, -0.119, z),
                                (0.0060, 0.0035, 0.0060), segs=14, rings=8,
                                material=lib["steel_dark"], collection=coll, part="torso"))
    return obs


def chest_pocket(lib, coll):
    """Bolsillo pecho con pespunte. Sin logo: no se recrea la marca."""
    ob = mk.rounded_box("SRV_Pocket", (0.070, -0.114, 1.150), (0.052, 0.009, 0.050),
                        radius=0.006, segments=2,
                        material=lib["polo_dark"], collection=coll, part="torso")
    mk.subsurf(ob, 1)
    return ob


# --------------------------------------------------------------------------- #
# brazos
# --------------------------------------------------------------------------- #
def _arm_path(side=1):
    s = side
    return [
        (s * 0.128, 0.004, 1.240),
        (s * 0.170, 0.002, 1.212),
        (s * 0.208, -0.004, 1.128),
        (s * J["elbow"][0], J["elbow"][1], J["elbow"][2]),
        (s * 0.292, -0.030, 0.882),
        (s * J["wrist"][0], J["wrist"][1], J["wrist"][2]),
    ]


def sleeve(lib, coll, side=1):
    """Manga corta pegada al hombro: no es un pompón, es ropa."""
    s = side
    tag = "L" if s > 0 else "R"
    path = [(s * 0.112, 0.004, 1.244), (s * 0.136, 0.004, 1.236),
            (s * 0.162, 0.002, 1.216), (s * 0.184, -0.001, 1.186),
            (s * 0.197, -0.004, 1.152)]
    radii = [(0.072, 0.070), (0.072, 0.070), (0.069, 0.067),
             (0.065, 0.063), (0.061, 0.059)]
    ob = mk.sweep(f"SRV_Sleeve_{tag}", path, radii, n=26, e=2.05,
                  cap_start="ngon", cap_end="ngon",
                  material=lib["polo"], collection=coll, part=f"arm_{tag}")
    mk.subsurf(ob, 1)
    cuff = mk.sweep(f"SRV_Cuff_{tag}",
                    [(s * 0.194, -0.004, 1.159), (s * 0.203, -0.006, 1.140)],
                    [(0.0635, 0.0615), (0.0620, 0.0600)], n=26, e=2.05,
                    cap_start="none", cap_end="ngon",
                    material=lib["polo_dark"], collection=coll, part=f"arm_{tag}")
    mk.subsurf(cuff, 1)
    return [ob, cuff]


def arm_skin(lib, coll, side=1):
    s = side
    tag = "L" if s > 0 else "R"
    path = [(s * 0.166, 0.003, 1.212), (s * 0.208, -0.004, 1.128),
            (s * J["elbow"][0], J["elbow"][1], J["elbow"][2]),
            (s * 0.292, -0.030, 0.882),
            (s * J["wrist"][0], J["wrist"][1], J["wrist"][2])]
    radii = [(0.058, 0.056), (0.055, 0.053), (0.046, 0.044),
             (0.048, 0.046), (0.031, 0.029)]
    ob = mk.sweep(f"SRV_Arm_{tag}", path, radii, n=N_LIMB, e=2.05,
                  cap_start="ngon", cap_end="ngon",
                  material=lib["skin"], collection=coll, part=f"arm_{tag}")
    mk.subsurf(ob, 1)
    return ob


# --------------------------------------------------------------------------- #
# manos: palma + cinco dedos con falanges
# --------------------------------------------------------------------------- #
def hand_frame(side=1):
    """Origen de la mano y sus ejes (X = pulgar→meñique, Y = palma, Z = dedos)."""
    s = side
    wrist = Vector((s * J["wrist"][0], J["wrist"][1], J["wrist"][2]))
    elbow = Vector((s * J["elbow"][0], J["elbow"][1], J["elbow"][2]))
    down = (wrist - elbow).normalized()          # dirección de los dedos
    palm_normal = Vector((0.0, -1.0, 0.0))       # palma hacia adelante
    palm_normal = (palm_normal - down * palm_normal.dot(down)).normalized()
    across = down.cross(palm_normal).normalized()  # pulgar → meñique
    if s < 0:
        across = -across
    return wrist, down, across, palm_normal


FINGERS = [
    # nombre,  desplazamiento lateral, largo total, radio base, curl
    ("index", 0.0280, 0.070, 0.0108, 0.26),
    ("middle", 0.0092, 0.076, 0.0112, 0.28),
    ("ring", -0.0096, 0.070, 0.0104, 0.32),
    ("pinky", -0.0272, 0.058, 0.0092, 0.38),
]

PALM_LEN = 0.086


def hand_joints(side=1):
    """Puntos de falange de una mano. Malla y esqueleto salen de aquí."""
    wrist, down, across, palm_n = hand_frame(side)
    out = {"wrist": wrist, "palm_end": wrist + down * PALM_LEN}
    for name, lateral, length, _radius, curl in FINGERS:
        base = wrist + down * (PALM_LEN * 0.93) + across * lateral
        pts = [base]
        d = down.copy()
        seg = length / 3.0
        for k in range(3):
            bend = Quaternion(across, curl * (0.55 + 0.25 * k))
            d = (bend @ d).normalized()
            pts.append(pts[-1] + d * seg)
        out[name] = pts
    tbase = wrist + down * 0.022 - across * 0.032 + palm_n * 0.004
    tdir = (down * 0.55 - across * 0.72 + palm_n * 0.25).normalized()
    tp = [tbase]
    d = tdir.copy()
    for _k in range(3):
        d = (Quaternion(palm_n, 0.30) @ d).normalized()
        tp.append(tp[-1] + d * 0.019)
    out["thumb"] = tp
    return out


def hand(lib, coll, side=1):
    s = side
    tag = "L" if s > 0 else "R"
    wrist, down, across, palm_n = hand_frame(s)
    joints = hand_joints(s)
    obs = []

    # palma: barrido corto con sección aplastada, más ancha en los nudillos
    path = [wrist - down * 0.014,
            wrist + down * PALM_LEN * 0.38,
            wrist + down * PALM_LEN * 0.72,
            wrist + down * PALM_LEN]
    radii = [(0.031, 0.019), (0.039, 0.022), (0.043, 0.022), (0.041, 0.021)]
    palm = mk.sweep(f"SRV_Palm_{tag}", [tuple(p) for p in path], radii,
                    n=20, e=2.5, up=tuple(palm_n), cap_start="ngon", cap_end="ngon",
                    material=lib["skin"], collection=coll, part=f"palm_{tag}")
    mk.subsurf(palm, 1)
    obs.append(palm)

    for name, _lateral, _length, radius, _curl in FINGERS:
        pts = joints[name]
        radii = [radius, radius * 0.96, radius * 0.88, radius * 0.74]
        ob = mk.sweep(f"SRV_Finger_{name}_{tag}", [tuple(p) for p in pts], radii,
                      n=12, e=2.0, up=tuple(palm_n),
                      cap_start="ngon", cap_end="pole", cap_round=(0.0, radius * 0.6),
                      material=lib["skin"], collection=coll,
                      part=f"finger_{name}_{tag}")
        mk.subsurf(ob, 1)
        obs.append(ob)

    thumb = mk.sweep(f"SRV_Thumb_{tag}", [tuple(p) for p in joints["thumb"]],
                     [0.0140, 0.0132, 0.0118, 0.0100], n=12, e=2.0, up=tuple(palm_n),
                     cap_start="ngon", cap_end="pole", cap_round=(0.0, 0.007),
                     material=lib["skin"], collection=coll, part=f"finger_thumb_{tag}")
    mk.subsurf(thumb, 1)
    obs.append(thumb)
    return obs


# --------------------------------------------------------------------------- #
# piernas y botas
# --------------------------------------------------------------------------- #
def hips(lib, coll):
    path = [(0.0, 0.0, 0.975), (0.0, 0.0, 0.930), (0.0, 0.002, 0.880),
            (0.0, 0.004, 0.830), (0.0, 0.006, 0.780), (0.0, 0.006, 0.740)]
    radii = [(0.142, 0.101), (0.148, 0.105), (0.152, 0.109),
             (0.154, 0.111), (0.150, 0.108), (0.140, 0.100)]
    exps = [2.50, 2.55, 2.60, 2.60, 2.55, 2.50]
    ob = mk.sweep("SRV_Hips", path, radii, n=N_TORSO, e=exps,
                  cap_start="ngon", cap_end="ngon",
                  material=lib["pants"], collection=coll, part="hips")
    mk.subsurf(ob, 1)
    return ob


def leg(lib, coll, side=1):
    """Pierna con muslo, rodilla y pantorrilla; deja hueco en la entrepierna."""
    s = side
    tag = "L" if s > 0 else "R"
    path = [(s * 0.084, 0.000, 0.828), (s * 0.090, -0.004, 0.700),
            (s * 0.093, -0.008, 0.560), (s * 0.096, -0.010, J["knee"]),
            (s * 0.098, 0.000, 0.300), (s * 0.100, 0.008, 0.220),
            (s * 0.101, 0.012, 0.178)]
    radii = [(0.089, 0.086), (0.083, 0.080), (0.077, 0.074), (0.066, 0.064),
             (0.070, 0.067), (0.062, 0.059), (0.057, 0.054)]
    ob = mk.sweep(f"SRV_Leg_{tag}", path, radii, n=22, e=2.15,
                  cap_start="ngon", cap_end="ngon",
                  material=lib["pants"], collection=coll, part=f"leg_{tag}")
    mk.subsurf(ob, 1)
    return ob


def boot(lib, coll, side=1):
    s = side
    tag = "L" if s > 0 else "R"
    x = s * 0.101
    obs = []
    shaft = mk.sweep(f"SRV_BootShaft_{tag}",
                     [(x, 0.014, 0.172), (x, 0.010, 0.130), (x, 0.004, 0.086)],
                     [(0.058, 0.055), (0.062, 0.059), (0.066, 0.063)],
                     n=20, e=2.3, cap_start="ngon", cap_end="none",
                     material=lib["leather"], collection=coll, part=f"foot_{tag}")
    mk.subsurf(shaft, 1)
    obs.append(shaft)

    foot = mk.sweep(f"SRV_Boot_{tag}",
                    [(x, 0.078, 0.060), (x, 0.010, 0.056), (x, -0.060, 0.050),
                     (x, -0.130, 0.046), (x, -0.172, 0.044)],
                    [(0.046, 0.058), (0.050, 0.062), (0.048, 0.060),
                     (0.040, 0.052), (0.026, 0.036)],
                    n=20, e=2.8, up=(0, 0, 1), cap_start="ngon", cap_end="pole",
                    cap_round=(0.0, 0.012),
                    material=lib["leather"], collection=coll, part=f"foot_{tag}")
    mk.subsurf(foot, 1)
    obs.append(foot)

    sole = mk.sweep(f"SRV_Sole_{tag}",
                    [(x, 0.088, 0.014), (x, 0.000, 0.012), (x, -0.080, 0.011),
                     (x, -0.160, 0.012), (x, -0.186, 0.017)],
                    [(0.016, 0.060), (0.016, 0.064), (0.015, 0.062),
                     (0.014, 0.052), (0.011, 0.034)],
                    n=20, e=3.8, cap_start="ngon", cap_end="pole",
                    cap_round=(0.0, 0.008),
                    material=lib["rubber"], collection=coll, part=f"foot_{tag}")
    mk.subsurf(sole, 1)
    obs.append(sole)
    return obs


# --------------------------------------------------------------------------- #
# cuello y cabeza
# --------------------------------------------------------------------------- #
def neck(lib, coll):
    # El cuello va por detrás del mentón: si es más ancho que la mandíbula y
    # está a la misma altura, se come el mentón y la cara inferior queda como
    # una masa lisa.
    path = [(0.0, 0.010, 1.222), (0.0, 0.008, 1.290), (0.0, 0.006, 1.372)]
    radii = [(0.062, 0.060), (0.054, 0.052), (0.048, 0.046)]
    ob = mk.sweep("SRV_Neck", path, radii, n=22, e=2.2,
                  cap_start="ngon", cap_end="ngon",
                  material=lib["skin"], collection=coll, part="neck")
    mk.subsurf(ob, 1)
    return ob


HEAD_RINGS = [
    # z,     rx,    ry,    cy,     e
    (1.372, 0.030, 0.040, 0.002, 2.15),    # base del mentón
    (1.385, 0.040, 0.054, -0.016, 2.20),   # mentón
    (1.398, 0.058, 0.068, -0.012, 2.30),
    (1.410, 0.070, 0.080, -0.007, 2.40),
    (1.423, 0.078, 0.088, -0.003, 2.50),   # boca
    (1.434, 0.088, 0.094, 0.000, 2.60),    # mejilla
    (1.444, 0.102, 0.099, 0.002, 2.70),    # base de nariz
    (1.470, 0.104, 0.101, 0.004, 2.70),    # ojos
    (1.500, 0.104, 0.102, 0.006, 2.70),    # ceja
    (1.535, 0.101, 0.101, 0.008, 2.60),    # frente
    (1.570, 0.094, 0.095, 0.010, 2.50),
    (1.600, 0.080, 0.083, 0.011, 2.42),
    (1.622, 0.058, 0.062, 0.012, 2.32),
    (1.636, 0.028, 0.032, 0.012, 2.20),
]

def face_point(x, z):
    """Superficie frontal de la cabeza en (x, z), versión analítica.

    Es la referencia teórica. En cuanto la cabeza lleva pómulos, cejas y
    sienes esculpidos, la superficie real se aparta unos milímetros de esta
    fórmula; por eso todo lo que se apoya en la cara usa `surf_y`, que
    consulta la malla ya esculpida.
    """
    zs = [r[0] for r in HEAD_RINGS]
    zz = min(max(z, zs[0]), zs[-1])
    for i in range(len(HEAD_RINGS) - 1):
        z0, rx0, ry0, cy0, e0 = HEAD_RINGS[i]
        z1, rx1, ry1, cy1, e1 = HEAD_RINGS[i + 1]
        if z0 <= zz <= z1:
            t = (zz - z0) / (z1 - z0)
            rx = rx0 + (rx1 - rx0) * t
            ry = ry0 + (ry1 - ry0) * t
            cy = cy0 + (cy1 - cy0) * t
            e = e0 + (e1 - e0) * t
            u = min(abs(x) / rx, 0.9995)
            return cy - ry * (1.0 - u ** e) ** (1.0 / e)
    return 0.0


_SURF = None


def set_surface(head_ob):
    """Fija la cabeza esculpida como referencia para ojos, labios y cejas."""
    global _SURF
    origin = Vector((0.0, -0.40, 0.0))
    forward = Vector((0.0, 1.0, 0.0))

    def sample(x, z):
        hit, loc, _n, _i = head_ob.ray_cast(Vector((x, origin.y, z)), forward)
        return loc.y if hit else face_point(x, z)

    _SURF = sample


def surf_y(x, z):
    return _SURF(x, z) if _SURF is not None else face_point(x, z)


# ojos: el ojo es una lente de almendra apoyada en la cara, no una esfera
# pegada encima. `EYE_R` y `EYE_Y` solo ubican los huesos del párpado.
EYE_X = 0.0455
EYE_Y = -0.0685
EYE_Z = J["eye"]
EYE_R = 0.0240
EYE_W = 0.0159        # media abertura horizontal
EYE_H = 0.0107        # media abertura vertical
EYE_E = 1.62          # exponente de la almendra (menos de 2 = esquinas)
EYE_BULGE = 0.0024    # cuánto sobresale el globo respecto de la cara
EYE_FILL = 0.18       # deja el borde de la lente a ras de la piel


def eye_radial(x, side=1):
    """Distancia elíptica normalizada al centro del ojo (0 = centro, 1 = borde)."""
    return math.hypot((x - side * EYE_X) / EYE_W, 0.0)


def eye_surface(x, z, side=1, lift=0.0):
    """Punto de la superficie del ojo para (x, z), hundiéndose hacia el borde."""
    v = math.hypot((x - side * EYE_X) / EYE_W, (z - EYE_Z) / EYE_H)
    vv = min(v, 1.0)
    g = max(0.0, (1.0 - vv * vv) ** 0.75 - EYE_FILL) / (1.0 - EYE_FILL)
    return surf_y(x, z) - lift - EYE_BULGE * g


def _catmull(p0, p1, p2, p3, t):
    return 0.5 * ((2.0 * p1) + (-p0 + p2) * t
                  + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t * t
                  + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t * t * t)


def head_rings(n=40):
    """Perfil del cráneo interpolado con Catmull-Rom sobre los anillos de diseño.

    La interpolación lineal dejaba un cambio de pendiente en cada anillo y se
    veía como una arruga horizontal. Suavizar la tabla entera con un filtro
    difumina también la forma: el mentón se retrasaba dos centímetros y la boca
    quedaba enterrada. Catmull-Rom pasa exactamente por los puntos de diseño y
    solo redondea las esquinas, que es lo que hace falta.
    """
    m = len(HEAD_RINGS)
    out = []
    for i in range(n):
        u = i * (m - 1) / (n - 1)
        k = min(int(u), m - 2)
        t = u - k
        p0 = HEAD_RINGS[max(k - 1, 0)]
        p1 = HEAD_RINGS[k]
        p2 = HEAD_RINGS[k + 1]
        p3 = HEAD_RINGS[min(k + 2, m - 1)]
        out.append(tuple(_catmull(p0[c], p1[c], p2[c], p3[c], t) for c in range(5)))
    return out


def head(lib, coll):
    """Cráneo como pila de anillos horizontales.

    No se usa `sweep`: ese comando orienta cada anillo perpendicular a la
    tangente del camino, y en el mentón la tangente se inclina casi 45°, así
    que la cara inferior quedaba dos centímetros más corta y la boca se
    hundía dentro de la cabeza. Aquí cada anillo está a cota constante.
    """
    rings = head_rings()
    rows = []
    for z, rx, ry, cy, e in rings:
        rows.append([(x, y + cy, z) for x, y in mk.profile(N_HEAD, rx, ry, e)])
    ob = mk.new_object("SRV_Head",
                       mk.bm_from_rings(rows, "pole", "pole", (0.012, 0.012)),
                       material=lib["skin"], collection=coll, part="head")

    # La densidad importa para esculpir: con 36 segmentos un hundimiento de
    # 3 cm cae entre dos vértices y la subdivisión lo borra.
    mk.subsurf(ob, 1)
    mk.apply_modifiers(ob)

    for s in (1, -1):
        # pómulo: volumen suave bajo el borde externo del ojo
        mk.bulge(ob, (s * 0.070, -0.078, 1.446), 0.030, 0.0032,
                 direction=(0, -1, 0), power=2.0)
        # sien: leve hundido para no dejar la frente como un globo
        mk.dent(ob, (s * 0.090, -0.040, 1.512), 0.030, 0.0035,
                direction=(0, 1, 0), power=1.8)
        # arco de la ceja: sostiene el párpado que se dibuja encima del ojo
        mk.bulge(ob, (s * 0.049, -0.093, 1.5060), 0.017, 0.0018,
                 direction=(0, -1, 0), power=2.0)
        # ojera apenas marcada: evita la cara plana bajo el párpado
        mk.dent(ob, (s * 0.047, -0.090, 1.4620), 0.016, 0.0012,
                direction=(0, 1, 0), power=2.0)
    # mentón redondo, labio inferior y surco nasolabial
    mk.bulge(ob, (0.0, -0.090, 1.404), 0.024, 0.0040, direction=(0, -1, 0))
    mk.bulge(ob, (0.0, -0.089, 1.4180), 0.015, 0.0016, direction=(0, -1, 0))
    mk.dent(ob, (0.0, -0.093, 1.4385), 0.014, 0.0020, direction=(0, 1, 0))
    return ob


def face(lib, coll):
    """Nariz, orejas, boca."""
    obs = []
    # Nariz: pila de anillos horizontales que arranca a ras de la frente, se
    # hincha en la punta y vuelve a cerrarse. Con `sweep` los anillos se
    # inclinaban siguiendo la pendiente del puente y la nariz salía como una
    # cresta afilada sin punta.
    nose_rows = [(1.5005, 0.0078, 0.0024, 0.0026),
                 (1.4920, 0.0086, 0.0038, 0.0004),
                 (1.4800, 0.0094, 0.0054, -0.0028),
                 (1.4680, 0.0104, 0.0072, -0.0058),
                 (1.4580, 0.0116, 0.0086, -0.0080),
                 (1.4505, 0.0112, 0.0080, -0.0084)]
    rows = []
    for z, rx, ry, dy in nose_rows:
        cy = surf_y(0.0, z) + dy
        rows.append([(x, y + cy, z) for x, y in mk.profile(18, rx, ry, 2.1)])
    nose = mk.new_object("SRV_Nose",
                         mk.bm_from_rings(rows, "pole", "pole", (-0.0040, -0.0050)),
                         material=lib["skin"], collection=coll, part="head")
    mk.subsurf(nose, 1)
    obs.append(nose)

    # alas de la nariz: dan el ancho de la base, sin las cuales queda un pico
    for s in (1, -1):
        ala = mk.ellipsoid(f"SRV_Ala_{'L' if s > 0 else 'R'}",
                           (s * 0.0096, surf_y(s * 0.0096, 1.4525) - 0.0050, 1.4525),
                           (0.0056, 0.0060, 0.0050), segs=18, rings=12,
                           material=lib["skin"], collection=coll, part="head")
        mk.subsurf(ala, 1)
        obs.append(ala)

    for s in (1, -1):
        tag = "L" if s > 0 else "R"
        ear = mk.ellipsoid(f"SRV_Ear_{tag}",
                           (s * 0.1030, 0.006, 1.4520), (0.0105, 0.0195, 0.0300),
                           rot=Euler((0.0, s * 0.16, 0.0)).to_matrix(),
                           segs=16, rings=12,
                           material=lib["skin"], collection=coll, part="head")
        mk.subsurf(ear, 1)
        obs.append(ear)

    # boca: una línea oscura con las comisuras levantadas y el labio inferior
    # esculpido en la cara. Al abrir la boca la línea baja y la lente se estira.
    obs.append(face_patch("SRV_MouthCavity", 0.0, 1.4275, 0.0238, 0.0042,
                          lib["mouth"], coll, part="mouth", bulge=0.0013,
                          e=1.50, segs=44, rows=6, curve=0.0075, lift=0.0012))
    return obs


# --------------------------------------------------------------------------- #
# ojos
# --------------------------------------------------------------------------- #
def eye_center(side=1):
    return Vector((side * EYE_X, EYE_Y, EYE_Z))


def face_patch(name, cx, cz, half_w, half_h, material, collection, part=None,
               bulge=0.0, e=2.0, segs=40, rows=6, lift=0.00015, curve=0.0):
    """Lente de almendra apoyada en la cara (blanco del ojo, interior de boca).

    Se genera anillo por anillo sobre `surf_y`, así que copia la curvatura real
    del cráneo: no flota en las esquinas ni se hunde en el centro. `curve`
    levanta las comisuras para dibujar la sonrisa.
    """
    rings = []
    for i in range(rows + 1):
        u = max(1e-3, i / rows)
        row = []
        for j in range(segs):
            t = TAU * j / segs
            ct, st = math.cos(t), math.sin(t)
            ax = math.copysign(abs(ct) ** (2.0 / e), ct)
            az = math.copysign(abs(st) ** (2.0 / e), st)
            x = cx + ax * half_w * u
            z = cz + az * half_h * u + curve * (ax * u) ** 2
            v = math.hypot(ax, az) * u
            g = max(0.0, (1.0 - min(v, 1.0) ** 2) ** 0.75 - EYE_FILL) / (1.0 - EYE_FILL)
            row.append((x, surf_y(x, z) - lift - bulge * g, z))
        rings.append(row)
    ob = mk.new_object(name, mk.bm_from_rings(rings, "pole", "none"),
                       material=material, collection=collection, part=part)
    # Lámina cerrada: así no depende de qué lado mire la normal y no puede
    # desaparecer por descarte de caras traseras ni por un winding invertido.
    mk.solidify(ob, 0.0012, offset=1.0)
    mk.subsurf(ob, 1)
    return ob


def _almond(t):
    """Contorno de almendra: (1,0) en la comisura, (0,1) arriba."""
    ct, st = math.cos(t), math.sin(t)
    return (math.copysign(abs(ct) ** (2.0 / EYE_E), ct),
            math.copysign(abs(st) ** (2.0 / EYE_E), st))


def eye_lens(side, lib, coll, segs=56, rows=9):
    """Blanco del ojo: almendra de 2,7 mm de relieve, sin globo que sobresalga."""
    tag = "L" if side > 0 else "R"
    rings = []
    for i in range(rows + 1):
        u = max(1e-3, i / rows)
        row = []
        for j in range(segs):
            ax, az = _almond(TAU * j / segs)
            x = side * EYE_X + ax * EYE_W * u
            z = EYE_Z + az * EYE_H * u
            row.append((x, eye_surface(x, z, side, lift=0.00015), z))
        rings.append(row)
    ob = mk.new_object(f"SRV_Eye_{tag}", mk.bm_from_rings(rings, "pole", "none"),
                       material=lib["sclera"], collection=coll, part=f"eye_{tag}")
    mk.subsurf(ob, 1)
    return ob


def eye_disc(name, side, radius, offset, lift, material, coll, part,
             segs=32, rows=6):
    rings = []
    for i in range(rows + 1):
        u = max(1e-3, i / rows)
        row = []
        for j in range(segs):
            a = TAU * j / segs
            x = side * EYE_X + offset[0] + radius * u * math.cos(a)
            z = EYE_Z + offset[1] + radius * u * math.sin(a)
            row.append((x, eye_surface(x, z, side, lift=lift), z))
        rings.append(row)
    ob = mk.new_object(name, mk.bm_from_rings(rings, "pole", "none"),
                       material=material, collection=coll, part=part)
    mk.subsurf(ob, 1)
    return ob


def eyes(lib, coll):
    """Blanco, iris, pupila y brillo: todo siguiendo la superficie del ojo."""
    obs = []
    for s in (1, -1):
        tag = "L" if s > 0 else "R"
        part = f"eye_{tag}"
        obs.append(eye_lens(s, lib, coll))
        obs.append(eye_disc(f"SRV_Iris_{tag}", s, 0.0078, (0.0, 0.0), 0.00055,
                            lib["iris"], coll, part))
        obs.append(eye_disc(f"SRV_Pupil_{tag}", s, 0.0035, (0.0, 0.0), 0.00085,
                            lib["pupil"], coll, part))
        # un solo brillo para las dos miradas: lo produce la luz, no el ojo
        obs.append(eye_disc(f"SRV_EyeHighlight_{tag}", s, 0.0019,
                            (-0.0033, 0.0038), 0.00115, lib["highlight"], coll, part,
                            segs=20, rows=3))
    return obs


# párpado: banda de piel sobre la misma superficie del ojo. El borde interior
# es la abertura; `cover` es la fracción de la almendra que tapa el párpado.
LID_UP_COVER = 0.34
LID_LO_COVER = 0.20


def _lid_lift(w):
    """Altura del párpado sobre lo que tiene debajo.

    En el borde interior tiene que quedar por delante del globo (que sobresale
    `EYE_BULGE`) o el blanco lo tapa y el párpado se ve como una ojera; hacia
    fuera se apoya en la piel hasta quedar a ras, sin dejar un anillo.
    """
    return 0.00155 * (1.0 - w) ** 1.5 + 0.00008


def eye_lid(name, side, upper, lib, coll, part, segs=44, rows=8):
    cover = LID_UP_COVER if upper else LID_LO_COVER
    v_out_max = 1.30 if upper else 1.22
    t0, t1 = (0.0, math.pi) if upper else (math.pi, TAU)
    rings = []
    for i in range(rows + 1):
        w = i / rows
        lift = _lid_lift(w)
        row = []
        for j in range(segs + 1):
            ax, az = _almond(t0 + (t1 - t0) * j / segs)
            # en las comisuras la banda se cierra: si no, se abre en abanico
            # sobre la sien y se lee como una arruga suelta
            v_out = 1.06 + (v_out_max - 1.06) * abs(az) ** 0.6
            v_in = 1.0 - cover * abs(az)
            v = v_in + (v_out - v_in) * w
            x = side * EYE_X + ax * EYE_W * v
            z = EYE_Z + az * EYE_H * v
            row.append((x, eye_surface(x, z, side, lift=lift), z))
        rings.append(row)
    ob = mk.new_object(name, mk.bm_from_rings(rings, "none", "none", closed=False),
                       material=lib["lid"], collection=coll, part=part)
    mk.solidify(ob, 0.0014, offset=-1.0)
    mk.subsurf(ob, 1)
    return ob


def eye_lash(name, side, lib, coll, part, segs=44, rows=2, span=0.16):
    """Línea de pestañas sobre el borde del párpado: define la mirada."""
    rings = []
    for i in range(rows + 1):
        w = span * i / rows
        lift = _lid_lift(w) + 0.00022
        row = []
        for j in range(segs + 1):
            ax, az = _almond(math.pi * j / segs)
            v_out = 1.06 + (1.30 - 1.06) * abs(az) ** 0.6
            v_in = 1.0 - LID_UP_COVER * abs(az)
            v = v_in + (v_out - v_in) * w
            x = side * EYE_X + ax * EYE_W * v
            z = EYE_Z + az * EYE_H * v
            row.append((x, eye_surface(x, z, side, lift=lift), z))
        rings.append(row)
    ob = mk.new_object(name, mk.bm_from_rings(rings, "none", "none", closed=False),
                       material=lib["brow"], collection=coll, part=part)
    mk.solidify(ob, 0.0008, offset=-1.0)
    mk.subsurf(ob, 1)
    return ob


def eyelids(lib, coll):
    obs = []
    for s in (1, -1):
        tag = "L" if s > 0 else "R"
        obs.append(eye_lid(f"SRV_LidUpper_{tag}", s, True, lib, coll, f"lid_up_{tag}"))
        obs.append(eye_lash(f"SRV_Lash_{tag}", s, lib, coll, f"lid_up_{tag}"))
        obs.append(eye_lid(f"SRV_LidLower_{tag}", s, False, lib, coll, f"lid_lo_{tag}"))
    return obs



def brows(lib, coll):
    obs = []
    for s in (1, -1):
        tag = "L" if s > 0 else "R"
        arc = [(0.0125, 1.5115), (0.0290, 1.5168), (0.0470, 1.5168), (0.0645, 1.5122)]
        path = [(s * x, surf_y(x, z) - 0.0006, z) for x, z in arc]
        ob = mk.sweep(f"SRV_Brow_{tag}", path,
                      [(0.0042, 0.0028), (0.0050, 0.0034), (0.0046, 0.0032),
                       (0.0028, 0.0020)],
                      n=12, e=2.0, up=(0, -1, 0), cap_start="pole", cap_end="pole",
                      cap_round=(0.0015, 0.0015),
                      material=lib["brow"], collection=coll, part=f"brow_{tag}")
        mk.subsurf(ob, 1)
        obs.append(ob)
    return obs


# --------------------------------------------------------------------------- #
# cabello y gorra
# --------------------------------------------------------------------------- #
def hair(lib, coll):
    """Pelo corto en nuca y sienes: la gorra cubre la coronilla."""
    path, radii = [], []
    for z, rx, ry, cy, e in HEAD_RINGS:
        if z < 1.442 or z > 1.552:
            continue
        path.append((0.0, cy + 0.002, z))
        radii.append((rx * 1.030, ry * 1.030))
    rings = mk.rings_along(path, radii, n=26, e=2.62, arc=(242, 478))
    ob = mk.new_object("SRV_Hair", mk.bm_from_rings(rings, "none", "none", closed=False),
                       material=lib["hair"], collection=coll, part="head")
    mk.solidify(ob, 0.0075, offset=-1.0)
    mk.subsurf(ob, 1)
    obs = [ob]
    for s in (1, -1):
        obs.append(mk.ellipsoid(f"SRV_Sideburn_{'L' if s > 0 else 'R'}",
                                (s * 0.0995, -0.016, 1.470), (0.0065, 0.014, 0.020),
                                segs=12, rings=10, material=lib["hair"],
                                collection=coll, part="head"))
    return obs


def cap(lib, coll):
    """Gorra de trabajo azul, calzada al cráneo, con visera curva."""
    obs = []
    cap_rings = [
        (1.5320, 0.1095, 0.1095, 0.006),
        (1.5480, 0.1100, 0.1100, 0.006),
        (1.5700, 0.1075, 0.1080, 0.007),
        (1.5920, 0.1015, 0.1030, 0.008),
        (1.6120, 0.0905, 0.0930, 0.009),
        (1.6300, 0.0720, 0.0760, 0.010),
        (1.6430, 0.0440, 0.0490, 0.011),
        (1.6500, 0.0180, 0.0220, 0.011),
    ]
    rings_path, radii = [], []
    for z, rx, ry, cy in cap_rings:
        rings_path.append((0.0, cy, z))
        radii.append((rx, ry))
    crown = mk.sweep("SRV_CapCrown", rings_path, radii, n=36, e=2.55,
                     cap_start="ngon", cap_end="pole", cap_round=(0.0, 0.008),
                     material=lib["cap"], collection=coll, part="head")
    mk.subsurf(crown, 1)
    obs.append(crown)

    band = mk.sweep("SRV_CapBand",
                    [(0.0, 0.006, 1.5270), (0.0, 0.006, 1.5410)],
                    [(0.1082, 0.1088), (0.1080, 0.1086)], n=36, e=2.55,
                    cap_start="none", cap_end="none",
                    material=lib["polo_dark"], collection=coll, part="head")
    mk.solidify(band, 0.005, offset=-1.0)
    mk.subsurf(band, 1)
    obs.append(band)

    # visera: sale del borde de la banda hacia adelante y cae apenas
    visor = mk.sweep("SRV_CapVisor",
                     [(0.0, -0.092, 1.5400), (0.0, -0.138, 1.5375),
                      (0.0, -0.178, 1.5330), (0.0, -0.203, 1.5265)],
                     [(0.0068, 0.1055), (0.0062, 0.1020), (0.0052, 0.0905),
                      (0.0038, 0.0655)],
                     n=26, e=3.4, cap_start="ngon", cap_end="ngon",
                     material=lib["cap"], collection=coll, part="head")
    mk.subsurf(visor, 1)
    obs.append(visor)

    obs.append(mk.ellipsoid("SRV_CapButton", (0.0, 0.006, 1.6550),
                            (0.0085, 0.0085, 0.0042), segs=16, rings=8,
                            material=lib["polo_dark"], collection=coll, part="head"))

    # costuras de los paneles: es lo que hace que se lea como gorra y no como casco
    for a in (-58.0, 0.0, 58.0, 122.0, 180.0, 238.0):
        pts = []
        for i, (z, rx, ry, cy) in enumerate(cap_rings):
            t = math.radians(a)
            c_, s_ = math.cos(t), math.sin(t)
            e = 2.55
            px = -math.copysign(abs(s_) ** (2.0 / e), s_) * rx * 1.004
            py = cy + math.copysign(abs(c_) ** (2.0 / e), c_) * ry * 1.004
            pts.append((px, py, z))
        seam = mk.sweep(f"SRV_CapSeam_{int(a)}", pts,
                        [0.0016, 0.0016, 0.0015, 0.0014, 0.0013, 0.0012, 0.0010, 0.0008],
                        n=6, e=2.0, up=(0, 0, 1), cap_start="pole", cap_end="pole",
                        cap_round=(0.001, 0.001),
                        material=lib["cap"], collection=coll, part="head")
        obs.append(seam)
    return obs


# --------------------------------------------------------------------------- #
# cinturón, bolsa y herramientas
# --------------------------------------------------------------------------- #
def belt(lib, coll):
    obs = []
    band = mk.sweep("SRV_Belt", [(0.0, 0.002, 0.918), (0.0, 0.002, 0.968)],
                    [(0.155, 0.110), (0.153, 0.108)], n=N_TORSO, e=2.6,
                    cap_start="none", cap_end="none",
                    material=lib["leather"], collection=coll, part="hips")
    mk.solidify(band, 0.008, offset=-1.0)
    mk.subsurf(band, 1)
    obs.append(band)

    buckle = mk.rounded_box("SRV_Buckle", (0.0, -0.114, 0.943), (0.030, 0.010, 0.026),
                            radius=0.004, segments=2,
                            material=lib["steel"], collection=coll, part="hips")
    mk.subsurf(buckle, 1)
    obs.append(buckle)

    pouch = mk.rounded_box("SRV_Pouch", (0.152, -0.030, 0.866), (0.046, 0.060, 0.080),
                           radius=0.012, segments=3, rot=Euler((0, -0.12, 0)).to_matrix(),
                           material=lib["leather"], collection=coll, part="hips")
    mk.subsurf(pouch, 1)
    obs.append(pouch)

    flap = mk.rounded_box("SRV_PouchFlap", (0.154, -0.032, 0.908),
                          (0.048, 0.062, 0.016), radius=0.006, segments=2,
                          rot=Euler((0, -0.12, 0)).to_matrix(),
                          material=lib["leather"], collection=coll, part="hips")
    obs.append(flap)
    return obs


def wrench(lib, coll):
    """Llave inglesa: objeto aparte, se emparenta a la mano derecha."""
    obs = []
    handle = mk.sweep("SRV_WrenchHandle",
                      [(0.0, 0.0, -0.105), (0.0, 0.0, 0.0), (0.0, 0.0, 0.080)],
                      [(0.0095, 0.0052), (0.0110, 0.0058), (0.0120, 0.0062)],
                      n=14, e=2.8, cap_start="pole", cap_end="ngon",
                      cap_round=(0.006, 0.0),
                      material=lib["steel"], collection=coll, part="wrench")
    mk.subsurf(handle, 1)
    obs.append(handle)
    head_l = mk.rounded_box("SRV_WrenchHead", (-0.016, 0.0, 0.104), (0.020, 0.011, 0.032),
                            radius=0.005, segments=2,
                            material=lib["steel"], collection=coll, part="wrench")
    head_r = mk.rounded_box("SRV_WrenchHead2", (0.016, 0.0, 0.112), (0.018, 0.011, 0.024),
                            radius=0.005, segments=2,
                            material=lib["steel"], collection=coll, part="wrench")
    jaw = mk.rounded_box("SRV_WrenchJaw", (0.0, 0.0, 0.080), (0.026, 0.011, 0.012),
                         radius=0.004, segments=2,
                         material=lib["steel"], collection=coll, part="wrench")
    for o in (head_l, head_r, jaw):
        mk.subsurf(o, 1)
        obs.append(o)
    return obs


def phone(lib, coll):
    body = mk.rounded_box("SRV_Phone", (0.0, 0.0, 0.0), (0.036, 0.0045, 0.074),
                          radius=0.006, segments=3,
                          material=lib["phone"], collection=coll, part="phone")
    mk.subsurf(body, 1)
    screen = mk.rounded_box("SRV_PhoneScreen", (0.0, -0.0050, 0.0),
                            (0.032, 0.0012, 0.068), radius=0.004, segments=2,
                            material=lib["screen_off"], collection=coll, part="phone")
    return [body, screen]


# --------------------------------------------------------------------------- #
# ensamblado
# --------------------------------------------------------------------------- #
def build(lib=None, coll=None):
    """Construye todas las piezas. Devuelve un dict con cuerpo y props."""
    lib = lib or M.build_library()
    coll = coll or bpy.context.scene.collection
    parts = []
    parts.append(torso(lib, coll))
    parts += [collar(lib, coll), chest_pocket(lib, coll)] + placket(lib, coll)
    parts.append(neck(lib, coll))
    hd = head(lib, coll)
    parts.append(hd)
    # a partir de aquí, ojos, labios y cejas se apoyan en la malla ya esculpida
    set_surface(hd)
    parts += face(lib, coll)
    parts += eyes(lib, coll)
    parts += eyelids(lib, coll)
    parts += brows(lib, coll)
    parts += hair(lib, coll)
    parts += cap(lib, coll)
    parts.append(hips(lib, coll))
    for s in (1, -1):
        parts += sleeve(lib, coll, s)
        parts.append(arm_skin(lib, coll, s))
        parts += hand(lib, coll, s)
        parts.append(leg(lib, coll, s))
        parts += boot(lib, coll, s)
    parts += belt(lib, coll)
    props = wrench(lib, coll) + phone(lib, coll)
    return {"parts": parts, "props": props, "lib": lib, "coll": coll}
