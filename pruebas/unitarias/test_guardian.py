"""Pruebas sin ventana de los Guardianes (Fase 6.4 del plan de NPC).

- 2 guardianes, uno a cada lado de la puerta norte, el doble de grandes que el jugador, con el
  Mandoble al maximo y desenfundado (sin desgaste), sin habilidades y con guardian.ESTADISTICAS.
- No suben de nivel, nadie les tiene odio y ningun animal los ataca.
- Sin golpes no se mueven de su puesto (y miran al sur con el arma fuera).
- Pelean en equipo: si golpeas a uno van los dos; persiguen y hieren al agresor a 70 px/s; lo dejan
  a los PERSECUCION s sin mas golpes o si se aleja mas de RADIO_PERSECUCION px del puesto, y vuelven.
- A un asesino (asesino >= 100) que se acerca le cierran el paso delante de la puerta sin atacarle;
  si es Hereje no.
- Lejos de la camara (resumidos) vuelven a su puesto y no mueren.
- Matarlo da guardian.recompensa; reaparece a los 5 min en su mismo puesto.
Uso: python -B pruebas/unitarias/test_guardian.py"""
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
from juego.npc import facciones as FC
from juego.npc import humanos as HU
from juego.equipo import talismanes as TL
from juego.npc import guardian as GU
from juego.personajes import titulos as TI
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
jugador = Personaje("Jugador", -99999, -99999, 1, 1, 30, 2, 100, 0, (0, 0, 255), [], None)
jugador.inspector = True                        # fuera de juego hasta que se use de agresor
puntos = datos.get("aparicion", {}).get("Guardian", [])
zona = pygame.Rect(-100000, -100000, 300000, 300000)
TODO = pygame.Rect(0, 0, mundo.TAMANO_MUNDO, mundo.TAMANO_MUNDO)


def simular(segundos, cada_fotograma=None):
    for _ in range(int(segundos / DT)):
        fauna.actualizar(DT, jugador, TODO, (), ctx.combatientes)
        mundo.actualizar_otros_combatientes(ctx, DT, jugador, zona)
        if not jugador.inspector:
            jugador.actualizar_invulnerabilidad(DT)
            jugador.actualizar_empuje(DT, LIMITE)
        if cada_fotograma:
            cada_fotograma()


print("--- Poblacion y estadisticas")
pob = HU.PoblacionHumanos(ctx, puntos, random.Random(4), cantidad=GU.GUARDIAN_CANTIDAD, crear=GU.creador(puntos),
                          reaparicion=GU.REAPARICION, clase_cerebro=GU.CerebroGuardian,
                          elegir_punto=GU.elegir_punto(puntos))
guardias = [c for c in ctx.combatientes if getattr(c, "raza", None) == FC.GUARDIAN]
e = GU.ESTADISTICAS
comprobar(len(guardias) == 2 and len(puntos) == 2, "2 guardianes (%d puntos en el mapa)" % len(puntos))
comprobar(all((g.posicion - pygame.Vector2(q)).length() < 1 for g, q in zip(guardias, puntos)),
          "cada uno en su puesto junto a la puerta norte")
comprobar(all(abs(q[0] - (puntos[0][0] + puntos[1][0]) / 2) > 50 for q in puntos) and puntos[0][0] < puntos[1][0],
          "uno a cada lado de la puerta")
comprobar(all(g.radio == 40 for g in guardias), "el doble de grandes que el jugador (radio %d frente a 20)" % guardias[0].radio)
comprobar(all(g.vida_max == e["vida"] and g.fuerza == e["fuerza"] and g.energia_max == e["energia"]
              and g.escudo_max_base == e["escudo"] == g.escudo_magico_max_base and g.cadencia == e["cadencia"]
              and not g.habilidades for g in guardias),
          "vida %g, fuerza %g, energia %g, escudos %g/%g, cadencia +%g, sin habilidades"
          % (e["vida"], e["fuerza"], e["energia"], e["escudo"], e["escudo"], e["cadencia"]))
arma = guardias[0].herramienta
comprobar(arma.nombre == "Mandoble" and arma.nivel == arma.nivel_max and arma.activa,
          "Mandoble al nivel maximo (%d) y desenfundado" % arma.nivel)
arma.desgastar(10 ** 6)
comprobar(not arma.roto and arma.durabilidad == arma.durabilidad_max, "su Mandoble no se desgasta")
g0 = guardias[0]
g0.ganar_xp(10 ** 6)
comprobar(g0.nivel == 1, "no sube de nivel")
comprobar(all(FC.odio(o, g0) == 0 for o in [jugador] + [type("X", (), {"raza": r, "tipo_raza": t})()
                                                         for r, t in [(FC.ELFOS, None), (FC.ENANOS, None)] +
                                                         [(FC.SEMIHUMANOS, t) for t in FC.TIPOS_SEMIHUMANO]]),
          "ninguna raza le tiene odio")
comprobar(not any(FC.animal_puede_atacar(esp, g0) for esp in ("Lobo", "LoboSolitario", "Oso", "Cocodrilo", "Jabali")),
          "ningun animal lo ataca")

print("--- Sin golpes no se mueve")
simular(20)
comprobar(all((g.posicion - g.puesto).length() < 1 for g in guardias), "20 s sin moverse de su puesto")
comprobar(all(g.herramienta.activa and abs(g.angulo - GU.ANGULO_GUARDIA) < 1 for g in guardias),
          "con el arma fuera, mirando al sur")

