"""Mapa Elfico (Notas futuras, implementado el 09/12/2026; decisiones del usuario del mismo dia).

Un segundo mapa de 20 000 x 10 000 px al que se llega por la puerta sur del mapa principal
("Entrada a la Aldea Élfica"); se sale por su puerta norte. Siempre es el mismo (SEMILLA_ELFICA):
se genera la primera vez que se entra y se queda en memoria, en pausa mientras estas en el otro
mapa (el dia y la noche y la tumba siguen corriendo).

Tres zonas, separadas por dos curvas (como el boceto 'Mapa bosque elfico.jpg'):
- Oeste, "Bosque Oscuro" (~5 000 px de ancho en el centro): suelo negro verdoso, siempre 60 % de
  oscuridad como minimo y siempre de noche para sus criaturas. Todos sus arboles se ven como el
  EverTree (frondoso grande): solo ~60 son EverTree de verdad. Lo cierra un muro de enredaderas
  indestructible con un hueco de HUECO_MURO px a media altura; ningun monstruo lo cruza. Tres
  campamentos goblin y cabañas de elfos oscuros.
- Centro, bosque elfico (~10 000 px): suelo verde oscuro, 15 % de oscuridad de dia. Arboles
  gigantes indestructibles, lagos, 3 cuevas de oso, aldeas de casas elficas, un circulo elfico y
  el castillo (al sur, en el centro) con su patio.
- Este, bosque nevado (~5 000 px): nieve, pinos nevados, lagos helados (decorativos, se pisan como
  el suelo) y la zona gris de cuevas del oso blanco. Lo separa del centro el rio: la mitad norte
  esta helada (se cruza andando) y la sur es agua con el centro profundo.

Todo se dibuja por codigo hasta que haya pixel art (ver Documentacion/PixelArt/Medidas_PixelArt.md).
"""
import math
import random

import pygame

from juego.nucleo import mundo
from juego.nucleo.limite_mundo import LIMITE, BORDE_LIBRE
from juego.terreno import vegetacion as V

NOMBRE = "aldea_elfica"
SEMILLA_ELFICA = 49770          # el mapa siempre es el mismo
ANCHO_ELFICO, ALTO_ELFICO = 20000, 10000
NIVEL_ELFICO = 50               # todas sus criaturas desde el principio (sin aparicion por nivel)

# Curvas de las zonas (fraccion del ancho): x = ancho * (BASE + CURVA * sin(pi * v)), v de 0 a 1
CURVA_BASE, CURVA_COMBA = 0.13, 0.12
OESTE, MEDIO, ESTE = "oeste", "medio", "este"
ZONAS = (OESTE, MEDIO, ESTE)
NOMBRES_ZONA = {OESTE: "Bosque Oscuro", MEDIO: "Bosque Élfico", ESTE: "Bosque Nevado"}
MARGEN_ZONA = 60                # px que guardan las criaturas hasta el borde de su zona

# Muro de enredaderas (curva oeste)
MURO_LADO = 72                  # px de cada bloque
MURO_PASO = 48                  # px entre dos bloques a lo largo de la curva
HUECO_MURO = 300                # px del hueco a media altura
# Rio (curva este): mitad norte helada, mitad sur de agua con el centro profundo
RIO_MITAD = 320                 # px desde el centro del rio a su orilla
RIO_LAGO_RADIO = 330            # radio de cada tramo de agua (> 300: centro profundo)
RIO_LAGO_PASO = 260
# Oscuridad (0..1 de la pantalla). Base: la del ciclo de dia y noche
OSCURIDAD_MEDIO_DIA, OSCURIDAD_MEDIO_EXTRA = 0.15, 0.10
OSCURIDAD_OESTE_MIN = 0.60
OSCURIDAD_MAXIMA = 0.90
FUNDIDO_OSCURIDAD = 600         # px en los que se mezclan dos zonas al cruzar su borde

# Colores (provisionales hasta el pixel art)
MULT_OESTE = (72, 88, 74)       # se multiplica con el cesped: negro verdoso
MULT_MEDIO = (178, 204, 176)    # verde mas oscuro
COLOR_NIEVE = (226, 233, 242)
COLOR_NIEVE_MOTA = (206, 216, 230)
COLOR_HIELO = (178, 212, 232)
COLOR_HIELO_BORDE = (120, 160, 190)
COLOR_HIELO_BRILLO = (220, 238, 250)
COLOR_ZONA_CUEVAS = (150, 152, 160)
COLOR_CAMPAMENTO = (112, 92, 64)
COLOR_CIRCULO = (150, 170, 120)
COLORES_PREVIA = {OESTE: (24, 34, 26), MEDIO: (46, 88, 50), ESTE: (214, 222, 234)}

