# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
"""Humo del Mapa Elfico (09/12/2026) en el bucle real, sin ventana:
- la puerta sur del mapa principal lleva al Mapa Elfico (puerta norte) y su puerta norte devuelve
  delante de la puerta sur; el limite cambia de forma y vuelve;
- en el Mapa Elfico hay elfos (12 + 6 del frio + 6 oscuros), animales y monstruos y el mundo corre;
- morir alli deja la tumba en el Mapa Elfico (su tiempo sigue) y reapareces en el principal;
- la pluma de cuervo no trae la tumba desde el otro mapa; [Z] (shadow498) salta de mapa.
"""
import sys
import random

import pygame
pygame.init(); pygame.display.set_mode((10, 10))
from juego.equipo import habilidades as H
from juego.equipo import herramientas as T
from juego.nucleo import mundo
from juego.nucleo.limite_mundo import LIMITE, LADO_MUNDO
from juego.terreno import mapa_elfico as ME

fallos = []


def ok(c, m):
    if not c:
        fallos.append(m)
        print("FALLO:", m)


random.seed(5)
pygame.time.Clock = lambda: type("Reloj", (), {"tick": lambda s, fps=0: 16})()
pygame.display.Info = lambda: type("Info", (), {"current_w": 1280, "current_h": 720})()
_set_mode = pygame.display.set_mode
pygame.display.set_mode = lambda tamano, flags=0: _set_mode(tamano)
pygame.key.get_pressed = lambda: type("T", (), {"__getitem__": lambda s, k: False})()
orig = pygame.event.get
f = {"n": 0}
datos = {}


def tecla(k):
    return pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)


def colocar(j, p):
    j.posicion = pygame.Vector2(p)
    j.destino = pygame.Vector2(p)


def ev(*a, **k):
    orig()
    f["n"] += 1
    n = f["n"]
    loc = sys._getframe(1).f_locals
    j = loc["jugador"]
    if n < 134:
        j.vida = j.vida_max                                     # que no muera antes de tiempo
    out = []
    if n == 3:
        datos["lado_inicio"] = LIMITE.ancho
        puerta = next(p for p in loc["datos_mapa"]["puertas"] if p["destino"] == "aldea_elfica")
        datos["puerta_sur"] = mundo.rect_puerta(puerta)
        colocar(j, datos["puerta_sur"].center)                  # entra por la puerta sur
    if n == 6:
        datos["mapa_tras_puerta"] = loc["mapa_actual"]
        datos["forma_elfica"] = (LIMITE.ancho, LIMITE.alto)
        datos["pos_llegada"] = pygame.Vector2(j.posicion)
        datos["llegada_esperada"] = pygame.Vector2(loc["estados"]["aldea_elfica"].mapa.llegada)
    if n == 100:
        ctx = loc["ctx"]
        datos["elfos"] = sorted(getattr(c, "variante", None) or "normal" for c in ctx.combatientes)
        fauna = loc["fauna"]
        datos["venados"] = len(fauna.venados)
        datos["monstruos"] = len(fauna.monstruos.vivos)
        datos["en_bosque"] = j.en_bosque
        m = loc["estados"]["aldea_elfica"].mapa
        datos["muro_hueco"] = pygame.Vector2(m.hueco_muro)
    if n == 120:
        m = loc["estados"]["aldea_elfica"].mapa
        colocar(j, m.puerta_norte + pygame.Vector2(0, 30))       # sale por la puerta norte
    if n == 124:
        datos["mapa_vuelta"] = loc["mapa_actual"]
        datos["lado_vuelta"] = (LIMITE.ancho, LIMITE.alto)
        datos["pos_vuelta"] = pygame.Vector2(j.posicion)
    if n == 130:
        out.append(tecla(pygame.K_z))                           # [Z]: al Mapa Elfico otra vez
    if n == 134:
        datos["mapa_z"] = loc["mapa_actual"]
        m = loc["estados"]["aldea_elfica"].mapa
        colocar(j, m.geo.centro_zona("medio"))
        j.vida = 0                                              # muere en el Mapa Elfico
    if n == 140:
        datos["tumba_mapa"] = getattr(loc["tumba"], "mapa", None)
        out.append(tecla(pygame.K_r))                           # reaparecer
    if n == 145:
        datos["mapa_reaparecer"] = loc["mapa_actual"]
        datos["pos_reaparecer"] = pygame.Vector2(j.posicion)
        datos["posicion_tumba"] = j.posicion_tumba
        tumba = loc["tumba"]
        datos["tumba_restante_1"] = tumba.restante if tumba else None
        j.talismanes.plumas = 1
        j.energia = j.energia_max
        out.append(tecla(pygame.K_x))                           # pluma: la tumba esta en el otro mapa
    if n == 150:
        datos["cuervo"] = loc["cuervo"]
        datos["plumas"] = j.talismanes.plumas
        tumba = loc["tumba"]
        datos["tumba_restante_2"] = tumba.restante if tumba else None
        return [pygame.event.Event(pygame.QUIT)]
    return out


