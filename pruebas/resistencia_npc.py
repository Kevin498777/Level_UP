"""Prueba de resistencia de los NPC sin ventana (Fase 4 del plan de NPC).

Arranca el bucle real del juego (mundo.iniciar_mundo) con los 6 humanos y los deja vivir
--minutos de juego (30 por defecto; el reloj va a 60 fps simulados, tan rapido como pueda el equipo)
con simulacion COMPLETA: la zona activa es todo el mapa, asi que cazan, huyen, se curan, suben de
nivel, mueren y reaparecen como si la camara los siguiera. El jugador espera inmortal en la casa.

Comprueba y resume:
- sin errores (cualquier excepcion para la prueba);
- memoria del proceso y numero de objetos de Python estables (sin fugas: la segunda mitad no
  crece mas que FUGA_MAXIMA_MB);
- el juego no se vuelve mas lento con el tiempo (ms por fotograma del primer y el ultimo tercio;
  solo se juzga desde el nivel 1: con --nivel la actividad cambia demasiado entre tercios);
- ciclo de vida: los humanos suben de nivel, mueren y reaparecen;
- XP por minuto de un humano con simulacion completa, por tramo de nivel, frente a la tabla de la
  simulacion resumida (mundo.XP_POR_MINUTO_RESUMEN): deberian parecerse (+-MARGEN_XP: varia mucho entre semillas).

Uso (desde la carpeta del proyecto):
    python -B pruebas/resistencia_npc.py                 30 min de juego
    python -B pruebas/resistencia_npc.py --minutos 5     mas corta
    python -B pruebas/resistencia_npc.py --nivel 15      los humanos empiezan en el nivel 15 (para
                                                         medir la XP por minuto de los tramos altos)
    python -B pruebas/resistencia_npc.py --semilla 7     otra partida (semilla del mundo y de los NPC)
    python -B pruebas/resistencia_npc.py --solo-humanos  sin las demas razas (para medir cuanto
                                                         estorban como peligro y competencia)
Escribe FALLO en las comprobaciones que no se cumplen (codigo de salida 1)."""
import gc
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

import psutil
import pygame
from juego.nucleo import mundo
from juego.equipo import habilidades
from juego.equipo import herramientas
from juego.personajes import personaje as PJ

DT_MS = 16
ANCHO, ALTO = 1280, 720
SEMILLA = 4040
VIDA_INMORTAL = 100000
FUGA_MAXIMA_MB = 40             # la memoria no puede crecer mas que esto en la segunda mitad
LENTITUD_MAXIMA = 0.25          # el ultimo tercio no puede ir un 25 % mas lento que el primero
MARGEN_XP = 0.40                # XP por minuto completa frente a la resumida: entre partidas (semillas)
                                # varia +-37 % segun las armas y habilidades que les toquen (02/12/2026)
MINUTOS_MINIMOS_TRAMO = 30      # humano-minutos en un tramo para compararlo (si no, no se juzga)

fallos = []


def comprobar(cond, texto):
    print(("OK   " if cond else "FALLO ") + texto)
    if not cond:
        fallos.append(texto)


def tramo(nivel):
    """Indice del tramo de XP_POR_MINUTO_RESUMEN al que pertenece 'nivel'."""
    k = 0
    for i, (desde, _) in enumerate(mundo.XP_POR_MINUTO_RESUMEN):
        if nivel >= desde:
            k = i
    return k


