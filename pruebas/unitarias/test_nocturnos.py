# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Notas futuras del 07/12/2026: poblacion de dia y de noche, Slime umbrio (Penumbra), Espiritu
# maligno y Pluma de cuervo
import collections
import os
import random
import sys
import pygame
pygame.init(); pygame.display.set_mode((1, 1))
from juego.criaturas import fauna as F
from juego.criaturas import monstruos as M
from juego.equipo import habilidades as H
from juego.equipo import herramientas as T
from juego.equipo import talismanes as TL
from juego.nucleo import iluminacion as LUZ
from juego.nucleo import mundo
from juego.nucleo.limite_mundo import LIMITE
from juego.npc import vendedores as V
from juego.personajes import tumba as TU
from juego.personajes.personaje import Personaje
from juego.terreno import mapa
from juego.terreno.spawn import Casa

random.seed(5)
DT = 1 / 60
fallos = []


def comprobar(c, m):
    print(("OK   " if c else "FALLO"), m)
    if not c:
        fallos.append(m)


def jugador(x=0, y=0, vida=5000):
    j = Personaje("T", x, y, 1, 1, vida, 2, 100, 0, (0, 0, 255), [], T.crear_herramienta("Espada Ligera"), 0)
    j.vida = vida
    return j


def contar(f):
    return collections.Counter(type(m).__name__ for m in f.monstruos.vivos)


charcos, veg, rocas = mapa.construir(mapa.leer("principal"))
rocas.extend(Casa(mundo.CENTRO_MUNDO).paredes)
VACIA = pygame.Rect(-50000, -50000, 10, 10)          # vista fuera del mundo: nada esta "a la vista"

# ---------- Poblacion de dia y de noche ----------
f = F.SistemaFauna(LIMITE, veg, charcos, rocas, 15)
sm = f.monstruos
comprobar(sm.tope(40) == 30 and sm.tope(5) == 4 and sm.tope(3) == 2 and sm.tope(1) == 1, "de dia: 75 % (los de tope 1 no cambian)")
f.noche = True
comprobar(sm.tope(40) == 60 and sm.tope(5) == 8 and sm.tope(4) == 6 and sm.tope(1) == 1, "de noche: 150 %")
f.noche = False
dia = contar(f)
comprobar(dia["SlimePequeno"] == 30 and dia["TigreBlanco"] == 2 and len(sm.cabanas) == 4 and len(sm.ogros) == 3
          and dia["Dragon"] == 0 and not dia["SlimeUmbrio"], "nivel 15 de dia: 30 slimes, 2 tigres, 4 cabañas, 3 grupos de ogros")
sm.actualizar(DT, jugador(-40000, -40000), VACIA, [])
f.noche = True
sm.actualizar(DT, jugador(-40000, -40000), VACIA, [])
noche = contar(f)
comprobar(noche["SlimeUmbrio"] == 40 and noche["EspirituMaligno"] == 40, "al anochecer salen 40 slimes umbrios y 40 espiritus malignos")
comprobar(noche["SlimePequeno"] == 60 and noche["TigreBlanco"] == 4 and len(sm.cabanas) == 8 and len(sm.ogros) == 6,
          "de noche: 60 slimes, 4 tigres, 8 cabañas y 6 grupos de ogros (%s)" % dict(noche))
umbrio = next(m for m in sm.vivos if isinstance(m, M.SlimeUmbrio))
umbrio.vida, umbrio.vivo = 0, False
f.tomar_xp()
sm.actualizar(DT, jugador(-40000, -40000), VACIA, [])
comprobar(contar(f)["SlimeUmbrio"] == 39, "el umbrio que muere no vuelve en la misma noche")
f.noche = False
sm.actualizar(DT, jugador(-40000, -40000), VACIA, [])
manana = contar(f)
comprobar(not manana["SlimeUmbrio"] and not manana["EspirituMaligno"], "al amanecer desaparecen los nocturnos")
comprobar(manana["SlimePequeno"] == 30 and len(sm.cabanas) == 4 and len(sm.ogros) == 3,
          "al amanecer sobran y se van (fuera de la vista): 30 slimes, 4 cabañas, 3 grupos (%s)" % dict(manana))
vista = pygame.Rect(0, 0, 2000, 1500)
f.noche = True; sm.actualizar(DT, jugador(-40000, -40000), VACIA, [])
visto = next(m for m in sm.vivos if type(m) is M.TigreBlanco)
vista.center = visto.posicion
f.noche = False
for _ in range(3):
    sm.actualizar(1.0, jugador(-40000, -40000), vista, [])
comprobar(visto in sm.vivos, "lo que esta a la vista no desaparece por sobrar")

# ---------- Slime umbrio y Penumbra ----------
CAMPO = pygame.Vector2(LIMITE.centro) + (0, 3000)


