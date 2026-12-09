# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Notas futuras del 08/12/2026: Esqueleto, Planta carnivora / Devoradora voraz, EverTree y anillo
# Pacto Botanico
import collections
import random
import pygame
pygame.init(); pygame.display.set_mode((1, 1))
from juego.criaturas import fauna as F
from juego.criaturas import monstruos as M
from juego.equipo import gacha as G
from juego.equipo import habilidades as H
from juego.equipo import herramientas as T
from juego.equipo import talismanes as TL
from juego.nucleo import mundo
from juego.nucleo.limite_mundo import LIMITE
from juego.npc import facciones as FC
from juego.npc import vendedores as VD
from juego.personajes.personaje import Personaje
from juego.terreno import mapa
from juego.terreno import vegetacion as VG
from juego.terreno.spawn import Casa

random.seed(8)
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


def zona_de(p, r=600):
    z = pygame.Rect(0, 0, r * 2, r * 2)
    z.center = (round(p.x), round(p.y))
    return z


charcos, veg, rocas = mapa.construir(mapa.leer("principal"))
rocas.extend(Casa(mundo.CENTRO_MUNDO).paredes)
VACIA = pygame.Rect(-50000, -50000, 10, 10)

# ---------- Poblacion ----------
arbustos_antes = len(veg.arbustos)
f = F.SistemaFauna(LIMITE, veg, charcos, rocas, 1)
sm = f.monstruos
c = contar(f)
plantas = [m for m in sm.vivos if isinstance(m, M.PlantaCarnivora)]
comprobar(c["PlantaCarnivora"] == 30 and not c["EverTree"], "nivel 1: 30 plantas carnivoras y ningun EverTree")
comprobar(len(veg.arbustos) == arbustos_antes + 30 and all(p.arbusto in veg.arbustos and p.arbusto.tipo == VG.TIPO_CARNIVORO
                                                           and p.arbusto.radio >= 25 for p in plantas),
          "cada planta es un arbusto nuevo del mapa en el que cabe el jugador")
comprobar(all(p.invisible and not p.devoradora for p in plantas), "abiertas: invisibles (un arbusto mas) y sin evolucionar")
f.noche = True
sm.actualizar(DT, jugador(-40000, -40000), VACIA, [])
comprobar(contar(f)["PlantaCarnivora"] == 30 and contar(f)["Esqueleto"] == 30, "de noche: siguen 30 plantas y salen 30 esqueletos")
f.noche = False
sm.actualizar(DT, jugador(-40000, -40000), VACIA, [])
comprobar(not contar(f)["Esqueleto"], "al amanecer se van los esqueletos")
f.subir_nivel(5, VACIA)
ever = [m for m in sm.vivos if isinstance(m, M.EverTree)]
dis = mapa.DISENOS["principal"] if hasattr(mapa, "DISENOS") else None
from juego.terreno.diseno_mapa import DISENOS
rects = [DISENOS["principal"].rect_absoluto(LIMITE, r) for r in DISENOS["principal"].BOSQUE_SUR]
comprobar(len(ever) == 5 and all(any(r.collidepoint(e.posicion) for r in rects) for e in ever),
          "nivel 5: 5 EverTree, todos en el bosque de los elfos")
f.noche = True
sm.actualizar(DT, jugador(-40000, -40000), VACIA, [])
comprobar(contar(f)["EverTree"] == 5, "de noche siguen siendo 5")
f.noche = False
sm.actualizar(DT, jugador(-40000, -40000), VACIA, [])
f.subir_nivel(10, VACIA)
plantas = [m for m in sm.vivos if isinstance(m, M.PlantaCarnivora)]
comprobar(all(p.devoradora and p.vida_max == 80 for p in plantas), "nivel 10: todas son Devoradora voraz (80 de vida)")

# ---------- Inmunidades y fuego ----------
for clase in (M.Esqueleto, M.SlimeUmbrio, M.EspirituMaligno, M.EverTree):
    m = clase(0, 0)
    H.aplicar_veneno(m, 10, 5)
    comprobar(m.veneno is None, "%s inmune al veneno" % clase.__name__)
