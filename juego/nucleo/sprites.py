"""Pixel art del juego (`assets/sprites/`): el suelo del campo, el arbol frondoso, el pino y el personaje del jugador
(8 poses; caminar al sur, este, noreste y norte; el oeste y el noroeste salen en espejo).

Si falta una imagen, el juego sigue con el dibujo por codigo de siempre. Para cambiar un dibujo basta
con reemplazar su PNG (mismo nombre y medidas, ver Documentacion/PixelArt/Medidas_PixelArt.md)."""
import os
import pygame

CARPETA = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "sprites")   # raiz del proyecto

# --- Suelo: mosaico de bloques. Cada casilla elige su bloque por su posicion (siempre el mismo)
LADO_BLOQUE = 64
BLOQUE_BASE = "campo_pasto"
PROB_BLOQUES = (("campo_tierra_pequena", 0.040), ("campo_tierra_grande", 0.025), ("campo_tierra_x", 0.010))

# --- Personaje: hojas de 40 x 40 px por dibujo
LADO_PERSONAJE = 40
DIRECCIONES = 8                              # orden de la hoja: S, SE, E, NE, N, NO, O, SO
ZONA_INDICADOR = pygame.Rect(33, 21, 7, 7)   # marca de direccion de la hoja de dibujo: no se ve en el juego
SEGUNDOS_POR_CUADRO = 0.06                   # animacion de caminar
ZONA_OJOS = pygame.Rect(13, 12, 14, 6)       # ojos en los dibujos que miran al sur
CUADROS_PARPADEO = slice(1, 8)               # cuadros de caminar al sur que traen el parpadeo
SEGUNDOS_PARPADEO = 6.0                      # cada cuanto parpadea
ALFA_SPRITE_INVISIBLE = 70
COLOR_SOMBRA = (20, 40, 20, 80)
SOMBRA = pygame.Rect(-15, 13, 30, 10)        # elipse a los pies, respecto al centro del personaje

_suelo = None                                # {nombre: superficie}; vacio si faltan imagenes


def _leer(*partes):
    """Imagen de assets/sprites, o None si falta o no se puede leer."""
    try:
        return pygame.image.load(os.path.join(CARPETA, *partes))
    except (OSError, pygame.error):
        return None


def _bloques_suelo():
    global _suelo
    if _suelo is None:
        nombres = [BLOQUE_BASE] + [n for n, _ in PROB_BLOQUES]
        bloques = {n: _leer("suelo", n + ".png") for n in nombres}
        _suelo = {} if None in bloques.values() else {n: _opaca(b) for n, b in bloques.items()}
    return _suelo


def _opaca(imagen):
    """Copia sin transparencia: se pega mas rapido y no necesita una ventana abierta."""
    copia = pygame.Surface(imagen.get_size(), 0, 24)
    copia.blit(imagen, (0, 0))
    return copia


def bloque_de(i, j):
    """Nombre del bloque de suelo de la casilla (i, j)."""
    h = (i * 73856093 ^ j * 19349663) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 0x5BD1E995) & 0xFFFFFFFF
    azar = (h ^ (h >> 15)) / 0x100000000
    for nombre, prob in PROB_BLOQUES:
        if azar < prob:
            return nombre
        azar -= prob
    return BLOQUE_BASE


