"""Pruebas sin ventana del Mapa Elfico (Notas futuras, 09/12/2026).

- Limite rectangular: dentro, acotar, punto al azar, relativo/absoluto y volver a la forma principal.
- Generacion fija (SEMILLA_ELFICA): dos veces el mismo mapa; zonas con sus curvas; muro con su
  hueco de 300 px; rio helado al norte y de agua profunda al sur; castillo al sur, casas, cabañas,
  campamentos y cuevas; todo alcanzable a pie desde la puerta norte.
- Arboles gigantes (40 + 15) indestructibles: ni Cortar, ni la Estrella Ignea, ni los dominios.
- Oscuridad por zonas; fauna por zonas (variantes blancas en el este, nada en el oeste); monstruos
  por zonas, siempre de noche, sin evolucion de hongos; nadie sale de su zona (ni por el hueco).
- Elfos del frio y oscuros: estadisticas, odio, recompensa, flechas de hielo y veneno, territorio;
  los oscuros ni atacan monstruos ni los monstruos a ellos.
Uso: python -B pruebas/unitarias/test_mapa_elfico.py"""
import os
import random
import sys
PROY = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, PROY); os.chdir(PROY)
import pygame
pygame.init()
pygame.display.set_mode((10, 10))
from juego.nucleo import mundo
from juego.nucleo.limite_mundo import LIMITE, LimiteMundo, FORMA_PRINCIPAL, LADO_MUNDO
from juego.terreno import mapa as MAPA
from juego.terreno import mapa_elfico as ME
from juego.terreno import vegetacion as V
from juego.criaturas import fauna as F
from juego.criaturas import monstruos as M
from juego.criaturas.fauna_elfica import SistemaFaunaElfica, MONSTRUOS, BLANCOS
from juego.equipo import habilidades as H
from juego.equipo import dominio as DO
from juego.npc import elfos as EL
from juego.npc import facciones as FC
from juego.npc import humanos as HU

fallos = []


def comprobar(cond, texto):
    print(("OK   " if cond else "FALLO ") + texto)
    if not cond:
        fallos.append(texto)


random.seed(11)

# ---- 1. Limite rectangular
L = LimiteMundo(2000, alto=1000, margen=100)
comprobar(L.rect == pygame.Rect(100, 100, 2000, 1000), "rect del limite rectangular: %s" % L.rect)
comprobar(L.dentro((2000, 1000)) and not L.dentro((2000, 1200)) and not L.dentro((2200, 500)), "dentro mira ancho y alto")
comprobar(L.acotar((5000, 5000), 10) == pygame.Vector2(2090, 1090), "acotar a cada lado por separado")
comprobar(all(L.dentro(L.punto_al_azar(50), 49) for _ in range(200)), "punto al azar dentro del rectangulo")
comprobar(L.absoluto(*L.relativo((700, 300))) == pygame.Vector2(700, 300), "relativo y absoluto son inversos")
comprobar(abs(L.distancia_al_borde((1100, 150)) - 50) < 1e-6, "distancia al borde mas cercano (arriba)")
forma = L.forma()
L.configurar(500)
L.configurar(*forma)
comprobar(L.rect == pygame.Rect(100, 100, 2000, 1000), "configurar con forma() vuelve a la misma forma")
comprobar(LIMITE.ancho == LADO_MUNDO and LIMITE.alto == LADO_MUNDO, "el limite del juego empieza con el mapa principal")

# ---- 2. Generacion
LIMITE.configurar(ME.ANCHO_ELFICO, ME.ALTO_ELFICO)
m = ME.generar()
m2 = ME.generar()
v = m.vegetacion
g = m.geo
comprobar(len(v.arboles) == len(m2.vegetacion.arboles) and v.arboles[100].centro == m2.vegetacion.arboles[100].centro
          and len(m.rocas) == len(m2.rocas) and len(m.charcos) == len(m2.charcos), "el mapa es siempre el mismo")