e = M.EverTree(0, 0)
comprobar(H.dano_fuego(e, 5) == 10 and H.dano_fuego(M.Esqueleto(0, 0), 5) == 5, "los florales reciben el doble del fuego")
H.aplicar_quemadura(e, 2, 3)
comprobar(e.quemadura.dano == 4, "quemadura doble en un floral (2 -> %s por segundo)" % e.quemadura.dano)
antes = pygame.Vector2(e.posicion)
e.aplicar_empuje(pygame.Vector2(1, 0), 50)
comprobar(e.posicion == antes, "al EverTree no le afecta el empuje")

# ---------- Trampa de la planta (nivel 1) ----------
random.seed(3)
veg2 = mapa.construir(mapa.leer("principal"))[1]
f2 = F.SistemaFauna(LIMITE, veg2, charcos, rocas, 1)
sm2 = f2.monstruos
p = next(m for m in sm2.vivos if isinstance(m, M.PlantaCarnivora))
c0 = pygame.Vector2(p.arbusto.centro)
j = jugador(c0.x + 4, c0.y, vida=100)
cerca = [a for a in veg2.arbustos if (a.centro - c0).length() < 300]
veg2.actualizar_personaje(DT, j, cerca)
comprobar(p.victima is j and p.cerrada and not p.invisible and not j.oculto, "tocar el orbe falso cierra la trampa (no cuentas como escondido)")
comprobar(j.veneno is not None, "al cerrarse te envenena")
z = zona_de(c0)
otro = jugador(c0.x + p.radio - 5, c0.y + 3)
for _ in range(120):
    j.posicion += pygame.Vector2(6, 0)                  # intenta salir corriendo
    sm2.actualizar(DT, j, z, [otro])
comprobar((j.posicion - c0).length() <= p.radio, "no puedes salir de la planta")
comprobar((otro.posicion - c0).length() >= p.radio + otro.radio - 0.5, "nadie puede entrar en ella")
comprobar(j.vida < 100, "te muerde dentro (%.1f de vida)" % j.vida)
comprobar(p in f2.animales_con_vida(z) and p not in f2.cuerpos_solidos(z), "cerrada se puede golpear y no te empuja fuera")
p.recibir_dano(500, "fisico")
sm2.recoger_muertes()
xp = f2.tomar_xp()
comprobar(p.arbusto not in veg2.arbustos and len(sm2.orbes) == 1, "muerta: el arbusto desaparece y suelta un orbe de vida")
comprobar(xp == 10, "matarla desde dentro da 10 XP (%s)" % xp)
j.vida = 50
j.posicion.update(c0)
sm2.actualizar(DT, j, z, [])
comprobar(j.vida == 70 and not sm2.orbes, "el orbe cura 20")

# Elfos, Pacto y Espectro
p = next(m for m in sm2.vivos if isinstance(m, M.PlantaCarnivora) and m.victima is None)
c1 = pygame.Vector2(p.arbusto.centro)
elfo = jugador(c1.x, c1.y); elfo.raza = FC.ELFOS
p.tocar_cebo(elfo)
comprobar(p.victima is None, "respeta a los elfos")
con_pacto = jugador(c1.x, c1.y)
con_pacto.talismanes.agregar_anillo(TL.PACTO); con_pacto.talismanes.equipar(TL.PACTO); con_pacto.recalcular_talismanes()
con_pacto.en_bosque = True
p.tocar_cebo(con_pacto)
comprobar(con_pacto.pacto_floral and p.victima is None, "con el Pacto Botanico en un bosque no te atrapa")
con_pacto.en_bosque = False
p.tocar_cebo(con_pacto)
comprobar(p.victima is con_pacto, "fuera del bosque el Pacto no protege")
p.soltar(); p._reabrir()
j = jugador(c1.x, c1.y, vida=100)
p.tocar_cebo(j)
j.__class__ = type("ConNiebla", (Personaje,), {"cuerpo_de_niebla": property(lambda s: True)})
j.posicion = c1 + pygame.Vector2(p.radio + j.radio + 5, 0)
sm2.actualizar(DT, j, zona_de(c1), [])
comprobar(p.victima is None and p.cerrada, "con Espectro sales y la planta sigue cerrada")
p.recibir_dano(500, "fisico")
sm2.recoger_muertes()
comprobar(f2.tomar_xp() == 5, "rota desde fuera da la mitad de XP")
# Quemada como arbusto
p = next(m for m in sm2.vivos if isinstance(m, M.PlantaCarnivora) and m.victima is None)
sm2.orbes = []
veg2.arbustos.remove(p.arbusto)
sm2.actualizar(DT, jugador(-40000, -40000), zona_de(p.arbusto.centro), [])
sm2.recoger_muertes()
comprobar(not p.vivo and f2.tomar_xp() == 0 and not sm2.orbes, "quemada siendo un arbusto: desaparece sin dar nada")

