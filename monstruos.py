# -*- coding: utf-8 -*-
"""Monstruos que aparecen segun el nivel del mundo (Fase C de Documentacion/Futuro/02_Fauna.md).

Slimes (se dividen al morir), ranas venenosas, armadillo magico y goblins con sus cabañas. El nivel
del mundo es el mas alto que ha alcanzado el jugador en la partida: al morir no baja. Los lleva
SistemaFauna (fauna.monstruos), que reparte su XP y sus monedas como las del resto de animales.
La "defensa" fisica y magica de las fichas es su escudo, con las mismas reglas que el del jugador.
"""
import math
import random

import pygame

import herramientas as T
from fauna import AnimalCombatible, MARGEN_CULL, PEZ_MIN_RADIO_LAGO, RugidoOnda, golpear_objetivo
from habilidades import (CargaDeFuego, ProyectilFuego, actualizar_anulacion_escudo_magico, aplicar_quemadura,
                         aplicar_veneno, factor_dano_infligido)
from personaje import REGEN_ESCUDO_POR_SEGUNDO, REGEN_ESCUDO_RETRASO, repartir_dano
from talismanes import marcar_agresor

REAPARICION = 60.0              # s entre dos apariciones de una especie suelta
VEL_PASEO = 0.6                 # fraccion de su velocidad cuando pasea
COLOR_VIDA = (120, 200, 90)


class Monstruo(AnimalCombatible):
    """Base: pasea, persigue a quien detecta (o a quien le ataca, si no es HOSTIL) y golpea al tocarlo."""
    NIVEL = 1                   # nivel del mundo desde el que aparece
    VIDA = 10
    DANO = 1
    TIPO_DANO = "fisico"
    VEL = 50.0                  # px/s
    EMPUJE = 10
    RADIO = 10
    MASA = 10.0
    ESCUDO = 0
    ESCUDO_MAGICO = 0
    HOSTIL = True
    DETECCION = 200.0           # px
    PIERDE = 600.0              # px a los que deja de perseguir
    TERRITORIO = None           # px que se aleja de su casa persiguiendo (None: sin limite)
    GOLPE_CD = 1.5              # s entre golpes
    ALCANCE = 4                 # px entre los dos cuerpos para golpear
    PASEO = 90.0                # px que se aleja de su casa paseando
    MAXIMO = 0                  # cuantos hay como mucho (especies sueltas)
    REAPARECEN = 1              # cuantos vuelven cada REAPARICION s

    def __init__(self, x, y):
        self.posicion = pygame.Vector2(x, y)
        self.casa = pygame.Vector2(x, y)
        self.radio = self.RADIO
        self.masa = self.MASA
        self.vida = self.vida_max = self.VIDA
        self.vivo = True
        self.estado = "deambula"          # deambula / ataca (lo miran los NPC)
        self.alertado = False
        self.destino = pygame.Vector2(x, y)
        self.dir_mira = pygame.Vector2(1, 0)
        self._espera = random.uniform(1.0, 4.0)
        self._cd_golpe = 0.0
        self._init_combate()
        self.escudo = float(self.ESCUDO)
        self.escudo_magico = self.escudo_magico_max = float(self.ESCUDO_MAGICO)
        self.escudo_magico_guardado = 0.0
        self._t_sin_dano = 0.0

    # ---- Vida y escudos
    def recibir_dano(self, cantidad, tipo_dano="fisico", direccion_empuje=None):
        if not self.vivo or cantidad <= 0:
            return 0
        magico = tipo_dano == "magico"
        absorbido, dano_vida = repartir_dano(float(cantidad), tipo_dano, self.escudo_magico if magico else self.escudo)
        if magico:
            self.escudo_magico = max(0.0, round(self.escudo_magico - absorbido, 2))
        else:
            self.escudo = max(0.0, round(self.escudo - absorbido, 2))
        self._t_sin_dano = 0.0
        self.vida = max(0.0, round(self.vida - dano_vida, 2))
        self.vivo = self.vida > 0
        self.alertar()
        return round(absorbido + dano_vida, 2)

    def alertar(self):
        self.alertado = True

    def _regenerar_escudos(self, dt):
        anulado = actualizar_anulacion_escudo_magico(self, dt)
        self._t_sin_dano += dt
        if self._t_sin_dano < REGEN_ESCUDO_RETRASO:
            return
        paso = REGEN_ESCUDO_POR_SEGUNDO * dt
        if self.escudo < self.ESCUDO:
            self.escudo = min(self.ESCUDO, self.escudo + paso)
        if self.escudo_magico < self.ESCUDO_MAGICO and not anulado:
            self.escudo_magico = min(self.ESCUDO_MAGICO, self.escudo_magico + paso)

    # ---- Comportamiento
    def actualizar(self, dt, jugador, amenazas, sistema):
        self._tick_efectos(dt)
        if not self.vivo:
            return
        self._regenerar_escudos(dt)
        self._cd_golpe -= dt
        if self.controlado:
            return
        objetivo = self._buscar_objetivo(amenazas)
        self.estado = "ataca" if objetivo is not None else "deambula"
        if objetivo is not None:
            self._pelear(dt, objetivo, jugador, sistema)
        else:
            self._deambular(dt)

    def _buscar_objetivo(self, amenazas):
        if not amenazas:
            self.alertado = False
            return None
        cerca = min(amenazas, key=lambda o: (o.posicion - self.posicion).length_squared())
        d = (cerca.posicion - self.posicion).length()
        if d > self.PIERDE or (self.TERRITORIO is not None and (cerca.posicion - self.casa).length() > self.TERRITORIO):
            self.alertado = False
        elif self.HOSTIL and d < self.DETECCION:
            self.alertado = True
        return cerca if self.alertado else None

    def _mirar(self, punto):
        """Se gira hacia el punto. Devuelve a que distancia esta."""
        d = punto - self.posicion
        if d.length_squared() > 0:
            self.dir_mira = d.normalize()
        return d.length()

    def _ir_hacia(self, punto, dt, vel):
        d = self._mirar(punto)
        self.posicion += self.dir_mira * min(d, vel * dt)

    def _pelear(self, dt, objetivo, jugador, sistema):
        """Cuerpo a cuerpo: se acerca y golpea."""
        d = self._mirar(objetivo.posicion)
        if d > self.radio + getattr(objetivo, "radio", 10) + self.ALCANCE:
            self._ir_hacia(objetivo.posicion, dt, self.VEL)
        elif self._cd_golpe <= 0:
            self._cd_golpe = self.GOLPE_CD
            self._golpear(objetivo)

    def _golpear(self, objetivo):
        return golpear_objetivo(self, objetivo, self.DANO, self.EMPUJE, self.TIPO_DANO)

    def _deambular(self, dt):
        self._espera -= dt
        if self._espera <= 0:
            self.destino = self.casa + pygame.Vector2(random.uniform(0, self.PASEO), 0).rotate(random.uniform(0, 360))
            self._espera = random.uniform(2.0, 5.0)
        elif (self.destino - self.posicion).length() > 3:
            self._ir_hacia(self.destino, dt, self.VEL * VEL_PASEO)

    # ---- Dibujo
    def dibujar(self, pantalla, desplazamiento):
        px, py = round(self.posicion.x - desplazamiento[0]), round(self.posicion.y - desplazamiento[1])
        self._dibujar_cuerpo(pantalla, px, py, desplazamiento)
        r = self.radio
        if self.inmovilizado is not None:
            pygame.draw.circle(pantalla, (200, 200, 210), (px, py), r + 5, 1)
        barras = ((self.vida, self.vida_max, COLOR_VIDA), (self.escudo, self.ESCUDO, (200, 200, 205)),
                  (self.escudo_magico, self.ESCUDO_MAGICO, (120, 180, 240)))
        y = py - r - 9
        for valor, maximo, color in barras:
            if valor < maximo:
                pygame.draw.rect(pantalla, (40, 30, 25), (px - r, y, r * 2, 3))
                pygame.draw.rect(pantalla, color, (px - r, y, round(r * 2 * max(0.0, valor) / maximo), 3))
                y -= 4


