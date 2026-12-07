# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Bucle real con el Anillo Sol y Luna: de dia, boton de cambiar la hora, noche y muerte
import os
import random
import sys
import pygame
from juego.nucleo import mundo
from juego.equipo import herramientas as T

fallos = []


def comprobar(cond, texto):
    print(("OK   " if cond else "FALLO ") + texto)
    if not cond:
        fallos.append(texto)


pygame.display.Info = lambda: type("Info", (), {"current_w": 1600, "current_h": 900})()
pygame.time.Clock = lambda: type("Reloj", (), {"tick": lambda s, fps=0: 16})()
pygame.key.get_pressed = lambda: type("T", (), {"__getitem__": lambda s, k: False})()
real_modo = pygame.display.set_mode
pygame.display.set_mode = lambda *a, **k: real_modo((1600, 900))      # para ver tambien el panel de habilidades
real_get = pygame.event.get


def tecla(k):
    return pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)


def turno(f, L):
    j, veg = L["jugador"], L["vegetacion"]
    foto = lambda n: pygame.image.save(L["pantalla"], os.path.join(sys.argv[2], n))
    if f == 3:
        bosque = max(veg.arboles, key=lambda a: sum((a.centro - b.centro).length() < 300 for b in veg.arboles))
        j.posicion = pygame.Vector2(bosque.centro) + pygame.Vector2(0, 60)
        j.destino = pygame.Vector2(j.posicion); L["camara"].update(j.posicion)
        j.talismanes.equipar("sol_luna"); j.recalcular_talismanes()
        return [tecla(pygame.K_l)] * 49
    if f == 10:
        foto("sol_dia.png")
        comprobar(j.con_sol and j.energia_max == 9999, "de dia: inmortal y con 9999 de energia")
        j.vida = 0
    if f == 12:
        comprobar(not L["muerto"] and j.vida == j.vida_max, "no puede morir")
        return [pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=L["botones_stats"]["__hora__"].center)]
    if f == 80:
        foto("luna_noche.png")
        comprobar(j.con_luna and j.recarga_sol_luna > 290, "el boton hace de noche y entra en recarga")
        L["ciclo"].tiempo = 700
        st["antes"] = (len(veg.arboles), pygame.Vector2(j.posicion))
        return [tecla(pygame.K_b), pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(1000, 300))]
    if f == 84:
        comprobar((j.posicion - st["antes"][1]).length() > 60, "llega al instante a donde pulsa (o hasta el primer obstaculo)")
        comprobar(j.con_luna, "en recarga no se puede cambiar la hora")
        j.vida = 0
        st["nivel"] = j.nivel
        st["camara"] = pygame.Vector2(j.posicion)
    if f == 87:
        comprobar(not L["muerto"] and j.vida == j.vida_max and j.nivel == st["nivel"] and L["tumba"] is None, "morir de noche: te salva")
        comprobar("sol_luna" not in j.talismanes.anillos and j.talismanes.anillos_rotos == 1, "y el anillo se rompe")
        comprobar(len(veg.arboles) < st["antes"][0] - 20, "arrasa %d arboles" % (st["antes"][0] - len(veg.arboles)))
        j.posicion = pygame.Vector2(st["camara"]); j.destino = pygame.Vector2(j.posicion); L["camara"].update(j.posicion)
    if f == 105:
        foto("luna_explosion.png")
        return [pygame.event.Event(pygame.QUIT)]


st = {}
cuenta = [0]


def get(*a, **k):
    real_get()
    cuenta[0] += 1
    return turno(cuenta[0], sys._getframe(1).f_locals) or []


pygame.event.get = get
random.seed(5)
mundo.iniciar_mundo({"npc": False, "nombre": "t", "vida": 3000, "energia": 300, "fuerza": 5, "habilidades": [], "es_pruebas": True,
                     "dar_todo": True, "herramienta": T.crear_herramienta("Espada Larga")})
comprobar(cuenta[0] >= 105, "el bucle llego al final")
print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
sys.exit(1 if fallos else 0)
