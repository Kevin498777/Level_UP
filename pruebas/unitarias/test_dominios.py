# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Expansiones de dominio (Fase H): Gacha azul, hueco [5], Templo del mal, JackPot, El Unico y Vacio infinito
import random
import types
import pygame
pygame.init(); pygame.display.set_mode((1, 1))
from juego.equipo import dominio as D; from juego.equipo import gacha as G; from juego.equipo import habilidades as H; from juego.equipo import herramientas as T; from juego.nucleo import mundo as M; from juego.personajes import tumba as TU
from juego.nucleo.espacial import RejillaObstaculos
from juego.personajes.personaje import Personaje

DT = 1 / 60
D.LIMITE.centro.update(0, 0)             # los personajes de la prueba estan en el origen
fallos = []
def comprobar(c, m):
    print(("OK   " if c else "FALLO"), m)
    if not c: fallos.append(m)
def nuevo(nombre=None, nivel=1, habs=()):
    j = Personaje("T", 0, 0, 1, 2, 100, 5, 1000, 20, (0, 0, 255), [H.crear_habilidad(h) for h in habs], T.crear_herramienta("Espada Larga"), 20)
    if nombre:
        d = D.DOMINIOS[nombre]()
        while d.nivel < nivel: d.subir_nivel()
        j.recibir_dominio(d)
    return j
def bonos(j): j.actualizar_bonos_dominio(); j.actualizar_velocidad()
class Enemigo:
    vivo = True; radio = 15; herramienta = None; escudo = escudo_magico = 0.0; masa = 1
    inmovilizado = quemadura = None; anulacion_escudo_magico = escudo_magico_guardado = 0.0
    def __init__(self, x, y): self.posicion = pygame.Vector2(x, y); self.golpes = []; self.vida = self.vida_max = 20000; self.empujes = []
    def recibir_dano(self, d, tipo="fisico", direccion=None): self.golpes.append((d, tipo)); self.vida -= d; return d
    def aplicar_empuje(self, direccion, puntos): self.empujes.append(pygame.Vector2(direccion).x)
def contexto(rocas=(), osos=()):
    veg = types.SimpleNamespace(arboles=[], arbustos=[], quemados=[], cambios=[], version=0, liberar_obstaculos=lambda o: None)
    rocas = list(rocas)
    fauna = types.SimpleNamespace(osos=list(osos), animales_con_vida=lambda z: [], quitar_fauna_acuatica=lambda c, r: None)
    return types.SimpleNamespace(rocas=rocas, vegetacion=veg, charcos=[], fauna=fauna, cambios_fondo=[], obstaculos=RejillaObstaculos(rocas, veg))
class Roca:
    def __init__(self, x, y, **k): self.rect = pygame.Rect(x - 20, y - 20, 40, 40); self.__dict__.update(k)
def pasar(j, s, ctx, enemigos, durante=None):
    for _ in range(round(s / DT)):
        for h in list(j.habilidades): h.actualizar(DT, j)
        for h in list(j.habilidades):
            if hasattr(h, "actualizar_mundo"): h.actualizar_mundo(DT, j, ctx, enemigos)
        for t in list(j.bloqueos):
            j.bloqueos[t] -= DT
            if j.bloqueos[t] <= 0: del j.bloqueos[t]
        bonos(j)
        if durante: durante()

# --- Gacha azul
def jugador_nivel(n, pot=()):
    j = nuevo(habs=pot)
    for _ in range(n - 1): j.subir_nivel()
    for p in pot: j.potenciar_habilidad(p)
    return j
j = jugador_nivel(49, ["Cortar"])
comprobar(G.DOMINIO not in G.probabilidades(j), "sin dominios antes del nivel 50")
j = jugador_nivel(50, ["Cortar"]); p = G.probabilidades(j)
comprobar(abs(p[G.DOMINIO] - 0.005) < 1e-9 and abs(sum(p.values()) - 1) < 1e-9, "nivel 50: 0.5 % y las probabilidades suman 1")
comprobar(set(G.dominios_disponibles(j)) == {"Templo del mal", "Vacío infinito"}, "solo salen los de tus potenciadas y el Vacio infinito")
s = jugador_nivel(50)
comprobar(abs(G.probabilidades(s)[G.DOMINIO] - 0.0005) < 1e-9 and not G.garantia_dominio_activa(s), "sin potenciadas: solo el Vacio, 10 veces mas raro y sin garantia")
cuenta = {}
for k in range(2200):
    j.dominio_ofrecido = None; res = {}; G._ofrecer_dominio(j, random.Random(k), res); cuenta[res["id"]] = cuenta.get(res["id"], 0) + 1
