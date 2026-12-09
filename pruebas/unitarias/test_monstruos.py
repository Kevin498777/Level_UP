# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Fauna por nivel del mundo y monstruos (Fase C): slimes, ranas, armadillo, goblins y oso blanco
import collections
import os
import random
import sys
import pygame
pygame.init(); pygame.display.set_mode((1, 1))
from juego.npc import facciones as FC
from juego.criaturas import fauna as F
from juego.equipo import habilidades as H
from juego.equipo import herramientas as T
from juego.terreno import mapa
from juego.criaturas import monstruos as M
from juego.nucleo import mundo
from juego.nucleo.limite_mundo import LIMITE
from juego.personajes.personaje import Personaje
from juego.terreno.spawn import Casa

random.seed(3)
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


charcos, veg, rocas = mapa.construir(mapa.leer("principal"))
rocas.extend(Casa(mundo.CENTRO_MUNDO).paredes)
VACIA = pygame.Rect(-50000, -50000, 10, 10)          # vista fuera del mundo: la IA no se mueve
LEJOS = jugador(-40000, -40000)


def contar(f):
    return collections.Counter(type(m).__name__ for m in f.monstruos.vivos)


# ---------- aparicion por nivel ----------
f = F.SistemaFauna(LIMITE, veg, charcos, rocas, 1)
comprobar(not f.manadas and not f.cocodrilos and not f.lobos_solitarios and f.osos and f.conejos,
          "nivel 1: sin lobos ni cocodrilos; con osos y conejos")
comprobar(contar(f) == {"SlimePequeno": 30, "PlantaCarnivora": 30, "MicelioInfectado": 39},
          "nivel 1 (de dia, 75 %): 30 slimes pequeños, 30 plantas carnivoras y 39 hongos (fijos) y ningun monstruo mas")
vista = pygame.Rect(0, 0, 2600, 1800); vista.center = LIMITE.centro
antes = {id(m) for m in f.monstruos.vivos}
f.subir_nivel(5, vista)
c = contar(f)
comprobar(len(f.manadas) == 8 and f.cocodrilos and not f.lobos_solitarios, "nivel 5: manadas y cocodrilos")
comprobar(c["Slime"] == 15 and c["GranSlime"] == 8 and c["Armadillo"] == 15 and 0 < c["RanaVenenosa"] <= 15
          and c["Goblin"] and c["GoblinArquero"] and not c["GoblinMago"] and not c["GoblinGeneral"],
          "nivel 5: slimes, ranas, armadillos y goblins (%s)" % dict(c))
comprobar(not any(vista.collidepoint(m.posicion) for m in f.monstruos.vivos if id(m) not in antes),
          "lo nuevo aparece fuera de la vista")
ranas = collections.Counter(id(m.lago) for m in f.monstruos.vivos if isinstance(m, M.RanaVenenosa))
comprobar(max(ranas.values()) <= 2, "como mucho 2 ranas venenosas por lago")
cabanas = f.monstruos.cabanas
comprobar(len(cabanas) == 4 and all(4 <= len(k.goblins) <= 6 for k in cabanas), "de dia 4 cabañas (75 %% de 5) con 4 a 6 goblins")
comprobar(all(f.monstruos._libre(k.posicion, k.radio) for k in cabanas), "ninguna cabaña sobre el agua o las rocas")
f.subir_nivel(7, vista)
comprobar(len(f.lobos_solitarios) == 6, "nivel 7: lobos solitarios")
f.subir_nivel(10, vista)
blancos = [o for o in f.osos if isinstance(o, F.OsoBlanco)]
comprobar(len(blancos) == 1 and blancos[0].vida == 200 and blancos[0].en_cueva, "nivel 10: un oso blanco en la cueva de otro")
total, n_osos = len(f.monstruos.vivos), len(f.osos)
f.subir_nivel(1); f.subir_nivel(10)
comprobar(f.nivel == 10 and len(f.monstruos.vivos) == total and len(f.osos) == n_osos, "al morir (nivel 1) el mundo no retrocede")
generales = magos = 0
for _ in range(400):
    grupo = M.CabanaGoblin((0, 0)).poblar(10)
    assert len(grupo) <= 6
    generales += any(isinstance(g, M.GoblinGeneral) for g in grupo); magos += any(isinstance(g, M.GoblinMago) for g in grupo)
comprobar(160 < generales < 240 and 80 < magos < 160, "general en el 50 %% y mago en el 30 %% de los grupos (%d, %d de 400)" % (generales, magos))
clasica = F.SistemaFauna(LIMITE, veg, charcos, rocas)
comprobar(len(clasica.manadas) == 8 and not clasica.monstruos.vivos, "sin nivel_mundo: la fauna de siempre")

