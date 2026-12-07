# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Cambios del 01/12/2026: ciclo de dia y noche (fauna de noche), 6 anillos nuevos, rebalance del
# anillo de sacrificio, Campamento rapido y Anillo roto (Gacha y vendedor).
import random
import sys
import pygame
pygame.init()
pygame.display.set_mode((10, 10))
from juego.nucleo import mundo
from juego.criaturas import fauna as F
from juego.equipo import gacha as G
from juego.equipo import talismanes as TL
from juego.npc import vendedores as V
from juego.nucleo import ciclo_dia as CD
from juego.equipo import herramientas as T
from juego.personajes.personaje import Personaje
from juego.terreno.spawn import Casa
from juego.nucleo.limite_mundo import LimiteMundo

fallos = []
DT = 1 / 60


def comprobar(cond, texto):
    print(("OK   " if cond else "FALLO ") + texto)
    if not cond:
        fallos.append(texto)


def jug(vida=100, energia=100, x=0, y=0):
    return Personaje("T", x, y, 1, 3, vida, 3, energia, 0, (0, 0, 255), [], T.crear_herramienta("Espada Larga"), 0)


def con_anillo(j, id_anillo, nivel):
    for _ in range(nivel):
        j.talismanes.agregar_anillo(id_anillo)
    j.talismanes.huecos = [None] * TL.HUECOS
    j.talismanes.equipar(id_anillo)
    j.recalcular_talismanes()
    return j


# ---------------- 1. Ciclo de dia y noche
print("--- ciclo")
c = CD.CicloDiaNoche()
comprobar(CD.DURACION_DIA == 600 and CD.DURACION_NOCHE == 600, "dia y noche de 10 min cada uno")
comprobar(not c.es_noche and c.oscuridad() == 0 and c.texto() == "Día · 10:00", "la partida empieza de dia (%s)" % c.texto())
c.actualizar(599.0)
comprobar(not c.es_noche, "a los 9:59 sigue siendo de dia")
c.actualizar(1.0)
comprobar(c.es_noche and c.oscuridad() == 0, "a los 10:00 empieza la noche (fundido desde 0)")
# Curva de la noche (07/12/2026): segundos desde que anochece -> oscuridad
for seg, esperada, texto in ((5, 0.05, "fundido de entrada"), (10, 0.10, "minuto 1: 10 %"), (65, 0.15, "mitad de 10 -> 20 %"),
                             (120, 0.20, "minuto 3: 20 %"), (180, 0.40, "mitad de 20 -> 60 %"), (240, 0.60, "minuto 5 empieza en 60 %"),
                             (245, 0.75, "fundido de 60 a 90 %"), (250, 0.90, "minuto 5-8: 90 %"), (420, 0.90, "medianoche 90 %"),
                             (485, 0.65, "fundido de 90 a 40 %"), (500, 0.40, "minuto 9: 40 %"), (555, 0.20, "minuto 10: 20 %"),
                             (595, 0.10, "amanece con fundido"), (600, 0.0, "a los 10 min de noche: 0")):
    comprobar(abs(CD.oscuridad_a(seg) - esperada) < 1e-9, "noche %s (%g s: %g)" % (texto, seg, CD.oscuridad_a(seg)))
comprobar(max(CD.oscuridad_a(s / 2) for s in range(1201)) == CD.OSCURIDAD_MAXIMA == 0.90, "la noche nunca pasa del 90 %")
c.actualizar(CD.DURACION_NOCHE)
comprobar(not c.es_noche, "tras 20 min vuelve el dia")
c.saltar_fase()
comprobar(c.es_noche, "[N] (prueba) pasa a la noche")
c.amanecer()
comprobar(c.tiempo == 0 and not c.es_noche, "dormir lleva al principio del dia")
from juego.nucleo import iluminacion as LUZ
capa = LUZ.CapaOscuridad((40, 40))
pantalla = pygame.Surface((40, 40))
pantalla.fill((200, 200, 200))
capa.dibujar(pantalla, pantalla.get_rect(), *LUZ.alfa_oscuridad(0.9, 0.0, False, mundo.OSCURECIMIENTO), [], (0, 0))
comprobar(pantalla.get_at((5, 5))[0] < 40, "a medianoche la capa oscurece casi toda la pantalla (%d)" % pantalla.get_at((5, 5))[0])

