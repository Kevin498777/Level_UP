# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Armas legendarias (Fase G): Darkness y su corrupcion, Orbe divino del infinito y Juicio divino
import math
import random
import types
import pygame
pygame.init(); pygame.display.set_mode((1, 1))
from juego.criaturas import fauna as F; from juego.equipo import gacha as G; from juego.equipo import habilidades as H; from juego.equipo import herramientas as T; from juego.criaturas import monstruos as MO; from juego.nucleo import mundo as M; from juego.equipo import talismanes as TL; from juego.personajes import tumba as TU
from juego.personajes.personaje import Personaje

DT = 1 / 60
fallos = []
def comprobar(c, m):
    print(("OK   " if c else "FALLO"), m)
    if not c: fallos.append(m)
def nuevo(arma, nivel=1):
    j = Personaje("T", 0, 0, 1, 2, 100, 5, 100, 20, (0, 0, 255), [], T.crear_herramienta(arma), 20)
    j.herramienta.activa = True
    while j.herramienta.nivel < nivel: j.herramienta.subir_nivel()
    return j
class Enemigo:
    vivo = True; radio = 15; herramienta = None; escudo = 0.0
    def __init__(self, x, y): self.posicion = pygame.Vector2(x, y); self.golpes = []; self.empuje = 0
    def recibir_dano(self, d, tipo="fisico", direccion=None): self.golpes.append(d); return d
    def aplicar_empuje(self, direccion, puntos): self.empuje += puntos
def pasar(j, segundos, *enemigos):
    for _ in range(round(segundos / DT)): M.combatiente_golpes(j, DT, enemigos)
def valores(a): return (a.multiplicador_dano, a.debuff_velocidad, a.durabilidad_max, a.cadencia, a.puntos_empuje)

# --- Niveles: solo con el Gacha; los puntos solo reparan
for nombre in ("Darkness", "Orbe divino del infinito", "Juicio divino"):
    a = T.crear_herramienta(nombre)
    comprobar(a.nombre == nombre and a.rareza == TL.LEGENDARIO and a.nivel_max == 3 and nombre not in T.HERRAMIENTAS_INICIALES,
              "%s: legendaria de nivel 3 que no se elige al empezar" % nombre)
j = nuevo("Darkness", 2); j.puntos_mejora = 9; a = j.herramienta
comprobar(not a.mejorable and not j.mejorar_herramienta() and j.puntos_mejora == 9 and a.nivel == 2, "los puntos no la suben")
a.desgastar(9999)
comprobar(a.roto and a.nivel == 2 and j.mejorar_herramienta() and not a.roto and a.nivel == 2 and j.puntos_mejora == 5,
          "rota conserva su nivel y se repara por 4 puntos")

# --- Gacha
j = nuevo("Espada Ligera"); rng = random.Random(4)
for n in j.herramientas_faltantes(): j.agregar_herramienta(n)
comprobar(set(G.armas_disponibles(j)) == {"Darkness", "Orbe divino del infinito", "Juicio divino"}
          and G.probabilidades_rareza_arma(j) == {TL.LEGENDARIO: 0.01, G.NADA: 0.99}, "con todas, solo quedan las legendarias al 1 %")
original = G.probabilidades; G.probabilidades = lambda jugador: {G.HERRAMIENTA: 1.0}
textos = []
while G.armas_disponibles(j) and len(textos) < 9000:
    j.monedas, j.tiradas_sin_legendario = 15, 0
    r = G.tirar(j, rng); textos.append(r["texto"])
    if r["id"] == "Darkness" and j.buscar_herramienta("Darkness").nivel == 2: j.buscar_herramienta("Darkness").desgastar(9999)
G.probabilidades = original
comprobar(all(j.buscar_herramienta(n).nivel == 3 and not j.buscar_herramienta(n).roto for n in ("Darkness", "Juicio divino"))
          and "Darkness se repara · Nv 3" in textos, "repetirla la sube de nivel y la repara (%d tiradas)" % len(textos))
