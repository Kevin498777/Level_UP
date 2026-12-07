# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Fauna alta (Fase F): demonios, dragon y golem del infinito
import os
import random
import sys
import pygame
pygame.init(); pygame.display.set_mode((1, 1))
from juego.criaturas import fauna as F
from juego.equipo import habilidades as H
from juego.equipo import herramientas as T
from juego.terreno import mapa
from juego.criaturas import monstruos as M
from juego.nucleo import mundo
from juego.terreno.diseno_mapa import DISENOS
from juego.nucleo.limite_mundo import LIMITE
from juego.personajes.personaje import Personaje
from juego.terreno.spawn import Casa

random.seed(5)
DT = 1 / 60
VIDA = 5000
fallos = []


def comprobar(c, m):
    print(("OK   " if c else "FALLO"), m)
    if not c:
        fallos.append(m)


charcos, veg, rocas = mapa.construir(mapa.leer("principal"))
rocas.extend(Casa(mundo.CENTRO_MUNDO).paredes)
CENTRO = pygame.Vector2(LIMITE.centro)
NV30 = (M.DemonioBajo, M.Dragon, M.Golem)
TODOS = NV30 + (M.DemonioSuperior,)

# ---------- aparicion ----------
f = F.SistemaFauna(LIMITE, veg, charcos, rocas, 29)


def cuantos():
    return [sum(type(m) is c for m in f.monstruos.vivos) for c in TODOS]


comprobar(cuantos() == [0, 0, 0, 0], "nivel 29: ninguno")
f.subir_nivel(30); comprobar(cuantos() == [1, 1, 1, 0], "nivel 30: un demonio, un dragon y un golem")
f.subir_nivel(35); comprobar(cuantos() == [1, 1, 1, 1], "nivel 35: el demonio superior")
vivos = [m for m in f.monstruos.vivos if type(m) in TODOS]
comprobar(all((m.posicion - CENTRO).length() >= 3000 for m in vivos), "ninguno a menos de 3000 px de la casa")
montana = DISENOS["principal"].rect_absoluto(LIMITE, DISENOS["principal"].MONTANA_OESTE)
comprobar(all(0 <= m.posicion.x - montana.right <= M.CERCA_MONTANA for m in vivos if type(m) in (M.Dragon, M.Golem)),
          "dragon y golem junto a la Gran Montaña Antigua")

# ---------- duelos en un sitio vacio ----------
CAMPO = CENTRO + (0, 3000)


def escenario(clase, distancia=60, recargas=None):
    """Solo con las habilidades de 'recargas' (las demas no se lanzan)."""
    s = F.SistemaFauna(LIMITE, veg, [], [])
    for lista in ("venados", "jabalies", "zorros", "lobos_solitarios", "osos", "conejos", "madrigueras", "manadas", "_zonas_madriguera"):
        setattr(s, lista, [])
    j = Personaje("T", CAMPO.x, CAMPO.y, 1, 1, VIDA, 2, 100, 0, (0, 0, 255), [H.Cortar()], T.crear_herramienta("Espada Ligera"), 0)
    m = clase(CAMPO.x + distancia, CAMPO.y)
    m._recargas = {k: (recargas or {}).get(k, 9999) for k in m._recargas}
    s.monstruos.vivos.append(m)
    return s, j, m


def pasar(s, j, segundos, hasta=None):
    v = pygame.Rect(0, 0, 2000, 1500); v.center = j.posicion
    for _ in range(round(segundos / DT)):
        s.actualizar(DT, j, v)
        j.actualizar_invulnerabilidad(DT); j.actualizar_maldad(DT); j.actualizar_estados(DT)
        if hasta is not None and hasta():
            return True
    return False


# Demonio de rango bajo
s, j, m = escenario(M.DemonioBajo, 200, {"palabra": 0})
m.vida = 100; pasar(s, j, 0.5); comprobar(abs(m.vida - 100.5) < 0.05, "demonio: regenera 1 de vida/s")
vistas = set(); m.vida = 100
for _ in range(40):
    m._recargas["palabra"] = 0; antes = m.vida; m.palabra(s.monstruos)
    e = m.palabras.emisiones.pop(); vistas.add(e.palabra["clave"])
    if e.palabra["vida"] != antes - m.vida and m.vida > 1: fallos.append("coste de " + e.palabra["clave"])
    m.vida = 100
