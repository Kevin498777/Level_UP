# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Calidad de las armas (Fase A): niveles, costes, creacion, NPC, Gacha por rareza y anillo del ladron
import random
import pygame
pygame.init(); pygame.display.set_mode((1, 1))
import gacha as G, herramientas as T, humanos, talismanes as TL
from personaje import Personaje

fallos = []
def comprobar(c, m):
    print(("OK   " if c else "FALLO"), m)
    if not c: fallos.append(m)
def nuevo(arma="Espada Larga"):
    return Personaje("T", 0, 0, 1, 1, 30, 2, 100, 0, (0, 0, 255), [], T.crear_herramienta(arma), 0)
def al_maximo(arma):
    while arma.nivel < arma.nivel_max: arma.subir_nivel()
    return arma

# Valores de nivel 1 y de nivel maximo: los mismos que cuando el maximo era 5
ESPERADO = {  # daño, freno, durabilidad, cadencia
    "Espada Ligera": ((2.2, 0.17, 220, 1.475), (3.0, 0.05, 300, 1.775)),
    "Espada Larga": ((3.4, 0.34, 190, 1.06), (5.0, 0.10, 230, 1.30)),
    "Mandoble": ((6.6, 0.70, 148, 0.64), (9.0, 0.30, 180, 0.80)),
    "Dagas Simples": ((1.5, 0.20, 150, 2.125), (2.5, -0.10, 400, 2.625)),
    "Escudo": ((0.0, 0.34, 100, 0.0), (0.0, 0.10, 300, 0.0)),
    "Arco": ((5.0, 0.15, 100, 0.0), (10.0, 0.03, 150, 0.0)),
}
def valores(a): return (a.multiplicador_dano, a.debuff_velocidad, a.durabilidad_max, a.cadencia)
for nombre, (ini, fin) in ESPERADO.items():
    a = T.crear_herramienta(nombre)
    coste = 2 if nombre == "Dagas Simples" else 1
    comprobar(valores(a) == ini and valores(al_maximo(a)) == fin and a.nivel == 10 and a.costo_mejora == coste,
              "%s: mismos valores en nivel 1 y 10, %d punto(s) por nivel" % (nombre, coste))
arco = T.crear_herramienta("Arco")
comprobar((arco.capacidad_carcaj, arco.costo_flechas) == (10, 10), "Arco nv1: 10 flechas, lote a 10")
al_maximo(arco)
comprobar((arco.capacidad_carcaj, arco.costo_flechas) == (30, 30), "Arco nv10: 30 flechas, lote a 30")

# Puntos que se gastan
for nombre, total in (("Espada Larga", 9), ("Dagas Simples", 18)):
    j = nuevo(nombre); j.puntos_mejora = total
    n = 0
    while j.mejorar_herramienta(): n += 1
    comprobar(n == 9 and j.puntos_mejora == 0 and j.herramienta.nivel == 10, "%s: del 1 al 10 cuesta %d puntos" % (nombre, total))
j = nuevo("Dagas Simples"); j.puntos_mejora = 1
comprobar(not j.mejorar_herramienta() and j.herramienta.nivel == 1 and j.puntos_mejora == 1, "con 1 punto no se mejora un arma especial")

# Creacion y humanos: solo comunes
comunes = {"Espada Ligera", "Espada Larga", "Mandoble", "Escudo", "Arco"}
comprobar(set(T.HERRAMIENTAS_INICIALES) == comunes, "al crear el personaje solo se eligen armas comunes")
rng = random.Random(1)
comprobar({humanos.crear_humano(i, (0, 0), rng).herramienta.nombre for i in range(200)} == comunes, "los humanos tambien empiezan con comunes")

# Gacha por rareza
j = nuevo()
p = G.probabilidades_rareza_arma(j)
comprobar(abs(p[TL.COMUN] - 60 / 90) < 1e-9 and abs(p[TL.ESPECIAL] - 30 / 90) < 1e-9 and len(p) == 2, "hoy: comun 66.7 %, especial 33.3 %")
class Epica(T.Mandoble): rareza = TL.EPICO
class Legendaria(T.Mandoble): rareza = TL.LEGENDARIO
T.HERRAMIENTAS_DISPONIBLES.update(_epica=Epica, _legendaria=Legendaria)
comprobar({r: round(v, 4) for r, v in G.probabilidades_rareza_arma(j).items()}
          == {TL.COMUN: 0.6, TL.ESPECIAL: 0.3, TL.EPICO: 0.09, TL.LEGENDARIO: 0.01}, "con las 4 rarezas: 60/30/9/1")
faltan = j.herramientas_faltantes
j.herramientas_faltantes = lambda: [n for n in faltan() if n == "_legendaria"]
p = G.probabilidades_rareza_arma(j)
comprobar(p == {TL.LEGENDARIO: 0.01, G.NADA: 0.99}, "si solo faltan legendarias siguen al 1 % y el resto es anillo roto")
G.probabilidades = lambda jugador: {G.HERRAMIENTA: 1.0}
j.monedas = 15
r = G.tirar(j, random.Random(3))
comprobar(r["id"] == G.ROTO and j.talismanes.anillos_rotos == 1, "ese resto da un anillo roto")
del T.HERRAMIENTAS_DISPONIBLES["_epica"], T.HERRAMIENTAS_DISPONIBLES["_legendaria"]
j = nuevo(); rng = random.Random(5); salidas = []
while j.herramientas_faltantes():
    j.monedas = 15; salidas.append(G.tirar(j, rng))
comprobar(not j.herramientas_faltantes() and all(s["rareza"] == T.HERRAMIENTAS_DISPONIBLES[s["id"]].rareza for s in salidas),
          "el premio lleva su rareza y salen todas las que faltan")

# Anillo del ladron
d = TL.ANILLOS["ladron"]
comprobar(d["rareza"] == TL.ESPECIAL and d["nivel_max"] == 7 and d["efecto"](1)["monedas_pct"] == 0.10
          and d["efecto"](7)["monedas_pct"] == 0.40, "ladron: especial, +10 % -> +40 %")
j = nuevo(); j.monedas = 0
comprobar(j.ganar_monedas(7) == 7 and j.monedas == 7, "sin anillo no cambia nada")
j.bono_monedas = 0.10; j.monedas = 0
for _ in range(10): j.ganar_monedas(1)
comprobar(j.monedas == 11, "+10 %%: 10 presas de 1 moneda dan 11 (%d)" % j.monedas)
j.talismanes.agregar_anillo("ladron"); j.talismanes.equipar("ladron"); j.recalcular_talismanes()
comprobar(j.bono_monedas == 0.10, "equipado da su efecto")

print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
_sys.exit(1 if fallos else 0)
