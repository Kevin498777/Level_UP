"""Pruebas sin ventana de los Elfos (Fase 6.2 del plan de NPC).

- 4 elfos con Arco, estadisticas del plan, nivel maximo 30 y una potenciada en el 20.
- Nacen el ~80 % en un arbusto de bosque (2000 nacimientos, +-4 %) y alli quedan ocultos.
- Explorando van a esconderse a un arbusto cercano y esperan dentro (no se mueven).
- Emboscada: escondido, dispara a un lobo solitario a tiro sin salir del arbusto.
- Escondido no se va a por presas lejanas; huyendo corre al arbusto mas cercano.
- Solo cazan animales hostiles (venados no).
Uso: python -B pruebas/unitarias/test_elfos.py"""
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
from juego.npc import elfos as EL
from juego.terreno.navegacion import ColaRutas, Navegador
from juego.personajes.personaje import Personaje
from juego.terreno.spawn import Casa
from juego.nucleo.limite_mundo import LIMITE

fallos = []
DT = 1 / 60


def comprobar(cond, texto):
    print(("OK   " if cond else "FALLO ") + texto)
    if not cond:
        fallos.append(texto)


random.seed(5)
datos = mapa.leer("principal")
charcos, veg, rocas = mapa.construir(datos)
rocas.extend(Casa(mundo.CENTRO_MUNDO).paredes)
fauna = F.SistemaFauna(LIMITE, veg, charcos, rocas)
for lista in ("venados", "jabalies", "zorros", "lobos_solitarios", "osos", "cocodrilos"):
    setattr(fauna, lista, [])
fauna.manadas = []
ctx = mundo.Contexto(rocas, veg, charcos, fauna, (0, 0, mundo.TAMANO_MUNDO, mundo.TAMANO_MUNDO))
ctx.rejilla_paso = mundo.cargar_rejilla_paso("principal", charcos, veg, rocas)
ctx.cola_rutas = ColaRutas(ctx.rejilla_paso)
jugador = Personaje("Lejos", -99999, -99999, 1, 1, 30, 2, 100, 0, (0, 0, 255), [], None)
jugador.inspector = True
puntos = datos.get("aparicion", {}).get("Elfos", [])
elegir = EL.elegir_punto(veg, puntos)


def paso(segundos, zona=None):
    zona = zona or pygame.Rect(-100000, -100000, 300000, 300000)
    for _ in range(int(segundos / DT)):
        fauna.actualizar(DT, jugador, pygame.Rect(0, 0, mundo.TAMANO_MUNDO, mundo.TAMANO_MUNDO), (), ctx.combatientes)
        mundo.actualizar_otros_combatientes(ctx, DT, jugador, zona)


print("--- Poblacion y estadisticas")
pob = HU.PoblacionHumanos(ctx, puntos, random.Random(2), cantidad=EL.ELFOS_CANTIDAD, crear=EL.crear_elfo,
                          reaparicion=EL.REAPARICION, clase_cerebro=EL.CerebroElfo, elegir_punto=elegir)
elfos = [c for c in ctx.combatientes if getattr(c, "raza", None) == "Elfos"]
e = EL.ESTADISTICAS
comprobar(len(elfos) == 4 and all(isinstance(c.cerebro, EL.CerebroElfo) for c in elfos), "4 elfos con su cerebro de elfo")
comprobar(all(c.herramienta.nombre == "Arco" and c.vida_max == e["vida"] and c.fuerza == e["fuerza"]
              and c.energia_max == e["energia"] and c.escudo_max_base == 0 and c.nivel_maximo == 30 for c in elfos),
          "solo Arco; vida %d, fuerza %d, energia %d, escudos 0; nivel maximo 30" % (e["vida"], e["fuerza"], e["energia"]))
p = elfos[0]
p.ganar_xp(10 ** 6)
comprobar(p.nivel == 30, "con muchisima XP llega al 30 y no pasa (%d)" % p.nivel)

print("--- Nacen en los bosques")
r = random.Random(9)
arbustos = set(id(a) for a in elegir.arbustos)
en_bosque = 0
for _ in range(2000):
    q = elegir(0, r)
    en_bosque += any((a.centro - q).length() < 1 for a in elegir.arbustos)
comprobar(len(arbustos) > 50 and abs(en_bosque / 2000 - EL.PROB_BOSQUE) <= 0.04,
          "el %.1f %% nace en un arbusto de bosque (%d arbustos posibles)" % (100 * en_bosque / 2000, len(arbustos)))
