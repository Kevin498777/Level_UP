"""Pruebas sin ventana de la Fase 5 del plan de NPC (facciones, odio y fauna).

- Probabilidades: 10 000 tiradas por pareja de razas dan el porcentaje de la matriz (+-2 %), y
  10 000 encuentros reales (actualizar_odio) entre un elfo y un humano dan el 30 % (+-2 %).
- Encuentros: a la vista y sin pelear empieza la pelea; lejos, de la misma raza, ya peleando o
  hacia un humano (que no odia) nunca.
- Sin fuego amigo: los enemigos de un NPC no incluyen a los de su raza (el jugador si).
- Fauna: un oso no ataca a un enano (y si a un humano); ningun animal ataca al guardian; un elfo
  no caza venados pero si lobos; un enano no ataca osos.
- Defensa y memoria: golpeado, se defiende; pasado AGRESION_MEMORIA deja de perseguir.
- Tus sombras: el NPC herido por una sombra tuya (contigo lejos) se defiende de la sombra y solo
  entonces la tiene por enemiga; el maniqui, los vendedores y la tumba nunca son sus enemigos.
- Peleas lejos de la camara: uno muere, el otro gana XP; gana mas a menudo el mas fuerte.
Uso: python -B pruebas/unitarias/test_fase5.py"""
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
from juego.terreno import mapa
from juego.criaturas import fauna as F
from juego.npc import cerebro as CB
from juego.npc import humanos as HU
from juego.npc import facciones as FC
from juego.equipo import habilidades as H
from juego.equipo import talismanes as TL
from juego.terreno.navegacion import ColaRutas, Navegador
from juego.personajes.personaje import Personaje
from juego.terreno.spawn import Casa
from juego.nucleo.limite_mundo import LIMITE

fallos = []
DT = 1 / 60


def comprobar(cond, texto):
    print(("OK   " if cond else "FALLO ") + texto)
    if not cond:
        fallos.append(texto)


datos = mapa.leer("principal")
charcos, veg, rocas = mapa.construir(datos)
rocas.extend(Casa(mundo.CENTRO_MUNDO).paredes)
fauna = F.SistemaFauna(LIMITE, veg, charcos, rocas)
ctx = mundo.Contexto(rocas, veg, charcos, fauna, (0, 0, mundo.TAMANO_MUNDO, mundo.TAMANO_MUNDO))
ctx.rejilla_paso = mundo.cargar_rejilla_paso("principal", charcos, veg, rocas)
ctx.cola_rutas = ColaRutas(ctx.rejilla_paso)
rng = random.Random(21)
jugador = Personaje("Jugador", -99999, -99999, 1, 1, 30, 2, 100, 0, (0, 0, 255), [], None)


def npc(raza, punto, tipo=None, nivel=1, cerebro=True):
    """Un NPC de prueba de la raza indicada (por ahora todos se crean como humanos)."""
    p = HU.crear_humano(0, punto, rng)
    p.raza = raza
    if tipo:
        p.tipo_raza = tipo
    for _ in range(nivel - 1):
        p.subir_nivel()
    cb = CB.CerebroBot(Navegador(ctx.cola_rutas), random.Random(rng.random())) if cerebro else None
    if cb is not None:
        cb._gastar_puntos(p)
    ctx.agregar_combatiente(p, cb)
    return p


def limpiar():
    ctx.combatientes = []
    ctx.t_odio = 0.0


# ------------------------------------------------------------ 1. Probabilidades
print("--- Probabilidades de la matriz")
for clave, fila in FC.ODIO.items():
    raza, _, tipo = clave.partition(":")
    de = type("P", (), {"raza": raza, "tipo_raza": tipo or None,
                        "clave_odio": clave if raza == FC.ELFOS and tipo else None})()   # variantes del Mapa Elfico
    for hacia_raza, p in fila.items():
        hacia = type("P", (), {"raza": hacia_raza})()
        r = random.Random(hash(clave + hacia_raza) & 0xffff)
        frec = sum(FC.tirar_odio(de, hacia, r) for _ in range(10000)) / 10000
        comprobar(abs(frec - p) <= 0.02, "%s -> %s: %.3f (matriz %.2f)" % (clave, hacia_raza, frec, p))
comprobar(FC.odio(type("P", (), {"raza": "Elfos"})(), jugador) == FC.ODIO[FC.ELFOS][FC.HUMANOS],
          "el jugador cuenta como humano para el odio")
comprobar(all(not FC.ODIO[r] or not any(FC.ODIO[r].values()) for r in (FC.HUMANOS, FC.GUARDIAN)),
          "humanos y guardian no odian a nadie")
semi = [FC.odio(type("P", (), {"raza": "Enanos"})(), type("P", (), {"raza": "Semihumanos", "tipo_raza": t})())
        for t in FC.TIPOS_SEMIHUMANO]
