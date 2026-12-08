# --- Cabecera comun de pruebas/: se puede ejecutar sola y nunca abre ventana
import os as _os, sys as _sys, tempfile as _tmp
_PROY = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); _os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_sys.argv[1:] = [_PROY, _os.path.join(_tmp.gettempdir(), "level_up_pruebas")]   # proyecto, capturas
_os.makedirs(_sys.argv[2], exist_ok=True); _os.chdir(_PROY); _sys.path.insert(0, _PROY)
# ---
# Pixel art: mosaico del campo y sprite del jugador (logica + capturas en el bucle real).
import os, sys
import pygame
pygame.init()
from juego.nucleo import mundo; from juego.nucleo import sprites
from juego.equipo import herramientas as T
from juego.personajes.personaje import Personaje

pygame.display.Info = lambda: type("I", (), {"current_w": 1600, "current_h": 900})()
_sm = pygame.display.set_mode
pygame.display.set_mode = lambda size, flags=0: _sm(size)
pygame.time.Clock = lambda: type("Reloj", (), {"tick": lambda s, fps=0: 16, "get_fps": lambda s: 60.0})()
pygame.key.get_pressed = lambda: type("T", (), {"__getitem__": lambda self, k: False})()
fallos = []


def comprobar(ok, texto):
    print("OK   " if ok else "FALLO", texto)
    if not ok:
        fallos.append(texto)


# ------------------------------------------------------------ Suelo
total = 300 * 300
cuenta = {}
for i in range(-150, 150):
    for j in range(-150, 150):
        n = sprites.bloque_de(i, j)
        cuenta[n] = cuenta.get(n, 0) + 1
for nombre, prob in sprites.PROB_BLOQUES:
    comprobar(abs(cuenta.get(nombre, 0) / total - prob) < 0.004, "%s sale en el %.1f %% de los bloques" % (nombre, 100 * cuenta.get(nombre, 0) / total))
comprobar(sprites.bloque_de(7, -3) == sprites.bloque_de(7, -3), "cada casilla tiene siempre el mismo bloque")
lienzo = pygame.Surface((200, 200)); lienzo.fill((255, 0, 255))
comprobar(sprites.dibujar_campo(lienzo, pygame.Rect(10, 10, 100, 100), (0, 0)), "estan las 4 imagenes del suelo")
comprobar(lienzo.get_at((9, 50))[:3] == (255, 0, 255) == lienzo.get_at((110, 50))[:3] and lienzo.get_at((10, 10))[:3] != (255, 0, 255)
          and lienzo.get_clip() == lienzo.get_rect(), "el suelo no se sale de su zona")

# ------------------------------------------------------------ Arbol frondoso y pino
from juego.terreno import vegetacion as V
# hojas que ya dibujo el usuario (las que falten salen del pequeno ampliado)
HOJAS_DIBUJADAS = {("frondoso", "pequeno"), ("frondoso", "grande"), ("pino", "pequeno")}
for tipo in ("frondoso", "pino"):
    arb = sprites.arboles(tipo)
    comprobar(set(arb) == {"pequeno", "grande"}, "%s pequeno y grande cargados" % tipo)
    for tam, sp in arb.items():
        junto = sp.tronco.copy(); junto.blit(sp.copa, (0, 0))
        hoja = sprites._leer("flora", sprites.HOJAS_ARBOL[tipo][tam])
        if (tipo, tam) in HOJAS_DIBUJADAS:
            comprobar(hoja is not None and hoja.get_size() == (sprites.ARBOL_LIENZO[tam][0] * 2, sprites.ARBOL_LIENZO[tam][1]),
                      "%s %s: hoja [completo | tronco] con su tamano" % (tipo, tam))
        if hoja is not None:
            completo = pygame.Surface(sprites.ARBOL_LIENZO[tam], pygame.SRCALPHA); completo.blit(hoja, (0, 0))
            comprobar(pygame.image.tobytes(junto, "RGBA") == pygame.image.tobytes(completo, "RGBA"), "%s %s: tronco + copa = arbol completo" % (tipo, tam))
        # la falda del pino grande baja hasta junto al pie del tronco, pero nunca por debajo de el
        comprobar(sp.tronco.get_size() == sprites.ARBOL_LIENZO[tam] and sp.caja_copa.top < sp.caja_tronco.top
                  and sp.caja_copa.bottom <= sp.caja_tronco.bottom, "%s %s: lienzo y copa encima del tronco" % (tipo, tam))
    for escala, tam in ((1.0, "pequeno"), (1.44, "pequeno"), (1.45, "grande"), (1.9, "grande")):
        a = V.Arbol(500, 500, tipo, escala, 7, 34)
        comprobar(a.sprite is arb[tam] and a.rect.contains(sprites.caja_arbol(a.centro, escala)), "%s escala %.2f usa el dibujo %s y su rect lo cubre" % (tipo, escala, tam))