comprobar(8 < cuenta["Templo del mal"] / cuenta["Vacío infinito"] < 13, "el Vacio sale 1 de cada 11 (%s)" % cuenta)
j.dominio_ofrecido = None; j.monedas = 10 ** 6; rng = random.Random(1); j.tiradas_sin_dominio = G.GARANTIA_DOMINIO - 1
res = G.tirar(j, rng)
comprobar(res["categoria"] == G.DOMINIO and j.dominio is None and j.dominio_ofrecido == res["id"], "la tirada 300 ofrece un dominio")
comprobar(G.tirar(j, rng) is None and j.monedas == 10 ** 6 - 20, "no se puede tirar sin decidir")
G.responder_dominio(j, False)
comprobar(j.dominio is None and j.tiradas_sin_dominio == 0 and G.tirar(j, rng) is not None, "se puede rechazar y seguir tirando")
j.dominio_ofrecido = "Templo del mal"; G.responder_dominio(j, True)
comprobar(j.dominio.nombre == "Templo del mal" and j.habilidades[-1] is j.dominio and j.dominio.tecla == pygame.K_5 and G.DOMINIO not in G.probabilidades(j),
          "al aceptarlo va en [5] y ya no salen mas")
j.dominio.costo_mejora == 10 and j.dominio.subir_nivel()
comprobar(j.dominio.nivel == 2 and j.dominio.costo_mejora == 20 and j.dominio.subir_nivel() and not j.dominio.subir_nivel(), "nivel 3 con 10 y 20 puntos")

# --- Templo del mal
for nivel, ondas, radio in ((1, 6, 600), (3, 10, 1000)):
    j = nuevo("Templo del mal", nivel); d = j.dominio
    cerca, lejos = Enemigo(200, 0), Enemigo(radio + 60, 0)
    oso = types.SimpleNamespace(roca=Roca(0, 300, es_cueva=True), sin_cueva=False, vida_max=100, recibir_dano=lambda *a: None)
    pared = Roca(0, -300, es_cueva=True, indestructible=True)
    ctx = contexto([Roca(300, 0), oso.roca, pared, Roca(radio + 200, 0)], [oso])
    j.pulsar_habilidad(d)
    comprobar(d.estado == "ACTIVA" and j.energia == 800, "nv%d: cuesta 200" % nivel)
    pasar(j, 1.0, ctx, [cerca, lejos]); comprobar(not cerca.golpes, "nada en el primer segundo")
    pasar(j, d.t_explosion - 1.1, ctx, [cerca, lejos])
    comprobar(len(cerca.golpes) == ondas and all(g == (40, "magico") for g in cerca.golpes), "nv%d: %d ondas de Desmantelar al maximo" % (nivel, ondas))
    comprobar(len(ctx.rocas) == 4, "las ondas no rompen el terreno")
    pasar(j, 3.0, ctx, [cerca, lejos])
    comprobar(len(cerca.golpes) > ondas and cerca.golpes[ondas][0] > 120 and cerca.quemadura and not lejos.golpes, "la explosion alcanza a quien esta dentro (%s)" % cerca.golpes[ondas:])
    comprobar(len(ctx.rocas) == 2 and pared in ctx.rocas and oso.sin_cueva and len(ctx.vegetacion.quemados) == 1, "destruye rocas y cuevas, no las montañas, y deja el hueco")
    comprobar(d.estado == "LISTA" and set(j.bloqueos) == {"2", "3", "4", "5"} and 190 < j.bloqueos["5"] <= 199, "al terminar bloquea 199 s")
    j.pulsar_habilidad(d); comprobar(d.estado == "LISTA", "bloqueado no se puede activar")
j = nuevo("Templo del mal"); j.pulsar_habilidad(j.dominio); j.pulsar_habilidad(j.dominio)
comprobar(j.dominio.estado == "LISTA" and j.bloqueos, "la misma tecla lo apaga")