comprobar(G.categoria_agotada(j, G.HERRAMIENTA), "todas al maximo: categoria agotada")

# --- Darkness: valores y modos
ESPERADO = [((20, .3, 498, .8, 40), (50, 0, 999, 1, 40)), ((105, .6, 748, .65, 49), (150, .4, 999, .9, 49)),
            ((40, -.4, 999, 5, 10),) * 2]
for modo, (inicio, fin) in enumerate(ESPERADO):
    for nivel, esperado in ((modo + 1, inicio), (3, fin)):
        a = nuevo("Darkness", nivel).herramienta
        for _ in range(modo): a.cambiar_modo()
        comprobar(a.modo == modo and valores(a) == esperado, "%s Nv %d: %s" % (a.MODOS[modo]["nombre"], nivel, valores(a)))
a = nuevo("Darkness").herramienta
comprobar(not a.cambiar_modo() and a.modo == 0, "a nivel 1 solo tiene un modo")
a.subir_nivel(); comprobar(a.cambiar_modo() and a.cambiar_modo() and a.modo == 0, "a nivel 2 alterna dos")

# Neutral: Espectro que se va 2 s al golpear
j = nuevo("Darkness", 3); pasar(j, 0.1)
comprobar(j.invisible and j.cuerpo_de_niebla, "Neutral: Espectro sin gastar energia")
j.herramienta.atacar(j); comprobar(j.invisible, "atacar sin acertar no lo quita")
e = Enemigo(0, -30); pasar(j, 0.5, e)
comprobar(len(e.golpes) == 1 and not j.invisible, "golpear a alguien lo quita")
pasar(j, 1.3); comprobar(not j.invisible, "sigue visible antes de 2 s")
pasar(j, 0.4); comprobar(j.invisible, "a los 2 s vuelve solo")
pasar(j, 60); comprobar(j.invisible, "y no se acaba")
# Shadow: Fuerza Colosal mientras este en la mano y en ese modo
j.herramienta.cambiar_modo(); pasar(j, 0.1)
comprobar(not j.invisible and j.fuerza == 10 and j.extra_dano_escudo > 0, "Shadow: Fuerza Colosal al maximo (+100 %)")
j.puntos_mejora = 1; j.subir_stat("fuerza"); comprobar(j.fuerza == 10.4, "mejorar la fuerza se nota al momento")
j.herramienta.activa = False; pasar(j, 0.1); comprobar(j.fuerza == 5.2, "guardada la pierde")
j.herramienta.activa = True; pasar(j, 0.1); comprobar(j.fuerza == 10.4, "al sacarla vuelve")
# Crimson: furia y corrupcion
j.herramienta.cambiar_modo(); a = j.herramienta; a.desgastar = lambda c=1: None
pasar(j, 0.1); comprobar(j.fuerza == 5.2 and not j.invisible, "Crimson: sin los efectos de los otros modos")
j.mantiene_ataque = True; pasar(j, 10)
comprobar(45 < a.furia < 52, "furia +5/s atacando al aire (%.0f)" % a.furia)
j.mantiene_ataque = False; pasar(j, 0.6); antes = a.furia; pasar(j, 5); comprobar(4.9 < antes - a.furia < 5.1, "baja 1/s sin atacar")
j.mantiene_ataque = True
while a.t_furia <= 0: pasar(j, 0.1)
j.vida = 50; pasar(j, 2)
comprobar(j.vida_max == 120 and 69 <= j.vida <= 71.5 and a.cadencia_efectiva(j) == 5.5 and a.bono_furia == 0.2, "furia: +20 %, cadencia +0.5 y 10 de vida/s")
pasar(j, 13.5); comprobar(1.4 < a.corrupcion < 1.6 and a.recarga_furia > 9 and j.vida_max == 100, "15 s de furia: 1.5 de corrupcion y 10 s de espera (%.2f)" % a.corrupcion)
a.t_furia = 5; a.cambiar_modo(); comprobar(a.t_furia == 0 and a.recarga_furia == 10, "cambiar de modo corta la furia")

