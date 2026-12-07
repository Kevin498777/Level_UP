# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Pruebas del Gacha rediseñado (fase 1 + hueco de potenciadas). Uso: python -B test_gacha_v2.py <proyecto>
import os, sys, random, statistics as st, collections
os.environ["SDL_VIDEODRIVER"] = "dummy"
sys.path.insert(0, sys.argv[1])
import pygame
pygame.init(); pygame.display.set_mode((1, 1))
from juego.equipo import gacha as G; from juego.equipo import talismanes as TL; from juego.equipo import herramientas; from juego.equipo import habilidades
from juego.personajes.personaje import Personaje

fallos = []
def check(c, m):
    print(("OK   " if c else "FALLO"), m)
    if not c: fallos.append(m)

def nuevo(nivel=1):
    j = Personaje("T", 0, 0, 1, 1, 30, 2, 100, 0, (0, 0, 255), [habilidades.crear_habilidad("Cortar")],
                  herramientas.crear_herramienta("Espada Larga"), 0)
    for _ in range(nivel - 1): j.subir_nivel()
    return j
def todas_herr(j):
    for n in j.herramientas_faltantes(): j.agregar_herramienta(n)
    for h in j.coleccion_herramientas:                  # las legendarias al maximo: si no, siguen saliendo
        while h.rareza == TL.LEGENDARIO and h.subir_nivel(): pass
def todas_hab(j):
    for n in j.habilidades_faltantes(): j.agregar_habilidad(n)
def anillos_max(j):
    for a, d in TL.ANILLOS.items(): j.talismanes.anillos[a] = d["nivel_max"]
def r(p): return {k: round(v * 100, 1) for k, v in p.items()}

# ---------------- 1. Constantes
print("--- constantes")
check(G.COSTO_TIRADA == 15 and G.COSTO_TIRADA_MEJORADO == 20 and TL.PRECIO_ANILLO_ROTO == 10, "tirada 15, mejorada 20, anillo roto 10")
check(G.costo_tirada(nuevo(19)) == 15 and G.costo_tirada(nuevo(20)) == 20 and not G.gacha_mejorado(nuevo(19)) and G.gacha_mejorado(nuevo(20)), "el Gacha mejorado (20) se habilita al nivel 20")
j = nuevo(20); j.monedas = 19; check(G.tirar(j) is None, "a nivel 20 con 19 monedas no alcanza")
j = nuevo(); j.monedas = 15; G.tirar(j, random.Random(1)); check(j.monedas == 0, "a nivel 1 cobra 15 (%d)" % j.monedas)
check(G.PROB_NADA == 0.15 and G.PROB_AGOTADA == 0.05 and G.GARANTIA_LEGENDARIO == 90, "nada 15 %, agotada 5 %, garantía a las 90")

# ---------------- 2. Tablas de probabilidad (regla proporcional)
print("--- probabilidades")
H, A, N, T, C, P, Z = G.HERRAMIENTA, G.HABILIDAD, G.ANILLO, G.TOTEM, G.CAMPAMENTO, G.POTENCIADA, G.NADA
PESOS = {H: 22, A: 13, N: 41, T: 9, C: 6, P: 20}          # copia a proposito: avisa si cambian
check(G.PESOS_BASE == PESOS, "pesos base: herr 22, hab 13, anillo 41, totem 9, campamento 6, potenciada 20")
def tabla(cats, agotadas=()):
    """Probabilidades esperadas (en %) con la regla proporcional: nada 15, agotada 5, resto por peso."""
    libres = [c for c in cats if c not in agotadas]
    resto = 85 - 5 * len(agotadas)
    t = {c: (5 if c in agotadas else resto * PESOS[c] / sum(PESOS[x] for x in libres)) for c in cats}
    t[Z] = 15
    return t
def caso(nombre, j, esperado):
    p = r(G.probabilidades(j))
    ok = all(abs(p.get(k, 0) - v) < 0.06 for k, v in esperado.items()) and set(p) == set(esperado)
    check(ok and abs(sum(G.probabilidades(j).values()) - 1) < 1e-9, "%-34s %s" % (nombre, p))
