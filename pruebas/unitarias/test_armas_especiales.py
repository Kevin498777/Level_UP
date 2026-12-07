# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Calidad de las armas (Fase A): niveles, costes, creacion, NPC, Gacha por rareza y anillo del ladron
# Armas especiales (Fase B): Martillo de guerra, Lanza, Baculo y Arco Elfico
import pygame
pygame.init(); pygame.display.set_mode((1, 1))
from juego.equipo import habilidades as H; from juego.equipo import herramientas as T; from juego.nucleo import mundo as M; from juego.equipo import talismanes as TL
from juego.personajes.personaje import Personaje

fallos = []
def comprobar(c, m):
    print(("OK   " if c else "FALLO"), m)
    if not c: fallos.append(m)
def nuevo(arma, habs=()):
    j = Personaje("T", 0, 0, 1, 1, 30, 2, 500, 0, (0, 0, 255), [H.crear_habilidad(n) for n in habs], T.crear_herramienta(arma), 0)
    j.herramienta.activa = True; j.angulo = 0.0        # mira al norte
    return j
def al_maximo(arma):
    while arma.nivel < arma.nivel_max: arma.subir_nivel()
    return arma
class Enemigo:
    vivo, radio = True, 15
    def __init__(self, x, y): self.posicion = pygame.Vector2(x, y); self.dano = 0; self.empuje = 0
    def recibir_dano(self, d, tipo="fisico", direccion=None): self.dano += d; return d
    def aplicar_empuje(self, direccion, puntos): self.empuje += puntos
def golpear(j, *enemigos):
    j.herramienta.tiempo_desde_golpe = 999
    j.herramienta.atacar(j)
    for _ in range(15): M.combatiente_golpes(j, 0.016, enemigos)

# Valores de 01_Armas.md
ESPERADO = {  # daño, freno, durabilidad, cadencia, empuje
    "Martillo de guerra": ((4, 0.6, 150, 1), (8, 0.2, 200, 2), 0),
    "Lanza": ((4, 0.3, 200, 1.4), (7, 0.05, 250, 2), 4),
    "Báculo": ((0, 0.2, 50, 0), (0, 0.05, 120, 0), 0),
    "Arco Élfico": ((10, 0.2, 150, 0), (20, -0.1, 200, 0), 30),
}
def valores(a): return (a.multiplicador_dano, a.debuff_velocidad, a.durabilidad_max, a.cadencia)
for nombre, (ini, fin, empuje) in ESPERADO.items():
    a = T.crear_herramienta(nombre)
    comprobar(a.nombre == nombre and a.rareza == TL.ESPECIAL and a.costo_mejora == 2 and a.puntos_empuje == empuje
              and valores(a) == ini and valores(al_maximo(a)) == fin and a.nivel == 10, "%s: valores de nivel 1 y 10" % nombre)

# Lanza: doble alcance que el Mandoble y solo hacia delante
def alcance(nombre):
    j = nuevo(nombre); j.herramienta.atacar(j); lejos = 0
    for _ in range(12):
        j.herramienta.actualizar(0.016, j)
        if j.herramienta.golpeando: lejos = max([lejos] + [-h.top for h in j.herramienta.obtener_hitboxes()])
    return lejos
lanza, mandoble = alcance("Lanza"), alcance("Mandoble")
comprobar(1.95 <= lanza / mandoble <= 2.05, "Lanza: doble alcance que el Mandoble (%d y %d px)" % (lanza, mandoble))
j = nuevo("Lanza"); delante, lado = Enemigo(0, -105), Enemigo(-60, -60)
golpear(j, delante, lado)
comprobar(delante.dano == 8 and lado.dano == 0, "Lanza: golpea delante y no a los lados")
j = nuevo("Lanza"); j.angulo = 45.0; delante, lado = Enemigo(74, -74), Enemigo(10, -80)
golpear(j, delante, lado)
comprobar(delante.dano == 8 and lado.dano == 0, "Lanza en diagonal: tampoco golpea a los lados")

# Martillo: golpe entero de frente, onda al 50 % alrededor y un pequeño empuje
j = nuevo("Martillo de guerra"); dur = j.herramienta.durabilidad
delante, cerca, lejos = Enemigo(0, -45), Enemigo(60, -60), Enemigo(0, -200)
golpear(j, delante, cerca, lejos)
comprobar((delante.dano, cerca.dano, lejos.dano) == (8, 4, 0), "Martillo: 8 de frente, 4 en la onda, nada lejos")
comprobar((delante.empuje, cerca.empuje, lejos.empuje) == (6, 6, 0), "Martillo: la onda empuja un poco a los dos")
comprobar(dur - j.herramienta.durabilidad == 1, "Martillo: gasta 1 de durabilidad")
j = nuevo("Martillo de guerra"); dur = j.herramienta.durabilidad; varios = [Enemigo(60, -60), Enemigo(-60, -60), Enemigo(50, -80)]
golpear(j, *varios)
comprobar([e.dano for e in varios] == [4, 4, 4] and dur - j.herramienta.durabilidad == 1, "Martillo: la onda sola a 3 enemigos tambien gasta 1")
golpear(j, *varios)
comprobar([e.dano for e in varios] == [8, 8, 8], "Martillo: una onda por golpe")

# Baculo: extra de daño magico solo en la mano, no golpea y se gasta con la magia
j = nuevo("Báculo", ("Disparo Veloz", "Cortar", "Carga de Fuego")); b = j.herramienta
comprobar(j.potenciar_magico(100) == 110, "Baculo nv1: +10 % de daño magico")
b.activa = False; comprobar(j.potenciar_magico(100) == 100, "Baculo guardado: sin extra"); b.activa = True
j.cadencia = 2.0
comprobar(not b.atacar(j) and not b.golpeando, "Baculo: no golpea aunque el personaje tenga cadencia")
veloz, cortar, fuego = j.habilidades; destello = H.crear_habilidad("Destello")
dur = b.durabilidad
veloz.intentar_activar(j); comprobar(b.durabilidad == dur - 1, "Baculo: -1 por Disparo Veloz")
cortar.intentar_activar(j)
comprobar(b.durabilidad == dur - 2 and cortar.cuchillas[0].dano == round(cortar.dano * 1.1, 2), "Baculo: -1 por Cortar y su daño sube un 10 %")
fuego.iniciar_carga(j); fuego.soltar_carga(j); comprobar(b.durabilidad == dur - 3, "Baculo: -1 por Carga de Fuego")
destello.intentar_activar(j); comprobar(b.durabilidad == dur - 3, "Baculo: Destello no hace daño y no lo gasta")
al_maximo(b); comprobar(j.potenciar_magico(100) == 190, "Baculo nv10: +90 %")
b.desgastar(999); comprobar(j.potenciar_magico(100) == 100, "Baculo roto: sin extra")

# Arco Elfico: flechas infinitas
j = nuevo("Arco Élfico"); a = j.herramienta; n = a.flechas
for _ in range(40):
    j.pulsar_ataque(); a.actualizar(5.0, j); j.soltar_ataque()
comprobar(len(j.proyectiles) == 40 and a.flechas == n, "Arco Elfico: 40 disparos sin gastar flechas")
en = j.energia; comprobar(not a.comprar_flechas(j) and j.energia == en, "Arco Elfico: no compra flechas")
comprobar(j.proyectiles[0].dano == 20 and j.proyectiles[0].puntos_empuje == 30, "Arco Elfico: 10 x Fuerza y empuje 30")

print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
_sys.exit(1 if fallos else 0)
