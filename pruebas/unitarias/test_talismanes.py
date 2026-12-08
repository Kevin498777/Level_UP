# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Talismanes v2: anillos (rarezas y efectos nuevos), anillos de sombra y Tótem de vida.
import os, sys, random
os.environ["SDL_VIDEODRIVER"] = "dummy"
sys.path.insert(0, sys.argv[1]); os.chdir(sys.argv[1])
import pygame
pygame.init(); pygame.display.set_mode((10, 10))
from juego.equipo import talismanes as TL; from juego.equipo import herramientas; from juego.equipo import habilidades as H
from juego.personajes.personaje import Personaje

fallos = []
def check(c, m):
    print(("OK   " if c else "FALLO"), m)
    if not c: fallos.append(m)
def jug(herr="Espada Larga"):
    return Personaje("T", 0, 0, 1, 2, 20, 2, 100, 0, (0, 0, 255), [], herramientas.crear_herramienta(herr), 0)
def subir(j, a, n):
    for _ in range(n): j.talismanes.agregar_anillo(a)

# --- rarezas y niveles maximos
C, E, P, L = TL.COMUN, TL.ESPECIAL, TL.EPICO, TL.LEGENDARIO
esperado = dict(viento=C, fuerza=C, energia=C, sombra_conejo=C, regen_vital=C, brujula=C, fantasma=C, caballero=C, luminoso=C,
                def_magica=E, def_fisica=E, mapa=E, potenciador=E, acuatica=E, concentracion=E, retirada=E, ladron=E,
                vida=P, sombra_lobo=P, recarga=P, sobrecarga=P, invocador=P, pacto_botanico=P,
                cadencia=L, regeneracion=L, sacrificio=L, furia=L, sol_luna=TL.TRASCENDENTAL)
check({a: d["rareza"] for a, d in TL.ANILLOS.items()} == esperado,
      "rarezas: 9 comunes, 8 especiales, 6 epicos (vida, sombra lobo, recarga, sobrecarga, invocador, pacto botanico), 4 legendarios (cadencia, regeneracion, sacrificio, furia)")
check(TL.NIVEL_MAX_RAREZA == {C: 10, E: 7, P: 5, L: 3, TL.TRASCENDENTAL: 1}
      and all(d["nivel_max"] == TL.NIVEL_MAX_RAREZA[d["rareza"]] for d in TL.ANILLOS.values()),
      "nivel maximo fijo por rareza (02/12): comun 10, especial 7, epico 5, legendario 3")
c = TL.ColeccionTalismanes()
check(c.agregar_anillo("fuerza") == "nuevo" and c.agregar_anillo("fuerza") == "mejorado", "nuevo y repetido")
for _ in range(20): c.agregar_anillo("fuerza")
check(c.anillos["fuerza"] == 10 and c.agregar_anillo("fuerza") == "maximo", "fuerza tope 10; al maximo devuelve")
for _ in range(5): c.agregar_totem()
check(c.totems == 5 and c.agregar_totem() == "maximo", "totem hasta 5")

# --- limites de equipo
c = TL.ColeccionTalismanes()
for a in TL.ANILLOS: c.agregar_anillo(a)
check(c.equipar("vida")[0] and c.equipar("sombra_lobo")[0], "2 epicos equipados")
ok, m = c.equipar("recarga")
check(not ok and "épico" in m, "un tercer epico no: " + str(m))
c.quitar(1)
check(c.equipar("regeneracion")[0] and c.equipar("def_fisica")[0], "legendario + especial")
ok, m = c.equipar("viento")
check(not ok and "huecos" in m and len(c.huecos) == 3, "nivel 1: 3 huecos, un cuarto objeto no cabe")