BASE = (H, A, N, T, C)
caso("normal", nuevo(), tabla(BASE))
check(abs(G.probabilidades(nuevo())[C] - 0.056) < 0.001, "campamento rapido: 5.6 %% al empezar")
j = nuevo(); todas_herr(j); caso("todas las herramientas", j, tabla(BASE, (H,)))
j = nuevo(); todas_hab(j); caso("todas las habilidades", j, tabla(BASE, (A,)))
j = nuevo(); todas_herr(j); todas_hab(j); caso("herramientas + habilidades", j, tabla(BASE, (H, A)))
j = nuevo(); j.talismanes.totems = 5; caso("5 tótems", j, tabla(BASE, (T,)))
j = nuevo(); j.talismanes.campamentos = TL.CAMPAMENTO_MAX; caso("5 campamentos", j, tabla(BASE, (C,)))
j = nuevo(); todas_herr(j); todas_hab(j); j.talismanes.totems = 5; caso("herr + hab + 5 tótems", j, tabla(BASE, (H, A, T)))
j = nuevo(20); todas_herr(j); todas_hab(j); j.talismanes.totems = 5
caso("nv20: potenciada en lugar de habilidad", j, tabla((H, P, N, T, C), (H, T)))
# Cortar tiene potenciada (Desmantelar) desde el 26/11: la categoria potenciada esta libre
j = nuevo(20); caso("nv20 con Cortar (Desmantelar libre)", j, tabla(BASE + (P,)))
j = nuevo(20); j.agregar_habilidad("Destello"); caso("nv20 con Destello (Relámpago disponible)", j, tabla(BASE + (P,)))
j = nuevo(20); todas_herr(j); todas_hab(j); j.talismanes.totems = 5; [j.potenciar_habilidad(h.nombre) for h in j.coleccion_habilidades]
caso("nv20 con todas potenciadas", j, tabla((H, P, N, T, C), (H, P, T)))
j = nuevo(19); todas_hab(j); check(G.POTENCIADA not in G.probabilidades(j), "a nivel 19 no hay potenciadas")
def todo(j):
    todas_herr(j); todas_hab(j); anillos_max(j)
    j.talismanes.totems = TL.TOTEM_MAX; j.talismanes.campamentos = TL.CAMPAMENTO_MAX
    [j.potenciar_habilidad(h.nombre) for h in j.coleccion_habilidades]
j = nuevo(20); todo(j)
caso("todo conseguido (nada que ganar)", j, {H: 17, P: 17, N: 17, T: 17, C: 17, Z: 15})

# ---------------- 3. Anillos: solo los que pueden subir, rareza redistribuida
print("--- anillos")
j = nuevo()
for a, d in TL.ANILLOS.items():
    if d["rareza"] == TL.COMUN: j.talismanes.anillos[a] = d["nivel_max"]
rz = r(G.probabilidades_rareza(j))
check(TL.COMUN not in rz and abs(rz[TL.ESPECIAL] - 75) < 0.1 and abs(rz[TL.EPICO] - 22.5) < 0.1 and abs(rz[TL.LEGENDARIO] - 2.5) < 0.1,
      "comunes al máximo: la rareza común pasa a las demás %s" % rz)
rng = random.Random(1); sal = collections.Counter()
for _ in range(3000):
    j.talismanes.anillos.pop("vida", None); res = {}
    G._dar_anillo(j, rng, res := G._nuevo_resultado(G.ANILLO)); sal[res["id"]] += 1
    j.talismanes.anillos = {a: (d["nivel_max"] if d["rareza"] == TL.COMUN else 0) for a, d in TL.ANILLOS.items()}
check(not any(TL.ANILLOS[a]["rareza"] == TL.COMUN for a in sal), "nunca sale un anillo que ya está al máximo")
j = nuevo(); anillos_max(j); j.monedas = 0
res = G.tirar_anillo(j)
check(res["agotada"] and res["id"] == G.ROTO and j.talismanes.anillos_rotos == 1 and j.monedas == 0,
      "orbe del oso con todos al máximo: un anillo roto (sin monedas)")

# ---------------- 4. Garantía del legendario
print("--- garantía de legendario")
rng = random.Random(3)
def tiradas_hasta_legendario(j, rng):
    n = 0
    while True:
        j.monedas = G.costo_tirada(j); n += 1
        res = G.tirar(j, rng)
        if res.get("rareza") == TL.LEGENDARIO:
            return n, res["garantia"]
muestras = []
for k in range(4000):
    j = nuevo(); muestras.append(tiradas_hasta_legendario(j, rng))
