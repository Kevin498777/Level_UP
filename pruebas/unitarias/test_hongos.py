# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Notas futuras del 09/12/2026: Micelio infectado y Abominacion Fungica (hongos trampa)
import random
import pygame
pygame.init(); pygame.display.set_mode((1, 1))
from juego.criaturas import fauna as F
from juego.criaturas import monstruos as M
from juego.equipo import habilidades as H
from juego.equipo import herramientas as T
from juego.equipo import talismanes as TL
from juego.nucleo import mundo
from juego.nucleo.limite_mundo import LIMITE
from juego.npc import facciones as FC
from juego.personajes.personaje import Personaje
from juego.terreno import mapa
from juego.terreno.spawn import Casa

random.seed(9)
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


def zona_de(p, r=900):
    z = pygame.Rect(0, 0, r * 2, r * 2)
    z.center = (round(p.x), round(p.y))
    return z


def hongos(sm, clase=M.MicelioInfectado):
    return [m for m in sm.vivos if type(m) is clase and m.vivo]


def pasos(sm, j, z, n, objetivos=None):
    for _ in range(n):
        sm.actualizar(DT, j, z, [j] if objetivos is None else objetivos)
        sm.recoger_muertes()


charcos, veg, rocas = mapa.construir(mapa.leer("principal"))
rocas.extend(Casa(mundo.CENTRO_MUNDO).paredes)
LEJOS = pygame.Rect(-50000, -50000, 10, 10)

# ---------- Poblacion (nivel 1) ----------
f = F.SistemaFauna(LIMITE, veg, charcos, rocas, 1)
sm = f.monstruos
infectadas = [c for c in sm.colonias if c.infectada]
comprobar(len(sm.colonias) == 26 and len(infectadas) == 13, "nivel 1: 26 colonias, 13 infectadas (%d / %d)"
          % (len(sm.colonias), len(infectadas)))
comprobar(len(hongos(sm)) == 39 and all(len(c.hongos) == 3 for c in infectadas), "3 hongos por colonia infectada (39)")
comprobar(all(h.enterrado and h.invisible for h in hongos(sm)), "empiezan enterrados (invisibles)")
circulos = veg.bosques + veg.praderas
comprobar(all(any((c.centro - pygame.Vector2(cc)).length() <= r for cc, r in circulos) for c in sm.colonias),
          "todas en un bosque o una pradera")
z0 = zona_de(infectadas[0].centro)
comprobar(not any(isinstance(m, M.MicelioInfectado) for m in f.animales_con_vida(z0)), "enterrados no se pueden golpear")
f.noche = True
pasos(sm, jugador(-40000, -40000), LEJOS, 2, [])
comprobar(len(hongos(sm)) == 39, "de noche siguen siendo los mismos")
f.noche = False
pasos(sm, jugador(-40000, -40000), LEJOS, 2, [])

# ---------- Valores ----------
m = M.MicelioInfectado(0, 0)
comprobar((m.vida, m.dano, m.ESCUDO, m.ESCUDO_MAGICO, m.radio, m.masa, m.VEL) == (20, 12, 0, 10, 14, 28.0, 40.0),
          "Micelio: vida 20, daño 12, escudos 0/10, radio 14, masa 28, 40 px/s")
m.aplicar_hora(True)
comprobar((m.vida, m.vida_max, m.dano, m.ESCUDO_MAGICO) == (40, 40, 24, 10), "Micelio de noche: vida 40, daño 24")
a = M.AbominacionFungica(0, 0)
comprobar((a.vida, a.dano, a.ESCUDO, a.ESCUDO_MAGICO, a.radio, a.masa, a.VEL) == (50, 20, 20, 20, 22, 44.0, 60.0),
          "Abominacion: vida 50, daño 20, escudos 20/20, radio 22, masa 44, 60 px/s")
a.aplicar_hora(True)
comprobar((a.vida, a.dano, a.ESCUDO, a.ESCUDO_MAGICO, a.escudo, a.escudo_magico) == (100, 40, 40, 40, 40, 40),
          "Abominacion de noche: vida 100, daño 40, escudos 40/40")
a.vida = 50
a.aplicar_hora(False)
comprobar(a.vida == 25 and a.vida_max == 50, "al amanecer conserva la parte de vida (50/100 -> 25/50)")
H.aplicar_veneno(m, 10, 5)
comprobar(m.veneno is None and H.dano_fuego(m, 5) == 10, "inmune al veneno y el fuego le hace el doble")