# Cantidades (bosque en todo el mapa: la densidad de los bosques del mapa principal)
ARBOLES = {MEDIO: 2000, ESTE: 700, OESTE: 900}
GIGANTES = {MEDIO: 40, OESTE: 15}
ARBUSTOS = {MEDIO: 170, ESTE: 40, OESTE: 90}
PASTO = {MEDIO: 1300, OESTE: 450}
FLORES_MEDIO = 220
ROCAS = {MEDIO: 90, ESTE: 130, OESTE: 45}
LAGOS_MEDIO = 8
LAGOS_HELADOS = 5
ESCALA_GIGANTE = 5.7            # ~3 veces un frondoso grande (1.9)
ESPACIADO_ARBOL, ESPACIADO_GIGANTE = 84, 420
# Sitios fijos (u, v relativos al mapa: 0..1)
CASTILLO = (3500, 1500)         # px (ancho, alto), al sur en el centro
CASTILLO_MURO, CASTILLO_TORRE = 70, 190
CASTILLO_PUERTA = 320
ALDEAS = ((0.36, 0.26), (0.64, 0.27), (0.34, 0.62), (0.66, 0.60))
CASA = (190, 150)
CASAS_POR_ALDEA = 4
CIRCULO_ELFICO = (0.50, 0.46)
CIRCULO_RADIO, CIRCULO_PIEDRAS = 300, 10
CAMPAMENTOS_GOBLIN = (0.22, 0.52, 0.80)     # v de cada campamento (en el Bosque Oscuro)
CAMPAMENTO_RADIO = 430
CABANAS_OSCURAS = 8
CABANA = (130, 100)
CUEVAS_MEDIO = ((0.30, 0.42), (0.70, 0.44), (0.55, 0.15))
ZONA_CUEVAS_ESTE = (0.925, 0.30, 1300, 900)  # u, v, semiejes x, y (px): el ovalo gris del boceto
CUEVAS_ESTE = 3
LADO_CUEVA = 200
LLEGADA = 220                   # px desde la puerta norte hasta donde apareces