ns = [m[0] for m in muestras]
check(max(ns) == 90, "nunca hacen falta más de 90 tiradas (máx. %d)" % max(ns))
por_suerte = sum(1 for n, g in muestras if not g)
check(all(g == (n == 90) for n, g in muestras), "solo la tirada 90 se marca como garantizada")
print("      tiradas hasta el 1er legendario: media %.1f, mediana %d | por suerte antes de la 90: %.1f %%"
      % (st.mean(ns), st.median(ns), 100 * por_suerte / len(ns)))
j = nuevo(); rng = random.Random(5)
n1, _ = tiradas_hasta_legendario(j, rng)
check(j.tiradas_sin_legendario == 0, "al salir el legendario la cuenta vuelve a 0")
n2, g2 = tiradas_hasta_legendario(j, rng)
check(n2 <= 90, "el segundo legendario también está garantizado en 90 (%d)" % n2)
j = nuevo(); j.tiradas_sin_legendario = 50
while True:
    res = G.tirar_anillo(j, random.Random(len(j.talismanes.anillos)))
    if res.get("rareza") == TL.LEGENDARIO or j.tiradas_sin_legendario != 50: break
check(j.tiradas_sin_legendario in (0, 50), "el orbe del oso no suma a la garantía y la reinicia si da legendario")
j = nuevo(); j.tiradas_sin_legendario = 89; j.monedas = 15
for a in TL.anillos_de_rareza(TL.LEGENDARIO):          # todos los legendarios al maximo
    j.talismanes.anillos[a] = TL.ANILLOS[a]["nivel_max"]
res = G.tirar(j, random.Random(0))
check(not res["garantia"], "con el legendario al máximo no hay garantía (tirada normal)")

# ---------------- 5. Frecuencias reales = tabla
print("--- frecuencias medidas (100 000 tiradas por caso)")
for nombre, prep in (("normal", lambda j: None), ("herr+hab", lambda j: (todas_herr(j), todas_hab(j)))):
    j = nuevo(); prep(j); esperado = {}
    for c, q in G.probabilidades(j).items():       # las agotadas dan un anillo roto: se cuentan juntas
        clave = "agotada" if c != G.NADA and G.categoria_agotada(j, c) else c
        esperado[clave] = esperado.get(clave, 0) + q
    rng = random.Random(11); cnt = collections.Counter()
    for _ in range(100000):
        snap = (dict(j.talismanes.anillos), j.talismanes.totems, list(j.coleccion_herramientas), list(j.coleccion_habilidades),
                j.talismanes.campamentos)
        j.monedas = G.costo_tirada(j); j.tiradas_sin_legendario = 0
        res = G.tirar(j, rng)
        cnt["agotada" if res["agotada"] else res["categoria"]] += 1
        j.talismanes.anillos, j.talismanes.totems = snap[0], snap[1]
        j.coleccion_herramientas, j.coleccion_habilidades, j.talismanes.campamentos = snap[2], snap[3], snap[4]
    med = {k: round(100 * v / 100000, 1) for k, v in cnt.items()}
    check(all(abs(med.get(k, 0) - 100 * p) < 0.5 for k, p in esperado.items()), "%-9s esperado %s | medido %s" % (nombre, r(esperado), med))

# ---------------- 6. Sin monedas infinitas
print("--- economía")
j = nuevo(20); todo(j)
j.monedas = 10 ** 6; rng = random.Random(2)
for _ in range(20000): G.tirar(j, rng)
neto = (j.monedas - 10 ** 6) / 20000
check(neto == -20 and j.talismanes.anillos_rotos == 20000,
      "con todo conseguido cada tirada cuesta 20 y da un anillo roto (%.2f monedas, %d rotos)" % (neto, j.talismanes.anillos_rotos))
check(TL.PRECIO_ANILLO_ROTO < G.COSTO_TIRADA, "vender el anillo roto (%d) da menos que la tirada (%d): sin monedas infinitas"
      % (TL.PRECIO_ANILLO_ROTO, G.COSTO_TIRADA))
j = nuevo(20); todas_hab(j); rng = random.Random(4); j.monedas = 10 ** 6
for _ in range(400): G.tirar(j, rng)
disenadas = {h.nombre for h in j.coleccion_habilidades if h.tiene_potenciada}
check(j.habilidades_potenciadas == disenadas, "a nivel 20 se consiguen todas las potenciadas disenadas (%s)" % sorted(j.habilidades_potenciadas))

print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
sys.exit(1 if fallos else 0)
