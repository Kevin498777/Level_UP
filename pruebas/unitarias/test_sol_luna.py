# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Anillo Sol y Luna: Gacha, efectos de dia y de noche, cambio de hora y rotura
import random
import pygame
pygame.init(); pygame.display.set_mode((1, 1))
from juego.nucleo import ciclo_dia as CD; from juego.equipo import gacha as G; from juego.equipo import habilidades as H; from juego.equipo import herramientas as T; from juego.equipo import talismanes as TL; from juego.npc import vendedores as V
from juego.personajes.personaje import Personaje

DT = 1 / 60
fallos = []
def comprobar(c, m):
    print(("OK   " if c else "FALLO"), m)
    if not c: fallos.append(m)
def nuevo(nivel=50, anillo=True):
    j = Personaje("T", 0, 0, 1, 2, 100, 5, 300, 20, (0, 0, 255), [H.crear_habilidad("Destello"), H.crear_habilidad("Invocar Lobos")],
                  T.crear_herramienta("Espada Larga"), 20)
    for _ in range(nivel - 1): j.subir_nivel()
    if anillo:
        j.talismanes.agregar_anillo(TL.SOL_LUNA); j.talismanes.equipar(TL.SOL_LUNA); j.recalcular_talismanes()
    return j
def pasar(j, s, enemigos=()):
    for _ in range(round(s / DT)):
        j.actualizar_bonos_dominio(); j.actualizar_sol_luna(DT, enemigos)
        for h in j.coleccion_habilidades: h.actualizar(DT, j)
class Enemigo:
    radio = 15; ralentizacion = tiempo_ralentizacion = 0.0
    def __init__(self, x): self.posicion = pygame.Vector2(x, 0)

# --- Gacha y tienda
j = nuevo(49, False); comprobar(G.TRASCENDENTAL not in G.probabilidades(j), "no sale antes del nivel 50")
j = nuevo(50, False); p = G.probabilidades(j)
comprobar(p[G.TRASCENDENTAL] == 0.0005 and abs(sum(p.values()) - 1) < 1e-9, "nivel 50: 0.05 % y las probabilidades suman 1")
comprobar(TL.SOL_LUNA not in G.anillos_disponibles(j) and not V.puede_subir(j, TL.SOL_LUNA), "no sale con los demas anillos ni en la tienda")
viejo, G._sortear = G._sortear, lambda rng, tabla: G.TRASCENDENTAL
j.monedas = 100; res = G.tirar(j); G._sortear = viejo
comprobar(j.talismanes.anillos.get(TL.SOL_LUNA) == 1 and res["rareza"] == TL.TRASCENDENTAL and G.TRASCENDENTAL not in G.probabilidades(j),
          "se consigue una vez: %s" % res["texto"])

# --- Dia
j = nuevo(49); comprobar(not j.con_sol and not j.con_luna, "por debajo del nivel 50 no hace nada")
j = nuevo(); pasar(j, 0.1)
comprobar(j.con_sol and j.energia_max == 9999, "de dia 9999 de energia")
comprobar(j.recibir_dano(5000) == 0 and j.vida == j.vida_max, "inmortal")
j.vida = 1; j.energia = 5; pasar(j, 1.1); comprobar(j.vida == j.vida_max and j.energia == 9999, "la energia se llena cada segundo")
d = j.habilidades[0]; d.estado, d.tiempo_restante_cooldown = "COOLDOWN", 50; j.bloquear_habilidad("2", 199); pasar(j, 0.1)
comprobar(d.estado == "LISTA" and not j.bloqueos, "sin recargas ni castigos")

# --- Noche
dano_dia, magia_dia = j.herramienta.calcular_dano(j), j.potenciar_magico(10)
lobos = j.habilidades[1]; lobos._invocar(j, 1); lobo = lobos.lobos[0]; vida, dano = lobo.vida_max, lobo.dano; pasar(j, 0.1)
comprobar(lobo.dano == dano, "de dia las invocaciones son normales")
j.es_noche = True; cerca, lejos = Enemigo(300), Enemigo(600); pasar(j, 0.1, [cerca, lejos])
comprobar(j.energia_max == 300 and j.energia <= 300, "de noche la energia vuelve a la normal (%s)" % j.energia_max)
comprobar(j.herramienta.calcular_dano(j) == round(dano_dia * 11, 2) and j.potenciar_magico(10) == magia_dia * 11, "+1000 % de daño")
comprobar((lobo.vida_max, lobo.dano) == (vida * 11, dano * 11), "+1000 % de vida y daño de las invocaciones")
comprobar(cerca.ralentizacion == 0.9 and not lejos.ralentizacion, "frena un 90 % a 400 px")
j.destino = pygame.Vector2(900, 0); j.actualizar_velocidad(); j.mover((-5000, -5000, 5000, 5000))
comprobar(j.posicion.x == 900, "llega al instante a donde pulsa")
comprobar(j.recibir_dano(50) > 0, "de noche no es inmortal")
j.es_noche = False; pasar(j, 0.1); comprobar(lobo.dano == dano, "al amanecer las invocaciones vuelven a la normalidad")
j.talismanes.romper_anillo(TL.SOL_LUNA); j.recalcular_talismanes(); pasar(j, 0.1)
comprobar(TL.SOL_LUNA not in j.talismanes.anillos and j.talismanes.anillos_rotos == 1 and j.energia_max == 300 and not j.con_sol, "al romperse deja un anillo roto")

# --- Cambio de hora
c = CD.CicloDiaNoche(100); c.prestar(60)
comprobar(c.es_noche and c.restante() == 60, "de dia hace de noche 60 s")
for _ in range(61): c.actualizar(1)
comprobar(not c.es_noche and c.tiempo == 161 and c.restante() == 439, "y vuelve a la hora que tocaba (%s)" % c.tiempo)
c = CD.CicloDiaNoche(700); c.prestar(60); comprobar(not c.es_noche, "de noche hace de dia")
c.amanecer(); c.actualizar(70); comprobar(c.tiempo == 70, "dormir cancela el cambio")

print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
_sys.exit(1 if fallos else 0)
