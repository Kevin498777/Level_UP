# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
"""Titulo Hereje en el bucle real (Fase 6.4, indicaciones del usuario del 02/12/2026):
- matar a un guardian da 200 XP, 200 monedas y el titulo Hereje;
- los vendedores cobran +30 % al Hereje;
- morir no lo quita (se conserva al reaparecer); perder la tumba (caduca) si;
- se quita solo pasada 1 hora de juego."""
import gc
import random
import pygame
pygame.init(); pygame.display.set_mode((10, 10))
from juego.equipo import habilidades as H; from juego.equipo import herramientas as T
from juego.personajes import titulos as TI
from juego.npc import guardian as GU
from juego.npc import vendedores as V
from juego.personajes.personaje import Personaje
from juego.personajes.tumba import Tumba

fallos = []


def ok(c, m):
    print(("OK   " if c else "FALLO ") + m)
    if not c:
        fallos.append(m)


# ---- 1. Unidad: precio y reloj
j = Personaje("t", 0, 0, 1, 1, 30, 2, 100, 0, (1, 1, 1), [], None)
ok(not TI.es_hereje(j) and TI.precio(100, j) == 100, "sin titulo: precio normal")
TI.dar_hereje(j)
ok(TI.es_hereje(j) and TI.precio(100, j) == 130 and TI.precio(1000, j) == 1300 and TI.precio(200, j) == 260,
   "Hereje: precios +30 % (100 -> 130, 200 -> 260, 1000 -> 1300)")
ok(TI.texto_hereje(j) == "HEREJE 60:00", "panel: %s" % TI.texto_hereje(j))
TI.actualizar_hereje(j, TI.HEREJE_DURACION - 1)
ok(TI.es_hereje(j), "a los 59:59 sigue siendolo")
ok(TI.actualizar_hereje(j, 2) and not TI.es_hereje(j), "pasada 1 hora de juego se quita")
j.asesino = 100
ok(not GU.puede_pasar(j), "asesino 100: los guardianes no le dejan pasar")
TI.dar_hereje(j)
ok(GU.puede_pasar(j), "asesino y Hereje: si le dejan pasar")
j.asesino = 90; TI.quitar_hereje(j)
ok(GU.puede_pasar(j), "asesino 90: puede pasar")
# Vendedor: la compra cobra el precio con recargo
item = {"anillo": next(iter(V.TL.ANILLOS)), "precio": 100, "vendido": False}
comprador = Personaje("c", 0, 0, 1, 1, 30, 2, 100, 0, (1, 1, 1), [], None)
TI.dar_hereje(comprador)
comprador.monedas = 129
v = V.Vendedor.__new__(V.Vendedor); v.stock = [item]
r = v.comprar(0, comprador)
ok(r is not None and r[1] and "Te faltan 1" in r[0], "con 129 monedas no llega a 130 (%s)" % (r,))
comprador.monedas = 130
r = v.comprar(0, comprador)
ok(r is not None and not r[1] and comprador.monedas == 0, "paga 130 por un anillo de 100 (%s)" % (r,))

# ---- 2. En el bucle real: matar a un guardian, morir, reaparecer y perder la tumba
from juego.nucleo import mundo
random.seed(5)
pygame.time.Clock = lambda: type("Reloj", (), {"tick": lambda s, fps=0: 16})()
fase = {"f": 0}
est = {}
orig = pygame.event.get


def buscar_jugador():
    return next(o for o in gc.get_objects() if isinstance(o, Personaje) and getattr(o, "nombre", "") == "Probador")


def ev(*a, **k):
    orig(); fase["f"] += 1; f = fase["f"]; out = []
    E = lambda tp, key: pygame.event.Event(tp, key=key, mod=0, unicode="", scancode=0)
    j = est.get("j") or buscar_jugador(); est["j"] = j
    if f == 5:
        g = next(o for o in gc.get_objects() if isinstance(o, Personaje) and getattr(o, "raza", None) == "Guardian")
        est["xp0"], est["mon0"], est["nv0"] = j.xp, j.monedas, j.nivel
        g.vida = 0; g.ultimo_golpe_jugador = True; g.ultimo_agresor = j
        j.posicion = pygame.Vector2(g.posicion) + pygame.Vector2(0, 90)   # junto al guardian
    if f == 8:
        est["hereje_tras_matar"] = TI.es_hereje(j)
        est["mon1"], est["nv1"] = j.monedas, j.nivel
        j.vida = 0                                            # muere siendo Hereje
    if f == 12:
        est["tumba"] = max((o for o in gc.get_objects() if isinstance(o, Tumba) and o.estado), key=lambda t: t.restante)
        out.append(E(pygame.KEYDOWN, pygame.K_r))           # reaparecer
    if f == 16:
        est["hereje_tras_reaparecer"] = TI.es_hereje(j)
        est["tumba"].actualizar(10 ** 6)                      # la tumba caduca sin recuperarla
    if f == 20:
        est["hereje_tras_tumba"] = TI.es_hereje(j)
        TI.dar_hereje(j); j.hereje = 0.05                     # le quedan 3 fotogramas de titulo
    if f == 26:
        est["hereje_tras_hora"] = TI.es_hereje(j)
        return [pygame.event.Event(pygame.QUIT)]
    return out


pygame.event.get = ev
pygame.display.quit(); pygame.display.init()
hs = [H.crear_habilidad("Cortar")]; hs[0].asignar_tecla(pygame.K_2, "2")
mundo.iniciar_mundo({"nombre": "Probador", "vida": 30, "energia": 100, "fuerza": 5, "habilidades": hs,
                     "herramienta": T.crear_herramienta("Espada Larga"), "semilla_npc": 1})
ok(est.get("hereje_tras_matar") is True, "matar a un guardian da el titulo Hereje")
ok(est.get("mon1", 0) - est.get("mon0", 0) >= GU.RECOMPENSA_MONEDAS, "y %d monedas (+%s)" % (GU.RECOMPENSA_MONEDAS, est.get("mon1", 0) - est.get("mon0", 0)))
ok(est.get("nv1", 0) > est.get("nv0", 99), "y %d XP (nivel %s -> %s)" % (GU.RECOMPENSA_XP, est.get("nv0"), est.get("nv1")))
ok(est.get("hereje_tras_reaparecer") is True, "morir no lo quita: sigue siendo Hereje al reaparecer")
ok(est.get("hereje_tras_tumba") is False, "perder la tumba (caduca) lo quita")
ok(est.get("hereje_tras_hora") is False, "se acaba solo con el tiempo de juego")
print("FALLOS:", len(fallos))
