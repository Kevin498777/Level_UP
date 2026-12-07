# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Bucle real con Darkness: [Q] y el boton "Modo", corromperla con [U], morir ante el demonio corrupto
# (sin tumba, con crater) y, en otra vida, vencerlo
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
real_get = pygame.event.get


def tecla(k):
    return pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)


def turno(f, L):
    j, monstruos = L["jugador"], L["fauna"].monstruos
    foto = lambda n: pygame.image.save(L["pantalla"], os.path.join(sys.argv[2], n))
    if f == 3:
        comprobar(all(h.nivel == 3 for h in j.coleccion_herramientas if h.nombre in ("Darkness", "Juicio divino")),
                  "shadow498 con todo: legendarias a nivel 3")
        j.equipar_herramienta(j.buscar_herramienta("Darkness"))
        return [tecla(pygame.K_1), tecla(pygame.K_q)]
    if f == 6:
        comprobar(j.herramienta.activa and j.herramienta.modo == 1, "[Q] cambia de modo")
        return [pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=L["botones_stats"]["__modo_arma__"].center)]
    if f == 9:
        comprobar(j.herramienta.modo == 2, "el boton Modo tambien")
        return [tecla(pygame.K_u)] * 4
    if f == 12:
        comprobar(monstruos.corrupto is not None and monstruos.corrupto.vivo, "a 100 de corrupcion aparece el demonio")
    if f == 60:
        foto("demonio_corrupto.png")
        comprobar((monstruos.corrupto.posicion - j.posicion).length() < 100, "te ataca aunque estes en la casa")
        j.vida = 0
    if f == 64:
        comprobar(L["muerto"] and L["tumba"] is None and len(L["crateres"]) == 1 and monstruos.corrupto is None,
                  "morir ante el: sin tumba y con un crater")
    if f == 90:
        foto("crater.png")
        return [tecla(pygame.K_r)]
    if f == 93:
        comprobar(not L["muerto"] and j.buscar_herramienta("Darkness").corrupcion == 0, "la vida nueva no tiene corrupcion")
        j.equipar_herramienta(j.buscar_herramienta("Darkness"))
        return [tecla(pygame.K_1)] + [tecla(pygame.K_u)] * 4
    if f == 100:
        monstruos.corrupto.vida, monstruos.corrupto.vivo = 0, False
        L["estado_inv"]["pestana"] = "equipo"
    if f == 104:
        comprobar(type(j.herramienta) is T.EternalDarkness and j.vida_max >= 6000, "vencerlo: el doble de estadisticas y Requiem")
        return [tecla(pygame.K_i)]
    if f == 110:
        foto("requiem.png")
        return [pygame.event.Event(pygame.QUIT)]


cuenta = [0]


def get(*a, **k):
    real_get()
    cuenta[0] += 1
    return turno(cuenta[0], sys._getframe(1).f_locals) or []


pygame.event.get = get
random.seed(5)
mundo.iniciar_mundo({"npc": False, "nombre": "t", "vida": 3000, "energia": 100, "fuerza": 5, "habilidades": [], "es_pruebas": True,
                     "dar_todo": True, "herramienta": T.crear_herramienta("Espada Larga")})
comprobar(cuenta[0] >= 110, "el bucle llego al final")
print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
sys.exit(1 if fallos else 0)
