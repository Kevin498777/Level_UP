"""Titulos del jugador (Fase 6.4 del plan de NPC, indicaciones del usuario del 02/12/2026).

- Hereje: lo da matar a un guardian. Mientras lo tengas los vendedores te cobran RECARGO_HEREJE
  mas (+30 %) y los guardianes no te cierran el paso aunque seas asesino. Se quita pasada
  HEREJE_DURACION de juego desde el ultimo guardian que mataste (1 hora) o si mueres y pierdes la
  tumba (caduca sin recuperarla). Morir no lo quita por si solo: se conserva al reaparecer.
"""
import math

HEREJE_DURACION = 3600.0        # s de juego
RECARGO_HEREJE = 0.30           # +30 % en los precios de los vendedores


def dar_hereje(jugador):
    """Matar a un guardian: Hereje (o vuelve a contar la hora entera)."""
    jugador.hereje = HEREJE_DURACION


def es_hereje(jugador):
    return getattr(jugador, "hereje", 0.0) > 0


def quitar_hereje(jugador):
    jugador.hereje = 0.0


def actualizar_hereje(jugador, dt):
    """Descuenta el tiempo de juego. Devuelve True si se acaba de quitar."""
    if not es_hereje(jugador):
        return False
    jugador.hereje = max(0.0, jugador.hereje - dt)
    return jugador.hereje <= 0


def precio(base, jugador):
    """Precio de un vendedor para este jugador (redondeado hacia arriba con el recargo)."""
    if es_hereje(jugador):
        return int(math.ceil(base * (1 + RECARGO_HEREJE) - 1e-9))
    return base


def texto_hereje(jugador):
    """'HEREJE 59:12' (minutos:segundos que le quedan) o '' si no lo es."""
    if not es_hereje(jugador):
        return ""
    s = int(math.ceil(jugador.hereje))
    return "HEREJE %d:%02d" % (s // 60, s % 60)
