# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Cortar y Desmantelar con la rejilla de obstaculos (sin lag): cortan exactamente lo mismo que mirando
# todo el mapa, y la rejilla no se rehace con cada destruccion
import random
import sys
import pygame
pygame.init(); pygame.display.set_mode((1, 1))
from juego.equipo import habilidades as H
from juego.terreno import mapa
from juego.nucleo.espacial import RejillaObstaculos
from juego.nucleo.limite_mundo import LIMITE
from juego.personajes.personaje import Personaje

fallos = []


def comprobar(c, m):
    print(("OK   " if c else "FALLO"), m)
    if not c:
        fallos.append(m)


def partida(con_rejilla, potenciada):
    """Lanza muchas cuchillas por los bosques. Devuelve lo que pasa en cada fotograma y la rejilla."""
    random.seed(4)
    charcos, veg, rocas = mapa.construir(mapa.leer("principal"))
    numero = {id(o): "%s%d" % (n, k) for n, lista in (("r", rocas), ("b", veg.arbustos), ("a", veg.arboles))
              for k, o in enumerate(lista)}
    rejilla = RejillaObstaculos(rocas, veg)
    hab = H.crear_habilidad("Cortar")
    while hab.nivel < 20: hab.subir_nivel()
    if potenciada:
        hab.desbloquear_potenciada()
        while hab.nivel < 30: hab.subir_nivel()
    j = Personaje("T", 0, 0, 1, 1, 30, 2, 500, 0, (0, 0, 255), [hab], None, 0)
    rng = random.Random(9)
    historia = []
    for lanzamiento in range(12 if potenciada else 30):
        centro, radio = rng.choice(veg.bosques)
        j.posicion = centro + pygame.Vector2(rng.uniform(0, radio), 0).rotate(rng.uniform(0, 360))
        if lanzamiento % 3 == 0:
            j.posicion = pygame.Vector2(rng.choice(veg.arbustos).centro)        # lanzada desde dentro de un arbusto
        j.angulo = rng.uniform(0, 360)
        hab.ejecutar_activacion(j)
        for _ in range(40):
            cortado = hab.actualizar_cuchillas(rocas, veg.arbustos, veg.arboles, [], LIMITE, rejilla if con_rejilla else None)
            veg.liberar_obstaculos(cortado)
            rejilla.quitar(cortado)
            historia.append(([numero[id(o)] for o in cortado], [tuple(c.posicion) for c in hab.cuchillas]))
    return historia, rejilla, rocas, veg


for potenciada in (False, True):
    nombre = "Desmantelar" if potenciada else "Cortar"
    todo, _, _, _ = partida(False, potenciada)
    cerca, rejilla, rocas, veg = partida(True, potenciada)
    cortados = sum(len(c) for c, _ in cerca)
    comprobar(todo == cerca and cortados > 10, "%s corta lo mismo con la rejilla (%d obstaculos)" % (nombre, cortados))
    comprobar(rejilla.reconstrucciones == 1, "%s: la rejilla no se rehace al cortar" % nombre)
    nueva = RejillaObstaculos(rocas, veg)
    zonas = [pygame.Rect(random.randint(0, 17000), random.randint(0, 17000), 900, 900) for _ in range(150)]
    comprobar(all(rejilla.rocas_en(z) == nueva.rocas_en(z) and rejilla.arbustos_en(z) == nueva.arbustos_en(z)
                  and rejilla.arboles_en(z) == nueva.arboles_en(z) for z in zonas),
              "%s: despues de cortar, la rejilla es igual que una recien hecha" % nombre)
veg.arboles.pop(); rejilla.arboles_en(zonas[0])
comprobar(rejilla.reconstrucciones == 2, "si la lista cambia de otra forma, la rejilla se rehace")

print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
sys.exit(1 if fallos else 0)
