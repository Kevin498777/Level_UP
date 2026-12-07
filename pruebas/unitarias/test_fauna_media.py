# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Fauna media (Fase E): ogros, tigre blanco, minotauros y espiritus elementales
import collections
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
fallos = []


def comprobar(c, m):
    print(("OK   " if c else "FALLO"), m)
    if not c:
        fallos.append(m)


def jugador(x=0, y=0):
    j = Personaje("T", x, y, 1, 1, 5000, 2, 100, 0, (0, 0, 255), [H.CargaDeFuego(), H.Destello(), H.Cortar()],
                  T.crear_herramienta("Espada Ligera"), 0)
    j.vida = 5000
    return j


charcos, veg, rocas = mapa.construir(mapa.leer("principal"))
rocas.extend(Casa(mundo.CENTRO_MUNDO).paredes)
CENTRO = pygame.Vector2(LIMITE.centro)


def contar(f):
    return collections.Counter(type(m).__name__ for m in f.monstruos.vivos)


def de(f, clase):
    return [m for m in f.monstruos.vivos if type(m) is clase]


# ---------- aparicion ----------
ESPIRITUS = (M.EspirituFuego, M.EspirituViento, M.EspirituAgua, M.EspirituTierra)
f = F.SistemaFauna(LIMITE, veg, charcos, rocas, 11)
comprobar(not f.monstruos.ogros and not any(contar(f)[c.__name__] for c in ESPIRITUS + (M.TigreBlanco, M.Minotauro)),
          "nivel 11: nada de la Fase E")
f.subir_nivel(12)
c = contar(f)
comprobar(len(f.monstruos.ogros) == 3 and c["Ogro"] == 9 and c["LoboMascota"] == 9 and not c["OgroGeneral"],
          "nivel 12 (de dia, 75 %): 3 grupos de 3 ogros, cada uno con su lobo")
comprobar(c["TigreBlanco"] == 2 and not c["Minotauro"] and all(c[e.__name__] == 1 for e in ESPIRITUS),
          "nivel 12 (de dia): 2 tigres y un espiritu de cada tipo (%s)" % dict(c))
f.subir_nivel(15)
c = contar(f)
comprobar(c["Ogro"] == 6 and c["OgroGeneral"] == 3 and c["Minotauro"] == 4, "nivel 15 (de dia): el tercer ogro es General; 4 minotauros")
nuevos = [m for m in f.monstruos.vivos if type(m) in ESPIRITUS + (M.TigreBlanco, M.Minotauro)] + f.monstruos.ogros
comprobar(all((m.posicion - CENTRO).length() >= 3000 for m in nuevos), "ninguno a menos de 3000 px de la casa")
d = DISENOS["principal"]
sur = [d.rect_absoluto(LIMITE, r) for r in d.BOSQUE_SUR]
comprobar(all(any(r.collidepoint(m.posicion) for r in sur) for e in ESPIRITUS[:2] for m in de(f, e)), "fuego y viento en el bosque de los elfos")
agua = de(f, M.EspirituAgua)[0]
comprobar(agua.lago.contiene(agua.posicion), "el del agua, en un lago")
montana = d.rect_absoluto(LIMITE, d.MONTANA_OESTE)
comprobar(all(0 <= m.posicion.x - montana.right <= M.CERCA_MONTANA for m in de(f, M.Minotauro)), "minotauros junto a la Gran Montaña Antigua")

# ---------- duelos en un sitio vacio ----------
CAMPO = CENTRO + (0, 3000)


def escenario(clase=None, distancia=60):
    s = F.SistemaFauna(LIMITE, veg, [], [])
    for lista in ("venados", "jabalies", "zorros", "lobos_solitarios", "osos", "conejos", "madrigueras", "manadas", "_zonas_madriguera"):
        setattr(s, lista, [])
    j, m = jugador(*CAMPO), None
    if clase is not None:
        m = clase(CAMPO.x + distancia, CAMPO.y)
        s.monstruos.vivos.append(m)
    return s, j, m