# --- Corrupcion
estado = TU.guardar_estado(j); j2 = nuevo("Espada Ligera"); TU.restaurar_estado(j2, estado)
comprobar(j2.herramienta.corrupcion == a.corrupcion > 1.4, "la corrupcion vuelve con la tumba")
limite = types.SimpleNamespace(rect=pygame.Rect(-5000, -5000, 10000, 10000), dentro=lambda p, r=0: True)
def sistema():
    fauna = types.SimpleNamespace(limite=limite, _rocas_mundo=[], rugidos=[], _ritmo=lambda n: 1.0, _pagar=lambda n: None,
                                  _contar_muerte=lambda m: None)
    return MO.SistemaMonstruos(fauna)
def corromper(anillos=False):
    j = nuevo("Darkness", 3); j.herramienta.corrupcion = 100.0
    return j
s, j = sistema(), corromper()
comprobar(sistema().actualizar_corrupcion(nuevo("Darkness")) is None, "sin corrupcion no pasa nada")
comprobar(s.actualizar_corrupcion(j) == "divide" and s.actualizar_corrupcion(j) is None and len(s.vivos) == 1, "a 100 se divide una vez")
d = s.corrupto
comprobar((d.vida_max, d.ESCUDO, d.ESCUDO_MAGICO, d.DANO, d.VEL) == (200, 40, 40, 10, 240), "demonio: el doble de tus estadisticas")
zona = pygame.Rect(-900, -900, 1800, 1800)
pasar(j, 0.1); comprobar(j.invisible, "el jugador esta invisible")
random.seed(2); vida = j.vida
for _ in range(600): s.actualizar(DT, j, zona, []); j.actualizar_invulnerabilidad(DT)
comprobar(j.vida < vida, "te ataca aunque seas invisible (%.0f de vida en 10 s)" % (vida - j.vida))
d.posicion = pygame.Vector2(3000, 0); s.actualizar_corrupcion(j)
comprobar((d.posicion - j.posicion).length() < 200, "no se puede dejar atras")
j.vida = 60; golpes = 0
while d.vivo: d.recibir_dano(9999); golpes += 1
comprobar(golpes >= 17, "aguanta al menos 17 golpes (%d)" % golpes)
s.recoger_muertes()
comprobar(s.actualizar_corrupcion(j) == "vence" and s.corrupto is None and s.actualizar_corrupcion(j) is None, "al vencerlo se acaba")
comprobar((j.vida_max, j.vida, j.energia_max, j.escudo_max_base, j.fuerza_base, j.velocidad_base) == (200, 200, 200, 40, 10, 4), "quedas con el doble de todo")
a = j.herramienta
comprobar(type(a) is T.EternalDarkness and valores(a) == (299, -0.49, 9498, 4, 9) and a.nivel == 3 and a.durabilidad == 9498
          and len(j.coleccion_herramientas) == 1 and "Darkness" not in j.herramientas_faltantes()
          and "Darkness" not in G.armas_disponibles(j), "Darkness evoluciona a Eternal Darkness Requiem")
s, j = sistema(), corromper(); s.actualizar_corrupcion(j); j.coleccion_herramientas.clear()
comprobar(s.actualizar_corrupcion(j) is None and not s.vivos, "sin el arma corrupta el demonio desaparece")

# --- Eternal Darkness Requiem
j = nuevo("Espada Ligera"); j.herramienta = a = T.EternalDarkness(); j.coleccion_herramientas = [a]; a.activa = True; a.desgastar = lambda c=1: None
pasar(j, 0.1); comprobar(j.invisible and j.fuerza == 10, "Requiem: Espectro y Fuerza Colosal a la vez")
j.mantiene_ataque = True; pasar(j, 5); f = a.furia; j.mantiene_ataque = False; pasar(j, 5)
comprobar(45 < f <= a.furia < 60, "furia +10/s que no baja")
a.furia = 99.99; e = Enemigo(0, -30); j.mantiene_ataque = True; pasar(j, 0.2); e.golpes.clear(); pasar(j, 5, e)
comprobar(j.vida_max == 199 and a.t_furia > 24 and a.corrupcion == 0 and 50 <= len(e.golpes) <= 66,
          "furia +99 %% y 13 golpes por segundo que aciertan (%d en 5 s)" % len(e.golpes))

