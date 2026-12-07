# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Cambios del 07/12/2026: oscuridad de la noche con luces, Anillo luminoso y rebalance del Anillo
# fantasma (detección y velocidad sin ser detectado).
import sys
import pygame
pygame.init()
pygame.display.set_mode((10, 10))
from juego.equipo import talismanes as TL
from juego.equipo import gacha as G
from juego.equipo import herramientas as T
from juego.equipo import habilidades as H
from juego.criaturas import monstruos as M
from juego.nucleo import iluminacion as LUZ
from juego.nucleo import ciclo_dia as CD
from juego.terreno.vegetacion import OSCURECIMIENTO
from juego.personajes.personaje import Personaje

fallos = []
DT = 1 / 60


def comprobar(cond, texto):
    print(("OK   " if cond else "FALLO ") + texto)
    if not cond:
        fallos.append(texto)


def jug(energia=100, x=0, y=0):
    return Personaje("T", x, y, 1, 3, 100, 3, energia, 0, (0, 0, 255), [], T.crear_herramienta("Espada Larga"), 0)


def con_anillo(j, id_anillo, nivel):
    for _ in range(nivel):
        j.talismanes.agregar_anillo(id_anillo)
    j.talismanes.equipar(id_anillo)
    j.recalcular_talismanes()
    return j


# ---------------- 1. Anillo luminoso: escalado
print("--- luminoso")
d = TL.ANILLOS[TL.LUMINOSO]
comprobar(d["rareza"] == TL.COMUN and d["nivel_max"] == 10 and d.get("permanente") and d.get("recargable"),
          "luminoso: comun, 10 niveles, permanente y recargable")
for n, radio, fuerza, dur in ((1, 300, 0.5, 1000), (10, 900, 1.0, 3000)):
    j = con_anillo(jug(), TL.LUMINOSO, n)
    comprobar(j.luz_anillo == (radio, fuerza) and j.talismanes.durabilidad_max(TL.LUMINOSO) == dur,
              "luminoso nv%d: radio %d, quita %g de la oscuridad, durabilidad %d (%s)" % (n, radio, fuerza, dur, j.luz_anillo))
comprobar(TL._efecto_luminoso(5)["luz"][0] == round(300 + 600 * 4 / 9), "luminoso nv5: radio lineal")
comprobar("Camina hacia la luz" in TL.texto_efecto(TL.LUMINOSO, 1), "texto en el juego")

# ---------------- 2. Durabilidad: se gasta equipado, se apaga y se recarga con energía
j = con_anillo(jug(), TL.LUMINOSO, 1)
col = j.talismanes
for _ in range(60):
    j.actualizar_talismanes(DT)
comprobar(abs(col.durabilidad_actual(TL.LUMINOSO) - 999) < 0.05, "gasta 1 por segundo equipado (también de día)")
comprobar(not col.esta_gastado(TL.LUMINOSO), "le falta durabilidad pero no cuenta como gastado (no lo repara otro igual)")
col.durabilidad[TL.LUMINOSO] = 0.5
for _ in range(60):
    j.actualizar_talismanes(DT)
comprobar(col.esta_roto(TL.LUMINOSO) and j.luz_anillo is None, "sin durabilidad se apaga: no ilumina")
comprobar(TL.LUMINOSO in col.anillos and col.esta_equipado(TL.LUMINOSO) and col.anillos_rotos == 0,
          "apagado no se pierde ni deja anillo roto")
j.energia = 79
comprobar(j.recargar_luminoso() == (False, "Necesitas 80 de energía") and col.esta_roto(TL.LUMINOSO), "recargar pide 80 de energía")
j.energia = 100
ok, _ = j.recargar_luminoso()
comprobar(ok and j.energia == 20 and col.durabilidad_actual(TL.LUMINOSO) == 1000 and j.luz_anillo == (300, 0.5),
          "recargar: gasta 80 de energía, llena la durabilidad y vuelve a iluminar")