# --- huecos segun el nivel (02/12): 3 hasta el 9, 4 del 10 al 19 y 5 desde el 20
check([TL.huecos_de_nivel(n) for n in (1, 9, 10, 19, 20, 30, 40)] == [3, 3, 4, 4, 5, 5, 5], "huecos 3 / 4 (nv10) / 5 (nv20)")
j = jug()
for _ in range(8): j.subir_nivel()
check(j.nivel == 9 and len(j.talismanes.huecos) == 3, "nivel 9: 3 huecos")
j.subir_nivel()
check(len(j.talismanes.huecos) == 4, "al subir al nivel 10 se gana el 4.o hueco")
for _ in range(10): j.subir_nivel()
check(j.nivel == 20 and len(j.talismanes.huecos) == 5, "nivel 20: 5 huecos")
for _ in range(20): j.subir_nivel()
check(len(j.talismanes.huecos) == 5, "nivel %d: siguen 5" % j.nivel)
c = TL.ColeccionTalismanes()
for a in TL.ANILLOS: c.agregar_anillo(a)
c.ajustar_huecos(5)
check(all(c.equipar(a)[0] for a in ("viento", "fuerza", "energia", "brujula")), "4 comunes a la vez")
ok, m = c.equipar("fantasma")
check(not ok and m == "Solo puedes equipar 4 comunes a la vez", "un quinto comun no: " + str(m))
c = TL.ColeccionTalismanes(); [c.agregar_anillo(a) for a in TL.ANILLOS]; c.ajustar_huecos(5)
check(all(c.equipar(a)[0] for a in ("mapa", "acuatica", "retirada")), "3 especiales a la vez")
ok, m = c.equipar("def_fisica")
check(not ok and m == "Solo puedes equipar 3 especiales a la vez", "un cuarto especial no: " + str(m))
ok, m = c.equipar("sacrificio")
check(ok and c.equipar("vida")[0] and not c.equipar("cadencia")[0], "5 huecos: 3 especiales + legendario + epico, 2.o legendario no")
c.agregar_totem()
check("huecos" in c.equipar(TL.TOTEM)[1], "con los 5 llenos el totem no cabe")
c.quitar(1)
quitados = c.ajustar_huecos(3)
check(quitados == ["vida"] and c.huecos == ["mapa", "retirada", "sacrificio"] and "vida" in c.anillos,
      "con menos huecos se juntan y se quitan los ultimos (vuelven a la coleccion): %s" % quitados)

# --- efectos
j = jug(); v0 = j.vida_max
subir(j, "vida", 1); j.talismanes.equipar("vida"); j.recalcular_talismanes()
check(j.vida_max == v0 + 4 and j.vida == 20, "vida nv1: +4 (no cura)")
subir(j, "vida", 4); j.recalcular_talismanes()
check(j.vida_max == v0 + 20, "vida nv5: +20")
j.talismanes.quitar(0); j.recalcular_talismanes()
check(j.vida_max == v0, "quitarlo resta exacto")
j = jug(); e0 = j.energia_max
subir(j, "energia", 10); subir(j, "cadencia", 5)
j.talismanes.equipar("energia"); j.talismanes.equipar("cadencia"); j.recalcular_talismanes()
check(j.energia_max == e0 + 25 and abs(j.cadencia - 1.5) < 1e-9, "energia nv10 +25, cadencia nv5 +1.5")
j = jug(); subir(j, "viento", 10); j.talismanes.equipar("viento"); j.recalcular_talismanes()
j.herramienta.activa = False; j.actualizar_velocidad()
check(abs(j.velocidad - round(j.velocidad_base * 1.10, 2)) < 1e-9, "viento nv10: +10%% (%.2f)" % j.velocidad)
j = jug(); d0 = j.herramienta.calcular_dano(j)
subir(j, "fuerza", 10); j.talismanes.equipar("fuerza"); j.recalcular_talismanes()
check(abs(j.herramienta.calcular_dano(j) - round(d0 * 1.10, 2)) < 0.011, "fuerza nv10: +10%% al arma (%.2f -> %.2f)" % (d0, j.herramienta.calcular_dano(j)))
j = jug()
for a in ("def_fisica", "def_magica"):
    subir(j, a, 7); j.talismanes.equipar(a)
j.recalcular_talismanes()
check(j.escudo_max == 20 and j.escudo_magico_max == 20, "defensas nv7: +20 (base 0)")
j2 = jug(); subir(j2, "def_fisica", 1); j2.talismanes.equipar("def_fisica"); j2.recalcular_talismanes()
check(abs(j2.escudo_max - 20 / 7) < 0.01, "defensa nv1: +%.2f" % j2.escudo_max)
j.escudo = 0; j.tiempo_sin_dano_escudo = 10; j.actualizar_regeneracion_escudo(1.0)
check(abs(j.escudo - 1.1) < 1e-9, "regeneracion del escudo +10% fijo")
for n in (1, 2, 3):
    j = jug(); j.vida = 5
    subir(j, "regeneracion", n); j.talismanes.equipar("regeneracion"); j.recalcular_talismanes()
    for _ in range(61): j.actualizar_talismanes(0.1)
    check(abs(j.vida - (5 + 0.3 * n * 6)) < 0.05, "regeneracion nv%d: +%.1f/s (6 s -> %.1f)" % (n, 0.3 * n, j.vida))

# --- anillos de sombra
s1 = TL.stats_sombra("conejo", 1); s10 = TL.stats_sombra("conejo", 10)
check(s1["dano"] == 0.5 and s10["dano"] == 5.0 and s1["reaparicion"] == 10 and s10["reaparicion"] == 5,
      "conejo: dano 0.5 -> 5, reaparece 10 s -> 5 s")