pygame.event.get = ev
hs = [H.crear_habilidad("Cortar")]
hs[0].asignar_tecla(pygame.K_2, "2")
mundo.iniciar_mundo({"npc": True, "semilla_npc": 7, "nivel_mundo": 1, "nombre": "shadow498", "es_pruebas": True,
                     "vida": 30, "energia": 100, "fuerza": 5, "habilidades": hs,
                     "herramienta": T.crear_herramienta("Espada Larga")})

ok(datos.get("lado_inicio") == LADO_MUNDO, "empieza en el mapa principal")
ok(datos.get("mapa_tras_puerta") == "aldea_elfica", "la puerta sur lleva al Mapa Elfico: %s" % datos.get("mapa_tras_puerta"))
ok(datos.get("forma_elfica") == (ME.ANCHO_ELFICO, ME.ALTO_ELFICO), "el limite toma la forma del Mapa Elfico: %s" % (datos.get("forma_elfica"),))
ok(datos.get("pos_llegada") is not None and datos["pos_llegada"].distance_to(datos["llegada_esperada"]) < 5,
   "apareces delante de la puerta norte del Mapa Elfico")
elfos = datos.get("elfos", [])
ok(elfos.count("normal") == 12 and elfos.count("frio") == 6 and elfos.count("oscuro") == 6, "24 elfos: %s" % elfos)
ok(datos.get("venados", 0) > 10 and datos.get("monstruos", 0) > 100, "animales y monstruos: %s venados, %s monstruos"
   % (datos.get("venados"), datos.get("monstruos")))
ok(datos.get("en_bosque") is True, "todo el Mapa Elfico cuenta como bosque (Pacto Botanico)")
ok(datos.get("mapa_vuelta") == "principal" and datos.get("lado_vuelta") == (LADO_MUNDO, LADO_MUNDO), "la puerta norte devuelve al principal")
sur = datos.get("puerta_sur")
ok(sur is not None and datos.get("pos_vuelta") is not None and abs(datos["pos_vuelta"].x - sur.centerx) < 5
   and 0 < sur.top - datos["pos_vuelta"].y < 400, "vuelves delante de la puerta sur: %s" % datos.get("pos_vuelta"))
ok(datos.get("mapa_z") == "aldea_elfica", "[Z] salta al Mapa Elfico")
ok(datos.get("tumba_mapa") == "aldea_elfica", "la tumba se queda en el Mapa Elfico")
ok(datos.get("mapa_reaparecer") == "principal" and datos.get("pos_reaparecer") == mundo.CENTRO_MUNDO,
   "reapareces en el centro del mapa principal")
ok(datos.get("posicion_tumba") is None, "en el otro mapa la tumba no se marca")
r1, r2 = datos.get("tumba_restante_1"), datos.get("tumba_restante_2")
ok(r1 is not None and r2 is not None and r2 < r1, "el tiempo de la tumba sigue corriendo: %s -> %s" % (r1, r2))
ok(datos.get("cuervo") is None and datos.get("plumas") == 1, "la pluma no trae la tumba desde el otro mapa")
print("FALLOS:", len(fallos))
