# -*- coding: utf-8 -*-
"""Monstruos que aparecen segun el nivel del mundo (Fases C, E y F de Documentacion/Planes/Futuro/02_Fauna.md).

Slimes (se dividen al morir), ranas venenosas, armadillo magico, goblins con sus cabañas, ogros,
tigres blancos, minotauros, espiritus elementales, demonios, dragones, golems y los monstruos
florales (planta carnivora, EverTree y los hongos: Micelio infectado y Abominacion Fungica). El nivel
del mundo es el mas alto que ha alcanzado el jugador en la partida: al morir no baja. Los lleva
SistemaFauna (fauna.monstruos), que reparte su XP y sus monedas como las del resto de animales.
La "defensa" fisica y magica de las fichas es su escudo, con las mismas reglas que el del jugador.
"""
import math
import random
import types

import pygame

from juego.criaturas import fauna as F
from juego.equipo import habilidades as H
from juego.equipo import herramientas as T
from juego.equipo import talismanes as TL
from juego.nucleo import sprites
from juego.terreno import vegetacion as VG
from juego.npc import facciones as FC
from juego.terreno.diseno_mapa import DISENOS
from juego.criaturas.fauna import AnimalCombatible, MARGEN_CULL, PEZ_MIN_RADIO_LAGO, RugidoOnda, golpear_objetivo
from juego.equipo.habilidades import (CargaDeFuego, ProyectilFuego, actualizar_anulacion_escudo_magico, anular_escudo_magico,
                         aplicar_desangrado, aplicar_quemadura, aplicar_veneno, factor_dano_infligido)
from juego.personajes.personaje import REGEN_ESCUDO_POR_SEGUNDO, REGEN_ESCUDO_RETRASO, Personaje, repartir_dano
from juego.equipo.talismanes import marcar_agresor, marcar_detectado, distancia_deteccion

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
    REAPARICION = 60.0
    ZONA = None                 # donde aparece (SistemaMonstruos._punto_de_zona); None: en cualquier sitio
    DESANGRADO = 0.0            # probabilidad de desangrar con cada golpe
    en_agua = False
    invisible = False           # nadie lo ve ni puede tocarlo
    es_monstruo = True          # los elfos oscuros no los atacan (facciones.puede_atacar_animal)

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

    def al_morir(self, sistema):
        """Lo que deja al morir, ademas de su XP y sus monedas."""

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
        elif self.HOSTIL and distancia_deteccion(cerca, d) < self.DETECCION:
            self.alertado = True
        if not self.alertado:
            return None
        marcar_detectado(cerca)
        return cerca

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
        entra = golpear_objetivo(self, objetivo, self.DANO, self.EMPUJE, self.TIPO_DANO)
        if entra and random.random() < self.DESANGRADO and hasattr(objetivo, "desangrado"):
            aplicar_desangrado(objetivo)
        return entra

    def _lanzar_esfera(self, sistema, fuego, segundos):
        """Esfera de la Carga de Fuego 'fuego' cargada 'segundos' (explota si es Estrella Ignea)."""
        estrella = fuego.potenciada_activa
        radio = fuego.RADIO_CARGA[segundos]
        salida = self.posicion + self.dir_mira * (self.radio + radio + 2)
        quemadura = fuego.QUEMADURA_ESTRELLA if estrella else fuego.QUEMADURA_CARGA
        sistema.disparar(self, ProyectilFuego(salida.x, salida.y, self.dir_mira.x, self.dir_mira.y, fuego.VELOCIDAD,
                                              round(fuego.dano_base * fuego.MULT_CARGA[segundos], 1), radio,
                                              fuego.QUEMADURA_DANO, quemadura[segundos],
                                              al_impactar=fuego.programar_explosion if estrella else None))

    def _deambular(self, dt):
        self._espera -= dt
        if self._espera <= 0:
            self.destino = self.casa + pygame.Vector2(random.uniform(0, self.PASEO), 0).rotate(random.uniform(0, 360))
            self._espera = random.uniform(2.0, 5.0)
        elif (self.destino - self.posicion).length() > 3:
            self._ir_hacia(self.destino, dt, self.VEL * VEL_PASEO)

    # ---- Dibujo
    def dibujar_efectos(self, pantalla, desplazamiento):
        """Lo que dejo en el mundo: se ve aunque el este invisible."""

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
# MONSTRUOS ARMADOS (goblins y ogros)
# -----------------------------
class MonstruoArmado(Monstruo):
    """Vive en un grupo (CabanaGoblin o GrupoOgros). El arma es solo su dibujo: el daño es el de su ficha."""
    ARMA = "Espada Ligera"
    COLOR = (110, 160, 70)

    def __init__(self, x, y, grupo):
        super().__init__(x, y)
        self.casa = pygame.Vector2(grupo.posicion)
        self.grupo = grupo
        self.arma = T.crear_herramienta(self.ARMA)
        self.arma.activa = True

    @property
    def angulo(self):
        """Hacia donde mira, como el angulo de un personaje (0 = norte)."""
        return math.degrees(math.atan2(self.dir_mira.x, -self.dir_mira.y))

    def alertar(self):
        """Si atacan a uno se alerta todo su grupo."""
        self.grupo.alertar()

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


# -----------------------------
# GOBLINS Y CABAÑAS
# -----------------------------
class Goblin(MonstruoArmado):
    NIVEL, VIDA, DANO, VEL, EMPUJE, RADIO, ESCUDO = 5, 40, 10, 60.0, 10, 11, 5
    XP, MONEDAS = 6.0, (1.0, 7, 7)
    DETECCION, PIERDE, TERRITORIO = 250.0, 700.0, 1000.0
    ALCANCE, PASEO = 14, 160.0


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
        self._lanzar_esfera(sistema, fuego, segundos)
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
    es_monstruo = True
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
# OGROS
# -----------------------------
class Ogro(MonstruoArmado):
    """Va en grupo (GrupoOgros), cada uno con su lobo."""
    NIVEL, VIDA, DANO, VEL, EMPUJE, RADIO, MASA, ESCUDO = 12, 70, 12, 50.0, 15, 18, 60.0, 10
    XP, MONEDAS = 20.0, (1.0, 20, 20)
    DETECCION, PIERDE, TERRITORIO = 280.0, 800.0, 1200.0
    ALCANCE, PASEO, GOLPE_CD = 26, 120.0, 2.0
    ARMA = "Mandoble"
    COLOR = (150, 140, 95)

    def _dibujar_cuerpo(self, pantalla, px, py, desplazamiento):
        super()._dibujar_cuerpo(pantalla, px, py, desplazamiento)
        lado = pygame.Vector2(-self.dir_mira.y, self.dir_mira.x)
        for s in (-1, 1):                                                       # colmillos
            base = pygame.Vector2(px, py) + self.dir_mira * (self.radio - 5) + lado * s * 5
            pygame.draw.polygon(pantalla, (240, 235, 215), [base - lado * 2, base + lado * 2, base + self.dir_mira * 8])


class OgroGeneral(Ogro):
    """Deja pelear a los ogros normales: ataca cuando muere uno o cuando le golpean a el."""
    NIVEL, VIDA, DANO, VEL, EMPUJE, RADIO, MASA, ESCUDO = 15, 130, 16, 60.0, 20, 22, 80.0, 20
    XP, MONEDAS = 30.0, (1.0, 30, 30)
    ALCANCE = 30
    ARMA = "Hacha de batalla"
    COLOR = (125, 95, 75)

    def __init__(self, x, y, grupo):
        super().__init__(x, y, grupo)
        self.provocado = False

    def recibir_dano(self, cantidad, tipo_dano="fisico", direccion_empuje=None):
        self.provocado = True
        return super().recibir_dano(cantidad, tipo_dano, direccion_empuje)

    def _buscar_objetivo(self, amenazas):
        objetivo = super()._buscar_objetivo(amenazas)
        if objetivo is None:
            self.provocado = False
        elif not self.provocado and all(o.vivo for o in self.grupo.miembros if type(o) is Ogro):
            return None
        return objetivo

    def _pelear(self, dt, objetivo, jugador, sistema):
        super()._pelear(dt, objetivo, jugador, sistema)
        if self._mirar(objetivo.posicion) <= self.radio + getattr(objetivo, "radio", 10) + self.ALCANCE:
            self.arma.atacar(self)              # el hacha sigue girando entre golpe y golpe


class LoboMascota(Monstruo):
    """Lobo normal que acompaña a un ogro."""
    NIVEL, VIDA, DANO, EMPUJE, RADIO, MASA = 12, F.LOBO_VIDA, F.LOBO_DANO, 0, F.LOBO_RADIO, F.LOBO_MASA
    XP, MONEDAS = F.XP_LOBO, F.MONEDAS_LOBO
    DETECCION, PIERDE = F.LOBO_DETECCION, 800.0
    GOLPE_CD, DESANGRADO, PASEO = F.LOBO_MORDIDA_CD, F.LOBO_DESANGRADO, 70.0
    es_alfa = False
    dibujar = F.Lobo.dibujar

    def __init__(self, dueno):
        p = dueno.posicion + pygame.Vector2(dueno.radio + 20, 0).rotate(random.uniform(0, 360))
        super().__init__(p.x, p.y)
        self.dueno = dueno
        self.color = random.choice(F.LOBO_COLOR)

    def alertar(self):
        self.dueno.alertar()

    def actualizar(self, dt, jugador, amenazas, sistema):
        self.VEL = F.LOBO_VEL * F.factor_lobo()
        if self.dueno.vivo:
            self.casa.update(self.dueno.posicion)
        super().actualizar(dt, jugador, amenazas, sistema)


class GrupoOgros:
    """Tres ogros y sus lobos. Desde el nivel 15 el tercero es el General."""
    OGROS = 3
    REAPARICION = 180.0         # s desde que muere el ultimo hasta que sale otro grupo en otro bosque

    def __init__(self, posicion):
        self.posicion = pygame.Vector2(posicion)
        self.miembros = []
        self.t_vacio = 0.0

    def alertar(self):
        for m in self.miembros:
            m.alertado = True

    def poblar(self, nivel):
        ogros = []
        for i in range(self.OGROS):
            clase = OgroGeneral if i == self.OGROS - 1 and nivel >= OgroGeneral.NIVEL else Ogro
            p = self.posicion + pygame.Vector2(45, 0).rotate(360 * i / self.OGROS)
            ogros.append(clase(p.x, p.y, self))
        self.miembros = ogros + [LoboMascota(o) for o in ogros]
        return self.miembros


# -----------------------------
# TIGRE BLANCO
# -----------------------------
class RugidoIntimidante(F.RugidoOnda):
    """Ademas del daño y la ralentizacion, bloquea una habilidad de quien lo recibe."""
    HUECO, BLOQUEO = "4", 10.0          # tecla de la habilidad y segundos

    def actualizar(self, dt, jugador):
        antes = self._golpeo
        super().actualizar(dt, jugador)
        if self._golpeo and not antes:
            jugador.bloquear_habilidad(self.HUECO, self.BLOQUEO)