comprobar(g.rect.size == (ME.ANCHO_ELFICO, ME.ALTO_ELFICO), "20 000 x 10 000 px")
medio_y = g.centro.y
ancho_oeste = g.x_oeste(medio_y) - g.rect.left
ancho_medio = g.x_este(medio_y) - g.x_oeste(medio_y)
comprobar(4500 <= ancho_oeste <= 5500 and 9000 <= ancho_medio <= 11000, "zonas en el centro: oeste %d, medio %d px" % (ancho_oeste, ancho_medio))
comprobar(g.x_oeste(g.rect.top) - g.rect.left < ancho_oeste - 1500, "la curva oeste se estrecha arriba y abajo")
comprobar(g.zona_de((g.rect.left + 100, medio_y)) == ME.OESTE and g.zona_de(g.centro) == ME.MEDIO
          and g.zona_de((g.rect.right - 100, medio_y)) == ME.ESTE, "zona_de")
comprobar(all(g.dentro(z, g.punto(z, random), ME.BORDE_LIBRE - 1) for z in ME.ZONAS for _ in range(100)), "puntos dentro de su zona")
# muro y hueco
muro = [e for e in m.estructuras if e.tipo == "muro"]
hueco = [b for b in muro if abs(b.rect.centery - medio_y) < ME.HUECO_MURO / 2]
comprobar(len(muro) > 150 and not hueco, "muro de enredaderas (%d bloques) con hueco a media altura" % len(muro))
arriba = sorted((b for b in muro if b.rect.centery < medio_y), key=lambda b: b.rect.centery)
saltos = max((pygame.Vector2(b.rect.center) - pygame.Vector2(a.rect.center)).length() for a, b in zip(arriba, arriba[1:]))
comprobar(saltos < ME.MURO_LADO, "el muro no deja otros huecos (separacion maxima %.0f px)" % saltos)
bordes = sorted(b.rect.centery for b in muro)
hueco_real = min(b for b in bordes if b > medio_y) - max(b for b in bordes if b < medio_y) - ME.MURO_LADO
comprobar(abs(hueco_real - ME.HUECO_MURO) <= 2, "hueco del muro de ~300 px: %d" % hueco_real)
comprobar(all(e.indestructible for e in m.estructuras), "todas las estructuras son indestructibles")
# rio
rio = [c for c in m.charcos if getattr(c, "es_rio", False)]
comprobar(rio and all(c.centro.y > medio_y for c in rio) and all(c.es_lago_profundo for c in rio),
          "rio: solo agua al sur y con el centro profundo (%d tramos)" % len(rio))
comprobar(g.rio_helado(pygame.Vector2(g.x_este(1000), 1000)) and not g.rio_helado(pygame.Vector2(g.x_este(8000), 8000)),
          "mitad norte helada")
comprobar(not any(g.zona_de(c.centro) == ME.ESTE for c in m.charcos if not getattr(c, "es_rio", False)), "los lagos de agua estan en el centro")
comprobar(len(m.lagos_helados) == ME.LAGOS_HELADOS and all(g.zona_de(l.center) == ME.ESTE for l in m.lagos_helados), "lagos helados en el este")
# castillo, casas, cabañas, campamentos y cuevas
c = m.castillo
comprobar(c.size == ME.CASTILLO and abs(c.centerx - g.centro.x) < 2 and c.bottom > g.rect.bottom - 600, "castillo al sur en el centro")
comprobar(len(m.casas) == len(ME.ALDEAS) * ME.CASAS_POR_ALDEA and all(g.zona_de(r.center) == ME.MEDIO for r in m.casas), "casas en el centro")
comprobar(len(m.cabanas_oscuras) == ME.CABANAS_OSCURAS and all(g.zona_de(r.center) == ME.OESTE for r in m.cabanas_oscuras),
          "cabañas de elfos oscuros en el oeste")
comprobar(len(m.campamentos) == 3 and all(g.zona_de(p) == ME.OESTE for p in m.campamentos), "3 campamentos goblin en el oeste")
comprobar(len(m.cuevas[ME.MEDIO]) == 3 and len(m.cuevas[ME.ESTE]) == 3
          and all(m.ovalo_cuevas.collidepoint(r.rect.center) for r in m.cuevas[ME.ESTE]), "3 cuevas en el centro y 3 en el ovalo del este")
