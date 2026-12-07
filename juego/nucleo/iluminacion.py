"""Oscuridad y luces del mundo (07/12/2026).

- Una sola capa oscura sobre el área del mundo: la mayor entre la noche (ciclo_dia.CURVA_NOCHE,
  menos lo que quite el anillo caballero de la noche) y la de estar oculto (arbusto, Paso 0 o
  cueva: vegetacion.OSCURECIMIENTO). No se suman.
- Las luces aclaran esa capa: cada una multiplica la oscuridad por (1 - fuerza x brillo), con el
  brillo 1 en el centro y 0 en el borde de su radio. Iluminan el anillo luminoso, la hoguera del
  campamento, el fuego (Carga de Fuego, Estrella Ígnea, suelo en llamas y explosiones del
  combustible) y, muy poco, las habilidades eléctricas (Aura Eléctrica, Vestigios Míticos y
  Relámpago).
- Es solo visual: la oscuridad no cambia lo que ven la fauna ni los NPC.
- Penumbra (slime umbrío, 07/12/2026): mientras dura, la noche oscurece PENUMBRA_OSCURIDAD veces
  más (con un 50 % de noche la pantalla queda negra) y el anillo luminoso alumbra PENUMBRA_LUZ.
- Rendimiento: la máscara de cada luz (radio y fuerza) se dibuja una vez y se guarda.
"""
from collections import OrderedDict

import pygame

from juego.equipo import habilidades as H
from juego.nucleo import ciclo_dia as CD

PASOS_MASCARA = 40              # anillos con los que se dibuja el degradado de una luz
MASCARAS_EN_MEMORIA = 24        # máscaras guardadas a la vez (las más viejas se tiran)
# (radio px, fuerza 0-1) de cada luz
LUZ_HOGUERA = (200, 0.75)
LUZ_PROYECTIL_FUEGO = (110, 0.60)
LUZ_SUELO_EN_LLAMAS = (H.ESTRELLA_RADIO_EXPLOSION + 40, 0.60)
LUZ_EXPLOSION = (H.ESTRELLA_RADIO_EXPLOSION + 80, 0.85)
LUZ_ELECTRICA_FUERZA = 0.20     # las eléctricas iluminan muy poco
LUZ_ELECTRICA_MARGEN = 30       # px de luz más allá del radio del aura
COLOR_OCULTO = (0, 0, 0)        # arbusto, Paso 0 y cueva: negro, como antes
PENUMBRA_OSCURIDAD = 2.0        # la noche oscurece el doble
PENUMBRA_LUZ = 0.5              # el anillo luminoso alumbra la mitad


def _brillo(t):
    """Brillo a la distancia t (0 centro, 1 borde): 1 -> 0 con una curva suave."""
    return 1.0 - t * t * (3.0 - 2.0 * t)


class CapaOscuridad:
    """Capa oscura del área del mundo, que se reutiliza entre fotogramas, con sus luces."""

    def __init__(self, tamano):
        self.capa = pygame.Surface(tamano, pygame.SRCALPHA)
        self._mascaras = OrderedDict()

    def mascara(self, radio, fuerza):
        """Superficie blanca de lado 2 x radio: alfa 255 fuera del círculo y 255 x (1 - fuerza x
        brillo) dentro. Se multiplica sobre la capa (BLEND_RGBA_MULT)."""
        clave = (int(radio), round(fuerza, 2))
        m = self._mascaras.get(clave)
        if m is not None:
            self._mascaras.move_to_end(clave)
            return m
        r = clave[0]
        m = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        m.fill((255, 255, 255, 255))
        for i in range(PASOS_MASCARA, 0, -1):        # de fuera hacia dentro
            t = i / PASOS_MASCARA
            alfa = round(255 * (1.0 - clave[1] * _brillo(t)))
            pygame.draw.circle(m, (255, 255, 255, alfa), (r, r), max(1, round(r * t)))
        self._mascaras[clave] = m
        if len(self._mascaras) > MASCARAS_EN_MEMORIA:
            self._mascaras.popitem(last=False)
        return m

    def dibujar(self, pantalla, area, alfa, color, luces, desplazamiento):
        """Oscurece 'area' con (color, alfa) y aclara alrededor de cada luz (posición del mundo,
        radio, fuerza)."""
        if alfa <= 0:
            return
        self.capa.fill((*color, alfa))
        ox, oy = desplazamiento[0] + area.x, desplazamiento[1] + area.y
        ancho, alto = self.capa.get_size()
        for pos, radio, fuerza in luces:
            x, y = round(pos[0] - ox - radio), round(pos[1] - oy - radio)
            if fuerza <= 0 or x > ancho or y > alto or x + 2 * radio < 0 or y + 2 * radio < 0:
                continue
            self.capa.blit(self.mascara(radio, fuerza), (x, y), special_flags=pygame.BLEND_RGBA_MULT)
        pantalla.blit(self.capa, area.topleft)