def escenario(clase, distancia=60):
    s = F.SistemaFauna(LIMITE, veg, [], [])
    for lista in ("venados", "jabalies", "zorros", "lobos_solitarios", "osos", "conejos", "madrigueras", "manadas", "_zonas_madriguera"):
        setattr(s, lista, [])
    s.noche = True                                  # de dia los nocturnos desaparecen
    j = jugador(*CAMPO)
    j.aplicar_empuje = lambda *a: None              # quieto: sus golpes no lo alejan
    m = clase(*(CAMPO + (distancia, 0)))
    s.monstruos.vivos.append(m)
    return s, j, m


def pasar(s, j, segundos, hasta=None, combatientes=()):
    v = pygame.Rect(0, 0, 2000, 1500); v.center = j.posicion
    for _ in range(int(segundos / DT)):
        s.actualizar(DT, j, v, (), combatientes)
        j.t_invulnerable = max(0.0, j.t_invulnerable - DT)
        if hasta is not None and hasta():
            return True
    return False


s, j, m = escenario(M.SlimeUmbrio, 20)
pasar(s, j, 3, lambda: j.vida < 5000)
comprobar(5000 - j.vida == 20, "el slime umbrio pega 20 (magico)")
m.recibir_dano(999)
comprobar(s.tomar_xp() == 3.5 and s.tomar_monedas() == 5 and s.tomar_penumbra() == 10.0 and not s.monstruos.vivos,
          "muere sin dividirse: 3.5 XP, 5 monedas y 10 s de Penumbra")
s, j, m = escenario(M.SlimeUmbrio, 400)
m.ultimo_golpe_npc, m.ultimo_golpe_por = True, jugador()
m.recibir_dano(999); s.tomar_xp()
comprobar(s.tomar_penumbra() == 0.0, "si lo mata un NPC no hay Penumbra para el jugador")
j = jugador(); j.luz_anillo = (200, 0.8)
comprobar(LUZ.oscuridad_con_penumbra(0.5, j) == 0.5 and LUZ.luces_visibles(j, [], None)[0][2] == 0.8, "sin Penumbra: todo igual")
j.penumbra = 10.0
comprobar(LUZ.oscuridad_con_penumbra(0.5, j) == 1.0 and LUZ.oscuridad_con_penumbra(0.2, j) == 0.4
          and LUZ.luces_visibles(j, [], None)[0][2] == 0.4, "con Penumbra: noche x2 (50 % -> negro) y anillo luminoso a la mitad")
j.actualizar_talismanes(4.0)
comprobar(j.penumbra == 6.0, "la Penumbra se descuenta")
comprobar("penumbra" in TU.CAMPOS_TRANSITORIOS, "la tumba no devuelve la Penumbra")

# ---------- Espiritu maligno ----------
s, j, m = escenario(M.EspirituMaligno, 150)
elfo = jugador(*(CAMPO + (100, 0))); elfo.raza = "Elfos"
pasar(s, j, 0.5, combatientes=[elfo])
comprobar(m.alertado and m.estado == "ataca" and m._cd_terror > 0, "ve al jugador (humano) a 200 px")
comprobar(not M.es_humano(elfo) and M.es_humano(j), "solo cuentan los humanos (el jugador y los NPC humanos)")
s, j, m = escenario(M.EspirituMaligno, 150)
elfo = jugador(*(CAMPO + (150, 40))); elfo.raza = "Elfos"
j.posicion += (-3000, 0)
pasar(s, j, 3, combatientes=[elfo])
comprobar(not m.alertado and elfo.vida == 5000, "no ataca a un elfo")
s, j, m = escenario(M.EspirituMaligno, 20)
m._cd_terror = 999
golpes = []
for _ in range(int(3.5 / DT)):
    v0 = j.vida
    pasar(s, j, DT)
    if j.vida < v0:
        golpes.append(round(v0 - j.vida, 2))
comprobar(golpes == [20, 20, 20] and m.invisible, "3 golpes de 20 y se vuelve invisible (%s)" % golpes)
comprobar(m not in s.monstruos.cerca(pygame.Rect(m.posicion - (50, 50), (100, 100))), "invisible: nadie lo ve ni lo toca")
m.vida, resta = 30, m._t_invisible
pasar(s, j, resta - 0.2)
comprobar(m.invisible and abs(m.vida - (30 + resta - 0.2)) < 0.1 and j.vida == 4940,
          "invisible no ataca y se cura 1 por segundo (%.2f en %.2f s)" % (m.vida - 30, resta - 0.2))
pasar(s, j, 1.5)
comprobar(not m.invisible and j.vida < 4940, "a los 6 s vuelve a atacar")
s, j, m = escenario(M.EspirituMaligno, 60)
m._cd_terror = 0
comprobar(pasar(s, j, 1, lambda: j.huida is not None) and abs(j.huida.restante - 2.0) < 0.1 and j.controlado,
          "Terror: el jugador huye 2 s (y no puede atacar)")
comprobar(m._cd_terror > 11, "Terror cada 12 s")
s, j, m = escenario(M.EspirituMaligno, 60)
pasar(s, j, DT * 2)
m.vida = 5
pasar(s, j, DT * 2)
comprobar(m.vivo and m.vida == 60 and m.escudo_magico == 20 and (m.posicion - j.posicion).length() > 1500 and s.monstruos.terrores,
          "bajo el 10 %: Terror y reaparece lejos con toda la vida")