class Guion:
    def __init__(self, minutos, nivel=1):
        self.nivel_inicial = nivel
        self.total = int(minutos * 60 * 1000 / DT_MS)
        self.f = 0
        self.t_previo = None
        self.ctx = self.j = None
        self.ms = []                                # ms por fotograma
        self.memoria = []                           # (minuto, MB, objetos)
        self.proceso = psutil.Process()
        self.subidas = 0
        self.muertes = 0
        self.muertes_por_npc = 0                    # las que remato otro personaje (no la fauna)
        self.reapariciones = 0
        self.nivel_max = 1
        self.vistos = set()
        self.minutos_tramo = [0.0] * len(mundo.XP_POR_MINUTO_RESUMEN)
        self.xp_tramo = [0.0] * len(mundo.XP_POR_MINUTO_RESUMEN)

    def humanos(self):
        return [c for c in self.ctx.combatientes if getattr(c, "raza", None) == "Humanos"]

    def __call__(self, real_get):
        ahora = time.perf_counter()
        real_get()
        if self.ctx is None:
            loc = sys._getframe(2).f_locals
            self.j, self.ctx = loc["jugador"], loc["ctx"]
            for h in self.humanos():                # --nivel: los primeros humanos empiezan mas arriba
                for _ in range(self.nivel_inicial - 1):
                    h.subir_nivel()
                h.cerebro._gastar_puntos(h)
        if self.t_previo is not None:
            self.ms.append((ahora - self.t_previo) * 1000.0)
        self.f += 1
        if self.f >= self.total:
            return [pygame.event.Event(pygame.QUIT)]
        self.j.vida = self.j.vida_max
        humanos = self.humanos()
        for h in humanos:
            if id(h) not in self.vistos:
                if self.vistos:
                    self.reapariciones += self.f > 2
                self.vistos.add(id(h))
            self.nivel_max = max(self.nivel_max, h.nivel)
            self.minutos_tramo[tramo(h.nivel)] += DT_MS / 60000.0
        if self.f % int(60000 / DT_MS) == 0:        # cada minuto de juego
            gc.collect()
            mb = self.proceso.memory_info().rss / 1e6
            self.memoria.append((self.f * DT_MS / 60000.0, mb, len(gc.get_objects())))
            print("  min %4.0f  %.1f ms/fot  memoria %.0f MB  objetos %d  humanos %d  niveles %s" % (
                self.memoria[-1][0], sum(self.ms[-3000:]) / max(1, len(self.ms[-3000:])), mb, self.memoria[-1][2],
                len(humanos), sorted(h.nivel for h in humanos)), flush=True)
        self.t_previo = time.perf_counter()
        return []


