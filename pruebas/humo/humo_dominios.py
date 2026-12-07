# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Bucle real con los cuatro dominios (tecla de prueba [O]): se activan con [5], capturas, tiempo por
# fotograma de la explosion del Templo y oferta del Gacha azul
import os
import random
import sys
import time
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


def suelta(k):
    return pygame.event.Event(pygame.KEYUP, key=k, mod=0)


tiempos = []


def turno(f, L):
    j, veg = L["jugador"], L["vegetacion"]
    foto = lambda n: pygame.image.save(L["pantalla"], os.path.join(sys.argv[2], n))
    tiempos.append(time.perf_counter())
    if f == 3:
        bosque = max(veg.arboles, key=lambda a: sum((a.centro - b.centro).length() < 300 for b in veg.arboles))
        j.posicion = pygame.Vector2(bosque.centro) + pygame.Vector2(0, 60)
        j.destino = pygame.Vector2(j.posicion); L["camara"].update(j.posicion)
        return [tecla(pygame.K_o)]
    if f == 6:
        comprobar(j.dominio.nombre == "Templo del mal" and j.dominio.nivel == 3, "[O] da el primer dominio a nivel 3")
        j.energia = j.energia_max
        st["arboles"] = len(veg.arboles)
        return [tecla(pygame.K_5)]
    if f == 180:
        foto("dominio_templo.png")
    if j.dominio and j.dominio.nombre == "Templo del mal" and j.dominio.exploto and "explosion" not in st:
        st["explosion"] = f
    if "explosion" in st and f == st["explosion"] + 30:
        foto("dominio_templo_explosion.png")
    if f == 660:
        foto("dominio_templo_quemado.png")
        pico = max(b - a for a, b in zip(tiempos[st["explosion"] - 3:], tiempos[st["explosion"] - 2:st["explosion"] + 3])) * 1000
        normal = sorted(b - a for a, b in zip(tiempos[100:], tiempos[101:400]))[150] * 1000
        comprobar(len(veg.arboles) < st["arboles"] and veg.quemados, "arrasa %d arboles (pico %.0f ms, normal %.0f ms)" % (st["arboles"] - len(veg.arboles), pico, normal))
        comprobar("5" in j.bloqueos, "castigo de 199 s")
        return [tecla(pygame.K_0), tecla(pygame.K_o)]
    if f == 664:
        comprobar(j.dominio.nombre == "JackPot" and not j.bloqueos, "[0] quita el castigo y [O] pasa al JackPot")
        j.dominio.probabilidad = 1.0; j.dominio.al_usar_afortunado(j)
    if f == 676:
        foto("dominio_jackpot.png")
        comprobar(j.vida_max > 8000, "JackPot: vida maxima %s" % j.vida_max)
        return [tecla(pygame.K_5), tecla(pygame.K_0), tecla(pygame.K_o), tecla(pygame.K_n)]
    if f == 684:
        foto("dominio_unico.png")
        comprobar(j.dominio.es_mediodia and j.vida_max == 30000, "El Unico: [N] lleva al mediodia (vida %s)" % j.vida_max)
        for h in list(j.coleccion_habilidades):
            j.huecos_habilidades[:] = [None, None, None]
        return [tecla(pygame.K_o)]
    if f == 687:
        j.energia = j.energia_max
        comprobar([h.nombre for h in j.habilidades] == ["Azul", "Rojo", "Barrera infinita", "Vacío infinito"], "Vacio infinito trae sus tres habilidades")
        return [tecla(pygame.K_5), tecla(pygame.K_4), tecla(pygame.K_2), tecla(pygame.K_3)]
    if f == 780:
        foto("dominio_vacio.png")
    if f == 1100:
        foto("dominio_purpura_carga.png")
        return [suelta(pygame.K_2), suelta(pygame.K_3)]
    if f == 1108:
        foto("dominio_purpura.png")
        comprobar(any(h.esferas for h in j.habilidades[:2]), "Vacio Purpura lanzado")
        return [tecla(pygame.K_5)]
    if f == 1112:
        comprobar(j.vida_max == 3000 and "5" in j.bloqueos, "al salir todo vuelve a la base (%s)" % j.vida_max)
        foto("dominio_fuera.png")
        j.dominio = None; j._sincronizar_habilidades()
        j.nivel = 50; j.monedas = 999; j.dominio_ofrecido = "El Único"
        L["estado_inv"]["pestana"] = "gacha"
        return [tecla(pygame.K_i)]
    if f == 1120:
        foto("dominio_gacha.png")
        botones = L["botones_stats"] if "__inv__dominio__si" in L["botones_stats"] else next(
            (v for v in L.values() if isinstance(v, dict) and "__inv__dominio__si" in v), {})
        comprobar(bool(botones), "el Gacha pregunta si lo quieres")
        if botones:
            return [pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=botones["__inv__dominio__si"].center)]
    if f == 1124:
        comprobar(j.dominio is not None and j.dominio.nombre == "El Único", "Aceptar lo equipa en [5]")
        L["estado_inv"]["pestana"] = "equipo"
    if f == 1128:
        foto("dominio_equipo.png")
        j.recibir_dominio(mundo.DO.VacioInfinito())
    if f == 1132:
        foto("dominio_equipo_vacio.png")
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
                     "herramienta": T.crear_herramienta("Espada Larga")})
comprobar(cuenta[0] >= 1132, "el bucle llego al final")
print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
sys.exit(1 if fallos else 0)
