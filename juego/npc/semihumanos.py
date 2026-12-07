"""Semihumanos: la segunda raza de NPC (Fase 6.1 del plan de NPC).

- 4, uno de cada tipo (lobo, conejo, oso, cocodrilo), en los puntos de aparicion "Semihumanos"
  del mapa principal (al este). Reaparecen a los 5 min, al nivel 1, en uno de esos puntos.
- Cada tipo tiene sus armas permitidas y sus estadisticas iniciales (TIPOS); 3 habilidades al
  azar que no cambian; nivel maximo 20 y una potenciada al azar al llegar al 20 (cerebro.py).
- Escudos: el valor de la tabla es a la vez el escudo fisico y el magico.
- Semihumano cocodrilo: en el agua va FACTOR_AGUA_COCODRILO veces mas rapido (no le frena).
- Odio segun el tipo (facciones.ODIO); matarlo te da la XP y las monedas de un NPC
  (humanos.recompensa_por_humano) pero no suma "asesino" (eso es solo por humanos).

Balance (01/12/2026, el usuario pidio equilibrarlos segun sus caracteristicas). Los valores del
plan daban: velocidad del oso 0 (no se movia), cadencia del oso +4 (40 puntos de mejora de golpe) y,
en duelos contra jabali y lobo solitario a los niveles 1, 5, 10 y 15 (pruebas/duelos_npc.py, 160 por
tipo), lobo 72 % de victorias, cocodrilo 60 %, oso 43 % y conejo 28 % (humano 36 %). Ajustados para
que los 4 queden parecidos (44-53 %) sin perder su caracter:
- Lobo (rapido y agresivo): vida 50 -> 35, fuerza 4 -> 3, escudos 10 -> 0.
- Conejo (fragil y muy rapido): vida 10 -> 20, fuerza 2 -> 2.5.
- Oso (lento y duro): velocidad -1 -> 0.8, cadencia +4 -> +1, fuerza 4 -> 5.
- Cocodrilo (acorazado, x3 en el agua): vida 50 -> 40, escudos 40 -> 25.
Resultado: lobo 48 %, oso 48 %, cocodrilo 53 %, conejo 44 % (humano 36 %).
"""
import random

import pygame

from juego.equipo import habilidades as H
from juego.equipo import herramientas as T
from juego.personajes.personaje import Personaje

SEMIHUMANOS_CANTIDAD = 4
REAPARICION = 300.0
NIVEL_MAXIMO_SEMIHUMANO = 20
FACTOR_AGUA_COCODRILO = 3.0
TECLAS = ((pygame.K_2, "2"), (pygame.K_3, "3"), (pygame.K_4, "4"))

TIPOS = {
    "lobo": dict(armas=("Espada Ligera", "Espada Larga", "Mandoble", "Dagas Simples"),
                 vida=35, fuerza=3, velocidad=2, cadencia=0.0, energia=50, escudo=0, color=(120, 110, 125)),
    "conejo": dict(armas=("Espada Ligera", "Dagas Simples"),
                   vida=20, fuerza=2.5, velocidad=4, cadencia=0.0, energia=50, escudo=0, color=(196, 172, 140)),
    "oso": dict(armas=("Espada Ligera", "Espada Larga", "Escudo"),
                vida=80, fuerza=5, velocidad=0.8, cadencia=1.0, energia=30, escudo=20, color=(110, 78, 52)),
    "cocodrilo": dict(armas=("Espada Larga", "Dagas Simples"),
                      vida=40, fuerza=2, velocidad=1, cadencia=0.0, energia=50, escudo=25, color=(84, 120, 70)),
}
ORDEN_TIPOS = ("lobo", "conejo", "oso", "cocodrilo")


def crear_semihumano(tipo, punto, rng):
    """Un semihumano de nivel 1 del tipo indicado, con un arma permitida y 3 habilidades al azar."""
    t = TIPOS[tipo]
    arma = T.crear_herramienta(rng.choice(t["armas"]))
    habs = [H.crear_habilidad(n) for n in rng.sample(H.HABILIDADES_NPC, 3)]
    for h, (tecla, texto) in zip(habs, TECLAS):
        h.asignar_tecla(tecla, texto)
    p = Personaje("Semihumano %s" % tipo, punto[0], punto[1], 1, t["velocidad"], t["vida"], t["fuerza"],
                  t["energia"], t["escudo"], t["color"], habs, arma, t["escudo"])
    p.raza = "Semihumanos"
    p.tipo_raza = tipo
    p.cadencia = t["cadencia"]
    p.nivel_maximo = NIVEL_MAXIMO_SEMIHUMANO
    if tipo == "cocodrilo":
        p.factor_agua = FACTOR_AGUA_COCODRILO
    p.toma_objetos = False
    return p


def crear_por_indice(k, punto, rng):
    """Para PoblacionHumanos: el NPC numero k es el tipo k (siempre uno de cada)."""
    return crear_semihumano(ORDEN_TIPOS[k % len(ORDEN_TIPOS)], punto, rng)