# ---------- Trampa ----------
col = infectadas[0]
c0 = pygame.Vector2(col.centro)
z = zona_de(c0)
fuera = jugador(c0.x + col.radio + 30, c0.y, vida=500)
pasos(sm, fuera, z, 10)
comprobar(all(h.enterrado for h in col.hongos) and not sm.nubes, "sin pisar la mancha no pasa nada")
fantasma = jugador(c0.x, c0.y, vida=500); fantasma.factor_deteccion = 0.6
pasos(sm, fantasma, z, 10)
comprobar(all(h.enterrado for h in col.hongos) and not sm.nubes, "con el anillo fantasma la pisas sin despertarlos")
elfo = jugador(c0.x, c0.y); elfo.raza = FC.ELFOS
pasos(sm, jugador(-40000, -40000), z, 10, [elfo])
comprobar(all(h.enterrado for h in col.hongos), "respetan a los elfos")
con_pacto = jugador(c0.x, c0.y)
con_pacto.talismanes.agregar_anillo(TL.PACTO); con_pacto.talismanes.equipar(TL.PACTO); con_pacto.recalcular_talismanes()
con_pacto.en_bosque = True
pasos(sm, con_pacto, z, 10)
comprobar(all(h.enterrado for h in col.hongos), "con el Pacto Botanico en un bosque no se activa")
j = jugador(c0.x, c0.y, vida=500)
pasos(sm, j, z, 1)
comprobar(all(not h.enterrado for h in col.hongos) and len(sm.nubes) == 1, "al pisarla despiertan los 3 y sale la nube")
comprobar(j.ralentizacion == 0.30 and j.tiempo_ralentizacion >= M.NUBE_RALENT_TRAS - 0.01, "la nube ralentiza un 30 %")
cont = sm.contagios.get(id(j))
comprobar(cont is not None and cont.veneno is not None and cont.veneno.total == 10 and cont.veneno.duracion == 10,
          "veneno de la nube: 1 por segundo durante 10 s")
pasos(sm, j, z, 30)
comprobar(len(sm.nubes) == 1, "la nube sale una sola vez por despertar")
comprobar(j.vida < 500, "los hongos despiertos te atacan (vida %.1f)" % j.vida)
golpeados = [o for o in f.animales_con_vida(z) if isinstance(o, M.MicelioInfectado)]
comprobar(len(golpeados) == 3, "despiertos se pueden golpear")
# Esporas: veneno normal + marca; se suma con el de la nube
random.seed(1)
j2 = jugador(0, 0, vida=500)
sm.esporas(j2, 2.0, 2.0)
sm.veneno_nube(j2, 10.0)
comprobar(j2.veneno is not None and j2.veneno.total == 4 and sm.contagios[id(j2)].veneno is not None,
          "esporas (2/s 2 s) y veneno de la nube van aparte (se suman)")
for _ in range(60 * 3):
    j2.veneno.actualizar(DT, j2) if j2.veneno is not None else None
    sm._actualizar_contagios(DT)
comprobar(abs(j2.vida - (500 - 4 - 3)) < 0.05, "en 3 s: 4 de las esporas + 3 de la nube (vida %.2f)" % j2.vida)
# Golpes: 60 % de esporas
mic = M.MicelioInfectado(0, 0, None, False)
mic._sistema = sm
victima = jugador(20, 0, vida=100000)
random.seed(4)
con = 0
for _ in range(400):
    victima.t_invulnerable = 0.0
    sm.contagios.pop(id(victima), None)
    if mic._golpear(victima):
        con += id(victima) in sm.contagios
comprobar(200 <= con <= 280, "~60 %% de los golpes dan Esporas infectadas (%d/400)" % con)

# ---------- Volver y enterrarse ----------
j.posicion.update(c0.x + 5000, c0.y)
pasos(sm, j, z, 60 * 15)                          # hasta 300 px de vuelta a 40 px/s y 5 s en casa
comprobar(all(h.enterrado and (h.posicion - h.casa).length() < 1 for h in col.hongos_vivos()) and col.armada,
          "sin nadie, vuelven a su sitio y se entierran (la trampa se vuelve a armar)")

# ---------- Muerte de la colonia, reaparicion e infeccion ----------
col2 = infectadas[1]
z2 = zona_de(col2.centro)
h0 = col2.hongos[0]
h0.despertar(); h0.recibir_dano(500, "fisico")
pasos(sm, jugador(-40000, -40000), z2, 1, [])
comprobar(col2.infectada and len(col2.hongos_vivos()) == 2 and f.tomar_xp() == 4, "muere uno: 4 XP y la colonia sigue infectada")
pasos(sm, jugador(-40000, -40000), z2, round(60 * 20.5), [])
comprobar(len(col2.hongos_vivos()) == 3, "a los 20 s vuelve uno a la colonia")
for h in col2.hongos_vivos():
    h.despertar(); h.recibir_dano(500, "fisico")