def pasar(s, j, segundos, hasta=None):
    v = pygame.Rect(0, 0, 2000, 1500); v.center = j.posicion
    for _ in range(round(segundos / DT)):
        s.actualizar(DT, j, v)
        j.actualizar_invulnerabilidad(DT); j.actualizar_bloqueos(DT)
        if hasta is not None and hasta():
            return True
    return False


# Ogros
def con_ogros(nivel, distancia=250):
    s, j, _ = escenario()
    g = M.GrupoOgros((CAMPO.x + distancia, CAMPO.y)); s.monstruos.ogros.append(g); s.monstruos.vivos += g.poblar(nivel)
    return s, j, g


s, j, g = con_ogros(15, 90)
general = next(m for m in g.miembros if type(m) is M.OgroGeneral)
pasar(s, j, 4)
comprobar(j.vida < 5000 and general.estado == "deambula" and any(type(m) is M.Ogro and m.estado == "ataca" for m in g.miembros),
          "atacan los ogros y sus lobos; el General espera")
next(m for m in g.miembros if type(m) is M.Ogro).recibir_dano(999); pasar(s, j, 0.1)
comprobar(general.estado == "ataca", "muere un ogro: ataca el General")
s, j, g = con_ogros(15, 90)
general = next(m for m in g.miembros if type(m) is M.OgroGeneral)
general.recibir_dano(10); pasar(s, j, 0.1)
comprobar(general.estado == "ataca" and all(m.alertado for m in g.miembros), "si le golpean se defiende (y se alerta el grupo)")
for clase, dano in ((M.Ogro, 12), (M.OgroGeneral, 16)):
    s, j, g = con_ogros(15, 40)
    m = next(m for m in g.miembros if type(m) is clase)
    if clase is M.OgroGeneral: m.provocado = True
    s.monstruos.vivos = [m]; m.posicion.update(CAMPO + (40, 0)); pasar(s, j, 4, lambda: j.vida < 5000)
    comprobar(5000 - j.vida == dano, "%s golpea %d (%s)" % (clase.__name__, dano, 5000 - j.vida))
comprobar(m.arma.golpeando, "el General hace girar su hacha")
for m in g.miembros: m.vida, m.vivo = 0, False
s.monstruos.vivos = []; s.monstruos.nivel = 15; s.monstruos._t_reaparicion = {k: -1e9 for k in M.ESPECIES}
lejos = jugador(*(CAMPO + (6000, 0)))
pasar(s, lejos, 179); comprobar(not s.monstruos.vivos, "el grupo no vuelve antes de 3 min")
pasar(s, lejos, 2); comprobar(len(s.monstruos.vivos) == 6 and s.monstruos.ogros[0] is not g, "a los 3 min hay otro en otro bosque")

# Tigre blanco
s, j, m = escenario(M.TigreBlanco, 150)
comprobar(pasar(s, j, 3, lambda: contar(s)["ClonTigre"] == 2), "Ilusion: 2 clones")
clon = de(s, M.ClonTigre)[0]
comprobar((clon.vida_max, clon.DANO, clon.xp, clon.tirar_monedas()) == (30, 3.5, 0, 0), "clones con el 25 % y sin recompensa")
pasar(s, j, 9.5); comprobar(contar(s)["ClonTigre"] == 2, "duran 10 s")
pasar(s, j, 1); comprobar(contar(s)["ClonTigre"] == 0, "y desaparecen")
comprobar("4" in j.bloqueos and j.ralentizacion == 0.2, "Rugido intimidante: bloquea la [4] y ralentiza un 20 %")
hab = j.habilidades[2]; j.energia = 100
j.pulsar_habilidad(hab); comprobar(hab.estado == "LISTA" and not hab.cuchillas, "la [4] no se puede usar")
otra = j.habilidades[1]; j.pulsar_habilidad(otra); comprobar(otra.estado == "ACTIVA", "la [3] si")
for _ in range(601): j.actualizar_bloqueos(DT)
j.pulsar_habilidad(hab); comprobar(bool(hab.cuchillas), "a los 10 s vuelve")
pasar(s, j, 20, lambda: contar(s)["ClonTigre"] == 2); m.recibir_dano(9999)
xp = s.tomar_xp(); pasar(s, j, 0.1); xp += s.tomar_xp()
comprobar(xp == 50 and not s.monstruos.vivos and s.tomar_monedas() == 60, "al morir (50 XP, 60 monedas) desaparecen sus clones")

