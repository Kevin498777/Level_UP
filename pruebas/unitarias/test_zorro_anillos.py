# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Cambios del 02/12/2026: habilidad Cacería del Zorro (potenciada: Festín del Cazador) y los
# anillos de furia final (legendario) e invocador maestro (épico).
import sys
import pygame
pygame.init()
pygame.display.set_mode((10, 10))
from juego.equipo import habilidades as H
from juego.equipo import talismanes as TL
from juego.equipo import herramientas as T
from juego.personajes.personaje import Personaje

fallos = []
DT = 1 / 60


def comprobar(cond, texto):
    print(("OK   " if cond else "FALLO ") + texto)
    if not cond:
        fallos.append(texto)


def jug(vida=100, energia=100, x=0, y=0, habilidades=None):
    return Personaje("T", x, y, 1, 3, vida, 3, energia, 0, (0, 0, 255), habilidades or [],
                     T.crear_herramienta("Espada Larga"), 0)


def con_anillo(j, id_anillo, nivel):
    for _ in range(nivel):
        j.talismanes.agregar_anillo(id_anillo)
    j.talismanes.huecos = [None] * TL.HUECOS
    j.talismanes.equipar(id_anillo)
    j.recalcular_talismanes()
    return j


def subir(hab, nivel):
    while hab.nivel < nivel and hab.subir_nivel():
        pass
    return hab


def lanzar_onda(hab, j, enemigos, segundos=1.0):
    """Activa la habilidad y deja que la onda salga y vuelva."""
    hab.intentar_activar(j)
    for _ in range(round(segundos / DT)):
        hab.actualizar(DT, j)
        hab.actualizar_dano_enemigos(DT, enemigos, j)


# ---------------- 1. Cacería del Zorro: valores por nivel
print("--- Cacería del Zorro")
z = H.CaceriaDelZorro()
comprobar((z.porcentaje, z.energia_ganada, z.costo_energia, z.duracion_cooldown, z.duracion_activa)
          == (0.10, 20, 10, 60.0, 6.0), "nv1: 10%, +20 En., 10 En., 60 s de recarga, 6 s")
subir(z, 20)
comprobar((z.porcentaje, z.energia_ganada, z.costo_energia, z.duracion_cooldown, z.duracion_activa)
          == (0.40, 40, 50, 30.0, 20.0), "nv20: 40%, +40 En., 50 En., 30 s, 20 s")
comprobar(not z.subir_nivel() and z.nombre_mostrado == "Cacería del Zorro", "sin la potenciada no pasa del 20")
comprobar("Cacería del Zorro" in H.HABILIDADES_DISPONIBLES and "Cacería del Zorro" not in H.HABILIDADES_NPC,
          "está en el catálogo (Gacha) pero ningún NPC la lleva todavía")

# ---------------- 2. Sin nadie en rango: solo +10 %
j = jug(habilidades=[subir(H.CaceriaDelZorro(), 20)])
z = j.habilidades[0]
lejos = jug(x=900)
lanzar_onda(z, j, [lejos])
j.actualizar_velocidad()
comprobar(z.estado == "ACTIVA" and z.buff_actual == 0.10 and abs(j.velocidad - 3.3) < 1e-9,
          "sin nadie a 500 px: +10%% de velocidad (%.2f)" % j.velocidad)
comprobar(j.energia == 50 and H.debilidad_activa(lejos) == 0, "no gana energía (100 - 50 = %g) y no debilita al de 900 px" % j.energia)

# ---------------- 3. Con un enemigo a 300 px: debilita y potencia al 40 %
j = jug(habilidades=[subir(H.CaceriaDelZorro(), 20)])
z = j.habilidades[0]
cerca = jug(x=300)
dano_antes = j.herramienta.calcular_dano(j)
z.intentar_activar(j)
z.actualizar_dano_enemigos(0.2, [cerca], j)
comprobar(H.debilidad_activa(cerca) == 0, "a los 0.2 s la onda (200 px) aún no llega a los 300 px")
z.actualizar_dano_enemigos(0.2, [cerca], j)
comprobar(H.debilidad_activa(cerca) == 0.40 and abs(cerca.tiempo_debilidad - 20.0) < 1e-9,
          "a los 0.4 s lo toca: -40%% durante lo que queda (%.1f s)" % cerca.tiempo_debilidad)
comprobar(j.energia == 90, "el lanzador gana 40 de energía una vez (100 - 50 + 40 = %g)" % j.energia)
j.actualizar_velocidad()
cerca.actualizar_velocidad()
comprobar(abs(j.velocidad - 4.2) < 1e-9 and abs(cerca.velocidad - 1.8) < 1e-9,
          "velocidad: lanzador +40%% (%.2f), tocado -40%% (%.2f)" % (j.velocidad, cerca.velocidad))
comprobar(abs(j.herramienta.calcular_dano(j) - round(dano_antes * 1.4, 2)) < 0.02 and j.potenciar_magico(10) == 14.0,
          "daño del lanzador +40%% (arma %.2f, mágico 10 -> %g)" % (j.herramienta.calcular_dano(j), j.potenciar_magico(10)))