# alcanzable a pie
rej = MAPA.Rejilla(m.charcos, v, m.rocas + m.estructuras, MAPA.RADIO_PERSONAJE, casa=False)
alc = rej.alcanzables(m.llegada)


def alcanzable(p):
    i, j = rej.celda_de(p)
    return bool(alc[j * rej.ancho + i])


comprobar(all(alcanzable(p) for p in m.patio_puntos), "el patio del castillo se alcanza por su puerta")
comprobar(all(alcanzable(p) for p in m.campamentos) and alcanzable(g.centro_zona(ME.ESTE)), "el oeste (por el hueco) y el este (por el hielo) se alcanzan")
bolsas = rej.bolsas(alc)
comprobar(not bolsas or bolsas[0][0] < MAPA.BOLSA_GRANDE, "sin zonas grandes aisladas (mayor %s px2)" % (bolsas[0][0] if bolsas else 0))

# ---- 3. Arboles
gig = [a for a in v.arboles if a.tipo == V.TIPO_GIGANTE]
comprobar(sum(g.zona_de(a.centro) == ME.MEDIO for a in gig) == 40 and sum(g.zona_de(a.centro) == ME.OESTE for a in gig) == 15,
          "40 gigantes en el centro y 15 en el oeste")
grande = V.ARBOL_COPA_BASE * V.ARBOL_ESCALA_MAX
comprobar(all(2.8 * grande <= a.radio_copa <= 3.2 * grande and a.indestructible for a in gig), "~3 veces un frondoso grande e indestructibles")
oeste = [a for a in v.arboles if g.zona_de(a.centro) == ME.OESTE and a.tipo != V.TIPO_GIGANTE]
comprobar(oeste and all(a.tipo == "frondoso" and a.escala >= 1.45 for a in oeste), "el oeste: todos como el EverTree (frondoso grande)")
comprobar(all(a.tipo == V.TIPO_PINO_NEVADO for a in v.arboles if g.zona_de(a.centro) == ME.ESTE), "el este: pinos nevados")
comprobar(not any(g.en_rio(a.centro) for a in v.arboles), "ningun arbol en el rio")
# indestructibles
fauna = SistemaFaunaElfica(LIMITE, m)
ctx = mundo.Contexto(m.rocas + m.estructuras, v, m.charcos, fauna, (0, 0, 1, 1))
gigante = gig[0]
normal = min((a for a in v.arboles if a.tipo != V.TIPO_GIGANTE), key=lambda a: (a.centro - gigante.centro).length())
DO.destruir(ctx, pygame.Vector2(gigante.centro), 400, todo=True)
comprobar(gigante in v.arboles, "un dominio no rompe el arbol gigante")
cerca_normal = [a for a in v.arboles if a.tipo != V.TIPO_GIGANTE and (a.centro - gigante.centro).length() < 300]
comprobar(not cerca_normal, "...y si los normales de alrededor")
otro = gig[1]
cuchilla = H.CuchillaCortante(otro.centro.x - 120, otro.centro.y, 1, 0, 30, 5, True, max_objetos=3)
for _ in range(20):
    cuchilla.avanzar([], [], v.arboles, [], LIMITE)
comprobar(otro in v.arboles and not cuchilla.activo, "Cortar se rompe contra el tronco gigante sin cortarlo")
estrella = H.CargaDeFuego()
j = HU.crear_humano(0, otro.centro, random.Random(1))
estrella._detonar(pygame.Vector2(otro.centro), 10, j, [], [], [], v.arboles, [])
comprobar(otro in v.arboles, "la explosion de la Estrella Ignea no rompe el gigante")
comprobar(v.en_bosque(g.punto(ME.ESTE)) and v.en_bosque(g.punto(ME.OESTE)) and v.en_bosque(g.centro), "todo el mapa es bosque (Pacto Botanico)")

