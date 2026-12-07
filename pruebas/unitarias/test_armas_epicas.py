# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Armas epicas (Fase D): Hacha de batalla, Ballesta, Dagas del tirano y Orbe magico
import math
import pygame
pygame.init(); pygame.display.set_mode((1, 1))
from juego.equipo import habilidades as H; from juego.equipo import herramientas as T; from juego.nucleo import mundo as M; from juego.equipo import talismanes as TL
from juego.personajes.personaje import Personaje

DT = 1 / 60
fallos = []
def comprobar(c, m):
    print(("OK   " if c else "FALLO"), m)
    if not c: fallos.append(m)
def nuevo(arma, habs=()):
    j = Personaje("T", 0, 0, 1, 1, 30, 2, 50, 0, (0, 0, 255), [H.crear_habilidad(n) for n in habs], T.crear_herramienta(arma), 0)
    j.herramienta.activa = True; j.angulo = 0.0        # mira al norte
    return j
def al_maximo(arma):
    while arma.nivel < arma.nivel_max: arma.subir_nivel()
    return arma
class Enemigo:
    vivo = True
    def __init__(self, x, y, radio=15): self.posicion = pygame.Vector2(x, y); self.radio = radio; self.golpes = []; self.empuje = 0
    def recibir_dano(self, d, tipo="fisico", direccion=None): self.golpes.append(d); return d
    def aplicar_empuje(self, direccion, puntos): self.empuje += puntos
def pasar(j, segundos, *enemigos, dt=DT):
    for _ in range(round(segundos / dt)): M.combatiente_golpes(j, dt, enemigos)

# Valores de 01_Armas.md
ESPERADO = {  # daño, freno, durabilidad, cadencia, empuje
    "Hacha de batalla": ((10, 0.5, 200, 1.5), (20, 0.1, 300, 2.5), 10),
    "Ballesta": ((4, 0.1, 300, 0), (8, -0.2, 500, 0), 20),
    "Dagas del tirano": ((3, 0.1, 300, 3), (6, -0.3, 600, 5), 10),
    "Orbe mágico": ((0, 0.15, 70, 0), (0, 0, 150, 0), 0),
}
def valores(a): return (a.multiplicador_dano, a.debuff_velocidad, a.durabilidad_max, a.cadencia)
for nombre, (ini, fin, empuje) in ESPERADO.items():
    a = T.crear_herramienta(nombre)
    comprobar(a.nombre == nombre and a.rareza == TL.EPICO and a.costo_mejora == 3 and a.puntos_empuje == empuje
              and valores(a) == ini and valores(al_maximo(a)) == fin and a.nivel == 5, "%s: valores de nivel 1 y 5" % nombre)
    comprobar(nombre not in T.HERRAMIENTAS_INICIALES, "%s: no se elige al crear el personaje" % nombre)

# --- Hacha: gira al mantener, acelera hasta el tope y da un golpe por vuelta a cada uno
def girar(segundos, dt=DT, n=8, radio=15):
    j = nuevo("Hacha de batalla"); al_maximo(j.herramienta); j.mantiene_ataque = True
    corro = [Enemigo(50 * math.sin(math.tau * i / n), -50 * math.cos(math.tau * i / n), radio) for i in range(n)]
    j.herramienta.desgastar = lambda c=1: None
    vueltas = 0.0
    for _ in range(round(segundos / dt)):
        M.combatiente_golpes(j, dt, corro); vueltas += j.herramienta.barrido / 360
    return j, corro, vueltas