# ---------- duelos en un sitio vacio ----------
CAMPO = pygame.Vector2(LIMITE.centro) + (0, 3000)


def escenario(clase=None, distancia=60, vida=5000, **extra):
    """Fauna vacia con un monstruo a 'distancia' de un jugador quieto."""
    s = F.SistemaFauna(LIMITE, veg, [], [])
    for lista in ("venados", "jabalies", "zorros", "lobos_solitarios", "osos", "conejos", "madrigueras", "manadas", "_zonas_madriguera"):
        setattr(s, lista, [])
    j = jugador(*CAMPO, vida=vida)
    m = None
    if clase is not None:
        x, y = CAMPO + (distancia, 0)
        if issubclass(clase, M.Goblin):
            cab = M.CabanaGoblin((x, y + 200))
            m = clase(x, y, cab); cab.goblins = [m]
            s.monstruos.cabanas.append(cab)
        else:
            m = clase(x, y)
        s.monstruos.vivos.append(m)
    return s, j, m


def pasar(s, j, segundos, hasta=None):
    v = pygame.Rect(0, 0, 2000, 1500); v.center = j.posicion
    for _ in range(int(segundos / DT)):
        s.actualizar(DT, j, v)
        j.t_invulnerable = max(0.0, j.t_invulnerable - DT)
        if hasta is not None and hasta():
            return True
    return False


def golpe_de(clase, distancia=30, segundos=8):
    s, j, m = escenario(clase, distancia)
    pasar(s, j, segundos, lambda: j.vida < 5000)
    return round(5000 - j.vida, 2), s, j, m


for clase, dano in ((M.SlimePequeno, 4), (M.Slime, 16), (M.GranSlime, 22), (M.RanaVenenosa, 5), (M.Goblin, 10), (M.GoblinGeneral, 20)):
    hecho, s, j, m = golpe_de(clase, 20 if clase is not M.GoblinGeneral else 35, 4)
    comprobar(hecho == dano, "%s golpea %s (%s)" % (clase.__name__, dano, hecho))
    if clase is M.RanaVenenosa:
        comprobar(j.veneno is not None and j.veneno.activo, "la rana envenena")

# Slimes: se dividen y dan su XP
s, j, m = escenario(M.GranSlime, 400)
m.recibir_dano(999); xp = s.tomar_xp()
comprobar(xp == 5 and contar(s) == {"Slime": 2} and s.tomar_monedas() == 6, "Gran Slime: 5 XP, 6 monedas y 2 slimes")
for x in s.monstruos.vivos[:]: x.recibir_dano(999)
comprobar(s.tomar_xp() == 6 and contar(s) == {"SlimePequeno": 8}, "cada slime deja 4 pequeños")
for x in s.monstruos.vivos[:]: x.recibir_dano(999)
comprobar(s.tomar_xp() == 4 and not s.monstruos.vivos, "los pequeños no se dividen")
s, j, m = escenario(M.GranSlime, 150)
comprobar(pasar(s, j, 9, lambda: bool(s.rugidos)) and s.rugidos[0].dano == 10, "el Gran Slime salta y suelta una onda de 10")

# Armadillo
s, j, m = escenario(M.Armadillo, 60)
pasar(s, j, 3)
comprobar(j.vida == 5000 and m.estado == "deambula", "el armadillo no ataca primero")
m.recibir_dano(130); pasar(s, j, DT * 2)
comprobar(m.escudo == 150 and m.escudo_magico == 200 and m.estado == "ataca", "Coraza Dual: +150 / +150 bajo la mitad de vida (%s, %s)" % (m.escudo, m.escudo_magico))
m.escudo = m.escudo_magico = 0; m.vida = 9
pasar(s, j, 2); comprobar(not m.en_caparazon, "Caparazon: 3 s de aviso antes")
pasar(s, j, 1.5)
comprobar(m.en_caparazon and m.recibir_dano(50) == 0, "Caparazon de acero: invulnerable")
v0 = m.vida; pasar(s, j, 2)
comprobar(abs(m.vida - v0 - 10) < 0.5, "Caparazon: se cura 5 por segundo")
cuchilla = H.CuchillaCortante.__new__(H.CuchillaCortante)
cuchilla.dano, cuchilla.tipo_dano, cuchilla.direccion, cuchilla._romper = 5, "magico", pygame.Vector2(1, 0), lambda e=None: None
cuchilla._golpear(m)
comprobar(not m.en_caparazon and m.recibir_dano(1, "magico") > 0, "Cortar rompe el caparazon")
m.vida = 5; pasar(s, j, 5)
comprobar(not m.en_caparazon, "y ya no vuelve a usarlo")

