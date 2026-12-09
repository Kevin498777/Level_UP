"""Elfos: la tercera raza de NPC (Fase 6.2 del plan de NPC).

- 4 elfos, solo con Arco; 3 habilidades al azar que no cambian; vida 80, fuerza 5, velocidad 1,
  cadencia +0, energia 200, escudos 0; nivel maximo 30 y una potenciada al azar en el 20.
- Odio (facciones.ODIO): humano 30 %, enano 20 %, semihumano 0 %. Solo atacan animales hostiles.
- El 80 % nace escondido en un arbusto de un bosque; el resto, en sus puntos del mapa (al sur).
- Arbustos (decision del 01/12/2026: atacan desde ahi, como emboscada):
  * Explorando, a menudo van a esconderse en un arbusto cercano y esperan alli un rato.
  * Escondidos (no se les ve), disparan con el arco cargado al maximo a lo que se ponga a tiro
    sin salir del arbusto (EMBOSCADA_ALCANCE).
  * Huyendo, buscan el arbusto mas cercano: dentro los animales les pierden la pista.
- Reaparecen a los 5 min al nivel 1 (otra vez el 80 % en un bosque).
"""
import random

import pygame

from juego.equipo import habilidades as H
from juego.equipo import herramientas as T
from juego.npc.cerebro import CerebroBot, EXPLORAR, CAZAR, DEFENDERSE, HUIR
from juego.personajes.personaje import Personaje
from juego.terreno.vegetacion import TIPO_VENENOSO

ELFOS_CANTIDAD = 4
REAPARICION = 300.0
NIVEL_MAXIMO_ELFO = 30
PROB_BOSQUE = 0.80
ESTADISTICAS = dict(vida=80, fuerza=5, velocidad=1, cadencia=0.0, energia=200, escudo=0)
COLOR_ELFO = (150, 205, 140)
TECLAS = ((pygame.K_2, "2"), (pygame.K_3, "3"), (pygame.K_4, "4"))

PROB_ESCONDERSE = 0.6           # al elegir donde explorar: va a un arbusto cercano a esperar
ARBUSTO_CERCA = 1500            # px a los que busca arbusto para esconderse explorando
ARBUSTO_HUIDA = 600             # px a los que busca arbusto huyendo
ESPERA_ESCONDIDO = (15.0, 40.0) # s que espera escondido antes de seguir explorando
EMBOSCADA_ALCANCE = 280         # px: escondido, dispara sin salir (el arco llega a 300 con 5 s)
CARGA_EMBOSCADA = (5.0, 5.4)    # s de carga del arco desde el arbusto (al 100 %)


# Variantes del Mapa Elfico (Notas futuras, 09/12/2026). factor: vida, daño (fuerza) y escudos;
# recompensa: XP y monedas al matarlo. odio: clave de facciones.ODIO. flecha: efecto de cada flecha
# que acierta (flecha_especial). aliado_monstruos: ni atacan monstruos ni los monstruos a ellos.
VARIANTES = {
    "frio": dict(nombre="Elfo del frío", factor=1.2, recompensa=1.2, odio="Elfos:frio", flecha="hielo",
                 color=(170, 215, 240), aliado_monstruos=False),
    "oscuro": dict(nombre="Elfo oscuro", factor=1.6, recompensa=1.6, odio="Elfos:oscuro", flecha="veneno",
                   color=(78, 70, 110), aliado_monstruos=True),
}
HIELO_RALENTIZACION, HIELO_DURACION = 0.20, 2.0     # flecha de hielo: -20 % de velocidad 2 s (no se suma)
VENENO_TOTAL, VENENO_DURACION = 10, 10.0            # flecha envenenada: 1 por segundo 10 s (no se suma)


def crear_elfo(k, punto, rng, variante=None):
    """Un elfo de nivel 1 con Arco y 3 habilidades al azar ('variante': None, "frio" u "oscuro")."""
    e = ESTADISTICAS
    v = VARIANTES.get(variante)
    f = v["factor"] if v else 1.0
    habs = [H.crear_habilidad(n) for n in rng.sample(H.HABILIDADES_NPC, 3)]
    for h, (tecla, texto) in zip(habs, TECLAS):
        h.asignar_tecla(tecla, texto)
    nombre = "%s %d" % (v["nombre"] if v else "Elfo", k + 1)
    p = Personaje(nombre, punto[0], punto[1], 1, e["velocidad"], round(e["vida"] * f), e["fuerza"] * f,
                  e["energia"], e["escudo"] * f, v["color"] if v else COLOR_ELFO, habs, T.crear_herramienta("Arco"),
                  e["escudo"] * f)
    p.raza = "Elfos"
    p.cadencia = e["cadencia"]
    p.nivel_maximo = NIVEL_MAXIMO_ELFO
    p.toma_objetos = False
    p.variante = variante
    if v:
        p.clave_odio = v["odio"]
        p.factor_recompensa = v["recompensa"]
        p.flecha_especial = v["flecha"]
        p.aliado_monstruos = v["aliado_monstruos"]
    return p