ctx.combatientes = []
a0 = elegir.arbustos[0]
elfo = EL.crear_elfo(0, a0.centro, random.Random(1))
cb = EL.CerebroElfo(Navegador(ctx.cola_rutas), random.Random(3))
ctx.agregar_combatiente(elfo, cb)
paso(0.1)
comprobar(elfo.oculto and not elfo.detectable, "al nacer en un arbusto esta oculto (no se le ve)")

print("--- Se esconde explorando")
ctx.combatientes = []
lejos = next(a for a in elegir.arbustos if True)
inicio = pygame.Vector2(lejos.centro) + pygame.Vector2(lejos.radio + 250, 0)
if not ctx.rejilla_paso.libre(*ctx.rejilla_paso.celda_de(inicio)):
    inicio = pygame.Vector2(lejos.centro) - pygame.Vector2(lejos.radio + 250, 0)
elfo = EL.crear_elfo(0, inicio, random.Random(1))
cb = EL.CerebroElfo(Navegador(ctx.cola_rutas), random.Random(3))
cb.rng.random = lambda: 0.0                     # siempre elige esconderse
ctx.agregar_combatiente(elfo, cb)
oculto_en = None
for k in range(int(30 / DT)):
    paso(DT)
    if elfo.oculto:
        oculto_en = k * DT
        break
comprobar(oculto_en is not None, "explorando va a un arbusto cercano y se esconde (a los %.1f s)" % (oculto_en or -1))
cb.t_escondido = 30.0
paso(4)                                         # llega al centro del arbusto
pos = pygame.Vector2(elfo.posicion)
paso(5)
comprobar(elfo.oculto and (elfo.posicion - pos).length() < 30, "y espera dentro sin moverse")

print("--- Emboscada")
lobo = F.LoboSolitario(elfo.posicion.x + 230, elfo.posicion.y)
lobo.alertada = False
fauna.lobos_solitarios = [lobo]
for _ in range(12):
    elfo.subir_nivel()
cb._gastar_puntos(elfo)
cb.t_escondido = 30.0
v0 = lobo.vida
pos = pygame.Vector2(elfo.posicion)
dano_en = None
for k in range(int(12 / DT)):
    lobo.posicion = pygame.Vector2(pos.x + 230, pos.y)      # quieto a tiro (no lo deja acercarse)
    paso(DT)
    if lobo.vida < v0 and dano_en is None:
        dano_en = k * DT
comprobar(dano_en is not None, "escondido, dispara al lobo a 230 px (%.1f s)" % (dano_en or -1))
comprobar((elfo.posicion - pos).length() < 30 and elfo.oculto, "sin salir del arbusto")
fauna.lobos_solitarios = []
venado = F.Venado(pos.x + 200, pos.y)
comprobar(not cb._cazable(elfo, venado, True), "no caza venados (solo animales hostiles)")
lobo_lejos = F.LoboSolitario(pos.x + 600, pos.y)
fauna.lobos_solitarios = [lobo_lejos]
cb.estado = CB.EXPLORAR
comprobar(cb._elegir_presa(elfo, ctx) is None, "escondido no sale a por un lobo a 600 px (espera a que se acerque)")
fauna.lobos_solitarios = []

print("--- Huye a un arbusto")
ctx.combatientes = []
fuera = pygame.Vector2(a0.centro) + pygame.Vector2(a0.radio + 150, 0)
if not ctx.rejilla_paso.libre(*ctx.rejilla_paso.celda_de(fuera)):
    fuera = pygame.Vector2(a0.centro) - pygame.Vector2(a0.radio + 150, 0)
elfo = EL.crear_elfo(0, fuera, random.Random(1))
cb = EL.CerebroElfo(Navegador(ctx.cola_rutas), random.Random(3))
ctx.agregar_combatiente(elfo, cb)
elfo.vida = elfo.vida_max * 0.2
lobo = F.LoboSolitario(fuera.x + 250 * (1 if fuera.x > a0.centro.x else -1), fuera.y)
fauna.lobos_solitarios = [lobo]
llego = False
for _ in range(int(15 / DT)):
    elfo.vida = max(elfo.vida, 5)
    paso(DT)
    if elfo.oculto:
        llego = True
        break
comprobar(cb.estado == CB.HUIR or llego, "con poca vida huye")
comprobar(llego, "y se mete en el arbusto mas cercano")

print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
sys.exit(1 if fallos else 0)