# ---- 4. Oscuridad
p_oeste, p_medio, p_este = g.centro_zona(ME.OESTE), g.centro_zona(ME.MEDIO), g.centro_zona(ME.ESTE)
comprobar(abs(g.oscuridad(p_medio, 0.0) - 0.15) < 1e-9 and abs(g.oscuridad(p_medio, 0.4) - 0.5) < 1e-9
          and abs(g.oscuridad(p_medio, 0.9) - 0.9) < 1e-9, "centro: 15 % de dia; de noche +10 puntos hasta 90 %")
comprobar(abs(g.oscuridad(p_oeste, 0.0) - 0.6) < 1e-9 and abs(g.oscuridad(p_oeste, 0.9) - 0.9) < 1e-9
          and abs(g.oscuridad(p_oeste, 0.2) - 0.6) < 1e-9, "oeste: 60 % de dia y nunca menos de noche")
comprobar(g.oscuridad(p_este, 0.0) == 0.0 and abs(g.oscuridad(p_este, 0.6) - 0.6) < 1e-9, "este: la noche normal")
borde = pygame.Vector2(g.x_oeste(medio_y), medio_y)
comprobar(0.15 < g.oscuridad(borde, 0.0) < 0.6, "se funde al cruzar el borde")

# ---- 5. Fauna
animales = (fauna.venados + fauna.jabalies + fauna.zorros + fauna.lobos_solitarios + fauna.osos + fauna.cocodrilos
            + [l for man in fauna.manadas for l in man.lobos])
comprobar(animales and not any(g.zona_de(a.posicion) == ME.OESTE for a in animales), "ningun animal en el Bosque Oscuro")
comprobar(all(g.zona_de(a.posicion) == ME.MEDIO for a in fauna.jabalies), "jabalies solo en el centro")
comprobar(fauna.lobos_solitarios and all(g.zona_de(a.posicion) == ME.ESTE for a in fauna.lobos_solitarios), "lobos solitarios en el este")
comprobar(sum(isinstance(o, F.OsoBlanco) for o in fauna.osos) == 3 and sum(type(o) is F.Oso for o in fauna.osos) == 3, "3 osos y 3 osos blancos")
comprobar(fauna.cocodrilos and all(not getattr(c.charco, "es_rio", False) for c in fauna.cocodrilos), "cocodrilos en los lagos (no en el rio)")
comprobar(not any(g.zona_de(p.arbol.centro) == ME.OESTE for p in fauna.pajaros), "sin pajaros en el Bosque Oscuro")
zorro_este = next(z for z in fauna.zorros if z.zona_hogar == ME.ESTE)
fauna.en_su_zona(zorro_este)
comprobar(zorro_este.color == BLANCOS["Zorro"], "zorro blanco en el este")
lobo_este = next(l for man in fauna.manadas for l in man.lobos if l.zona_hogar == ME.ESTE)
fauna.en_su_zona(lobo_este)
comprobar(lobo_este.color in (BLANCOS["Lobo"], (248, 248, 252)), "lobo de manada blanco en el este")
comprobar(fauna.luciernagas_ahora(), "luciernagas de dia y de noche")
comprobar(all(fauna._punto_mariposa(pygame.Rect(g.rect.right - 3000, 2000, 2500, 2500)) is None for _ in range(30)),
          "ni mariposas ni luciernagas en el este")
venado = next(a for a in fauna.venados if a.zona_hogar == ME.MEDIO)
venado.posicion = pygame.Vector2(g.x_este(venado.posicion.y) + 50, venado.posicion.y)
fauna.en_su_zona(venado)
comprobar(g.zona_de(venado.posicion) == ME.MEDIO, "un animal que cruza el rio vuelve a su zona")

