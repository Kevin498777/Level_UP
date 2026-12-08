"""Duelos de NPC contra cada presa, sin ventana (Fase 4 del plan de NPC).

Un humano real (crear_humano: arma y 3 habilidades al azar, con su cerebro) de un nivel dado
caza a UN animal de una especie en una pradera vacia (sin mas fauna). Se repite N veces por
especie y nivel y se cuenta si gana, pierde o se acaba el tiempo (90 s), separando a los que
pueden atacar a distancia (Arco, habilidad a distancia o invocacion) de los que no.
Con estos resultados se fijan cerebro.NIVEL_PRESA y NIVEL_PRESA_A_DISTANCIA (01/12/2026).
El bot caza aunque la presa este por encima de su nivel: se mide si gana, no si se atreve.

Uso (desde la carpeta del proyecto):
    python -B pruebas/duelos_npc.py                  16 duelos por especie y nivel (~8 min)
    python -B pruebas/duelos_npc.py --n 40           mas duelos
    python -B pruebas/duelos_npc.py --npc oso        un semihumano (lobo, conejo, oso, cocodrilo) "elfo" o "enano" en vez de un humano
    python -B pruebas/duelos_npc.py --especies Jabali,LoboSolitario --niveles 1,5,10
Los nocturnos (slime umbrio, espiritu maligno) pelean de noche. "escapa": el espiritu maligno se
fue lejos con toda la vida (bajo el 10 %) y se acabo el tiempo sin matarlo.
"""
import collections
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
from juego.criaturas import monstruos as M
from juego.npc import cerebro as CB
from juego.npc import humanos as HU
from juego.npc import semihumanos as SH
from juego.npc import elfos as EL
from juego.npc import enanos as EN
from juego.terreno.navegacion import ColaRutas, Navegador
from juego.personajes.personaje import Personaje
from juego.terreno.spawn import Casa
from juego.nucleo.limite_mundo import LIMITE

ESPECIES = {"Jabali": ("jabalies", F.Jabali), "LoboSolitario": ("lobos_solitarios", F.LoboSolitario),
            "Zorro": ("zorros", F.Zorro), "Venado": ("venados", F.Venado)}


def con_cabana(clase):
    return lambda x, y: clase(x, y, M.CabanaGoblin((x, y)))


# Monstruos (Fase C): estan en fauna.monstruos.vivos
MONSTRUOS = {c.__name__: con_cabana(c) if issubclass(c, M.MonstruoArmado) else c
             for c in M.ESPECIES + M.NOCTURNOS + (M.Goblin, M.GoblinArquero, M.GoblinMago, M.GoblinGeneral, M.Ogro)}
NIVELES = (1, 3, 5, 8, 12, 16)
DT = 1 / 60
TIEMPO_MAX = 90.0
DISTANCIA_INICIAL = 250


def preparar():
    random.seed(11)
    datos = mapa.leer("principal")
    charcos, veg, rocas = mapa.construir(datos)
    rocas.extend(Casa(mundo.CENTRO_MUNDO).paredes)
    fauna = F.SistemaFauna(LIMITE, veg, charcos, rocas)
    for lista in ("venados", "jabalies", "zorros", "lobos_solitarios", "osos", "cocodrilos"):
        setattr(fauna, lista, [])              # solo el duelo
    fauna.manadas = []
    fauna.madrigueras = []
    ctx = mundo.Contexto(rocas, veg, charcos, fauna, (0, 0, mundo.TAMANO_MUNDO, mundo.TAMANO_MUNDO))
    ctx.rejilla_paso = mundo.cargar_rejilla_paso("principal", charcos, veg, rocas)
    ctx.cola_rutas = ColaRutas(ctx.rejilla_paso)
    return ctx, charcos


