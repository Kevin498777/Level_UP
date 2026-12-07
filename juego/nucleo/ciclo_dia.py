"""Ciclo de día y noche y Campamento rápido (01/12/2026).

- El día dura DURACION_DIA s (10 min) y la noche DURACION_NOCHE s (10 min). La partida empieza
  al comienzo del día.
- De noche el mapa se oscurece un poco (ALFA_NOCHE, menos que dentro de un arbusto); el paso se
  hace con un fundido de TRANSICION s. El anillo caballero de la noche quita ese oscurecimiento.
- Lo que cambia de noche en la fauna (luciérnagas en vez de mariposas, conejos en la madriguera,
  venados tumbados y lobos más rápidos) está en fauna.py y lo activa SistemaFauna.noche.
- Campamento rápido: [G] lo monta donde estás (gasta uno de los que tienes). [G] a su lado de
  noche: duermes, pasa la noche (amanece) y te levantas con todo lleno; el campamento se gasta.
  De día no se puede dormir y el campamento se queda montado.
"""
import math
import pygame
from juego.equipo import talismanes as TL

DURACION_DIA = 600.0          # s (10 min)
DURACION_NOCHE = 600.0        # s (10 min)
TRANSICION = 20.0             # s de fundido al anochecer y al amanecer
ALFA_NOCHE = 60               # 0-255 (dentro de un arbusto es vegetacion.OSCURECIMIENTO = 95)
COLOR_NOCHE = (8, 12, 40)     # tinte azulado de la noche
RANGO_CAMPAMENTO = 60         # px para dormir en el campamento con [G]


class CicloDiaNoche:
    def __init__(self, tiempo=0.0):
        self.tiempo = tiempo % (DURACION_DIA + DURACION_NOCHE)   # 0 = empieza el día
        self.prestado = 0.0             # s que le quedan al cambio de hora (Anillo Sol y Luna)
        self.tiempo_real = 0.0          # hora a la que se vuelve después

    @property
    def duracion_ciclo(self):
        return DURACION_DIA + DURACION_NOCHE

    @property
    def es_noche(self):
        return self.tiempo >= DURACION_DIA

    def actualizar(self, dt):
        self.tiempo = (self.tiempo + dt) % self.duracion_ciclo
        if self.prestado > 0:
            self.tiempo_real = (self.tiempo_real + dt) % self.duracion_ciclo
            self.prestado -= dt
            if self.prestado <= 0:
                self.tiempo = self.tiempo_real

    def prestar(self, segundos):
        """Anillo Sol y Luna: de día pasa a ser de noche (o al revés) durante unos segundos."""
        self.saltar_fase()
        self.prestado = segundos

    def restante(self):
        """Segundos que faltan para que acabe el día o la noche actual."""
        if self.prestado > 0:
            return self.prestado
        return (DURACION_DIA if not self.es_noche else self.duracion_ciclo) - self.tiempo

    def oscuridad(self):
        """0 (día) -> 1 (noche cerrada), con un fundido de TRANSICION s al principio de la noche
        y al final de ella (amanece antes de que empiece el día)."""
        if not self.es_noche:
            return 0.0
        dentro = self.tiempo - DURACION_DIA
        return max(0.0, min(1.0, dentro / TRANSICION, (DURACION_NOCHE - dentro) / TRANSICION))

    def amanecer(self):
        """Dormir: pasa al principio del día."""
        self.tiempo = self.prestado = 0.0

    def saltar_fase(self):
        """Pasa al principio de la otra fase (de día a noche o de noche a día)."""
        self.tiempo_real, self.prestado = self.tiempo, 0.0
        self.tiempo = 0.0 if self.es_noche else DURACION_DIA

    def texto(self):
        resto = max(0, int(math.ceil(self.restante())))
        return f"{'Noche' if self.es_noche else 'Día'} · {resto // 60}:{resto % 60:02d}"


def dibujar_noche(pantalla, area, oscuridad, capa):
    """Oscurece el area del mundo segun 'oscuridad' (0-1). 'capa' es una Surface del tamaño del area
    que se reutiliza entre fotogramas."""
    alfa = round(ALFA_NOCHE * oscuridad)
    if alfa <= 0:
        return
    capa.fill((*COLOR_NOCHE, alfa))
    pantalla.blit(capa, area.topleft)


class Campamento:
    """Campamento montado en el mundo (uno a la vez)."""

    def __init__(self, posicion):
        self.posicion = pygame.Vector2(posicion)

    def cerca(self, personaje):
        return (self.posicion - personaje.posicion).length() <= RANGO_CAMPAMENTO + personaje.radio

    def dibujar(self, pantalla, desplazamiento, fuente, jugador, es_noche):
        px = round(self.posicion.x - desplazamiento[0])
        py = round(self.posicion.y - desplazamiento[1])
        TL.dibujar_campamento(pantalla, (px, py), 22)
        if self.cerca(jugador):
            texto = "[G] Dormir" if es_noche else "Solo se duerme de noche"
            sup = fuente.render(texto, True, (240, 230, 200))
            pantalla.blit(sup, (px - sup.get_width() // 2, py + 22))


def dormir(jugador, ciclo):
    """Duerme hasta el amanecer: vida, energía y escudos llenos."""
    ciclo.amanecer()
    jugador.vida = jugador.vida_max
    jugador.energia = jugador.energia_max
    jugador.escudo = jugador.escudo_max
    if jugador.anulacion_escudo_magico <= 0:
        jugador.escudo_magico = jugador.escudo_magico_max
