"""Ciclo de día y noche y Campamento rápido (01/12/2026).

- El día dura DURACION_DIA s (10 min) y la noche DURACION_NOCHE s (10 min). La partida empieza
  al comienzo del día.
- De noche el mapa se oscurece según la hora (CURVA_NOCHE, 07/12/2026): 10 -> 20 % los dos primeros
  minutos, 20 -> 60 % los dos siguientes, 90 % del minuto 5 al 8, 40 % el 9 y 20 % el 10, con
  fundidos de FUNDIDO_NOCHE s entre tramos. Lo dibuja (con las luces) iluminacion.py. El anillo
  caballero de la noche quita parte de esa oscuridad.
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
FUNDIDO_NOCHE = 10.0          # s de fundido entre los tramos de la noche
OSCURIDAD_MAXIMA = 0.90       # medianoche: 90 % oscuro
# (segundos desde que anochece, oscuridad 0-1); entre dos puntos la oscuridad va en línea recta
CURVA_NOCHE = (
    (0.0, 0.0), (FUNDIDO_NOCHE, 0.10),                   # minuto 1-2: 10 -> 20 %
    (120.0, 0.20), (240.0, 0.60),                        # minuto 3-4: 20 -> 60 %
    (240.0 + FUNDIDO_NOCHE, OSCURIDAD_MAXIMA),           # minuto 5-8: 90 %
    (480.0, OSCURIDAD_MAXIMA), (480.0 + FUNDIDO_NOCHE, 0.40),   # minuto 9: 40 %
    (540.0, 0.40), (540.0 + FUNDIDO_NOCHE, 0.20),        # minuto 10: 20 %
    (DURACION_NOCHE - FUNDIDO_NOCHE, 0.20), (DURACION_NOCHE, 0.0),   # amanece
)
COLOR_NOCHE = (6, 9, 30)      # azul muy oscuro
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
        """Parte de la pantalla que oscurece la noche: 0 de día, hasta OSCURIDAD_MAXIMA a medianoche."""
        if not self.es_noche:
            return 0.0
        return oscuridad_a(self.tiempo - DURACION_DIA)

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


def oscuridad_a(segundos):
    """Oscuridad de CURVA_NOCHE a los 'segundos' de haber anochecido."""
    for (t0, o0), (t1, o1) in zip(CURVA_NOCHE, CURVA_NOCHE[1:]):
        if segundos <= t1:
            if t1 <= t0:
                return o1
            return round(o0 + (o1 - o0) * max(0.0, segundos - t0) / (t1 - t0), 4)
    return 0.0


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