m.posicion = j.posicion + (60, 0); m.vida = 5; pasar(s, j, DT * 2)
comprobar(m.vivo and m.vida == 60 and (m.posicion - j.posicion).length() > 1500, "y lo hace siempre")
m.recibir_dano(999)
comprobar(not m.vivo and s.tomar_xp() == 10 and s.tomar_monedas() == 10, "un golpe que lo mata de una vez: 10 XP y 10 monedas")
s, j, m = escenario(M.EspirituMaligno, 100)
m._cd_terror = 999
pasar(s, j, 0.5)
comprobar(not m._persigue, "al principio va a 30 px/s")
for _ in range(int(2.5 / DT)):
    j.posicion += (-50 * DT, 0)
    pasar(s, j, DT)
comprobar(m._persigue, "si te alejas 2 s te persigue a 80 px/s")
p0 = pygame.Vector2(m.posicion); pasar(s, j, 0.5)
comprobar(abs((m.posicion - p0).length() - 40) < 3, "persecucion: 80 px/s (%.1f px en 0.5 s)" % (m.posicion - p0).length())
lobo = H.Lobo(0, 0, 50, 5, 10); conejo = H.Conejo(0, 0, 50, 5, 10)
comprobar(not lobo.puede_atacar(m) and conejo.puede_atacar(m) and lobo.puede_atacar(M.SlimeUmbrio(0, 0)),
          "los lobos invocados no lo atacan; el resto de invocaciones si")
lobo.posicion = pygame.Vector2(m.posicion) + (5, 0); v0 = m.vida
for _ in range(60):
    lobo.actualizar(DT, j, m)
comprobar(m.vida == v0 and not lobo.modo_combate, "un lobo con la orden de atacarlo vuelve contigo")

# ---------- Pluma de cuervo ----------
col = TL.ColeccionTalismanes()
comprobar([col.agregar_pluma(), col.agregar_pluma(), col.agregar_pluma()] == ["nuevo", "mas", "maximo"] and col.plumas == 2,
          "se acumulan hasta 2 plumas")
comprobar(col.usar_pluma() and col.plumas == 1, "usarla gasta una")
j = jugador(); j.monedas = 1000
vend = V.Vendedor.__new__(V.Vendedor)
comprobar(not vend.comprar_pluma(j)[1] and j.monedas == 1000 - V.PRECIO_PLUMA and j.talismanes.plumas == 1, "el vendedor la vende")
vend.comprar_pluma(j)
comprobar(vend.comprar_pluma(j)[1] and j.talismanes.plumas == 2, "no deja tener mas de 2")
pobre = jugador(); pobre.monedas = 5
comprobar(vend.comprar_pluma(pobre)[1] and pobre.talismanes.plumas == 0, "sin monedas no se compra")
# Al romper la tumba se conservan las plumas de ahora (no las de cuando moriste)
muerto = jugador(); muerto.talismanes.plumas = 2
estado = TU.guardar_estado(muerto)
nueva = jugador(); nueva.talismanes.plumas = 1
TU.restaurar_estado(nueva, estado)
comprobar(nueva.talismanes.plumas == 1, "al recuperar la tumba las plumas son las de ahora")
# Cuervo: va a la tumba cercana y la trae
vista = pygame.Rect(0, 0, 2000, 1400); vista.center = (0, 0)
t = TU.Tumba((400, 0), {})
cuervo = TU.CuervoTumba((0, 0), t)
pasos = 0
while not cuervo.terminado and pasos < 600:
    cuervo.actualizar(DT, vista); pasos += 1
comprobar(cuervo.terminado and t.posicion == (0, 0) and pasos < 60, "cuervo: trae la tumba cercana en menos de 1 s (%d fotogramas)" % pasos)
t = TU.Tumba((9000, 0), {})
cuervo = TU.CuervoTumba((0, 0), t)
pasos = vuelta = 0
while not cuervo.terminado and pasos < 1200:
    cuervo.actualizar(DT, vista); pasos += 1
    if cuervo.volviendo and not vuelta:
        vuelta = pasos
comprobar(cuervo.terminado and t.posicion == (0, 0), "cuervo: trae la tumba lejana")
comprobar(abs(vuelta * DT - (1000 / TU.CUERVO_VEL + TU.CUERVO_FUERA)) < 0.1,
          "vuelve 1 s despues de salir de la pantalla (%.2f s)" % (vuelta * DT))

# Captura para mirarlos
lienzo = pygame.Surface((260, 90)); lienzo.fill((30, 36, 50))
M.SlimeUmbrio(40, 45).dibujar(lienzo, (0, 0))
M.EspirituMaligno(110, 40).dibujar(lienzo, (0, 0))
c = TU.CuervoTumba((180, 40), t); c.volviendo = True; c.dibujar(lienzo, (0, 0))
TL.dibujar_pluma(lienzo, (235, 45), 16)
pygame.image.save(pygame.transform.scale_by(lienzo, 3), os.path.join(sys.argv[2], "nocturnos.png"))

print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
sys.exit(1 if fallos else 0)
