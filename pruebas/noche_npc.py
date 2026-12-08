"""Dia contra noche, sin ventana (07/12/2026): ¿es la noche mas peligrosa?

Un humano real (crear_humano y su CerebroBot, como en duelos_npc.py) de un nivel dado vive
MINUTOS minutos de juego en el mundo completo con la fauna y los monstruos de ese nivel, una vez
de dia y otra de noche (fauna.noche fija: de noche hay un 150 % de monstruos y salen los slimes
umbrios y los espiritus malignos; de dia, un 75 %). Si muere, otro igual aparece en otro sitio.
Se cuentan las muertes y quien las causo. La camara sigue al NPC (la fauna lejana no se mueve).
La oscuridad es solo visual: para el jugador la noche es todavia mas dificil que esto.

Uso (desde la carpeta del proyecto):
    python -B pruebas/noche_npc.py                         niveles 1, 5, 10, 20, 30; 3 partidas de 10 min
    python -B pruebas/noche_npc.py --niveles 1,5 --n 2 --minutos 5
"""
import os
import random
import sys
import time

os.environ["SDL_VIDEODRIVER"] = "dummy"
CARPETA = os.path.dirname(os.path.abspath(__file__))
PROYECTO = os.path.dirname(CARPETA)
sys.path.insert(0, PROYECTO)
os.chdir(PROYECTO)

import pygame
pygame.init()
pygame.display.set_mode((10, 10))
from juego.nucleo import mundo
from juego.terreno import mapa
from juego.criaturas import fauna as F
from juego.npc import cerebro as CB
from juego.npc import humanos as HU
from juego.terreno.navegacion import ColaRutas, Navegador
from juego.personajes.personaje import Personaje
from juego.terreno.spawn import Casa
from juego.nucleo.limite_mundo import LIMITE

NIVELES = (1, 5, 10, 20, 30)
DT = 1 / 60
VISTA = (2600, 1800)            # px que se simulan alrededor del NPC (la camara)


def nuevo_humano(ctx, nivel, rng):
    rej = ctx.rejilla_paso
    while True:
        p = LIMITE.punto_al_azar(1500, rng)
        if rej.libre(*rej.celda_de(p)) and not any(c.contiene(p) for c in ctx.charcos):
            break
    h = HU.crear_humano(0, p, rng)
    cb = CB.CerebroBot(Navegador(ctx.cola_rutas), random.Random(rng.random()))
    for _ in range(nivel - 1):
        h.subir_nivel()
    cb._gastar_puntos(h)
    ctx.combatientes = []
    ctx.agregar_combatiente(h, cb)
    return h


def partida(nivel, noche, minutos, semilla, mapa_base):
    charcos, veg, rocas = mapa_base
    random.seed(semilla)
    rng = random.Random(semilla)
    fauna = F.SistemaFauna(LIMITE, veg, charcos, rocas, nivel)
    fauna.noche = noche
    ctx = mundo.Contexto(rocas, veg, charcos, fauna, (0, 0, mundo.TAMANO_MUNDO, mundo.TAMANO_MUNDO))
    ctx.rejilla_paso = mundo.cargar_rejilla_paso("principal", charcos, veg, rocas)
    ctx.cola_rutas = ColaRutas(ctx.rejilla_paso)
    jugador = Personaje("Lejos", -99999, -99999, 1, 1, 30, 2, 100, 0, (0, 0, 255), [], None)
    jugador.inspector = True
    h = nuevo_humano(ctx, nivel, rng)
    muertes = 0
    vista = pygame.Rect((0, 0), VISTA)
    asesinos = {}
    for _ in range(int(minutos * 60 / DT)):
        vista.center = (round(h.posicion.x), round(h.posicion.y))
        fauna.actualizar(DT, jugador, vista, (), ctx.combatientes)
        mundo.actualizar_otros_combatientes(ctx, DT, jugador, vista)
        if h.vida <= 0:
            muertes += 1
            quien = type(getattr(h, "ultimo_agresor", None)).__name__
            asesinos[quien] = asesinos.get(quien, 0) + 1
            h = nuevo_humano(ctx, nivel, rng)
    return muertes, asesinos


def main():
    args = sys.argv[1:]
    n = int(args[args.index("--n") + 1]) if "--n" in args else 3
    minutos = float(args[args.index("--minutos") + 1]) if "--minutos" in args else 10.0
    niveles = [int(x) for x in args[args.index("--niveles") + 1].split(",")] if "--niveles" in args else NIVELES
    random.seed(11)
    charcos, veg, rocas = mapa.construir(mapa.leer("principal"))
    rocas.extend(Casa(mundo.CENTRO_MUNDO).paredes)
    t0 = time.perf_counter()
    print("Humano NPC, %d partidas de %g min por nivel y fase" % (n, minutos))
    for nivel in niveles:
        for noche in (False, True):
            total, asesinos = 0, {}
            for i in range(n):
                m, a = partida(nivel, noche, minutos, nivel * 1000 + i, (charcos, veg, rocas))
                total += m
                for k, v in a.items():
                    asesinos[k] = asesinos.get(k, 0) + v
            top = ", ".join("%s %d" % kv for kv in sorted(asesinos.items(), key=lambda kv: -kv[1])[:5])
            print("nv%-2d %-5s  muertes %3d en %g min (%.2f por cada 10 min)  %s" % (
                nivel, "noche" if noche else "dia", total, n * minutos, total * 10 / (n * minutos), top), flush=True)
    print("%.0f s" % (time.perf_counter() - t0))


if __name__ == "__main__":
    main()
