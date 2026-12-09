"""Expansiones de dominio (Fase H): diseño en Documentacion/Planes/Futuro/03_Dominios.md.

- Se consiguen en el Gacha desde el nivel 50 (gacha.py); solo se tiene uno y va en la tecla [5]
  (Personaje.dominio). Nivel máximo 3, con puntos.
- La misma tecla lo activa y lo desactiva; al terminar, [2] [3] [4] [5] quedan bloqueadas CASTIGO s.
- factor(clave): por cuánto multiplica las estadísticas del portador (Personaje.factor_dominio).
- Vacío infinito trae además tres habilidades propias: Azul, Rojo y Barrera infinita.
"""
import math
import random
import pygame
from juego.equipo import habilidades as H
from juego.nucleo.ciclo_dia import DURACION_DIA
from juego.nucleo.limite_mundo import LIMITE

CASTIGO = 199.0                         # s que bloquea tus habilidades al terminar
TECLAS_CASTIGO = ("2", "3", "4", "5")


def _distancia_rect(punto, rect):
    """Distancia de un punto al rectángulo (0 si está dentro)."""
    return math.hypot(punto.x - max(rect.left, min(punto.x, rect.right)),
                      punto.y - max(rect.top, min(punto.y, rect.bottom)))


def _caja(centro, radio):
    r = math.ceil(radio)
    return pygame.Rect(round(centro.x) - r, round(centro.y) - r, r * 2, r * 2)


def destruir(ctx, centro, radio, todo=False):
    """Rompe las rocas, arbustos y árboles del círculo. Con 'todo' también las cuevas de oso (con su
    oso) y los lagos. La casa y las montañas no se rompen nunca."""
    zona, veg = _caja(centro, radio), ctx.vegetacion
    rocas = [r for r in ctx.obstaculos.rocas_en(zona)
             if not getattr(r, "indestructible", False) and (todo or not getattr(r, "es_cueva", False))
             and _distancia_rect(centro, r.rect) <= radio]
    arboles = [a for a in ctx.obstaculos.arboles_en(zona) if not getattr(a, "indestructible", False)
               and (a.centro - centro).length() <= radio + a.radio_tronco]
    arbustos = [a for a in ctx.obstaculos.arbustos_en(zona) if any((c - centro).length() <= radio + r for c, r in a.circulos)]
    rotos = rocas + arboles + arbustos
    if rotos:
        ids = {id(o) for o in rotos}
        for lista in (ctx.rocas, veg.arboles, veg.arbustos):
            lista[:] = [o for o in lista if id(o) not in ids]
        veg.liberar_obstaculos(rotos)
        ctx.obstaculos.quitar(rotos)
    if not todo:
        return
    for oso in ctx.fauna.osos:
        if any(oso.roca is r for r in rocas):
            oso.sin_cueva = True
            oso.recibir_dano(oso.vida_max * 2, "magico")
    for charco in ctx.charcos:
        if any((c - centro).length() <= radio + r for c, r in charco.circulos):
            charco.evaporar(centro, radio)
            ctx.fauna.quitar_fauna_acuatica(centro, radio)
            ctx.cambios_fondo.append(charco.rect.clip(zona))


# -----------------------------
# BASE COMUN
# -----------------------------
class Dominio(H.HabilidadBase):
    REQUISITO = None                    # habilidad cuya potenciada hay que tener (None = ninguna)
    PESO = 10                           # en el sorteo del Gacha
    COSTES_MEJORA = (10, 20)            # puntos para el nivel 2 y el 3
    NOMBRE = DESCRIPCION = ""
    COSTE = 0
    cuenta_para_combo = False           # tenerlo activo no encarece las demás habilidades
    mundo_propio = False                # dentro no existe el mapa (Vacío infinito)

    def __init__(self):
        super().__init__(self.NOMBRE, self.DESCRIPCION, self.COSTE, 0.0, 0.0, pygame.K_5, "5")
        self.nivel_max = 3
        self.costo_mejora = self.COSTES_MEJORA[0]
        self.habilidades_propias = []

    def _por_nivel(self, valores):
        return valores[self.nivel - 1]

    def _ajustar_costo_mejora(self):
        self.costo_mejora = self.COSTES_MEJORA[min(self.nivel, len(self.COSTES_MEJORA)) - 1]

    def factor(self, clave):
        """Multiplicador de 'vida', 'energia', 'escudos', 'dano', 'velocidad' o 'cadencia'."""
        return 1.0

    def medidor(self):
        """(texto, 0-1) del contador del panel mientras está activo."""
        return f"{self.tiempo_restante_activo:.1f}s", self.tiempo_restante_activo / max(0.1, self.duracion_activa)

    def intentar_activar(self, jugador):
        if self.estado == "ACTIVA":
            self.terminar_activo(jugador)
            return True
        return super().intentar_activar(jugador)

    def terminar_activo(self, jugador):
        """Se acaba (o lo apagas): tus habilidades quedan bloqueadas."""
        self.estado = "LISTA"
        self.tiempo_restante_activo = 0.0
        for tecla in TECLAS_CASTIGO:
            jugador.bloquear_habilidad(tecla, CASTIGO)

    def interrumpir(self, jugador):
        """El portador murió."""
        if self.estado == "ACTIVA":
            self.terminar_activo(jugador)

    def al_usar_afortunado(self, jugador):
        pass