# ---------------- 2. Fauna de noche
print("--- fauna")
random.seed(4)
charcos, vegetacion, rocas = mundo.generar_terreno()
fauna = F.SistemaFauna(mundo.LIMITE, vegetacion, charcos, rocas)
j = jug(x=mundo.CENTRO_MUNDO.x, y=mundo.CENTRO_MUNDO.y)
flor = vegetacion.flores[0].centro
j.posicion = pygame.Vector2(flor.x + 2000, flor.y)          # lejos: no asusta a nadie
vista = pygame.Rect(0, 0, 1600, 900); vista.center = (round(flor.x), round(flor.y))
for _ in range(5):
    fauna.actualizar(DT, j, vista)
comprobar(fauna.mariposas and not any(m.luciernaga for m in fauna.mariposas), "de dia solo hay mariposas (%d)" % len(fauna.mariposas))
fauna.noche = True
fauna.actualizar(DT, j, vista)
comprobar(fauna.mariposas and all(m.luciernaga for m in fauna.mariposas), "de noche solo hay luciernagas (%d)" % len(fauna.mariposas))
fauna.noche = False
fauna.actualizar(DT, j, vista)
comprobar(F.NOCHE is False and not any(m.luciernaga for m in fauna.mariposas), "al amanecer vuelven las mariposas")

lejos = pygame.Vector2(-50000, -50000)
amenaza = type("A", (), {"posicion": lejos})()
m = F.Madriguera((1000, 1000))
cn = F.ConejoSalvaje(m)
cn.posicion = pygame.Vector2(1150, 1000)
F.NOCHE = True
for _ in range(240):
    cn.actualizar(DT, j, [amenaza])