comprobar(abs(H.factor_dano_infligido(cerca) - 0.6) < 1e-9 and cerca.potenciar_magico(10) == 6.0,
          "el tocado hace -40% de daño (golpes x0.6, mágico 10 -> 6)")
for _ in range(round(1.0 / DT)):
    z.actualizar(DT, j)
    z.actualizar_dano_enemigos(DT, [cerca], j)
comprobar(z.onda is None and z.t_mas > 0, "la onda vuelve al personaje y salen los '+'")
for _ in range(round(20 / DT)):
    z.actualizar(DT, j)
    cerca.actualizar_ralentizacion(DT)
j.actualizar_velocidad()
comprobar(z.estado == "COOLDOWN" and z.buff_actual == 0 and j.velocidad == 3.0 and H.debilidad_activa(cerca) == 0,
          "a los 20 s termina: sin buff y el enemigo deja de estar debilitado")

# ---------------- 4. Festín del Cazador
print("--- Festín del Cazador")
z = subir(H.CaceriaDelZorro(), 20)
z.desbloquear_potenciada()
comprobar(z.nombre_mostrado == "Festín del Cazador" and z.costo_mejora == 2 and z.nivel_max == 30,
          "nv20 con la potenciada: Festín del Cazador, hasta el 30 a 2 puntos")
comprobar((z.porcentaje, z.costo_energia, z.duracion_cooldown, z.duracion_activa) == (0.40, 50, 30.0, 20.0),
          "nv20: 40%, 50 En., 30 s, 20 s")
subir(z, 30)
comprobar((z.porcentaje, z.costo_energia, z.duracion_cooldown, z.duracion_activa) == (0.70, 80, 10.0, 40.0),
          "nv30: 70%, 80 En., 10 s, 40 s")
j = jug(vida=100, energia=100, habilidades=[z])
j.vida = 50
cerca = jug(x=200)
lanzar_onda(z, j, [cerca], segundos=0.5)
energia = j.energia
comprobar(H.debilidad_activa(cerca) == 0.70 and energia == 60, "toca: -70%% y +40 En. (100 - 80 + 40 = %g)" % energia)
for _ in range(round(2.0 / DT)):
    z.actualizar(DT, j)
comprobar(j.vida == 52 and j.energia == energia + 2, "+1 de vida y +1 de energía por segundo (vida %g)" % j.vida)
j = jug(habilidades=[subir(H.CaceriaDelZorro(), 20)])
j.habilidades[0].desbloquear_potenciada()
j.vida = 50
lanzar_onda(j.habilidades[0], j, [], segundos=3.0)
comprobar(j.habilidades[0].buff_actual == 0.15 and j.vida == 50, "sin nadie: solo +15% y no se cura")

# ---------------- 5. Anillo de furia final
print("--- Anillo de furia final")
d = TL.ANILLOS["furia"]
comprobar(d["rareza"] == TL.LEGENDARIO and d["nivel_max"] == 3 and d["colores"] == (TL.ROJO_OSCURO, TL.AMARILLO_BRILLANTE),
          "legendario (3 niveles), rojo oscuro y amarillo brillante")
comprobar(TL._efecto_furia(1)["furia"] == (0.10, 0.10, 0.5, 0.20) and TL._efecto_furia(3)["furia"] == (1.0, 0.50, 2.0, 0.50),
          "nv1: +10% daño, +10% vel, +0.5 golpes/s, +20% mágico; nv3: +100%, +50%, +2, +50%")
j = con_anillo(jug(), "furia", 3)
arma = j.herramienta
dano_normal = arma.calcular_dano(j)
cad_normal = arma.cadencia_efectiva(j)
arma.activa = True
arma.actualizar_hitbox(j)
alto_normal = max(arma.hitbox.width, arma.hitbox.height)
arma.activa = False                     # enfundada: sin el freno del arma
j.vida = 2
j.actualizar_velocidad()
comprobar(not j.furia_activa and j.velocidad == 3.0, "con 2 de vida no hace nada")
j.vida = 1
j.actualizar_velocidad()
arma.activa = True
arma.actualizar_hitbox(j)
comprobar(j.furia_activa and abs(j.velocidad - 4.5) < 1e-9, "con 1 de vida: +50%% de velocidad (%.2f)" % j.velocidad)
comprobar(abs(arma.calcular_dano(j) - round(dano_normal * 2, 2)) < 0.02 and abs(arma.cadencia_efectiva(j) - cad_normal - 2) < 1e-9
          and j.potenciar_magico(10) == 15.0, "daño del arma x2, +2 golpes/s y mágico +50%")
comprobar(max(arma.hitbox.width, arma.hitbox.height) > alto_normal and j.escala_arma == 1.2,
          "el arma y su hitbox crecen un 20%% (%d -> %d px)" % (alto_normal, max(arma.hitbox.width, arma.hitbox.height)))
j.vida = 0.4
comprobar(j.furia_activa, "con 0.4 de vida (decimales) también")