# Devoradora: veneno mientras sigas dentro
p = next(m for m in sm2.vivos if isinstance(m, M.PlantaCarnivora) and m.victima is None)
p.evolucionar()
c2 = pygame.Vector2(p.arbusto.centro)
j = jugador(c2.x, c2.y, vida=500)
p.tocar_cebo(j)
for _ in range(60 * 8):
    sm2.actualizar(DT, j, zona_de(c2), [])
    j._tick_efectos(DT) if hasattr(j, "_tick_efectos") else None
comprobar(j.veneno is not None, "devoradora: a los 8 s sigues envenenado")
p.recibir_dano(500, "fisico"); sm2.recoger_muertes()
comprobar(j.veneno is None and f2.tomar_xp() == 20, "al matarla se quita el veneno y da 20 XP")

# ---------- Esqueleto (de noche: de dia se van) ----------
f2.noche = True
sm2.actualizar(DT, jugador(-40000, -40000), VACIA, [])
esq = M.Esqueleto(1000, 1000)
sm2.vivos.append(esq)
h = jugador(1200, 1000)
disparadas = []
_disparar = sm2.disparar
sm2.disparar = lambda autor, p: (disparadas.append((autor, p)), _disparar(autor, p))
for _ in range(60 * 3):
    sm2.actualizar(DT, h, zona_de(esq.posicion), [h])
sm2.disparar = _disparar
comprobar(len(disparadas) == 1 and disparadas[0][0] is esq, "a 200 px se para y dispara una flecha cada 2 s")
comprobar(all(p.tipo_dano == "magico" and p.dano == 8 for _, p in disparadas), "flechas magicas de 8")
npc_elfo = jugador(1100, 1000); npc_elfo.raza = FC.ELFOS
esq2 = M.Esqueleto(3000, 3000); sm2.vivos.append(esq2)
for _ in range(30):
    sm2.actualizar(DT, jugador(-40000, -40000), zona_de(esq2.posicion), [jugador(3150, 3000).__setattr__("raza", FC.ELFOS) or npc_elfo])
comprobar(esq2.estado != "ataca", "solo ataca a humanos")
lobo = H.Lobo.__new__(H.Lobo); lobo.posicion = pygame.Vector2(3100, 3000); lobo.vivo = True; lobo.radio = 10
antes = pygame.Vector2(esq2.posicion)
for _ in range(60):
    sm2.actualizar(DT, jugador(-40000, -40000), zona_de(esq2.posicion), [lobo])
d = (esq2.posicion - antes).length()
comprobar(esq2.huyendo and 110 < d < 130 and esq2.posicion.x < antes.x, "huye de tu lobo invocado al doble de velocidad (%.0f px en 1 s)" % d)

# ---------- EverTree ----------
ev = M.EverTree(5000, 5000); sm2.vivos.append(ev)
lejos = jugador(5200, 5000, vida=200)
sm2.actualizar(DT, lejos, zona_de(ev.posicion), [lejos])
comprobar(ev.en_reposo and ev.estado != "ataca", "dormido: a 200 px no te ve")
cerca = jugador(5090, 5000, vida=200)
for _ in range(90):
    sm2.actualizar(DT, cerca, zona_de(ev.posicion), [cerca])
comprobar(ev.estado == "ataca" and cerca.vida < 200 and cerca.ralentizacion >= 0.3 and cerca.tiempo_ralentizacion > 4,
          "despierta a 120 px: raiz bajo los pies, daño y ralentizacion 30 %% 5 s (vida %.1f)" % cerca.vida)
semi = jugador(5090, 5000); semi.raza = FC.SEMIHUMANOS
ev2 = M.EverTree(8000, 8000); sm2.vivos.append(ev2); semi.posicion.update(8080, 8000)
for _ in range(90):
    sm2.actualizar(DT, jugador(-40000, -40000), zona_de(ev2.posicion), [semi])
