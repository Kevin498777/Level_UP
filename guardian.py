"""Guardianes (semidioses): la ultima raza de NPC (Fase 6.4 del plan de NPC).

- 2 guardianes, uno a cada lado de la puerta norte (puntos 'Guardian' del mapa). Son el doble de
  grandes que el jugador (tamano 2) y llevan siempre el Mandoble desenfundado, al nivel maximo y
  sin desgaste. Sin habilidades; vida 999, fuerza 9, velocidad 1, energia 0, escudos 999 (fisico y
  magico). No suben de nivel (nivel maximo 1).
- Indicaciones del usuario (02/12/2026): protegen la puerta en todo momento y no se mueven de su
  puesto salvo que les golpeen.
- Sin odio: solo se defienden. Ningun animal los ataca (facciones) y ellos no cazan.
- Al recibir un golpe persiguen a quien se lo dio PERSECUCION s desde el ultimo golpe, sin
  alejarse mas de RADIO_PERSECUCION px de su puesto; despues vuelven a el y miran al sur.
- Valores propuestos el 01/12 y aceptados el 02/12: cadencia +2 (el plan decia +4); se pueden
  matar; dan RECOMPENSA_XP de XP y RECOMPENSA_MONEDAS monedas y reaparecen en su puesto a los 5 min.
"""
import pygame

import herramientas as T
from cerebro import CerebroBot
from personaje import Personaje

GUARDIAN_CANTIDAD = 2
REAPARICION = 300.0
TAMANO = 2                      # radio 40: el doble que el jugador
ESTADISTICAS = dict(vida=999, fuerza=9, velocidad=1, cadencia=2.0, energia=0, escudo=999)
ARMA = "Mandoble"
COLOR_GUARDIAN = (212, 175, 55)
PERSECUCION = 15.0              # s que persigue tras el ultimo golpe recibido
RADIO_PERSECUCION = 800         # px: no se aleja mas de esto de su puesto
EN_PUESTO = 6                   # px: ya esta en su puesto
CERCA_PUESTO = 80               # px: desde aqui va en linea recta (sin pedir ruta)
ANGULO_GUARDIA = 180.0          # mira al sur (la puerta queda a su espalda)
ALCANCE = 60                    # px del centro del guardian al borde del objetivo a los que su golpe
                                # alcanza (medido: golpea hasta 80 px de centro a centro a un objetivo de radio 20)
RECOMPENSA_XP = 300
RECOMPENSA_MONEDAS = 200


def _sin_desgaste(cantidad=1):
    return None


def crear_guardian(k, punto, rng=None):
    """Un guardian en su puesto 'punto': Mandoble al maximo, desenfundado y sin desgaste."""
    e = ESTADISTICAS
    arma = T.crear_herramienta(ARMA)
    while arma.subir_nivel():
        pass
    arma.desgastar = _sin_desgaste      # su mandoble no se rompe nunca
    p = Personaje("Guardian %d" % (k + 1), punto[0], punto[1], TAMANO, e["velocidad"], e["vida"], e["fuerza"],
                  e["energia"], e["escudo"], COLOR_GUARDIAN, [], arma, e["escudo"])
    p.raza = "Guardian"
    p.cadencia = e["cadencia"]
    p.nivel_maximo = 1                  # no sube de nivel
    p.toma_objetos = False
    p.puesto = pygame.Vector2(punto)
    p.angulo = ANGULO_GUARDIA
    if not arma.activa:
        p.alternar_arma()
    return p


def elegir_punto(puntos):
    """Funcion (k, rng) -> el puesto del guardian k (siempre el mismo: uno a cada lado)."""
    puntos = [pygame.Vector2(p) for p in puntos] or [pygame.Vector2(0, 0)]

    def elegir(k, rng):
        return pygame.Vector2(puntos[k % len(puntos)])
    return elegir


def recompensa(guardian):
    """(XP, monedas) que da matar a un guardian."""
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
            self.agresor = agresor
            self.t_persecucion = PERSECUCION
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
        else:
            self.estado = "Guardia"
            self._volver(c, puesto)
        self._arma_fuera(c)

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
        d = (puesto - c.posicion).length()
        if d > CERCA_PUESTO:
            self.nav.ir_a(c, puesto)            # con ruta (no repite la peticion si ya va)
        else:
            if self.nav.objetivo is not None:
                self.nav.parar(c)
            if d > EN_PUESTO:
                c.mover_a(puesto)               # el ultimo tramo, en linea recta
            else:
                c.angulo = ANGULO_GUARDIA

    @staticmethod
    def _arma_fuera(c):
        if c.herramienta is not None and not c.herramienta.activa:
            c.alternar_arma()

    def fotograma(self, c, ctx, dt):
        if self.t_persecucion > 0:
            self.t_persecucion = max(0.0, self.t_persecucion - dt)
        super().fotograma(c, ctx, dt)
        self._arma_fuera(c)