# --- JackPot
j = nuevo("JackPot", 3, ["Golpe de Suerte"]); d = j.dominio
j.pulsar_habilidad(d); comprobar(d.estado == "LISTA", "la tecla no lo activa")
azar = random.random
random.random = lambda: 0.99
for _ in range(3): d.al_usar_afortunado(j)
comprobar(d.probabilidad == 0.27 and d.estado == "LISTA", "+9 % por cada Afortunado")
random.random = lambda: 0.0; d.al_usar_afortunado(j); random.random = azar
comprobar(d.estado == "ACTIVA" and d.probabilidad == 0 and d.duracion_activa == 77, "al entrar vuelve a 0 %")
base = j.herramienta.calcular_dano(j); cad = j.herramienta.cadencia_efectiva(j); bonos(j)
comprobar(j.vida_max == 277 and j.energia_max == 1770 and j.escudo_max == 35.4, "177 %% de vida y 77 %% de energia y escudos (%s %s %s)" % (j.vida_max, j.energia_max, j.escudo_max))
j.vida = 10; j.energia = 0; pasar(j, 1.05, contexto(), [])
comprobar(j.vida > 200 and j.energia == 1770, "cura y da energia cada segundo (%s, %s)" % (j.vida, j.energia))
pasar(j, 77, contexto(), [])
comprobar(d.estado == "LISTA" and j.vida_max == 100 and j.energia_max == 1000 and j.escudo_max == 20 and cad > j.herramienta.cadencia_efectiva(j)
          and base > j.herramienta.calcular_dano(j), "al acabar todo vuelve a la base")
comprobar(hasattr(j.habilidades[0], "sortear"), "Golpe de Suerte sigue equipado")

# --- El Unico
j = nuevo("El Único", 3); d = j.dominio
def hora(t): j.hora_dia = t; d.actualizar(DT, j); bonos(j)
vistos = {}
for t in (0, 135, 300, 465, 599, 700): hora(t); vistos[t] = (j.vida_max, j.escudo_max, round(d.multiplicador, 2))
comprobar(vistos[0] == (100, 20, 1.0) and vistos[300] == (1000, 100, 5.0) and vistos[700] == (90, 18, 0.9), "mañana x1, mediodia x5 (vida x10), noche x0.9: %s" % vistos)
comprobar(vistos[135] == vistos[465] == (175, 35, 1.75), "sube y baja con el sol")
for _ in range(50): hora(300); hora(700); hora(0)
comprobar((j.vida_max, j.energia_max, j.escudo_max) == (100, 1000, 20) and abs(j.vida - 100) < 1, "no se acumula con los dias")
hora(700); oscuro = j.herramienta.calcular_dano(j); hora(0)
comprobar(oscuro < j.herramienta.calcular_dano(j), "de noche pegas menos")
j.pulsar_habilidad(d); d.interrumpir(j); comprobar(d.estado == "ACTIVA" and not j.bloqueos, "no se apaga ni castiga")

# --- Vacio infinito
j = nuevo("Vacío infinito", 3); d = j.dominio; azul, rojo, barrera = d.habilidades_propias
comprobar([h.tecla_str for h in (azul, rojo, barrera, d)] == ["2", "3", "4", "5"], "Azul, Rojo y Barrera infinita en [2] [3] [4]")
dentro, fuera = Enemigo(200, 0), Enemigo(700, 0); ctx = contexto([Roca(0, 100)])
j.pulsar_habilidad(d); pasar(j, 0.9, ctx, [dentro, fuera])
comprobar(j.vida_max == 900 and j.escudo_max == 180 and not j.detectable and not dentro.inmovilizado, "x9 y un segundo de margen")
fuera.posicion.x = 100; dentro.posicion.x = 2000; pasar(j, 3.0, ctx, [dentro, fuera])
comprobar(dentro.posicion.x <= 500 and fuera.posicion.x >= 500, "nadie sale ni entra")
comprobar(dentro.inmovilizado and [g for g in dentro.golpes] == [(99, "magico")] * 3 and not fuera.golpes, "paraliza y hace 99 por segundo (%s)" % dentro.golpes)
energia = j.energia
azul.iniciar_carga(j); azul.soltar_carga(j); pasar(j, 0.05, ctx, [])
comprobar(azul.estado == "LISTA", "dentro no hay recargas")
comprobar(j.factor_dominio("dano") == 9, "al lanzar Azul los golpes hacen x9")
j.pulsar_habilidad(d); bonos(j)
comprobar(j.vida_max == 100 and j.detectable and j.factor_dominio("dano") == 1 and "2" in j.bloqueos, "al salir se pierden las pasivas")

# --- Azul y Rojo
j = nuevo("Vacío infinito"); d = j.dominio; azul, rojo, barrera = d.habilidades_propias; ctx = contexto([Roca(0, -400)])
for h, signo in ((azul, 1), (rojo, -1)):
    e, lado = Enemigo(0, -150), Enemigo(60, -100)
    j.pulsar_habilidad(h); pasar(j, 5.1, ctx, []); j.soltar_habilidad(h); pasar(j, 0.4, ctx, [lado, e])
    comprobar(e.golpes == [(75.0, h.TIPO)], "%s: 50 + 10 %% por segundo de carga (%s)" % (h.nombre, e.golpes))
    comprobar(lado.empujes and lado.empujes[0] * signo < 0, "%s %s" % (h.nombre, "atrae" if signo > 0 else "repele"))