comprobar(vistas == {"huye", "sal_volado", "no_te_muevas", "duerme", "explota"}, "todas las palabras menos Muere, y paga su vida")
for clave, estado in (("huye", "huida"), ("no_te_muevas", "inmovilizado"), ("duerme", "dormido")):
    s, j, m = escenario(M.DemonioBajo, 150)
    palabra = next(p for p in H.OndaSonora.PALABRAS if p["clave"] == clave)
    m.palabras.emisiones.append(H.EmisionSonora(m.palabras, m.posicion, False, palabra, m))
    comprobar(pasar(s, j, 2, lambda: getattr(j, estado) is not None), "palabra %s" % palabra["nombre"])
comprobar(VIDA - j.vida == 12, "su anillo hace 12 (%s)" % (VIDA - j.vida))

# Demonio superior
s, j, m = escenario(M.DemonioSuperior, 40)
m.palabra(s.monstruos); comprobar(m.vida == m.vida_max, "el superior no paga vida")
m.palabras.emisiones = []
comprobar(pasar(s, j, 2, lambda: j.vida < VIDA) and j.vida == VIDA - 15 and j.corrosion is not None, "golpea 15 y corroe")
pasar(s, j, 4.2); comprobar(abs(j.maldad - 0.02) < 0.001, "Maldad: 1 %% cada 2 s (%s)" % j.maldad)
j.maldad = 0.29; pasar(s, j, 6); comprobar(j.maldad == 0.30 and j.vida <= VIDA * 0.7, "con tope del 30 % (tambien de la vida)")
arma = j.herramienta; con = arma.calcular_dano(j); j.maldad = 0.0
comprobar(abs(con / arma.calcular_dano(j) - 0.7) < 0.01, "y del daño del arma")
j.maldad = 0.02; m.posicion.update(CAMPO + (5000, 0)); s.monstruos.vivos = []
pasar(s, j, 4.2); comprobar(j.maldad == 0, "fuera del radio se recupera")
s, j, m = escenario(M.DemonioSuperior, 250); j.vida = VIDA * 0.04; pasar(s, j, 0.1)
comprobar(j.vida == 0, "aniquila por debajo del 5 % de vida")
s, j, m = escenario(M.DemonioSuperior, 40, {"espectro": 0})
pasar(s, j, 0.05); comprobar(m._t_espectro > 19 and not m.apuntable and m in s.monstruos.cerca(pygame.Rect(m.posicion, (9, 9)).inflate(9, 9)),
                             "Espectro: 20 s casi invisible, pero se le puede golpear")
comprobar(pasar(s, j, 2, lambda: j.vida < VIDA) and j.vida == VIDA - 30, "Emboscada: el primer golpe hace el doble")
v = j.vida; pasar(s, j, 3, lambda: j.vida <= v - 12); comprobar(abs(v - j.vida - 15) < 3, "los siguientes, normal (%.1f)" % (v - j.vida))

# Dragon
s, j, m = escenario(M.Dragon, 200, {"rugido": 0}); comprobar(pasar(s, j, 3, lambda: j.ralentizacion == 0.5) and j.vida == VIDA, "Rugido ancestral: -50 % sin daño")
s, j, m = escenario(M.Dragon, 150, {"alas": 0})
comprobar(pasar(s, j, 3, lambda: j.vida < VIDA) and j.vida == VIDA - 8 and j.empuje.x < -100, "Alas de dragon: 8 y te empujan")
s, j, m = escenario(M.Dragon, 250, {"estrella_ignea": 0}); comprobar(pasar(s, j, 3, lambda: j.vida < VIDA) and abs(VIDA - j.vida - 19.6) < 1, "Aliento de fuego")
s, j, m = escenario(M.Dragon, 60); pasar(s, j, 10.1); comprobar(m.escudo == 30, "Escamas: +15 de escudo")
pasar(s, j, 10.1); comprobar(m.escudo == 30 == m.escudo_magico, "hasta 30")
s, j, m = escenario(M.Dragon, 60); m.recibir_dano(9999); v = j.vida; pasar(s, j, 1.4)
comprobar(j.vida == v and len(s.monstruos.impactos) == 1, "Cataclismo: avisa 1.5 s")
pasar(s, j, 0.2); comprobar(v - j.vida == 50, "y hace 50"); pasar(s, j, 1); comprobar(not s.monstruos.impactos, "y se acaba")