def creador(variante):
    """crear(k, punto, rng) de una variante (para PoblacionHumanos)."""
    return lambda k, punto, rng: crear_elfo(k, punto, rng, variante)


def efecto_flecha(autor, objetivo):
    """Lo que hace una flecha de un elfo del frio (hielo) o de un elfo oscuro (veneno) al acertar."""
    efecto = getattr(autor, "flecha_especial", None)
    if efecto == "hielo":
        activa = getattr(objetivo, "tiempo_ralentizacion", 0.0) > 0
        objetivo.ralentizacion = max(HIELO_RALENTIZACION, getattr(objetivo, "ralentizacion", 0.0) if activa else 0.0)
        objetivo.tiempo_ralentizacion = max(HIELO_DURACION, objetivo.tiempo_ralentizacion if activa else 0.0)
    elif efecto == "veneno" and hasattr(objetivo, "veneno"):
        actual = getattr(objetivo, "veneno", None)
        if actual is None or not getattr(actual, "activo", True):
            H.aplicar_veneno(objetivo, VENENO_TOTAL, VENENO_DURACION)


def es_escondite(arbusto, radio_personaje=20):
    """Arbusto en el que un elfo cabe y puede quedarse (la hierba venenosa le haria dano)."""
    return arbusto.tipo != TIPO_VENENOSO and arbusto.radio >= radio_personaje


def arbustos_de_bosque(vegetacion):
    """Arbustos-escondite dentro de algun bosque."""
    return [a for a in vegetacion.arbustos if es_escondite(a)
            and any((a.centro - c).length() <= r for c, r in vegetacion.bosques)]


def elegir_punto(vegetacion, puntos, rng_fijo=None):
    """Funcion (k, rng) -> punto de nacimiento: el PROB_BOSQUE de las veces el centro de un
    arbusto de bosque; si no, uno de los puntos de aparicion de los elfos del mapa."""
    en_bosque = arbustos_de_bosque(vegetacion)
    puntos = [pygame.Vector2(p) for p in puntos]

    def elegir(k, rng):
        if en_bosque and rng.random() < PROB_BOSQUE:
            return pygame.Vector2(rng.choice(en_bosque).centro)
        return pygame.Vector2(rng.choice(puntos)) if puntos else pygame.Vector2(0, 0)
    elegir.arbustos = en_bosque
    return elegir


class CerebroElfo(CerebroBot):
    """El cerebro de siempre con los arbustos: esconderse explorando, emboscar y huir a ellos."""

    def __init__(self, navegador, rng=None, estilo=None, odio=False):
        super().__init__(navegador, rng, estilo, odio)
        self.escondite = None
        self.t_escondido = 0.0

    def _arbusto_cercano(self, c, ctx, radio):
        zona = pygame.Rect(0, 0, radio * 2, radio * 2)
        zona.center = (round(c.posicion.x), round(c.posicion.y))
        candidatos = [a for a in ctx.obstaculos.arbustos_en(zona) if es_escondite(a, c.radio)
                      and (a.centro - c.posicion).length() <= radio]
        return min(candidatos, key=lambda a: (a.centro - c.posicion).length_squared()) if candidatos else None

    def escondido(self, c):
        return getattr(c, "oculto", False)

    def _nuevo_destino(self, c, ctx):
        if self.escondido(c) and self.t_escondido > 0:
            self.nav.parar(c)                   # espera escondido
            return
        if self.rng.random() < PROB_ESCONDERSE:
            arbusto = self._arbusto_cercano(c, ctx, ARBUSTO_CERCA)
            if arbusto is not None and not arbusto.contiene(c.posicion):
                self.escondite = arbusto
                self.t_escondido = self.rng.uniform(*ESPERA_ESCONDIDO)
                self.nav.ir_a(c, pygame.Vector2(arbusto.centro), forzar=True)
                return
        self.escondite = None
        super()._nuevo_destino(c, ctx)

    def _elegir_presa(self, c, ctx):
        """Escondido y esperando, solo va a por lo que se pone a tiro (emboscada)."""
        presa = super()._elegir_presa(c, ctx)
        if presa is not None and self.escondido(c) and self.t_escondido > 0 \
                and (presa.posicion - c.posicion).length() > EMBOSCADA_ALCANCE:
            return None
        return presa

    def _pelear(self, c, ctx, objetivo, herido):
        d = (objetivo.posicion - c.posicion).length()
        arco = c.herramienta
        if self.escondido(c) and d <= EMBOSCADA_ALCANCE and arco is not None and hasattr(arco, "iniciar_carga"):
            # Emboscada: no sale del arbusto; carga el arco al maximo y dispara desde dentro
            self.nav.parar(c)
            if not arco.activa:
                c.alternar_arma()
            if c.objetivo_apuntado is not objetivo:
                c.apuntar(objetivo)
            if self.carga is None and not getattr(arco, "cargando", False):
                c.pulsar_ataque()
                self.carga = ("arco", self.rng.uniform(*CARGA_EMBOSCADA))
            self._usar_habilidades(c, ctx, objetivo, d, herido)
            return
        super()._pelear(c, ctx, objetivo, herido)

    def _huir(self, c, ctx):
        if not self.escondido(c):
            arbusto = self._arbusto_cercano(c, ctx, ARBUSTO_HUIDA)
            if arbusto is not None:
                self.nav.ir_a(c, pygame.Vector2(arbusto.centro))
                c.mantiene_ataque = False
                return
        else:
            self.nav.parar(c)                   # dentro no le ven: se queda
            return
        super()._huir(c, ctx)

    def fotograma(self, c, ctx, dt):
        super().fotograma(c, ctx, dt)
        if self.estado == EXPLORAR and self.escondido(c) and self.t_escondido > 0:
            self.t_escondido -= dt