comprobar(len(set(semi)) == 1 and semi[0] == 0.10, "el odio de los enanos vale igual para los 4 semihumanos (10 %)")

# ------------------------------------------------------------ 2. Encuentros
print("--- Encuentros")
base = pygame.Vector2(LIMITE.centro) + pygame.Vector2(2500, 2500)
limpiar()
elfo = npc(FC.ELFOS, base)
humano = npc(FC.HUMANOS, base + pygame.Vector2(300, 0))
r = random.Random(4)
peleas = 0
N = 10000
for _ in range(N):
    for c in (elfo, humano):
        c.t_agresor, c.ultimo_agresor = 0.0, None
    ctx.t_odio = FC.ODIO_CADA
    peleas += bool(mundo.actualizar_odio(ctx, jugador, 0.0, r))
comprobar(abs(peleas / N - 0.30) <= 0.02, "elfo y humano a la vista: el elfo empieza la pelea el %.1f %% (30 %%)" % (100 * peleas / N))
comprobar(elfo.ultimo_agresor is humano or elfo.t_agresor == 0, "cuando empieza, el elfo toma al humano por objetivo")

seguro = type("R", (), {"random": lambda s: 0.0})()     # toda tirada sale
for c in (elfo, humano):
    c.t_agresor, c.ultimo_agresor = 0.0, None
ctx.t_odio = FC.ODIO_CADA - DT
comprobar(not mundo.actualizar_odio(ctx, jugador, DT / 2, seguro), "no tira antes de %g s" % FC.ODIO_CADA)
r_peleas = mundo.actualizar_odio(ctx, jugador, DT, seguro)
comprobar(r_peleas == [(elfo, humano)] and humano.t_agresor == 0, "a %g s tira: el elfo va a por el humano (el humano aun no)" % FC.ODIO_CADA)
elfo.cerebro(elfo, ctx, jugador)
comprobar(elfo.cerebro.estado == CB.DEFENDERSE and elfo.cerebro.agresor is humano, "el cerebro del elfo lo persigue")
for c in (elfo, humano):
    c.t_agresor, c.ultimo_agresor = 0.0, None
humano.posicion = base + pygame.Vector2(FC.ODIO_DISTANCIA + 50, 0)
ctx.t_odio = FC.ODIO_CADA
comprobar(not mundo.actualizar_odio(ctx, jugador, 0.0, seguro), "a %d px (fuera de la vista) no pelean" % (FC.ODIO_DISTANCIA + 50))
humano.posicion = base + pygame.Vector2(300, 0)
humano.t_agresor = 3.0
ctx.t_odio = FC.ODIO_CADA
comprobar(not mundo.actualizar_odio(ctx, jugador, 0.0, seguro), "si el otro ya esta peleando, no")
humano.t_agresor = 0.0
limpiar()
h1 = npc(FC.HUMANOS, base)
h2 = npc(FC.HUMANOS, base + pygame.Vector2(200, 0))
e1 = npc(FC.ELFOS, base + pygame.Vector2(-200, 0))
e2 = npc(FC.ELFOS, base + pygame.Vector2(-250, 80))
e2.posicion = pygame.Vector2(e1.posicion) + pygame.Vector2(0, 150)
for c in (h1, h2):
    c.posicion = pygame.Vector2(base) + pygame.Vector2(5000, 0) + (c.posicion - base)
ctx.t_odio = FC.ODIO_CADA
comprobar(not mundo.actualizar_odio(ctx, jugador, 0.0, seguro), "dos elfos juntos nunca se pelean (misma raza)")
for c in (h1, h2):
    c.posicion = pygame.Vector2(base) + (c.posicion - base - pygame.Vector2(5000, 0))
e1.posicion = base + pygame.Vector2(-5000, 0)
e2.posicion = base + pygame.Vector2(-5000, 150)
ctx.t_odio = FC.ODIO_CADA
comprobar(not mundo.actualizar_odio(ctx, jugador, 0.0, seguro), "los humanos no empiezan peleas (odio 0)")

# ------------------------------------------------------------ 3. Sin fuego amigo
print("--- Sin fuego amigo")
enemigos = mundo.enemigos_de(h1, ctx, jugador, [])
comprobar(h2 not in enemigos, "un humano no hiere a otro humano")
jugador.posicion = base + pygame.Vector2(100, 100)
enemigos = mundo.enemigos_de(h1, ctx, jugador, [])
comprobar(jugador in enemigos, "pero si al jugador (si le ataca, se defiende de el)")
e1.posicion = base + pygame.Vector2(-150, 0)
comprobar(e1 in mundo.enemigos_de(h1, ctx, jugador, []), "y a los de otra raza")
# Onda Sonora de un humano: dana al elfo, no al otro humano
h1.posicion, h2.posicion, e1.posicion = pygame.Vector2(base), base + pygame.Vector2(90, 0), base + pygame.Vector2(-90, 0)
jugador.posicion = pygame.Vector2(-99999, -99999)
onda = H.crear_habilidad("Onda Sonora")
onda.asignar_tecla(pygame.K_2, "2")
h1.habilidades = [onda]
h1.energia = h1.energia_max
vida_h2, vida_e1 = h2.vida, e1.vida
h1.pulsar_habilidad(onda)
for _ in range(int(3 / DT)):
    mundo.actualizar_combatiente(h1, ctx, DT, jugador, [])