def dibujar_campo(pantalla, visible, desplazamiento):
    """Cubre 'visible' (rect del mundo) con el mosaico. False si faltan las imagenes."""
    bloques = _bloques_suelo()
    if not bloques:
        return False
    ox, oy = desplazamiento
    recorte = pantalla.get_clip()
    pantalla.set_clip(visible.move(-ox, -oy).clip(recorte))
    for i in range(visible.left // LADO_BLOQUE, (visible.right - 1) // LADO_BLOQUE + 1):
        for j in range(visible.top // LADO_BLOQUE, (visible.bottom - 1) // LADO_BLOQUE + 1):
            pantalla.blit(bloques[bloque_de(i, j)], (i * LADO_BLOQUE - ox, j * LADO_BLOQUE - oy))
    pantalla.set_clip(recorte)
    return True


class SpritePersonaje:
    """Dibujos de un personaje: una pose por direccion y, si la hay, la animacion de caminar."""

    def __init__(self, direcciones, caminar):
        self.poses = _cortar(direcciones)[:DIRECCIONES]
        self.caminar = caminar               # {indice de direccion: [cuadros]}
        self.parpadeos = {}                  # indice de direccion -> (zona de ojos, cuadros del parpadeo)
        for k, cuadros in caminar.items():
            zona, ojos = _separar_parpadeo(cuadros)
            if zona is not None:
                self.parpadeos[k] = (zona, ojos)
        self.sombra = pygame.Surface(SOMBRA.size, pygame.SRCALPHA)
        pygame.draw.ellipse(self.sombra, COLOR_SOMBRA, self.sombra.get_rect())

    def cuadro(self, personaje):
        """Dibujo que toca segun hacia donde mira y si camina."""
        k = round((180.0 - personaje.angulo) / 45.0) % DIRECCIONES
        cuadros = self.caminar.get(k)
        if cuadros and personaje.esta_en_movimiento():
            cuadro = cuadros[int(personaje.reloj / SEGUNDOS_POR_CUADRO) % len(cuadros)]
            info = self.parpadeos.get(k)
            if info:
                zona, ojos = info
                falta = SEGUNDOS_PARPADEO - personaje.reloj % SEGUNDOS_PARPADEO
                paso = len(ojos) - 1 - int(falta / SEGUNDOS_POR_CUADRO)
                if paso >= 0:
                    cuadro = cuadro.copy()
                    cuadro.blit(ojos[paso], zona)
            return cuadro
        return self.poses[k]

    def dibujar_sombra(self, pantalla, x, y):
        pantalla.blit(self.sombra, (x + SOMBRA.x, y + SOMBRA.y))

    def dibujar(self, pantalla, personaje, x, y, alfa=255):
        cuadro = self.cuadro(personaje)
        if alfa < 255:
            cuadro = cuadro.copy()
            cuadro.set_alpha(alfa)
        pantalla.blit(cuadro, (x - LADO_PERSONAJE // 2, y - LADO_PERSONAJE // 2))

    def dibujar_tinte(self, pantalla, personaje, x, y, color):
        """Silueta de un color con transparencia (parpadeo al perder vida)."""
        silueta = pygame.mask.from_surface(self.cuadro(personaje)).to_surface(setcolor=color, unsetcolor=(0, 0, 0, 0))
        pantalla.blit(silueta, (x - LADO_PERSONAJE // 2, y - LADO_PERSONAJE // 2))


ALTO_CABEZA = 24                             # los ojos van en la parte de arriba del dibujo


def _es_ojo(c):
    """Pixel del ojo: blanco brillante y opaco (el pelo y el cuerpo son oscuros)."""
    return c[3] > 128 and c[0] > 200 and c[1] > 200 and c[2] > 180


def _zona_ojos(cuadros):
    """Caja de los pixeles blancos (los ojos) en la parte de arriba, uniendo todos los cuadros.
    None si no hay blanco (p. ej. el Norte, de espaldas: no se ven los ojos)."""
    minx = miny = 999
    maxx = maxy = -1
    for y in range(min(ALTO_CABEZA, cuadros[0].get_height())):
        for x in range(cuadros[0].get_width()):
            if any(_es_ojo(c.get_at((x, y))) for c in cuadros):
                minx = min(minx, x); maxx = max(maxx, x)
                miny = min(miny, y); maxy = max(maxy, y)
    if maxx < 0:
        return None
    return pygame.Rect(minx, miny, maxx - minx + 1, maxy - miny + 1)


def _dif_ojos(a, b):
    """Pixeles distintos entre dos recortes de ojos (detecta el cambio de forma del parpadeo)."""
    w, h = a.get_size()
    return sum(1 for y in range(h) for x in range(w) if a.get_at((x, y)) != b.get_at((x, y)))


def _separar_parpadeo(cuadros):
    """Detecta la zona de ojos y los cuadros del parpadeo (donde el ojo cambia de forma frente al
    primero), deja todos los cuadros con los ojos abiertos (los del primero) y devuelve
    (zona, ojos del parpadeo en orden). (None, []) si no hay parpadeo ni ojos (Norte)."""
    if len(cuadros) < 2:
        return None, []
    zona = _zona_ojos(cuadros)
    if zona is None:
        return None, []
    ojos = [c.subsurface(zona).copy() for c in cuadros]
    base = ojos[0]                           # cuadro 0 = ojos abiertos (referencia)
    difs = [_dif_ojos(o, base) for o in ojos]
    maxd = max(difs)
    if maxd < 8:                             # los ojos casi no cambian: no hay parpadeo
        return None, []
    parpadeo = [o for o, d in zip(ojos, difs) if d > maxd * 0.35]   # cuadros con el ojo cerrandose
    for c in cuadros:                        # todos con los ojos abiertos
        c.blit(base, zona)
    return (zona, parpadeo) if parpadeo else (None, [])


def _cortar(hoja):
    """Dibujos de una hoja, por filas, sin la marca de direccion."""
    cuadros = []
    for y in range(0, hoja.get_height(), LADO_PERSONAJE):
        for x in range(0, hoja.get_width(), LADO_PERSONAJE):
            cuadro = pygame.Surface((LADO_PERSONAJE, LADO_PERSONAJE), pygame.SRCALPHA)
            cuadro.blit(hoja, (0, 0), (x, y, LADO_PERSONAJE, LADO_PERSONAJE))
            cuadro.fill((0, 0, 0, 0), ZONA_INDICADOR)
            cuadros.append(cuadro)
    return cuadros


# Hojas de caminar: indice de direccion -> archivo. Las de ESPEJOS salen volteando otra en horizontal.
HOJAS_CAMINAR = {0: "guerrero_caminar_sur.png", 1: "guerrero_caminar_sureste.png",
                 2: "guerrero_caminar_este.png", 3: "guerrero_caminar_noreste.png",
                 4: "guerrero_caminar_norte.png"}
ESPEJOS = {5: 3, 6: 2, 7: 1}                 # noroeste=noreste, oeste=este, suroeste=sureste (volteados)


def cargar_guerrero():
    """Sprite del jugador, o None si falta la hoja de direcciones (se dibuja el circulo de siempre)."""
    direcciones = _leer("personaje", "guerrero_direcciones.png")
    if direcciones is None:
        return None
    caminar = {}
    for k, archivo in HOJAS_CAMINAR.items():
        hoja = _leer("personaje", archivo)
        if hoja is not None:
            caminar[k] = [c for c in _cortar(hoja) if c.get_bounding_rect().width]   # sin casillas vacias
    for k, origen in ESPEJOS.items():
        if origen in caminar and k not in caminar:
            caminar[k] = [pygame.transform.flip(c, True, False) for c in caminar[origen]]
    return SpritePersonaje(direcciones, caminar)


# --- Arboles con pixel art (frondoso, pino y seco, vista de frente). Cada hoja trae 2 casillas pegadas:
# [arbol completo | tronco solo]. La copa sale restando el tronco al arbol completo. Si falta la hoja
# grande, se hace ampliando la pequena. Todos usan los mismos lienzos y anclas.
# El arbol seco no tiene copa: su hoja trae las 2 casillas IGUALES (arbol entero), asi la copa sale
# vacia y solo se dibuja el "tronco" (el arbol muerto completo).
HOJAS_ARBOL = {
    "frondoso": {"pequeno": "arbol_frondoso_pequeno.png", "grande": "arbol_frondoso_grande.png"},
    "pino": {"pequeno": "pino_pequeno.png", "grande": "pino_grande.png"},
    "seco": {"pequeno": "arbol_seco_pequeno.png", "grande": "arbol_seco_grande.png"},
}
ARBOL_HOJAS = HOJAS_ARBOL["frondoso"]
ARBOL_LIENZO = {"pequeno": (80, 112), "grande": (112, 144)}
ARBOL_ANCLA = {"pequeno": (40, 100), "grande": (56, 129)}   # pixel del lienzo que va en el centro del tronco
ARBOL_ESCALA_GRANDE = 1.45                   # desde esta escala del arbol se usa el dibujo grande
ARBOL_ALFA_DESVANECIDA = 95                  # copa con una entidad debajo
ARBOL_SOMBRA = {"pequeno": (56, 14), "grande": (76, 18)}   # elipse a los pies (ancho, alto)
_arboles = {}                                # {tipo: {tamano: ArbolSprite}}; vacio si falta la hoja pequena


class ArbolSprite:
    """Capas de un arbol (frondoso o pino) de un tamano: tronco (va en el fondo), copa y copa desvanecida."""

    def __init__(self, completo, tronco, ancla, sombra):
        self.tronco = tronco
        self.copa = _restar(completo, tronco)
        self.copa_desvanecida = self.copa.copy()
        self.copa_desvanecida.fill((255, 255, 255, ARBOL_ALFA_DESVANECIDA), special_flags=pygame.BLEND_RGBA_MULT)
        self.ancla = pygame.Vector2(ancla)
        self.caja_copa = self.copa.get_bounding_rect()   # en coordenadas del lienzo
        self.caja_tronco = self.tronco.get_bounding_rect()
        self.sombra = pygame.Surface(sombra, pygame.SRCALPHA)
        pygame.draw.ellipse(self.sombra, COLOR_SOMBRA, self.sombra.get_rect())


def _restar(completo, tronco):
    """Copia de 'completo' sin los pixeles que coinciden con 'tronco'."""
    copa = completo.copy()
    for y in range(copa.get_height()):
        for x in range(copa.get_width()):
            t = tronco.get_at((x, y))
            if t.a and t == copa.get_at((x, y)):
                copa.set_at((x, y), (0, 0, 0, 0))
    return copa


def _casillas_arbol(hoja, lienzo):
    ancho, alto = lienzo
    if hoja.get_size() != (ancho * 2, alto):
        return None
    completo = pygame.Surface(lienzo, pygame.SRCALPHA); completo.blit(hoja, (0, 0))
    tronco = pygame.Surface(lienzo, pygame.SRCALPHA); tronco.blit(hoja, (-ancho, 0))
    return completo, tronco


def arboles(tipo):
    """{'pequeno': ArbolSprite, 'grande': ArbolSprite} de un tipo de HOJAS_ARBOL, o {} si falta su
    dibujo pequeno (o el tipo no tiene pixel art)."""
    if tipo not in _arboles:
        _arboles[tipo] = sprites_tipo = {}
        hojas = HOJAS_ARBOL.get(tipo)
        hoja = _leer("flora", hojas["pequeno"]) if hojas else None
        pequeno = _casillas_arbol(hoja, ARBOL_LIENZO["pequeno"]) if hoja is not None else None
        if pequeno is not None:
            hoja = _leer("flora", hojas["grande"])
            grande = _casillas_arbol(hoja, ARBOL_LIENZO["grande"]) if hoja is not None else None
            if grande is None:                   # provisional: la pequena ampliada sin suavizar
                grande = tuple(pygame.transform.scale(c, ARBOL_LIENZO["grande"]) for c in pequeno)
            for tam, capas in (("pequeno", pequeno), ("grande", grande)):
                sprites_tipo[tam] = ArbolSprite(*capas, ARBOL_ANCLA[tam], ARBOL_SOMBRA[tam])
    return _arboles[tipo]


def arboles_frondosos():
    return arboles("frondoso")


def tamano_arbol(escala):
    return "grande" if escala >= ARBOL_ESCALA_GRANDE else "pequeno"


def caja_arbol(centro, escala):
    """Rect del mundo que ocupa el dibujo de un arbol con pixel art (exista o no la imagen)."""
    tam = tamano_arbol(escala)
    ax, ay = ARBOL_ANCLA[tam]
    return pygame.Rect(round(centro.x) - ax, round(centro.y) - ay, *ARBOL_LIENZO[tam])


# --- Props de madera muerta (tocones y lenos): un solo PNG cada uno, sin capas ni copa. Se apoyan
# en el suelo: el ancla del dibujo es su borde inferior-centro. Si falta el PNG, se dibuja por codigo.
PROPS_MADERA = ("tocon", "tocon_musgo", "leno", "leno_musgo")
_props_madera = {}                               # {nombre: Surface o None si falta}


def prop_madera(nombre):
    """Superficie del prop de madera muerta (tocon/leno...), o None si falta su PNG."""
    if nombre not in _props_madera:
        _props_madera[nombre] = _leer("flora", nombre + ".png")
    return _props_madera[nombre]
