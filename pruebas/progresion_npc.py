"""Progresion de los NPC sin ventana: hasta que nivel llegan, con que arma, habilidades y anillos.

Dos modos (se pueden combinar):
  --juego MIN      bucle real del juego (mundo.iniciar_mundo) durante MIN minutos de juego con todas
                   las razas y el nivel de detalle de siempre: el jugador espera inmortal en la casa,
                   los NPC lejanos van en simulacion resumida y los cercanos en completa.
  --resumido H     H horas de juego con la simulacion resumida del juego (mundo.simular_resumido:
                   la misma XP por minuto y el mismo riesgo de muerte que usa el juego lejos de la
                   camara) para las 4 razas que suben de nivel, con reaparicion a los 5 min al nivel 1.
                   Rapido: sirve para horizontes largos (decenas de horas).
  --inmortal       con --resumido: nadie muere (cuanto tarda cada raza en su nivel maximo y como
                   queda su equipo al llegar).
  --semilla N      semilla (por defecto 4040).

Uso (desde la carpeta del proyecto):
    python -B pruebas/progresion_npc.py --resumido 100
    python -B pruebas/progresion_npc.py --resumido 100 --inmortal
    python -B pruebas/progresion_npc.py --juego 120
Es una medicion (informe), no una prueba de ejecutar_todo.py."""
import collections
import os
import random
import sys
import time

os.environ["SDL_VIDEODRIVER"] = "dummy"      # nunca abre ventana
os.environ["SDL_AUDIODRIVER"] = "dummy"
CARPETA = os.path.dirname(os.path.abspath(__file__))
PROYECTO = os.path.dirname(CARPETA)
sys.path.insert(0, PROYECTO)
os.chdir(PROYECTO)

import pygame
pygame.init()
from juego.nucleo import mundo
from juego.nucleo.limite_mundo import LIMITE
from juego.equipo import habilidades as H
from juego.equipo import herramientas as T
from juego.equipo import talismanes as TL
from juego.personajes import personaje as PJ
from juego.npc import cerebro as CB
from juego.npc import humanos as HU
from juego.npc import semihumanos as SH
from juego.npc import elfos as EL
from juego.npc import enanos as EN
from juego.terreno.navegacion import Navegador

SEMILLA = 4040
DT_MS = 16
ANCHO, ALTO = 1280, 720
RAZAS = (  # (raza, cantidad, crear, clase de cerebro, reaparicion en s)
    ("Humanos", HU.HUMANOS_CANTIDAD, HU.crear_humano, CB.CerebroBot, HU.REAPARICION),
    ("Semihumanos", SH.SEMIHUMANOS_CANTIDAD, SH.crear_por_indice, CB.CerebroBot, SH.REAPARICION),
    ("Elfos", EL.ELFOS_CANTIDAD, EL.crear_elfo, EL.CerebroElfo, EL.REAPARICION),
    ("Enanos", EN.ENANOS_CANTIDAD, EN.crear_enano, CB.CerebroBot, EN.REAPARICION),
)
STATS = ("vida_max", "fuerza", "cadencia", "energia_max", "escudo_max")


def ficha(c, horas=None):
    """Foto del NPC: raza, nivel, arma, habilidades, potenciada, anillos, estilo y estadisticas."""
    habs = []
    for h in c.habilidades:
        if h is getattr(c, "dominio", None):
            continue
        habs.append((h.nombre_mostrado() if callable(getattr(h, "nombre_mostrado", None)) else h.nombre, h.nivel,
                     bool(getattr(h, "potenciada_desbloqueada", False))))
    arma = c.herramienta
    anillos = {a: n for a, n in c.talismanes.anillos.items()}
    return {
        "raza": getattr(c, "raza", "?") + (":" + c.tipo_raza if getattr(c, "tipo_raza", None) else ""),
        "nivel": c.nivel, "nivel_max": c.nivel_maximo,
        "arma": (arma.nombre, getattr(arma, "nivel", 1)) if arma else ("-", 0),
        "habilidades": habs,
        "anillos": anillos, "equipados": list(c.talismanes.equipados()) if hasattr(c.talismanes, "equipados") else [],
        "estilo": getattr(getattr(c, "cerebro", None), "estilo", "?"),
        "stats": {s: round(float(getattr(c, s, 0) or 0), 1) for s in STATS},
        "puntos": c.puntos_mejora, "horas": horas,
    }