comprobar(h2.vida == vida_h2 and e1.vida < vida_e1, "la Onda Sonora de un humano dana al elfo (%.1f -> %.1f) y no al otro humano (%.1f)"
          % (vida_e1, e1.vida, h2.vida))

# ------------------------------------------------------------ 4. Fauna
print("--- Relacion con la fauna")
limpiar()


def ataque_de_animal(animal, raza, segundos=8.0):
    """Pone a un NPC de 'raza' pegado a 'animal' y devuelve la vida que le quita en 'segundos'."""
    limpiar()
    p = npc(raza, animal.posicion + pygame.Vector2(45, 0), cerebro=False)
    p.vida_max = p.vida = 1000
    v0 = p.vida
    vista = pygame.Rect(0, 0, 3000, 3000)
    vista.center = (round(animal.posicion.x), round(animal.posicion.y))
    for _ in range(int(segundos / DT)):
        p.vida = max(p.vida, 1)
        fauna.actualizar(DT, jugador, vista, (), ctx.combatientes)
    return v0 - p.vida


oso = next(o for o in fauna.osos if o.vivo)
dano_humano = ataque_de_animal(oso, FC.HUMANOS)
oso = next(o for o in fauna.osos if o.vivo)
for o in fauna.osos:
    o.estado = getattr(o, "estado", "")
dano_enano = ataque_de_animal(oso, FC.ENANOS)
comprobar(dano_humano > 0 and dano_enano == 0, "un oso pegado a un humano le ataca (-%.0f) y a un enano no (-%.0f)" % (dano_humano, dano_enano))
lobo = F.LoboSolitario(base.x + 3000, base.y)
fauna.lobos_solitarios.append(lobo)
dano_humano = ataque_de_animal(lobo, FC.HUMANOS)
lobo2 = F.LoboSolitario(base.x + 3000, base.y + 1500)
fauna.lobos_solitarios.append(lobo2)
dano_guardian = ataque_de_animal(lobo2, FC.GUARDIAN)
comprobar(dano_humano > 0 and dano_guardian == 0, "un lobo solitario ataca a un humano (-%.0f) y nunca al guardian (-%.0f)" % (dano_humano, dano_guardian))

limpiar()
elfo = npc(FC.ELFOS, base, nivel=15)
venado = F.Venado(base.x + 150, base.y)
lobo = F.LoboSolitario(base.x - 150, base.y)
comprobar(not elfo.cerebro._cazable(elfo, venado, True) and elfo.cerebro._cazable(elfo, lobo, True),
          "un elfo no caza venados y si lobos")
enemigos = mundo.enemigos_de(elfo, ctx, jugador, [venado, lobo])
comprobar(venado not in enemigos and lobo in enemigos, "sus flechas no hieren al venado (no es su objetivo)")
enano = npc(FC.ENANOS, base + pygame.Vector2(0, 300), nivel=20)
osito = F.Oso.__new__(F.Oso)
osito.posicion, osito.vivo, osito.vida = pygame.Vector2(enano.posicion), True, 100
comprobar(not FC.puede_atacar_animal(enano, osito) and not enano.cerebro._cazable(enano, osito, True)
          and osito not in mundo.enemigos_de(enano, ctx, jugador, [osito]), "un enano no ataca osos")
comprobar(osito not in enano.cerebro._amenazas(enano, type("C", (), {"fauna": type("Fz", (), {"animales_con_vida": lambda s, z: [osito]})()})(), 700),
          "y no le parecen una amenaza")

# ------------------------------------------------------------ 5. Defensa y memoria
print("--- Defensa y memoria")
limpiar()
humano = npc(FC.HUMANOS, base)
elfo = npc(FC.ELFOS, base + pygame.Vector2(60, 0))
elfo.herramienta.activa = True
mundo.golpear_personaje(elfo, humano, 1, elfo.herramienta)
humano.cerebro(humano, ctx, jugador)
comprobar(humano.ultimo_agresor is elfo and humano.cerebro.estado == CB.DEFENDERSE, "golpeado, se defiende de quien le golpeo")
for _ in range(int((TL.AGRESION_MEMORIA + 0.5) / DT)):
    humano.sombras_anillo.actualizar(DT, humano)