# ---------------- 6. Anillo invocador maestro
print("--- Anillo invocador maestro")
d = TL.ANILLOS["invocador"]
comprobar(d["rareza"] == TL.EPICO and d["nivel_max"] == 5 and d["colores"] == (TL.VERDE, TL.OSCURO, TL.PLATEADO),
          "épico (5 niveles), verde, oscuro y plateado")
comprobar([TL.durabilidad_max_invocador(n) for n in (1, 5)] == [30, 100], "durabilidad 30 -> 100")
j = con_anillo(jug(energia=500), "invocador", 5)
lobos = H.InvocacionLobos()
lobos.intentar_activar(j)
m = TL.stats_invocador(5)
comprobar(len(lobos.lobos) == 5 and lobos.lobos[0].vida == lobos.vida_lobo + 13
          and lobos.lobos[0].dano == round(lobos.dano_lobo + 10, 2) and lobos.lobos[0].prob_desangrado == 0.40,
          "lobos nv5: 3 + 2, +13 de vida, +10 de daño, 40% de desangrado")
comprobar(j.talismanes.durabilidad["invocador"] == 97, "invocar gasta 3 de durabilidad (100 -> %g)" % j.talismanes.durabilidad["invocador"])
energia = j.energia
lobos.ordenar(pygame.Vector2(300, 0), j, [jug(x=300)])
comprobar(energia - j.energia == lobos.costo_orden_ataque - 2, "la orden de ataque cuesta 2 menos (%g)" % (energia - j.energia))
for l in lobos.lobos:
    l.vivo = False
lobos.actualizar(DT, j)
comprobar(lobos.estado == "COOLDOWN" and lobos.tiempo_restante_cooldown == 25.0, "muertos todos: 25 s de recarga (no 30)")
conejos = H.InvocacionConejos()
conejos.intentar_activar(j)
comprobar(len(conejos.conejos) == 10 and conejos.max_conejos == 60 and conejos.conejos[0].vida == conejos.vida_conejo + 5,
          "conejos nv5: 10 al invocar, tope 60, +5 de vida")
arana = subir(H.InvocacionArana(), 20)
arana.intentar_activar(j)
arana._tejer(j, pygame.Vector2(100, 0))
t = arana.telaranas[0]
comprobar(arana.max_telaranas == 5 and t.duracion == arana.inmovilizacion + 5 and t.dano == 5.0
          and t.radio == round(j.radio * 1.6 * 1.25), "araña nv20: 5 telarañas, +5 s, 1 + 4 de daño/s, 25% más grande")
comprobar(j.talismanes.durabilidad["invocador"] == 91, "3 invocaciones: 100 -> 91")
j = con_anillo(jug(energia=5000), "invocador", 1)
for _ in range(10):
    lb = H.InvocacionLobos()
    lb.intentar_activar(j)
comprobar(j.talismanes.esta_roto("invocador") and j.invocador is None, "nv1: a las 10 invocaciones (30 / 3) se rompe")
lb = H.InvocacionLobos()
lb.intentar_activar(j)
comprobar(len(lb.lobos) == 3 and lb.lobos[0].prob_desangrado == 0.33, "roto ya no mejora nada (3 lobos, 33%)")
comprobar(j.talismanes.agregar_anillo("invocador") == "mejorado" and not j.talismanes.esta_roto("invocador"),
          "otro igual lo sube de nivel y lo repara")

# ---------------- 7. Anillos gastados (con durabilidad) y anillo roto del Gacha
print("--- Anillos rotos")
from juego.equipo import gacha as G
from juego.npc import vendedores as V
j = con_anillo(jug(energia=5000), "invocador", 5)
j.talismanes.durabilidad["invocador"] = 0
j.recalcular_talismanes()
comprobar(j.talismanes.esta_roto("invocador") and j.invocador is None, "sin durabilidad está roto y no da efecto")
comprobar("invocador" in G.anillos_disponibles(j) and V.puede_subir(j, "invocador"),
          "al máximo pero roto: el Gacha y el vendedor lo pueden dar para repararlo")
r = j.talismanes.agregar_anillo("invocador")
j.recalcular_talismanes()
comprobar(r == "reparado" and j.talismanes.durabilidad["invocador"] == 100 and j.invocador is not None,
          "otro igual lo repara (durabilidad 100) y vuelve a dar efecto")
comprobar("invocador" not in G.anillos_disponibles(j) and not V.puede_subir(j, "invocador"),
          "reparado y al máximo: ya no sale")
comprobar(TL.texto_resultado("mejorado", True) == "mejorado y reparado" and TL.texto_resultado("reparado") == "reparado",
          "textos: 'mejorado y reparado' / 'reparado'")
sup = pygame.Surface((80, 80))
TL.dibujar_objeto(sup, (40, 40), 20, "invocador", 0, gastado=True)
TL.dibujar_anillo_roto(sup, (40, 40), 20)
comprobar(TL.COLOR_ROTO == (150, 84, 46), "el anillo roto del Gacha es de hierro oxidado")

print()
if fallos:
    print(f"FALLO: {len(fallos)} comprobaciones")
    sys.exit(1)
print("Todo OK")