j, corro, vueltas = girar(1.5)
comprobar(all(abs(len(e.golpes) - vueltas) <= 1.01 for e in corro) and vueltas > 1.5, "Hacha: golpea alrededor, una vez por vuelta (%.1f vueltas)" % vueltas)
comprobar(corro[0].golpes[0] == 40 and corro[0].empuje == 10 * len(corro[0].golpes), "Hacha: 20 x Fuerza y empuje 10")
giro_medio = j.herramienta.giro
j, corro, vueltas = girar(10)
comprobar(0.4 < giro_medio < 1 and j.herramienta.giro == 1, "Hacha: empieza despacio y llega al tope")
comprobar(abs(j.herramienta.barrido - 360 * 2.5 * DT) < 1e-6, "Hacha: tope de 2.5 vueltas por segundo")
j, corro, vueltas = girar(10, dt=1 / 20, n=12, radio=8)
comprobar(all(abs(len(e.golpes) - vueltas) <= 1.01 for e in corro), "Hacha: a 20 FPS no se salta a nadie")
j.mantiene_ataque = False; pasar(j, 0.5); antes = [len(e.golpes) for e in corro]; pasar(j, 1, *corro)
comprobar(not j.herramienta.golpeando and antes == [len(e.golpes) for e in corro], "Hacha: al soltar deja de girar y de golpear")
def golpes_en(segundos, pulsando):
    j = nuevo("Hacha de batalla"); e = Enemigo(50, 0)
    for f in range(round(segundos / DT)):
        j.mantiene_ataque = pulsando(f); M.combatiente_golpes(j, DT, [e])
    return len(e.golpes)
pulsando = max(golpes_en(15, lambda f: f % periodo < max(1, periodo - 12)) for periodo in (24, 60, 101, 112, 130, 200))
mantener = golpes_en(15, lambda f: True)
comprobar(pulsando < mantener, "Hacha: soltar y volver a pulsar no pega mas que mantener (%d y %d golpes)" % (pulsando, mantener))
j = nuevo("Hacha de batalla"); j.mantiene_ataque = True; pasar(j, 0.5); j.herramienta.toggle(); e = Enemigo(50, 0); pasar(j, 1, e)
comprobar(not e.golpes and not j.herramienta.golpeando, "Hacha: guardarla corta el giro")

# --- Ballesta: dispara al pulsar, 0.4 s entre disparos, llena el carcaj con energia
j = nuevo("Ballesta"); b = j.herramienta
comprobar(b.flechas == 50 and b.costo_flechas == 10, "Ballesta nv1: 50 flechas, llenar cuesta 10")
for _ in range(60): j.pulsar_ataque(); j.soltar_ataque(); b.actualizar(DT, j)
comprobar(len(j.proyectiles) == 3 and b.flechas == 47, "Ballesta: 60 pulsaciones en 1 s = 3 disparos (0.4 s entre ellos)")
p = j.proyectiles[0]; comprobar((p.dano, p.alcance, p.puntos_empuje) == (8, 300, 20), "Ballesta: daño y alcance maximos")
b.flechas = 3; en = j.energia
comprobar(b.comprar_flechas(j) and b.flechas == 50 and j.energia == en - 10 and not b.comprar_flechas(j), "Ballesta: comprar llena el carcaj")
al_maximo(b); comprobar(b.capacidad_carcaj == 100 and b.costo_flechas == 30, "Ballesta nv5: 100 flechas, llenar cuesta 30")
b.flechas = 0; b.actualizar(1, j); n = len(j.proyectiles); j.pulsar_ataque(); comprobar(len(j.proyectiles) == n, "Ballesta: sin flechas no dispara")
j = nuevo("Arco"); j.cadencia = 1.0; comprobar(not j.herramienta.atacar(j), "Arco: no 'golpea' aunque el personaje tenga cadencia")

# --- Dagas del tirano: furia
j = nuevo("Dagas del tirano"); d = j.herramienta; j.mantiene_ataque = True
pasar(j, 50); comprobar(abs(d.furia - 50) < 0.5, "Dagas: +1 de furia por segundo atacando, sin acertar")
j.mantiene_ataque = False; pasar(j, 10.5); comprobar(abs(d.furia - 40) < 0.6, "Dagas: -1 por segundo sin atacar")
j.mantiene_ataque = True; j.actualizar_velocidad(); vel = j.velocidad; dano = d.calcular_dano(j)
while d.t_furia <= 0: pasar(j, DT)
j.actualizar_velocidad()
comprobar((j.vida_max, j.vida) == (33, 33) and d.calcular_dano(j) == round(dano * 1.1, 2) and abs(j.velocidad - vel - 0.1) < 1e-6,
          "Dagas: furia con +10 % de vida, daño y velocidad")