# --- Orbe divino
j = nuevo("Orbe divino del infinito", 3); pasar(j, 0.1); j.energia = 50; pasar(j, 2)
comprobar(j.energia_max == 200 and j.energia == 60 and j.potenciar_magico(10) == 60 and valores(j.herramienta)[:3] == (0, -0.2, 200),
          "Orbe divino: +100 de energia, +5/s y daño magico +500 %")

# --- Juicio divino
j = nuevo("Juicio divino", 3); a = j.herramienta
comprobar(valores(a) == (30, -0.3, 999, 0, 0), "Juicio divino: valores de nivel 3")
def volar(j, segundos, *enemigos):
    ctx = types.SimpleNamespace(limites_mundo=(-5000, -5000, 5000, 5000), rocas=[], vegetacion=None)
    for _ in range(round(segundos / DT)):
        j.herramienta.actualizar(DT, j)
        for p in j.proyectiles: p.actualizar(DT, ctx.limites_mundo)
        for p in j.proyectiles:
            for e in enemigos:
                if p.activo and not p.clavada and M.rect_circulo_colisionan(p.hitbox, e.posicion, e.radio):
                    if j.golpear_con_arma(e, p.dano, p.tipo_dano) > 0: p.arco.flecha_acierta(p, e)
                    p.activo = False
        j.proyectiles = [p for p in j.proyectiles if p.activo]
e = Enemigo(0, -120); volar(j, 0.5); flechas = a.flechas
j.pulsar_ataque(); j.pulsar_ataque(); comprobar(len(j.proyectiles) == 1 and a.flechas == flechas, "dispara sin cargar ni gastar flechas, cada 0.4 s")
volar(j, 9, e); comprobar(e.golpes == [150] and len(a.marcas) == 1 and a.durabilidad == 998, "acertar marca al objetivo")
volar(j, 3, e); n = len(e.golpes); comprobar(n > 12 and set(e.golpes[1:]) == {50}, "a los 10 s le llueven flechas de 50")
volar(j, 25, e); comprobar(4 * 66 <= len(e.golpes) - 1 <= 4 * 68 and not a.marcas and a.durabilidad == 998, "20 s de lluvia que no se vuelve a marcar sola (%d flechas)" % (len(e.golpes) - 1))

# --- Captura
pantalla = pygame.Surface((900, 260)); pantalla.fill((70, 110, 70)); fuente = pygame.font.SysFont("Segoe UI", 12)
def poner(j, x): j.posicion.update(x, 130); j.angulo = 40; pasar(j, 0.1); j.angulo = 40; j.herramienta.atacar(j) if j.invisible else None; j.dibujar(pantalla, fuente)
for i in range(3):
    j = nuevo("Darkness", 3)
    for _ in range(i): j.herramienta.cambiar_modo()
    poner(j, 70 + 110 * i)
j = nuevo("Espada Ligera"); j.herramienta = T.EternalDarkness(); j.herramienta.activa = True; poner(j, 400)
poner(nuevo("Orbe divino del infinito"), 500)
j = nuevo("Juicio divino"); e = Enemigo(690, 60); j.herramienta.marcas = [[e, 10, 20]]; poner(j, 600)
d = MO.DemonioCorrupto(corromper()); d.posicion.update(760, 130); d.dibujar_efectos(pantalla, (0, 0)); d.dibujar(pantalla, (0, 0))
c = TU.CraterOscuro((840, 130)); c.actualizar(0.4); c.dibujar(pantalla, (0, 0))
pygame.image.save(pantalla, _os.path.join(_sys.argv[2], "armas_legendarias.png"))

print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
_sys.exit(1 if fallos else 0)