def oscuridad_con_penumbra(oscuridad_noche, jugador):
    """Oscuridad de la noche que ve el jugador: con Penumbra, PENUMBRA_OSCURIDAD veces (máximo 1)."""
    if getattr(jugador, "penumbra", 0.0) > 0:
        return min(1.0, oscuridad_noche * PENUMBRA_OSCURIDAD)
    return oscuridad_noche


def alfa_oscuridad(oscuridad_noche, luz_noche, oculto, alfa_oculto):
    """(alfa 0-255, color) de la capa: la mayor entre la noche (menos el anillo caballero de la
    noche, que quita la parte 'luz_noche') y la de estar oculto."""
    noche = round(255 * oscuridad_noche * (1.0 - luz_noche))
    escondido = alfa_oculto if oculto else 0
    if noche >= escondido:
        return noche, CD.COLOR_NOCHE
    return escondido, COLOR_OCULTO


def luces_de_combatiente(c):
    """Luces del fuego y de las habilidades eléctricas de un personaje (jugador o NPC)."""
    luces = []
    for p in c.proyectiles:
        if isinstance(p, H.ProyectilFuego) and p.activo:
            luces.append((p.posicion, *LUZ_PROYECTIL_FUEGO))
    for h in c.habilidades_en_efecto():
        for centro, _ in getattr(h, "zonas_fuego", ()):
            luces.append((centro, *LUZ_SUELO_EN_LLAMAS))
        if isinstance(h, H.CargaDeFuego):
            for centro, _ in h.destellos:
                luces.append((centro, *LUZ_EXPLOSION))
        if h.estado == "ACTIVA" and isinstance(h, H.AuraElectrica):
            luces.append((c.posicion, h.radio_aura + LUZ_ELECTRICA_MARGEN, LUZ_ELECTRICA_FUERZA))
        elif isinstance(h, H.Destello) and h._relampago_activo():
            luces.append((c.posicion, H.RELAMPAGO_RADIO + LUZ_ELECTRICA_MARGEN, LUZ_ELECTRICA_FUERZA))
    comb = c.combustible
    luces += [(centro, *LUZ_SUELO_EN_LLAMAS) for centro, _ in comb.zonas]
    luces += [(centro, *LUZ_EXPLOSION) for centro, _ in comb.destellos]
    return luces


def luces_visibles(jugador, otros, campamento):
    """Todas las luces que pueden verse: anillo luminoso del jugador, hoguera del campamento y el
    fuego y la electricidad del jugador y de los NPC cercanos."""
    luces = []
    if jugador.luz_anillo:
        radio, fuerza = jugador.luz_anillo
        if getattr(jugador, "penumbra", 0.0) > 0:
            fuerza *= PENUMBRA_LUZ
        luces.append((jugador.posicion, radio, fuerza))
    if campamento is not None:
        luces.append((campamento.posicion, *LUZ_HOGUERA))
    for c in [jugador] + list(otros):
        luces += luces_de_combatiente(c)
    return luces