def informe(vidas, titulo, horas_totales):
    """vidas: lista de fichas (una por vida de NPC: al morir o al terminar)."""
    print("\n" + "=" * 78)
    print(titulo)
    print("=" * 78)
    por_raza = collections.defaultdict(list)
    for v in vidas:
        por_raza[v["raza"].split(":")[0]].append(v)
    for raza, vs in por_raza.items():
        tope = vs[0]["nivel_max"]
        niveles = sorted(v["nivel"] for v in vs)
        al_tope = [v for v in vs if v["nivel"] >= tope]
        print("\n%s (nivel maximo de la raza: %d) - %d vidas" % (raza, tope, len(vs)))
        print("  nivel alcanzado: medio %.1f, mediana %d, mejor %d" % (sum(niveles) / len(niveles),
                                                                    niveles[len(niveles) // 2], niveles[-1]))
        tramos = ((1, 9), (10, 19), (20, 29), (30, 39), (40, 49), (50, 50))
        print("  reparto: " + "  ".join("nv%d-%d: %d" % (a, b, sum(a <= n <= b for n in niveles))
                                         for a, b in tramos if a <= tope))
        print("  llegan a su nivel maximo (%d): %d de %d" % (tope, len(al_tope), len(vs)))
        if raza == "Humanos":
            print("  llegan al nivel 50: %d" % sum(n >= 50 for n in niveles))
        horas = [v["horas"] for v in al_tope if v["horas"] is not None]
        if horas:
            print("  horas de juego hasta el nivel maximo: media %.1f (min %.1f, max %.1f)" % (
                sum(horas) / len(horas), min(horas), max(horas)))
        mejores = sorted(vs, key=lambda v: -v["nivel"])[:max(len(al_tope), 5)]
        armas = collections.Counter(v["arma"][0] for v in vs)
        print("  armas (todas las vidas): " + ", ".join("%s %d" % a for a in armas.most_common()))
        habs = collections.Counter(h[0] for v in vs for h in v["habilidades"])
        print("  habilidades (todas las vidas): " + ", ".join("%s %d" % a for a in habs.most_common()))
        pot = collections.Counter(h[0] for v in vs for h in v["habilidades"] if h[2])
        print("  potenciadas desbloqueadas: " + (", ".join("%s %d" % a for a in pot.most_common()) or "ninguna"))
        anillos = collections.Counter(a for v in vs for a in v["anillos"])
        print("  anillos: " + (", ".join("%s %d" % a for a in anillos.most_common()) or "ninguno (los NPC no usan Gacha, vendedores ni anillos)"))
        estilos = collections.Counter(v["estilo"] for v in vs)
        print("  estilos de reparto de puntos: " + ", ".join("%s %d" % a for a in estilos.most_common()))
        print("  los %d de mas nivel:" % len(mejores))
        for v in mejores:
            print("    nv%-2d %-22s arma %-18s %-11s %s" % (
                v["nivel"], v["raza"], "%s nv%d" % v["arma"], v["estilo"],
                ", ".join("%s nv%d" % (h[0], h[1]) for h in v["habilidades"])))
            print("         vida %(vida_max).0f  fuerza %(fuerza).1f  cadencia %(cadencia).1f  energia %(energia_max).0f  "
                  "escudo %(escudo_max).0f" % v["stats"] + "  puntos sin gastar %d" % v["puntos"])


# ------------------------------------------------------------------ simulacion resumida
def modo_resumido(horas, inmortal, semilla):
    pygame.display.set_mode((10, 10))
    rng = random.Random(semilla)
    PASO = mundo.RESUMEN_CADA
    if inmortal:
        mundo.MUERTES_POR_MINUTO_RESUMEN = 0.0
    huecos = []          # [raza, k, crear, cerebro, reaparicion, npc o None, espera, t_nacio]

    def nacer(h, t):
        raza, k, crear, clase, _ = h[:5]
        c = crear(k, LIMITE.punto_al_azar(400, rng), rng)
        c.cerebro = clase(Navegador(None), random.Random(rng.random()), odio=False)
        c.cerebro.nav.objetivo = pygame.Vector2(c.posicion)
        h[5], h[7] = c, t
        h[8] = None
    for raza, n, crear, clase, reap in RAZAS:
        for k in range(n):
            h = [raza, k, crear, clase, reap, None, 0.0, 0.0, None]
            nacer(h, 0.0)
            huecos.append(h)
    vidas = []
    total = horas * 3600.0
    t = 0.0
    t0 = time.perf_counter()
    while t < total:
        t += PASO
        for h in huecos:
            c = h[5]
            if c is None:
                h[6] -= PASO
                if h[6] <= 0:
                    nacer(h, t)
                continue
            mundo.simular_resumido(c, PASO, rng)
            if h[8] is None and c.nivel >= c.nivel_maximo:
                h[8] = (t - h[7]) / 3600.0
            if c.vida <= 0:
                vidas.append(ficha(c, h[8]))
                h[5], h[6] = None, h[4]
        if int(t) % 36000 == 0:
            vivos = [h[5] for h in huecos if h[5] is not None]
            print("  hora %5.1f  niveles: %s" % (t / 3600, " ".join(
                "%s%d" % (c.raza[0], c.nivel) for c in sorted(vivos, key=lambda c: (c.raza, -c.nivel)))), flush=True)
    for h in huecos:
        if h[5] is not None:
            vidas.append(ficha(h[5], h[8]))
    print("(%.0f s reales)" % (time.perf_counter() - t0))
    informe(vidas, "SIMULACION RESUMIDA: %.0f h de juego%s, semilla %d" % (
        horas, " SIN MUERTES" if inmortal else " (con el riesgo de muerte del juego)", semilla), horas)


# ------------------------------------------------------------------ bucle real
def modo_juego(minutos, semilla):
    random.seed(semilla)
    estado = {"f": 0, "ctx": None, "j": None, "nacio": {}, "al_tope": {}}
    total = int(minutos * 60 * 1000 / DT_MS)
    vidas = []

    def tick(real_get):
        real_get()
        if estado["ctx"] is None:
            loc = sys._getframe(2).f_locals
            estado["j"], estado["ctx"] = loc["jugador"], loc["ctx"]
        estado["f"] += 1
        if estado["f"] >= total:
            return [pygame.event.Event(pygame.QUIT)]
        j, ctx = estado["j"], estado["ctx"]
        j.vida = j.vida_max
        t = estado["f"] * DT_MS / 1000.0
        for c in ctx.combatientes:
            if getattr(c, "raza", None) in ("Humanos", "Semihumanos", "Elfos", "Enanos"):
                estado["nacio"].setdefault(id(c), t)
                if id(c) not in estado["al_tope"] and c.nivel >= c.nivel_maximo:
                    estado["al_tope"][id(c)] = (t - estado["nacio"][id(c)]) / 3600.0
        if estado["f"] % int(600000 / DT_MS) == 0:          # cada 10 min de juego
            print("  min %4.0f  niveles: %s" % (t / 60, " ".join(
                "%s%d" % (c.raza[0], c.nivel) for c in sorted(ctx.combatientes, key=lambda c: (getattr(c, "raza", ""), -c.nivel))
                if getattr(c, "raza", None) not in (None, "Guardian"))), flush=True)
        return []

    retirar = mundo.retirar_combatientes_muertos

    def retirar_contado(ctx):
        caidos = retirar(ctx)
        for c in caidos:
            if getattr(c, "raza", None) in ("Humanos", "Semihumanos", "Elfos", "Enanos"):
                vidas.append(ficha(c, estado["al_tope"].get(id(c))))
        return caidos
    mundo.retirar_combatientes_muertos = retirar_contado

    real_get = pygame.event.get
    pygame.event.get = lambda *a, **k: tick(real_get)
    pygame.key.get_pressed = lambda: type("Teclas", (), {"__getitem__": lambda s, k: False})()
    pygame.mouse.get_pos = lambda: (ANCHO // 2, ALTO // 2)
    pygame.display.Info = lambda: type("Info", (), {"current_w": ANCHO, "current_h": ALTO})()
    set_mode = pygame.display.set_mode
    pygame.display.set_mode = lambda tamano, flags=0: set_mode(tamano)
    pygame.time.Clock = lambda: type("Reloj", (), {"tick": lambda s, fps=0: DT_MS})()
    hab = [H.crear_habilidad(n) for n in ("Destello", "Cortar") if n in H.HABILIDADES_DISPONIBLES]
    config = {"npc": True, "nivel_mundo": 1, "semilla_npc": semilla, "nombre": "Progresion", "vida": 100000,
              "energia": 100, "fuerza": 2, "habilidades": hab, "herramienta": T.crear_herramienta("Espada Larga")}
    t0 = time.perf_counter()
    mundo.iniciar_mundo(config)
    print("(%.0f s reales)" % (time.perf_counter() - t0))
    for c in estado["ctx"].combatientes:
        if getattr(c, "raza", None) in ("Humanos", "Semihumanos", "Elfos", "Enanos"):
            vidas.append(ficha(c, estado["al_tope"].get(id(c))))
    informe(vidas, "BUCLE REAL: %.0f min de juego, todas las razas, semilla %d" % (minutos, semilla), minutos / 60)


def main():
    a = sys.argv[1:]
    semilla = int(a[a.index("--semilla") + 1]) if "--semilla" in a else SEMILLA
    if "--resumido" in a:
        modo_resumido(float(a[a.index("--resumido") + 1]), "--inmortal" in a, semilla)
    if "--juego" in a:
        modo_juego(float(a[a.index("--juego") + 1]), semilla)
    if "--resumido" not in a and "--juego" not in a:
        print(__doc__)


if __name__ == "__main__":
    main()