def main():
    args = sys.argv[1:]
    minutos = float(args[args.index("--minutos") + 1]) if "--minutos" in args else 30.0
    nivel = int(args[args.index("--nivel") + 1]) if "--nivel" in args else 1
    semilla = int(args[args.index("--semilla") + 1]) if "--semilla" in args else SEMILLA
    solo_humanos = "--solo-humanos" in args
    random.seed(semilla)
    guion = Guion(minutos, nivel)

    # XP que gana cada humano (y en que tramo de nivel estaba al ganarla)
    ganar_xp = PJ.Personaje.ganar_xp

    def ganar_xp_contado(self, cantidad):
        if getattr(self, "raza", None) == "Humanos" and cantidad > 0 and self.nivel < PJ.NIVEL_MAXIMO:
            guion.xp_tramo[tramo(self.nivel)] += cantidad
        subidos = ganar_xp(self, cantidad)
        if getattr(self, "raza", None) == "Humanos":
            guion.subidas += subidos
        return subidos
    PJ.Personaje.ganar_xp = ganar_xp_contado

    retirar = mundo.retirar_combatientes_muertos

    def retirar_contado(ctx):
        caidos = retirar(ctx)
        guion.muertes += sum(1 for c in caidos if getattr(c, "raza", None) == "Humanos")
        guion.muertes_por_npc += sum(1 for c in caidos if getattr(c, "raza", None) == "Humanos"
                                     and isinstance(getattr(c, "ultimo_agresor", None), PJ.Personaje))
        return caidos
    mundo.retirar_combatientes_muertos = retirar_contado
    # Simulacion completa en todo el mapa: los 6 humanos siempre activos
    mundo.zona_activa = lambda vista: pygame.Rect(-100000, -100000, 300000, 300000)

    real_get = pygame.event.get
    pygame.event.get = lambda *a, **k: guion(real_get)
    pygame.key.get_pressed = lambda: type("Teclas", (), {"__getitem__": lambda s, k: False})()
    pygame.mouse.get_pos = lambda: (ANCHO // 2, ALTO // 2)
    pygame.display.Info = lambda: type("Info", (), {"current_w": ANCHO, "current_h": ALTO})()
    set_mode = pygame.display.set_mode
    pygame.display.set_mode = lambda tamano, flags=0: set_mode(tamano)
    pygame.time.Clock = lambda: type("Reloj", (), {"tick": lambda s, fps=0: DT_MS})()

    hab = [habilidades.crear_habilidad(n) for n in ("Destello", "Cortar", "Escudo") if n in habilidades.HABILIDADES_DISPONIBLES]
    config = {"npc": True, "nivel_mundo": 10, "semilla_npc": semilla, "nombre": "Resistencia", "vida": VIDA_INMORTAL,
              "npc_razas": ("Humanos",) if solo_humanos else None,
              "energia": 100, "fuerza": 2, "habilidades": hab, "herramienta": herramientas.crear_herramienta("Espada Larga")}
    print("Resistencia: %.0f min de juego con los humanos desde el nivel %d (simulacion completa)..." % (minutos, nivel),
          flush=True)
    t0 = time.perf_counter()
    try:
        mundo.iniciar_mundo(config)
        error = None
    except Exception as e:                      # cualquier error es un fallo de la prueba
        import traceback
        traceback.print_exc()
        error = e
    real = time.perf_counter() - t0
    print("Duracion real: %.0f s (%.1f fotogramas/s)" % (real, guion.f / max(real, 1e-9)))

    comprobar(error is None and guion.f >= guion.total - 1,
              "%.0f min de juego sin errores (%d fotogramas)" % (minutos, guion.f))
    if len(guion.memoria) >= 4:
        mitad = len(guion.memoria) // 2
        crec_mb = guion.memoria[-1][1] - guion.memoria[mitad][1]
        crec_obj = guion.memoria[-1][2] - guion.memoria[mitad][2]
        comprobar(crec_mb <= FUGA_MAXIMA_MB, "memoria estable en la segunda mitad: %+.0f MB (max +%d), %+d objetos"
                  % (crec_mb, FUGA_MAXIMA_MB, crec_obj))
    tercio = len(guion.ms) // 3
    if tercio:
        a = sum(guion.ms[:tercio]) / tercio
        b = sum(guion.ms[-tercio:]) / tercio
        texto = "no se vuelve mas lento: %.2f ms -> %.2f ms por fotograma" % (a, b)
        if nivel == 1:
            comprobar(b <= a * (1 + LENTITUD_MAXIMA), texto)
        else:                                   # con --nivel cambia mucho lo que pasa en pantalla
            print("     (informativo) " + texto)    # (un humano que reaparece con invocaciones...)
    comprobar(guion.subidas > 0, "los humanos suben de nivel (%d subidas, nivel maximo %d)" % (guion.subidas, guion.nivel_max))
    print("     muertes de humanos %d (%d a manos de otros personajes), reapariciones %d" % (
        guion.muertes, guion.muertes_por_npc, guion.reapariciones))
    if guion.ctx is not None:
        for h in guion.humanos():
            print("     %-9s nv%-2d %-14s %s" % (h.nombre, h.nivel, h.herramienta.nombre if h.herramienta else "-",
                                               ", ".join(x.nombre for x in h.habilidades)))
    if guion.muertes and minutos * 60 > 300 + 60:
        comprobar(guion.reapariciones > 0, "los humanos muertos reaparecen (a los 5 min)")

    print("XP por minuto de un humano con simulacion completa frente a la resumida (+-%d %%):" % (MARGEN_XP * 100))
    for i, (desde, xp_tabla) in enumerate(mundo.XP_POR_MINUTO_RESUMEN):
        hasta = mundo.XP_POR_MINUTO_RESUMEN[i + 1][0] - 1 if i + 1 < len(mundo.XP_POR_MINUTO_RESUMEN) else PJ.NIVEL_MAXIMO
        m = guion.minutos_tramo[i]
        if m < MINUTOS_MINIMOS_TRAMO:
            print("     nv%d-%d: %.1f humano-min, pocos datos (tabla %.2f XP/min)" % (desde, hasta, m, xp_tabla))
            continue
        real_xp = guion.xp_tramo[i] / m
        dif = (real_xp - xp_tabla) / xp_tabla
        comprobar(abs(dif) <= MARGEN_XP, "nv%d-%d: %.2f XP/min en %.0f humano-min (tabla %.2f, %+.0f %%)" % (
            desde, hasta, real_xp, m, xp_tabla, dif * 100))
    print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
