"""Mascaras analiticas de cabello y barba de Mateo.

Un solo campo, compartido por el shader de piel y por el generador de mechones:
se escribe como atributo de vertice (FLOAT, POINT) y se lee con ShaderNodeAttribute.
Asi el cuero oscuro y los pelos coinciden al milimetro y el borde queda
interpolado entre vertices, sin el escalon de pintar por caras.

La linea del pelo se define por azimut alrededor del craneo (0 = frente,
180 = nuca), que es como se describe un corte de verdad: alto en la frente,
entra en las sienes, pasa por encima de la oreja y baja en la nuca.

Uso:
    import masks
    masks.write(body, L)            # crea hair_w y beard_w
    w = masks.hair(p, L)            # mismo valor, sin tocar la malla
"""
import math

from mathutils import Vector

# altura de la linea del pelo respecto del ojo, por azimut en grados
HAIRLINE = [
    (0.0, 0.045),
    (8.0, 0.046),
    (16.0, 0.049),
    (24.0, 0.052),
    (31.0, 0.054),
    (36.0, 0.053),
    (44.0, 0.050),
    (54.0, 0.047),
    (66.0, 0.043),
    (78.0, 0.038),
    (88.0, 0.031),
    (100.0, 0.021),
    (115.0, 0.009),
    (132.0, -0.026),
    (150.0, -0.040),
    (170.0, -0.050),
    (180.0, -0.052),
]

# borde superior de la barba por |x|: bajo la nariz, sube por la mejilla hasta
# la patilla
BEARD_TOP = [
    (0.000, 0.018),
    (0.024, 0.021),
    (0.038, 0.030),
    (0.050, 0.036),
    (0.060, 0.040),
    (0.070, 0.046),
    (0.078, 0.058),
    (0.086, 0.080),
]

Y_AXIS = -0.018          # centro del craneo en profundidad


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ramp(x, a, b):
    return smooth((x - a) / (b - a))


def table(pairs, x):
    if x <= pairs[0][0]:
        return pairs[0][1]
    for (x0, y0), (x1, y1) in zip(pairs, pairs[1:]):
        if x <= x1:
            t = smooth((x - x0) / (x1 - x0))
            return y0 + (y1 - y0) * t
    return pairs[-1][1]


def azimuth(p):
    """Angulo en grados desde el frente del rostro (0) hasta la nuca (180)."""
    return abs(math.degrees(math.atan2(p.x, -(p.y - Y_AXIS))))


def noise3(p, f, ph):
    """Ruido barato y continuo: suma de senos en frecuencias no armonicas.

    Con un producto de senos el borde queda una red regular y se ven dientes
    de sierra a la distancia de la onda. Sumando, no hay periodo dominante.
    """
    return (0.44 * math.sin(p.x * f + ph) * math.sin(p.z * f * 0.53 + ph * 1.9) +
            0.31 * math.sin(p.y * f * 0.71 + ph * 0.7) * math.sin(p.z * f * 1.34 + ph * 2.3) +
            0.25 * math.sin((p.x + p.y * 0.63) * f * 1.73 + ph * 3.1))


def hair(p, L):
    ey = L["eye"].z
    a = azimuth(p)
    z = ey + table(HAIRLINE, a)
    # borde organicamente irregular, no una circunferencia de compas
    z += 0.0022 * math.sin(a * 0.21 + 1.3) + 0.0011 * math.sin(a * 0.63 + 0.4)
    # y ademas roto a escala de mechon (~2 mm, 3 cm de onda): sin esto el
    # corte se lee como el borde de un gorro
    z += 0.0022 * noise3(p, 96.0, 0.9)
    z += 0.0011 * noise3(p, 241.0, 2.4)
    fade = 0.008 + 0.011 * ramp(a, 95.0, 165.0)
    w = smooth((p.z - z) / fade)
    # nunca por debajo de la nuca (el corte anterior estaba a 30 mm y dejaba
    # la nuca rapada)
    if p.z < ey - 0.075:
        return 0.0
    # ni sobre la oreja: el corte pasa por delante y por detras, y sin esto
    # crecian mechones sobre el helice (se veia una oreja peluda)
    ear = ((abs(p.x) - 0.078) / 0.026) ** 2
    ear += ((p.y + 0.006) / 0.045) ** 2
    ear += ((p.z - 1.563) / 0.064) ** 2
    w *= ramp(ear, 1.00, 1.70)
    return w


def beard(p, L):
    ey = L["eye"].z
    cy = L["chin"].z
    mouth = cy + 0.042
    ax = abs(p.x)

    # por debajo del borde de la mejilla
    ztop = mouth + table(BEARD_TOP, ax)
    # la barba de 5 dias no termina en una curva: sube y baja 3 mm mechon a
    # mechon. Con el borde limpio parecia pintada.
    ztop += 0.0036 * noise3(p, 88.0, 1.4)
    ztop += 0.0016 * noise3(p, 233.0, 3.1)
    w = 1.0 - smooth((p.z - ztop) / 0.020)
    if w <= 0.0:
        return 0.0

    # por encima de la mandibula: no baja al cuello
    zbot = cy - 0.024 + 0.042 * ramp(ax, 0.040, 0.082)
    zbot += 0.0024 * noise3(p, 79.0, 0.2)
    w *= smooth((p.z - zbot) / 0.014)

    # solo el frente de la cara, hasta delante de la oreja
    w *= 1.0 - ramp(azimuth(p), 94.0, 112.0)

    # la boca queda libre: bigote arriba, barba abajo
    r = math.hypot(ax / 0.024, (p.z - mouth + 0.002) / 0.0100)
    w *= ramp(r, 1.0, 1.35)
    return w


def write(ob, L):
    """Guarda hair_w y beard_w como atributos de vertice del cuerpo."""
    me = ob.data
    if ob.modifiers:
        raise RuntimeError(f"{ob.name} tiene modificadores sin aplicar: "
                           f"{[m.type for m in ob.modifiers]}")
    for name in ("hair_w", "beard_w"):
        old = me.attributes.get(name)
        if old is not None:
            me.attributes.remove(old)
        me.attributes.new(name, "FLOAT", "POINT")
    hw = me.attributes["hair_w"].data
    bw = me.attributes["beard_w"].data
    mw = ob.matrix_world
    nh = nb = 0
    for v in me.vertices:
        p = mw @ v.co
        h = hair(p, L)
        b = beard(p, L)
        hw[v.index].value = h
        bw[v.index].value = b
        nh += h > 0.02
        nb += b > 0.02
    print(f"mascaras: cuero {nh} verts, barba {nb} verts")
    return nh, nb
