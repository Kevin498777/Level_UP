"""Pruebas sin ventana de los Enanos (Fase 6.3 del plan de NPC).

- 4 enanos con Espada Larga o Mandoble (500 creaciones), estadisticas de enanos.ESTADISTICAS,
  escudo fisico = magico, nivel maximo 30 y una potenciada en el 20.
- Nacen a la salida de una cueva de oso (una por cueva, en celda libre) y no se quedan: exploran.
- Un oso no les ataca y ellos no cazan osos (prueba de la Fase 5); si cazan otras cosas.
- Reaparecen a los 5 min al nivel 1 en la salida de una cueva.
Uso: python -B pruebas/unitarias/test_enanos.py"""
import os
import random
import sys
PROY = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, PROY); os.chdir(PROY)
import pygame
pygame.init()
pygame.display.set_mode((10, 10))
from juego.nucleo import mundo
from juego.terreno import mapa
from juego.criaturas import fauna as F
from juego.npc import cerebro as CB
from juego.npc import humanos as HU
from juego.npc import enanos as EN
from juego.terreno.navegacion import ColaRutas
from juego.personajes.personaje import Personaje
from juego.terreno.spawn import Casa
from juego.nucleo.limite_mundo import LIMITE

fallos = []
DT = 1 / 60


def comprobar(cond, texto):
    print(("OK   " if cond else "FALLO ") + texto)
    if not cond:
        fallos.append(texto)


random.seed(7)
datos = mapa.leer("principal")
charcos, veg, rocas = mapa.construir(datos)
rocas.extend(Casa(mundo.CENTRO_MUNDO).paredes)
fauna = F.SistemaFauna(LIMITE, veg, charcos, rocas)
ctx = mundo.Contexto(rocas, veg, charcos, fauna, (0, 0, mundo.TAMANO_MUNDO, mundo.TAMANO_MUNDO))
ctx.rejilla_paso = mundo.cargar_rejilla_paso("principal", charcos, veg, rocas)
ctx.cola_rutas = ColaRutas(ctx.rejilla_paso)
jugador = Personaje("Lejos", -99999, -99999, 1, 1, 30, 2, 100, 0, (0, 0, 255), [], None)
jugador.inspector = True
puntos = datos.get("aparicion", {}).get("Enanos", [])
elegir = EN.elegir_punto(fauna, ctx.rejilla_paso, puntos)
rej = ctx.rejilla_paso

print("--- Poblacion y estadisticas")
pob = HU.PoblacionHumanos(ctx, puntos, random.Random(4), cantidad=EN.ENANOS_CANTIDAD, crear=EN.crear_enano,
                          reaparicion=EN.REAPARICION, elegir_punto=elegir)
enanos = [c for c in ctx.combatientes if getattr(c, "raza", None) == "Enanos"]
e = EN.ESTADISTICAS
comprobar(len(enanos) == 4, "4 enanos")
comprobar(all(c.vida_max == e["vida"] and c.fuerza == e["fuerza"] and c.energia_max == e["energia"]
              and c.escudo_max_base == e["escudo"] == c.escudo_magico_max_base and c.nivel_maximo == 30 for c in enanos),
          "vida %g, fuerza %g, energia %g, escudos %g/%g, nivel maximo 30" % (e["vida"], e["fuerza"], e["energia"], e["escudo"], e["escudo"]))
armas = {EN.crear_enano(0, (0, 0), random.Random(k)).herramienta.nombre for k in range(500)}
comprobar(armas == set(EN.ARMAS), "armas: %s" % sorted(armas))
p = enanos[0]
p.ganar_xp(10 ** 6)
comprobar(p.nivel == 30, "llega al 30 y no pasa (%d)" % p.nivel)
cb = CB.CerebroBot(None, random.Random(1))
con_pot = [h for h in p.habilidades if getattr(h, "tiene_potenciada", False)]
cb._gastar_puntos(p)
comprobar(not con_pot or len(p.habilidades_potenciadas) == 1, "una potenciada en el 20 (%s)" % sorted(p.habilidades_potenciadas))

print("--- Nacen en las cuevas de oso")
comprobar(len(elegir.cuevas) == len(fauna.osos) > 0 and all(rej.libre(*rej.celda_de(q)) for q in elegir.cuevas),
          "%d salidas de cueva, todas en celda libre" % len(elegir.cuevas))
for c in enanos:
    cerca = min((c.posicion - (o.entrada)).length() for o in fauna.osos)
    comprobar(cerca < 150, "%s nace a %.0f px de la entrada de una cueva" % (c.nombre, cerca))
inicio = {id(c): pygame.Vector2(c.posicion) for c in enanos}
zona = pygame.Rect(-100000, -100000, 300000, 300000)
for _ in range(int(20 / DT)):
    fauna.actualizar(DT, jugador, pygame.Rect(0, 0, mundo.TAMANO_MUNDO, mundo.TAMANO_MUNDO), (), ctx.combatientes)
    mundo.actualizar_otros_combatientes(ctx, DT, jugador, zona)
    for c in enanos:
        c.vida = c.vida_max                     # solo se mide si se mueven
movidos = sum((c.posicion - inicio[id(c)]).length() > 150 for c in enanos)
comprobar(movidos >= 3, "no se quedan en la cueva: %d de 4 se alejan mas de 150 px en 20 s" % movidos)

print("--- Muerte y reaparicion")
uno = enanos[1]
uno.vida = 0
for caido in mundo.retirar_combatientes_muertos(ctx):
    pob.murio(caido)
for _ in range(int(EN.REAPARICION / 0.5) + 2):
    pob.actualizar(0.5)
nuevo = [c for c in ctx.combatientes if getattr(c, "raza", None) == "Enanos" and c not in enanos]
comprobar(len(nuevo) == 1 and nuevo[0].nivel == 1 and nuevo[0].vida == e["vida"]
          and min((nuevo[0].posicion - q).length() for q in elegir.cuevas) < 1,
          "reaparece a los %g s al nivel 1 en la salida de una cueva" % EN.REAPARICION)

print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
sys.exit(1 if fallos else 0)