class TigreBlanco(Monstruo):
    """Ilusion: crea CLONES clones suyos que atacan con el. Rugido intimidante cada RUGIDO_CD s."""
    NIVEL, VIDA, DANO, TIPO_DANO, VEL, EMPUJE, RADIO, MASA = 12, 120, 14, "magico", 120.0, 20, 18, 50.0
    XP, MONEDAS = 50.0, (1.0, 60, 60)
    MAXIMO, REAPARICION, ZONA = 3, 180.0, "bosque"
    DETECCION, PIERDE, PASEO, DESANGRADO = 300.0, 800.0, 200.0, 0.30
    CLONES, ILUSION_CD = 2, 20.0
    RUGIDO_CD, RUGIDO_DANO, RUGIDO_RALENT, RUGIDO_DURACION = 15.0, 1, 0.20, 2.0

    def __init__(self, x, y):
        super().__init__(x, y)
        self._cd_ilusion = 2.0
        self._cd_rugido = self.RUGIDO_CD / 2

    def _pelear(self, dt, objetivo, jugador, sistema):
        self._cd_ilusion -= dt
        self._cd_rugido -= dt
        if self._cd_ilusion <= 0:
            self._cd_ilusion = self.ILUSION_CD
            sistema.vivos += [ClonTigre(self, 360 * i / self.CLONES + 90) for i in range(self.CLONES)]
        if self._cd_rugido <= 0 and self._mirar(objetivo.posicion) <= F.OSO_RUGIDO_RADIO:
            self._cd_rugido = self.RUGIDO_CD
            sistema.lanzar_onda(RugidoIntimidante(self.posicion, ralent=self.RUGIDO_RALENT, dur=self.RUGIDO_DURACION,
                                                  dano=self.RUGIDO_DANO, color=(225, 235, 255)))
        super()._pelear(dt, objetivo, jugador, sistema)

    def _dibujar_cuerpo(self, pantalla, px, py, desplazamiento):
        r = self.radio
        s = 1 if self.dir_mira.x >= 0 else -1
        blanco, raya = (238, 240, 244), (70, 74, 84)
        for dx in (-r + 3, -r + 9, r - 9, r - 3):
            pygame.draw.line(pantalla, blanco, (px + dx, py + 4), (px + dx, py + r), 4)
        pygame.draw.line(pantalla, blanco, (px - s * r, py), (px - s * (r + 13), py - 9), 4)               # cola
        pygame.draw.ellipse(pantalla, blanco, (px - r - 3, py - r // 2 - 3, r * 2 + 6, r + 6))
        for dx in (-r // 2 - 2, -2, r // 2 - 2):
            pygame.draw.line(pantalla, raya, (px + dx, py - r // 2 - 1), (px + dx + 3, py + 3), 2)
        cabeza = (px + s * (r + 2), py - 6)
        for dx in (-6, 6):
            pygame.draw.circle(pantalla, blanco, (cabeza[0] + dx, cabeza[1] - 7), 3)
        pygame.draw.circle(pantalla, blanco, cabeza, 9)
        pygame.draw.line(pantalla, raya, (cabeza[0], cabeza[1] - 8), (cabeza[0], cabeza[1] - 4), 2)
        for dx in (-3, 3):
            pygame.draw.circle(pantalla, (70, 160, 255), (cabeza[0] + dx, cabeza[1] - 1), 1)


class ClonTigre(Monstruo):
    """Clon de la Ilusion: PARTE de la vida, el daño y el empuje del tigre. No da XP ni monedas y
    desaparece a los DURACION s o cuando muere el tigre."""
    PARTE, DURACION = 0.25, 10.0
    NIVEL, VIDA, DANO, EMPUJE = 12, TigreBlanco.VIDA * PARTE, TigreBlanco.DANO * PARTE, TigreBlanco.EMPUJE * PARTE
    TIPO_DANO, VEL, RADIO, MASA = TigreBlanco.TIPO_DANO, TigreBlanco.VEL, TigreBlanco.RADIO, TigreBlanco.MASA
    DETECCION, PIERDE = TigreBlanco.DETECCION, TigreBlanco.PIERDE
    _dibujar_cuerpo = TigreBlanco._dibujar_cuerpo

    def __init__(self, tigre, angulo):
        p = tigre.posicion + pygame.Vector2(tigre.radio * 2 + 6, 0).rotate(angulo)
        super().__init__(p.x, p.y)
        self.tigre = tigre
        self.restante = self.DURACION
        self.alertado = True

    def actualizar(self, dt, jugador, amenazas, sistema):
        self.restante -= dt
        if self.restante <= 0 or not self.tigre.vivo:
            self.vivo = False
            return
        super().actualizar(dt, jugador, amenazas, sistema)


# -----------------------------
# MINOTAURO
# -----------------------------
class Minotauro(Monstruo):
    """Ruge cada RUGIDO_CD s. Modo Taurus (por debajo de la mitad de vida): ojos rojos, embiste mas
    rapido y pega mas fuerte."""
    NIVEL, VIDA, DANO, TIPO_DANO, VEL, EMPUJE, RADIO, MASA = 15, 120, 14, "magico", 80.0, 20, 20, 70.0
    ESCUDO = ESCUDO_MAGICO = 10
    XP, MONEDAS = 40.0, (1.0, 40, 40)
    MAXIMO, REAPARICION, ZONA = 5, 180.0, "montaña"
    DETECCION, PIERDE, PASEO, DESANGRADO, ALCANCE = 280.0, 800.0, 150.0, 0.20, 8
    RUGIDO_CD, RUGIDO_DANO, RUGIDO_RALENT = 10.0, 10, 0.20
    TAURUS_VIDA, TAURUS_DANO, TAURUS_VEL = 0.5, 18, 100.0

    def __init__(self, x, y):
        super().__init__(x, y)
        self.taurus = False
        self._cd_rugido = self.RUGIDO_CD / 2

    def _pelear(self, dt, objetivo, jugador, sistema):
        if not self.taurus and self.vida < self.vida_max * self.TAURUS_VIDA:
            self.taurus = True
            self.DANO, self.VEL = self.TAURUS_DANO, self.TAURUS_VEL
        self._cd_rugido -= dt
        if self._cd_rugido <= 0 and self._mirar(objetivo.posicion) <= F.OSO_RUGIDO_RADIO:
            self._cd_rugido = self.RUGIDO_CD
            sistema.lanzar_onda(F.RugidoOnda(self.posicion, ralent=self.RUGIDO_RALENT, dano=self.RUGIDO_DANO,
                                             color=(200, 120, 80)))
        super()._pelear(dt, objetivo, jugador, sistema)

    def _dibujar_cuerpo(self, pantalla, px, py, desplazamiento):
        r = self.radio
        centro, frente = pygame.Vector2(px, py), self.dir_mira
        lado = pygame.Vector2(-frente.y, frente.x)
        pygame.draw.circle(pantalla, (112, 72, 48), centro, r)
        pygame.draw.circle(pantalla, (70, 44, 30), centro, r, 2)
        cabeza = centro + frente * (r - 4)
        for s in (-1, 1):
            cuerno = [cabeza + lado * s * 7, cabeza + lado * s * 17 + frente * 2, cabeza + lado * s * 16 + frente * 12]
            pygame.draw.lines(pantalla, (235, 225, 200), False, cuerno, 4)
        pygame.draw.circle(pantalla, (134, 90, 60), cabeza, 10)
        pygame.draw.circle(pantalla, (190, 150, 120), cabeza + frente * 7, 5)
        for s in (-1, 1):
            pygame.draw.circle(pantalla, (255, 40, 30) if self.taurus else (20, 16, 14), cabeza + lado * s * 5 + frente * 2,
                               3 if self.taurus else 2)


# -----------------------------
# MONSTRUOS CON HABILIDADES (espiritus, demonios, dragones y golems)
# -----------------------------
POTENCIA_MAGIAS = 0.4           # parte del daño de cada habilidad: entera mataba de un golpe


def _al_maximo(clase, potenciada=False):
    """Habilidad de un personaje en su nivel maximo, con su daño reducido a POTENCIA_MAGIAS."""
    hab = H.al_maximo(clase, potenciada)
    for campo in ("dano", "dano_base"):
        if hasattr(hab, campo):
            setattr(hab, campo, getattr(hab, campo) * POTENCIA_MAGIAS)
    if hasattr(hab, "danos_ondas"):
        hab.danos_ondas = [d * POTENCIA_MAGIAS for d in hab.danos_ondas]
    return hab


class CuchillaEnemiga(H.CuchillaCortante):
    """Cuchilla de Cortar o Desmantelar de un enemigo: no destruye nada y las rocas la paran."""
    anula_escudo = True
    radio = H.CuchillaCortante.LARGO / 2

    def actualizar(self, dt, limites_mundo):
        min_x, min_y, max_x, max_y = limites_mundo
        self.posicion += self.direccion * self.velocidad
        self.recorrido += self.velocidad
        self._actualizar_hitbox()
        self.activo = ((self.alcance is None or self.recorrido < self.alcance)
                       and min_x < self.posicion.x < max_x and min_y < self.posicion.y < max_y)


class Hechicero(Monstruo):
    """En combate lanza sus MAGIAS {metodo: (recarga, segundos que se para a prepararla)}, la primera
    que tenga lista y a su alcance, y mientras tanto golpea."""
    TIPO_DANO = "magico"
    MAXIMO, REAPARICION = 1, 180.0
    MAGIAS = {}
    ALCANCES = {}                   # px de las que solo lanza de cerca

    def __init__(self, x, y):
        super().__init__(x, y)
        self._recargas = {m: cada / 3 for m, (cada, _) in self.MAGIAS.items()}
        self._preparando = None         # [metodo, segundos que faltan]

    def actualizar(self, dt, jugador, amenazas, sistema):
        for m in self._recargas:
            self._recargas[m] -= dt
        super().actualizar(dt, jugador, amenazas, sistema)

    def _pelear(self, dt, objetivo, jugador, sistema):
        if self._preparando is None:
            d = self._mirar(objetivo.posicion)
            lista = next((m for m, t in self._recargas.items() if t <= 0 and d <= self.ALCANCES.get(m, d)), None)
            if lista is None:
                super()._pelear(dt, objetivo, jugador, sistema)
                return
            self._recargas[lista], preparar = self.MAGIAS[lista]
            self._preparando = [lista, preparar]
        self._mirar(objetivo.posicion)
        self._preparando[1] -= dt
        if self._preparando[1] <= 0:
            magia, self._preparando = self._preparando[0], None
            getattr(self, magia)(sistema)

    def _deambular(self, dt):
        self._preparando = None
        super()._deambular(dt)

    def _durar(self, magia, segundos):
        """La recarga de una magia con duracion empieza cuando se acaba."""
        self._recargas[magia] += segundos
        return segundos


class ConEstrella:
    """Lanza Estrellas Igneas (las suyas no destruyen nada) y lleva sus explosiones."""
    CARGA_ESTRELLA = 4              # segundos de carga de la esfera

    def __init__(self, x, y):
        super().__init__(x, y)
        self.estrella = _al_maximo(H.CargaDeFuego, potenciada=True)
        self.lanzador = types.SimpleNamespace(proyectiles=[], combustible=H.SistemaCombustible())   # de sus explosiones

    def actualizar(self, dt, jugador, amenazas, sistema):
        self.estrella.actualizar_explosiones(dt, self.lanzador, amenazas, [], [], [], [])
        super().actualizar(dt, jugador, amenazas, sistema)

    def estrella_ignea(self, sistema):
        self._lanzar_esfera(sistema, self.estrella, self.CARGA_ESTRELLA)

    def dibujar_efectos(self, pantalla, desplazamiento):
        self.estrella.dibujar_suelo(pantalla, desplazamiento)
        self.estrella.dibujar_explosiones(pantalla, desplazamiento)


# -----------------------------
# ESPIRITUS ELEMENTALES
# -----------------------------
class Espiritu(Hechicero):
    """Neutral."""
    NIVEL, VIDA, DANO, VEL, EMPUJE, RADIO, MASA = 12, 90, 12, 50.0, 20, 15, 30.0
    XP, MONEDAS = 50.0, (1.0, 40, 40)
    HOSTIL = False
    COLOR = (255, 255, 255)

    def __init__(self, x, y):
        super().__init__(x, y)
        self.ondas = []                 # sus Ondas Sonoras

    def actualizar(self, dt, jugador, amenazas, sistema):
        for onda in self.ondas:
            onda.actualizar(dt, amenazas)
        self.ondas = [o for o in self.ondas if o.activa]
        super().actualizar(dt, jugador, amenazas, sistema)

    def onda_sonora(self, sistema):
        self.ondas.append(H.EmisionSonora(_al_maximo(H.OndaSonora), self.posicion, self.en_agua))

    def dibujar_efectos(self, pantalla, desplazamiento):
        for onda in self.ondas:
            for anillo in onda.anillos:
                anillo.dibujar(pantalla, desplazamiento)

    def _dibujar_cuerpo(self, pantalla, px, py, desplazamiento):
        r, t = self.radio, pygame.time.get_ticks() / 1000
        oscuro = tuple(c * 3 // 5 for c in self.COLOR)
        claro = tuple((c + 510) // 3 for c in self.COLOR)
        py += round(math.sin(t * 2.5) * 2)
        for i in range(4):                                                      # particulas que lo rodean
            p = pygame.Vector2(r + 6, 0).rotate(t * 80 + i * 90)
            pygame.draw.circle(pantalla, self.COLOR, (px + p.x, py + p.y * 0.6), 3)
        pygame.draw.polygon(pantalla, oscuro, [(px - r + 2, py + 2), (px + r - 2, py + 2), (px, py + r + 9)])
        pygame.draw.circle(pantalla, oscuro, (px, py), r)
        pygame.draw.circle(pantalla, self.COLOR, (px, py - 1), r - 2)
        pygame.draw.circle(pantalla, claro, (px, py - 3), r // 2)
        for dx in (-4, 4):
            pygame.draw.circle(pantalla, (25, 25, 35), (px + dx + round(self.dir_mira.x * 3), py - 2), 2)
        if self._preparando is not None:
            pygame.draw.circle(pantalla, claro, (px, py), r + 4 + round(self._preparando[1] * 12), 2)


class EspirituFuego(ConEstrella, Espiritu):
    """Carga de Fuego, Estrella Ignea y Paso 0."""
    ESCUDO = ESCUDO_MAGICO = 15
    ZONA = "bosque elfico"
    CARGA = 2                           # segundos de carga de la esfera
    MAGIAS = {"estrella_ignea": (30.0, ConEstrella.CARGA_ESTRELLA), "carga_de_fuego": (10.0, CARGA), "paso_0": (15.0, 0.0)}
    COLOR = (255, 125, 45)

    def __init__(self, x, y):
        super().__init__(x, y)
        self._t_invisible = 0.0

    @property
    def invisible(self):
        return self._t_invisible > 0

    def actualizar(self, dt, jugador, amenazas, sistema):
        self._t_invisible -= dt
        super().actualizar(dt, jugador, amenazas, sistema)

    def _golpear(self, objetivo):
        self._t_invisible = 0.0         # atacar cancela Paso 0
        return super()._golpear(objetivo)

    def carga_de_fuego(self, sistema):
        self._t_invisible = 0.0
        self._lanzar_esfera(sistema, _al_maximo(H.CargaDeFuego), self.CARGA)

    def estrella_ignea(self, sistema):
        self._t_invisible = 0.0
        super().estrella_ignea(sistema)

    def paso_0(self, sistema):
        self._t_invisible = self._durar("paso_0", _al_maximo(H.Paso0).duracion_activa)


class EspirituViento(Espiritu):
    """Cortar, tres cuchillas de Desmantelar hacia delante y Destello."""
    DANO, VEL = 10, 100.0
    ESCUDO = ESCUDO_MAGICO = 10
    ZONA = "bosque elfico"
    MAGIAS = {"desmantelar": (30.0, 0.8), "cortar": (10.0, 0.5), "destello": (15.0, 0.0)}
    ABANICO = (-18, 0, 18)              # grados de las tres cuchillas
    COLOR = (170, 235, 205)

    def __init__(self, x, y):
        super().__init__(x, y)
        self._t_destello = 0.0

    def actualizar(self, dt, jugador, amenazas, sistema):
        if self._t_destello > 0:
            self._t_destello -= dt
            if self._t_destello <= 0:
                self.VEL = type(self).VEL
        super().actualizar(dt, jugador, amenazas, sistema)

    def _lanzar_cuchillas(self, sistema, hab, giros, alcance=None):
        for giro in giros:
            d = self.dir_mira.rotate(giro)
            sistema.disparar(self, CuchillaEnemiga(self.posicion.x, self.posicion.y, d.x, d.y, hab.velocidad_cuchilla,
                                                   hab.dano, False, self.radio, alcance=alcance, roja=alcance is not None))

    def cortar(self, sistema):
        self._lanzar_cuchillas(sistema, _al_maximo(H.Cortar), (0,))

    def desmantelar(self, sistema):
        self._lanzar_cuchillas(sistema, _al_maximo(H.Cortar, potenciada=True), self.ABANICO, H.Cortar.DESMANTELAR_ALCANCE)

    def destello(self, sistema):
        hab = _al_maximo(H.Destello)
        self._t_destello = self._durar("destello", hab.duracion_activa)
        self.VEL = type(self).VEL * (1 + hab.porcentaje_buff)


class EspirituAgua(Espiritu):
    """Onda Sonora. No sale de su lago."""
    VIDA, ESCUDO, ESCUDO_MAGICO = 110, 10, 30
    MAGIAS = {"onda_sonora": (10.0, 0.5)}
    COLOR = (75, 150, 240)
    en_agua = True

    def __init__(self, x, y, lago=None):
        super().__init__(x, y)
        self.lago = lago

    def _ir_hacia(self, punto, dt, vel):
        antes = pygame.Vector2(self.posicion)
        super()._ir_hacia(punto, dt, vel)
        if self.lago is not None and self.lago.contiene(antes) and not self.lago.contiene(self.posicion):
            self.posicion.update(antes)


class EspirituTierra(Espiritu):
    """Reforzamiento Magico, Onda Sonora y Burst de Fuerza."""
    ESCUDO = ESCUDO_MAGICO = 20
    CAMPO = 30.0                        # daño que absorbe su Reforzamiento Magico
    ZONA = "rocas enanas"
    MAGIAS = {"burst_de_fuerza": (30.0, 0.0), "onda_sonora": (15.0, 0.5), "reforzamiento": (10.0, 0.0)}
    COLOR = (165, 125, 80)

    def __init__(self, x, y):
        super().__init__(x, y)
        self.campo = 0.0                # daño que aun absorbe el Reforzamiento Magico
        self._t_campo = 0.0
        self._t_burst = 0.0

    def actualizar(self, dt, jugador, amenazas, sistema):
        self._t_campo -= dt
        if self._t_campo <= 0:
            self.campo = 0.0
        if self._t_burst > 0:
            self._t_burst -= dt
            if self._t_burst <= 0:
                self.DANO = type(self).DANO
        super().actualizar(dt, jugador, amenazas, sistema)

    def recibir_dano(self, cantidad, tipo_dano="fisico", direccion_empuje=None):
        absorbido = min(self.campo, max(0.0, float(cantidad)))
        self.campo -= absorbido
        return round(absorbido + super().recibir_dano(cantidad - absorbido, tipo_dano, direccion_empuje), 2)

    def reforzamiento(self, sistema):
        hab = _al_maximo(H.ReforzamientoMagico)
        self.campo, self._t_campo = self.CAMPO, self._durar("reforzamiento", hab.duracion_activa)

    def burst_de_fuerza(self, sistema):
        hab = _al_maximo(H.BurstDeFuerza)
        self._t_burst = self._durar("burst_de_fuerza", hab.duracion_activa)
        self.DANO = round(type(self).DANO * (1 + hab.porcentaje_buff), 2)

    def _dibujar_cuerpo(self, pantalla, px, py, desplazamiento):
        super()._dibujar_cuerpo(pantalla, px, py, desplazamiento)
        if self.campo > 0:
            pygame.draw.circle(pantalla, H.ReforzamientoMagico.COLOR_CAMPO, (px, py), self.radio + 9, 2)


# -----------------------------
# GOLPES EN AREA ANUNCIADOS
# -----------------------------
class Impacto:
    """Un circulo rojo avisa 'retraso' s y despues daña a todos los que sigan dentro. 'danos' son
    pares (tipo, cantidad). Con 'cancelable' no llega a golpear si antes muere su autor."""
    ESTALLIDO = 0.35                # s que se ve el golpe

    def __init__(self, autor, radio, retraso, danos, cancelable=False, meteoro=False):
        self.autor = autor
        self.centro = pygame.Vector2(autor.posicion)
        self.radio, self.retraso, self.danos = radio, retraso, danos
        self.cancelable, self.meteoro = cancelable, meteoro
        self.restante = retraso
        self.activo = True

    def actualizar(self, dt, objetivos):
        antes, self.restante = self.restante, self.restante - dt
        if antes > 0 and self.cancelable and not self.autor.vivo:
            self.activo = False
        elif antes > 0 >= self.restante:
            for o in objetivos:
                if (o.posicion - self.centro).length() <= self.radio + getattr(o, "radio", 10):
                    marcar_agresor(o, self.autor)
                    for tipo, dano in self.danos:
                        o.recibir_dano(dano, tipo, o.posicion - self.centro)
        elif self.restante <= -self.ESTALLIDO:
            self.activo = False

    def dibujar(self, pantalla, desplazamiento):
        r = self.radio
        sup = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        if self.restante > 0:
            pygame.draw.circle(sup, (220, 40, 30, 45), (r, r), r)
            pygame.draw.circle(sup, (235, 60, 40, 90), (r, r), round(r * (1 - self.restante / self.retraso)))
            pygame.draw.circle(sup, (255, 80, 60, 220), (r, r), r, 3)
        else:
            pygame.draw.circle(sup, (255, 170, 80, round(200 * max(0.0, 1 + self.restante / self.ESTALLIDO))), (r, r), r)
        px, py = round(self.centro.x - desplazamiento[0]), round(self.centro.y - desplazamiento[1])
        pantalla.blit(sup, (px - r, py - r))
        if self.meteoro and self.restante > 0:
            roca = (px + round(self.restante * 70), py - round(self.restante * 160))
            pygame.draw.circle(pantalla, (255, 140, 50), roca, 30)
            pygame.draw.circle(pantalla, (95, 70, 60), roca, 24)


# -----------------------------
# DEMONIOS
# -----------------------------
class PalabrasDemonio(H.OndaSonora):
    """Palabras Malditas de un demonio: todas menos Muere, con PARTE de su efecto."""
    PARTE = 0.5
    gratis = False                  # sin pagar vida por pronunciarlas

    def valor_palabra(self, palabra):
        return round(super().valor_palabra(palabra) * self.PARTE, 2)

    def cobrar_vida(self, jugador, palabra):
        if not self.gratis:
            super().cobrar_vida(jugador, palabra)


class DemonioBajo(Hechicero):
    """Palabras Malditas y regeneracion."""
    NIVEL, VIDA, DANO, VEL, EMPUJE, RADIO, MASA = 30, 160, 15, 100.0, 30, 17, 45.0
    ESCUDO = ESCUDO_MAGICO = 15
    XP, MONEDAS = 100.0, (1.0, 60, 60)
    ZONA = "lejos"
    DETECCION, PIERDE, PASEO = 320.0, 900.0, 200.0
    MAGIAS = {"palabra": (8.0, 0.8)}        # cada palabra tiene ademas su propia recarga
    ALCANCES = {"palabra": 400}
    REGENERACION = 1.0              # vida por segundo
    PALABRAS_GRATIS = False
    COLOR = (150, 40, 45)

    def __init__(self, x, y):
        super().__init__(x, y)
        self.palabras = _al_maximo(PalabrasDemonio, potenciada=True)
        self.palabras.gratis = self.PALABRAS_GRATIS

    def actualizar(self, dt, jugador, amenazas, sistema):
        if self.vida > 0:
            self.vida = min(self.vida_max, self.vida + self.REGENERACION * dt)
        self.palabras.actualizar_ondas(dt, amenazas)
        super().actualizar(dt, jugador, amenazas, sistema)

    def palabra(self, sistema):
        elegida = random.choice([p for p in self.palabras.PALABRAS if p["clave"] != "muere"])
        self._recargas["palabra"] = max(self._recargas["palabra"], elegida["recarga"])
        self.palabras.emisiones.append(H.EmisionSonora(self.palabras, self.posicion, self.en_agua, elegida, self))
        self.palabras.cobrar_vida(self, elegida)

    def dibujar_efectos(self, pantalla, desplazamiento):
        self.palabras.dibujar_ondas(pantalla, desplazamiento)

    def _dibujar_cuerpo(self, pantalla, px, py, desplazamiento):
        r, centro, frente = self.radio, pygame.Vector2(px, py), self.dir_mira
        lado = pygame.Vector2(-frente.y, frente.x)
        oscuro = tuple(c // 2 for c in self.COLOR)
        for s in (-1, 1):                                                       # alas y cuernos
            ala = centro + lado * s * (r - 3)
            pygame.draw.polygon(pantalla, oscuro, [ala, ala + lado * s * 16 - frente * 4, ala + lado * s * 10 - frente * 14,
                                                   ala - frente * 10])
            cuerno = centro + frente * (r - 6) + lado * s * 7
            pygame.draw.lines(pantalla, (230, 215, 190), False, [cuerno, cuerno + lado * s * 5 + frente * 5,
                                                                 cuerno + lado * s * 2 + frente * 13], 3)
        pygame.draw.circle(pantalla, self.COLOR, centro, r)
        pygame.draw.circle(pantalla, oscuro, centro, r, 2)
        for s in (-1, 1):
            pygame.draw.circle(pantalla, (255, 220, 70), centro + frente * 7 + lado * s * 5, 3)
        if self._preparando is not None:
            pygame.draw.circle(pantalla, H.OndaSonora.COLOR_PALABRAS, centro, r + 4 + round(self._preparando[1] * 12), 2)


class DemonioSuperior(DemonioBajo):
    """Dagas del tirano con corrosion, Palabras Malditas gratis, Espectro (casi no se le ve, pero se
    le puede golpear) y Maldad, que debilita a quien tenga cerca (Personaje.actualizar_maldad)."""
    NIVEL, VIDA, DANO, VEL, EMPUJE, RADIO, MASA = 35, 190, 15, 150.0, 30, 19, 60.0
    ESCUDO = ESCUDO_MAGICO = 20
    XP, MONEDAS = 200.0, (1.0, 150, 150)
    MAGIAS = {"espectro": (16.0, 0.0), "palabra": (8.0, 0.8)}
    REGEN_ESCUDOS = 1.0
    PALABRAS_GRATIS = True
    MALDAD_RADIO, MALDAD_MATA = 300, 0.05       # px y parte de la vida maxima por debajo de la que aniquila
    CORROSION_CD, CORROSION = 5.0, (0.30, 10.0)     # tope y segundos
    OPACIDAD_ESPECTRO = 45                      # de 255
    COLOR = (70, 25, 85)
    angulo = MonstruoArmado.angulo

    def __init__(self, x, y):
        super().__init__(x, y)
        self.arma = T.crear_herramienta("Dagas del tirano")
        self.arma.activa = True
        self._t_espectro = 0.0
        self._emboscado = True          # ya dio el primer golpe de este Espectro
        self._cd_corrosion = 0.0
        self.dano_normal = self.DANO

    @property
    def apuntable(self):
        return self.vivo and self._t_espectro <= 0

    def actualizar(self, dt, jugador, amenazas, sistema):
        self._t_espectro -= dt
        self._cd_corrosion -= dt
        self.escudo = min(self.ESCUDO, self.escudo + self.REGEN_ESCUDOS * dt)
        if self.anulacion_escudo_magico <= 0:
            self.escudo_magico = min(self.ESCUDO_MAGICO, self.escudo_magico + self.REGEN_ESCUDOS * dt)
        for o in amenazas:
            if hasattr(o, "en_maldad") and (o.posicion - self.posicion).length() <= self.MALDAD_RADIO:
                o.en_maldad = True
                if o.vida < o.vida_max * self.MALDAD_MATA:
                    marcar_agresor(o, self)
                    o.vida = 0
        super().actualizar(dt, jugador, amenazas, sistema)
        self.arma.actualizar(dt, self)

    def espectro(self, sistema):
        self._t_espectro = self._durar("espectro", _al_maximo(H.Paso0, potenciada=True).duracion_activa)
        self._emboscado = False

    def _golpear(self, objetivo):
        self.arma.atacar(self)
        emboscada = self._t_espectro > 0 and not self._emboscado
        self.DANO = self.dano_normal * (2 if emboscada else 1)       # Emboscada: +100 %
        entra = super()._golpear(objetivo)
        if entra:
            self._emboscado = True
            if self._cd_corrosion <= 0:
                self._cd_corrosion = self.CORROSION_CD
                H.aplicar_corrosion(objetivo, *self.CORROSION)
        return entra

    def dibujar_efectos(self, pantalla, desplazamiento):
        r = self.MALDAD_RADIO
        aura = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(aura, (60, 0, 80, 40), (r, r), r)
        pygame.draw.circle(aura, (140, 40, 170, 130), (r, r), r, 2)
        pantalla.blit(aura, (round(self.posicion.x - desplazamiento[0]) - r, round(self.posicion.y - desplazamiento[1]) - r))
        super().dibujar_efectos(pantalla, desplazamiento)

    def dibujar(self, pantalla, desplazamiento):
        if self._t_espectro <= 0:
            super().dibujar(pantalla, desplazamiento)
            return
        lado = self.radio * 6
        silueta = pygame.Surface((lado, lado), pygame.SRCALPHA)
        esquina = self.posicion - pygame.Vector2(lado / 2, lado / 2)
        self._dibujar_cuerpo(silueta, lado // 2, lado // 2, esquina)
        silueta.set_alpha(self.OPACIDAD_ESPECTRO)
        pantalla.blit(silueta, (round(esquina.x - desplazamiento[0]), round(esquina.y - desplazamiento[1])))

    def _dibujar_cuerpo(self, pantalla, px, py, desplazamiento):
        super()._dibujar_cuerpo(pantalla, px, py, desplazamiento)
        self.arma.dibujar(pantalla, self, desplazamiento)


class DemonioCorrupto(DemonioSuperior):
    """La mitad del jugador que se llevo la corrupcion de Darkness: FACTOR veces sus estadisticas. Lo
    persigue siempre, aunque sea invisible. Ver SistemaMonstruos.actualizar_corrupcion."""
    FACTOR = 2
    GOLPE_CD = 1.4
    TOPE_GOLPE = 0.06               # parte de su vida que le quita un golpe como mucho (Darkness lo mataba de dos)
    PIERDE = 900.0                  # px a los que vuelve a aparecer junto al jugador
    SALIDA = 120                    # px del jugador a los que aparece
    COLOR = (110, 10, 25)

    def __init__(self, jugador):
        self.jugador = jugador
        self.mitad = jugador.estadisticas_base()
        valor = {nombre: v * self.FACTOR for nombre, v in self.mitad.items()}
        self.VIDA, self.DANO, self.VEL = valor["vida_max"], valor["fuerza_base"], valor["velocidad_base"] * 60
        self.ESCUDO, self.ESCUDO_MAGICO = valor["escudo_max_base"], valor["escudo_magico_max_base"]
        super().__init__(*jugador.posicion)
        self.arma = T.crear_herramienta("Darkness")
        self.arma.activa = True
        self.acercarse()

    def acercarse(self):
        self.posicion = self.jugador.posicion + pygame.Vector2(self.SALIDA, 0).rotate(random.uniform(0, 360))

    def _buscar_objetivo(self, amenazas):
        return self.jugador

    def _fuera_del_jardin(self):
        """La casa no protege de el."""

    def recibir_dano(self, cantidad, tipo_dano="fisico", direccion_empuje=None):
        return super().recibir_dano(min(cantidad, self.vida_max * self.TOPE_GOLPE), tipo_dano, direccion_empuje)


# -----------------------------
# DRAGON
# -----------------------------
class OndaRepulsora(F.RugidoOnda):
    """Ademas del daño, empuja hacia fuera."""
    EMPUJE = 40

    def actualizar(self, dt, jugador):
        antes = self._golpeo
        super().actualizar(dt, jugador)
        if self._golpeo and not antes:
            jugador.aplicar_empuje(jugador.posicion - self.centro, self.EMPUJE)


class Dragon(ConEstrella, Hechicero):
    """Aliento de fuego (Estrella Ignea), Rugido ancestral y Alas de dragon. Sus escamas le dan escudo y
    al morir explota (Cataclismo)."""
    NIVEL, VIDA, DANO, VEL, EMPUJE, RADIO, MASA = 30, 130, 13, 120.0, 40, 26, 120.0
    ESCUDO = ESCUDO_MAGICO = 15
    CARGA_ESTRELLA = 2
    XP, MONEDAS = 150.0, (1.0, 100, 100)
    ZONA = "montaña"
    DETECCION, PIERDE, PASEO, ALCANCE = 340.0, 900.0, 200.0, 10
    MAGIAS = {"rugido": (10.0, 0.3), "alas": (12.0, 0.3), "estrella_ignea": (5.0, 1.0)}
    ALCANCES = {"rugido": F.OSO_RUGIDO_RADIO, "alas": F.OSO_RUGIDO_RADIO}
    RUGIDO_RALENT, ALAS_DANO = 0.50, 8
    ESCAMAS_CD, ESCAMAS_MAX = 10.0, 2       # cada cuanto suma su escudo base y cuantas veces ese escudo puede tener
    CATACLISMO = (200, 1.5, (("magico", 50),))      # radio, aviso y daño

    def __init__(self, x, y):
        super().__init__(x, y)
        self._t_escamas = 0.0

    def _pelear(self, dt, objetivo, jugador, sistema):
        self._t_escamas += dt
        if self._t_escamas >= self.ESCAMAS_CD:
            self._t_escamas = 0.0
            self.escudo = min(self.ESCUDO * self.ESCAMAS_MAX, self.escudo + self.ESCUDO)
            if self.anulacion_escudo_magico <= 0:
                self.escudo_magico = min(self.ESCUDO_MAGICO * self.ESCAMAS_MAX, self.escudo_magico + self.ESCUDO_MAGICO)
        super()._pelear(dt, objetivo, jugador, sistema)

    def rugido(self, sistema):
        sistema.lanzar_onda(F.RugidoOnda(self.posicion, ralent=self.RUGIDO_RALENT, dano=0, color=(245, 245, 255)))

    def alas(self, sistema):
        sistema.lanzar_onda(OndaRepulsora(self.posicion, ralent=0.0, dano=self.ALAS_DANO, color=(230, 50, 40)))

    def al_morir(self, sistema):
        sistema.impactos.append(Impacto(self, *self.CATACLISMO))

    def _dibujar_cuerpo(self, pantalla, px, py, desplazamiento):
        r, centro, frente = self.radio, pygame.Vector2(px, py), self.dir_mira
        lado = pygame.Vector2(-frente.y, frente.x)
        rojo, oscuro = (185, 50, 40), (110, 28, 26)
        bate = math.sin(pygame.time.get_ticks() / 160) * 6
        pygame.draw.line(pantalla, oscuro, centro - frente * (r - 6), centro - frente * (r + 24), 8)        # cola
        for s in (-1, 1):
            hombro = centro + lado * s * (r - 10)
            pygame.draw.polygon(pantalla, oscuro, [hombro + frente * 8, hombro + lado * s * (34 + bate) + frente * 4,
                                                   hombro + lado * s * (26 + bate) - frente * 16, hombro - frente * 14])
        pygame.draw.circle(pantalla, rojo, centro, r - 4)
        pygame.draw.circle(pantalla, oscuro, centro, r - 4, 2)
        for i in range(3):                                                      # escamas del lomo
            pygame.draw.circle(pantalla, (235, 150, 60), centro - frente * (i * 8 - 4), 3)
        cabeza = centro + frente * (r + 2)
        for s in (-1, 1):
            pygame.draw.line(pantalla, (235, 220, 190), cabeza + lado * s * 6, cabeza + lado * s * 10 - frente * 12, 3)
        pygame.draw.circle(pantalla, rojo, cabeza, 11)
        pygame.draw.circle(pantalla, oscuro, cabeza + frente * 8, 6)
        for s in (-1, 1):
            pygame.draw.circle(pantalla, (255, 225, 80), cabeza + lado * s * 5 + frente * 2, 2)
        if self._preparando is not None:
            pygame.draw.circle(pantalla, (255, 170, 60), cabeza + frente * 14, 5)


# -----------------------------
# GOLEM DEL INFINITO
# -----------------------------
class Golem(Hechicero):
    """Puño tectonico, Fortaleza petrea, Nucleo regenerativo y, casi muerto, Juicio terrenal (un meteoro)."""
    NIVEL, VIDA, DANO, VEL, EMPUJE, RADIO, MASA = 30, 130, 18, 50.0, 20, 26, 200.0
    ESCUDO = ESCUDO_MAGICO = 30
    XP, MONEDAS = 100.0, (1.0, 60, 60)
    ZONA = "montaña"
    DETECCION, PIERDE, PASEO, ALCANCE = 280.0, 800.0, 120.0, 10
    MAGIAS = {"nucleo": (40.0, 0.0), "fortaleza": (30.0, 0.0), "puno": (10.0, 0.0)}
    ALCANCES = {"puno": 150}
    PUNO = (150, 2.0, (("fisico", 35),))            # radio, aviso y daño
    FORTALEZA_DURACION, FORTALEZA_FACTOR = 30.0, 2
    NUCLEO_DURACION, NUCLEO_FACTOR, NUCLEO_CURA = 5.0, 4, 4.0
    JUICIO_VIDA = 0.10
    JUICIO = (200, 5.0, (("fisico", 60), ("magico", 60)))
    GRANITO_DURACION, GRANITO = 60.0, 0.20          # al empezar cada pelea
    RESISTENCIA_MAGICA = 0.30
    COLOSO = 0.30                                   # daño extra con la mitad de la vida o menos

    def __init__(self, x, y):
        super().__init__(x, y)
        self._quieto = 0.0
        self._t_fortaleza = self._t_nucleo = 0.0
        self._t_granito = self.GRANITO_DURACION
        self._juicio = False            # ya lo invoco en esta pelea

    def actualizar(self, dt, jugador, amenazas, sistema):
        self._acortar_estados(dt)
        if self._t_fortaleza > 0:
            self._t_fortaleza -= dt
            if self._t_fortaleza <= 0:
                self._quitar_defensas(self.FORTALEZA_FACTOR)
        if self._t_nucleo > 0:
            self._t_nucleo -= dt
            if self.vida > 0:
                self.vida = min(self.vida_max, self.vida + self.NUCLEO_CURA * dt)
            if self._t_nucleo <= 0:
                self._quitar_defensas(self.NUCLEO_FACTOR)
        herido = min(1.0, 2 * (1 - self.vida / self.vida_max))
        self.DANO = round(type(self).DANO * (1 + self.COLOSO * herido), 2)
        super().actualizar(dt, jugador, amenazas, sistema)

    def _acortar_estados(self, dt):
        """Gigante indomable: estos estados le duran la mitad."""
        for efecto in (self.quemadura, self.veneno, self.corrosion):
            if efecto is not None:
                efecto.restante -= dt
        if self.veneno is not None:             # sin el daño del tiempo que se ahorra
            self.veneno.total = max(self.veneno.aplicado, self.veneno.total - self.veneno.por_segundo * dt)
        for reloj in ("tiempo_ralentizacion", "anulacion_escudo_magico"):
            if getattr(self, reloj) > dt:
                setattr(self, reloj, getattr(self, reloj) - dt)

    def recibir_dano(self, cantidad, tipo_dano="fisico", direccion_empuje=None):
        if self._t_granito > 0:
            cantidad *= 1 - self.GRANITO
        if tipo_dano == "magico":
            cantidad *= 1 - self.RESISTENCIA_MAGICA
        return super().recibir_dano(cantidad, tipo_dano, direccion_empuje)

    def _pelear(self, dt, objetivo, jugador, sistema):
        self._t_granito -= dt
        self._quieto -= dt
        if not self._juicio and self.vida < self.vida_max * self.JUICIO_VIDA:
            self._juicio = True
            sistema.impactos.append(Impacto(self, *self.JUICIO, meteoro=True))
        if self._quieto <= 0:
            super()._pelear(dt, objetivo, jugador, sistema)

    def _deambular(self, dt):
        self._t_granito, self._juicio = self.GRANITO_DURACION, False
        super()._deambular(dt)

    def _poner_defensas(self, factor, minimo=0):
        self.ESCUDO, self.ESCUDO_MAGICO = self.ESCUDO * factor, self.ESCUDO_MAGICO * factor
        self.escudo = max(minimo, self.escudo * factor)
        self.escudo_magico = max(minimo, self.escudo_magico * factor)

    def _quitar_defensas(self, factor):
        self.ESCUDO, self.ESCUDO_MAGICO = self.ESCUDO // factor, self.ESCUDO_MAGICO // factor
        self.escudo, self.escudo_magico = min(self.escudo, self.ESCUDO), min(self.escudo_magico, self.ESCUDO_MAGICO)

    def puno(self, sistema):
        self._quieto = self.PUNO[1]
        sistema.impactos.append(Impacto(self, *self.PUNO, cancelable=True))

    def fortaleza(self, sistema):
        self._t_fortaleza = self._durar("fortaleza", self.FORTALEZA_DURACION)
        self._poner_defensas(self.FORTALEZA_FACTOR, type(self).ESCUDO)

    def nucleo(self, sistema):
        self._quieto = self._t_nucleo = self._durar("nucleo", self.NUCLEO_DURACION)
        self._poner_defensas(self.NUCLEO_FACTOR)

    def _dibujar_cuerpo(self, pantalla, px, py, desplazamiento):
        r, centro, frente = self.radio, pygame.Vector2(px, py), self.dir_mira
        lado = pygame.Vector2(-frente.y, frente.x)
        piedra, oscuro = (128, 126, 132), (78, 76, 84)
        for s in (-1, 1):                                                       # puños
            pygame.draw.circle(pantalla, oscuro, centro + lado * s * (r + 3) + frente * 8, 11)
            pygame.draw.circle(pantalla, piedra, centro + lado * s * (r + 3) + frente * 8, 9)
        puntos = [centro + pygame.Vector2(r if i % 2 else r - 4, 0).rotate(i * 45 + 22) for i in range(8)]
        pygame.draw.polygon(pantalla, piedra, puntos)
        pygame.draw.polygon(pantalla, (165, 150, 120) if self._t_fortaleza > 0 else oscuro, puntos, 4 if self._t_fortaleza > 0 else 2)
        nucleo = (120, 255, 190) if self._t_nucleo > 0 else (90, 170, 255)
        pygame.draw.circle(pantalla, nucleo, centro, 10 if self._t_nucleo > 0 else 6)
        for s in (-1, 1):
            pygame.draw.circle(pantalla, nucleo, centro + frente * (r - 9) + lado * s * 7, 3)


# -----------------------------
# NOCTURNOS (07/12/2026, Notas futuras): solo de noche; salen todos al anochecer y desaparecen
# al amanecer (los que mueres no vuelven hasta la noche siguiente)
# -----------------------------
def es_humano(objetivo):
    """El jugador o un NPC humano (no sus invocaciones ni las otras razas)."""
    return isinstance(objetivo, Personaje) and FC.raza_de(objetivo) == FC.HUMANOS


class SlimeUmbrio(Monstruo):
    """Slime oscuro de ojos rojos; no se divide. Si lo matas tu (o tus invocaciones) te deja
    Penumbra PENUMBRA s: la noche te oscurece el doble y tu anillo luminoso alumbra la mitad
    (iluminacion.py)."""
    NIVEL, VIDA, DANO, TIPO_DANO, VEL, EMPUJE, RADIO, MASA = 1, 40, 20, "magico", 40.0, 20, 14, 20.0
    XP, MONEDAS = 3.5, (1.0, 5, 5)
    MAXIMO, NOCTURNO = 40, True
    INMUNE_VENENO = True            # los nocturnos no se envenenan (08/12/2026)
    DETECCION, PIERDE, GOLPE_CD = 250.0, 400.0, 1.0
    PENUMBRA = 10.0                 # s del efecto sobre quien lo mata
    COLOR = (54, 40, 72)
    COLOR_OJOS = (230, 40, 45)

    def _dibujar_cuerpo(self, pantalla, px, py, desplazamiento):
        r = self.radio
        pulso = round(math.sin(pygame.time.get_ticks() / 250 + id(self) % 7) * r * 0.12)
        cuerpo = pygame.Rect(px - r - pulso, py - r + pulso, (r + pulso) * 2, r * 2 - pulso)
        pygame.draw.ellipse(pantalla, self.COLOR, cuerpo)
        pygame.draw.ellipse(pantalla, (20, 14, 28), cuerpo, 1)
        pygame.draw.circle(pantalla, (98, 84, 120), (px - r // 3, py - r // 2), max(1, r // 5))
        lado = round(self.dir_mira.x * r * 0.3)
        for dx in (-r // 3, r // 3):
            pygame.draw.circle(pantalla, self.COLOR_OJOS, (px + dx + lado, py + 1), max(1, r // 6))


class OndaTerror(RugidoOnda):
    """Terror del espiritu maligno: los humanos que alcanza huyen de el 'duracion' s (no daña ni
    frena). La lleva SistemaMonstruos (terrores), asi sigue aunque su autor se aleje."""

    def __init__(self, autor, radio, vel, duracion):
        super().__init__(autor.posicion, radio, vel, 0.0, 0.0, 0, color=(190, 210, 255))
        self.autor = autor
        self.duracion = duracion
        self._alcanzados = set()

    def actualizar(self, dt, objetivos):
        self.radio += self.vel * dt
        for o in objetivos:
            if id(o) not in self._alcanzados and (o.posicion - self.centro).length() <= self.radio + getattr(o, "radio", 10):
                self._alcanzados.add(id(o))
                H.aplicar_huida(o, self.duracion, self.autor)
        if self.radio >= self.radio_max:
            self.activa = False


class EspirituMaligno(Monstruo):
    """Espectro blanco y azul. Solo ataca a los humanos; los lobos (tambien los invocados) no
    pueden atacarlo. Pasea a VEL y, si su objetivo se aleja HUIDA_PARA_PERSEGUIR s seguidos, lo
    persigue a VEL_PERSECUCION. Tras GOLPES_SEGUIDOS golpes se vuelve invisible INVISIBLE s: te
    sigue sin atacar y se cura CURA_INVISIBLE por segundo. Terror cada TERROR_CD s. Por debajo de
    ESCAPE_VIDA lanza Terror y reaparece lejos con toda la vida (siempre)."""
    NIVEL, VIDA, DANO, TIPO_DANO, VEL, EMPUJE, RADIO, MASA = 1, 60, 20, "magico", 30.0, 20, 15, 30.0
    ESCUDO_MAGICO = 20
    XP, MONEDAS = 10.0, (1.0, 10, 10)
    MAXIMO, NOCTURNO = 40, True
    INMUNE_VENENO = True
    INMUNE_A_LOBOS = True           # EntidadInvocada.puede_atacar
    DETECCION, PIERDE, GOLPE_CD = 200.0, 400.0, 1.0
    VEL_PERSECUCION, HUIDA_PARA_PERSEGUIR = 80.0, 2.0
    GOLPES_SEGUIDOS, INVISIBLE, CURA_INVISIBLE = 3, 6.0, 1.0
    TERROR_CD, TERROR_DURACION, TERROR_RADIO, TERROR_VEL = 12.0, 2.0, 120.0, 300.0
    ESCAPE_VIDA, ESCAPE_DISTANCIA = 0.10, 1500      # parte de la vida y px del jugador a los que reaparece
    COLOR = (225, 232, 255)
    COLOR_BORDE = (120, 150, 225)

    def __init__(self, x, y):
        super().__init__(x, y)
        self._golpes = 0
        self._t_invisible = 0.0
        self._cd_terror = self.TERROR_CD / 2
        self._t_alejandose = 0.0
        self._persigue = False
        self._dist_previa = None

    @property
    def invisible(self):
        return self._t_invisible > 0

    def actualizar(self, dt, jugador, amenazas, sistema):
        if self._t_invisible > 0:
            self._t_invisible -= dt
            self.vida = min(self.vida_max, self.vida + self.CURA_INVISIBLE * dt)
        self._cd_terror -= dt
        if self.vivo and self.vida < self.vida_max * self.ESCAPE_VIDA:
            self._escapar(jugador, sistema)
        super().actualizar(dt, jugador, [o for o in amenazas if es_humano(o)], sistema)

    def _terror(self, sistema):
        self._cd_terror = self.TERROR_CD
        sistema.lanzar_terror(OndaTerror(self, self.TERROR_RADIO, self.TERROR_VEL, self.TERROR_DURACION))

    def _escapar(self, jugador, sistema):
        """Terror donde esta y reaparece lejos del jugador con la vida y los escudos llenos."""
        self._terror(sistema)
        lejos = pygame.Rect(0, 0, self.ESCAPE_DISTANCIA * 2, self.ESCAPE_DISTANCIA * 2)
        lejos.center = (round(jugador.posicion.x), round(jugador.posicion.y))
        p = sistema.fauna._punto_mundo(lejos)
        self.posicion.update(p)
        self.casa.update(p)
        self.destino.update(p)
        self.vida = self.vida_max
        self.escudo_magico = self.escudo_magico_max
        self.alertado = self._persigue = False
        self._golpes, self._t_invisible, self._dist_previa = 0, 0.0, None

    def _pelear(self, dt, objetivo, jugador, sistema):
        d = self._mirar(objetivo.posicion)
        if self._dist_previa is not None and d > self._dist_previa:
            self._t_alejandose += dt
        else:
            self._t_alejandose = 0.0
        self._dist_previa = d
        if self._t_alejandose >= self.HUIDA_PARA_PERSEGUIR:
            self._persigue = True
        if self._cd_terror <= 0 and d <= self.TERROR_RADIO:
            self._terror(sistema)
        if d > self.radio + getattr(objetivo, "radio", 10) + self.ALCANCE:
            self._ir_hacia(objetivo.posicion, dt, self.VEL_PERSECUCION if self._persigue else self.VEL)
            return
        self._persigue = False
        if not self.invisible and self._cd_golpe <= 0:
            self._cd_golpe = self.GOLPE_CD
            self._golpear(objetivo)
            self._golpes += 1
            if self._golpes >= self.GOLPES_SEGUIDOS:
                self._golpes, self._t_invisible = 0, self.INVISIBLE

    def _deambular(self, dt):
        self._persigue, self._dist_previa, self._t_alejandose = False, None, 0.0
        super()._deambular(dt)

    def _dibujar_cuerpo(self, pantalla, px, py, desplazamiento):
        """Vestido de novia roto: cuerpo claro que acaba en jirones, con borde azul."""
        r, t = self.radio, pygame.time.get_ticks() / 1000
        py += round(math.sin(t * 2.0 + id(self) % 5) * 3)
        falda = [(px - r, py)]
        for i in range(7):                                                      # jirones del borde
            x = px - r + i * r / 3
            falda.append((x, py + r + 8 + (5 if i % 2 else 0) + round(math.sin(t * 4 + i) * 2)))
        falda.append((px + r, py))
        pygame.draw.polygon(pantalla, self.COLOR, falda)
        pygame.draw.polygon(pantalla, self.COLOR_BORDE, falda, 1)
        pygame.draw.circle(pantalla, self.COLOR, (px, py - 2), r - 2)
        pygame.draw.circle(pantalla, self.COLOR_BORDE, (px, py - 2), r - 2, 1)
        lado = round(self.dir_mira.x * 3)
        for dx in (-4, 4):
            pygame.draw.circle(pantalla, (20, 30, 70), (px + dx + lado, py - 4), 2)


# -----------------------------
# MUERTOS VIVIENTES Y MONSTRUOS FLORALES (Notas futuras del 08/12/2026)
# -----------------------------
# Todos los nocturnos y muertos vivientes son inmunes al veneno (respuesta del 08/12/2026); los
# monstruos florales tambien, reciben el doble del fuego (habilidades.dano_fuego) y no les afecta
# el empuje.
def es_lobo(o):
    """Cualquier lobo: de la fauna, el del general goblin, invocado (sombra) o un semihumano lobo."""
    if isinstance(o, (F.Lobo, F.LoboSolitario, H.Lobo, LoboMascota)):
        return True
    return getattr(o, "raza", None) == FC.SEMIHUMANOS and getattr(o, "tipo_raza", None) == "lobo"


def pacto_floral(o):
    """Lleva el anillo Pacto Botanico y esta en un bosque: los monstruos florales no le atacan."""
    return getattr(o, "pacto_floral", False)


class Esqueleto(Monstruo):
    """Muerto viviente: solo de noche, dispara flechas magicas a los humanos (el jugador cuenta como
    humano) desde DISTANCIA px, una cada APUNTAR s. Huye de cualquier lobo que vea a MIEDO px; de
    tus lobos invocados, al doble de su velocidad."""
    NIVEL, VIDA, DANO, TIPO_DANO, VEL, EMPUJE, RADIO, MASA = 1, 25, 8, "magico", 60.0, 20, 11, 6.0
    XP, MONEDAS = 6.0, (1.0, 8, 8)
    MAXIMO, NOCTURNO = 30, True
    INMUNE_VENENO = True
    DETECCION, PIERDE = 300.0, 500.0
    DISTANCIA, ALCANCE_FLECHA, APUNTAR = 250.0, 320, 2.0
    MIEDO = 250.0                   # px a los que ve un lobo y huye
    HUIDA_SOMBRA = 2.0              # x velocidad al huir de un lobo invocado
    COLOR, COLOR_BORDE = (232, 230, 218), (110, 108, 100)

    def __init__(self, x, y):
        super().__init__(x, y)
        self.arma = T.crear_herramienta("Arco")
        self.arma.activa = True
        self._t_apuntar = 0.0
        self.huyendo = False

    @property
    def angulo(self):
        return math.degrees(math.atan2(self.dir_mira.x, -self.dir_mira.y))

    def actualizar(self, dt, jugador, amenazas, sistema):
        lobo = sistema.lobo_cerca(self.posicion, self.MIEDO) if self.vivo and not self.controlado else None
        self.huyendo = lobo is not None
        if lobo is None:
            super().actualizar(dt, jugador, [o for o in amenazas if es_humano(o)], sistema)
        else:
            self._tick_efectos(dt)
            if self.vivo:
                self._cd_golpe -= dt
                self._apuntar(0.0)
                self.estado = "deambula"
                lejos = self.posicion - lobo.posicion
                if lejos.length_squared() == 0:
                    lejos = pygame.Vector2(1, 0)
                vel = self.VEL * (self.HUIDA_SOMBRA if isinstance(lobo, H.Lobo) else 1.0)
                self._ir_hacia(self.posicion + lejos.normalize() * 100, dt, vel)
                self.casa.update(self.posicion)         # se queda donde acaba huyendo
        self.arma.actualizar(dt, self)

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
            flecha.tipo_dano = self.TIPO_DANO
            sistema.disparar(self, flecha)

    def _apuntar(self, t):
        self._t_apuntar = t
        self.arma.cargando = t > 0
        self.arma.tiempo_carga = self.arma.CARGA_MAX * min(1.0, t / self.APUNTAR)

    def _deambular(self, dt):
        self._apuntar(0.0)
        super()._deambular(dt)

    def _dibujar_cuerpo(self, pantalla, px, py, desplazamiento):
        """Calavera blanca (circulo) con las cuencas oscuras y el arco en la mano."""
        r = self.radio
        pygame.draw.circle(pantalla, self.COLOR, (px, py), r)
        pygame.draw.circle(pantalla, self.COLOR_BORDE, (px, py), r, 2)
        lado = pygame.Vector2(-self.dir_mira.y, self.dir_mira.x)
        ojos = (235, 60, 45) if self.estado == "ataca" else (25, 22, 26)
        for s in (-1, 1):
            ojo = pygame.Vector2(px, py) + self.dir_mira * 3 + lado * s * 4
            pygame.draw.circle(pantalla, (25, 22, 26), ojo, 3)
            pygame.draw.circle(pantalla, ojos, ojo, 1)
        boca = pygame.Vector2(px, py) + self.dir_mira * 7
        pygame.draw.line(pantalla, self.COLOR_BORDE, boca - lado * 3, boca + lado * 3, 1)
        self.arma.dibujar(pantalla, self, desplazamiento)


class OrbeVida(F.OrbeCueva):
    """Orbe de vida que suelta una planta carnivora al morir: cura 'cura' al tocarlo."""

    def __init__(self, centro, cura):
        super().__init__(centro, "vida")
        self.cura = cura

    def actualizar(self, dt, jugador):
        if not self.activo:
            return
        self._fase += dt
        if (jugador.posicion - self.centro).length() <= jugador.radio + F.ORBE_RADIO:
            if hasattr(jugador, "curar"):
                jugador.curar(self.cura)
            self.activo = False


class OrbePacto(F.OrbeCueva):
    """Orbe verde que suelta el EverTree: al tocarlo da el anillo Pacto Botanico (o lo sube de nivel)."""
    COLORES = dict(F.OrbeCueva.COLORES, pacto=((30, 110, 60), (130, 230, 190)))

    def __init__(self, centro):
        super().__init__(centro, "pacto")
        self.texto = None               # lo que paso al recogerlo (lo muestra el mundo)

    def actualizar(self, dt, jugador):
        if not self.activo:
            return
        self._fase += dt
        talismanes = getattr(jugador, "talismanes", None)
        if talismanes is None or (jugador.posicion - self.centro).length() > jugador.radio + F.ORBE_RADIO:
            return
        resultado = talismanes.agregar_anillo(TL.PACTO)
        nombre = TL.ANILLOS[TL.PACTO]["nombre"]
        nivel = talismanes.anillos[TL.PACTO]
        self.texto = {"nuevo": f"{nombre} nuevo", "maximo": f"{nombre} ya está al máximo"}.get(
            resultado, f"{nombre} sube a Nv {nivel}")
        jugador.recalcular_talismanes()
        self.activo = False


class PlantaCarnivora(Monstruo):
    """Arbusto trampa (se ve igual que los demas). Dentro hay un orbe de vida falso: quien lo toca
    queda encerrado (no sale, nada entra) y envenenado VENENO; la planta le muerde cada GOLPE_CD s
    hasta que la matan golpeando sus paredes. Muerta, el arbusto desaparece y suelta un orbe de vida
    de verdad (CURA). Si nadie esta dentro al morir (te escapaste con Espectro y la rompiste desde
    fuera) da la mitad de XP y monedas. Desde el nivel NIVEL_DEVORADORA del mundo es Devoradora
    voraz: mas vida y daño, y su veneno dura mientras sigas dentro. Respeta a los elfos y a quien
    lleva el Pacto Botanico en un bosque. Quemada o cortada siendo un arbusto, desaparece sin mas."""
    NIVEL, NIVEL_DEVORADORA = 1, 10
    VIDA, DANO, TIPO_DANO, GOLPE_CD, XP, MONEDAS, CURA = 30, 3, "magico", 1.5, 10.0, (1.0, 10, 10), 20
    DEVORADORA = dict(vida=80, dano=10, golpe_cd=1.0, xp=20.0, monedas=(1.0, 15, 15), cura=30)
    VEL, EMPUJE, MASA = 0.0, 0, float("inf")
    HOSTIL = False
    MAXIMO, POBLACION_FIJA, REAPARECEN, REAPARICION = 30, True, 1, 180.0
    VENENO = (5.0, 5.0)             # total y s al tocar el cebo (1 de daño por segundo)
    REFRESCO_VENENO = 1.0           # s entre dos refrescos del veneno de la devoradora
    REABRIR = 20.0                  # s cerrada sin nadie dentro hasta que vuelve a parecer un arbusto
    INMUNE_VENENO, FACTOR_FUEGO, FLORAL, SOLIDO = True, 2.0, True, False
    COLOR_LIQUIDO = (150, 60, 190)
    COLOR_FAUCES = (110, 26, 44)

    def __init__(self, arbusto, devoradora=False):
        super().__init__(arbusto.centro.x, arbusto.centro.y)
        self.arbusto = arbusto
        arbusto.planta = self
        arbusto.orbes = [pygame.Vector2(arbusto.centro)]   # el cebo (se ve desde dentro)
        self.radio = arbusto.radio
        self.devoradora = False
        self.victima = None
        self.cerrada = False
        self._t_sola = 0.0
        self._t_veneno = 0.0
        self._mitad = False
        self._sin_orbe = False
        self.dano, self.golpe_cd, self.cura = self.DANO, self.GOLPE_CD, self.CURA
        if devoradora:
            self.evolucionar()

    # ---- Ficha (normal o devoradora)
    def evolucionar(self):
        """Pasa a Devoradora voraz con la vida llena."""
        if self.devoradora:
            return
        d = self.DEVORADORA
        self.devoradora = True
        self.vida = self.vida_max = d["vida"]
        self.dano, self.golpe_cd, self.cura = d["dano"], d["golpe_cd"], d["cura"]

    @property
    def nombre(self):
        return "Devoradora voraz" if self.devoradora else "Planta carnívora"

    @property
    def xp(self):
        xp = self.DEVORADORA["xp"] if self.devoradora else self.XP
        return xp / 2 if self._mitad else xp

    @property
    def monedas(self):
        prob, minimo, maximo = self.DEVORADORA["monedas"] if self.devoradora else self.MONEDAS
        return (prob, minimo // 2, maximo // 2) if self._mitad else (prob, minimo, maximo)

    @property
    def invisible(self):
        """Abierta es un arbusto mas: nadie la ve ni puede golpearla."""
        return not self.cerrada

    def aplicar_empuje(self, direccion, puntos):
        """No le afecta el empuje."""

    # ---- Trampa
    def puede_atrapar(self, p):
        return getattr(p, "raza", None) != FC.ELFOS and not pacto_floral(p) and getattr(p, "vida", 0) > 0

    def tocar_cebo(self, p):
        """Lo llama la vegetacion cuando 'p' esta dentro del arbusto (planta abierta)."""
        if self.cerrada or not self.vivo or not self.puede_atrapar(p):
            return
        if (p.posicion - self.arbusto.centro).length() > p.radio + VG.RADIO_ORBE:
            return
        self.victima = p
        self.cerrada = self.alertado = True
        self.arbusto.orbes = []
        self._cd_golpe = self.golpe_cd
        self._t_veneno = self.REFRESCO_VENENO
        aplicar_veneno(p, *self.VENENO)

    def soltar(self):
        v, self.victima = self.victima, None
        if v is not None and self.devoradora:
            v.veneno = None                 # el de la devoradora se va al salir
        self._t_sola = 0.0

    def _reabrir(self):
        self.cerrada = self.alertado = False
        self.vida = self.vida_max
        self.arbusto.orbes = [pygame.Vector2(self.arbusto.centro)]

    def recibir_dano(self, cantidad, tipo_dano="fisico", direccion_empuje=None):
        if not self.cerrada:
            return 0
        aplicado = super().recibir_dano(cantidad, tipo_dano, None)
        if not self.vivo:
            self._mitad = self.victima is None
        return aplicado

    def actualizar(self, dt, jugador, amenazas, sistema):
        self._tick_efectos(dt)
        if self.vivo and self.arbusto not in sistema.fauna.vegetacion.arbustos:
            self._destruida()                   # quemada o cortada
        if not self.vivo:
            return
        self.estado = "ataca" if self.victima is not None else "deambula"
        c = self.arbusto.centro
        v = self.victima
        if v is not None:
            d = (v.posicion - c).length()
            if v.vida <= 0 or d > self.radio + v.radio + 60:
                self.soltar()                   # murio o ya no esta (reaparecio en otro sitio)
            elif getattr(v, "cuerpo_de_niebla", False):
                if d > self.radio + v.radio:
                    self.soltar()               # se escapo con Espectro
            else:
                limite = max(0.0, self.radio - v.radio - 2)
                if d > limite:
                    v.posicion.update(c + ((v.posicion - c).normalize() * limite if d > 0 else pygame.Vector2()))
                self._cd_golpe -= dt
                if self._cd_golpe <= 0:
                    self._cd_golpe = self.golpe_cd
                    self._morder(v)
                if self.devoradora:
                    self._t_veneno -= dt
                    if self._t_veneno <= 0:
                        self._t_veneno = self.REFRESCO_VENENO
                        aplicar_veneno(v, *self.VENENO)
        elif self.cerrada:
            self._t_sola += dt
            if self._t_sola >= self.REABRIR:
                self._reabrir()
        if self.cerrada:                        # nada entra (tus sombras tampoco)
            for o in list(amenazas) + [jugador]:
                if o is self.victima or getattr(o, "cuerpo_de_niebla", False):
                    continue
                delta = o.posicion - c
                minimo = self.radio + getattr(o, "radio", 10)
                if 0 < delta.length() < minimo:
                    o.posicion.update(c + delta.normalize() * minimo)

    def _morder(self, v):
        if getattr(v, "invulnerable", False) or F.bloqueado_por_escudo(self, v, self.dano):
            return
        v.recibir_dano(round(self.dano * factor_dano_infligido(self), 2), self.TIPO_DANO)
        if hasattr(v, "marcar_golpe"):
            v.marcar_golpe()

    def _destruida(self):
        """El arbusto ya no esta (fuego o Cortar): abierta no da nada; cerrada, la mitad."""
        self._sin_orbe = True
        if self.cerrada:
            self._mitad = True
        else:
            self.muerto_por_fauna = True        # era un arbusto: ni XP ni monedas
        self.vida, self.vivo = 0.0, False

    def retirar(self, vegetacion):
        """Sale del mundo sin morir (sobra al ajustar la poblacion): se lleva su arbusto, sin orbe,
        XP ni monedas."""
        self.soltar()
        self.arbusto.planta = None
        vegetacion.quitar_arbusto(self.arbusto)

    def al_morir(self, sistema):
        if self.victima is not None and self.devoradora:
            self.victima.veneno = None
        self.victima = None
        self.arbusto.planta = None
        if not self._sin_orbe:
            sistema.fauna.vegetacion.quitar_arbusto(self.arbusto)
            sistema.orbes.append(OrbeVida(self.arbusto.centro, self.cura))

    # ---- Dibujo: la dibuja su arbusto (encima de las entidades, como todos los arbustos)
    def dibujar(self, pantalla, desplazamiento):
        pass

    def dibujar_sobre_arbusto(self, pantalla, desplazamiento):
        """Cerrada: liquido morado dentro, fauces oscuras en el borde y su vida."""
        if not self.cerrada or not self.vivo:
            return
        t = pygame.time.get_ticks() / 1000
        c = self.arbusto.centro
        px, py = round(c.x - desplazamiento[0]), round(c.y - desplazamiento[1])
        r = round(self.radio)
        capa = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
        centro = (r + 2, r + 2)
        pygame.draw.circle(capa, (*self.COLOR_LIQUIDO, 160), centro, round(r * 0.7))
        for i in range(5):                                                      # burbujas
            ang = t * 1.3 + i * 1.26
            b = (round(centro[0] + math.cos(ang) * r * 0.45), round(centro[1] + math.sin(ang * 1.7) * r * 0.4))
            pygame.draw.circle(capa, (200, 140, 235, 170), b, 2 + i % 2)
        pantalla.blit(capa, (px - r - 2, py - r - 2))
        pygame.draw.circle(pantalla, self.COLOR_FAUCES, (px, py), r, 3)
        n = max(8, r // 5)
        for i in range(n):                                                      # dientes hacia dentro
            a = math.tau * i / n
            u = pygame.Vector2(math.cos(a), math.sin(a))
            base, lado = pygame.Vector2(px, py) + u * r, pygame.Vector2(-u.y, u.x) * 3
            pygame.draw.polygon(pantalla, (235, 225, 200), [base + lado, base - lado, base - u * 7])
        ancho = r * 2
        pygame.draw.rect(pantalla, (40, 30, 25), (px - r, py - r - 10, ancho, 4))
        pygame.draw.rect(pantalla, COLOR_VIDA, (px - r, py - r - 10, round(ancho * max(0.0, self.vida) / self.vida_max), 4))


class RaizEverTree(Impacto):
    """Raiz que sale del suelo bajo el objetivo: aviso de AVISO s y luego daño magico, empuje y
    ralentizacion (no se suma: vuelve a empezar). No toca a quien respeta el EverTree."""
    ESTALLIDO = 0.45

    def __init__(self, autor, punto):
        super().__init__(autor, autor.RAIZ_RADIO, autor.RAIZ_AVISO, (("magico", autor.DANO),))
        self.centro = pygame.Vector2(punto)

    def actualizar(self, dt, objetivos):
        antes, self.restante = self.restante, self.restante - dt
        if antes > 0 >= self.restante:
            a = self.autor
            for o in objetivos:
                if not a.ataca_a(o) or (o.posicion - self.centro).length() > self.radio + getattr(o, "radio", 10):
                    continue
                if getattr(o, "invulnerable", False):
                    continue
                marcar_agresor(o, a)
                o.recibir_dano(round(a.DANO * factor_dano_infligido(a), 2), a.TIPO_DANO)
                if hasattr(o, "aplicar_empuje"):
                    o.aplicar_empuje(o.posicion - a.posicion, a.EMPUJE)
                if hasattr(o, "tiempo_ralentizacion"):
                    o.ralentizacion = max(getattr(o, "ralentizacion", 0.0), a.RALENTIZACION)
                    o.tiempo_ralentizacion = a.RALENT_DURACION
                if hasattr(o, "marcar_golpe"):
                    o.marcar_golpe()
        elif self.restante <= -self.ESTALLIDO:
            self.activo = False

    def dibujar(self, pantalla, desplazamiento):
        px, py = round(self.centro.x - desplazamiento[0]), round(self.centro.y - desplazamiento[1])
        r = self.radio
        if self.restante > 0:                   # la tierra se agrieta
            pygame.draw.circle(pantalla, (95, 64, 40), (px, py), r, 2)
            for i in range(4):
                a = math.tau * i / 4 + 0.4
                pygame.draw.line(pantalla, (70, 46, 30), (px, py), (px + round(math.cos(a) * r), py + round(math.sin(a) * r)), 2)
            return
        alto = round(r * 1.6 * max(0.0, 1 + self.restante / self.ESTALLIDO))     # sale y se esconde
        for dx, h in ((-8, 0.8), (0, 1.0), (8, 0.7)):
            punta = (px + dx // 2, py - round(alto * h))
            pygame.draw.polygon(pantalla, (122, 84, 52), [(px + dx - 4, py + 2), (px + dx + 4, py + 2), punta])
            pygame.draw.polygon(pantalla, (64, 42, 28), [(px + dx - 4, py + 2), (px + dx + 4, py + 2), punta], 1)


class EverTree(Monstruo):
    """Arbol vivo del bosque de los elfos (se ve como un frondoso grande). Dormido no se mueve; si
    alguien se acerca a DETECCION px despierta (ojos rojos), le sigue despacio y cada GOLPE_CD s le
    saca una raiz bajo los pies si esta a ALCANCE px. No se aleja mas de TERRITORIO px de donde
    nacio y vuelve a dormirse alli. Respeta a elfos, semihumanos y a quien lleva el Pacto Botanico;
    al morir suelta con PROB_PACTO el orbe del anillo."""
    NIVEL, VIDA, DANO, TIPO_DANO, VEL, EMPUJE, RADIO = 5, 120, 8, "magico", 20.0, 20, 24
    MASA, ESCUDO = float("inf"), 40
    XP, MONEDAS = 12.0, (1.0, 12, 12)
    MAXIMO, POBLACION_FIJA, REAPARECEN, REAPARICION = 5, True, 1, 300.0
    ZONA = "bosque elfico"
    DETECCION, PIERDE, TERRITORIO = 120.0, 250.0, 200.0
    ALCANCE, GOLPE_CD, PASEO = 60, 1.0, 0.0
    RAIZ_RADIO, RAIZ_AVISO = 20, 0.3
    RALENTIZACION, RALENT_DURACION = 0.30, 5.0
    PROB_PACTO = 0.20
    INMUNE_VENENO, FACTOR_FUEGO, FLORAL = True, 2.0, True
    RESPETA = (FC.ELFOS, FC.SEMIHUMANOS)

    def ataca_a(self, o):
        return getattr(o, "raza", None) not in self.RESPETA and not pacto_floral(o)

    def aplicar_empuje(self, direccion, puntos):
        """No le afecta el empuje."""

    @property
    def en_reposo(self):
        return not self.alertado and (self.posicion - self.casa).length() <= 3

    def actualizar(self, dt, jugador, amenazas, sistema):
        super().actualizar(dt, jugador, [o for o in amenazas if self.ataca_a(o)], sistema)

    def _pelear(self, dt, objetivo, jugador, sistema):
        d = self._mirar(objetivo.posicion)
        if d > self.radio + getattr(objetivo, "radio", 10) + self.ALCANCE:
            self._ir_hacia(objetivo.posicion, dt, self.VEL)
        elif self._cd_golpe <= 0:
            self._cd_golpe = self.GOLPE_CD
            sistema.impactos.append(RaizEverTree(self, objetivo.posicion))

    def _deambular(self, dt):
        """Sin nadie a quien perseguir vuelve a su sitio y se duerme."""
        if (self.casa - self.posicion).length() > 3:
            self._ir_hacia(self.casa, dt, self.VEL)

    def al_morir(self, sistema):
        if random.random() < self.PROB_PACTO:
            sistema.orbes.append(OrbePacto(self.posicion))

    def dibujar(self, pantalla, desplazamiento):
        px, py = round(self.posicion.x - desplazamiento[0]), round(self.posicion.y - desplazamiento[1])
        sp = sprites.arboles("frondoso").get("grande")
        if sp is not None:
            x, y = px - int(sp.ancla.x), py - int(sp.ancla.y)
            sw, sh = sp.sombra.get_size()
            pantalla.blit(sp.sombra, (px - sw // 2 + 3, py - sh // 2 + 6))
            pantalla.blit(sp.tronco, (x, y))
            pantalla.blit(sp.copa, (x, y))
            alto = sp.caja_copa.height
        else:                                   # sin pixel art: copa redonda
            pygame.draw.circle(pantalla, (92, 64, 40), (px, py), self.radio // 2)
            pygame.draw.circle(pantalla, (64, 132, 62), (px, py - 60), 58)
            pygame.draw.circle(pantalla, (30, 70, 36), (px, py - 60), 58, 2)
            alto = 120
        if not self.en_reposo:                  # ojos rojos en el tronco
            for dx in (-7, 7):
                pygame.draw.circle(pantalla, (40, 10, 10), (px + dx, py - 26), 4)
                pygame.draw.circle(pantalla, (240, 40, 40), (px + dx, py - 26), 2)
        r = 30
        y = py - alto - 18
        for valor, maximo, color in ((self.vida, self.vida_max, COLOR_VIDA), (self.escudo, self.ESCUDO, (200, 200, 205))):
            if valor < maximo:
                pygame.draw.rect(pantalla, (40, 30, 25), (px - r, y, r * 2, 3))
                pygame.draw.rect(pantalla, color, (px - r, y, round(r * 2 * max(0.0, valor) / maximo), 3))
                y -= 4


# -----------------------------
# HONGOS: MICELIO INFECTADO Y ABOMINACION FUNGICA (Notas futuras del 09/12/2026)
# -----------------------------
COLONIAS_INFECTADAS = 13        # colonias con hongos (13 x 3 = 39 Micelios; una por Abominacion)
COLONIAS_DECORATIVAS = 13       # solo decoracion: hongos normales, sin trampa
COLONIA_SEPARACION = 400.0      # px entre dos colonias (si se puede)
NUBE_DPS = 1.0                  # daño magico por segundo del veneno de la nube
NUBE_RADIO, NUBE_DURACION = 80.0, 3.0
NUBE_RALENT_TRAS = 2.0          # s que sigue la ralentizacion al salir de la nube
EXPLOSION_RETRASO = 2.0         # s que tiembla la Abominacion muerta antes de explotar
HONGOS_RESPETAN = (FC.ELFOS, FC.SEMIHUMANOS)
COLOR_BRILLO_INFECTADA = (175, 110, 255)    # de noche: morado azulado
COLOR_BRILLO_NORMAL = (90, 175, 255)        # de noche: azul
COLOR_NUBE = (150, 110, 170)
_BRILLOS = {}                   # (color, radio) -> superficie del halo (se crean al dibujar)


def hongo_ataca_a(o):
    """Los hongos (y su nube) respetan a elfos, semihumanos y a quien lleva el Pacto Botanico en un bosque."""
    return getattr(o, "raza", None) not in HONGOS_RESPETAN and not pacto_floral(o)


def _halo(color, radio):
    clave = (color, radio)
    if clave not in _BRILLOS:
        s = pygame.Surface((radio * 2, radio * 2), pygame.SRCALPHA)
        for i in range(radio, 0, -2):
            pygame.draw.circle(s, (*color, round(90 * (1 - i / radio)) + 10), (radio, radio), i)
        _BRILLOS[clave] = s
    return _BRILLOS[clave]


class MicelioInfectado(Monstruo):
    """Hongo trampa. Vive enterrado en su colonia (ColoniaMicelio): una mancha de hongos del pasto
    igual a las de decoracion. Quien la pisa despierta a sus hongos (ojos morados y rosas) y, si
    estaban todos enterrados, suelta una nube de esporas (NubeEsporas). Despierto persigue a quien
    ve a DETECCION px sin alejarse mas de TERRITORIO px de su casa; cada golpe tiene PROB_ESPORAS de
    dar Esporas infectadas (veneno y marca de infeccion: quien muere con ella o con el veneno de la
    nube se convierte en un hongo, SistemaMonstruos.infectar_muerte). Sin nadie a quien perseguir
    vuelve a casa y a los ENTERRARSE s se entierra con la vida llena; enterrado no se le puede tocar.
    De noche vida y daño x FACTOR_NOCHE y su veneno y su nube mas fuertes. Respeta a elfos,
    semihumanos y a quien lleva el Pacto Botanico en un bosque; Cortar y Desmantelar no le afectan."""
    NIVEL, VIDA, DANO, TIPO_DANO, VEL, EMPUJE, RADIO, MASA = 1, 20, 12, "magico", 40.0, 10, 14, 28.0
    ESCUDO, ESCUDO_MAGICO = 0, 10
    ESCUDOS_NOCHE = None            # (fisico, magico) de noche; None: los mismos que de dia
    XP, MONEDAS = 4.0, (1.0, 3, 3)
    DETECCION, PIERDE, TERRITORIO = 150.0, 250.0, 300.0
    GOLPE_CD, PASEO = 1.0, 0.0
    MAXIMO = 40                     # hongos de su clase en el mundo (igual de dia y de noche)
    POR_COLONIA = 3
    REAPARICION = 20.0              # s para que vuelva uno a una colonia que sigue infectada
    INFECCION = 60.0                # s para que se infecte una colonia limpia (si faltan)
    PROB_ESPORAS = 0.60
    ESPORAS, ESPORAS_NOCHE = (2.0, 2.0), (4.0, 4.0)     # veneno de las esporas: daño por segundo y s
    NUBE, NUBE_NOCHE = (0.30, 10.0), (0.60, 20.0)       # nube: ralentizacion y s de veneno
    FACTOR_NOCHE = 2                # vida y daño de noche
    ENTERRARSE = 5.0                # s en su casa sin nadie a quien perseguir
    INMUNE_VENENO, INMUNE_CORTE, FACTOR_FUEGO, FLORAL = True, True, 2.0, True
    COLOR_PIE, COLOR_SOMBRERO, COLOR_MANCHAS = (205, 190, 160), (115, 72, 48), (140, 70, 175)
    COLOR_BORDE = (60, 38, 28)
    COLOR_OJOS = ((150, 60, 220), (245, 130, 200))      # iris y pupila

    def __init__(self, x, y, colonia=None, enterrado=True):
        super().__init__(x, y)
        self.colonia = colonia
        self.enterrado = enterrado
        self.noche = False
        self.dano = self.DANO
        self._t_casa = 0.0
        self._sistema = None

    @property
    def invisible(self):
        """Enterrado nadie lo ve ni puede golpearlo."""
        return self.enterrado

    def ataca_a(self, o):
        return hongo_ataca_a(o)

    def aplicar_hora(self, noche):
        """De noche vida y daño x FACTOR_NOCHE (y los escudos de ESCUDOS_NOCHE); conserva la parte
        de vida y de escudo que le quedaba."""
        if noche == self.noche:
            return
        self.noche = noche
        factor = self.FACTOR_NOCHE if noche else 1
        parte = self.vida / self.vida_max if self.vida_max else 1.0
        self.vida_max = type(self).VIDA * factor
        self.vida = round(self.vida_max * parte, 2)
        self.dano = type(self).DANO * factor
        clase = type(self)
        fisico, magico = (clase.ESCUDOS_NOCHE if noche and clase.ESCUDOS_NOCHE else (clase.ESCUDO, clase.ESCUDO_MAGICO))
        if self.ESCUDO:
            self.escudo = round(self.escudo * fisico / self.ESCUDO, 2)
        if self.ESCUDO_MAGICO:
            self.escudo_magico = round(self.escudo_magico * magico / self.ESCUDO_MAGICO, 2)
        self.ESCUDO, self.ESCUDO_MAGICO = fisico, magico

    def despertar(self):
        self.enterrado = False
        self.alertado = True
        self._t_casa = 0.0

    def enterrar(self):
        """Se mete bajo tierra en su sitio con la vida y los escudos llenos."""
        self.enterrado, self.alertado = True, False
        self.posicion.update(self.casa)
        self.vida = self.vida_max
        self.escudo, self.escudo_magico = float(self.ESCUDO), float(self.ESCUDO_MAGICO)
        self.quemadura = self.desangrado = None

    def aplicar_empuje(self, direccion, puntos):
        if not self.enterrado:
            super().aplicar_empuje(direccion, puntos)

    def actualizar(self, dt, jugador, amenazas, sistema):
        self._sistema = sistema
        self.aplicar_hora(sistema.es_noche())
        if self.enterrado:
            return
        super().actualizar(dt, jugador, [o for o in amenazas if self.ataca_a(o)], sistema)

    def _pelear(self, dt, objetivo, jugador, sistema):
        self._t_casa = 0.0
        super()._pelear(dt, objetivo, jugador, sistema)

    def _golpear(self, objetivo):
        entra = golpear_objetivo(self, objetivo, self.dano, self.EMPUJE, self.TIPO_DANO)
        if entra and self._sistema is not None and random.random() < self.PROB_ESPORAS:
            self._sistema.esporas(objetivo, *(self.ESPORAS_NOCHE if self.noche else self.ESPORAS))
        return entra

    def _deambular(self, dt):
        """Sin nadie a quien perseguir vuelve a su sitio y se entierra a los ENTERRARSE s."""
        if (self.casa - self.posicion).length() > 3:
            self._ir_hacia(self.casa, dt, self.VEL)
            return
        self._t_casa += dt
        if self._t_casa >= self.ENTERRARSE:
            self.enterrar()

    def al_morir(self, sistema):
        if self.colonia is not None:
            self.colonia.hongo_muerto()

    def _dibujar_cuerpo(self, pantalla, px, py, desplazamiento):
        r = self.radio
        pie = pygame.Rect(0, 0, max(4, r * 2 // 3), r)
        pie.midbottom = (px, py + r * 2 // 3)
        pygame.draw.rect(pantalla, self.COLOR_PIE, pie, border_radius=3)
        sombrero = pygame.Rect(px - r, py - r, r * 2, r + r // 2)
        pygame.draw.ellipse(pantalla, self.COLOR_SOMBRERO, sombrero)
        pygame.draw.ellipse(pantalla, self.COLOR_BORDE, sombrero, 2 if r > 16 else 1)
        for dx, dy, f in ((-0.45, -0.55, 0.2), (0.35, -0.65, 0.16), (0.05, -0.3, 0.13)):
            pygame.draw.circle(pantalla, self.COLOR_MANCHAS, (px + round(dx * r), py + round(dy * r)), max(1, round(r * f)))
        lado = round(self.dir_mira.x * r * 0.15)
        iris, pupila = self.COLOR_OJOS
        for dx in (-r // 4, r // 4):
            ojo = (px + dx + lado, py + r // 3)
            pygame.draw.circle(pantalla, iris, ojo, max(2, r // 6))
            pygame.draw.circle(pantalla, pupila, ojo, max(1, r // 12))


class AbominacionFungica(MicelioInfectado):
    """Evolucion del Micelio infectado desde el nivel NIVEL del mundo: una por colonia, mas grande
    (ojos morados y rojos). Mientras pelea invoca cada INVOCAR_CD s un Micelio (MicelioInvocado) que
    se deshace a los MicelioInvocado.DURA s. Al morir tiembla EXPLOSION_RETRASO s y explota en una
    nube de esporas como la de su trampa."""
    NIVEL, VIDA, DANO, VEL, EMPUJE, RADIO, MASA = 15, 50, 20, 60.0, 20, 22, 44.0
    ESCUDO, ESCUDO_MAGICO, ESCUDOS_NOCHE = 20, 20, (40, 40)
    XP, MONEDAS = 12.0, (1.0, 15, 15)
    DETECCION, PIERDE, TERRITORIO = 200.0, 300.0, 400.0
    MAXIMO, POR_COLONIA, REAPARICION, INFECCION = COLONIAS_INFECTADAS, 1, 40.0, 120.0
    PROB_ESPORAS = 0.80
    ESPORAS, ESPORAS_NOCHE = (4.0, 4.0), (8.0, 4.0)
    NUBE, NUBE_NOCHE = (0.40, 20.0), (0.70, 30.0)
    INVOCAR_CD = 10.0
    COLOR_SOMBRERO, COLOR_MANCHAS, COLOR_BORDE = (92, 54, 38), (120, 50, 165), (18, 12, 16)
    COLOR_OJOS = ((150, 60, 220), (230, 40, 40))

    def __init__(self, x, y, colonia=None, enterrado=True):
        super().__init__(x, y, colonia, enterrado)
        self._cd_invocar = self.INVOCAR_CD

    def _pelear(self, dt, objetivo, jugador, sistema):
        self._cd_invocar -= dt
        if self._cd_invocar <= 0:
            self._cd_invocar = self.INVOCAR_CD
            p = self.posicion + pygame.Vector2(self.radio + MicelioInvocado.RADIO, 0).rotate(random.uniform(0, 360))
            hijo = MicelioInvocado(p.x, p.y)
            hijo.aplicar_hora(self.noche)
            sistema.vivos.append(hijo)
        super()._pelear(dt, objetivo, jugador, sistema)

    def al_morir(self, sistema):
        super().al_morir(sistema)
        ralent, veneno = self.NUBE_NOCHE if self.noche else self.NUBE
        sistema.nubes.append(NubeEsporas(sistema, self.posicion, ralent, veneno, EXPLOSION_RETRASO, self))


class MicelioInvocado(MicelioInfectado):
    """Micelio que invoca la Abominacion: nace despierto, sin colonia, y se deshace a los DURA s
    (entonces no da nada)."""
    XP, MONEDAS = 1.0, (0.0, 0, 0)
    PASEO = 60.0
    DURA = 20.0

    def __init__(self, x, y):
        super().__init__(x, y, None, enterrado=False)
        self.alertado = True
        self._t_vida = self.DURA

    def actualizar(self, dt, jugador, amenazas, sistema):
        self._t_vida -= dt
        if self._t_vida <= 0:
            self.vida, self.vivo, self.muerto_por_fauna = 0.0, False, True
            return
        super().actualizar(dt, jugador, amenazas, sistema)

    def _deambular(self, dt):
        Monstruo._deambular(self, dt)       # sin casa a la que volver: pasea


class ColoniaMicelio:
    """Mancha de hongos en el pasto. Infectada (con hongos vivos de 'clase') es una trampa: pisarla
    despierta a sus hongos y, si estaban todos enterrados, suelta la nube. Sin hongos vivos queda de
    decoracion. De dia las dos se ven igual; de noche brillan distinto (dibujar_brillo)."""
    RADIO = 60
    SETAS = (5, 8)                  # hongos pequeños que se dibujan
    COLOR_HILOS = (150, 132, 104)
    COLOR_PIE, COLOR_SOMBRERO = (222, 212, 186), (150, 100, 66)

    def __init__(self, centro):
        self.centro = pygame.Vector2(centro)
        self.radio = self.RADIO
        self.clase = None
        self.hongos = []
        self.armada = True              # la nube sale una vez por despertar
        self.t_reaparicion = 0.0
        rng = random.Random(random.random())
        self.setas = [(pygame.Vector2(rng.uniform(0, self.radio * 0.75), 0).rotate(rng.uniform(0, 360)), rng.randint(3, 6))
                      for _ in range(rng.randint(*self.SETAS))]
        self.hilos = [pygame.Vector2(rng.uniform(self.radio * 0.5, self.radio), 0).rotate(rng.uniform(0, 360))
                      for _ in range(7)]

    @property
    def infectada(self):
        return any(h.vivo for h in self.hongos)

    def hongos_vivos(self):
        return [h for h in self.hongos if h.vivo]

    def punto_hongo(self):
        """Sitio de un hongo nuevo: cerca del centro, separado de los que ya hay."""
        n = len(self.hongos_vivos())
        return self.centro + pygame.Vector2(self.radio * 0.35 if n else 0, 0).rotate(120 * n + random.uniform(-20, 20))

    def hongo_muerto(self):
        if not self.infectada:              # murio el ultimo: el suelo queda limpio
            self.hongos, self.clase = [], None

    def actualizar(self, jugador, objetivos, sistema):
        """Trampa: si alguien a quien atacan sus hongos (sin el anillo fantasma) pisa la mancha."""
        vivos = self.hongos_vivos()
        if not vivos:
            return
        if all(h.enterrado for h in vivos):
            self.armada = True
        candidatos = list(objetivos) + ([] if any(o is jugador for o in objetivos) else [jugador])
        for o in candidatos:
            if (getattr(o, "vida", 1) <= 0 or not hongo_ataca_a(o) or getattr(o, "factor_deteccion", 1.0) < 1.0
                    or (o.posicion - self.centro).length() > self.radio):
                continue
            for h in vivos:
                if h.enterrado:
                    h.despertar()
            if self.armada:
                self.armada = False
                ralent, veneno = self.clase.NUBE_NOCHE if sistema.es_noche() else self.clase.NUBE
                sistema.nubes.append(NubeEsporas(sistema, self.centro, ralent, veneno))
            return

    def dibujar(self, pantalla, desplazamiento):
        c = self.centro - pygame.Vector2(desplazamiento)
        for h in self.hilos:
            pygame.draw.line(pantalla, self.COLOR_HILOS, c + h * 0.2, c + h, 1)
        for off, r in self.setas:
            p = (round(c.x + off.x), round(c.y + off.y))
            pygame.draw.rect(pantalla, self.COLOR_PIE, (p[0] - 1, p[1] - 1, 3, r + 1))
            pygame.draw.ellipse(pantalla, self.COLOR_SOMBRERO, (p[0] - r, p[1] - r, r * 2, r + 2))

    def dibujar_brillo(self, pantalla, desplazamiento):
        color = COLOR_BRILLO_INFECTADA if self.infectada else COLOR_BRILLO_NORMAL
        c = self.centro - pygame.Vector2(desplazamiento)
        for off, r in self.setas:
            halo = _halo(color, r * 3)
            pantalla.blit(halo, (round(c.x + off.x) - r * 3, round(c.y + off.y) - r * 3))
            pygame.draw.ellipse(pantalla, color, (round(c.x + off.x) - r, round(c.y + off.y) - r, r * 2, r + 2))


class NubeEsporas:
    """Nube de la trampa (o de la Abominacion al morir, tras temblar 'retraso' s): NUBE_DURACION s
    en NUBE_RADIO px. A quien toca (salvo a quien respetan los hongos) lo ralentiza mientras siga
    dentro y NUBE_RALENT_TRAS s mas, y le pone una vez el veneno de la nube, que va aparte del de
    los golpes (se suman) y tambien infecta."""

    def __init__(self, sistema, centro, ralentizacion, veneno, retraso=0.0, cuerpo=None):
        self.sistema = sistema
        self.centro = pygame.Vector2(centro)
        self.ralentizacion = ralentizacion
        self.veneno = veneno
        self.retraso = retraso
        self.cuerpo = cuerpo            # Abominacion muerta que tiembla antes de explotar
        self.restante = NUBE_DURACION
        self.tocados = set()
        self.activo = True

    def actualizar(self, dt, objetivos):
        if self.retraso > 0:
            self.retraso -= dt
            return
        self.restante -= dt
        if self.restante <= 0:
            self.activo = False
            return
        for o in objetivos:
            if not hongo_ataca_a(o) or (o.posicion - self.centro).length() > NUBE_RADIO + getattr(o, "radio", 10):
                continue
            if hasattr(o, "tiempo_ralentizacion"):
                o.ralentizacion = max(getattr(o, "ralentizacion", 0.0), self.ralentizacion)
                o.tiempo_ralentizacion = max(o.tiempo_ralentizacion, NUBE_RALENT_TRAS)
            if id(o) not in self.tocados:
                self.tocados.add(id(o))
                self.sistema.veneno_nube(o, self.veneno)

    def dibujar(self, pantalla, desplazamiento):
        px, py = round(self.centro.x - desplazamiento[0]), round(self.centro.y - desplazamiento[1])
        if self.retraso > 0:
            if self.cuerpo is not None:             # se queda quieta y tiembla
                temblor = round(math.sin(pygame.time.get_ticks() / 25) * 3)
                self.cuerpo._dibujar_cuerpo(pantalla, px + temblor, py, desplazamiento)
            return
        r = round(NUBE_RADIO)
        capa = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        alfa = round(110 * min(1.0, self.restante / 0.5))
        pygame.draw.circle(capa, (*COLOR_NUBE, alfa), (r, r), r)
        t = pygame.time.get_ticks() / 1000
        for i in range(8):
            a = t * 0.8 + i * 0.785
            d = r * (0.3 + 0.5 * ((i * 37) % 10) / 10)
            pygame.draw.circle(capa, (190, 150, 215, alfa), (round(r + math.cos(a) * d), round(r + math.sin(a) * d)), 3)
        pantalla.blit(capa, (px - r, py - r))


class Contagio:
    """Esporas infectadas y veneno de la nube de alguien: si muere mientras dura cualquiera de los
    dos, donde cae nace un hongo."""

    def __init__(self, obj):
        self.obj = obj
        self.esporas = 0.0              # s que le quedan
        self.veneno = None              # EfectoVeneno de la nube (aparte del suyo)

    @property
    def infectado(self):
        return self.esporas > 0 or self.veneno is not None


# -----------------------------
# SISTEMA
# -----------------------------
ESPECIES = (SlimePequeno, Slime, GranSlime, RanaVenenosa, Armadillo, TigreBlanco, Minotauro, EspirituFuego,
            EspirituViento, EspirituAgua, EspirituTierra, DemonioBajo, Dragon, Golem, DemonioSuperior,
            PlantaCarnivora, EverTree)   # las que andan sueltas
NOCTURNOS = (SlimeUmbrio, EspirituMaligno, Esqueleto)      # sueltas, solo de noche (sin reaparicion)
# Poblacion de dia y de noche (07/12/2026): tope de cada especie suelta, cabañas y grupos de ogros.
# Los de tope 1 (dragon, golem, demonios, espiritus elementales) y los de POBLACION_FIJA (plantas
# carnivoras, EverTree) no cambian.
FACTOR_DIA, FACTOR_NOCHE = 0.75, 1.5
AJUSTE_POBLACION_CADA = 1.0     # s entre dos repasos de la poblacion
GRUPOS_OGROS = 4
DISTANCIA_CASA = 3000.0         # desde el nivel 12 ninguna especie aparece mas cerca de la casa
CERCA_MONTANA = 1500            # px hasta la Gran Montaña Antigua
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
        self.ogros = []                 # grupos de ogros
        self.proyectiles = []           # (quien lo lanzo, proyectil)
        self.impactos = []              # golpes en area anunciados
        self.corrupto = None            # DemonioCorrupto del jugador
        self.terrores = []              # Terror de los espiritus malignos
        self.orbes = []                 # orbes que dejan al morir (de vida, Pacto Botanico)
        self.avisos = []                # textos para el jugador (anillo conseguido)
        self.colonias = []              # manchas de hongos (ColoniaMicelio), infectadas o de decoracion
        self.nubes = []                 # nubes de esporas
        self.contagios = {}             # id -> Contagio de quien lleva esporas o veneno de la nube
        self._t_infeccion = 0.0
        self._lobos = []                # lobos cerca de la camara (los esqueletos huyen de ellos)
        self._t_reaparicion = {c: 0.0 for c in ESPECIES}
        self._noche = None              # fase de la ultima vez que se ajusto la poblacion
        self._t_poblacion = 0.0
        # Lo que cambia en otro mapa (Mapa Elfico, monstruos_elficos.py): especies, topes y cuantas
        # cabañas y grupos de ogros puede haber
        self.especies, self.nocturnos = ESPECIES, NOCTURNOS
        self.maximos = {}               # clase -> tope fijo (sin el factor de dia y noche)
        self.max_cabanas, self.max_grupos_ogros = CABANAS, GRUPOS_OGROS
        self.colonias_infectadas, self.colonias_decorativas = COLONIAS_INFECTADAS, COLONIAS_DECORATIVAS
        self.evolucionan_hongos = True  # Micelio -> Abominacion al llegar a su nivel (no en el Mapa Elfico)
        self.evolucionan_plantas = True # plantas carnivoras -> devoradoras al llegar a su nivel (idem)

    def es_noche(self):
        """Hora de los monstruos: la de la fauna (en el Bosque Oscuro del Mapa Elfico, siempre noche)."""
        return getattr(self.fauna, "noche", False)

    # ---- Aparicion
    def subir_nivel(self, nivel, evitar=None):
        """El mundo llego a 'nivel': aparecen las especies nuevas, fuera de 'evitar' (la vista)."""
        antes, self.nivel = self.nivel, nivel
        for clase in self.especies:
            if antes < clase.NIVEL <= nivel:
                for _ in range(self.tope_de(clase)):
                    self._aparecer(clase, evitar)
        if self.es_noche():
            for clase in self.nocturnos:
                if antes < clase.NIVEL <= nivel:
                    for _ in range(self.maximos.get(clase, clase.MAXIMO)):
                        self._aparecer(clase, evitar)
        if antes < MicelioInfectado.NIVEL <= nivel:
            for i in range(self.colonias_infectadas + self.colonias_decorativas):
                colonia = self._nueva_colonia(evitar)
                if colonia is not None and i < self.colonias_infectadas:
                    self._poblar_colonia(colonia)
        if antes < PlantaCarnivora.NIVEL_DEVORADORA <= nivel and self.evolucionan_plantas:
            for m in self.vivos:                # evolucionan (salvo la que tenga a alguien dentro)
                if isinstance(m, PlantaCarnivora) and m.victima is None:
                    m.evolucionar()
        if antes < Goblin.NIVEL <= nivel:
            for _ in range(self.tope(self.max_cabanas)):
                self._nueva_cabana(evitar)
        elif any(antes < c.NIVEL <= nivel for c in (GoblinMago, GoblinGeneral)):
            for cabana in self.cabanas:         # grupos nuevos, que ya pueden traer mago o general
                if cabana.vivo and not any(evitar is not None and evitar.collidepoint(o.posicion)
                                           for o in [cabana] + cabana.goblins):
                    self.vivos = [m for m in self.vivos if m not in cabana.goblins]
                    self.vivos += cabana.poblar(nivel)
        if antes < Ogro.NIVEL <= nivel:
            for _ in range(self.tope(self.max_grupos_ogros)):
                self._nuevo_grupo_ogros(evitar)
        elif antes < OgroGeneral.NIVEL <= nivel:
            for grupo in self.ogros:            # el tercer ogro evoluciona a General
                if any(m.vivo for m in grupo.miembros) and not any(evitar is not None and evitar.collidepoint(m.posicion)
                                                                   for m in grupo.miembros):
                    self.vivos = [m for m in self.vivos if m not in grupo.miembros]
                    self.vivos += grupo.poblar(nivel)

    # ---- Dia y noche
    def tope(self, maximo):
        """Cuantos puede haber ahora de algo con tope 'maximo': FACTOR_DIA o FACTOR_NOCHE (los de
        tope 1 no cambian)."""
        if maximo <= 1:
            return maximo
        return max(1, round(maximo * (FACTOR_NOCHE if self.es_noche() else FACTOR_DIA)))

    def tope_de(self, clase):
        """Tope de una especie suelta ahora (las de POBLACION_FIJA no cambian con la hora)."""
        if clase in self.maximos:
            return self.maximos[clase]
        return clase.MAXIMO if getattr(clase, "POBLACION_FIJA", False) else self.tope(clase.MAXIMO)

    def _ajustar_poblacion(self, dt, zona):
        """Al anochecer salen los nocturnos y las especies llegan a su tope de noche; al amanecer
        desaparecen los nocturnos. Cada AJUSTE_POBLACION_CADA s se quitan los que sobran, fuera de
        'zona' y sin estar peleando."""
        noche = self.es_noche()
        if noche != self._noche:
            self._noche = noche
            if noche:
                for clase in self.nocturnos:
                    if self.nivel >= clase.NIVEL:
                        for _ in range(self.maximos.get(clase, clase.MAXIMO) - sum(type(m) is clase for m in self.vivos)):
                            self._aparecer(clase, zona)
                for clase in self.especies:
                    if self.nivel >= clase.NIVEL:
                        for _ in range(self.tope_de(clase) - sum(type(m) is clase for m in self.vivos)):
                            self._aparecer(clase, zona)
                if self.nivel >= Goblin.NIVEL:
                    for _ in range(self.tope(self.max_cabanas) - len(self.cabanas)):
                        self._nueva_cabana(zona)
                if self.nivel >= Ogro.NIVEL:
                    for _ in range(self.tope(self.max_grupos_ogros) - len(self.ogros)):
                        self._nuevo_grupo_ogros(zona)
            else:
                self.vivos = [m for m in self.vivos if not getattr(m, "NOCTURNO", False)]
            self._t_poblacion = AJUSTE_POBLACION_CADA
        self._t_poblacion += dt
        if self._t_poblacion < AJUSTE_POBLACION_CADA:
            return
        self._t_poblacion = 0.0
        fuera = lambda m: not zona.collidepoint(m.posicion) and not m.alertado
        for clase in self.especies:
            sobran = sum(type(m) is clase for m in self.vivos) - self.tope_de(clase)
            if sobran > 0:
                candidatas = [m for m in self.vivos if type(m) is clase and fuera(m)]
                if clase is PlantaCarnivora:
                    # (09/12/2026) Sobra una al invocarla: se quita una al azar lejos del jugador
                    # CON su arbusto (antes quedaba un arbusto con una planta fantasma)
                    quitar = random.sample(candidatas, min(sobran, len(candidatas)))
                    for planta in quitar:
                        planta.retirar(self.fauna.vegetacion)
                else:
                    quitar = candidatas[:sobran]
                self.vivos = [m for m in self.vivos if m not in quitar]
        for cabana in list(self.cabanas):
            if len(self.cabanas) <= self.tope(self.max_cabanas):
                break
            if not zona.collidepoint(cabana.posicion) and all(fuera(g) for g in cabana.goblins):
                self.cabanas.remove(cabana)
                self.vivos = [m for m in self.vivos if m not in cabana.goblins]
        for grupo in list(self.ogros):
            if len(self.ogros) <= self.tope(self.max_grupos_ogros):
                break
            if all(fuera(m) for m in grupo.miembros):
                self.ogros.remove(grupo)
                self.vivos = [m for m in self.vivos if m not in grupo.miembros]

    def _punto_de_zona(self, zona, evitar=None, radio=25):
        """Hueco libre de una zona, fuera de 'evitar' y lejos de la casa. None si no lo encuentra."""
        limite, diseno = self.fauna.limite, DISENOS["principal"]
        rects, circulos = [], []
        if zona == "bosque o pradera":
            veg = self.fauna.vegetacion
            circulos = list(getattr(veg, "bosques", ())) + list(getattr(veg, "praderas", ()))
        elif zona == "bosque elfico":
            rects = [diseno.rect_absoluto(limite, r) for r in diseno.BOSQUE_SUR]
        elif zona == "montaña":
            m = diseno.rect_absoluto(limite, diseno.MONTANA_OESTE)
            rects = [pygame.Rect(m.right, m.top, CERCA_MONTANA, m.height)]
        elif zona == "rocas enanas":
            enanos = next(z for z in diseno.zonas if z["nombre"] == "Enanos")
            centro = diseno.absoluto(limite, enanos["u"], enanos["v"])
            rects = [r.rect.inflate(160, 160) for r in self.fauna.rocas
                     if getattr(r, "gigante", False) and (centro - r.rect.center).length() <= enanos["radio"]]
        for _ in range(200):
            if zona == "bosque":
                p = self.fauna._centro_manada(evitar)
            elif zona == "lejos":
                p = self.fauna._punto_mundo(evitar)
            elif circulos:
                centro, r = random.choice(circulos)
                p = pygame.Vector2(centro) + pygame.Vector2(random.uniform(0, r * 0.8), 0).rotate(random.uniform(0, 360))
            elif rects:
                r = random.choice(rects)
                p = pygame.Vector2(random.uniform(r.left, r.right), random.uniform(r.top, r.bottom))
            else:
                break
            if ((evitar is None or not evitar.collidepoint(p)) and self._libre(p, radio)
                    and (p - self.fauna.centro_mundo).length() >= DISTANCIA_CASA):
                return p
        return None

    def _nuevo_grupo_ogros(self, evitar=None, viejo=None):
        p = self._punto_de_zona("bosque", evitar, 60)
        if p is None:
            return
        if viejo is not None:
            self.ogros.remove(viejo)
        self.ogros.append(GrupoOgros(p))
        self.vivos += self.ogros[-1].poblar(self.nivel)

    def _libre(self, p, radio):
        zona = pygame.Rect(round(p.x - radio), round(p.y - radio), radio * 2, radio * 2)
        return (self.fauna.limite.dentro(p, radio) and not any(c.contiene(p) for c in self.fauna.charcos)
                and not any(r.rect.colliderect(zona) for r in self.fauna.rocas))

    def _aparecer(self, clase, evitar=None):
        """Uno nuevo de una especie suelta. Devuelve False si no hay sitio (ranas sin lago)."""
        if clase is RanaVenenosa:
            nuevo = self._nueva_rana(evitar)
        elif clase is PlantaCarnivora:
            arbusto = self.fauna.vegetacion.crear_carnivoro(evitar)
            nuevo = None if arbusto is None else PlantaCarnivora(arbusto, self.nivel >= clase.NIVEL_DEVORADORA)
        elif clase is EspirituAgua:
            nuevo = self._nuevo_espiritu_agua(evitar)
        elif clase.ZONA is not None:
            p = self._punto_de_zona(clase.ZONA, evitar)
            nuevo = None if p is None else clase(p.x, p.y)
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

    def _nuevo_espiritu_agua(self, evitar):
        """En un lago sin zona profunda, para poder llegar hasta el."""
        lagos = [c for c in self.fauna.charcos if c.radio >= PEZ_MIN_RADIO_LAGO and not getattr(c, "es_lago_profundo", False)
                 and (c.centro - self.fauna.centro_mundo).length() >= DISTANCIA_CASA
                 and (evitar is None or not evitar.collidepoint(c.centro))]
        if not lagos:
            return None
        lago = random.choice(lagos)
        return EspirituAgua(lago.centro.x, lago.centro.y, lago)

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
        for clase in self.especies:
            if self.nivel < clase.NIVEL:
                continue
            nombre = clase.__name__
            self._t_reaparicion[clase] = self._t_reaparicion.get(clase, 0.0) + dt * self.fauna._ritmo(nombre)
            if self._t_reaparicion[clase] < clase.REAPARICION:
                continue
            self._t_reaparicion[clase] = 0.0
            hay = sum(type(m) is clase for m in self.vivos)
            # los slimes solo vuelven si queda alguno de su tipo (los pequeños, de cualquiera)
            if issubclass(clase, SlimePequeno) and not any(isinstance(m, clase) for m in self.vivos):
                continue
            for _ in range(min(clase.REAPARECEN, self.tope_de(clase) - hay)):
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
        for grupo in list(self.ogros):
            if not any(m.vivo for m in grupo.miembros):
                grupo.t_vacio += dt
                if grupo.t_vacio >= grupo.REAPARICION:
                    self._nuevo_grupo_ogros(zona, grupo)

    # ---- Hongos (colonias, nubes e infeccion)
    def clase_hongo(self):
        """Hongo de las colonias nuevas: Micelio infectado o, desde su nivel, Abominacion Fungica."""
        return AbominacionFungica if self.nivel >= AbominacionFungica.NIVEL else MicelioInfectado

    def _hongos_de(self, clase):
        return sum(type(m) is clase and m.vivo for m in self.vivos)

    def _nueva_colonia(self, evitar=None):
        """Mancha de hongos limpia en un bosque o una pradera, lejos de las demas si se puede."""
        p = None
        for intento in range(40):
            p = self._punto_de_zona("bosque o pradera", evitar, ColoniaMicelio.RADIO)
            if p is None:
                return None
            if intento >= 20 or all((p - c.centro).length() >= COLONIA_SEPARACION for c in self.colonias):
                break
        colonia = ColoniaMicelio(p)
        self.colonias.append(colonia)
        return colonia

    def _nuevo_hongo(self, colonia, enterrado=True):
        p = colonia.punto_hongo()
        hongo = colonia.clase(p.x, p.y, colonia, enterrado)
        hongo.aplicar_hora(self.es_noche())
        colonia.hongos = colonia.hongos_vivos() + [hongo]
        self.vivos.append(hongo)
        return hongo

    def _poblar_colonia(self, colonia, clase=None, tope=True):
        """La colonia se infecta con sus hongos enterrados (sin pasar del tope de su clase)."""
        colonia.clase = clase or self.clase_hongo()
        colonia.armada = True
        colonia.t_reaparicion = 0.0
        cuantos = colonia.clase.POR_COLONIA
        if tope:
            cuantos = min(cuantos, colonia.clase.MAXIMO - self._hongos_de(colonia.clase))
        for _ in range(cuantos):
            self._nuevo_hongo(colonia)
        if not colonia.hongos:
            colonia.clase = None

    def invocar_colonia(self, centro, clase):
        """Colonia infectada en 'centro' (modo prueba de shadow498, sin mirar el tope)."""
        colonia = ColoniaMicelio(centro)
        self.colonias.append(colonia)
        self._poblar_colonia(colonia, clase, tope=False)
        return colonia

    def _actualizar_colonias(self, dt, jugador, zona, objetivos):
        """Evolucion a Abominacion (con todos enterrados), reaparicion en las colonias infectadas,
        infeccion de colonias limpias (si faltan) y trampas de las cercanas."""
        clase = self.clase_hongo()
        infectadas = 0
        for colonia in self.colonias:
            vivos = colonia.hongos_vivos()
            if not vivos:
                continue
            infectadas += 1
            if (self.evolucionan_hongos and colonia.clase is MicelioInfectado and clase is AbominacionFungica
                    and all(h.enterrado for h in vivos)):
                self.vivos = [m for m in self.vivos if m not in vivos]
                colonia.hongos = []
                self._poblar_colonia(colonia)
                continue
            if len(vivos) < colonia.clase.POR_COLONIA:
                colonia.t_reaparicion += dt
                if colonia.t_reaparicion >= colonia.clase.REAPARICION:
                    colonia.t_reaparicion = 0.0
                    if self._hongos_de(colonia.clase) < colonia.clase.MAXIMO:
                        self._nuevo_hongo(colonia)
            else:
                colonia.t_reaparicion = 0.0
            if zona.collidepoint(colonia.centro):
                colonia.actualizar(jugador, objetivos, self)
        if infectadas >= self.colonias_infectadas:
            self._t_infeccion = 0.0
            return
        self._t_infeccion += dt
        if self._t_infeccion >= clase.INFECCION:
            self._t_infeccion = 0.0
            limpias = [c for c in self.colonias if not c.infectada and not zona.collidepoint(c.centro)]
            if limpias:
                self._poblar_colonia(random.choice(limpias))

    def _contagio(self, o):
        c = self.contagios.get(id(o))
        if c is None:
            c = self.contagios[id(o)] = Contagio(o)
        return c

    def esporas(self, o, por_segundo, segundos):
        """Esporas infectadas: veneno (el normal, no acumulable) y marca de infeccion 'segundos' s."""
        aplicar_veneno(o, por_segundo * segundos, segundos)
        c = self._contagio(o)
        c.esporas = max(c.esporas, segundos)

    def veneno_nube(self, o, segundos):
        """Veneno de la nube (NUBE_DPS por segundo): va aparte del veneno normal y tambien infecta."""
        if getattr(o, "INMUNE_VENENO", False):
            return
        self._contagio(o).veneno = H.EfectoVeneno(NUBE_DPS * segundos, segundos)

    def _actualizar_contagios(self, dt):
        """Descuenta las esporas y aplica el veneno de la nube. Una sombra que muere infectada se
        convierte aqui; el jugador y los NPC, desde el mundo (infectar_muerte)."""
        for clave, c in list(self.contagios.items()):
            infectado = c.infectado
            c.esporas = max(0.0, c.esporas - dt)
            if c.veneno is not None:
                c.veneno.actualizar(dt, c.obj)
                if not c.veneno.activo:
                    c.veneno = None
            if getattr(c.obj, "vida", 1) <= 0:
                if isinstance(c.obj, H.EntidadInvocada):
                    del self.contagios[clave]
                    if infectado:
                        self._nacer_hongo(c.obj.posicion)
                continue                                    # un personaje muerto lo cobra el mundo
            if not c.infectado:
                del self.contagios[clave]

    def infectar_muerte(self, o):
        """'o' murio: si tenia Esporas infectadas o el veneno de la nube se convierte en hongo. True si nacio."""
        c = self.contagios.pop(id(o), None)
        return c is not None and c.infectado and self._nacer_hongo(o.posicion)

    def _nacer_hongo(self, punto):
        """Colonia infectada nueva en 'punto' con un hongo despierto, si su clase no ha llegado al tope."""
        clase = self.clase_hongo()
        if self._hongos_de(clase) >= clase.MAXIMO:
            return False
        colonia = ColoniaMicelio(punto)
        colonia.clase = clase
        self.colonias.append(colonia)
        self._nuevo_hongo(colonia, enterrado=False).alertado = False
        return True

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
            m.al_morir(self)
            clase, cuantos = getattr(m, "HIJOS", None) or (None, 0)
            for i in range(cuantos):
                p = m.posicion + pygame.Vector2(m.radio, 0).rotate(360 * i / cuantos)
                hijo = clase(p.x, p.y)
                hijo.alertado = True
                self.vivos.append(hijo)

    def actualizar(self, dt, jugador, zona, hostiles):
        # no pelean con los demas animales (los zorros hambrientos van en 'hostiles') ni con los
        # elfos oscuros (Mapa Elfico)
        objetivos = [o for o in hostiles if not isinstance(o, AnimalCombatible) and not getattr(o, "aliado_monstruos", False)]
        for m in list(self.vivos):              # el tigre añade sus clones
            if zona.collidepoint(m.posicion):
                m.actualizar(dt, jugador, objetivos, self)
        for impacto in self.impactos:
            impacto.actualizar(dt, objetivos)
        self.impactos = [i for i in self.impactos if i.activo]
        self._lobos = [o for o in objetivos if es_lobo(o)] + [m for m in self.vivos if isinstance(m, LoboMascota) and m.vivo]
        for man in getattr(self.fauna, "manadas", ()):
            self._lobos += [l for l in man.lobos if l.vivo and zona.collidepoint(l.posicion)]
        self._lobos += [l for l in getattr(self.fauna, "lobos_solitarios", ()) if l.vivo and zona.collidepoint(l.posicion)]
        for orbe in self.orbes:
            orbe.actualizar(dt, jugador)
            if not orbe.activo and getattr(orbe, "texto", None):
                self.avisos.append(orbe.texto)
        self.orbes = [o for o in self.orbes if o.activo]
        humanos = [o for o in objetivos if es_humano(o)]
        for terror in self.terrores:
            terror.actualizar(dt, humanos)
        self.terrores = [t for t in self.terrores if t.activa]
        self._actualizar_proyectiles(dt, objetivos)
        self._actualizar_colonias(dt, jugador, zona, objetivos)
        tocables = objetivos + ([] if any(o is jugador for o in objetivos) else [jugador])
        for nube in self.nubes:
            nube.actualizar(dt, tocables)
        self.nubes = [n for n in self.nubes if n.activo]
        self._actualizar_contagios(dt)
        self._reaparecer(dt, zona)
        self._ajustar_poblacion(dt, zona)

    def actualizar_corrupcion(self, jugador):
        """Con Darkness corrompida del todo, el jugador se divide y pelea con su otra mitad. Devuelve lo
        que acaba de pasar ("divide", "vence") o None."""
        demonio = self.corrupto
        if jugador.arma_corrupta() is None:
            self.quitar_corrupto()              # ya no la lleva (recupero otra tumba)
        elif demonio is None:
            self.corrupto = DemonioCorrupto(jugador)
            self.vivos.append(self.corrupto)
            return "divide"
        elif not demonio.vivo:
            self.corrupto = None
            jugador.vencer_corrupcion(demonio.mitad)
            return "vence"
        elif (demonio.posicion - jugador.posicion).length() > demonio.PIERDE:
            demonio.acercarse()
        return None

    def quitar_corrupto(self):
        if self.corrupto is not None:
            self.vivos = [m for m in self.vivos if m is not self.corrupto]
            self.corrupto = None

    def lobo_cerca(self, punto, distancia):
        """El lobo mas cercano a menos de 'distancia' px (de la fauna, invocado o semihumano), o None."""
        cerca = [l for l in self._lobos if (l.posicion - punto).length() <= distancia]
        return min(cerca, key=lambda l: (l.posicion - punto).length_squared()) if cerca else None

    def tomar_avisos(self):
        avisos, self.avisos = self.avisos, []
        return avisos

    def lanzar_onda(self, onda):
        self.fauna.rugidos.append(onda)

    def lanzar_terror(self, onda):
        self.terrores.append(onda)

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
                self._parar(p)
                continue
            for o in objetivos:
                if (o.posicion - p.posicion).length() <= getattr(o, "radio", 10) + p.radio:
                    self._parar(p)
                    self._impactar(autor, p, o)
                    break
        self.proyectiles = [(a, p) for a, p in self.proyectiles if p.activo]

    def _parar(self, p):
        if hasattr(p, "impactar"):
            p.impactar()                        # la Estrella Ignea explota
        p.activo = False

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
        aplicado = objetivo.recibir_dano(dano, p.tipo_dano)
        if aplicado and getattr(p, "anula_escudo", False):
            anular_escudo_magico(objetivo)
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
        return [m for m in self.vivos if m.vivo and not m.invisible and zona.collidepoint(m.posicion)]

    def cabanas_cerca(self, vista):
        zona = vista.inflate(MARGEN_CULL * 2, MARGEN_CULL * 2)
        return [c for c in self.cabanas if c.vivo and zona.collidepoint(c.posicion)]

    def olvidar_objetivos(self, objetivos=()):
        """Nadie persigue a nadie; 'objetivos' (el jugador muerto o salvado y sus sombras) dejan de
        estar infectados."""
        for m in self.vivos:
            m.alertado = False
        for o in objetivos:
            self.contagios.pop(id(o), None)

    def dibujar(self, pantalla, vista, desplazamiento):
        zona = vista.inflate(MARGEN_CULL * 2, MARGEN_CULL * 2)
        for colonia in self.colonias:
            if zona.collidepoint(colonia.centro):
                colonia.dibujar(pantalla, desplazamiento)
        for impacto in self.impactos:
            impacto.dibujar(pantalla, desplazamiento)
        for orbe in self.orbes:
            if zona.collidepoint(orbe.centro):
                orbe.dibujar(pantalla, desplazamiento)
        for terror in self.terrores:
            terror.dibujar(pantalla, desplazamiento)
        for m in self.vivos:
            if zona.collidepoint(m.posicion):
                m.dibujar_efectos(pantalla, desplazamiento)
        for o in self.cabanas_cerca(vista) + self.cerca(zona):
            o.dibujar(pantalla, desplazamiento)
        for _, p in self.proyectiles:
            p.dibujar(pantalla, desplazamiento)
        for nube in self.nubes:
            if zona.collidepoint(nube.centro):
                nube.dibujar(pantalla, desplazamiento)

    def dibujar_brillo(self, pantalla, vista, desplazamiento):
        """De noche, encima de la oscuridad: las colonias infectadas brillan morado azulado y las
        limpias azul (solo se ven ellas: no iluminan alrededor)."""
        if not self.es_noche():
            return
        zona = vista.inflate(ColoniaMicelio.RADIO * 2, ColoniaMicelio.RADIO * 2)
        for colonia in self.colonias:
            if zona.collidepoint(colonia.centro):
                colonia.dibujar_brillo(pantalla, desplazamiento)
