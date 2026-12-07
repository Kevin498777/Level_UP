# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Bucle real: las teclas de prueba solo le funcionan a shadow498, y con [L] hasta el nivel 10 aparece
# la fauna de cada nivel. Despues pelea junto a una cabaña goblin y la destruye.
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


def estado(L):
    j = L["jugador"]
    return (j.nivel, j.monedas, len(j.coleccion_herramientas), len(j.coleccion_habilidades), dict(j.talismanes.anillos),
            j.talismanes.totems, L["ciclo"].es_noche, L["mostrar_hitboxes"], j.herramienta.durabilidad, int(j.energia))


def jugar(es_pruebas, al_turno):
    st = {"f": 0}

    def get(*a, **k):
        real_get()
        st["f"] += 1
        return al_turno(st["f"], sys._getframe(1).f_locals, st) or []
    pygame.event.get = get
    random.seed(5)
    mundo.iniciar_mundo({"npc": False, "nombre": "t", "vida": 3000, "energia": 100, "fuerza": 30, "habilidades": [],
                         "es_pruebas": es_pruebas, "herramienta": T.crear_herramienta("Espada Larga")})
    return st


def normal(f, L, st):
    if f == 3:
        L["jugador"].energia = 50; L["jugador"].vida = 100
        st["antes"] = estado(L)
        return [tecla(k) for k in mundo.TECLAS_PRUEBA]
    if f == 4:
        comprobar(estado(L) == st["antes"] and L["jugador"].vida < 110, "un personaje normal no puede usar ninguna tecla de prueba")
        return [pygame.event.Event(pygame.QUIT)]


def pruebas(f, L, st):
    j, fauna = L["jugador"], L["fauna"]
    if f == 3:
        comprobar(not fauna.manadas and not fauna.monstruos.cabanas, "nivel 1: sin lobos ni goblins")
        return [tecla(pygame.K_l)] * 9 + [tecla(pygame.K_k)]
    if f == 6:
        comprobar(j.nivel == 10 and j.monedas >= 100, "shadow498 sube con [L] y recibe monedas con [K]")
        comprobar(fauna.nivel == 10 and fauna.manadas and fauna.lobos_solitarios and len(fauna.monstruos.cabanas) == 4,
                  "al llegar al nivel 10 aparece toda la fauna de la Fase C (de dia, 4 cabañas)")
        st["cabana"] = cab = fauna.monstruos.cabanas[0]
        j.posicion = cab.posicion + pygame.Vector2(0, 70); j.destino = pygame.Vector2(j.posicion); L["camara"].update(j.posicion)
        j.vida = 3000
    if f == 200:
        pygame.image.save(L["pantalla"], os.path.join(sys.argv[2], "goblins.png"))
        comprobar(j.vida < 3000, "los goblins atacan al jugador (%d de vida)" % j.vida)
        comprobar(all(m.vivo for m in fauna.monstruos.vivos), "los muertos salen de la lista")
        for g in st["cabana"].goblins:
            g.vida, g.vivo = 0, False
    if f > 210 and st["cabana"].vivo and f < 900:
        j.posicion = st["cabana"].posicion + pygame.Vector2(0, 50); j.destino = pygame.Vector2(j.posicion); j.angulo = 0.0
        if not j.herramienta.activa:
            j.alternar_arma()
        return [tecla(pygame.K_SPACE), pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE, mod=0)]
    if f > 210:
        comprobar(not st["cabana"].vivo, "la cabaña se destruye a golpes (fotograma %d)" % f)
        return [pygame.event.Event(pygame.QUIT)]


jugar(False, normal)
pygame.display.quit(); pygame.display.init()
jugar(True, pruebas)
print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
sys.exit(1 if fallos else 0)