comprobar(j.recargar_luminoso()[0] is False, "lleno no se recarga")
j.talismanes.durabilidad[TL.LUMINOSO] = 900
j.energia = 100
comprobar(j.recargar_luminoso()[0] and col.durabilidad_actual(TL.LUMINOSO) == 1000, "se puede recargar antes de que se apague")

# Gacha: al máximo no vuelve a salir aunque le falte durabilidad
j = con_anillo(jug(), TL.LUMINOSO, 10)
j.talismanes.durabilidad[TL.LUMINOSO] = 10
comprobar(TL.LUMINOSO not in G.anillos_disponibles(j), "al nivel maximo no sale en el Gacha (se recarga con energia)")
j2 = con_anillo(jug(), TL.LUMINOSO, 3)
comprobar(TL.LUMINOSO in G.anillos_disponibles(j2), "por debajo del maximo sale en el Gacha")

# Permanente: conserva nivel, durabilidad y hueco al morir
j = con_anillo(jug(), TL.LUMINOSO, 4)
j.talismanes.durabilidad[TL.LUMINOSO] = 321
perm = j.talismanes.permanentes()
nueva = TL.ColeccionTalismanes()
nueva.conservar(perm)
comprobar(nueva.anillos[TL.LUMINOSO] == 4 and nueva.durabilidad_actual(TL.LUMINOSO) == 321 and nueva.esta_equipado(TL.LUMINOSO),
          "al morir conserva nivel, durabilidad y vuelve a su hueco")
j = con_anillo(jug(), "brujula", 2)
nueva = TL.ColeccionTalismanes()
nueva.conservar(j.talismanes.permanentes())
comprobar(nueva.anillos["brujula"] == 2, "la brujula sigue siendo permanente")

# ---------------- 3. Capa de oscuridad y luces
print("--- oscuridad")
comprobar(LUZ.alfa_oscuridad(0.9, 0.0, True, OSCURECIMIENTO) == (round(255 * 0.9), CD.COLOR_NOCHE),
          "de noche en un arbusto manda la noche (no se suman)")
comprobar(LUZ.alfa_oscuridad(0.1, 0.0, True, OSCURECIMIENTO) == (OSCURECIMIENTO, LUZ.COLOR_OCULTO),
          "con poca noche manda el arbusto")
comprobar(LUZ.alfa_oscuridad(0.9, 1.0, False, OSCURECIMIENTO)[0] == 0, "caballero nv10: la noche no oscurece")
comprobar(LUZ.alfa_oscuridad(0.9, 0.5, False, OSCURECIMIENTO)[0] == round(255 * 0.45), "caballero nv1: la mitad")

capa = LUZ.CapaOscuridad((400, 200))
area = pygame.Rect(0, 0, 400, 200)


def pintar(luces):
    p = pygame.Surface((400, 200))
    p.fill((200, 200, 200))
    capa.dibujar(p, area, round(255 * 0.9), CD.COLOR_NOCHE, luces, (0, 0))
    return p


oscuro = pintar([])
p = pintar([(pygame.Vector2(100, 100), 90, 1.0)])
comprobar(p.get_at((100, 100))[0] > 190 and p.get_at((300, 100))[0] == oscuro.get_at((300, 100))[0],
          "luz de fuerza 1: el centro queda como de dia y lejos sigue oscuro (%d, %d)" % (p.get_at((100, 100))[0], p.get_at((300, 100))[0]))
comprobar(oscuro.get_at((100, 100))[0] < p.get_at((150, 100))[0] < p.get_at((100, 100))[0], "el brillo baja hacia el borde")
p = pintar([(pygame.Vector2(100, 100), 90, 0.5)])
comprobar(abs(p.get_at((100, 100))[0] - (200 * 0.55)) < 12, "luz de fuerza 0.5: quita la mitad de la oscuridad (%d)" % p.get_at((100, 100))[0])
p = pintar([(pygame.Vector2(-5000, 0), 900, 1.0)])
comprobar(p.get_at((10, 10)) == oscuro.get_at((10, 10)), "una luz lejos del area no cambia nada")