comprobar(sprites.arboles("frondoso")["pequeno"] is not sprites.arboles("pino")["pequeno"], "frondoso y pino son dibujos distintos")
comprobar(V.Arbol(500, 500, "seco", 1.0, 7, 34).sprite is None, "los arboles secos siguen dibujados por codigo")
a = V.Arbol(100, 150, "frondoso", 1.0, 7, 34)
class _E:
    def __init__(self, x, y): self.posicion = pygame.Vector2(x, y); self.radio = 20
veg = V.SistemaVegetacion.__new__(V.SistemaVegetacion); veg.arboles = [a]
for ent, tronco_encima, desv in ((_E(100, 300), False, False), (_E(100, 120), True, True), (_E(100, 175), False, False)):
    llamadas = []
    a.dibujar_tronco_encima = lambda *x: llamadas.append("tronco")
    a.dibujar_copa = lambda pant, desp, d=False: llamadas.append(d)
    veg.dibujar_arboles_copas(pygame.Surface((10, 10)), pygame.Rect(0, 0, 400, 400), (0, 0), [ent])
    comprobar(("tronco" in llamadas) == tronco_encima and llamadas[-1] == desv,
              "entidad en y=%d: tronco encima %s, copa desvanecida %s" % (ent.posicion.y, tronco_encima, desv))
del a.dibujar_tronco_encima, a.dibujar_copa

g = sprites.cargar_guerrero()
p = Personaje("P", 100, 100, 1, 3, 30, 2, 100, 0, (0, 0, 255), [], T.crear_herramienta("Espada Larga"))
comprobar(Personaje.sprite is None and p.sprite is None, "los demas personajes siguen con su circulo")
for angulo, k in ((180, 0), (135, 1), (90, 2), (45, 3), (0, 4), (359, 4), (315, 5), (270, 6), (225, 7), (181, 0)):
    p.angulo = angulo
    comprobar(g.cuadro(p) is g.poses[k], "a %d grados usa el dibujo %d" % (angulo, k))
p.angulo = 180; p.destino = pygame.Vector2(100, 400)
vistos = set()
for c in range(12):
    p.reloj = (c + 0.5) * sprites.SEGUNDOS_POR_CUADRO
    vistos.add(id(g.cuadro(p)))
comprobar(len(vistos) == 12, "caminando al sur recorre los 12 cuadros")
ojos = lambda: pygame.image.tobytes(g.cuadro(p).subsurface(sprites.ZONA_OJOS), "RGBA")
cerrados = []
for c in range(1800):                                   # 18 s andando, cada 0.01 s
    p.reloj = c / 100
    cerrados.append(ojos() != pygame.image.tobytes(g.poses[0].subsurface(sprites.ZONA_OJOS), "RGBA"))