# Minotauro
s, j, m = escenario(M.Minotauro, 60)
comprobar(pasar(s, j, 3, lambda: j.vida < 5000) and j.vida == 4986, "el minotauro golpea 14")
comprobar(pasar(s, j, 8, lambda: any(r.dano == 10 for r in s.rugidos)), "Rugido feroz de 10")
m.vida = 59; pasar(s, j, 0.1)
comprobar(m.taurus and m.DANO == 18 and m.VEL == 100 and M.Minotauro.DANO == 14, "Taurus bajo la mitad de vida")

# Espiritus: neutrales
for clase in ESPIRITUS:
    s, j, m = escenario(clase, 60); pasar(s, j, 3)
    comprobar(j.vida == 5000 and m.estado == "deambula", "%s no ataca primero" % clase.__name__)
s, j, m = escenario(M.EspirituFuego, 200); m.recibir_dano(1)
m._recargas = {"estrella_ignea": 99, "carga_de_fuego": 0, "paso_0": 99}
comprobar(pasar(s, j, 4, lambda: j.vida < 5000) and abs(5000 - j.vida - 15.6) < 1 and j.quemadura is not None, "Carga de Fuego nv20: 15.6 y quemadura (%.1f)" % (5000 - j.vida))
s, j, m = escenario(M.EspirituFuego, 250); m.recibir_dano(1)
m._recargas = {"estrella_ignea": 0, "carga_de_fuego": 99, "paso_0": 99}
comprobar(pasar(s, j, 6, lambda: j.vida < 5000) and abs(5000 - j.vida - 31.4) < 1, "Estrella Ignea nv30 (%.1f)" % (5000 - j.vida))
v0 = j.vida; pasar(s, j, 0.6); comprobar(v0 - j.vida > 8 and m.estrella.zonas_fuego, "y explota (%.1f)" % (v0 - j.vida))
m._recargas = {"estrella_ignea": 99, "carga_de_fuego": 99, "paso_0": 0}; m.posicion.update(CAMPO + (250, 0)); pasar(s, j, 0.1)
comprobar(m.invisible and m not in s.animales_con_vida(pygame.Rect(m.posicion, (9, 9))), "Paso 0: invisible")
comprobar(pasar(s, j, 8, lambda: not m.invisible), "hasta que ataca")

s, j, m = escenario(M.EspirituViento, 200); m.recibir_dano(1); j.escudo_magico = 50
m._recargas = {"desmantelar": 99, "cortar": 0, "destello": 99}
comprobar(pasar(s, j, 2, lambda: j.vida < 5000) and j.escudo_magico == 0 and j.anulacion_escudo_magico > 0, "Cortar daña y anula el escudo magico")
s.monstruos.proyectiles = []; m._recargas["desmantelar"] = 0; m.posicion.update(CAMPO + (200, 0))
comprobar(pasar(s, j, 2, lambda: len(s.monstruos.proyectiles) == 3), "Desmantelar: 3 cuchillas")
m._recargas.update(desmantelar=99, destello=0); pasar(s, j, 0.1); comprobar(abs(m.VEL - 190) < 0.1, "Destello: +90 %% (%.0f)" % m.VEL)
pasar(s, j, 18.1); comprobar(m.VEL == 100 and 13 < m._recargas["destello"] < 15.1, "18 s y despues su recarga")
s, j, m = escenario(M.EspirituViento, 200); m.recibir_dano(1); m._recargas = {"desmantelar": 99, "cortar": 0, "destello": 99}
muro = type("Roca", (), {"rect": pygame.Rect(CAMPO.x + 60, CAMPO.y - 40, 30, 80)})(); s._rocas_mundo = [muro]
pasar(s, j, 1.2); comprobar(j.vida == 5000 and s._rocas_mundo == [muro], "las rocas paran la cuchilla y no se rompen")