print("--- Le golpean: persigue y vuelve")
jugador.inspector = False
jugador.vida_max = jugador.vida = 10 ** 6
jugador.posicion = g0.puesto + pygame.Vector2(0, 300)
jugador.destino = pygame.Vector2(jugador.posicion)
jugador.hitbox.center = (round(jugador.posicion.x), round(jugador.posicion.y))


def golpe():
    g0.recibir_dano(40)
    TL.marcar_agresor(g0, jugador)


otro = guardias[1]
en_puesto = lambda: all(g.cerebro.estado == "Guardia" and (g.posicion - g.puesto).length() < GU.EN_PUESTO + 1
                        for g in guardias)
golpe()
dano, dist, pos = [], [], []
simular(8, lambda: (dano.append(jugador.vida), dist.append((g0.posicion - jugador.posicion).length()),
                    pos.append(pygame.Vector2(g0.posicion))))
comprobar(g0.cerebro.estado == "Defenderse" and min(dist) < GU.ALCANCE + jugador.radio + 5,
          "va a por quien le golpeo (de 300 a %.0f px)" % min(dist))
comprobar(min(dano) < 10 ** 6, "y le hiere (%.0f de dano)" % (10 ** 6 - min(dano)))
comprobar(g0.herramienta.activa, "sigue con el arma fuera")
comprobar(otro.cerebro.estado == "Defenderse" and (otro.posicion - otro.puesto).length() > 100,
          "en equipo: el otro guardian tambien va a por el (se alejo %.0f px de su puesto)"
          % (otro.posicion - otro.puesto).length())
v = (pos[int(2.5 / DT)] - pos[int(0.5 / DT)]).length() / 2.0
comprobar(abs(v - GU.VELOCIDAD_PX_S) < 7, "corre a %.0f px/s con el Mandoble fuera (%g)" % (v, GU.VELOCIDAD_PX_S))
jugador.vida = jugador.vida_max
simular(GU.PERSECUCION + 12, lambda: setattr(jugador, "vida", jugador.vida_max))
comprobar(en_puesto(), "sin mas golpes lo dejan a los %g s y vuelven a su puesto" % GU.PERSECUCION)
golpe()
simular(1)
jugador.posicion = g0.puesto + pygame.Vector2(0, GU.RADIO_PERSECUCION + 300)
jugador.destino = pygame.Vector2(jugador.posicion)
simular(14, lambda: setattr(jugador, "vida", jugador.vida_max))
comprobar(en_puesto(), "si te alejas mas de %d px de su puesto vuelven a el" % GU.RADIO_PERSECUCION)

print("--- Cierran el paso a los asesinos")
puerta = GU.puerta_de(puntos)
jugador.asesino = 100
jugador.posicion = puerta + pygame.Vector2(0, 350)
jugador.destino = pygame.Vector2(jugador.posicion)
vida0 = jugador.vida
simular(6)
comprobar(all(g.cerebro.estado == "Bloquear" for g in guardias) and
          all(abs(g.posicion.x - puerta.x) <= GU.SEPARACION_BLOQUEO + 1 for g in guardias) and
          guardias[0].posicion.x < puerta.x < guardias[1].posicion.x,
          "un asesino (100) a 350 px: se ponen hombro con hombro delante de la puerta (x %.0f / %.0f, puerta %.0f)"
          % (guardias[0].posicion.x, guardias[1].posicion.x, puerta.x))
comprobar(jugador.vida == vida0 and all(not g.mantiene_ataque for g in guardias), "sin atacarle")
TI.dar_hereje(jugador)
simular(8)
comprobar(en_puesto(), "si es Hereje no le cierran el paso: vuelven a su puesto")
TI.quitar_hereje(jugador)
jugador.asesino = 0
simular(3)
comprobar(en_puesto(), "a quien no es asesino no le cierran el paso")
jugador.inspector = True
jugador.posicion = pygame.Vector2(-99999, -99999)

print("--- Lejos de la camara")
g0.posicion = g0.puesto + pygame.Vector2(250, 250)
for _ in range(20):
    mundo.simular_resumido(g0, 2.0)
comprobar((g0.posicion - g0.puesto).length() < 1 and g0.vida > 0, "resumido vuelve a su puesto y no muere")

print("--- Muerte, recompensa y reaparicion")
comprobar(GU.recompensa(g0) == (GU.RECOMPENSA_XP, GU.RECOMPENSA_MONEDAS),
          "matarlo da %d XP y %d monedas" % (GU.RECOMPENSA_XP, GU.RECOMPENSA_MONEDAS))
puesto = pygame.Vector2(otro.puesto)
otro.vida = 0
for caido in mundo.retirar_combatientes_muertos(ctx):
    pob.murio(caido)
for _ in range(int(GU.REAPARICION / 0.5) + 2):
    pob.actualizar(0.5)
nuevo = [c for c in ctx.combatientes if getattr(c, "raza", None) == FC.GUARDIAN and c not in guardias]
comprobar(len(nuevo) == 1 and (nuevo[0].posicion - puesto).length() < 1 and nuevo[0].vida == e["vida"],
          "reaparece a los %g s en su mismo puesto" % GU.REAPARICION)

print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
sys.exit(1 if fallos else 0)
