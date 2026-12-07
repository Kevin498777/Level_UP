# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Bucle real (07/12/2026): a medianoche la pantalla queda casi negra, el anillo luminoso ilumina
# alrededor del personaje y su boton Recargar de la pestana Talismanes gasta 80 de energia.
import os
import random
import sys
import pygame
from juego.nucleo import mundo
from juego.nucleo import ciclo_dia as CD
from juego.interfaz import inventario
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
pygame.mouse.get_pos = lambda: (5, 5)
real_get = pygame.event.get
st = {"f": 0, "botones": {}}
_dib = inventario.dibujar_inventario


def espia(*a, **k):
    b = _dib(*a, **k)
    st["botones"] = dict(b)
    return b


mundo.dibujar_inventario = espia


def tecla(k):
    return pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)


def clic(pos):
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos)


def brillo(pantalla, punto):
    return sum(pantalla.get_at((round(punto[0]), round(punto[1])))[:3])


def get(*a, **k):
    real_get()
    L = sys._getframe(1).f_locals
    j, ciclo, pantalla = L["jugador"], L["ciclo"], L["pantalla"]
    area = L["area_mundo_pantalla"].clip(pantalla.get_rect())
    centro = j.posicion - pygame.Vector2(L.get("desplazamiento", (0, 0)))
    lejos = (area.right - 40, area.bottom - 40)
    f = st["f"]; st["f"] += 1
    ev = []
    if f == 2:
        st["dia"] = (brillo(pantalla, centro + (60, 0)), brillo(pantalla, lejos))
        ciclo.tiempo = CD.DURACION_DIA + 300                       # medianoche
    if f == 4:
        st["noche"] = (brillo(pantalla, centro + (60, 0)), brillo(pantalla, lejos))
        pygame.image.save(pantalla, os.path.join(sys.argv[2], "luz_medianoche.png"))
        comprobar(abs(ciclo.oscuridad() - 0.9) < 1e-9 and st["noche"][1] < st["dia"][1] * 0.3,
                  "a medianoche se ve casi negro (%d de %d)" % (st["noche"][1], st["dia"][1]))
        for _ in range(TL.LUMINOSO_NIVEL_MAX):
            j.talismanes.agregar_anillo(TL.LUMINOSO)
        j.talismanes.equipar(TL.LUMINOSO); j.recalcular_talismanes()
    if f == 6:
        cerca, lejos_b = brillo(pantalla, centro + (60, 0)), brillo(pantalla, lejos)
        pygame.image.save(pantalla, os.path.join(sys.argv[2], "luz_luminoso.png"))
        comprobar(cerca > st["noche"][0] * 2 and lejos_b > st["noche"][1],
                  "el anillo luminoso nv10 ilumina alrededor del personaje (%d > %d; a ~350 px %d > %d)"
                  % (cerca, st["noche"][0], lejos_b, st["noche"][1]))
        j.talismanes.durabilidad[TL.LUMINOSO] = 0.01
        ev.append(tecla(pygame.K_i))
    if f == 8:
        comprobar(j.luz_anillo is None, "sin durabilidad el anillo se apaga")
        ev.append(clic(st["botones"]["__inv__tab__talismanes"].center))
    if f == 10:
        pygame.image.save(pantalla, os.path.join(sys.argv[2], "luz_talismanes.png"))
        b = st["botones"]
        comprobar("__inv__recargar__" + TL.LUMINOSO in b, "la tarjeta del anillo luminoso tiene el boton Recargar")
        j.energia = j.energia_max = 100
        if "__inv__recargar__" + TL.LUMINOSO in b:
            ev.append(clic(b["__inv__recargar__" + TL.LUMINOSO].center))
    if f == 12:
        comprobar(j.luz_anillo is not None and j.energia <= 21 and j.talismanes.durabilidad_actual(TL.LUMINOSO) > 2990,
                  "Recargar gasta 80 de energia y lo vuelve a encender (energia %g)" % j.energia)
        return [pygame.event.Event(pygame.QUIT)]
    return ev


pygame.event.get = get
mundo.iniciar_mundo({"npc": False, "nivel_mundo": None, "es_pruebas": True, "nombre": "t", "vida": 30, "energia": 100, "fuerza": 5, "habilidades": [],
                     "herramienta": T.crear_herramienta("Espada Larga")})
comprobar(st["f"] >= 12, "el bucle llego al final (%d fotogramas)" % st["f"])
print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
sys.exit(1 if fallos else 0)