pasar(j, 1.1, ctx, []); j.pulsar_habilidad(azul); j.soltar_habilidad(azul); pasar(j, 1.2, ctx, [])
comprobar(not ctx.rocas and not azul.esferas, "rompe lo que toca y desaparece")
rival = nuevo(); rival.posicion = pygame.Vector2(0, -150); rival.angulo = 180; rival.herramienta.activa = True; dur = rival.herramienta.durabilidad
j.pulsar_habilidad(azul); j.soltar_habilidad(azul); pasar(j, 0.5, ctx, [rival])
comprobar(rival.herramienta.durabilidad < dur and azul.esferas and rival.vida + rival.escudo_magico > 100, "un arma de frente la para")
y = rival.posicion.y; pasar(j, 5.2, ctx, [rival])
comprobar(rival.posicion.y < y - 100 and not azul.esferas and rival.vida < 100, "pero lo arrastra y le hace su daño poco a poco")

# --- Vacio Purpura
while azul.subir_nivel(): pass
while rojo.subir_nivel(): pass
comprobar(azul.nivel == 10 and azul.dano == 500 and azul.costo_mejora == 3, "nivel 10: 500 de daño")
pared = Roca(0, -200, indestructible=True); ctx = contexto([Roca(0, -100), pared, Roca(0, -500, es_cueva=True)])
a, b = Enemigo(0, -150), Enemigo(0, -600); a.escudo = 10 ** 6
j.energia = 500; j.pulsar_habilidad(azul); j.pulsar_habilidad(rojo); pasar(j, 5.2, ctx, []); j.soltar_habilidad(azul); j.soltar_habilidad(rojo)
comprobar(len(azul.esferas) + len(rojo.esferas) == 1 and azul.estado == rojo.estado == "COOLDOWN" and 8.9 < azul.tiempo_restante_cooldown <= 9, "sale un solo Vacio Purpura, recarga 9 s")
pasar(j, 1.0, ctx, [a, b])
comprobar(a.vida < 10010 and b.vida < 10010 and ctx.rocas == [pared], "9999 ignorando defensas y lo destruye todo menos las montañas")
comprobar(d.factor("velocidad") == 2.99, "velocidad x2.99")
pasar(j, 15, ctx, []); comprobar(not azul.esferas, "se pierde fuera del mapa")
j.pulsar_habilidad(azul); j.soltar_habilidad(azul); pasar(j, 0.5, ctx, []); comprobar(azul.duracion_cooldown == 1, "la recarga normal vuelve a 1 s")

# --- Barrera infinita
pasar(j, 1, ctx, []); j.energia = 100; j.pulsar_habilidad(barrera)
e = Enemigo(5, 0); barrera.actualizar_dano_enemigos(DT, [e], j); vida = j.vida
j.recibir_dano(500, "magico")
comprobar(barrera.dureza == 9499 and j.vida == vida and e.posicion.x > 20 and j.aislado, "Barrera infinita: 9999 de dureza, repele y aisla (%s, %s)" % (barrera.dureza, e.posicion))
pasar(j, 4.0, ctx, []); comprobar(j.energia >= 98, "gasta 0.5 de energia por segundo (con +1 de la pasiva): %s" % j.energia)
j.pulsar_habilidad(barrera); pasar(j, 0.1, ctx, []); j.pulsar_habilidad(barrera)
comprobar(barrera.dureza == 9999, "sin recarga y entera otra vez")

# --- Muerte: se guarda en la tumba, apagado; y lo que daba Afortunado no se queda para siempre
j = nuevo("Vacío infinito", 3, ["Golpe de Suerte"]); j.pulsar_habilidad(j.dominio); bonos(j)
comprobar(j.vida_max == 900, "muere con el dominio activo")
foto = TU.guardar_estado(j); j.__dict__.update(nuevo().__dict__)
comprobar(j.dominio is None, "la vida nueva no lo tiene")
TU.restaurar_estado(j, foto)
comprobar(j.dominio is not None and j.dominio.estado == "LISTA" and j.vida_max == j.vida == 100 and j.escudo_max == 20, "la tumba lo devuelve apagado y sin sus bonos (%s)" % j.vida_max)

print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
_sys.exit(1 if fallos else 0)