# -----------------------------
# TEMPLO DEL MAL (Desmantelar)
# -----------------------------
class OndaDominio:
    """Anillo que se abre desde el centro y golpea una vez a cada enemigo que alcanza."""

    def __init__(self, golpe, color, grosor):
        self.golpe, self.color, self.grosor = golpe, color, grosor
        self.radio = 0.0
        self.golpeados = set()

    def actualizar(self, dt, centro, alcance, enemigos):
        self.radio = min(alcance, self.radio + TemploDelMal.VELOCIDAD_ONDA * dt)
        for e in enemigos:
            if (id(e) not in self.golpeados and getattr(e, "vivo", True)
                    and (e.posicion - centro).length() - e.radio <= self.radio):
                self.golpeados.add(id(e))
                self.golpe(e)


class TemploDelMal(Dominio):
    """Sin barrera. Desde el centro salen ondas con las propiedades de Desmantelar al máximo y, al
    final, una explosión con las de Estrella Ígnea al máximo que arrasa el mapa."""
    NOMBRE, REQUISITO, COSTE = "Templo del mal", "Cortar", 200
    DESCRIPCION = "Ondas de Desmantelar desde un templo y una explosión final de Estrella Ígnea que lo destruye todo."
    ONDAS, RADIOS = (6, 8, 10), (600, 800, 1000)
    ESPERA, INTERVALO, CARGA = 1.0, 0.5, 3.0      # s hasta la primera onda, entre ondas y hasta la explosión
    VELOCIDAD_ONDA = 600.0                        # px/s
    LAPIDAS = ((-34, 8, 30, 44, 18), (32, 10, 30, 42, -20), (-12, 14, 28, 40, 6),
               (14, -6, 32, 50, -8), (-6, -24, 34, 54, 3))      # x, y, ancho, alto y giro de cada tumba

    def __init__(self):
        super().__init__()
        self.centro = pygame.Vector2()
        self.t = 0.0
        self.ondas = []
        self.lanzadas = 0
        self.exploto = False
        self._desmantelar = H.al_maximo(H.Cortar, True)
        self._estrella = H.al_maximo(H.CargaDeFuego, True)

    @property
    def radio(self):
        return self._por_nivel(self.RADIOS)

    @property
    def t_explosion(self):
        return self.ESPERA + self.INTERVALO * (self._por_nivel(self.ONDAS) - 1) + self.CARGA

    def resumen(self):
        return f"{self._por_nivel(self.ONDAS)} ondas de {self._desmantelar.dano} · R{self.radio} · Explosión final"

    def ejecutar_activacion(self, jugador):
        self.centro = pygame.Vector2(jugador.posicion)
        self.t, self.ondas, self.lanzadas, self.exploto = 0.0, [], 0, False
        self.duracion_activa = self.t_explosion + self.radio / self.VELOCIDAD_ONDA + 0.2
        super().ejecutar_activacion(jugador)

    def terminar_activo(self, jugador):
        super().terminar_activo(jugador)
        self.ondas = []

    def actualizar_mundo(self, dt, jugador, ctx, enemigos):
        if self.estado != "ACTIVA":
            return
        self.t += dt
        while self.lanzadas < self._por_nivel(self.ONDAS) and self.t >= self.ESPERA + self.INTERVALO * self.lanzadas:
            self.lanzadas += 1
            self.ondas.append(OndaDominio(lambda e: self._cortar(e, jugador), (225, 40, 50), 4))
        zona = _caja(self.centro, self.radio)
        if self.t >= self.t_explosion and not self.exploto:
            self.exploto = True
            self.ondas.append(OndaDominio(lambda e: self._quemar(e, jugador), (255, 150, 40), 14))
            destruir(ctx, self.centro, self.radio, todo=True)
            ctx.vegetacion.quemados.append((pygame.Vector2(self.centro), self.radio))
            ctx.cambios_fondo.append(zona)
        # El círculo es más grande que la pantalla: también los animales que no se ven
        vistos = {id(e) for e in enemigos}
        objetivos = [e for e in enemigos + [a for a in ctx.fauna.animales_con_vida(zona) if id(a) not in vistos]
                     if (e.posicion - self.centro).length() - e.radio <= self.radio]
        for onda in self.ondas:
            onda.actualizar(dt, self.centro, self.radio, objetivos)
        self.ondas = [o for o in self.ondas if o.radio < self.radio]

    def _cortar(self, e, jugador):
        """Golpe de Desmantelar: el combustible que deja dura hasta que termine el dominio."""
        e.recibir_dano(H.potenciar_magico(jugador, self._desmantelar.dano), "magico", e.posicion - self.centro)
        H.anular_escudo_magico(e)
        if hasattr(e, "recibir_corte"):
            e.recibir_corte()
        if not getattr(e, "es_tumba", False):
            jugador.combustible.pegar(e, self.duracion_activa)

    def _quemar(self, e, jugador):
        tope = self._estrella.tier_max
        dano = round(self._estrella.dano_base * self._estrella.MULT_CARGA[tope], 1)
        e.recibir_dano(H.potenciar_magico(jugador, dano), "magico", e.posicion - self.centro)
        if hasattr(e, "quemadura"):
            H.aplicar_quemadura(e, self._estrella.QUEMADURA_DANO, self._estrella.QUEMADURA_ESTRELLA[tope])
        H.encender_combustible(e, dano)

    def dibujar_suelo(self, pantalla, desplazamiento=(0, 0)):
        if self.estado != "ACTIVA":
            return
        c = self.centro - pygame.Vector2(desplazamiento)
        pygame.draw.circle(pantalla, (210, 20, 30), c, self.radio, 5)
        for dx, dy, ancho, alto, giro in self.LAPIDAS:
            lapida = pygame.Surface((ancho, alto), pygame.SRCALPHA)
            for color, borde in (((26, 8, 12), 0), ((190, 20, 30), 3)):
                pygame.draw.rect(lapida, color, lapida.get_rect(), borde, border_top_left_radius=ancho // 2,
                                 border_top_right_radius=ancho // 2)
            for ojo in (-5, 5):
                pygame.draw.circle(lapida, (230, 50, 50), (ancho // 2 + ojo, alto // 3), 3)
            pygame.draw.lines(lapida, (150, 15, 25), False, [(6, alto - 14), (ancho // 2, alto - 20), (ancho - 6, alto - 12)], 2)
            lapida = pygame.transform.rotate(lapida, giro)
            pantalla.blit(lapida, lapida.get_rect(center=c + pygame.Vector2(dx, dy)))

    def dibujar_ondas(self, pantalla, desplazamiento=(0, 0)):
        c = self.centro - pygame.Vector2(desplazamiento)
        for onda in self.ondas:
            pygame.draw.circle(pantalla, onda.color, c, max(2, round(onda.radio)), onda.grosor)
        carga = 1.0 - (self.t_explosion - self.t) / self.CARGA
        if self.estado == "ACTIVA" and 0 < carga < 1:
            pygame.draw.circle(pantalla, (255, 110, 20), c, 8 + round(60 * carga))
            H.dibujar_estrella(pantalla, c, 6 + round(50 * carga))


def dibujar_quemados(superficie, vista, desplazamiento, quemados):
    """Huecos negros que dejó el Templo del mal (parte del fondo fijo)."""
    for centro, radio in quemados:
        if _distancia_rect(centro, vista) > radio:
            continue
        capa = pygame.Surface(superficie.get_size(), pygame.SRCALPHA)
        c = centro - pygame.Vector2(desplazamiento)
        pygame.draw.circle(capa, (30, 18, 14, 150), c, radio)
        pygame.draw.circle(capa, (14, 10, 10, 225), c, round(radio * 0.96))
        superficie.blit(capa, (0, 0))


# -----------------------------
# JACKPOT (Afortunado)
# -----------------------------
class JackPot(Dominio):
    """Cada uso de Afortunado suma PASO de probabilidad y sortea si entras; al entrar vuelve a 0."""
    NOMBRE, REQUISITO = "JackPot", "Golpe de Suerte"
    DESCRIPCION = "Afortunado puede meterte en JackPot: vida, escudos y energía por segundo y todo tu cuerpo mejorado."
    PASO = 0.09
    BONOS, DURACIONES = (0.33, 0.55, 0.77), (33.0, 55.0, 77.0)
    EXTRA_MAXIMO = 1.0                  # al nivel 3 la vida máxima y la energía por segundo llegan al 177 %

    def __init__(self):
        super().__init__()
        self.probabilidad = 0.0
        self._t = 0.0
        self._disparos = (H.al_maximo(H.DisparoVeloz), H.al_maximo(H.DisparoVeloz, True))

    @property
    def bono(self):
        return self._por_nivel(self.BONOS)

    @property
    def bono_mayor(self):
        return self.bono + (self.EXTRA_MAXIMO if self.nivel == self.nivel_max else 0.0)

    def factor(self, clave):
        if self.estado != "ACTIVA":
            return 1.0
        return 1.0 + (self.bono_mayor if clave == "vida" else self.bono)

    def resumen(self):
        return f"Prob. {self.probabilidad * 100:.0f}% · {self._por_nivel(self.DURACIONES):.0f}s · +{self.bono * 100:.0f}% a todo"

    def intentar_activar(self, jugador):
        if self.estado == "ACTIVA":
            return super().intentar_activar(jugador)
        self.mensaje_alerta, self.tiempo_alerta = "Se activa usando Afortunado", 2.0
        return False

    def al_usar_afortunado(self, jugador):
        self.probabilidad = min(1.0, round(self.probabilidad + self.PASO, 2))
        if random.random() < self.probabilidad:
            self.probabilidad = 0.0
            self.duracion_activa = self._por_nivel(self.DURACIONES)
            self.ejecutar_activacion(jugador)
            self.mensaje_alerta, self.tiempo_alerta = "¡JACKPOT!", 3.0

    def actualizar(self, dt, jugador):
        super().actualizar(dt, jugador)
        for disparo in self._disparos:
            disparo.actualizar(dt, jugador)
        if self.estado != "ACTIVA":
            return
        # Con el ataque mantenido, además dispara: Ráfaga Veloz o, si no hay suerte, Disparo Veloz
        if jugador.mantiene_ataque and not jugador.controlado and all(d.estado == "LISTA" for d in self._disparos):
            self._disparos[random.random() < self.bono].ejecutar_activacion(jugador)
        self._t += dt
        if self._t < 1.0:
            return
        self._t -= 1.0
        jugador.curar(jugador.vida_max * self.bono)
        jugador.energia = min(jugador.energia_max, jugador.energia + round(jugador.energia_max * self.bono_mayor))
        jugador.escudo = min(jugador.escudo_max, round(jugador.escudo + jugador.escudo_max * self.bono, 2))
        if jugador.anulacion_escudo_magico <= 0:
            jugador.escudo_magico = min(jugador.escudo_magico_max,
                                        round(jugador.escudo_magico + jugador.escudo_magico_max * self.bono, 2))

    def dibujar_aura(self, pantalla, jugador, desplazamiento=(0, 0)):
        c = jugador.posicion - pygame.Vector2(desplazamiento)
        t = pygame.time.get_ticks() / 1000.0
        pygame.draw.circle(pantalla, (255, 215, 0), c, jugador.radio + 6, 2)
        for i in range(8):
            ang = math.tau * i / 8 + t * 2
            p = c + pygame.Vector2(math.cos(ang), math.sin(ang)) * (jugador.radio + 12 + 4 * math.sin(t * 6 + i))
            pygame.draw.circle(pantalla, (255, 215, 0) if i % 2 else (60, 220, 100), p, 4)


# -----------------------------
# EL UNICO (Fuerza Colosal)
# -----------------------------
class ElUnico(Dominio):
    """Siempre activo: tus estadísticas siguen al sol (máximo al mediodía, peores de noche)."""
    NOMBRE, REQUISITO = "El Único", "Burst de Fuerza"
    DESCRIPCION = "Siempre activo: tu poder sube con el sol, es insuperable un minuto al mediodía y baja de noche."
    MANANA, MEDIODIA, NOCHE = (1.5, 2.0, 2.5), (2.5, 3.5, 5.0), (0.7, 0.8, 0.9)
    VIDA_MEDIODIA = (2.5, 3.5, 10.0)
    MINUTO = 60.0                       # s que dura el mediodía, en el centro del día
    INICIO_MEDIODIA = (DURACION_DIA - MINUTO) / 2
    TOPE_AGIL = 2.0                     # velocidad y cadencia
    ESCALONES = 20                      # el multiplicador cambia de 1/20 en 1/20

    def __init__(self):
        super().__init__()
        self.estado = "ACTIVA"
        self.tiempo_restante_activo = math.inf
        self.hora = 0.0

    @property
    def es_mediodia(self):
        return 0 <= self.hora - self.INICIO_MEDIODIA <= self.MINUTO

    @property
    def multiplicador(self):
        if self.hora >= DURACION_DIA:
            return self._por_nivel(self.NOCHE)
        if self.es_mediodia:
            return self._por_nivel(self.MEDIODIA)
        avance = min(self.hora, DURACION_DIA - self.hora) / self.INICIO_MEDIODIA
        return round((1.0 + (self._por_nivel(self.MANANA) - 1.0) * avance) * self.ESCALONES) / self.ESCALONES

    def factor(self, clave):
        if clave == "vida" and self.es_mediodia:
            return self._por_nivel(self.VIDA_MEDIODIA)
        return min(self.TOPE_AGIL, self.multiplicador) if clave in ("velocidad", "cadencia") else self.multiplicador

    def medidor(self):
        return f"x{self.multiplicador:g}", self.multiplicador / self._por_nivel(self.MEDIODIA)

    def resumen(self):
        return f"Mediodía x{self._por_nivel(self.MEDIODIA):g} · Noche x{self._por_nivel(self.NOCHE):g}"

    def intentar_activar(self, jugador):
        self.mensaje_alerta, self.tiempo_alerta = "Siempre está activo", 2.0
        return False

    def interrumpir(self, jugador):
        pass

    def actualizar(self, dt, jugador):
        super().actualizar(dt, jugador)
        self.hora = jugador.hora_dia

    def dibujar_aura(self, pantalla, jugador, desplazamiento=(0, 0)):
        if self.multiplicador <= 1.0:
            return
        c = jugador.posicion - pygame.Vector2(desplazamiento)
        r = jugador.radio + round(8 * min(self.multiplicador, 4.0) + 2 * math.sin(pygame.time.get_ticks() / 120.0))
        capa = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(capa, (255, 130, 20, 80), (r, r), r)
        if self.es_mediodia:
            pygame.draw.circle(capa, (230, 30, 20, 130), (r, r), round(r * 0.75))
        pantalla.blit(capa, c - pygame.Vector2(r, r))


# -----------------------------
# VACIO INFINITO
# -----------------------------
class VacioInfinito(Dominio):
    """Con barrera: encierra a quien esté cerca, lo paraliza y le hace daño cada segundo. Mientras
    dura no hay recargas y las estadísticas básicas se multiplican."""
    NOMBRE, PESO = "Vacío infinito", 1
    DESCRIPCION = "Encierra y paraliza a todos a tu alrededor. Sin recargas y con las estadísticas multiplicadas."
    mundo_propio = True
    RADIOS, DANOS, FACTORES = (300, 400, 500), (33, 66, 99), (3.0, 6.0, 9.0)
    ESPERA = 1.0                        # s hasta paralizar
    PARALISIS = 0.5                     # s de cada renovación de la parálisis
    COSTE_SEGUNDO = 1
    # Pasivas del infinito (se pierden durante el castigo)
    REGENERACION = 1                    # energía por segundo
    CURACION = 9                        # vida por segundo mientras cargas Rojo (cuesta 1 de energía)
    DURACION_PASIVA = 9.0               # s de la potencia (al lanzar Azul) y de la velocidad (Vacío Púrpura)
    POTENCIA, VELOCIDAD = 9.0, 2.99

    def __init__(self):
        super().__init__()
        self.centro = pygame.Vector2()
        self.atrapados = None           # quién está dentro (se decide al activarlo)
        self.t = 0.0
        self.t_potencia = self.t_velocidad = 0.0
        self._t_segundo = 0.0
        self._cielo = None
        self.habilidades_propias = [Azul(self), Rojo(self), BarreraInfinita()]

    @property
    def radio(self):
        return self._por_nivel(self.RADIOS)

    def factor(self, clave):
        if clave == "dano":
            return self.POTENCIA if self.t_potencia > 0 else 1.0
        if clave == "velocidad":
            return self.VELOCIDAD if self.t_velocidad > 0 else 1.0
        return self._por_nivel(self.FACTORES) if self.estado == "ACTIVA" and clave != "cadencia" else 1.0

    def medidor(self):
        return f"{self.t:.0f}s", 1.0

    def resumen(self):
        return f"R{self.radio} · {self._por_nivel(self.DANOS)} de daño/s · Estadísticas x{self._por_nivel(self.FACTORES):g}"

    def ejecutar_activacion(self, jugador):
        super().ejecutar_activacion(jugador)
        self.tiempo_restante_activo = math.inf
        self.centro = pygame.Vector2(jugador.posicion)
        self.t, self.atrapados = 0.0, None

    def terminar_activo(self, jugador):
        super().terminar_activo(jugador)
        self.t_potencia = self.t_velocidad = 0.0

    def actualizar(self, dt, jugador):
        super().actualizar(dt, jugador)
        self.t_potencia = max(0.0, self.t_potencia - dt)
        self.t_velocidad = max(0.0, self.t_velocidad - dt)
        if self.estado == "ACTIVA":
            for h in jugador.habilidades:
                if h.estado == "COOLDOWN":
                    h.tiempo_restante_cooldown = 0.0
        elif self.tecla_str in jugador.bloqueos:
            return
        self._t_segundo += dt
        if self._t_segundo < 1.0:
            return
        self._t_segundo -= 1.0
        energia = jugador.energia + self.REGENERACION - (self.COSTE_SEGUNDO if self.estado == "ACTIVA" else 0)
        if self.habilidades_propias[1].cargando and jugador.vida < jugador.vida_max and energia >= self.COSTE_SEGUNDO:
            jugador.curar(self.CURACION)
            energia -= self.COSTE_SEGUNDO
        jugador.energia = min(jugador.energia_max, energia)

    def actualizar_mundo(self, dt, jugador, ctx, enemigos):
        if self.estado != "ACTIVA":
            return
        cuerpos = [e for e in enemigos if getattr(e, "vivo", True) and not getattr(e, "es_tumba", False)]
        if self.atrapados is None:
            self.atrapados = [e for e in cuerpos if (e.posicion - self.centro).length() <= self.radio]
        # La barrera: los de dentro no salen y los de fuera no entran
        dentro = {id(e) for e in self.atrapados}
        for e in cuerpos + [jugador]:
            if getattr(e, "masa", 1) == math.inf:       # el maniqui no se mueve de su sitio
                continue
            d = e.posicion - self.centro
            normal = d.normalize() if d.length() else pygame.Vector2(1, 0)
            if id(e) in dentro or e is jugador:
                if d.length() > self.radio - e.radio:
                    e.posicion = self.centro + normal * (self.radio - e.radio)
            elif d.length() < self.radio + e.radio:
                e.posicion = self.centro + normal * (self.radio + e.radio)
        antes, self.t = self.t, self.t + dt
        if self.t < self.ESPERA:
            return
        tic = math.floor(self.t) > math.floor(antes)
        for e in self.atrapados:
            if not getattr(e, "vivo", True):
                continue
            efecto = getattr(e, "inmovilizado", None)
            if efecto is None or efecto.restante < self.PARALISIS / 2:
                H.aplicar_inmovilizacion(e, self.PARALISIS)
            if tic:
                e.recibir_dano(self._por_nivel(self.DANOS), "magico")

    def dibujar_aura(self, pantalla, jugador, desplazamiento=(0, 0)):
        """Halo claro: sin el, el personaje no se distingue sobre el agujero negro."""
        pygame.draw.circle(pantalla, (150, 120, 215), jugador.posicion - pygame.Vector2(desplazamiento), jugador.radio + 7)

    def _dibujar_cielo(self):
        """El espacio con estrellas y un agujero negro en el centro."""
        r = self.radio
        sup = pygame.Surface((r * 2, r * 2))
        for k in range(30):
            f = 1.0 - k / 30
            pygame.draw.circle(sup, (round(8 + 42 * f ** 2), round(4 + 10 * f ** 2), round(22 + 70 * f ** 2)), (r, r), round(r * f))
        rng = random.Random(7)
        for _ in range(r):
            brillo = rng.randint(110, 255)
            pygame.draw.circle(sup, (brillo, brillo, 255), (rng.randrange(r * 2), rng.randrange(r * 2)), rng.choice((1, 1, 1, 2)))
        for k, color in enumerate(((70, 30, 120), (150, 90, 230), (235, 215, 255), (0, 0, 0))):
            pygame.draw.circle(sup, color, (r, r), round(r * (0.30 - 0.03 * k)))
        return sup

    def dibujar_suelo(self, pantalla, desplazamiento=(0, 0)):
        if self.estado != "ACTIVA":
            return
        if self._cielo is None or self._cielo.get_width() != self.radio * 2:
            self._cielo = self._dibujar_cielo()
        pantalla.blit(self._cielo, self.centro - pygame.Vector2(desplazamiento) - pygame.Vector2(self.radio, self.radio))

    def dibujar_explosiones(self, pantalla, desplazamiento=(0, 0)):
        """Lo de fuera de la barrera no se ve."""
        if self.estado != "ACTIVA":
            return
        c = self.centro - pygame.Vector2(desplazamiento)
        fuera = round(pygame.Vector2(pantalla.get_size()).length())
        pygame.draw.circle(pantalla, (6, 3, 16), c, self.radio + fuera, fuera)
        pygame.draw.circle(pantalla, (130, 80, 230), c, self.radio, 4)


# -----------------------------
# HABILIDADES DEL INFINITO
# -----------------------------
class Esfera:
    """Esfera lanzada de Azul, Rojo o Vacío Púrpura."""

    def __init__(self, jugador, radio, velocidad, dano, color):
        self.direccion = _frente(jugador)
        self.posicion = jugador.posicion + self.direccion * (jugador.radio + radio)
        self.radio, self.velocidad, self.dano, self.color = radio, velocidad, dano, color
        self.activa = True
        self.bloqueo = None             # [quien la para con su arma, s que quedan]
        self.golpeados = set()


def _frente(personaje):
    rad = math.radians(personaje.angulo)
    return pygame.Vector2(math.sin(rad), -math.cos(rad))


class EsferaInfinita(H.HabilidadBase):
    """Base de Azul y Rojo: se mantiene la tecla para cargarla (hasta 5 s) y se suelta para lanzarla.
    Con las dos al nivel máximo y cargadas del todo a la vez, se funden en el Vacío Púrpura."""
    NIVEL_MAX, PUNTOS = 10, 3
    DANO_NIVEL = 50
    TIEMPO_MAX_CARGA, BONO_SEGUNDO = 5.0, 0.10
    COSTE_SEGUNDO, RECARGA = 1, 1.0
    VELOCIDAD = 10.0                    # px por fotograma (la de Carga de Fuego)
    ALCANCE_FUERZA, FUERZA = 110, 60.0  # px alrededor de la esfera y px/s con los que atrae o repele
    SEGUNDOS_BLOQUEO, FRACCION_BLOQUEO, VELOCIDAD_BLOQUEO = 5.0, 0.20, 1.0
    PURPURA_DANO, PURPURA_RECARGA, PURPURA_VELOCIDAD = 9999, 9.0, 24.0
    PURPURA_CARGA, PURPURA_PASO, PURPURA_CRECE = 10.0, 2.0, 8       # s de carga y px que crece cada 2 s
    PURPURA_FUSION = 1.0                                            # s de la animación
    PURPURA_COLOR = (165, 60, 235)
    ATRAE, TIPO, COLOR = 1, "magico", (60, 225, 255)                # ATRAE: 1 atrae, -1 repele
    NOMBRE = DESCRIPCION = ""
    rompe_invisibilidad = True
    cargable = True

    def __init__(self, dominio):
        super().__init__(self.NOMBRE, self.DESCRIPCION, self.COSTE_SEGUNDO, 0.0, self.RECARGA, pygame.K_2, "2")
        self.nivel_max, self.costo_mejora = self.NIVEL_MAX, self.PUNTOS
        self.dominio = dominio
        self.portador = None
        self.cargando = False
        self.tiempo_carga = self.t_purpura = 0.0
        self.esferas = []

    def _aplicar_nivel(self):
        self.dano = self.DANO_NIVEL * self.nivel

    def resumen(self):
        return f"Daño {self.dano} {'mág.' if self.TIPO == 'magico' else 'fís.'} · +{self.BONO_SEGUNDO * 100:.0f}% por s de carga"

    def _purpura(self):
        """True si Azul y Rojo están al nivel máximo y cargadas del todo a la vez."""
        return all(h.cargando and h.nivel == h.nivel_max and h.tiempo_carga >= h.TIEMPO_MAX_CARGA
                   for h in self.dominio.habilidades_propias[:2])

    def _radio_carga(self):
        return H.CargaDeFuego.RADIO_CARGA[int(self.tiempo_carga)]

    def _radio_purpura(self):
        return self._radio_carga() + self.PURPURA_CRECE * int(self.t_purpura / self.PURPURA_PASO)

    def iniciar_carga(self, jugador):
        if self.cargando or self.estado != "LISTA":
            return
        if jugador.energia < self.COSTE_SEGUNDO:
            self.mensaje_alerta, self.tiempo_alerta = "Sin energía", 1.5
            return
        jugador.energia -= self.COSTE_SEGUNDO
        self.portador, self.cargando, self.tiempo_carga, self.t_purpura = jugador, True, 0.0, 0.0

    def actualizar(self, dt, jugador):
        super().actualizar(dt, jugador)
        if not self.cargando:
            return
        if self._purpura():
            self.t_purpura = min(self.PURPURA_CARGA, self.t_purpura + dt)
        nuevo = min(self.TIEMPO_MAX_CARGA, self.tiempo_carga + dt)
        if int(nuevo) > int(self.tiempo_carga) and nuevo < self.TIEMPO_MAX_CARGA:
            if jugador.energia < self.COSTE_SEGUNDO:
                return                  # sin energía la carga se queda como está
            jugador.energia -= self.COSTE_SEGUNDO
        self.tiempo_carga = nuevo

    def soltar_carga(self, jugador):
        if not self.cargando:
            return
        if self._purpura():
            self.esferas.append(Esfera(jugador, self._radio_purpura(), self.PURPURA_VELOCIDAD, self.PURPURA_DANO, self.PURPURA_COLOR))
            self.dominio.t_velocidad = self.dominio.DURACION_PASIVA
            for h in self.dominio.habilidades_propias[:2]:
                h._recargar(self.PURPURA_RECARGA)
        else:
            dano = round(self.dano * (1.0 + self.BONO_SEGUNDO * int(self.tiempo_carga)), 1)
            self.esferas.append(Esfera(jugador, self._radio_carga(), self.VELOCIDAD, dano, self.COLOR))
            self._recargar(self.RECARGA)
            self.al_lanzar()
        jugador.al_lanzar_magia()

    def _recargar(self, segundos):
        self.cargando, self.tiempo_carga = False, 0.0
        self.estado = "COOLDOWN"
        self.duracion_cooldown = self.tiempo_restante_cooldown = segundos

    def al_lanzar(self):
        pass

    def actualizar_mundo(self, dt, jugador, ctx, enemigos):
        for esfera in self.esferas:
            if esfera.color == self.PURPURA_COLOR:
                self._mover_purpura(esfera, ctx, enemigos)
            elif esfera.bloqueo is not None:
                self._arrastrar(esfera, dt, jugador)
            else:
                self._mover(esfera, dt, jugador, ctx, enemigos)
        self.esferas = [e for e in self.esferas if e.activa and LIMITE.dentro(e.posicion)]

    def _mover(self, esfera, dt, jugador, ctx, enemigos):
        esfera.posicion += esfera.direccion * esfera.velocidad
        for e in enemigos:
            hacia = esfera.posicion - e.posicion
            distancia = hacia.length()
            if not getattr(e, "vivo", True) or distancia > self.ALCANCE_FUERZA + e.radio:
                continue
            if distancia <= esfera.radio + e.radio:
                if self._la_para(e, esfera):
                    e.herramienta.desgastar(esfera.dano)
                    esfera.bloqueo = [e, self.SEGUNDOS_BLOQUEO]
                else:
                    self._danar(e, esfera.dano, jugador, esfera.direccion)
                    esfera.activa = False
                return
            if hasattr(e, "aplicar_empuje"):
                e.aplicar_empuje(hacia * self.ATRAE, self.FUERZA * dt / H.PIXELES_POR_PUNTO_EMPUJE)
        if not jugador.en_vacio and self._choca(esfera, ctx):
            destruir(ctx, esfera.posicion, esfera.radio)
            esfera.activa = False

    @staticmethod
    def _choca(esfera, ctx):
        c, r = esfera.posicion, esfera.radio
        zona = _caja(c, r)
        return (any(_distancia_rect(c, o.rect) <= r for o in ctx.obstaculos.rocas_en(zona))
                or any((a.centro - c).length() <= r + a.radio_tronco for a in ctx.obstaculos.arboles_en(zona))
                or any((p - c).length() <= r + rp for a in ctx.obstaculos.arbustos_en(zona) for p, rp in a.circulos))

    def _danar(self, e, dano, jugador, direccion=None):
        e.recibir_dano(H.potenciar_magico(jugador, dano) if self.TIPO == "magico" else dano, self.TIPO, direccion)

    def _la_para(self, e, esfera):
        """Un personaje que la mira con el arma en la mano la para (el Escudo solo para Rojo)."""
        arma = getattr(e, "herramienta", None)
        if not hasattr(e, "bloquear_con_escudo") or arma is None or not arma.activa or arma.roto:
            return False
        if arma.es_escudo:
            return self.TIPO == "fisico" and arma.cubre(e, esfera.posicion)
        return _frente(e).dot(esfera.direccion) < -0.5

    def _arrastrar(self, esfera, dt, jugador):
        """Parada con un arma: arrastra a quien la para y le hace su daño poco a poco."""
        e, restante = esfera.bloqueo
        paso = esfera.direccion * self.VELOCIDAD_BLOQUEO
        esfera.posicion += paso
        e.posicion += paso
        esfera.bloqueo[1] = restante - dt
        if math.ceil(restante) > math.ceil(restante - dt):
            self._danar(e, esfera.dano * self.FRACCION_BLOQUEO, jugador)
        esfera.activa = restante > dt and e.vida > 0

    def _mover_purpura(self, esfera, ctx, enemigos):
        """Destruye todo a su paso, ignora las defensas y no se para hasta salir del mapa."""
        pasos = math.ceil(esfera.velocidad / esfera.radio)
        for _ in range(pasos):
            esfera.posicion += esfera.direccion * (esfera.velocidad / pasos)
            destruir(ctx, esfera.posicion, esfera.radio, todo=True)
            for e in enemigos:
                if (id(e) not in esfera.golpeados and getattr(e, "vivo", True)
                        and (e.posicion - esfera.posicion).length() <= esfera.radio + e.radio):
                    esfera.golpeados.add(id(e))
                    e.vida = max(0.0, round(e.vida - esfera.dano, 2))
                    e.recibir_dano(1, self.TIPO)        # su propio golpe resuelve la muerte

    def dibujar_invocaciones(self, pantalla, desplazamiento=(0, 0)):
        """Las esferas lanzadas y la que se está cargando."""
        origen = pygame.Vector2(desplazamiento)
        for esfera in self.esferas:
            self._dibujar_esfera(pantalla, esfera.posicion - origen, esfera.radio, esfera.color)
        if not self.cargando:
            return
        fundidas = self.t_purpura >= self.PURPURA_FUSION and self._purpura()
        radio = self._radio_purpura() if fundidas else self._radio_carga()
        lado = 0.0 if fundidas else 16 * self.ATRAE * (1.0 - min(1.0, self.t_purpura / self.PURPURA_FUSION))
        frente = _frente(self.portador)
        c = self.portador.posicion - origen + frente * (self.portador.radio + radio + 2) - frente.rotate(90) * lado
        self._dibujar_esfera(pantalla, c, radio, self.PURPURA_COLOR if fundidas else self.COLOR)

    @staticmethod
    def _dibujar_esfera(pantalla, c, radio, color):
        pygame.draw.circle(pantalla, color, c, radio + 2)
        pygame.draw.circle(pantalla, tuple(min(255, v + 70) for v in color), c, max(2, round(radio * 0.65)))
        pygame.draw.circle(pantalla, (255, 255, 255), c, max(1, round(radio * 0.25)))


class Azul(EsferaInfinita):
    NOMBRE = "Azul"
    DESCRIPCION = "Esfera que atrae, de daño mágico. Mantén la tecla para cargarla; al lanzarla tus golpes hacen x9 durante 9 s."

    def al_lanzar(self):
        self.dominio.t_potencia = self.dominio.DURACION_PASIVA


class Rojo(EsferaInfinita):
    NOMBRE = "Rojo"
    DESCRIPCION = "Esfera que repele, de daño físico. Mantén la tecla para cargarla; mientras la cargas te curas."
    ATRAE, TIPO, COLOR = -1, "fisico", (170, 20, 30)


class BarreraInfinita(H.ReforzamientoMagico):
    """Campo de 9999 de dureza que nada atraviesa; se enciende y se apaga con su tecla."""
    DUREZA, COSTE_SEGUNDO = 9999, 0.5
    FACTOR_RADIO = 1.35
    COLOR_CAMPO = COLOR_CAMPO_INVERSO = (0, 235, 255)
    POTENCIADA = None
    es_inverso = True                   # sin duración: gasta energía por segundo
    aisla_terreno = True

    def __init__(self):
        super().__init__()
        self.nombre = "Barrera infinita"
        self.descripcion = "Campo de 9999 de dureza que repele a los enemigos y te aísla del terreno. Se apaga con su tecla."
        self.escalable = False

    def _aplicar_nivel(self):
        self.dureza_max, self.costo_por_segundo = self.DUREZA, self.COSTE_SEGUNDO
        self.duracion_activa = self.duracion_cooldown = 0.0
        self.costo_energia = 0

    def resumen(self):
        return f"Dureza {self.dureza if self.estado == 'ACTIVA' else self.dureza_max:.0f} · {self.COSTE_SEGUNDO:g} En./s | Sin recarga"

    def actualizar_dano_enemigos(self, dt, enemigos, jugador):
        """Campo de repulsión: nadie entra en su radio."""
        if self.estado != "ACTIVA":
            return
        for e in enemigos:
            d = e.posicion - jugador.posicion
            minimo = jugador.radio * self.FACTOR_RADIO + e.radio
            if getattr(e, "vivo", True) and 0 < d.length() < minimo:
                e.posicion = jugador.posicion + d.normalize() * minimo


DOMINIOS = {c.NOMBRE: c for c in (TemploDelMal, JackPot, ElUnico, VacioInfinito)}