# Fuentes de luz
j = jug()
comprobar(LUZ.luces_visibles(j, [], None) == [], "sin anillo ni fuego no hay luces")
camp = CD.Campamento((50, 60))
comprobar((camp.posicion, *LUZ.LUZ_HOGUERA) in LUZ.luces_visibles(j, [], camp), "la hoguera del campamento ilumina")
j.proyectiles.append(H.ProyectilFuego(10, 10, 1, 0, 5, 10, 8))
comprobar(any(r == LUZ.LUZ_PROYECTIL_FUEGO[0] for _, r, _ in LUZ.luces_de_combatiente(j)), "la Carga de Fuego ilumina")
j.combustible.zonas.append([pygame.Vector2(0, 0), 5.0])
comprobar(any(r == LUZ.LUZ_SUELO_EN_LLAMAS[0] for _, r, _ in LUZ.luces_de_combatiente(j)), "el suelo en llamas ilumina")
aura = H.AuraElectrica()
j2 = jug()
j2.habilidades = [aura]
comprobar(LUZ.luces_de_combatiente(j2) == [], "el aura apagada no ilumina")
aura.estado = "ACTIVA"
luces = LUZ.luces_de_combatiente(j2)
comprobar(len(luces) == 1 and luces[0][2] == LUZ.LUZ_ELECTRICA_FUERZA <= 0.25, "el Aura Electrica activa ilumina muy poco")
j3 = con_anillo(jug(), TL.LUMINOSO, 10)
comprobar((j3.posicion, 900, 1.0) in LUZ.luces_visibles(j3, [], None), "el anillo luminoso ilumina alrededor del jugador")

# ---------------- 4. Anillo fantasma
print("--- fantasma")
comprobar(TL.distancia_deteccion(jug(), 150) == 150, "sin anillo te detectan a su distancia de siempre")
slime = M.Slime(0, 0)
cerca = jug(x=150, y=0)
comprobar(slime._buscar_objetivo([cerca]) is cerca and cerca.t_detectado > 0, "sin anillo el slime te detecta a 150 px (y quedas detectado)")
fantasma = con_anillo(jug(x=150, y=0), "fantasma", 10)
slime = M.Slime(0, 0)
comprobar(slime._buscar_objetivo([fantasma]) is None and fantasma.t_detectado == 0,
          "fantasma nv10: a 150 px el slime (180) no te detecta (150 / 0.6 = 250)")
fantasma.posicion.update(100, 0)
comprobar(slime._buscar_objetivo([fantasma]) is fantasma, "fantasma nv10: a 100 px si (100 / 0.6 = 167)")


def velocidad(j):
    j.actualizar_velocidad()
    return j.velocidad


f = con_anillo(jug(), "fantasma", 1)
base = velocidad(jug())
comprobar(abs(velocidad(f) - base * 1.10) < 1e-9, "fantasma: +10 % de velocidad sin que te detecten")
TL.marcar_detectado(f)
comprobar(abs(velocidad(f) - base) < 1e-9, "detectado: sin el +10 %")
for _ in range(int(TL.FANTASMA_MEMORIA_DETECCION * 60) + 2):
    f.actualizar_talismanes(DT)
comprobar(abs(velocidad(f) - base * 1.10) < 1e-9, "a los %g s sin que te vean vuelve el +10 %%" % TL.FANTASMA_MEMORIA_DETECCION)
TL.marcar_agresor(f, slime)
comprobar(f.t_detectado > 0, "si te atacan cuentas como detectado")

print()
if fallos:
    print("RESULTADO: %d FALLOS" % len(fallos))
    sys.exit(1)
print("RESULTADO: TODO OK")