# -----------------------------
# GEOMETRIA DE LAS ZONAS
# -----------------------------
class GeometriaElfica:
    """Zonas del Mapa Elfico sobre su rectangulo (no depende de la forma actual de LIMITE)."""

    def __init__(self, rect):
        self.rect = pygame.Rect(rect)
        self.centro = pygame.Vector2(self.rect.center)

    def v(self, y):
        return min(1.0, max(0.0, (y - self.rect.top) / self.rect.height))

    def x_oeste(self, y):
        return self.rect.left + self.rect.width * (CURVA_BASE + CURVA_COMBA * math.sin(math.pi * self.v(y)))

    def x_este(self, y):
        return self.rect.right - self.rect.width * (CURVA_BASE + CURVA_COMBA * math.sin(math.pi * self.v(y)))

    def absoluto(self, u, v):
        return pygame.Vector2(self.rect.left + u * self.rect.width, self.rect.top + v * self.rect.height)

    def zona_de(self, p):
        if p[0] < self.x_oeste(p[1]):
            return OESTE
        return ESTE if p[0] > self.x_este(p[1]) else MEDIO

    def limites_x(self, zona, y, margen=MARGEN_ZONA):
        """(x minima, x maxima) de una zona a la altura y, con 'margen' px hasta sus bordes."""
        if zona == OESTE:
            return self.rect.left + margen, self.x_oeste(y) - margen
        if zona == ESTE:
            return self.x_este(y) + RIO_MITAD + margen, self.rect.right - margen
        return self.x_oeste(y) + margen, self.x_este(y) - RIO_MITAD - margen

    def dentro(self, zona, p, margen=MARGEN_ZONA):
        x0, x1 = self.limites_x(zona, p[1], margen)
        return x0 <= p[0] <= x1 and self.rect.top + margen <= p[1] <= self.rect.bottom - margen

    def acotar(self, zona, p, margen=MARGEN_ZONA):
        """El punto mas cercano dentro de la zona (solo se mueve en horizontal)."""
        x0, x1 = self.limites_x(zona, p[1], margen)
        return pygame.Vector2(min(max(p[0], x0), max(x0, x1)), p[1])

    def punto(self, zona, rng=random, margen=BORDE_LIBRE):
        """Punto uniforme dentro de una zona (a 'margen' px de sus bordes)."""
        r = self.rect
        if zona == OESTE:
            xa, xb = r.left, r.left + r.width * (CURVA_BASE + CURVA_COMBA)
        elif zona == ESTE:
            xa, xb = r.right - r.width * (CURVA_BASE + CURVA_COMBA), r.right
        else:
            xa, xb = r.left + r.width * CURVA_BASE, r.right - r.width * CURVA_BASE
        for _ in range(60):
            p = pygame.Vector2(rng.uniform(xa, xb), rng.uniform(r.top + margen, r.bottom - margen))
            if self.dentro(zona, p, margen):
                return p
        y = rng.uniform(r.top + margen, r.bottom - margen)
        x0, x1 = self.limites_x(zona, y, margen)
        return pygame.Vector2((x0 + x1) / 2, y)

    def centro_zona(self, zona):
        y = self.centro.y
        x0, x1 = self.limites_x(zona, y)
        return pygame.Vector2((x0 + x1) / 2, y)

    def en_rio(self, p, margen=0):
        """True si el punto cae en el rio (helado o de agua) o a menos de 'margen' de su orilla."""
        return abs(p[0] - self.x_este(p[1])) <= RIO_MITAD + margen

    def rio_helado(self, p):
        return self.en_rio(p) and p[1] < self.centro.y

    def area(self, zona):
        """px^2 de una zona (aproximado)."""
        w, h = self.rect.width, self.rect.height
        lateral = w * (CURVA_BASE + CURVA_COMBA * 2 / math.pi) * h
        return lateral if zona != MEDIO else w * h - 2 * lateral

    # ---- Oscuridad
    def _oscuridad_zona(self, zona, base):
        if zona == OESTE:
            return min(OSCURIDAD_MAXIMA, max(OSCURIDAD_OESTE_MIN, base))
        if zona == MEDIO:
            return min(OSCURIDAD_MAXIMA, max(OSCURIDAD_MEDIO_DIA, base + OSCURIDAD_MEDIO_EXTRA))
        return base

    def oscuridad(self, p, base):
        """Oscuridad en el punto p con la del ciclo 'base' (0..1); se funde FUNDIDO_OSCURIDAD px
        al cruzar el borde de dos zonas."""
        x, y = p[0], p[1]
        xo, xe = self.x_oeste(y), self.x_este(y)
        medio = self._oscuridad_zona(MEDIO, base)
        if abs(x - xo) < abs(x - xe):
            t = min(1.0, max(0.0, (x - xo) / FUNDIDO_OSCURIDAD + 0.5))
            return self._oscuridad_zona(OESTE, base) * (1 - t) + medio * t
        t = min(1.0, max(0.0, (x - xe) / FUNDIDO_OSCURIDAD + 0.5))
        return medio * (1 - t) + self._oscuridad_zona(ESTE, base) * t

    # ---- Dibujo del suelo
    def pintar_suelo(self, sup, vista, desplazamiento, mapa):
        """Tiñe el cesped de cada zona, pone la nieve, el rio helado, los lagos helados, la zona de
        cuevas, los campamentos y el circulo elfico (solo lo que cae en 'vista')."""
        visible = self.rect.clip(vista)
        if visible.width <= 0 or visible.height <= 0:
            return
        ox, oy = desplazamiento
        banda = 16
        for y in range(visible.top, visible.bottom, banda):
            alto = min(banda, visible.bottom - y)
            ym = y + alto / 2
            xo, xe = round(self.x_oeste(ym)), round(self.x_este(ym))
            for x0, x1, zona in ((visible.left, min(xo, visible.right), OESTE), (max(xo, visible.left), min(xe, visible.right), MEDIO),
                                 (max(xe, visible.left), visible.right, ESTE)):
                if x1 <= x0:
                    continue
                r = pygame.Rect(x0 - ox, y - oy, x1 - x0, alto)
                if zona == OESTE:
                    sup.fill(MULT_OESTE, r, special_flags=pygame.BLEND_RGB_MULT)
                elif zona == MEDIO:
                    sup.fill(MULT_MEDIO, r, special_flags=pygame.BLEND_RGB_MULT)
                else:
                    sup.fill(COLOR_NIEVE, r)
        # motas de nieve (fijas: dependen de la celda)
        celda = 64
        for i in range(visible.left // celda, visible.right // celda + 1):
            for j in range(visible.top // celda, visible.bottom // celda + 1):
                h = (i * 73856093) ^ (j * 19349663)
                px, py = i * celda + h % celda, j * celda + (h // celda) % celda
                if visible.collidepoint(px, py) and px > self.x_este(py) + 4:
                    pygame.draw.circle(sup, COLOR_NIEVE_MOTA, (px - ox, py - oy), 2 + h % 3)
        # zona gris de las cuevas del oso blanco
        oval = mapa.ovalo_cuevas
        if oval.colliderect(vista):
            pygame.draw.ellipse(sup, COLOR_ZONA_CUEVAS, oval.move(-ox, -oy))
        # campamentos goblin y circulo elfico (tierra pisada)
        for c in mapa.campamentos:
            if vista.colliderect(pygame.Rect(c.x - CAMPAMENTO_RADIO, c.y - CAMPAMENTO_RADIO, CAMPAMENTO_RADIO * 2, CAMPAMENTO_RADIO * 2)):
                pygame.draw.circle(sup, COLOR_CAMPAMENTO, (round(c.x - ox), round(c.y - oy)), CAMPAMENTO_RADIO)
        c = mapa.circulo
        pygame.draw.circle(sup, COLOR_CIRCULO, (round(c.x - ox), round(c.y - oy)), CIRCULO_RADIO + 40, 18)
        # rio helado (mitad norte) y lagos helados
        if vista.right >= self.x_este(vista.bottom) - RIO_MITAD - 400 and vista.top < self.centro.y:
            y0, y1 = max(vista.top - 40, self.rect.top), min(vista.bottom + 40, round(self.centro.y) + 120)
            if y1 > y0:
                izq = [(self.x_este(y) - RIO_MITAD - ox, y - oy) for y in range(y0, y1 + 1, 40)]
                der = [(self.x_este(y) + RIO_MITAD - ox, y - oy) for y in range(y1, y0 - 1, -40)]
                if len(izq) >= 2:
                    pygame.draw.polygon(sup, COLOR_HIELO, izq + der)
                    pygame.draw.lines(sup, COLOR_HIELO_BORDE, False, izq, 4)
                    pygame.draw.lines(sup, COLOR_HIELO_BORDE, False, der, 4)
                    for k in range(1, len(izq) - 1, 3):
                        x, y = izq[k]
                        pygame.draw.line(sup, COLOR_HIELO_BRILLO, (x + 60, y), (x + 220, y + 26), 3)
        for lago in mapa.lagos_helados:
            if lago.colliderect(vista):
                r = lago.move(-ox, -oy)
                pygame.draw.ellipse(sup, COLOR_HIELO_BORDE, r.inflate(10, 10))
                pygame.draw.ellipse(sup, COLOR_HIELO, r)
                pygame.draw.ellipse(sup, COLOR_HIELO_BRILLO, r.inflate(-r.width * 0.5, -r.height * 0.6).move(-r.width // 8, -r.height // 8))

    def pintar_previa(self, mapa):
        """fondo(img, a_img, r_img) para mapa.imagen_terreno: las zonas con su color."""
        def fondo(img, a_img, r_img):
            r = self.rect
            for zona, xs in ((OESTE, lambda y: (r.left, self.x_oeste(y))), (MEDIO, lambda y: (self.x_oeste(y), self.x_este(y))),
                             (ESTE, lambda y: (self.x_este(y), r.right))):
                izq = [a_img((xs(y)[0], y)) for y in range(r.top, r.bottom + 1, 250)]
                der = [a_img((xs(y)[1], y)) for y in range(r.bottom, r.top - 1, -250)]
                pygame.draw.polygon(img, COLORES_PREVIA[zona], izq + der)
            pygame.draw.ellipse(img, COLOR_ZONA_CUEVAS, pygame.Rect(a_img(mapa.ovalo_cuevas.topleft),
                                                                    (r_img(mapa.ovalo_cuevas.width), r_img(mapa.ovalo_cuevas.height))))
            izq = [a_img((self.x_este(y) - RIO_MITAD, y)) for y in range(r.top, round(self.centro.y) + 1, 250)]
            der = [a_img((self.x_este(y) + RIO_MITAD, y)) for y in range(round(self.centro.y), r.top - 1, -250)]
            pygame.draw.polygon(img, COLOR_HIELO, izq + der)
            for lago in mapa.lagos_helados:
                pygame.draw.ellipse(img, COLOR_HIELO, pygame.Rect(a_img(lago.topleft), (r_img(lago.width), r_img(lago.height))))
            for c in mapa.campamentos:
                pygame.draw.circle(img, COLOR_CAMPAMENTO, a_img(c), r_img(CAMPAMENTO_RADIO))
        return fondo


# -----------------------------
# ESTRUCTURAS (solidas e indestructibles, sin interior)
# -----------------------------
COLORES_ESTRUCTURA = {
    "muro": ((44, 70, 40), (24, 40, 22), (70, 110, 56)),             # base, borde, hojas
    "casa": ((214, 196, 160), (120, 100, 74), (92, 128, 84)),          # pared, borde, tejado
    "castillo": ((150, 158, 170), (88, 94, 108), (176, 184, 196)),
    "torre": ((140, 148, 162), (80, 86, 100), (90, 120, 160)),
    "torreon": ((160, 166, 178), (88, 94, 108), (80, 110, 150)),
    "cabana": ((70, 54, 44), (36, 28, 24), (46, 40, 52)),
    "piedra": ((176, 182, 168), (110, 116, 104), (206, 212, 198)),
}


class Estructura:
    """Bloque solido del Mapa Elfico: muro de enredaderas, casa, castillo, torre o cabaña. Como las
    paredes de la casa del spawn: nada lo destruye y el Cuerpo de niebla no lo atraviesa."""
    indestructible = True
    gigante = True

    def __init__(self, rect, tipo):
        self.rect = pygame.Rect(rect)
        self.tipo = tipo
        self.semilla = random.randrange(1 << 30)

    def dibujar(self, superficie, desplazamiento=(0, 0)):
        r = self.rect.move(-desplazamiento[0], -desplazamiento[1])
        base, borde, extra = COLORES_ESTRUCTURA[self.tipo]
        if self.tipo == "muro":
            pygame.draw.rect(superficie, base, r, border_radius=10)
            rng = random.Random(self.semilla)
            for _ in range(7):
                pygame.draw.circle(superficie, extra, (r.x + rng.randint(6, r.width - 6), r.y + rng.randint(6, r.height - 6)), rng.randint(5, 10))
            pygame.draw.rect(superficie, borde, r, 2, border_radius=10)
        elif self.tipo in ("casa", "cabana"):
            pygame.draw.rect(superficie, borde, r, border_radius=6)
            tejado = r.inflate(-10, -10)
            pygame.draw.rect(superficie, extra, tejado, border_radius=5)
            pygame.draw.line(superficie, borde, (tejado.left + 4, tejado.centery), (tejado.right - 4, tejado.centery), 3)
            pygame.draw.rect(superficie, base, (r.centerx - 14, r.bottom - 8, 28, 8))       # puerta
        elif self.tipo == "piedra":
            pygame.draw.ellipse(superficie, base, r)
            pygame.draw.ellipse(superficie, borde, r, 2)
        else:                                       # castillo, torre, torreon
            pygame.draw.rect(superficie, base, r)
            paso = 28
            for x in range(r.left, r.right - paso // 2, paso):                # almenas
                pygame.draw.rect(superficie, extra, (x + 3, r.top + 3, paso // 2, 10))
            if self.tipo != "castillo":
                pygame.draw.circle(superficie, extra, r.center, min(r.width, r.height) // 3)
            pygame.draw.rect(superficie, borde, r, 3)


# -----------------------------
# GENERACION
# -----------------------------
class MapaElfico:
    """Lo generado del Mapa Elfico: terreno, estructuras y sitios (aldeas, castillo, campamentos...)."""

    def __init__(self, rect):
        self.geo = GeometriaElfica(rect)
        self.charcos, self.rocas, self.estructuras = [], [], []
        self.lagos_helados = []         # rects de las elipses de hielo (decorativos)
        self.campamentos = []           # centros de los campamentos goblin
        self.cabanas_oscuras = []       # rects de las cabañas de los elfos oscuros
        self.casas = []                 # rects de las casas elficas
        self.aldeas = []                # centros de las aldeas
        self.cuevas = {MEDIO: [], ESTE: []}
        self.reservas = []              # (centro, radio): sin arboles ni rocas
        self._indice, self._indexadas = None, 0     # rejilla de las estructuras (para 'libre')
        self.vegetacion = None
        g = self.geo
        self.puerta_norte = pygame.Vector2(g.centro.x, g.rect.top)
        self.llegada = pygame.Vector2(g.centro.x, g.rect.top + LLEGADA)
        self.circulo = g.absoluto(*CIRCULO_ELFICO)
        cx, cy, ex, ey = ZONA_CUEVAS_ESTE
        c = g.absoluto(cx, cy)
        self.ovalo_cuevas = pygame.Rect(round(c.x - ex), round(c.y - ey), ex * 2, ey * 2)
        ancho, alto = CASTILLO
        self.castillo = pygame.Rect(0, 0, ancho, alto)
        self.castillo.midbottom = (round(g.centro.x), g.rect.bottom - BORDE_LIBRE)
        self.patio = self.castillo.inflate(-2 * (CASTILLO_MURO + 60), -2 * (CASTILLO_MURO + 60))

    @property
    def puertas(self):
        return [{"nombre": "Salida al Mapa Principal", "destino": "principal", "lado": "norte",
                 "x": self.puerta_norte.x, "y": self.puerta_norte.y}]

    def datos(self):
        """Lo que el mundo guarda como datos_mapa (puertas y zonas de las capas de ShadowGOD)."""
        zonas = [{"nombre": NOMBRES_ZONA[z], "x": self.geo.centro_zona(z).x, "y": self.geo.centro_zona(z).y, "radio": 600}
                 for z in ZONAS]
        return {"puertas": self.puertas, "zonas": zonas, "aparicion": {}}

    # ---- utilidades
    def libre(self, p, radio=0):
        """Sin reservas (sitios fijos) ni estructuras alrededor."""
        if any((p - c).length() < r + radio for c, r in self.reservas):
            return False
        caja = pygame.Rect(round(p.x - radio), round(p.y - radio), round(radio * 2), round(radio * 2))
        if self._indice is None or self._indexadas != len(self.estructuras):
            self._indice = V.RejillaEspacial(V.CELDA_REJILLA)        # se rehace si hay estructuras nuevas
            for e in self.estructuras:
                self._indice.agregar(e.rect)
            self._indexadas = len(self.estructuras)
        return not self._indice.hay_colision(caja)

    def en_agua(self, p, radio=0):
        return any((p - c.centro).length() < c.radio + radio for c in self.charcos)

    def en_hielo(self, p, radio=0):
        return self.geo.rio_helado(p) or any(l.inflate(radio * 2, radio * 2).collidepoint(p) for l in self.lagos_helados)


def generar():
    """Genera el Mapa Elfico (LIMITE ya tiene su forma). El azar global queda como estaba."""
    estado = random.getstate()
    random.seed(SEMILLA_ELFICA)
    try:
        m = MapaElfico(LIMITE.rect)
        _sitios(m)
        _muro(m)
        _castillo(m)
        _aldeas(m)
        _oeste(m)
        _rio(m)
        _lagos(m)
        _rocas(m)
        _vegetacion(m)
    finally:
        random.setstate(estado)
    return m


def _sitios(m):
    g = m.geo
    m.reservas.append((m.llegada, 520))
    m.reservas.append((m.circulo, CIRCULO_RADIO + 120))
    m.reservas.append((pygame.Vector2(m.castillo.center), max(m.castillo.width, m.castillo.height) * 0.6))
    for u, v in ALDEAS:
        c = g.absoluto(u, v)
        m.aldeas.append(c)
        m.reservas.append((c, 520))
    for v in CAMPAMENTOS_GOBLIN:
        y = g.rect.top + v * g.rect.height
        c = pygame.Vector2(g.rect.left + (g.x_oeste(y) - g.rect.left) * 0.48, y)
        m.campamentos.append(c)
        m.reservas.append((c, CAMPAMENTO_RADIO))
    m.reservas.append((pygame.Vector2(m.ovalo_cuevas.center), 300))


def _muro(m):
    """Bloques del muro de enredaderas a lo largo de la curva oeste, con el hueco a media altura."""
    g = m.geo
    y = float(g.rect.top)
    medio = g.centro.y
    while y <= g.rect.bottom:
        x = g.x_oeste(y)
        if abs(y - medio) > HUECO_MURO / 2 + MURO_LADO / 2:
            rect = pygame.Rect(0, 0, MURO_LADO, MURO_LADO)
            rect.center = (round(x), round(y))
            m.estructuras.append(Estructura(rect.clip(g.rect), "muro"))
        pendiente = (g.x_oeste(y + 1) - x)
        y += MURO_PASO / math.sqrt(1 + pendiente * pendiente)
    for lado in (-1, 1):                                        # los dos bordes del hueco, justo a HUECO_MURO px
        y = medio + lado * (HUECO_MURO + MURO_LADO) / 2
        rect = pygame.Rect(0, 0, MURO_LADO, MURO_LADO)
        rect.center = (round(g.x_oeste(y)), round(y))
        m.estructuras.append(Estructura(rect, "muro"))
    m.hueco_muro = pygame.Vector2(g.x_oeste(medio), medio)


def _castillo(m):
    """Murallas con puerta al norte, una torre en cada esquina y el torreon al fondo del patio."""
    c, w, t = m.castillo, CASTILLO_MURO, CASTILLO_TORRE
    hueco_izq = c.centerx - CASTILLO_PUERTA // 2
    hueco_der = hueco_izq + CASTILLO_PUERTA
    partes = [((c.left, c.top, hueco_izq - c.left, w), "castillo"), ((hueco_der, c.top, c.right - hueco_der, w), "castillo"),
              ((c.left, c.top, w, c.height), "castillo"), ((c.right - w, c.top, w, c.height), "castillo"),
              ((c.left, c.bottom - w, c.width, w), "castillo")]
    for x, y in (c.topleft, (c.right - t, c.top), (c.left, c.bottom - t), (c.right - t, c.bottom - t)):
        partes.append(((x, y, t, t), "torre"))
    for x in (hueco_izq - t // 2, hueco_der - t // 2):          # torres de la puerta
        partes.append(((x, c.top - 20, t // 2 + 20, t // 2 + 20), "torre"))
    torreon = pygame.Rect(0, 0, 900, 420)
    torreon.midbottom = (c.centerx, c.bottom - w - 80)
    partes.append((torreon, "torreon"))
    m.estructuras += [Estructura(r, tipo) for r, tipo in partes]
    m.patio_puntos = [pygame.Vector2(c.left + c.width * f, c.top + w + 220) for f in (0.2, 0.35, 0.65, 0.8)]


def _aldeas(m):
    for c in m.aldeas:
        for k in range(CASAS_POR_ALDEA):
            off = pygame.Vector2(330, 0).rotate(45 + 90 * k)
            rect = pygame.Rect(0, 0, *CASA)
            rect.center = (round(c.x + off.x), round(c.y + off.y))
            m.casas.append(rect)
            m.estructuras.append(Estructura(rect, "casa"))
    for k in range(CIRCULO_PIEDRAS):                            # circulo elfico de piedras
        p = m.circulo + pygame.Vector2(CIRCULO_RADIO, 0).rotate(360 * k / CIRCULO_PIEDRAS)
        m.estructuras.append(Estructura((round(p.x) - 22, round(p.y) - 16, 44, 32), "piedra"))


def _oeste(m):
    """Cabañas de los elfos oscuros repartidas por el Bosque Oscuro (lejos de los campamentos)."""
    g = m.geo
    for _ in range(400):
        if len(m.cabanas_oscuras) >= CABANAS_OSCURAS:
            break
        p = g.punto(OESTE, random, BORDE_LIBRE + 150)
        if not g.dentro(OESTE, p, 200) or not m.libre(p, 260):
            continue
        if any((p - pygame.Vector2(r.center)).length() < 900 for r in m.cabanas_oscuras):
            continue
        rect = pygame.Rect(0, 0, *CABANA)
        rect.center = (round(p.x), round(p.y))
        m.cabanas_oscuras.append(rect)
        m.estructuras.append(Estructura(rect, "cabana"))
        m.reservas.append((p, 200))


def _rio(m):
    """Mitad sur del rio: tramos de agua con el centro profundo (la mitad norte es hielo)."""
    g = m.geo
    y = g.centro.y + RIO_LAGO_RADIO * 0.6
    while y < g.rect.bottom + RIO_LAGO_RADIO * 0.5:
        ch = mundo.Charco(g.x_este(y), min(y, g.rect.bottom - 40), RIO_LAGO_RADIO)
        ch.es_rio = True
        m.charcos.append(ch)
        y += RIO_LAGO_PASO


def _lagos(m):
    g = m.geo
    intentos = 0
    while sum(not getattr(c, "es_rio", False) for c in m.charcos) < LAGOS_MEDIO and intentos < 600:
        intentos += 1
        radio = random.choice((random.randint(160, 280), random.randint(310, 420)))
        p = g.punto(MEDIO, random, BORDE_LIBRE + radio + 80)
        if not g.dentro(MEDIO, p, radio + 120) or not m.libre(p, radio + 100) or m.en_agua(p, radio + 400):
            continue
        m.charcos.append(mundo.Charco(p.x, p.y, radio))
        m.reservas.append((p, radio + 60))
    intentos = 0
    while len(m.lagos_helados) < LAGOS_HELADOS and intentos < 400:
        intentos += 1
        rx, ry = random.randint(220, 420), random.randint(150, 280)
        p = g.punto(ESTE, random, BORDE_LIBRE + rx)
        rect = pygame.Rect(round(p.x - rx), round(p.y - ry), rx * 2, ry * 2)
        if not g.dentro(ESTE, p, rx + 80) or not m.libre(p, rx + 60) or rect.colliderect(m.ovalo_cuevas.inflate(200, 200)) \
                or any(rect.colliderect(l.inflate(400, 400)) for l in m.lagos_helados):
            continue
        m.lagos_helados.append(rect)
        m.reservas.append((p, rx + 40))


def _cueva(m, p, zona):
    roca = mundo.Roca(p.x, p.y, LADO_CUEVA)
    roca.es_cueva = True
    roca.angulo_entrada = random.uniform(0, math.tau)
    m.rocas.append(roca)
    m.cuevas[zona].append(roca)
    m.reservas.append((p, LADO_CUEVA))


def _rocas(m):
    g = m.geo
    for u, v in CUEVAS_MEDIO:
        _cueva(m, g.absoluto(u, v), MEDIO)
    c = pygame.Vector2(m.ovalo_cuevas.center)
    for k in range(CUEVAS_ESTE):
        _cueva(m, c + pygame.Vector2(m.ovalo_cuevas.width * 0.28, 0).rotate(120 * k + 30), ESTE)
    for zona, n in ROCAS.items():
        puestas = intentos = 0
        while puestas < n and intentos < n * 20:
            intentos += 1
            lado = mundo._lado_roca(0.03)
            p = g.punto(zona, random, BORDE_LIBRE + lado)
            if zona == ESTE and m.ovalo_cuevas.collidepoint(p):
                lado = min(lado, 130)
            elif not m.libre(p, lado):
                continue
            if not g.dentro(zona, p, lado) or m.en_agua(p, lado + 30) or m.en_hielo(p, lado):
                continue
            rect = pygame.Rect(0, 0, lado, lado)
            rect.center = (round(p.x), round(p.y))
            if any(r.rect.colliderect(rect.inflate(60, 60)) for r in m.rocas):
                continue
            m.rocas.append(mundo.Roca(p.x, p.y, lado))
            puestas += 1


def _vegetacion(m):
    g = m.geo
    veg = V.SistemaVegetacion(LIMITE, mundo.ZONA_SEGURA_SPAWN, m.charcos, None, generar=False)
    veg.todo_bosque = True
    m.vegetacion = veg
    ocupado = V.RejillaEspacial(V.CELDA_REJILLA)        # separacion entre arboles
    for r in m.rocas + m.estructuras:
        ocupado.agregar(r.rect.inflate(40, 40))
    for l in m.lagos_helados:
        ocupado.agregar(l)

    def sitio(p, radio, caja):
        return (m.libre(p, radio) and not m.en_agua(p, radio + 20) and not m.en_hielo(p, radio)
                and not g.en_rio(p, radio + 40) and not ocupado.hay_colision(caja))

    def arbol(zona, tipo, escala, espaciado):
        for _ in range(30):
            p = g.punto(zona, random, BORDE_LIBRE)
            rt, rc = round(V.ARBOL_TRONCO_BASE * escala), round(V.ARBOL_COPA_BASE * escala)
            caja = pygame.Rect(0, 0, espaciado, espaciado)
            caja.center = (round(p.x), round(p.y))
            if not g.dentro(zona, p, rt + 40) or not sitio(p, rt + 30, caja):
                continue
            a = V.Arbol(p.x, p.y, tipo, escala, rt, rc)
            a.caja_rejilla = pygame.Rect(0, 0, rt * 2 + 16, rt * 2 + 16)
            a.caja_rejilla.center = caja.center
            veg.rejilla.agregar(a.caja_rejilla)
            ocupado.agregar(caja)
            veg.arboles.append(a)
            return a
        return None

    for zona, n in GIGANTES.items():
        for _ in range(n):
            arbol(zona, V.TIPO_GIGANTE, ESCALA_GIGANTE, ESPACIADO_GIGANTE)
    for zona, n in ARBOLES.items():
        for _ in range(n):
            if zona == OESTE:                   # todos como el EverTree (frondoso grande)
                arbol(zona, "frondoso", random.uniform(1.5, 1.9), ESPACIADO_ARBOL)
            elif zona == ESTE:
                arbol(zona, V.TIPO_PINO_NEVADO, random.uniform(V.ARBOL_ESCALA_MIN, V.ARBOL_ESCALA_MAX), ESPACIADO_ARBOL)
            else:
                arbol(zona, random.choice(("frondoso", "frondoso", "pino")),
                      random.uniform(V.ARBOL_ESCALA_MIN, V.ARBOL_ESCALA_MAX), ESPACIADO_ARBOL)
    tipos = (V.TIPO_ESCONDITE,) * 6 + (V.TIPO_VENENOSO,) * 3 + (V.TIPO_FRUTAL,)
    for zona, n in ARBUSTOS.items():
        puestos = 0
        for _ in range(n * 20):
            if puestos >= n:
                break
            tipo = random.choice(tipos)
            minimo = V.DIAMETRO_MIN_FRUTAL if tipo == V.TIPO_FRUTAL else V.DIAMETRO_MIN
            radio = random.randint(minimo, V.DIAMETRO_MAX) // 2
            p = g.punto(zona, random, BORDE_LIBRE + radio)
            caja = pygame.Rect(0, 0, radio * 2 + 30, radio * 2 + 30)
            caja.center = (round(p.x), round(p.y))
            if not g.dentro(zona, p, radio + 20) or not sitio(p, radio, caja) or veg.rejilla.hay_colision(caja):
                continue
            a = V.Arbusto(p.x, p.y, radio, tipo)
            a.caja_rejilla = caja
            veg.rejilla.agregar(caja)
            ocupado.agregar(caja)
            veg.arbustos.append(a)
            puestos += 1
    for zona, n in PASTO.items():
        for _ in range(n):
            p = g.punto(zona, random, BORDE_LIBRE)
            if g.dentro(zona, p, 20) and not m.en_agua(p, 10) and not m.en_hielo(p):
                veg.pasto.append(V.Pasto(p.x, p.y, random.uniform(V.PASTO_ESCALA_MIN, V.PASTO_ESCALA_MAX)))
    for _ in range(FLORES_MEDIO):
        p = g.punto(MEDIO, random, BORDE_LIBRE)
        if g.dentro(MEDIO, p, 20) and not m.en_agua(p, 10):
            veg.flores.append(V.Flor(p.x, p.y, random.choice(V.COLORES_FLOR)))
    # pastizales (madrigueras de conejo) en el centro y en el este
    for zona, n in ((MEDIO, 6), (ESTE, 2)):
        for _ in range(n):
            veg.pastizales.append((g.punto(zona, random, BORDE_LIBRE + 600), 450))
    veg.registrar_obstaculos(m.rocas + m.estructuras, quitar_cobertura=True)