s, j, m = escenario(M.EspirituAgua, 200); m.recibir_dano(1); m._recargas["onda_sonora"] = 0
pasar(s, j, 3.5); comprobar(abs(5000 - j.vida - 12) < 0.1, "Onda Sonora desde el agua: 12 (%s)" % (5000 - j.vida))
lago = agua.lago; agua.casa.update(lago.centro + (9999, 0))
for _ in range(3000): agua._ir_hacia(agua.casa, DT, 100)
comprobar(lago.contiene(agua.posicion), "no sale de su lago")

s, j, m = escenario(M.EspirituTierra, 60); m.recibir_dano(1)
m._recargas = {"burst_de_fuerza": 0, "onda_sonora": 99, "reforzamiento": 0}; pasar(s, j, 0.1)
v = (m.vida, m.escudo); m.recibir_dano(20)
comprobar(abs(m.DANO - 16.8) < 0.01 and m.campo == 10 and (m.vida, m.escudo) == v, "Burst +40 % y campo de 30")
m.recibir_dano(20); comprobar(m.campo == 0 and m.escudo < v[1], "lo que sobra pasa a sus escudos")
pasar(s, j, 10.2); comprobar(m.DANO == 12, "el Burst se acaba")

# Todos a la vez, con su dibujo
s, j, m = escenario()
for i, clase in enumerate(ESPIRITUS + (M.TigreBlanco, M.Minotauro)):
    m = clase(CAMPO.x + 150 * (i - 2.5), CAMPO.y + 180); m.alertado = True; s.monstruos.vivos.append(m)
    if i < 4: m._recargas = {k: 0 for k in m._recargas}
vista = pygame.Rect(0, 0, 1000, 700); vista.center = CAMPO
pantalla = pygame.Surface(vista.size)
for _ in range(40):
    pasar(s, j, 0.5); s.monstruos.dibujar(pantalla, vista, vista.topleft)
comprobar(j.vida < 5000, "todos pelean y se dibujan 20 s sin fallar")

# Captura de todos para mirarlos
lienzo = pygame.Surface((760, 130)); lienzo.fill((86, 140, 74))
g = M.GrupoOgros((0, 0)); tigre = M.TigreBlanco(250, 65); mino = M.Minotauro(340, 65); toro = M.Minotauro(425, 65); toro.taurus = True
o, gen = M.Ogro(40, 65, g), M.OgroGeneral(120, 65, g); lobo = M.LoboMascota(o); lobo.posicion.update(190, 65)
tierra = M.EspirituTierra(710, 65); tierra.campo = 10
for m in (o, gen, lobo, tigre, mino, toro, M.EspirituFuego(500, 65), M.EspirituViento(570, 65), M.EspirituAgua(640, 65), tierra):
    m.dibujar(lienzo, (0, 0))
pygame.image.save(pygame.transform.scale_by(lienzo, 2), os.path.join(sys.argv[2], "fauna_media.png"))
# El panel con la habilidad bloqueada
j.bloquear_habilidad("4", 7.5)
fu = pygame.font.Font(None, 18)
panel = pygame.Surface((300, 560))
H.dibujar_panel_habilidades(panel, 0, 0, 300, 560, j.habilidades, j, {k: fu for k in ("titulo", "sub", "mini", "contador", "texto")})
pygame.image.save(panel, os.path.join(sys.argv[2], "bloqueada.png"))

print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
sys.exit(1 if fallos else 0)
