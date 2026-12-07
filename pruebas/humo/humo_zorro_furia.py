# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Bucle real (02/12/2026): [2] lanza Cacería del Zorro junto al maniquí (lo debilita y la onda se
# ve), y el anillo de furia final con 1 de vida hace brillar al personaje y agranda el arma.
import os
import random
import sys
import pygame
from juego.nucleo import mundo
from juego.equipo import habilidades as H
from juego.equipo import herramientas as T
from juego.equipo import talismanes as TL

fallos = []


def comprobar(cond, texto):
    print(("OK   " if cond else "FALLO ") + texto)
    if not cond:
        fallos.append(texto)


random.seed(7)
pygame.display.Info = lambda: type("Info", (), {"current_w": 1600, "current_h": 900})()
pygame.time.Clock = lambda: type("Reloj", (), {"tick": lambda s, fps=0: 16})()
pygame.key.get_pressed = lambda: type("T", (), {"__getitem__": lambda s, k: False})()
real_get = pygame.event.get
st = {"f": 0}
zorro = H.crear_habilidad("Cacería del Zorro")


def tecla(k):
    return pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)


def get(*a, **k):
    real_get()
    L = sys._getframe(1).f_locals
    j, pantalla = L["jugador"], L["pantalla"]
    f = st["f"]; st["f"] += 1
    ev = []
    if f == 3:      # junto al maniquí del jardín (a 200 px)
        m = next(o for o in L["enemigos"] if isinstance(o, mundo.Maniqui))
        st["maniqui"] = m
        j.posicion = pygame.Vector2(m.posicion.x, m.posicion.y - 200)
        j.destino = pygame.Vector2(j.posicion)
        ev.append(tecla(pygame.K_2))
    if f == 8:
        comprobar(zorro.estado == "ACTIVA" and zorro.onda is not None, "[2] lanza la onda")
        pygame.image.save(pantalla, os.path.join(sys.argv[2], "zorro_onda.png"))
    if f == 40:
        m = st["maniqui"]
        comprobar(H.debilidad_activa(m) == zorro.porcentaje and zorro.alcanzo,
                  "la onda toca al maniquí y lo debilita (%.0f%%)" % (H.debilidad_activa(m) * 100))
        comprobar(zorro.buff_actual == zorro.porcentaje and j.velocidad > j.velocidad_base,
                  "el jugador va más rápido (%.2f > %.2f)" % (j.velocidad, j.velocidad_base))
    if f == 42:
        for _ in range(TL.FURIA_NIVEL_MAX):
            j.talismanes.agregar_anillo("furia")
        j.talismanes.equipar("furia")
        j.recalcular_talismanes()
        j.vida = 1
        j.herramienta.activa = True
    if f == 45:
        comprobar(j.furia_activa and j.escala_arma == TL.FURIA_ESCALA_ARMA, "furia final con 1 de vida")
        pygame.image.save(pantalla, os.path.join(sys.argv[2], "furia_final.png"))
        return [pygame.event.Event(pygame.QUIT)]
    return ev


pygame.event.get = get
mundo.iniciar_mundo({"npc": False, "nivel_mundo": None, "nombre": "t", "vida": 30, "energia": 100, "fuerza": 5, "habilidades": [zorro],
                     "herramienta": T.crear_herramienta("Espada Larga")})
comprobar(st["f"] >= 45, "el bucle llego al final (%d fotogramas)" % st["f"])
print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
sys.exit(1 if fallos else 0)