humano.cerebro(humano, ctx, jugador)
comprobar(humano.cerebro.estado != CB.DEFENDERSE and humano.cerebro.agresor is None,
          "pasados %g s sin mas golpes deja de perseguir (%s)" % (TL.AGRESION_MEMORIA, humano.cerebro.estado))
elfo.ultimo_agresor, elfo.t_agresor = humano, 1.0
humano.actualizar_invulnerabilidad(1.0)        # ya paso la invulnerabilidad del golpe anterior
mundo.golpear_personaje(elfo, humano, 1, elfo.herramienta)
comprobar(elfo.t_agresor == TL.AGRESION_MEMORIA, "mientras sigue golpeando a su objetivo no lo olvida")

# ------------------------------------------------------------ 6. Tus sombras, maniqui, vendedores y tumba
print("--- Tus sombras")
limpiar()
humano = npc(FC.HUMANOS, base)
lobos = H.crear_habilidad("Invocar Lobos")
jugador.habilidades = [lobos]
jugador.posicion = base + pygame.Vector2(600, 0)
sombra = H.Lobo(base.x + 40, base.y, 30, 3, 2)
lobos.lobos = [sombra]
comprobar(sombra not in mundo.enemigos_de(humano, ctx, jugador, []), "tus sombras no son sus enemigas si no le atacan")
quien = mundo.agresor_del_jugador(humano, jugador)
comprobar(quien is sombra, "herido en tu turno contigo lejos: le ataco tu sombra")
TL.marcar_agresor(humano, quien)
comprobar(sombra in mundo.enemigos_de(humano, ctx, jugador, []), "entonces puede atacarla")
comprobar(mundo.es_del_jugador(sombra, jugador), "y si muere por ella, la recompensa es tuya")
jugador.posicion = base + pygame.Vector2(60, 0)
comprobar(mundo.agresor_del_jugador(humano, jugador) is jugador, "contigo al lado, el agresor eres tu")
enemigos = mundo.enemigos_de(humano, ctx, jugador, [])
comprobar(not any(type(e).__name__ in ("Maniqui", "Vendedor", "Tumba") for e in enemigos),
          "el maniqui, los vendedores y la tumba nunca son sus enemigos")
jugador.habilidades = []

# ------------------------------------------------------------ 7. Peleas lejos de la camara
print("--- Peleas lejos")
gana_fuerte = 0
odio_previo = FC.ODIO["Semihumanos:lobo"][FC.HUMANOS]
FC.ODIO["Semihumanos:lobo"][FC.HUMANOS] = 1.0         # que siempre pelee: se mide quien gana
for k in range(2000):
    limpiar()
    fuerte = npc("Semihumanos", base, tipo="lobo", nivel=15, cerebro=False)
    fuerte.vida_max = fuerte.vida = 120
    fuerte.fuerza = 4
    debil = npc(FC.HUMANOS, base + pygame.Vector2(200, 0), nivel=1, cerebro=False)
    xp0 = (fuerte.nivel, fuerte.xp)
    res = mundo.resolver_peleas_lejos([fuerte, debil], random.Random(k))
    if k == 0:
        comprobar(len(res) == 1 and res[0][1].vida == 0 and res[0][0].vida > 0, "pelean: uno muere y el otro queda herido")
    gana_fuerte += bool(res) and res[0][0] is fuerte
FC.ODIO["Semihumanos:lobo"][FC.HUMANOS] = odio_previo
pf, pd = mundo.poder_npc(fuerte), mundo.poder_npc(debil)
comprobar(abs(gana_fuerte / 2000 - pf / (pf + pd)) < 0.03,
          "gana el mas fuerte el %.0f %% de las veces (esperado %.0f %%)" % (100 * gana_fuerte / 2000, 100 * pf / (pf + pd)))
limpiar()
a = npc(FC.ELFOS, base, nivel=5, cerebro=False)
b = npc(FC.HUMANOS, base + pygame.Vector2(200, 0), nivel=4, cerebro=False)
antes = {id(a): (a.nivel, a.xp), id(b): (b.nivel, b.xp)}
res = mundo.resolver_peleas_lejos([a, b], seguro)
g, p = res[0]
comprobar(g.nivel > antes[id(g)][0] or g.xp > antes[id(g)][1], "el ganador gana XP (%d x nivel del perdedor)" % mundo.XP_POR_NPC_LEJOS)
limpiar()
c1 = npc(FC.HUMANOS, base, cerebro=False)
c2 = npc(FC.HUMANOS, base + pygame.Vector2(100, 0), cerebro=False)
comprobar(not mundo.resolver_peleas_lejos([c1, c2], seguro), "dos humanos lejos no se pelean")

print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
sys.exit(1 if fallos else 0)
