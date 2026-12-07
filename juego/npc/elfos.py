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


def crear_elfo(k, punto, rng):
    """Un elfo de nivel 1 con Arco y 3 habilidades al azar."""
    e = ESTADISTICAS
    habs = [H.crear_habilidad(n) for n in rng.sample(H.HABILIDADES_NPC, 3)]
    for h, (tecla, texto) in zip(habs, TECLAS):
        h.asignar_tecla(tecla, texto)
    p = Personaje("Elfo %d" % (k + 1), punto[0], punto[1], 1, e["velocidad"], e["vida"], e["fuerza"], e["energia"],
                  e["escudo"], COLOR_ELFO, habs, T.crear_herramienta("Arco"), e["escudo"])
    p.raza = "Elfos"
    p.cadencia = e["cadencia"]
    p.nivel_maximo = NIVEL_MAXIMO_ELFO
    p.toma_objetos = False
    return p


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
