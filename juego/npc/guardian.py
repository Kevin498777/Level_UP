"""Guardianes (semidioses): la ultima raza de NPC (Fase 6.4 del plan de NPC).

- 2 guardianes, uno a cada lado de la puerta norte (puntos 'Guardian' del mapa). Son el doble de
  grandes que el jugador (tamano 2) y llevan siempre el Mandoble desenfundado, al nivel maximo y
  sin desgaste. Sin habilidades; vida 999, fuerza 9, energia 0, escudos 999 (fisico y magico).
  No suben de nivel (nivel maximo 1). Caminan a VELOCIDAD_PX_S (70 px/s) con el Mandoble fuera.
- Indicaciones del usuario (02/12/2026): protegen la puerta en todo momento y no se mueven de su
  puesto salvo que les golpeen; pelean en equipo (si golpeas a uno, van los dos).
- Sin odio: solo se defienden. Ningun animal los ataca (facciones) y ellos no cazan.
- Al recibir un golpe (cualquiera de los dos) persiguen al agresor PERSECUCION s desde el ultimo
  golpe, sin alejarse mas de RADIO_PERSECUCION px de su puesto; despues vuelven y miran al sur.
- Cierran el paso (se ponen delante de la puerta) a un asesino (asesino >= ASESINO_BLOQUEO) que se
  acerca, salvo que sea Hereje (titulos.py). La Ciudad Humana aun no existe: puede_pasar(jugador)
  queda listo para cuando la puerta funcione.
- Cadencia +2 (el plan decia +4); se pueden matar: dan RECOMPENSA_XP de XP, RECOMPENSA_MONEDAS
  monedas y el titulo Hereje; reaparecen en su puesto a los 5 min.
"""
import math

import pygame

from juego.equipo import herramientas as T
from juego.personajes import titulos as TI
from juego.npc.cerebro import CerebroBot
from juego.personajes.personaje import Personaje

GUARDIAN_CANTIDAD = 2
REAPARICION = 300.0
TAMANO = 2                      # radio 40: el doble que el jugador
ESTADISTICAS = dict(vida=999, fuerza=9, cadencia=2.0, energia=0, escudo=999)
VELOCIDAD_PX_S = 70.0          # px/s caminando con el Mandoble fuera (velocidad 1 = 60 px/s sin arma)
ARMA = "Mandoble"
COLOR_GUARDIAN = (212, 175, 55)
PERSECUCION = 15.0              # s que persigue tras el ultimo golpe recibido
RADIO_PERSECUCION = 800         # px: no se aleja mas de esto de su puesto
EN_PUESTO = 6                   # px: ya esta en su puesto
CERCA_PUESTO = 80               # px: desde aqui va en linea recta (sin pedir ruta)
ANGULO_GUARDIA = 180.0          # mira al sur (la puerta queda a su espalda)
ALCANCE = 60                    # px del centro del guardian al borde del objetivo a los que su golpe
                                # alcanza (medido: golpea hasta 80 px de centro a centro a un objetivo de radio 20)
RECOMPENSA_XP = 200
RECOMPENSA_MONEDAS = 200
ASESINO_BLOQUEO = 100           # "asesino" con el que no te dejan pasar (como la Ciudad Humana)
DISTANCIA_BLOQUEO = 500         # px de la puerta a los que un asesino hace que cierren el paso
SEPARACION_BLOQUEO = 42         # px del centro de la puerta a cada guardian cerrando el paso


def _sin_desgaste(cantidad=1):
    return None


def crear_guardian(k, punto, rng=None, puerta=None):
    """Un guardian en su puesto 'punto': Mandoble al maximo, desenfundado y sin desgaste.
    'puerta': el centro de la puerta que guarda (por defecto, su propio puesto)."""
    e = ESTADISTICAS
    arma = T.crear_herramienta(ARMA)
    while arma.subir_nivel():
        pass
    arma.desgastar = _sin_desgaste      # su mandoble no se rompe nunca
    velocidad = VELOCIDAD_PX_S / 60.0 / max(0.1, 1 - arma.debuff_velocidad)
    p = Personaje("Guardian %d" % (k + 1), punto[0], punto[1], TAMANO, velocidad, e["vida"], e["fuerza"],
                  e["energia"], e["escudo"], COLOR_GUARDIAN, [], arma, e["escudo"])
    p.raza = "Guardian"
    p.cadencia = e["cadencia"]
    p.nivel_maximo = 1                  # no sube de nivel
    p.toma_objetos = False
    p.puesto = pygame.Vector2(punto)
    p.puerta = pygame.Vector2(puerta) if puerta is not None else pygame.Vector2(punto)
    p.angulo = ANGULO_GUARDIA
    if not arma.activa:
        p.alternar_arma()
    return p


def puerta_de(puntos):
    """Centro de la puerta que guardan: entre los puestos (uno a cada lado)."""
    puntos = [pygame.Vector2(p) for p in puntos]
    if not puntos:
        return pygame.Vector2(0, 0)
    return sum(puntos, pygame.Vector2()) / len(puntos)


def creador(puntos):
    """Funcion crear(k, punto, rng) de la poblacion: guardianes que conocen su puerta."""
    puerta = puerta_de(puntos)

    def crear(k, punto, rng=None):
        return crear_guardian(k, punto, rng, puerta)
    return crear