comprobar(cn.estado == "escondido" and not cn.solido, "de noche el conejo vuelve a su madriguera y se mete")
for _ in range(120 * 60 // 10):
    cn.actualizar(DT * 10, j, [amenaza])
comprobar(cn.estado == "escondido", "y no sale en toda la noche")
F.NOCHE = False
cn._t_esc = 0
cn.actualizar(DT, j, [amenaza])
comprobar(cn.estado == "deambula", "al amanecer sale")

F.NOCHE = True
v = F.Venado(0, 0)
v.actualizar(DT, j, [amenaza])
p0 = pygame.Vector2(v.posicion)
for _ in range(300):
    v.actualizar(DT, j, [amenaza])
comprobar(v.estado == "descansa" and v.posicion == p0, "de noche el venado se tumba y no se mueve")
cerca = type("A", (), {"posicion": pygame.Vector2(F.VENADO_SUSTO * 0.8, 0)})()
v.actualizar(DT, j, [cerca])
comprobar(v.estado == "descansa", "tumbado no ve a una amenaza al 80 %% de su distancia de dia (%.0f px)" % (F.VENADO_SUSTO * 0.8))
cerca.posicion = pygame.Vector2(F.VENADO_SUSTO * 0.6, 0)
v.actualizar(DT, j, [cerca])
comprobar(v.estado == "huye", "pero al 60 % se asusta y huye corriendo")
F.NOCHE = False
v2 = F.Venado(0, 0)
cerca.posicion = pygame.Vector2(F.VENADO_SUSTO * 0.8, 0)
v2.actualizar(DT, j, [cerca])
comprobar(v2.estado == "huye", "de dia esa misma distancia lo asusta")
comprobar(F.factor_lobo() == 1.0, "de dia los lobos van a su velocidad")
F.NOCHE = True
comprobar(abs(F.factor_lobo() - 1.10) < 1e-9, "de noche los lobos van un 10 % mas rapido")
F.NOCHE = False

# ---------------- 3. Anillo de sacrificio (rebalance)
print("--- sacrificio")
tabla = {1: (0.30, 10, 0.03, 0.1, (0.1, 2.0)), 2: (0.50, 20, 0.06, 0.2, (0.2, 2.0)), 3: (0.80, 40, 0.18, 0.3, (0.3, 1.0))}
for n, (vida, esc, pct, cad, regen) in tabla.items():
    j = con_anillo(jug(vida=100), "sacrificio", n)
    comprobar(abs(j.vida_max - 100 * (1 - vida)) < 1e-6 and j.escudo_max == esc and j.escudo_magico_max == esc
              and j.bono_velocidad == pct and j.bono_dano == pct and j.bono_dano_magico == pct
              and abs(j.cadencia - cad) < 1e-9 and j.regen_vida == regen,
              "nv%d: vida %.0f, escudos +%d, +%g%% vel/dano/magico, +%g cadencia, regen %s" % (n, j.vida_max, esc, pct * 100, cad, regen))
j.talismanes.quitar(0); j.recalcular_talismanes()
comprobar(j.vida_max == 100 and j.cadencia == 0 and j.regen_vida is None, "al quitarlo todo vuelve (vida 100, cadencia 0)")

# ---------------- 4. Anillos nuevos
print("--- anillos nuevos")
j = con_anillo(jug(), "fantasma", 1)
comprobar(j.transparencia == 0.10 and j.detectable, "fantasma nv1: 10 % transparente y te siguen detectando")
comprobar(j.factor_deteccion == 0.90 and j.bono_sigilo == 0.10, "fantasma nv1: te detectan a un -10 % y +10 % de velocidad sin detectarte")
j = con_anillo(jug(), "fantasma", 10)
comprobar(j.transparencia == 0.50 and j.factor_deteccion == 0.60, "fantasma nv10: 50 % y te detectan a un -40 %")
lienzo = pygame.Surface((200, 200)); lienzo.fill((0, 0, 0))
j.posicion = pygame.Vector2(100, 100)
j.dibujar(lienzo, pygame.font.SysFont(None, 12), (0, 0))
normal = pygame.Surface((200, 200)); normal.fill((0, 0, 0))
jug(x=100, y=100).dibujar(normal, pygame.font.SysFont(None, 12), (0, 0))
comprobar(sum(lienzo.get_at((100, 100))[:3]) < sum(normal.get_at((100, 100))[:3]), "fantasma: el cuerpo se dibuja mas tenue")

def velocidad(j, agua=False, profunda=False, noche=False):
    j.en_agua, j.en_agua_profunda, j.es_noche = agua or profunda, profunda, noche
    j.actualizar_velocidad()
    return j.velocidad

base = jug()
comprobar(velocidad(base, agua=True) == 1.5 and velocidad(base, profunda=True) == 0.6, "sin anillos: agua -50 %, profunda -80 %")
j = con_anillo(jug(), "acuatica", 1)
comprobar(velocidad(j, agua=True) == 3.15 and velocidad(j) == 3.0, "velocidad acuatica nv1: en agua +5 % (3.15) y fuera nada")
j = con_anillo(jug(), "acuatica", 7)
comprobar(velocidad(j, agua=True) == 3.9 and velocidad(j, profunda=True) == 3.0,
          "velocidad acuatica nv7: agua +30 %% (%.2f), profunda -30 + 30 = 0 (%.2f)" % (velocidad(j, agua=True), velocidad(j, profunda=True)))
j = con_anillo(jug(), "concentracion", 1)
comprobar(velocidad(j, agua=True) == 1.2 and velocidad(j, profunda=True) == 0.4, "concentracion: agua -60 % (1.2), profunda -90 % (minimo 0.4)")
comprobar(j.concentracion == (3.0, 6.0) and con_anillo(jug(), "concentracion", 7).concentracion == (6.0, 8.0),
          "concentracion: energia x3/x6 en nv1 y x6/x8 en nv7")

def energia_en(j, segundos, agua=False, profunda=False):
    j.energia = 0; j.tiempo_regen = 0
    j.en_agua, j.en_agua_profunda = agua or profunda, profunda
    for _ in range(int(segundos * 60)):
        j.actualizar_regeneracion(DT)
    return j.energia

comprobar(energia_en(jug(), 30.1, agua=True) == 20, "sin anillo: x2 en agua (20 en 30 s quieto)")
comprobar(energia_en(con_anillo(jug(), "concentracion", 1), 30.1, agua=True) == 30, "concentracion nv1: x3 en agua (30 en 30 s)")
comprobar(energia_en(con_anillo(jug(), "concentracion", 7), 30.1, profunda=True) == 80, "concentracion nv7: x8 en la profunda (80 en 30 s)")

j = con_anillo(jug(), "caballero", 10)
comprobar(velocidad(j) == 3.0 and abs(velocidad(j, noche=True) - 3.15) < 1e-9, "caballero nv10: +5 % solo de noche")
comprobar(con_anillo(jug(), "caballero", 1).bono_noche == 0.01, "caballero nv1: +1 %")
comprobar(con_anillo(jug(), "caballero", 1).luz_noche == 0.5 and j.luz_noche == 1.0, "caballero: quita el 50 % (nv1) -> 100 % (nv10) de la oscuridad")

comprobar(con_anillo(jug(), "retirada", 1).retirada == (2.0, 160.0) and con_anillo(jug(), "retirada", 4).retirada == (3.5, 130.0),
          "retirada: nv1 2 s y 160 s de recarga, nv4 3.5 s y 130 s")
j = con_anillo(jug(vida=100), "retirada", 7)
j.vida = 11
j.actualizar_talismanes(DT)
comprobar(j.t_retirada == 0, "retirada: con el 11 % de vida no se activa")
j.vida = 9
j.actualizar_talismanes(DT)
comprobar(j.t_retirada == 5.0 and abs(velocidad(j) - 5.7) < 1e-9, "por debajo del 10 %%: +90 %% de velocidad (%.2f)" % velocidad(j))
for _ in range(int(5 * 60) + 2):
    j.actualizar_talismanes(DT)
comprobar(j.t_retirada == 0 and j.recarga_retirada > 99 and velocidad(j) == 3.0, "nv7: dura 5 s y luego entra en 100 s de recarga")
for _ in range(99 * 60):
    j.actualizar_talismanes(DT)
comprobar(j.t_retirada == 0, "durante la recarga no vuelve a activarse")
for _ in range(2 * 60):
    j.actualizar_talismanes(DT)
comprobar(j.t_retirada > 0, "acabada la recarga se activa otra vez")

# Sobrecarga: onda al perder el escudo magico
def lobo_en(x, y):
    l = F.Lobo.__new__(F.Lobo)
    l.posicion, l.radio, l.vivo, l.vida = pygame.Vector2(x, y), 10, True, 100
    l._init_combate()
    l.recibir_dano = lambda c, t="fisico", d=None, l=l: setattr(l, "vida", l.vida - c) or c
    return l

for n, dano in ((1, 10.0), (5, 30.0)):
    j = con_anillo(jug(), "sobrecarga", n)
    j.escudo_magico_max_base = 5; j.escudo_magico = 5
    cerca, lejos = lobo_en(100, 0), lobo_en(400, 0)
    j.actualizar_sobrecarga(DT, [cerca, lejos])
    j.recibir_dano(100, "magico")
    alcanzados = j.actualizar_sobrecarga(DT, [cerca, lejos])
    comprobar(alcanzados == [cerca] and cerca.vida == 100 - dano and lejos.vida == 100 and cerca.posicion.x > 100,
              "sobrecarga nv%d: al perder el escudo magico, %g de dano y empuje a 160 px (no a 400)" % (n, dano))
    comprobar(not j.actualizar_sobrecarga(DT, [cerca]), "solo una onda por perdida del escudo")
j = con_anillo(jug(), "sobrecarga", 5)
j.escudo_magico_max_base = 5; j.escudo_magico = 5
j.actualizar_sobrecarga(DT, [])
j.escudo_magico = 0; j.anulacion_escudo_magico = 8
comprobar(not j.actualizar_sobrecarga(DT, [lobo_en(50, 0)]), "la anulacion de Cortar no dispara la onda")

# Lago profundo: sin dano con velocidad acuatica
lago = next(ch for ch in charcos if ch.es_lago_profundo)
ctx = mundo.Contexto(rocas, vegetacion, charcos, fauna, (0, 0, mundo.TAMANO_MUNDO, mundo.TAMANO_MUNDO))
for anillo, esperado in ((None, 20), ("acuatica", 0), ("concentracion", 20)):
    j = jug(vida=100, x=lago.centro.x, y=lago.centro.y)
    if anillo:
        con_anillo(j, anillo, 1)
    for _ in range(120):
        j.destino = pygame.Vector2(j.posicion)
        mundo.combatiente_estado(j, ctx, DT, [], [])
    comprobar(j.en_agua_profunda and 100 - j.vida == esperado,
              "zona profunda 2 s %s: -%g de vida" % ("con " + anillo if anillo else "sin anillo", 100 - j.vida))

# ---------------- 5. Campamento rapido y anillo roto
print("--- campamento y anillo roto")
col = TL.ColeccionTalismanes()
resultados = [col.agregar_campamento() for _ in range(6)]
comprobar(resultados == ["nuevo", "mas", "mas", "mas", "mas", "maximo"] and col.campamentos == 5, "campamentos: se acumulan hasta 5")
comprobar(col.usar_campamento() and col.campamentos == 4, "montar uno gasta uno")
col.campamentos = 0
comprobar(not col.usar_campamento(), "sin campamentos no se monta")
j = jug(vida=100)
j.vida, j.energia = 10, 5
camp = CD.Campamento(j.posicion)
c = CD.CicloDiaNoche(CD.DURACION_DIA + 100)
comprobar(camp.cerca(j) and not CD.Campamento(j.posicion + pygame.Vector2(200, 0)).cerca(j), "solo se duerme al lado del campamento")
CD.dormir(j, c)
comprobar(not c.es_noche and j.vida == j.vida_max and j.energia == j.energia_max, "dormir: amanece y te levantas con todo lleno")

j = jug()
j.monedas = G.COSTO_TIRADA
res = G.tirar(j, type("R", (), {"random": lambda s: 0.99, "choice": lambda s, l: l[0]})())
comprobar(res["id"] == G.ROTO and j.talismanes.anillos_rotos == 1 and j.monedas == 0, "\"Nada\" da un anillo roto")
j.monedas = G.COSTO_TIRADA
res = G.tirar(j, type("R", (), {"random": lambda s: 0.82, "choice": lambda s, l: l[0]})())
comprobar(res["categoria"] == G.CAMPAMENTO and j.talismanes.campamentos == 1, "el Gacha da campamentos rapidos (%s)" % res["texto"])
j.talismanes.campamentos = TL.CAMPAMENTO_MAX
j.monedas = G.COSTO_TIRADA
res = G.tirar(j, type("R", (), {"random": lambda s: 0.82, "choice": lambda s, l: l[0]})())
comprobar(res["agotada"] and j.talismanes.anillos_rotos == 2, "con 5 campamentos el premio repetido es un anillo roto")
col = TL.ColeccionTalismanes()
for _ in range(1000):
    col.agregar_roto()
comprobar(col.anillos_rotos == 1000, "los anillos rotos se acumulan sin tope")

CENTRO = pygame.Vector2(10000, 10000)
j = jug(x=CENTRO.x, y=CENTRO.y)
sistema = V.SistemaVendedores(LimiteMundo(20000, centro=CENTRO), Casa(CENTRO), [], j)
vend = sistema.vendedores[0]
vend.posicion = pygame.Vector2(j.posicion)
for a, d in TL.ANILLOS.items():
    j.talismanes.anillos[a] = d["nivel_max"]
comprobar(vend.puede_comerciar(j), "con todo al maximo aun vende plumas de cuervo")
j.talismanes.plumas = TL.PLUMA_MAX
comprobar(not vend.puede_comerciar(j), "con todo al maximo, 2 plumas y sin rotos no hay tienda")
for _ in range(3):
    j.talismanes.agregar_roto()
comprobar(vend.puede_comerciar(j), "con anillos rotos el vendedor si comercia")
texto, error = vend.comprar_rotos(j)
comprobar(not error and j.monedas == 10 and j.talismanes.anillos_rotos == 2, "vender 1 anillo roto: +10 monedas (%s)" % texto)
texto, error = vend.comprar_rotos(j, todos=True)
comprobar(not error and j.monedas == 30 and j.talismanes.anillos_rotos == 0, "vender todos: +20 monedas (%s)" % texto)
comprobar(vend.comprar_rotos(j)[1], "sin anillos rotos no hay venta")

print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
sys.exit(1 if fallos else 0)