# ---- 6. Monstruos
mo = fauna.monstruos
comprobar(mo.es_noche() and mo.nivel == ME.NIVEL_ELFICO, "monstruos: siempre de noche, todos desde el principio")
for clase, zonas in MONSTRUOS.items():
    hay = {z: sum(type(x) is clase and g.zona_de(x.posicion) == z for x in mo.vivos) for z in ME.ZONAS}
    if clase in (M.RanaVenenosa, M.EspirituAgua):
        esperado = all(hay[z] <= zonas.get(z, 0) for z in ME.ZONAS) and hay[ME.MEDIO] > 0
    else:
        esperado = all(hay[z] == zonas.get(z, 0) for z in ME.ZONAS)
    comprobar(esperado, "%s por zonas: %s" % (clase.__name__, hay))
comprobar(len(mo.cabanas) == 6 and all(g.zona_de(c.posicion) == ME.OESTE for c in mo.cabanas), "6 cabañas goblin en los campamentos")
cerca_campamento = all(min((c.posicion - p).length() for p in m.campamentos) < ME.CAMPAMENTO_RADIO for c in mo.cabanas)
comprobar(cerca_campamento, "cada cabaña goblin en su campamento")
comprobar(sum(getattr(gr, "zona_hogar", None) == ME.ESTE for gr in mo.ogros) == 2
          and sum(getattr(gr, "zona_hogar", None) == ME.OESTE for gr in mo.ogros) == 2, "2 grupos de ogros en el este y 2 en el oeste")
infectadas = [c for c in mo.colonias if c.hongos_vivos()]
comprobar(sum(c.clase is M.AbominacionFungica for c in infectadas) == 3 and sum(c.clase is M.MicelioInfectado for c in infectadas) == 3
          and all(g.zona_de(c.centro) == ME.OESTE for c in mo.colonias), "hongos: 3 colonias de Micelio y 3 de Abominacion, en el oeste")
hongo = next(x for x in mo.vivos if isinstance(x, M.MicelioInfectado))
comprobar(hongo.noche, "los hongos tienen su fuerza de noche")
comprobar(any(isinstance(x, M.PlantaCarnivora) and x.devoradora for x in mo.vivos)
          and any(isinstance(x, M.PlantaCarnivora) and not x.devoradora for x in mo.vivos), "plantas carnivoras y devoradoras")
# nadie cruza el muro (ni por el hueco)
goblin = next(x for x in mo.vivos if isinstance(x, M.Goblin))
goblin.zona_hogar = ME.OESTE
goblin.posicion = pygame.Vector2(m.hueco_muro) + pygame.Vector2(200, 0)
fauna.en_su_zona(goblin)
comprobar(goblin.posicion.x < g.x_oeste(goblin.posicion.y), "un monstruo del oeste no sale por el hueco del muro")
rana = next(x for x in mo.vivos if isinstance(x, M.RanaVenenosa))
rana.posicion = pygame.Vector2(m.hueco_muro) - pygame.Vector2(200, 0)
fauna.en_su_zona(rana)
comprobar(rana.posicion.x > g.x_oeste(rana.posicion.y), "ni uno del centro entra al Bosque Oscuro")
# en el mapa principal todo sigue igual
LIMITE.configurar(*FORMA_PRINCIPAL)
comprobar(M.SistemaMonstruos.__init__ is not None and mo.max_cabanas == 6, "el mapa elfico tiene sus propios topes")

# ---- 7. Elfos del frio y oscuros
rng = random.Random(3)
normal_e, frio, oscuro = (EL.crear_elfo(0, (0, 0), rng, v_) for v_ in (None, "frio", "oscuro"))
comprobar(frio.vida == round(normal_e.vida * 1.2) and abs(frio.fuerza - normal_e.fuerza * 1.2) < 1e-9, "elfo del frio: 120 %")
comprobar(oscuro.vida == round(normal_e.vida * 1.6) and abs(oscuro.fuerza - normal_e.fuerza * 1.6) < 1e-9, "elfo oscuro: 160 %")
humano = HU.crear_humano(0, (0, 0), random.Random(2))
comprobar(FC.odio(normal_e, humano) == 0.30 and FC.odio(frio, humano) == 0.60 and FC.odio(oscuro, humano) == 1.0,
          "odio a los humanos: 30 / 60 / 100 %")