# -----------------------------
# MAPA ELFICO (Notas futuras, 09/12/2026)
# -----------------------------
# 12 elfos normales (4 en el patio del castillo, 8 en las aldeas y el circulo elfico), 6 elfos del
# frio en el este y 6 elfos oscuros junto a sus cabañas del oeste. Cada grupo se queda en su zona.
ELFOS_MAPA_ELFICO = (("normal", None, 12), ("frio", "frio", 6), ("oscuro", "oscuro", 6))
ZONA_VARIANTE = {None: "medio", "frio": "este", "oscuro": "oeste"}
ELFOS_EN_CASTILLO = 4
MARGEN_TERRITORIO = 80


class Territorio:
    """Zona del Mapa Elfico de la que un elfo no sale (mundo.quedarse_en_territorio)."""

    def __init__(self, geo, zona):
        self.geo, self.zona = geo, zona
        self.centro = geo.centro_zona(zona)

    def dentro(self, p):
        x0, x1 = self.geo.limites_x(self.zona, p[1], MARGEN_TERRITORIO)
        return x0 <= p[0] <= x1

    def acotar(self, p):
        return self.geo.acotar(self.zona, p, MARGEN_TERRITORIO)


def _puntos_elficos(mapa, variante):
    """Funcion (k, rng) -> punto de nacimiento de un elfo del Mapa Elfico."""
    geo = mapa.geo

    def cerca(centro, rng, radio=160):
        return pygame.Vector2(centro) + pygame.Vector2(rng.uniform(0, radio), 0).rotate(rng.uniform(0, 360))

    def elegir(k, rng):
        if variante is None:
            if k < ELFOS_EN_CASTILLO:
                return cerca(mapa.patio_puntos[k % len(mapa.patio_puntos)], rng, 80)
            return cerca(rng.choice(mapa.aldeas + [mapa.circulo]), rng)
        if variante == "oscuro":
            r = rng.choice(mapa.cabanas_oscuras)
            return cerca((r.centerx, r.bottom + 90), rng, 60)
        for _ in range(40):
            p = geo.punto("este", rng)
            if mapa.libre(p, 60) and not mapa.en_agua(p, 60):
                return p
        return geo.centro_zona("este")
    return elegir


def poblaciones_elficas(ctx, mapa, semilla=None):
    """Las tres poblaciones de elfos del Mapa Elfico (con su cerebro de elfo y su territorio)."""
    from juego.npc.humanos import PoblacionHumanos             # aqui: humanos.py no depende de este modulo
    res = []
    for i, (_, variante, cantidad) in enumerate(ELFOS_MAPA_ELFICO):
        territorio = Territorio(mapa.geo, ZONA_VARIANTE[variante])

        def crear(k, punto, rng, variante=variante, territorio=territorio):
            elfo = crear_elfo(k, punto, rng, variante)
            elfo.territorio = territorio
            return elfo
        rng = random.Random(None if semilla is None else semilla + 10 + i)
        res.append(PoblacionHumanos(ctx, [], rng, cantidad=cantidad, crear=crear, reaparicion=REAPARICION,
                                    clase_cerebro=CerebroElfo, elegir_punto=_puntos_elficos(mapa, variante)))
    return res
