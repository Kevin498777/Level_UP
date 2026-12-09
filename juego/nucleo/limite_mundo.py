"""Limite del mundo: un rectangulo (Fase 2 del plan de NPC, decision del 26/11/2026).

El mapa principal es un cuadrado de LADO_MUNDO px (la misma superficie que el antiguo circulo de
radio 10 000) con la casa del spawn en el centro y una franja oscura de MARGEN_MUNDO px alrededor.
Todo lo que antes miraba el circulo (movimiento, empuje, proyectiles, cuchillas, generacion,
fauna, vendedores, sacar_a_hueco_libre, dibujo del borde) pregunta aqui: es el unico sitio que
define la forma del mundo.

Mapas nuevos (09/12/2026, Mapa Elfico): el limite puede ser un rectangulo (ancho x alto). Hay un
solo objeto LIMITE que comparte todo el juego; al cruzar una puerta a otro mapa se cambia su forma
con 'configurar' (todos los que lo guardan ven el cambio al momento).
"""
import random

import pygame

LADO_MUNDO = 17700          # px: 17 700^2 ~ pi * 10 000^2 (misma superficie que el circulo antiguo)
MARGEN_MUNDO = 150          # franja oscura fuera del mapa (se ve al llegar al borde)
BORDE_LIBRE = 300           # sin obstaculos a menos de esto del borde (Anexo E del plan de NPC)


class LimiteMundo:
    """Rectangulo de 'lado' x 'alto' px (cuadrado si no se da 'alto') centrado en 'centro'."""

    def __init__(self, lado=LADO_MUNDO, margen=MARGEN_MUNDO, centro=None, alto=None):
        self.configurar(lado, alto, margen, centro)

    def configurar(self, ancho, alto=None, margen=MARGEN_MUNDO, centro=None):
        """Cambia la forma del limite (mismo objeto). Sin 'centro' el mapa empieza en (0, 0) con su
        franja alrededor."""
        alto = ancho if alto is None else alto
        self.ancho, self.alto = ancho, alto
        self.margen = margen
        self.lado = ancho                                   # el ancho (los mapas cuadrados: el lado)
        self.mitad_x, self.mitad_y = ancho / 2.0, alto / 2.0
        self.mitad = min(self.mitad_x, self.mitad_y)
        self.tamano_x, self.tamano_y = ancho + margen * 2, alto + margen * 2
        self.tamano = self.tamano_x                         # lienzo completo (mapa + franja)
        if centro is None:
            centro = (self.tamano_x / 2.0, self.tamano_y / 2.0)
        self.centro = pygame.Vector2(centro)
        self.rect = pygame.Rect(round(self.centro.x - self.mitad_x), round(self.centro.y - self.mitad_y), ancho, alto)
        return self

    def forma(self):
        """(ancho, alto, margen, centro): para volver a esta forma con configurar(*forma)."""
        return self.ancho, self.alto, self.margen, pygame.Vector2(self.centro)

    @property
    def area(self):
        return self.ancho * self.alto

    def dentro(self, p, margen=0.0):
        """True si el punto esta dentro del rectangulo con 'margen' px de holgura hasta el borde
        (un margen negativo deja salir un poco: p. ej. el radio de un proyectil)."""
        return (abs(p[0] - self.centro.x) <= self.mitad_x - margen
                and abs(p[1] - self.centro.y) <= self.mitad_y - margen)

    def acotar(self, p, margen=0.0):
        """El punto mas cercano dentro del rectangulo con 'margen' de holgura (un Vector2 nuevo)."""
        lx, ly = max(0.0, self.mitad_x - margen), max(0.0, self.mitad_y - margen)
        return pygame.Vector2(min(max(p[0], self.centro.x - lx), self.centro.x + lx),
                              min(max(p[1], self.centro.y - ly), self.centro.y + ly))

    def distancia_al_borde(self, p):
        return min(self.mitad_x - abs(p[0] - self.centro.x), self.mitad_y - abs(p[1] - self.centro.y))

    def punto_al_azar(self, margen=0.0, rng=random):
        """Punto uniforme dentro del rectangulo, a 'margen' px o mas del borde."""
        lx, ly = max(0.0, self.mitad_x - margen), max(0.0, self.mitad_y - margen)
        return pygame.Vector2(self.centro.x + rng.uniform(-lx, lx), self.centro.y + rng.uniform(-ly, ly))

    def relativo(self, p):
        """Coordenadas normalizadas (-1..1): u hacia el este, v hacia el sur."""
        return (p[0] - self.centro.x) / self.mitad_x, (p[1] - self.centro.y) / self.mitad_y

    def absoluto(self, u, v):
        """Punto del mundo de unas coordenadas normalizadas (al reves que 'relativo')."""
        return pygame.Vector2(self.centro.x + u * self.mitad_x, self.centro.y + v * self.mitad_y)


LIMITE = LimiteMundo()
FORMA_PRINCIPAL = LIMITE.forma()    # la del mapa principal (para volver a ella)