comprobar(ev2.en_reposo and semi.vida == 5000, "respeta a los semihumanos")
comprobar(not FC.puede_atacar_animal(semi, ev2) and not FC.puede_atacar_animal(elfo, ev2) and FC.puede_atacar_animal(jugador(), ev2),
          "elfos y semihumanos tampoco lo atacan")
random.seed(1)
caidos = 0
for _ in range(400):
    t = M.EverTree(0, 0); sm2.orbes = []
    t.al_morir(sm2); caidos += bool(sm2.orbes)
comprobar(60 <= caidos <= 100, "suelta el orbe del Pacto ~20 %% de las veces (%d/400)" % caidos)

# ---------- Anillo Pacto Botanico ----------
sm2.orbes = [M.OrbePacto(pygame.Vector2(0, 0))]
j = jugador(0, 0)
sm2.actualizar(DT, j, zona_de(j.posicion), [])
comprobar(j.talismanes.anillos.get(TL.PACTO) == 1 and sm2.tomar_avisos(), "el orbe verde da el anillo (aviso en pantalla)")
sm2.orbes = [M.OrbePacto(pygame.Vector2(0, 0))]
sm2.actualizar(DT, j, zona_de(j.posicion), [])
comprobar(j.talismanes.anillos.get(TL.PACTO) == 2, "otro orbe lo sube de nivel")
e1, e5 = TL._efecto_pacto(1), TL._efecto_pacto(5)
comprobar((e1["bosque_regen_pct"], e1["bosque_vel_pct"], e5["bosque_regen_pct"], e5["bosque_vel_pct"]) == (0.08, 0.04, 0.40, 0.20),
          "escalado: +8 %/+4 % en el nivel 1 y +40 %/+20 % en el 5")
j.talismanes.anillos[TL.PACTO] = 5
j.talismanes.equipar(TL.PACTO); j.recalcular_talismanes()
j.velocidad_base = 10.0
j.en_bosque = False; j.actualizar_velocidad(); v0 = j.velocidad
j.en_bosque = True; j.actualizar_velocidad(); v1 = j.velocidad
comprobar(abs(v1 / v0 - 1.2) < 0.01, "en el bosque +20 %% de velocidad (%s -> %s)" % (v0, v1))
comprobar(TL.PACTO not in G.anillos_disponibles(jugador()) and TL.PACTO not in TL.anillos_de_rareza(TL.EPICO)
          and not VD.puede_subir(jugador(), TL.PACTO), "no sale en el Gacha ni en los vendedores")
comprobar(veg.en_bosque(veg.bosques[0][0]) and not veg.en_bosque(pygame.Vector2(-9999, -9999)), "en_bosque")

# ---------- Invocar una planta con el mundo lleno (09/12/2026: bug de la planta fantasma) ----------
charcos2, veg2, rocas2 = mapa.construir(mapa.leer("principal"))
rocas2.extend(Casa(mundo.CENTRO_MUNDO).paredes)
f2 = F.SistemaFauna(LIMITE, veg2, charcos2, rocas2, 1)
p = pygame.Vector2(mundo.CENTRO_MUNDO) + (0, 400)
z = zona_de(p)
antes = [m for m in f2.monstruos.vivos if isinstance(m, M.PlantaCarnivora)]
arbustos_antes = len(veg2.arbustos)
comprobar(f2.invocar("planta_carnivora", p.x, p.y)[0], "se invoca una planta carnivora delante")
invocada = f2.monstruos.vivos[-1]
j2 = jugador(p.x - 300, p.y)
for _ in range(90):
    f2.monstruos.actualizar(DT, j2, z, [])
plantas = [m for m in f2.monstruos.vivos if isinstance(m, M.PlantaCarnivora)]
quitadas = [m for m in antes if m not in plantas]
vivas = set(map(id, plantas))
comprobar(len(plantas) == 30 and invocada in plantas and len(quitadas) == 1, "sobra una: se quita otra y la invocada se queda")
comprobar(all(not z.collidepoint(m.posicion) for m in quitadas), "la quitada estaba lejos del jugador")
comprobar(len(veg2.arbustos) == arbustos_antes and all(m.arbusto not in veg2.arbustos for m in quitadas),
          "la quitada se lleva su arbusto")
comprobar(not any(a.planta is not None and id(a.planta) not in vivas for a in veg2.arbustos),
          "ningun arbusto con planta fantasma")

print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
raise SystemExit(1 if fallos else 0)