pasos(sm, jugador(-40000, -40000), z2, 1, [])
comprobar(not col2.infectada and col2.clase is None, "muere el ultimo: la mancha queda limpia")
limpias = sum(not c.infectada for c in sm.colonias)
pasos(sm, jugador(-40000, -40000), LEJOS, round(60 * 61), [])
comprobar(sum(c.infectada for c in sm.colonias) == 13 and sum(not c.infectada for c in sm.colonias) == limpias - 1,
          "a los 60 s se infecta otra colonia limpia")

# ---------- Infeccion de esporas ----------
muerto = jugador(1000, 1000)
sm.esporas(muerto, 2.0, 2.0)
antes = len(sm.colonias)
muerto.vida = 0
comprobar(sm.infectar_muerte(muerto) and len(sm.colonias) == antes + 1, "morir con esporas: nace una colonia donde caiste")
nueva = sm.colonias[-1]
comprobar(nueva.infectada and (nueva.centro - muerto.posicion).length() < 1 and type(nueva.hongos[0]) is M.MicelioInfectado,
          "con un Micelio infectado")
otro = jugador(2000, 2000)
otro.vida = 0
comprobar(not sm.infectar_muerte(otro), "sin esporas no pasa nada")
salvado = jugador(3000, 3000)
sm.esporas(salvado, 2.0, 2.0)
f.olvidar_objetivos([salvado])                    # tótem o reaparecer
salvado.vida = 0
comprobar(not sm.infectar_muerte(salvado), "salvado por el tótem: ya no esta infectado")
nueva.hongos[0].recibir_dano(500, "fisico")       # deja sitio bajo el tope de 40
sm.recoger_muertes()
conejo = H.Conejo(4000, 4000, 10, 50, 1)
sm.veneno_nube(conejo, 10.0)
antes = len(sm.colonias)
conejo.recibir_dano(50)
sm._actualizar_contagios(DT)
comprobar(len(sm.colonias) == antes + 1, "tus sombras tambien se transforman")
# Tope
n = len(hongos(sm))
for i in range(M.MicelioInfectado.MAXIMO - n):
    sm.invocar_colonia(pygame.Vector2(-3000 - 100 * i, 0), M.MicelioInfectado).hongos[1:] = []
lleno = jugador(5000, 5000)
sm.esporas(lleno, 2.0, 2.0)
lleno.vida = 0
comprobar(len(hongos(sm)) >= M.MicelioInfectado.MAXIMO and not sm.infectar_muerte(lleno), "con el tope lleno no nace ninguno")

# NPC: retirar_combatientes_muertos lo convierte
random.seed(5)
charcos3, veg3, rocas3 = mapa.construir(mapa.leer("principal"))
f3 = F.SistemaFauna(LIMITE, veg3, charcos3, rocas3, 1)
ctx = mundo.Contexto(rocas3, veg3, charcos3, f3, LIMITE)
npc = jugador(6000, 6000); npc.raza = FC.HUMANOS
ctx.combatientes.append(npc)
f3.monstruos.esporas(npc, 2.0, 2.0)
npc.vida = 0
antes = len(f3.monstruos.colonias)
mundo.retirar_combatientes_muertos(ctx)
comprobar(len(f3.monstruos.colonias) == antes + 1, "un NPC muerto con esporas tambien")

# ---------- Cortar y respeto de las razas ----------
h = M.MicelioInfectado(100, 0, None, False)
comprobar(M.MicelioInfectado.INMUNE_CORTE and M.AbominacionFungica.INMUNE_CORTE, "Cortar y Desmantelar no les afectan")
semi = jugador(); semi.raza = FC.SEMIHUMANOS
comprobar(not FC.puede_atacar_animal(semi, h) and not FC.puede_atacar_animal(elfo, h) and FC.puede_atacar_animal(jugador(), h),
          "elfos y semihumanos no los atacan")

# ---------- Abominacion (nivel 15) ----------
random.seed(6)
charcos4, veg4, rocas4 = mapa.construir(mapa.leer("principal"))
f4 = F.SistemaFauna(LIMITE, veg4, charcos4, rocas4, 1)
sm4 = f4.monstruos
f4.subir_nivel(15, LEJOS)
pasos(sm4, jugador(-40000, -40000), LEJOS, 2, [])
abom = hongos(sm4, M.AbominacionFungica)
comprobar(len(abom) == 13 and not hongos(sm4) and all(len(c.hongos_vivos()) == 1 for c in sm4.colonias if c.infectada),
          "nivel 15: cada colonia pasa a 1 Abominacion (13)")
