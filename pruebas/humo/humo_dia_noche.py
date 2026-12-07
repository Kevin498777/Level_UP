# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Bucle real (01/12/2026): [N] (prueba) cambia a la noche, [G] monta el Campamento rapido y duerme en
# el, la noche oscurece el mapa (no con el anillo caballero de la noche) y el vendedor compra los
# anillos rotos desde su tienda.
import os
import random
import sys
import pygame
from juego.nucleo import mundo
from juego.equipo import herramientas as T
from juego.equipo import talismanes as TL

fallos = []


def comprobar(cond, texto):
    print(("OK   " if cond else "FALLO ") + texto)
    if not cond:
        fallos.append(texto)


random.seed(5)
pygame.display.Info = lambda: type("Info", (), {"current_w": 1600, "current_h": 900})()
pygame.time.Clock = lambda: type("Reloj", (), {"tick": lambda s, fps=0: 16})()
pygame.key.get_pressed = lambda: type("T", (), {"__getitem__": lambda s, k: False})()
real_get = pygame.event.get
st = {"f": 0}


def tecla(k):
    return pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)


def color_medio(pantalla, area):
    # average_color: smoothscale a 1 x 1 se desborda con un suelo claro
    return sum(pygame.transform.average_color(pantalla, area.clip(pantalla.get_rect()))[:3])


def get(*a, **k):
    real_get()
    L = sys._getframe(1).f_locals
    j, ciclo, pantalla = L["jugador"], L["ciclo"], L["pantalla"]
    area = L["area_mundo_pantalla"]
    f = st["f"]; st["f"] += 1
    ev = []
    if f == 2:
        j.talismanes.campamentos = 2
        st["luz_dia"] = color_medio(pantalla, area)
        comprobar(not ciclo.es_noche and not j.es_noche and not L["fauna"].noche, "empieza de dia")
        ev.append(tecla(pygame.K_g))                                 # montar (de dia)
    if f == 4:
        comprobar(L["campamento"] is not None and j.talismanes.campamentos == 1, "[G] monta un campamento (queda 1)")
        ev.append(tecla(pygame.K_g))                                 # de dia no se duerme
    if f == 6:
        comprobar(L["campamento"] is not None and not ciclo.es_noche, "de dia no se puede dormir: el campamento se queda")
        ev.append(tecla(pygame.K_n))                                 # (prueba) pasa a la noche
    if f == 8:
        ciclo.actualizar(60)                                         # noche cerrada
        comprobar(ciclo.es_noche and j.es_noche and L["fauna"].noche, "[N] pasa a la noche (jugador y fauna lo saben)")
    if f == 10:
        st["luz_noche"] = color_medio(pantalla, area)
        pygame.image.save(pantalla, os.path.join(sys.argv[2], "dia_noche_noche.png"))
        comprobar(st["luz_noche"] < st["luz_dia"], "de noche el mapa se ve mas oscuro (%d < %d)" % (st["luz_noche"], st["luz_dia"]))
        j.vida = 5
        ev.append(tecla(pygame.K_g))                                 # dormir
    if f == 12:
        comprobar(not ciclo.es_noche and L["campamento"] is None and j.vida == j.vida_max,
                  "[G] de noche junto al campamento: amanece, se gasta y te levantas con la vida llena")
        ev.append(tecla(pygame.K_n))
    if f == 14:
        ciclo.actualizar(60)
        for _ in range(TL.CABALLERO_NIVEL_MAX):
            j.talismanes.agregar_anillo("caballero")
        j.talismanes.equipar("caballero"); j.recalcular_talismanes()
    if f == 16:
        luz = color_medio(pantalla, area)
        comprobar(ciclo.es_noche and luz > st["luz_noche"], "con el caballero de la noche no se oscurece (%d)" % luz)
        # vendedor junto al jugador y anillos rotos para venderle
        for _ in range(3):
            j.talismanes.agregar_roto()
        vend = L["vendedores"].vendedores[0]
        vend.estado = "paseo"; vend.invisible = False
        vend.posicion = pygame.Vector2(j.posicion) + pygame.Vector2(40, 0)
        st["monedas"] = j.monedas
        ev.append(tecla(pygame.K_e))
    if f == 19:
        botones = L["botones_stats"]
        comprobar(L["tienda_abierta"] is not None and "__vender_rotos__" in botones, "la tienda tiene el boton para vender los anillos rotos")
        if "__vender_rotos__" in botones:
            ev.append(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=botones["__vender_rotos__"].center))
    if f == 21:
        comprobar(j.monedas == st["monedas"] + 30 and j.talismanes.anillos_rotos == 0, "vender todos: +30 monedas por 3 anillos rotos")
        return [pygame.event.Event(pygame.QUIT)]
    return ev


pygame.event.get = get
mundo.iniciar_mundo({"npc": False, "nivel_mundo": None, "es_pruebas": True, "nombre": "t", "vida": 30, "energia": 100, "fuerza": 5, "habilidades": [],
                     "herramienta": T.crear_herramienta("Espada Larga")})
comprobar(st["f"] >= 21, "el bucle llego al final (%d fotogramas)" % st["f"])
print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
sys.exit(1 if fallos else 0)