veces = sum(b and not a for a, b in zip(cerrados, cerrados[1:]))
comprobar(veces == 3 and sum(cerrados) < 150, "parpadea 1 vez cada 6 s (%d en 18 s)" % veces)
comprobar(all(q.get_at((36, 24)).a == 0 for q in g.poses + g.caminar[0]), "la marca de direccion no se ve")
for angulo, k, nombre, n in ((0, 4, "norte", 16), (45, 3, "noreste", 16), (315, 5, "noroeste", 16), (90, 2, "este", 17), (270, 6, "oeste", 17)):
    p.angulo = angulo; p.destino = p.posicion + pygame.Vector2(1000, 0).rotate(-angulo - 90)
    cuadros = g.caminar.get(k, [])
    vistos = set()
    for c in range(len(cuadros)):
        p.reloj = (c + 0.5) * sprites.SEGUNDOS_POR_CUADRO
        vistos.add(id(g.cuadro(p)))
    comprobar(len(cuadros) == n and len(vistos) == n, "caminando al %s recorre los %d cuadros" % (nombre, n))
comprobar(all(pygame.image.tobytes(pygame.transform.flip(a, True, False), "RGBA") == pygame.image.tobytes(b, "RGBA")
              for a, b in zip(g.caminar[3] + g.caminar[2], g.caminar[5] + g.caminar[6])), "noroeste y oeste son noreste y este en espejo")
comprobar(all(q.get_bounding_rect().width and q.get_at((36, 24)).a == 0 for k in g.caminar for q in g.caminar[k]),
          "ningun cuadro de caminar esta vacio ni ensena la marca de direccion")
p.angulo = 315; p.destino = pygame.Vector2(p.posicion)
comprobar(g.cuadro(p) is g.poses[5], "quieto al noroeste usa su pose")
leer = sprites._leer
sprites._leer = lambda *a: None
comprobar(sprites.cargar_guerrero() is None, "sin imagenes vuelve el dibujo por codigo")
sprites._leer = leer

# ------------------------------------------------------------ Bucle real
st = {"f": 0}
real_get = pygame.event.get
CADA = 40
PARADAS = ("inicio", "jardin", "campo", "arma_norte", "bosque", "lago", "seco", "noche", "golpe", "invisible")


def get(*a, **k):
    real_get()
    L = sys._getframe(1).f_locals
    j = L["jugador"]
    f = st["f"]; st["f"] += 1
    paso, resto = divmod(f, CADA)
    if paso >= len(PARADAS):
        comprobar(j.sprite is not None, "el jugador lleva su sprite")
        return [pygame.event.Event(pygame.QUIT)]
    nombre = PARADAS[paso]
    if resto == 0:
        c = mundo.CENTRO_MUNDO
        donde = {"jardin": c + pygame.Vector2(0, 260), "campo": c + pygame.Vector2(900, -700), "arma_norte": c + pygame.Vector2(900, -700),
                 "bosque": pygame.Vector2(L["vegetacion"].bosques[0][0]),
                 "seco": next(a.centro for a in L["vegetacion"].arboles if a.tipo == "seco") + pygame.Vector2(50, 60),
                 "lago": L["charcos"][0].centro + pygame.Vector2(L["charcos"][0].radio + 60, 0)}.get(nombre)
        if donde is not None:
            j.posicion = pygame.Vector2(donde); j.destino = pygame.Vector2(donde)
        if nombre == "arma_norte":
            j.angulo = 0.0
            j.alternar_arma()
        if nombre == "noche":
            L["ciclo"].saltar_fase(); L["ciclo"].actualizar(60)
        j.vida = j.vida_max
    if nombre == "campo":
        j.destino = j.posicion + pygame.Vector2(0, 60)               # caminando al sur
    if nombre == "golpe" and resto == CADA - 3:
        j.vida -= 2
    if nombre == "invisible":
        j.visibilidad = 0.0
    if resto == CADA - 1:
        pygame.image.save(L["pantalla"], os.path.join(sys.argv[2], "sprites_%s.png" % nombre))
    return []


pygame.event.get = get
mundo.iniciar_mundo({"npc": False, "nivel_mundo": None, "nombre": "t", "vida": 30, "energia": 100, "fuerza": 5, "habilidades": [],
                     "herramienta": T.crear_herramienta("Espada Larga")})
comprobar(st["f"] >= len(PARADAS) * CADA, "el bucle llego al final (%d fotogramas)" % st["f"])
print("\nRESULTADO:", "TODO OK" if not fallos else "%d FALLOS" % len(fallos))
sys.exit(1 if fallos else 0)