colA = next(c for c in sm4.colonias if c.infectada)
cA = pygame.Vector2(colA.centro)
zA = zona_de(cA)
jA = jugador(cA.x, cA.y, vida=100000)
pasos(sm4, jA, zA, 1)
comprobar(len(sm4.nubes) == 1 and sm4.nubes[0].ralentizacion == 0.40 and sm4.nubes[0].veneno == 20,
          "su trampa: nube 40 % y veneno de 20 s")
pasos(sm4, jA, zA, round(60 * 10.5))
inv = [m for m in sm4.vivos if type(m) is M.MicelioInvocado]
comprobar(len(inv) == 1 and not inv[0].enterrado, "a los 10 s peleando invoca un Micelio")
pasos(sm4, jA, zA, round(60 * 10))
inv = [m for m in sm4.vivos if type(m) is M.MicelioInvocado]
comprobar(len(inv) == 2, "nunca hay mas de 2 a la vez (%d)" % len(inv))
pasos(sm4, jA, zA, round(60 * 1))
comprobar(len([m for m in sm4.vivos if type(m) is M.MicelioInvocado]) <= 2, "el primero se deshace a los 20 s")
ab = colA.hongos_vivos()[0]
f4.tomar_xp()
sm4.nubes = []
ab.recibir_dano(5000, "magico")
pasos(sm4, jA, zA, 1)
comprobar(f4.tomar_xp() == 12 and len(sm4.nubes) == 1 and sm4.nubes[0].retraso > 1.9, "muere: 12 XP y tiembla 2 s")
jA.ralentizacion = 0.0; jA.tiempo_ralentizacion = 0.0
pasos(sm4, jA, zA, 60)
comprobar(jA.ralentizacion == 0.0, "mientras tiembla no hay nube")
pasos(sm4, jA, zA, 70)
comprobar(jA.ralentizacion == 0.40, "luego explota en una nube de esporas")
comprobar(not colA.infectada, "y su mancha queda limpia")
mi = M.MicelioInvocado(0, 0)
comprobar((mi.XP, mi.MONEDAS[0]) == (1.0, 0.0), "los invocados dan 1 XP y ninguna moneda")

# ---------- Brillo de noche y dibujo ----------
pantalla = pygame.Surface((800, 600))
vista = pygame.Rect(0, 0, 800, 600); vista.center = (round(cA.x), round(cA.y))
desp = (vista.x, vista.y)
f4.noche = True
sm4.dibujar(pantalla, vista, desp)
sm4.dibujar_brillo(pantalla, vista, desp)
x, y = round(colA.centro.x + colA.setas[0][0].x - desp[0]), round(colA.centro.y + colA.setas[0][0].y - desp[1])
comprobar(pantalla.get_at((x, y))[:3] == M.COLOR_BRILLO_NORMAL, "de noche la mancha limpia brilla azul")
otra = next(c for c in sm4.colonias if c.infectada)
pantalla.fill((0, 0, 0))
vista.center = (round(otra.centro.x), round(otra.centro.y)); desp = (vista.x, vista.y)
sm4.dibujar_brillo(pantalla, vista, desp)
x, y = round(otra.centro.x + otra.setas[0][0].x - desp[0]), round(otra.centro.y + otra.setas[0][0].y - desp[1])
comprobar(pantalla.get_at((x, y))[:3] == M.COLOR_BRILLO_INFECTADA, "y la infectada morado azulado")
f4.noche = False
pantalla.fill((0, 0, 0))
sm4.dibujar_brillo(pantalla, vista, desp)
comprobar(pantalla.get_at((x, y))[:3] == (0, 0, 0), "de dia no brillan")

# ---------- Invocar (shadow498) ----------
ok, _ = f4.invocar("micelio", 100, 100)
comprobar(ok and type(sm4.colonias[-1].hongos[0]) is M.MicelioInfectado and len(sm4.colonias[-1].hongos) == 3,
          "se invoca una colonia de Micelio")
ok, _ = f4.invocar("abominacion", 400, 100)
comprobar(ok and type(sm4.colonias[-1].hongos[0]) is M.AbominacionFungica, "y una de Abominacion")

print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
raise SystemExit(1 if fallos else 0)
