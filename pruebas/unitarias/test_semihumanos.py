"""Pruebas sin ventana de los Semihumanos (Fase 6.1 del plan de NPC).

- Uno de cada tipo en los 4 puntos de aparicion "Semihumanos" del mapa principal.
- Estadisticas iniciales de cada tipo (TIPOS), escudo fisico = magico, raza y tipo.
- Armas: cada tipo solo saca las permitidas (500 creaciones) y 3 habilidades distintas.
- Nivel maximo 20 (la XP no pasa de ahi) y una potenciada al llegar al 20.
- Cocodrilo: en el agua va FACTOR_AGUA_COCODRILO veces mas rapido; los demas se frenan.
- Muerte: reaparece a los 5 min al nivel 1, con las estadisticas iniciales y el mismo tipo.
Uso: python -B pruebas/unitarias/test_semihumanos.py"""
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
from juego.npc import semihumanos as SH
from juego.terreno.navegacion import ColaRutas
from juego.terreno.spawn import Casa
from juego.nucleo.limite_mundo import LIMITE

fallos = []


def comprobar(cond, texto):
    print(("OK   " if cond else "FALLO ") + texto)
    if not cond:
        fallos.append(texto)


datos = mapa.leer("principal")
charcos, veg, rocas = mapa.construir(datos)
rocas.extend(Casa(mundo.CENTRO_MUNDO).paredes)
fauna = F.SistemaFauna(LIMITE, veg, charcos, rocas)
ctx = mundo.Contexto(rocas, veg, charcos, fauna, (0, 0, mundo.TAMANO_MUNDO, mundo.TAMANO_MUNDO))
ctx.rejilla_paso = mundo.cargar_rejilla_paso("principal", charcos, veg, rocas)
ctx.cola_rutas = ColaRutas(ctx.rejilla_paso)
rng = random.Random(3)

print("--- Poblacion")
puntos = datos.get("aparicion", {}).get("Semihumanos", [])
pob = HU.PoblacionHumanos(ctx, puntos, random.Random(8), cantidad=SH.SEMIHUMANOS_CANTIDAD,
                          crear=SH.crear_por_indice, reaparicion=SH.REAPARICION)
semis = [c for c in ctx.combatientes if getattr(c, "raza", None) == "Semihumanos"]
comprobar(len(puntos) == 4 and len(semis) == 4, "4 semihumanos en los 4 puntos del mapa")
comprobar(sorted(c.tipo_raza for c in semis) == sorted(SH.ORDEN_TIPOS), "uno de cada tipo: %s" % ", ".join(c.tipo_raza for c in semis))

print("--- Estadisticas iniciales")
for c in semis:
    t = SH.TIPOS[c.tipo_raza]
    comprobar(c.vida == c.vida_max == t["vida"] and c.fuerza == t["fuerza"] and c.velocidad_base == t["velocidad"]
              and c.cadencia == t["cadencia"] and c.energia_max == t["energia"]
              and c.escudo_max_base == t["escudo"] == c.escudo_magico_max_base,
              "%s: vida %g, fuerza %g, velocidad %g, cadencia +%g, energia %g, escudos %g/%g" % (
                  c.tipo_raza, c.vida, c.fuerza, c.velocidad_base, c.cadencia, c.energia_max, c.escudo_max_base,
                  c.escudo_magico_max_base))

print("--- Armas y habilidades")
for tipo, t in SH.TIPOS.items():
    armas = set()
    habs_ok = True
    for _ in range(500):
        p = SH.crear_semihumano(tipo, (0, 0), rng)
        armas.add(p.herramienta.nombre)
        habs_ok &= len({h.nombre for h in p.habilidades}) == 3
    comprobar(armas == set(t["armas"]) and habs_ok, "%s: armas %s y 3 habilidades distintas" % (tipo, sorted(armas)))

print("--- Nivel maximo 20 y potenciada")
p = SH.crear_semihumano("lobo", (0, 0), rng)
cb = CB.CerebroBot(None, random.Random(1))
p.ganar_xp(100000)
comprobar(p.nivel == SH.NIVEL_MAXIMO_SEMIHUMANO and p.xp_siguiente is None, "con muchisima XP llega al 20 y no pasa (%d)" % p.nivel)
comprobar(p.ganar_xp(50) == 0 and p.nivel == 20, "en el 20 ya no gana XP")
con_potenciada = [h for h in p.habilidades if getattr(h, "tiene_potenciada", False)]
cb._gastar_puntos(p)
potenciadas = [h for h in p.habilidades if getattr(h, "potenciada_activa", False) or getattr(h, "es_potenciada", False)
               or getattr(h, "potenciada_desbloqueada", False)]
comprobar(not con_potenciada or len(potenciadas) == 1, "una sola potenciada al llegar al 20 (%s)" % [h.nombre for h in potenciadas])

print("--- Cocodrilo en el agua")
coco = SH.crear_semihumano("cocodrilo", (0, 0), rng)
lobo = SH.crear_semihumano("lobo", (0, 0), rng)
for c in (coco, lobo):
    c.en_agua, c.en_agua_profunda = False, False
    c.actualizar_velocidad()
v_tierra = coco.velocidad
coco.en_agua = lobo.en_agua = True
coco.actualizar_velocidad()
lobo_tierra = SH.TIPOS["lobo"]["velocidad"]
lobo.actualizar_velocidad()
comprobar(abs(coco.velocidad - v_tierra * SH.FACTOR_AGUA_COCODRILO) < 0.02,
          "el cocodrilo va x%g en el agua (%.2f -> %.2f)" % (SH.FACTOR_AGUA_COCODRILO, v_tierra, coco.velocidad))
comprobar(lobo.velocidad < lobo_tierra, "los demas se frenan en el agua (lobo %.2f -> %.2f)" % (lobo_tierra, lobo.velocidad))

print("--- Muerte y reaparicion")
oso = next(c for c in semis if c.tipo_raza == "oso")
for _ in range(3):
    oso.subir_nivel()
oso.vida = 0
for caido in mundo.retirar_combatientes_muertos(ctx):
    pob.murio(caido)
for _ in range(int(SH.REAPARICION / 0.5) + 2):
    pob.actualizar(0.5)
nuevo = next(c for c in ctx.combatientes if getattr(c, "tipo_raza", None) == "oso")
t = SH.TIPOS["oso"]
comprobar(nuevo is not oso and nuevo.nivel == 1 and nuevo.vida == t["vida"] and nuevo.velocidad_base == t["velocidad"],
          "el oso reaparece a los %g s al nivel 1 con sus estadisticas iniciales" % SH.REAPARICION)
comprobar(any((nuevo.posicion - pygame.Vector2(pp)).length() < 1 for pp in puntos), "en uno de los puntos de los semihumanos")

print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
sys.exit(1 if fallos else 0)