# Golem
s, j, m = escenario(M.Golem, 80)
m.escudo = m.escudo_magico = 0; m.recibir_dano(10); comprobar(abs(m.vida_max - m.vida - 8) < 0.01, "Piel de granito: -20 %")
m._t_granito = 0; m.vida = m.vida_max; m.recibir_dano(10, "magico"); comprobar(abs(m.vida_max - m.vida - 7) < 0.01, "-30 % de daño magico")
m.vida = m.vida_max / 2; pasar(s, j, 0.05); comprobar(abs(m.DANO - 23.4) < 0.1, "Coloso: +30 % a media vida")
s, j, m = escenario(M.Golem, 80, {"puno": 0}); pasar(s, j, 1.9); comprobar(j.vida == VIDA and abs(m.posicion.x - CAMPO.x - 80) < 1, "Puño: 2 s quieto")
pasar(s, j, 0.2); comprobar(VIDA - j.vida >= 35, "y golpea 35")
s, j, m = escenario(M.Golem, 80, {"puno": 0}); pasar(s, j, 1); m.recibir_dano(9999); pasar(s, j, 2); comprobar(j.vida == VIDA, "si muere antes, no golpea")
s, j, m = escenario(M.Golem, 80, {"fortaleza": 0}); m.escudo = 10; pasar(s, j, 0.1)
comprobar(m.escudo == 30 and m.escudo_magico == 60 and m.ESCUDO == 60, "Fortaleza: el doble de escudo, con un minimo")
m._recargas["nucleo"] = 0; m.vida = 50; pasar(s, j, 0.1); comprobar(m.escudo_magico == 240, "Nucleo: x4")
pasar(s, j, 5); comprobar(69 < m.vida < 71 and m.ESCUDO == 60 and m.escudo_magico <= 60, "cura 20 en 5 s y se acaba (%.1f)" % m.vida)
pasar(s, j, 26); comprobar(m.ESCUDO == 30 and m.escudo <= 30, "la Fortaleza tambien")
H.aplicar_quemadura(m, 1, 6.0); H.aplicar_veneno(m, 10, 10.0); pasar(s, j, 3.2); comprobar(m.quemadura is None, "Gigante indomable: la mitad de tiempo")
pasar(s, j, 2); comprobar(m.veneno is None, "tambien el veneno")
s, j, m = escenario(M.Golem, 100); m.alertado = True; m.vida = 12; pasar(s, j, 0.1)
comprobar(len(s.monstruos.impactos) == 1 and s.monstruos.impactos[0].meteoro, "Juicio terrenal con menos del 10 % de vida")
s.monstruos.vivos = []; pasar(s, j, 4.7); comprobar(j.vida == VIDA, "5 s para alejarse"); pasar(s, j, 0.4); comprobar(VIDA - j.vida == 120, "60 fisico y 60 magico")

# Todos a la vez, con su dibujo
s, j, m = escenario(M.DemonioBajo, 150)
for i, c in enumerate(TODOS[1:]): s.monstruos.vivos.append(c(CAMPO.x + 120 * (i - 1), CAMPO.y + 180))
vista = pygame.Rect(0, 0, 1000, 700); vista.center = CAMPO
pantalla = pygame.Surface(vista.size)
for i in range(60):
    pasar(s, j, 0.5); s.monstruos.dibujar(pantalla, vista, vista.topleft)
    if i == 3:
        pantalla.fill((86, 140, 74)); s.monstruos.dibujar(pantalla, vista, vista.topleft); pygame.image.save(pantalla, os.path.join(sys.argv[2], "pelea_alta.png"))
comprobar(j.vida < VIDA, "todos pelean y se dibujan 30 s sin fallar")

# Captura de todos para mirarlos
lienzo = pygame.Surface((760, 420)); lienzo.fill((86, 140, 74))
superior = M.DemonioSuperior(330, 310); fuerte = M.Golem(660, 65); fuerte._t_fortaleza = fuerte._t_nucleo = 1
fantasma = M.DemonioSuperior(60, 310); fantasma._t_espectro = 5
superior.dibujar_efectos(lienzo, (0, 180))
for m in (M.DemonioBajo(60, 65), M.DemonioSuperior(190, 65), M.Dragon(340, 65), M.Golem(520, 65), fuerte, fantasma):
    m.dibujar(lienzo, (0, 0))
meteoro = M.Impacto(M.Golem(600, 290), *M.Golem.JUICIO, meteoro=True); meteoro.restante = 1.0; meteoro.radio = 100; meteoro.dibujar(lienzo, (0, 0))
pygame.image.save(lienzo, os.path.join(sys.argv[2], "fauna_alta.png"))

print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
sys.exit(1 if fallos else 0)