def lugar_libre(ctx, charcos, rng):
    rej = ctx.rejilla_paso
    while True:
        p = LIMITE.punto_al_azar(1500, rng)
        zona = pygame.Rect(0, 0, 700, 700)
        zona.center = (round(p.x), round(p.y))
        if rej.libre(*rej.celda_de(p)) and not ctx.obstaculos.rocas_en(zona) \
                and not any(c.rect.colliderect(zona) for c in charcos):
            return pygame.Vector2(p)


def duelo(ctx, charcos, jugador, especie, nivel, rng, tipo=None):
    base = lugar_libre(ctx, charcos, rng)
    if tipo == "elfo":
        h = EL.crear_elfo(0, base, rng)
    elif tipo == "enano":
        h = EN.crear_enano(0, base, rng)
    else:
        h = SH.crear_semihumano(tipo, base, rng) if tipo else HU.crear_humano(0, base, rng)
    clase = EL.CerebroElfo if tipo == "elfo" else CB.CerebroBot
    cb = clase(Navegador(ctx.cola_rutas), random.Random(rng.random()))
    for _ in range(nivel - 1):
        h.subir_nivel()
    cb._gastar_puntos(h)
    ctx.combatientes = []
    ctx.agregar_combatiente(h, cb)
    if especie in MONSTRUOS:
        dueno, lista, clase = ctx.fauna.monstruos, "vivos", MONSTRUOS[especie]
    else:
        dueno, (lista, clase) = ctx.fauna, ESPECIES[especie]
    animal = clase(base.x + DISTANCIA_INICIAL, base.y)
    ctx.fauna.noche = getattr(animal, "NOCTURNO", False)     # de dia los nocturnos desaparecen
    getattr(dueno, lista).append(animal)
    previa, escapes = pygame.Vector2(animal.posicion), 0
    cb.nivel_presa = lambda a, c=None: 0       # siempre se atreve
    vista = pygame.Rect(0, 0, 3000, 3000)
    resultado = "tiempo"
    for _ in range(int(TIEMPO_MAX / DT)):
        vista.center = (round(h.posicion.x), round(h.posicion.y))
        ctx.fauna.actualizar(DT, jugador, vista, (), ctx.combatientes)
        mundo.actualizar_otros_combatientes(ctx, DT, jugador, vista)
        if h.vida <= 0:
            resultado = "pierde"
            break
        if not animal.vivo:
            resultado = "gana"
            break
        if (animal.posicion - previa).length() > 500:          # escapo (espiritu maligno)
            escapes += 1
        previa = pygame.Vector2(animal.posicion)
    if resultado == "tiempo" and escapes:
        resultado = "escapa"
    setattr(dueno, lista, [])
    return resultado, CB.puede_atacar_a_distancia(h)


def main():
    args = sys.argv[1:]
    n = int(args[args.index("--n") + 1]) if "--n" in args else 16
    tipo = args[args.index("--npc") + 1] if "--npc" in args else None
    especies = args[args.index("--especies") + 1].split(",") if "--especies" in args else list(ESPECIES) + list(MONSTRUOS)
    niveles = [int(x) for x in args[args.index("--niveles") + 1].split(",")] if "--niveles" in args else NIVELES
    ctx, charcos = preparar()
    jugador = Personaje("Lejos", -99999, -99999, 1, 1, 30, 2, 100, 0, (0, 0, 255), [], None)
    jugador.inspector = True
    t0 = time.perf_counter()
    print("NPC:", tipo or "humano")
    for especie in especies:
        for nivel in niveles:
            rng = random.Random(sum(map(ord, especie)) * 100 + nivel)     # repetible
            cerca, lejos = collections.Counter(), collections.Counter()
            for _ in range(n):
                res, a_distancia = duelo(ctx, charcos, jugador, especie, nivel, rng, tipo)
                (lejos if a_distancia else cerca)[res] += 1
            print("%-13s nv%-2d  cuerpo a cuerpo %-34s a distancia %s" % (especie, nivel, dict(cerca), dict(lejos)),
                  flush=True)
    print("%.0f s" % (time.perf_counter() - t0))


if __name__ == "__main__":
    main()