# -----------------------------
# SLIMES
# -----------------------------
class SlimePequeno(Monstruo):
    NIVEL, VIDA, DANO, TIPO_DANO, VEL, EMPUJE, RADIO = 1, 10, 4, "magico", 20.0, 10, 8
    XP, MONEDAS = 0.5, (0.5, 2, 2)
    MAXIMO, REAPARECEN = 40, 2
    DETECCION, PIERDE = 120.0, 300.0
    HIJOS = None                # (clase, cuantos) en los que se divide al morir
    COLOR = (120, 205, 110)

    def _dibujar_cuerpo(self, pantalla, px, py, desplazamiento):
        r = self.radio
        pulso = round(math.sin(pygame.time.get_ticks() / 250 + id(self) % 7) * r * 0.12)
        cuerpo = pygame.Rect(px - r - pulso, py - r + pulso, (r + pulso) * 2, r * 2 - pulso)
        pygame.draw.ellipse(pantalla, self.COLOR, cuerpo)
        pygame.draw.ellipse(pantalla, tuple(c // 2 for c in self.COLOR), cuerpo, 1)
        pygame.draw.circle(pantalla, (225, 255, 220), (px - r // 3, py - r // 2), max(1, r // 5))
        lado = round(self.dir_mira.x * r * 0.3)
        for dx in (-r // 3, r // 3):
            pygame.draw.circle(pantalla, (20, 40, 25), (px + dx + lado, py + 1), max(1, r // 6))


class Slime(SlimePequeno):
    NIVEL, VIDA, DANO, VEL, EMPUJE, RADIO, MASA = 5, 40, 16, 40.0, 20, 14, 20.0
    XP, MONEDAS = 3.0, (1.0, 4, 4)
    MAXIMO, REAPARECEN = 20, 1
    DETECCION, PIERDE = 180.0, 400.0
    HIJOS = (SlimePequeno, 4)
    COLOR = (80, 180, 120)


class GranSlime(SlimePequeno):
    """Cada SALTO_CD s salta sobre su objetivo y al caer suelta una onda pequeña."""
    NIVEL, VIDA, DANO, VEL, EMPUJE, RADIO, MASA = 5, 80, 22, 50.0, 40, 22, 50.0
    XP, MONEDAS = 5.0, (1.0, 6, 6)
    MAXIMO, REAPARECEN = 10, 1
    DETECCION, PIERDE = 220.0, 500.0
    HIJOS = (Slime, 2)
    COLOR = (60, 150, 130)
    SALTO_CD, SALTO_DURACION, SALTO_VEL = 5.0, 0.6, 260.0
    ONDA_DANO, ONDA_RALENT, ONDA_DURACION, ONDA_RADIO, ONDA_VEL = 10, 0.15, 2.0, 90.0, 260.0

    def __init__(self, x, y):
        super().__init__(x, y)
        self._cd_salto = self.SALTO_CD
        self._t_salto = 0.0             # > 0 en el aire

    def _pelear(self, dt, objetivo, jugador, sistema):
        self._cd_salto -= dt
        if self._t_salto > 0:
            self._t_salto -= dt
            if self._mirar(objetivo.posicion) > self.radio + getattr(objetivo, "radio", 10):
                self._ir_hacia(objetivo.posicion, dt, self.SALTO_VEL)
            if self._t_salto <= 0:
                sistema.lanzar_onda(RugidoOnda(self.posicion, self.ONDA_RADIO, self.ONDA_VEL, self.ONDA_RALENT,
                                               self.ONDA_DURACION, self.ONDA_DANO, color=self.COLOR))
        elif self._cd_salto <= 0:
            self._cd_salto, self._t_salto = self.SALTO_CD, self.SALTO_DURACION
        else:
            super()._pelear(dt, objetivo, jugador, sistema)

    def _dibujar_cuerpo(self, pantalla, px, py, desplazamiento):
        altura = 0
        if self._t_salto > 0:
            altura = round(math.sin(math.pi * self._t_salto / self.SALTO_DURACION) * 30)
            pygame.draw.ellipse(pantalla, (40, 60, 45), (px - self.radio, py + self.radio // 2, self.radio * 2, 8))
        super()._dibujar_cuerpo(pantalla, px, py - altura, desplazamiento)


# -----------------------------
# RANA VENENOSA
# -----------------------------
class RanaVenenosa(Monstruo):
    """Vive en la orilla de un lago (POR_LAGO como mucho en cada uno)."""
    NIVEL, VIDA, DANO, TIPO_DANO, VEL, EMPUJE, RADIO = 5, 30, 5, "magico", 50.0, 10, 10
    XP, MONEDAS = 8.0, (1.0, 8, 8)
    MAXIMO, POR_LAGO = 20, 2
    DETECCION, PASEO, TERRITORIO = 130.0, 60.0, 400.0
    VENENO = (30, 30.0)         # daño total y segundos

    def __init__(self, x, y, lago=None):
        super().__init__(x, y)
        self.lago = lago

    def _golpear(self, objetivo):
        if super()._golpear(objetivo):
            aplicar_veneno(objetivo, *self.VENENO)

    def _dibujar_cuerpo(self, pantalla, px, py, desplazamiento):
        r = self.radio
        s = 1 if self.dir_mira.x >= 0 else -1
        for dx in (-r + 1, r - 5):
            pygame.draw.ellipse(pantalla, (40, 110, 50), (px + dx, py + 2, 6, 8))
        pygame.draw.ellipse(pantalla, (70, 165, 75), (px - r, py - r + 3, r * 2, r + 6))
        pygame.draw.ellipse(pantalla, (140, 70, 185), (px - r + 4, py - r + 3, r * 2 - 8, r - 2))     # espalda morada
        for dx in (0, 6):
            pygame.draw.circle(pantalla, (240, 230, 120), (px + s * (dx + 2), py - r + 4), 3)
            pygame.draw.circle(pantalla, (20, 20, 20), (px + s * (dx + 2), py - r + 4), 1)


# -----------------------------
# ARMADILLO MAGICO
# -----------------------------
class Armadillo(Monstruo):
    """Neutral: solo pelea si le atacan. Coraza Dual: al bajar de la mitad de vida gana escudos, una
    vez. Caparazon de acero: por debajo del 10 % parpadea 3 veces y despues es invulnerable mientras
    se cura entero; un corte de Cortar o Desmantelar se lo quita para siempre."""
    NIVEL, VIDA, DANO, TIPO_DANO, VEL, EMPUJE, RADIO, MASA = 5, 100, 20, "magico", 80.0, 25, 14, 40.0
    XP, MONEDAS = 10.0, (1.0, 8, 8)
    ESCUDO = ESCUDO_MAGICO = 50
    HOSTIL = False
    MAXIMO = 20
    CORAZA, CORAZA_VIDA = 150, 0.5
    CAPARAZON_VIDA = 0.1
    AVISO = 3.0                 # s de parpadeos antes del caparazon
    CURA = 5.0                  # vida por segundo dentro del caparazon

    def __init__(self, x, y):
        super().__init__(x, y)
        self.coraza_usada = False
        self.sin_caparazon = False
        self.en_caparazon = False
        self._t_aviso = 0.0

    def recibir_corte(self):
        """Cuchilla de Cortar o Desmantelar: se acabo el caparazon."""
        self.sin_caparazon = True
        self.en_caparazon = False
        self._t_aviso = 0.0

    def recibir_dano(self, cantidad, tipo_dano="fisico", direccion_empuje=None):
        if self.en_caparazon:
            return 0
        return super().recibir_dano(cantidad, tipo_dano, direccion_empuje)

    def _ganar_coraza(self):
        self.coraza_usada = True
        self.escudo += self.CORAZA
        self.escudo_magico_max += self.CORAZA
        if self.anulacion_escudo_magico > 0:
            self.escudo_magico_guardado += self.CORAZA      # la tendra cuando acabe la anulacion
        else:
            self.escudo_magico += self.CORAZA

    def actualizar(self, dt, jugador, amenazas, sistema):
        if self.en_caparazon:
            self.desangrado = self.quemadura = self.veneno = self.corrosion = None
            self.vida = min(self.vida_max, self.vida + self.CURA * dt)
            self.en_caparazon = self.vida < self.vida_max
            return
        super().actualizar(dt, jugador, amenazas, sistema)
        if not self.vivo:
            return
        if not self.coraza_usada and self.vida < self.vida_max * self.CORAZA_VIDA:
            self._ganar_coraza()
        if self._t_aviso > 0:
            self._t_aviso -= dt
            self.en_caparazon = self._t_aviso <= 0
        elif not self.sin_caparazon and self.vida < self.vida_max * self.CAPARAZON_VIDA:
            self._t_aviso = self.AVISO

    def _dibujar_cuerpo(self, pantalla, px, py, desplazamiento):
        r = self.radio
        s = 1 if self.dir_mira.x >= 0 else -1
        azul = self.en_caparazon or (self._t_aviso > 0 and self._t_aviso % 1.0 > 0.5)
        if not self.en_caparazon:
            pygame.draw.ellipse(pantalla, (190, 160, 140), (px + s * (r - 2) - 6, py - 3, 12, 8))        # cabeza
            pygame.draw.circle(pantalla, (20, 20, 20), (px + s * (r + 1), py), 1)
            pygame.draw.line(pantalla, (170, 140, 120), (px - s * r, py + 3), (px - s * (r + 8), py + 6), 2)
        pygame.draw.ellipse(pantalla, (90, 160, 255) if azul else (150, 125, 105), (px - r, py - r + 2, r * 2, r * 2 - 4))
        for dx in (-r // 2, 0, r // 2):
            pygame.draw.line(pantalla, (95, 78, 66), (px + dx, py - r + 5), (px + dx, py + r - 6), 2)


# -----------------------------
# GOBLINS Y CABAÑAS
# -----------------------------
class Goblin(Monstruo):
    """Goblin normal. El arma es solo su dibujo: el daño es el de su ficha."""
    NIVEL, VIDA, DANO, VEL, EMPUJE, RADIO, ESCUDO = 5, 40, 10, 60.0, 10, 11, 5
    XP, MONEDAS = 6.0, (1.0, 7, 7)
    DETECCION, PIERDE, TERRITORIO = 250.0, 700.0, 1000.0
    ALCANCE, PASEO = 14, 160.0
    ARMA = "Espada Ligera"
    COLOR = (110, 160, 70)

    def __init__(self, x, y, cabana):
        super().__init__(x, y)
        self.casa = pygame.Vector2(cabana.posicion)
        self.cabana = cabana
        self.arma = T.crear_herramienta(self.ARMA)
        self.arma.activa = True

    @property
    def angulo(self):
        """Hacia donde mira, como el angulo de un personaje (0 = norte)."""
        return math.degrees(math.atan2(self.dir_mira.x, -self.dir_mira.y))

    def alertar(self):
        """Si atacan a uno se alerta todo su grupo."""
        self.cabana.alertar()

    def actualizar(self, dt, jugador, amenazas, sistema):
        super().actualizar(dt, jugador, amenazas, sistema)
        self.arma.actualizar(dt, self)

    def _golpear(self, objetivo):
        self.arma.atacar(self)
        return super()._golpear(objetivo)

    def _dibujar_cuerpo(self, pantalla, px, py, desplazamiento):
        r = self.radio
        centro = pygame.Vector2(px, py)
        lado = pygame.Vector2(-self.dir_mira.y, self.dir_mira.x)
        oscuro = tuple(c * 2 // 3 for c in self.COLOR)
        for s in (-1, 1):                                                       # orejas
            base = centro + lado * s * (r - 2)
            pygame.draw.polygon(pantalla, oscuro, [base + self.dir_mira * 4, base - self.dir_mira * 4, base + lado * s * 10])
        pygame.draw.circle(pantalla, self.COLOR, centro, r)
        pygame.draw.circle(pantalla, oscuro, centro, r, 2)
        for s in (-1, 1):
            ojo = centro + self.dir_mira * 5 + lado * s * 4
            pygame.draw.circle(pantalla, (235, 60, 45) if self.estado == "ataca" else (245, 230, 120), ojo, 2)
        self.arma.dibujar(pantalla, self, desplazamiento)


class GoblinArquero(Goblin):
    """Se para a distancia y tarda APUNTAR s en cada flecha; algunas van envenenadas."""
    VIDA, DANO, VEL, EMPUJE, ESCUDO, ESCUDO_MAGICO = 30, 8, 40.0, 20, 0, 10
    DETECCION = 300.0
    ARMA = "Arco"
    COLOR = (135, 165, 85)
    DISTANCIA = 240.0
    ALCANCE_FLECHA = 300
    APUNTAR = 3.0
    PROB_VENENO, VENENO = 0.30, (10, 10.0)

    def __init__(self, x, y, cabana):
        super().__init__(x, y, cabana)
        self._t_apuntar = 0.0

    def _pelear(self, dt, objetivo, jugador, sistema):
        if self._mirar(objetivo.posicion) > self.DISTANCIA:
            self._apuntar(0.0)
            self._ir_hacia(objetivo.posicion, dt, self.VEL)
            return
        self._apuntar(self._t_apuntar + dt)
        if self._t_apuntar >= self.APUNTAR:
            self._apuntar(0.0)
            salida = self.posicion + self.dir_mira * (self.radio + 4)
            flecha = T.Flecha(salida.x, salida.y, self.dir_mira, self.DANO, self.ALCANCE_FLECHA, self.EMPUJE, None)
            if random.random() < self.PROB_VENENO:
                flecha.veneno = self.VENENO
            sistema.disparar(self, flecha)

    def _apuntar(self, t):
        """Segundos que lleva apuntando (la cuerda de su arco se tensa con ellos)."""
        self._t_apuntar = t
        self.arma.cargando = t > 0
        self.arma.tiempo_carga = self.arma.CARGA_MAX * min(1.0, t / self.APUNTAR)

    def _deambular(self, dt):
        self._apuntar(0.0)
        super()._deambular(dt)


class GoblinMago(Goblin):
    """Lanza Carga de Fuego (cargada de 3 a 5 s, con su recarga normal). El nivel de la habilidad es
    el del jugador menos NIVELES_MENOS, dentro de NIVEL_FUEGO."""
    NIVEL, VIDA, VEL, EMPUJE, ESCUDO, ESCUDO_MAGICO = 7, 30, 50.0, 20, 0, 15
    XP, MONEDAS = 10.0, (1.0, 10, 10)
    DETECCION, PIERDE = 350.0, 800.0
    ARMA = "Báculo"
    COLOR = (95, 130, 150)
    DISTANCIA = 320.0
    CARGA = (3.0, 5.0)
    NIVEL_FUEGO, NIVELES_MENOS = (5, 20), 2

    def __init__(self, x, y, cabana):
        super().__init__(x, y, cabana)
        self._t_carga = 0.0
        self._carga = random.uniform(*self.CARGA)
        self._cd_fuego = 0.0

    def actualizar(self, dt, jugador, amenazas, sistema):
        self._cd_fuego -= dt
        super().actualizar(dt, jugador, amenazas, sistema)

    def _pelear(self, dt, objetivo, jugador, sistema):
        if self._mirar(objetivo.posicion) > self.DISTANCIA:
            self._ir_hacia(objetivo.posicion, dt, self.VEL)
        elif self._cd_fuego <= 0:
            self._t_carga += dt
            if self._t_carga >= self._carga:
                self._lanzar_fuego(jugador, sistema)

    def _lanzar_fuego(self, jugador, sistema):
        minimo, maximo = self.NIVEL_FUEGO
        fuego = CargaDeFuego()
        for _ in range(max(minimo, min(maximo, jugador.nivel - self.NIVELES_MENOS)) - 1):
            fuego.subir_nivel()
        segundos = int(self._carga)
        radio = fuego.RADIO_CARGA[segundos]
        salida = self.posicion + self.dir_mira * (self.radio + radio + 2)
        sistema.disparar(self, ProyectilFuego(salida.x, salida.y, self.dir_mira.x, self.dir_mira.y, fuego.VELOCIDAD,
                                              round(fuego.dano_base * fuego.MULT_CARGA[segundos], 1), radio,
                                              fuego.QUEMADURA_DANO, fuego.QUEMADURA_CARGA[segundos]))
        self._cd_fuego = fuego.RECARGA_BASE + fuego.RECARGA_POR_SEGUNDO * segundos
        self._t_carga = 0.0
        self._carga = random.uniform(*self.CARGA)

    def _deambular(self, dt):
        self._t_carga = 0.0
        super()._deambular(dt)

    def _dibujar_cuerpo(self, pantalla, px, py, desplazamiento):
        super()._dibujar_cuerpo(pantalla, px, py, desplazamiento)
        if self._t_carga > 0:
            radio = CargaDeFuego.RADIO_CARGA[int(min(self._t_carga, self.CARGA[1]))]
            centro = pygame.Vector2(px, py) + self.dir_mira * (self.radio + radio + 2)
            pygame.draw.circle(pantalla, (255, 110, 20), centro, radio + 2)
            pygame.draw.circle(pantalla, (255, 200, 90), centro, max(2, radio - 2))


class GoblinGeneral(Goblin):
    """Golpe brutal: onda en el suelo con daño magico y ralentizacion."""
    NIVEL, VIDA, DANO, VEL, EMPUJE, RADIO, MASA, ESCUDO = 10, 100, 20, 70.0, 20, 16, 40.0, 25
    XP, MONEDAS = 15.0, (1.0, 15, 15)
    ARMA = "Martillo de guerra"
    COLOR = (85, 125, 55)
    GOLPE_CD = 2.0
    BRUTAL_CD, BRUTAL_DISTANCIA = 10.0, 110.0
    BRUTAL_DANO, BRUTAL_RALENT, BRUTAL_DURACION, BRUTAL_RADIO, BRUTAL_VEL = 40, 0.20, 2.0, 160.0, 320.0

    def __init__(self, x, y, cabana):
        super().__init__(x, y, cabana)
        self._cd_brutal = self.BRUTAL_CD / 2

    def _pelear(self, dt, objetivo, jugador, sistema):
        self._cd_brutal -= dt
        if self._cd_brutal <= 0 and self._mirar(objetivo.posicion) <= self.BRUTAL_DISTANCIA:
            self._cd_brutal = self.BRUTAL_CD
            self._cd_golpe = self.GOLPE_CD
            self.arma.atacar(self)
            sistema.lanzar_onda(RugidoOnda(self.posicion, self.BRUTAL_RADIO, self.BRUTAL_VEL, self.BRUTAL_RALENT,
                                           self.BRUTAL_DURACION, self.BRUTAL_DANO, color=(200, 170, 90)))
        else:
            super()._pelear(dt, objetivo, jugador, sistema)


class CabanaGoblin(AnimalCombatible):
    """Casa de un grupo de goblins. Es solida, no se mueve y, como la tumba, solo la destruyen los
    golpes directos del jugador."""
    es_tumba = True             # el combustible, las palabras y los efectos por segundo la ignoran
    VIDA = 100
    RADIO = 26
    MONEDAS = (1.0, 1, 1)
    REAPARICION = 180.0         # s hasta que vuelven sus goblins (o hasta que aparece otra cabaña)
    MAX_GOBLINS = 6
    NORMALES = ARQUEROS = (2, 3)
    PROB_GENERAL, PROB_MAGO = 0.50, 0.30

    def __init__(self, posicion):
        self.posicion = pygame.Vector2(posicion)
        self.radio = self.RADIO
        self.masa = math.inf
        self.vida = self.vida_max = self.VIDA
        self.vivo = True
        self.goblins = []
        self.t_vacia = 0.0
        self._init_combate()

    def recibir_dano(self, cantidad, tipo_dano="fisico", direccion_empuje=None):
        self.vida = max(0.0, self.vida - cantidad)
        self.vivo = self.vida > 0
        self.alertar()
        return cantidad

    def aplicar_empuje(self, direccion, puntos):
        pass                    # no se mueve

    def alertar(self):
        for g in self.goblins:
            g.alertado = True

    def poblar(self, nivel):
        """Grupo nuevo: 2-3 normales y 2-3 arqueros, mas general y mago segun su probabilidad y el
        nivel del mundo (MAX_GOBLINS en total)."""
        clases = [c for c, prob in ((GoblinGeneral, self.PROB_GENERAL), (GoblinMago, self.PROB_MAGO))
                  if nivel >= c.NIVEL and random.random() < prob]
        comunes = [Goblin] * random.randint(*self.NORMALES) + [GoblinArquero] * random.randint(*self.ARQUEROS)
        random.shuffle(comunes)
        clases += comunes[:self.MAX_GOBLINS - len(clases)]
        self.goblins = []
        for i, clase in enumerate(clases):
            p = self.posicion + pygame.Vector2(self.radio + 30, 0).rotate(360 * i / len(clases))
            self.goblins.append(clase(p.x, p.y, self))
        self.t_vacia = 0.0
        return self.goblins

    def dibujar(self, pantalla, desplazamiento):
        px, py = round(self.posicion.x - desplazamiento[0]), round(self.posicion.y - desplazamiento[1])
        r = self.radio
        pygame.draw.rect(pantalla, (105, 78, 50), (px - r + 4, py - 6, r * 2 - 8, r + 4))
        pygame.draw.rect(pantalla, (28, 22, 18), (px - 6, py + 4, 12, r - 6))                         # puerta
        techo = [(px - r - 3, py - 4), (px, py - r - 8), (px + r + 3, py - 4)]
        pygame.draw.polygon(pantalla, (96, 110, 52), techo)
        pygame.draw.polygon(pantalla, (50, 58, 30), techo, 2)
        if self.vida < self.vida_max:
            pygame.draw.rect(pantalla, (40, 30, 25), (px - r, py - r - 16, r * 2, 3))
            pygame.draw.rect(pantalla, COLOR_VIDA, (px - r, py - r - 16, round(r * 2 * self.vida / self.vida_max), 3))


# -----------------------------
# SISTEMA
# -----------------------------
ESPECIES = (SlimePequeno, Slime, GranSlime, RanaVenenosa, Armadillo)      # las que andan sueltas
CABANAS = 5
CABANA_DISTANCIA = 1500.0       # px entre dos cabañas (si se puede)
ARMADILLO_EN_MONTANA = 0.75     # el resto aparece en cualquier sitio


class SistemaMonstruos:
    """Aparicion por nivel, reaparicion, proyectiles y dibujo. Vacio hasta que se sube de nivel."""
    def __init__(self, fauna):
        self.fauna = fauna
        self.nivel = 0
        self.vivos = []                 # todos los monstruos (los muertos salen al contar su XP)
        self.cabanas = []
        self.proyectiles = []           # (quien lo lanzo, proyectil)
        self._t_reaparicion = {c: 0.0 for c in ESPECIES}

    # ---- Aparicion
    def subir_nivel(self, nivel, evitar=None):
        """El mundo llego a 'nivel': aparecen las especies nuevas, fuera de 'evitar' (la vista)."""
        antes, self.nivel = self.nivel, nivel
        for clase in ESPECIES:
            if antes < clase.NIVEL <= nivel:
                for _ in range(clase.MAXIMO):
                    self._aparecer(clase, evitar)
        if antes < Goblin.NIVEL <= nivel:
            for _ in range(CABANAS):
                self._nueva_cabana(evitar)
        elif any(antes < c.NIVEL <= nivel for c in (GoblinMago, GoblinGeneral)):
            for cabana in self.cabanas:         # grupos nuevos, que ya pueden traer mago o general
                if cabana.vivo and not any(evitar is not None and evitar.collidepoint(o.posicion)
                                           for o in [cabana] + cabana.goblins):
                    self.vivos = [m for m in self.vivos if m not in cabana.goblins]
                    self.vivos += cabana.poblar(nivel)

    def _libre(self, p, radio):
        zona = pygame.Rect(round(p.x - radio), round(p.y - radio), radio * 2, radio * 2)
        return (self.fauna.limite.dentro(p, radio) and not any(c.contiene(p) for c in self.fauna.charcos)
                and not any(r.rect.colliderect(zona) for r in self.fauna.rocas))

    def _aparecer(self, clase, evitar=None):
        """Uno nuevo de una especie suelta. Devuelve False si no hay sitio (ranas sin lago)."""
        if clase is RanaVenenosa:
            nuevo = self._nueva_rana(evitar)
        else:
            if clase is Armadillo and random.random() < ARMADILLO_EN_MONTANA:
                p = self._punto_montana(evitar)
            else:
                p = self.fauna._punto_mundo(evitar)
            nuevo = clase(p.x, p.y)
        if nuevo is not None:
            self.vivos.append(nuevo)
        return nuevo is not None

    def _nueva_rana(self, evitar):
        ocupados = [id(m.lago) for m in self.vivos if isinstance(m, RanaVenenosa)]
        lagos = [c for c in self.fauna.charcos if c.radio >= PEZ_MIN_RADIO_LAGO
                 and ocupados.count(id(c)) < RanaVenenosa.POR_LAGO]
        if not lagos:
            return None
        lago = random.choice(lagos)
        p = lago.centro + pygame.Vector2(lago.radio * 0.95, 0).rotate(random.uniform(0, 360))
        return None if evitar is not None and evitar.collidepoint(p) else RanaVenenosa(p.x, p.y, lago)

    def _punto_montana(self, evitar):
        """Junto a una roca gigante, en un hueco libre."""
        gigantes = [r for r in self.fauna.rocas if getattr(r, "gigante", False)]
        for _ in range(30 if gigantes else 0):
            roca = random.choice(gigantes).rect
            p = pygame.Vector2(roca.center) + pygame.Vector2(roca.width + 40, 0).rotate(random.uniform(0, 360))
            if (evitar is None or not evitar.collidepoint(p)) and self._libre(p, Armadillo.RADIO):
                return p
        return self.fauna._punto_mundo(evitar)

    def _nueva_cabana(self, evitar=None, vieja=None):
        """Cabaña con su grupo en un bosque al azar, lejos de las demas (y de la destruida)."""
        for intento in range(80):
            p = self.fauna._centro_manada(evitar)
            lejos = all((p - c.posicion).length() >= CABANA_DISTANCIA for c in self.cabanas)
            if self._libre(p, CabanaGoblin.RADIO + 10) and (lejos or intento >= 40):
                break
        cabana = CabanaGoblin(p)
        if vieja is not None:
            self.cabanas.remove(vieja)
        self.cabanas.append(cabana)
        self.vivos += cabana.poblar(self.nivel)

    def _reaparecer(self, dt, zona):
        for clase in ESPECIES:
            if self.nivel < clase.NIVEL:
                continue
            nombre = clase.__name__
            self._t_reaparicion[clase] += dt * self.fauna._ritmo(nombre)
            if self._t_reaparicion[clase] < REAPARICION:
                continue
            self._t_reaparicion[clase] = 0.0
            hay = sum(type(m) is clase for m in self.vivos)
            # los slimes solo vuelven si queda alguno de su tipo (los pequeños, de cualquiera)
            if issubclass(clase, SlimePequeno) and not any(isinstance(m, clase) for m in self.vivos):
                continue
            for _ in range(min(clase.REAPARECEN, clase.MAXIMO - hay)):
                if self._aparecer(clase, zona):
                    self.fauna._pagar(nombre)
        for cabana in list(self.cabanas):
            if cabana.vivo and any(g.vivo for g in cabana.goblins):
                continue
            cabana.t_vacia += dt
            if cabana.t_vacia < cabana.REAPARICION:
                continue
            if not cabana.vivo:
                self._nueva_cabana(zona, cabana)
            elif not zona.collidepoint(cabana.posicion):
                self.vivos += cabana.poblar(self.nivel)

    # ---- Cada fotograma
    def recoger_muertes(self):
        """XP y monedas de los que murieron; los slimes se dividen donde cayeron."""
        for cabana in self.cabanas:
            self.fauna._contar_muerte(cabana)
        muertos = [m for m in self.vivos if not m.vivo]
        if not muertos:
            return
        self.vivos = [m for m in self.vivos if m.vivo]
        for m in muertos:
            self.fauna._contar_muerte(m)
            clase, cuantos = getattr(m, "HIJOS", None) or (None, 0)
            for i in range(cuantos):
                p = m.posicion + pygame.Vector2(m.radio, 0).rotate(360 * i / cuantos)
                hijo = clase(p.x, p.y)
                hijo.alertado = True
                self.vivos.append(hijo)

    def actualizar(self, dt, jugador, zona, hostiles):
        # no pelean con los demas animales (los zorros hambrientos van en 'hostiles')
        objetivos = [o for o in hostiles if not isinstance(o, AnimalCombatible)]
        for m in self.vivos:
            if zona.collidepoint(m.posicion):
                m.actualizar(dt, jugador, objetivos, self)
        self._actualizar_proyectiles(dt, objetivos)
        self._reaparecer(dt, zona)

    def lanzar_onda(self, onda):
        self.fauna.rugidos.append(onda)

    def disparar(self, autor, proyectil):
        self.proyectiles.append((autor, proyectil))

    def _actualizar_proyectiles(self, dt, objetivos):
        borde = self.fauna.limite.rect
        for autor, p in self.proyectiles:
            previa = pygame.Vector2(p.posicion)
            p.actualizar(dt, (borde.left, borde.top, borde.right, borde.bottom))
            if getattr(p, "clavada", False) or not p.activo:
                continue
            if any(r.rect.colliderect(p.hitbox) or r.rect.clipline(previa, p.posicion) for r in self.fauna._rocas_mundo):
                p.activo = False
                continue
            for o in objetivos:
                if (o.posicion - p.posicion).length() <= getattr(o, "radio", 10) + p.radio:
                    p.activo = False
                    self._impactar(autor, p, o)
                    break
        self.proyectiles = [(a, p) for a, p in self.proyectiles if p.activo]

    def _impactar(self, autor, p, objetivo):
        """Daño del proyectil y sus efectos (veneno de la flecha, quemadura del fuego). El Escudo
        que lo cubre lo bloquea entero."""
        if getattr(objetivo, "invulnerable", False):
            return
        marcar_agresor(objetivo, autor)
        dano = round(p.dano * factor_dano_infligido(autor), 2)
        bloquear = getattr(objetivo, "bloquear_con_escudo", None)
        if bloquear is not None and bloquear(dano, p.posicion):
            return
        objetivo.recibir_dano(dano, p.tipo_dano)
        if hasattr(objetivo, "aplicar_empuje"):
            objetivo.aplicar_empuje(p.direccion, autor.EMPUJE)
        if hasattr(objetivo, "marcar_golpe"):
            objetivo.marcar_golpe()
        if hasattr(p, "veneno"):
            aplicar_veneno(objetivo, *p.veneno)
        if hasattr(p, "quemadura_dano"):
            aplicar_quemadura(objetivo, p.quemadura_dano, p.quemadura_duracion)

    # ---- Consultas y dibujo
    def cerca(self, zona):
        return [m for m in self.vivos if m.vivo and zona.collidepoint(m.posicion)]

    def cabanas_cerca(self, vista):
        zona = vista.inflate(MARGEN_CULL * 2, MARGEN_CULL * 2)
        return [c for c in self.cabanas if c.vivo and zona.collidepoint(c.posicion)]

    def olvidar_objetivos(self):
        for m in self.vivos:
            m.alertado = False

    def dibujar(self, pantalla, vista, desplazamiento):
        for o in self.cabanas_cerca(vista) + self.cerca(vista.inflate(MARGEN_CULL * 2, MARGEN_CULL * 2)):
            o.dibujar(pantalla, desplazamiento)
        for _, p in self.proyectiles:
            p.dibujar(pantalla, desplazamiento)