jugador_falso = type("J", (), {})()
comprobar(FC.odio(oscuro, jugador_falso) == 1.0, "el jugador cuenta como humano")
comprobar(FC.odio(oscuro, EL.crear_elfo(1, (0, 0), rng)) == 0.0 and FC.odio(frio, type("E", (), {"raza": FC.ENANOS})()) == 0.20,
          "a enanos y semihumanos como un elfo normal")
for e in (normal_e, frio, oscuro):
    e.nivel = 10
xp_n, mon_n = HU.recompensa_por_humano(normal_e)
xp_f, mon_f = HU.recompensa_por_humano(frio)
xp_o, mon_o = HU.recompensa_por_humano(oscuro)
comprobar(xp_f == round(xp_n * 1.2) and mon_f == round(mon_n * 1.2) and xp_o == round(xp_n * 1.6) and mon_o == round(mon_n * 1.6),
          "XP y monedas al 120 % y al 160 %")
objetivo = HU.crear_humano(1, (0, 0), random.Random(4))
EL.efecto_flecha(frio, objetivo)
comprobar(abs(objetivo.ralentizacion - 0.2) < 1e-9 and abs(objetivo.tiempo_ralentizacion - 2.0) < 1e-9, "flecha de hielo: -20 % 2 s")
objetivo.tiempo_ralentizacion = 0.5
EL.efecto_flecha(frio, objetivo)
comprobar(abs(objetivo.ralentizacion - 0.2) < 1e-9 and abs(objetivo.tiempo_ralentizacion - 2.0) < 1e-9, "no se suma: se renueva")
H.aplicar_ralentizacion(objetivo, 0.5)
EL.efecto_flecha(frio, objetivo)
comprobar(objetivo.ralentizacion == 0.5, "una ralentizacion mas fuerte se queda")
EL.efecto_flecha(oscuro, objetivo)
veneno = objetivo.veneno
comprobar(veneno is not None and veneno.activo, "flecha envenenada")
EL.efecto_flecha(oscuro, objetivo)
comprobar(objetivo.veneno is veneno, "el veneno no se suma ni se reinicia mientras dura")
vida = objetivo.vida
for _ in range(60 * 11):
    if objetivo.veneno is not None:
        objetivo.veneno.actualizar(1 / 60, objetivo)
comprobar(abs((vida - objetivo.vida) - EL.VENENO_TOTAL) < 0.6 or objetivo.vida <= 1, "veneno de 1 por segundo durante 10 s: %.1f" % (vida - objetivo.vida))
goblin2 = M.Goblin(0, 0, M.CabanaGoblin(pygame.Vector2(0, 0)))
comprobar(not FC.puede_atacar_animal(oscuro, goblin2) and FC.puede_atacar_animal(normal_e, goblin2), "los elfos oscuros no atacan monstruos")
lobo = F.LoboSolitario(0, 0)
comprobar(FC.puede_atacar_animal(oscuro, lobo), "...pero si a los animales hostiles")
capturados = []


class Espia:
    vivo, invisible, posicion = True, False, pygame.Vector2(0, 0)

    def actualizar(self, dt, jugador, objetivos, sistema):
        capturados.append(list(objetivos))


LIMITE.configurar(ME.ANCHO_ELFICO, ME.ALTO_ELFICO)
antes = mo.vivos
mo.vivos = [Espia()]
mo.actualizar(1 / 60, humano, pygame.Rect(-100, -100, 200, 200), [oscuro, humano])
mo.vivos = antes
comprobar(capturados and oscuro not in capturados[0] and humano in capturados[0], "los monstruos no atacan a los elfos oscuros")
terr = EL.Territorio(g, ME.OESTE)
oscuro.territorio = terr
oscuro.posicion = pygame.Vector2(g.centro)
mundo.quedarse_en_territorio(oscuro)
comprobar(g.zona_de(oscuro.posicion) == ME.OESTE, "un elfo oscuro no sale del Bosque Oscuro")
LIMITE.configurar(*FORMA_PRINCIPAL)

print("FALLOS:", len(fallos))