hc = H.InvocacionConejos()
check(s1["vida"] == hc.vida_conejo, "conejo nv1 = vida de la habilidad nv1")
l1 = TL.stats_sombra("lobo", 1); l5 = TL.stats_sombra("lobo", 5)
hl = H.InvocacionLobos()
while hl.subir_nivel(): pass
check(l1["dano"] == 4 and l5["dano"] == 30 and l5["vida"] == hl.vida_lobo and l1["reaparicion"] == 8 and l5["reaparicion"] == 4,
      "lobo (epico, 5 niveles): dano 4 -> 30, vida nv5 = habilidad nv20 (%d), reaparece 8 s -> 4 s" % l5["vida"])
check(TL.stats_sombra("lobo", 3)["reaparicion"] == 6 and TL.stats_sombra("lobo", 3)["dano"] == 17,
      "lineal (lobo nv3: dano 17, reaparece en 6 s)")

j = jug(); j.posicion = pygame.Vector2(1000, 1000)
subir(j, "sombra_lobo", 1); j.talismanes.equipar("sombra_lobo"); j.recalcular_talismanes()
j.sombras_anillo.actualizar(0.016, j)
crs = j.sombras_anillo.criaturas
check(len(crs) == 1 and isinstance(crs[0], H.Lobo) and crs[0].dano == 4, "al equipar aparece 1 lobo sombra (dano 4)")
lobo = crs[0]
for _ in range(60): j.sombras_anillo.actualizar(0.016, j)
check((lobo.posicion - j.posicion).length() < 200, "te sigue sin objetivo")
class Enemigo:
    def __init__(self, pos): self.posicion = pygame.Vector2(pos); self.radio = 10; self.vida = 100; self.vivo = True
    def recibir_dano(self, d, t="fisico", dir=None):
        self.vida -= d; self.vivo = self.vida > 0; return d
en = Enemigo(j.posicion + pygame.Vector2(80, 0))
for _ in range(120): j.sombras_anillo.actualizar(0.016, j)
check(en.vida == 100, "no ataca a un enemigo que no te ha atacado")
TL.marcar_agresor(j, en)
for _ in range(240): j.sombras_anillo.actualizar(0.016, j)
check(en.vida < 100, "si el enemigo te ataca, la sombra lo ataca (vida %.0f)" % en.vida)
lobo.recibir_dano(999)
j.sombras_anillo.actualizar(0.016, j)
check(not j.sombras_anillo.criaturas, "muerta la sombra, no esta")
for _ in range(int(7.5 / 0.1)): j.sombras_anillo.actualizar(0.1, j)
check(not j.sombras_anillo.criaturas, "aun no reaparece a los 7.5 s (nv1: 8 s)")
for _ in range(10): j.sombras_anillo.actualizar(0.1, j)
check(len(j.sombras_anillo.criaturas) == 1, "reaparece a los 8 s")
viejo = j.sombras_anillo.criaturas[0]
j.talismanes.quitar(0); j.recalcular_talismanes()
check(not viejo.vivo and not j.sombras_anillo.criaturas, "quitar el anillo hace desaparecer la sombra")
j = jug(); subir(j, "sombra_conejo", 3); subir(j, "sombra_lobo", 2)
j.talismanes.equipar("sombra_conejo"); j.talismanes.equipar("sombra_lobo"); j.recalcular_talismanes()
j.sombras_anillo.actualizar(0.016, j)
check(len(j.sombras_anillo.criaturas) == 2 and j.sombras_anillo in j.fuentes_criaturas(), "conejo y lobo a la vez; cuentan como sombras del jugador")
j.sombras_anillo.matar_todas()
check(not j.sombras_anillo.criaturas and j.sombras_anillo.esperas, "matar_todas (totem/muerte): vuelven tras su tiempo")

# --- totem
j = jug(); j.talismanes.agregar_totem()
check(not j.talismanes.usar_totem(), "sin equipar no salva")
j.talismanes.equipar(TL.TOTEM)
check(j.talismanes.usar_totem() and TL.TOTEM not in j.talismanes.huecos, "equipado salva y libera el hueco al gastarse")
# --- brujula (02/12): +5 % en nv1 -> +60 % en nv10 caminando hacia la tumba
check(TL.ANILLOS["brujula"]["efecto"](1) == {"brujula_pct": 0.05} and TL.ANILLOS["brujula"]["efecto"](10) == {"brujula_pct": 0.6},
      "brujula: +5 % (nv1) -> +60 % (nv10) hacia la tumba")
print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
sys.exit(1 if fallos else 0)
