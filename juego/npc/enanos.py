"""Enanos: la cuarta raza de NPC (Fase 6.3 del plan de NPC).

- 4 enanos con Espada Larga o Mandoble; 3 habilidades al azar que no cambian; vida 100, fuerza
  3.5, velocidad 1, cadencia +0, energia 50, escudos 20 (fisico y magico); nivel maximo 30 y una
  potenciada al azar en el 20 (confirmado por el usuario el 01/12/2026, como las demas razas).
- Balance (01/12/2026): con los valores del plan (vida 120, fuerza 4, escudos 30) ganaban el 82 %
  de los duelos contra jabali y lobo solitario (pruebas/duelos_npc.py --npc enano); los semihumanos
  44-53 % y los elfos 78 % (solo lobo). Bajados a 100 / 3.5 / 20: 75 %. Siguen siendo los mas duros
  (tanques con armas pesadas) sin pasar por encima del resto.
- Odio (facciones.ODIO): humano 10 %, elfo 30 %, semihumano 10 % (igual para los 4 tipos).
- No atacan osos y los osos no los atacan (facciones).
- Aparecen a la salida de una cueva de oso al azar (no se quedan en ella: luego exploran). Si no
  hay cuevas, en sus puntos del mapa (al oeste). Reaparecen a los 5 min al nivel 1.
"""
import pygame

from juego.equipo import habilidades as H
from juego.equipo import herramientas as T
from juego.personajes.personaje import Personaje

ENANOS_CANTIDAD = 4
REAPARICION = 300.0
NIVEL_MAXIMO_ENANO = 30
ARMAS = ("Espada Larga", "Mandoble")
ESTADISTICAS = dict(vida=100, fuerza=3.5, velocidad=1, cadencia=0.0, energia=50, escudo=20)
COLOR_ENANO = (176, 120, 80)
SALIDA_CUEVA = 60               # px por delante de la entrada de la cueva
TECLAS = ((pygame.K_2, "2"), (pygame.K_3, "3"), (pygame.K_4, "4"))


def crear_enano(k, punto, rng):
    """Un enano de nivel 1 con Espada Larga o Mandoble y 3 habilidades al azar."""
    e = ESTADISTICAS
    habs = [H.crear_habilidad(n) for n in rng.sample(H.HABILIDADES_NPC, 3)]
    for h, (tecla, texto) in zip(habs, TECLAS):
        h.asignar_tecla(tecla, texto)
    p = Personaje("Enano %d" % (k + 1), punto[0], punto[1], 1, e["velocidad"], e["vida"], e["fuerza"], e["energia"],
                  e["escudo"], COLOR_ENANO, habs, T.crear_herramienta(rng.choice(ARMAS)), e["escudo"])
    p.raza = "Enanos"
    p.cadencia = e["cadencia"]
    p.nivel_maximo = NIVEL_MAXIMO_ENANO
    p.toma_objetos = False
    return p


def salidas_de_cuevas(fauna, rejilla=None):
    """Un punto libre justo fuera de la entrada de cada cueva de oso."""
    puntos = []
    for oso in fauna.osos:
        p = oso.entrada + oso.entrada_dir * SALIDA_CUEVA
        if rejilla is not None:
            celda = rejilla.libre_cercana(*rejilla.celda_de(p))
            if celda is None:
                continue
            p = rejilla.centro_de(*celda)
        puntos.append(pygame.Vector2(p))
    return puntos


def elegir_punto(fauna, rejilla, puntos):
    """Funcion (k, rng) -> punto de nacimiento: la salida de una cueva de oso al azar (o uno de
    los puntos de los enanos del mapa si no hay cuevas)."""
    cuevas = salidas_de_cuevas(fauna, rejilla)
    puntos = [pygame.Vector2(p) for p in puntos]

    def elegir(k, rng):
        if cuevas:
            return pygame.Vector2(rng.choice(cuevas))
        return pygame.Vector2(rng.choice(puntos)) if puntos else pygame.Vector2(0, 0)
    elegir.cuevas = cuevas
    return elegir