# Goblins: flecha, veneno, fuego y golpe brutal
s, j, m = escenario(M.GoblinArquero, 150); m.PROB_VENENO = 1.0
comprobar(not pasar(s, j, 2.8, lambda: j.vida < 5000) and pasar(s, j, 2, lambda: j.vida < 5000) and j.vida == 4992
          and j.veneno is not None, "el arquero tarda 3 s y su flecha hace 8 (y envenena)")
s, j, m = escenario(M.GoblinArquero, 150)
s._rocas_mundo = [type("Roca", (), {"rect": pygame.Rect(CAMPO.x + 60, CAMPO.y - 40, 30, 80)})()]
pasar(s, j, 5); comprobar(j.vida == 5000, "las rocas paran las flechas")
s, j, m = escenario(M.GoblinMago, 200)
comprobar(pasar(s, j, 8, lambda: j.vida < 5000), "el mago lanza fuego")
comprobar(abs((5000 - j.vida) - 24 * H.CargaDeFuego.MULT_CARGA[3]) < 0.2 or abs((5000 - j.vida) - 24 * H.CargaDeFuego.MULT_CARGA[4]) < 0.2,
          "Carga de Fuego de nivel 5 (%.1f de daño)" % (5000 - j.vida))
s, j, m = escenario(M.GoblinGeneral, 80)
comprobar(pasar(s, j, 12, lambda: any(r.dano == 40 for r in s.rugidos)), "el General hace su Golpe brutal")

# Cabañas
s, j, m = escenario(M.Goblin, 300); s.monstruos.nivel = 5
cab = s.monstruos.cabanas[0]; s.monstruos._t_reaparicion = {k: -1e9 for k in M.ESPECIES}
m.recibir_dano(999); s.tomar_xp(); s.tomar_monedas()
lejos = jugador(*(CAMPO + (6000, 0)))
pasar(s, lejos, 179); comprobar(not s.monstruos.vivos, "los goblins no vuelven antes de 3 min")
pasar(s, lejos, 2); comprobar(4 <= len(s.monstruos.vivos) <= 6, "a los 3 min vuelven a su cabaña")
cab.recibir_dano(999)
comprobar(s.tomar_monedas() == 1 and not s.monstruos.cabanas_cerca(pygame.Rect(cab.posicion, (9, 9))), "cabaña destruida: 1 moneda")
for g in s.monstruos.vivos: g.vida, g.vivo = 0, False
s.tomar_xp(); pasar(s, lejos, 181)
comprobar(len(s.monstruos.cabanas) == 1 and s.monstruos.cabanas[0] is not cab and s.monstruos.vivos, "a los 3 min hay otra cabaña en otro bosque")

# Reaparicion de slimes
s, j, m = escenario(M.Slime, 3000); s.monstruos.nivel = 4
pasar(s, j, 61); comprobar(contar(s)["SlimePequeno"] == 2, "+2 slimes pequeños por minuto mientras quede un slime")
s.monstruos.vivos = []; pasar(s, j, 61); comprobar(not s.monstruos.vivos, "sin slimes no vuelven")

# Oso blanco y facciones
roca = next(r for r in rocas if getattr(r, "es_cueva", False))
o = F.OsoBlanco(roca); o.estado = "ataca"; o.posicion = o._boca(); o.vida = 100; o._cd_rugido = 0
victima = jugador(*(o.posicion + (20, 0))); ondas = []
for _ in range(120): o.actualizar(DT, victima, [victima], [], ondas)
comprobar(ondas[0].dano == 35 and ondas[0].ralent == 0.20 and abs(o.vida - 101) < 0.1 and victima.vida == 4970, "oso blanco: rugido de 35, zarpazo de 30 y se cura")
comprobar(isinstance(o.renacer(), F.OsoBlanco), "el oso blanco reaparece en su cueva")
enano = type("E", (), {"raza": FC.ENANOS})()
comprobar(not FC.puede_atacar_animal(enano, o) and not FC.animal_puede_atacar("OsoBlanco", enano), "enanos y osos blancos no se atacan")

# Captura de todos para mirarlos
lienzo = pygame.Surface((760, 130)); lienzo.fill((86, 140, 74))
cab = M.CabanaGoblin((700, 65)); cab.dibujar(lienzo, (0, 0))
for i, clase in enumerate((M.SlimePequeno, M.Slime, M.GranSlime, M.RanaVenenosa, M.Armadillo, M.Goblin, M.GoblinArquero, M.GoblinMago, M.GoblinGeneral)):
    x = 35 + i * 70
    m = clase(x, 65, cab) if issubclass(clase, M.Goblin) else clase(x, 65)
    m.dibujar(lienzo, (0, 0))
pygame.image.save(pygame.transform.scale_by(lienzo, 2), os.path.join(sys.argv[2], "monstruos.png"))

print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
sys.exit(1 if fallos else 0)