def puede_pasar(jugador):
    """Los guardianes dejan pasar a cualquiera salvo a un asesino que no sea Hereje."""
    return getattr(jugador, "asesino", 0) < ASESINO_BLOQUEO or TI.es_hereje(jugador)


def elegir_punto(puntos):
    """Funcion (k, rng) -> el puesto del guardian k (siempre el mismo: uno a cada lado)."""
    puntos = [pygame.Vector2(p) for p in puntos] or [pygame.Vector2(0, 0)]

    def elegir(k, rng):
        return pygame.Vector2(puntos[k % len(puntos)])
    return elegir


def recompensa(guardian):
    """(XP, monedas) que da matar a un guardian (ademas, el titulo Hereje: titulos.dar_hereje)."""
    return RECOMPENSA_XP, RECOMPENSA_MONEDAS


def _reserva(c):
    return c.vida + c.escudo + c.escudo_magico


class CerebroGuardian(CerebroBot):
    """Guardia en su puesto; si le golpean, persigue al agresor un tiempo y vuelve."""

    def __init__(self, navegador, rng=None, estilo=None, odio=False):
        super().__init__(navegador, rng, estilo, odio=False)
        self.estado = "Guardia"
        self.t_persecucion = 0.0
        self._reserva_previa = None

    def __call__(self, c, ctx, jugador):
        reserva = _reserva(c)
        herido = self._reserva_previa is not None and reserva < self._reserva_previa - 0.01
        self._reserva_previa = reserva
        puesto = getattr(c, "puesto", c.posicion)
        agresor = getattr(c, "ultimo_agresor", None)
        if herido and agresor is not None and getattr(c, "t_agresor", 0) > 0:
            self.alertar(agresor)
            for otro in ctx.combatientes:       # en equipo: van todos los guardianes
                if otro is not c and getattr(otro, "raza", None) == "Guardian" and otro.vida > 0 and \
                        isinstance(getattr(otro, "cerebro", None), CerebroGuardian):
                    otro.cerebro.alertar(agresor)
        a = self.agresor
        if a is not None and (self.t_persecucion <= 0 or not getattr(a, "vivo", True) or getattr(a, "vida", 1) <= 0
                              or (a.posicion - puesto).length() > RADIO_PERSECUCION
                              or getattr(a, "detectable", True) is False):
            self.agresor = None
        if self.agresor is not None or herido:
            self.t_sin_pelea = 0.0              # en pelea no se regenera (fotograma de CerebroBot)
        if self.agresor is not None:
            self.estado = "Defenderse"
            self._atacar(c, self.agresor)
        elif self._debe_bloquear(c, jugador):
            self.estado = "Bloquear"
            self._bloquear(c, jugador)
        else:
            self.estado = "Guardia"
            self._volver(c, puesto)
        self._arma_fuera(c)

    def alertar(self, agresor):
        """Le golpearon (a el o al otro guardian): va a por el agresor."""
        self.agresor = agresor
        self.t_persecucion = PERSECUCION

    @staticmethod
    def _debe_bloquear(c, jugador):
        if jugador is None or jugador.vida <= 0 or getattr(jugador, "inspector", False) or puede_pasar(jugador):
            return False
        return (jugador.posicion - getattr(c, "puerta", c.posicion)).length() <= DISTANCIA_BLOQUEO

    def _bloquear(self, c, jugador):
        """Delante de la puerta, hombro con hombro con el otro guardian, mirando al asesino."""
        puerta = getattr(c, "puerta", c.posicion)
        lado = 1 if c.puesto.x >= puerta.x else -1
        punto = pygame.Vector2(puerta.x + lado * SEPARACION_BLOQUEO, c.puesto.y - 20)
        if self._ir(c, punto):
            hacia = jugador.posicion - c.posicion
            if hacia.length_squared() > 0:
                c.angulo = math.degrees(math.atan2(hacia.x, -hacia.y)) % 360.0

    def _atacar(self, c, objetivo):
        d = (objetivo.posicion - c.posicion).length()
        alcance = ALCANCE + getattr(objetivo, "radio", 15)
        if d > alcance:
            self.nav.ir_a(c, objetivo.posicion)
            c.mantiene_ataque = False
        else:
            self.nav.parar(c)
            if c.objetivo_apuntado is not objetivo:
                c.apuntar(objetivo)
            c.mantiene_ataque = True

    def _volver(self, c, puesto):
        c.mantiene_ataque = False
        if c.objetivo_apuntado is not None:
            c.apuntar(None)
        if self._ir(c, puesto):
            c.angulo = ANGULO_GUARDIA

    def _ir(self, c, punto):
        """Camina hasta 'punto' (con ruta si esta lejos). Devuelve True si ya esta alli."""
        d = (punto - c.posicion).length()
        if d > CERCA_PUESTO:
            self.nav.ir_a(c, punto)             # con ruta (no repite la peticion si ya va)
            return False
        if self.nav.objetivo is not None:
            self.nav.parar(c)
        if d > EN_PUESTO:
            c.mover_a(punto)                    # el ultimo tramo, en linea recta
            return False
        return True

    @staticmethod
    def _arma_fuera(c):
        if c.herramienta is not None and not c.herramienta.activa:
            c.alternar_arma()

    def fotograma(self, c, ctx, dt):
        if self.t_persecucion > 0:
            self.t_persecucion = max(0.0, self.t_persecucion - dt)
        super().fotograma(c, ctx, dt)
        self._arma_fuera(c)