j.vida = 10
for _ in range(4): d.toggle(); pasar(j, 0.6)
comprobar(j.vida == 10 and j.vida_max == 33, "Dagas: guardarlas y sacarlas en furia no cura")
d.toggle(); pasar(j, 0.6); comprobar(j.vida_max == 30, "Dagas guardadas: sin el extra"); d.toggle()
pasar(j, 10); comprobar(d.t_furia == 0 and j.vida_max == 30 and d.recarga_furia > 0 and d.furia == 0, "Dagas: la furia dura 10 s y entra en recarga sin cargarse")
pasar(j, 20); comprobar(d.recarga_furia == 0 and d.furia > 0, "Dagas: tras 20 s vuelve a cargarse")

# Con el anillo de sacrificio: recalcular anillos en plena furia no cambia la vida final
j = nuevo("Dagas del tirano"); j.talismanes.agregar_anillo("sacrificio"); j.talismanes.equipar("sacrificio"); j.recalcular_talismanes()
base = j.vida_max; j.herramienta.t_furia = 5.0; pasar(j, 0.1); furia = j.vida_max; j.recalcular_talismanes(); pasar(j, 6)
comprobar(base < 30 and furia > base and j.vida_max == base, "Dagas con anillo de sacrificio: la vida vuelve a su valor (%g)" % base)

# --- Orbe magico
j = nuevo("Orbe mágico", ("Disparo Veloz",)); o = j.herramienta; pasar(j, DT)
comprobar(j.energia_max == 70 and j.energia == 50, "Orbe: +20 de energia maxima (no la llena)")
comprobar(j.potenciar_magico(100) == 130, "Orbe nv1: +30 % de daño magico")
pasar(j, 3.05); comprobar(j.energia == 56, "Orbe: +2 de energia por segundo")
pasar(j, 20); comprobar(j.energia == 70, "Orbe: no pasa del maximo")
dur = o.durabilidad; j.habilidades[0].intentar_activar(j); comprobar(o.durabilidad == dur - 1, "Orbe: -1 por habilidad de daño magico")
j.energia = 70; o.toggle(); pasar(j, DT); comprobar((j.energia, j.energia_max, j.potenciar_magico(100)) == (50, 50, 100), "Orbe guardado: sin extras")
o.toggle(); o.tiempo_transcurrido_toggle = 1; o.toggle(); pasar(j, DT); al_maximo(o); comprobar(j.potenciar_magico(100) == 250, "Orbe nv5: +150 %")
j.agregar_herramienta("Ballesta"); j.equipar_herramienta(j.coleccion_herramientas[1]); pasar(j, DT)
comprobar(j.energia_max == 50, "Cambiar de arma quita la energia del Orbe")

# Panel y dibujo (captura)
sup = pygame.Surface((1150, 560)); sup.fill((70, 110, 70))
for i, nombre in enumerate(ESPERADO):
    j = nuevo(nombre); j.posicion.update(380 + i * 190, 120); j.angulo = 30.0
    j.puntos_mejora = 3; j.herramienta.dibujar(sup, j); pygame.draw.circle(sup, j.color, j.posicion, j.radio)
    j.mantiene_ataque = True
    if nombre == "Dagas del tirano": j.herramienta.t_furia = 8.0
    pasar(j, 0.3); j.posicion.y = 300; j.herramienta.dibujar(sup, j); pygame.draw.circle(sup, j.color, j.posicion, j.radio)
pygame.image.save(sup, _os.path.join(_sys.argv[2], "armas_epicas.png"))

print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
_sys.exit(1 if fallos else 0)
