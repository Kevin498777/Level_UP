import pygame
import math
from juego.equipo import habilidades as H
from juego.equipo.talismanes import COMUN, ESPECIAL, EPICO, LEGENDARIO

# -----------------------------
# CALIDAD DE LAS ARMAS (mismas rarezas que los anillos)
# -----------------------------
NIVEL_MAX_ARMA = {COMUN: 10, ESPECIAL: 10, EPICO: 5, LEGENDARIO: 3}
COSTO_NIVEL_ARMA = {COMUN: 1, ESPECIAL: 2, EPICO: 3, LEGENDARIO: 4}    # puntos por nivel (o por reparar)
COLOR_BORDE_ARMA = (18, 22, 28)
COLOR_MADERA = (125, 88, 52)
COLOR_MIRA_ROJA = (255, 60, 60)
COLOR_DIVINO = (255, 215, 90)

# -----------------------------
# CLASE BASE DE HERRAMIENTAS
# -----------------------------
class HerramientaBase:
    """
    Base de todas las herramientas (espadas).

    La rareza de la clase fija el nivel máximo (NIVEL_MAX_ARMA) y los puntos que cuesta cada
    nivel (COSTO_NIVEL_ARMA).

    Escalado lineal por nivel: cada estadística es un par (valor en nivel 1, valor en nivel máximo).
    - dano: multiplicador de la Fuerza
    - debuff: freno de velocidad con el arma desenfundada (0.20 = -20 %; negativo = va más rápido)
    - durabilidad máxima y cadencia (golpes por segundo)

    Durabilidad: cada golpe que hace daño gasta 1 punto. Al llegar a 0 la herramienta
    se ROMPE: pierde todos sus niveles (vuelve a nivel 1) y queda inutilizable hasta
    que se sube de nivel, momento en el que recupera toda su durabilidad.

    Las legendarias solo suben de nivel repitiendose en el Gacha: los puntos solo las reparan, y al
    romperse conservan su nivel.
    """

    rareza = COMUN
    DURACION_VENTANA_GOLPE = 0.18    # s del golpe/animacion; la hitbox esta activa todo ese tiempo
    AVANCE_HACHAZO = 0.5             # avance de la hoja al frente a mitad del hachazo (en radios del portador)
    # Extras del portador con el arma en la mano
    bono_magico = 0.0            # daño magico (Baculo y Orbe magico)
    bono_energia = 0             # energia maxima (Orbe magico)
    bono_furia = 0.0             # vida maxima, velocidad y daño del arma (armas con furia activa)
    efectos = ()                 # habilidades que da sin coste ni limite de tiempo (Darkness)
    MODOS = ()                   # modos de uso, si tiene varios (Darkness)
    evolucion_de = None          # arma del Gacha de la que viene

    def __init__(self, nombre, tecla, tecla_str, dano, debuff, durabilidad, cadencia,
                 inclinacion, factor_largo, factor_ancho=1.0, puntos_empuje=2):
        self.nombre = nombre
        self.tecla = tecla
        self.tecla_str = tecla_str
        self.activa = False
        self.cooldown_toggle = 0.5  # 0.5s de tiempo entre sacar y guardar
        self.tiempo_transcurrido_toggle = 0.5
        self.hitbox = None          # Hitbox de colisión (pygame.Rect)

        # Progresión
        self.nivel = 1
        self.nivel_max = NIVEL_MAX_ARMA[self.rareza]
        self.costo_mejora = COSTO_NIVEL_ARMA[self.rareza]
        self.roto = False
        self.es_escudo = False       # True solo en el Escudo (protege, no golpea)
        self.tipo_dano = "fisico"    # Las armas infligen daño físico
        self.empuje_al_bloquear = 0  # Puntos de empuje que recibe el portador al bloquear con él

        # Escalado: (valor en nivel 1, valor en nivel máximo)
        self.rango_dano = dano
        self.rango_debuff = debuff
        self.rango_durabilidad = durabilidad
        self.rango_cadencia = cadencia
        self.puntos_empuje = puntos_empuje          # Empuje fijo que inflige al golpear
        # Estado del golpe cuerpo a cuerpo
        self.tiempo_desde_golpe = 999.0             # Tiempo desde el ultimo golpe (recarga)
        self.golpeando = False                      # True durante la ventana activa del golpe
        self.tiempo_ventana_golpe = 0.0             # Cuenta atras de la ventana activa
        self.angulo_swing = 0.0                     # Grados de la hoja respecto al frente durante el hachazo (0 = al frente)
        self.SWING_INICIO = 55.0                    # Amague: la hoja arranca echada hacia el flanco
        self.SWING_FIN = -12.0                      # Seguimiento: cruza el frente y cae al lado opuesto
        self.enemigos_golpeados = set()             # ids de enemigos ya tocados en este golpe

        # Geometría y colores de la hoja
        self.inclinacion = inclinacion          # Grados de apertura de la punta
        self.factor_largo = factor_largo        # 1.0 = largo base de la Espada Ligera
        self.factor_ancho = factor_ancho        # 1.0 = grosor base de la hoja (solo estético)
        self.color_hoja = (175, 182, 195)       # Gris acero
        self.color_empunadura = (95, 102, 115)  # Gris oscuro
        self.color_filo = (225, 230, 242)       # Brillo metálico

        # Valores derivados del nivel (daño, debuff, durabilidad)
        self._aplicar_nivel(reparar=True)

    # -----------------------------
    # PROGRESIÓN Y DURABILIDAD
    # -----------------------------
    def _segun_nivel(self, rango):
        """Valor del nivel actual, en línea recta entre el de nivel 1 y el de nivel máximo."""
        inicio, fin = rango
        return inicio + (fin - inicio) * (self.nivel - 1) / (self.nivel_max - 1)

    def _aplicar_nivel(self, reparar=False):
        """Recalcula daño, debuff, durabilidad máxima y cadencia según el nivel actual."""
        self.multiplicador_dano = round(self._segun_nivel(self.rango_dano), 3)
        # Si el valor es negativo, deja de ser debuff y pasa a ser un buff de velocidad (ej. dagas a nivel máx)
        self.debuff_velocidad = round(self._segun_nivel(self.rango_debuff), 3)
        self.durabilidad_max = round(self._segun_nivel(self.rango_durabilidad))
        # Cadencia (golpes/seg) y recarga entre golpes (seg). Mas nivel = mas rapido.
        self.cadencia = round(self._segun_nivel(self.rango_cadencia), 3)
        self.recarga_ataque = (1.0 / self.cadencia) if self.cadencia > 0 else float("inf")
        if reparar:
            self.durabilidad = self.durabilidad_max

    def subir_nivel(self):
        """
        Sube la herramienta un nivel y recupera toda su durabilidad.
        Si estaba rota, esto la repara (sube desde nivel 1).
        Devuelve True si cambió de nivel.
        """
        if self.roto:
            self.roto = False
            self.nivel = min(self.nivel + 1, self.nivel_max)
            self._aplicar_nivel(reparar=True)
            return True
        if self.nivel < self.nivel_max:
            self.nivel += 1
            self._aplicar_nivel(reparar=True)
            return True
        # Ya está a nivel máximo: al menos repara la durabilidad
        self._aplicar_nivel(reparar=True)
        return False

    @property
    def mejorable(self):
        """True si se le pueden gastar puntos de mejora."""
        return self.roto or (self.nivel < self.nivel_max and self.rareza != LEGENDARIO)

    def mejorar(self):
        """Con puntos de mejora: sube un nivel o la repara (a una legendaria solo la repara)."""
        if self.rareza != LEGENDARIO:
            return self.subir_nivel()
        if not self.roto:
            return False
        self.roto = False
        self._aplicar_nivel(reparar=True)
        return True

    def desgastar(self, cantidad=1):
        """Gasta durabilidad (llamar una vez por cada golpe que hace daño). Rompe al llegar a 0."""
        if self.roto:
            return
        self.durabilidad = round(self.durabilidad - cantidad, 2)
        if self.durabilidad <= 0:
            self.durabilidad = 0
            self._romper()

    def _romper(self):
        """La herramienta se rompe: pierde los niveles (salvo las legendarias) y queda inutilizable."""
        self.roto = True
        if self.rareza != LEGENDARIO:
            self.nivel = 1
        self.activa = False
        self.hitbox = None

    def nivel_maximo(self):
        return self.nivel >= self.nivel_max and not self.roto

    def al_golpear(self, jugador):
        """El portador acaba de golpear a alguien con el arma."""

    def barra_estado(self):
        """Fila extra del panel: (texto, color, parte llena de la barra, color de la barra) o None."""
        return None

    # -----------------------------
    # USO
    # -----------------------------
    def toggle(self):
        """Alterna entre sacar y guardar la herramienta si ha pasado el cooldown de 0.5s."""
        if self.roto:
            return False  # Una herramienta rota no se puede sacar
        if self.tiempo_transcurrido_toggle >= self.cooldown_toggle:
            self.activa = not self.activa
            self.tiempo_transcurrido_toggle = 0.0
            if not self.activa:
                self.hitbox = None
            return True
        return False

    def actualizar(self, dt, jugador=None):
        """Actualiza el temporizador de cooldown y la hitbox."""
        if self.tiempo_transcurrido_toggle < self.cooldown_toggle:
            self.tiempo_transcurrido_toggle += dt

        # Recarga de ataque y ventana activa del golpe
        self.tiempo_desde_golpe += dt
        if self.golpeando:
            self.tiempo_ventana_golpe -= dt
            if self.tiempo_ventana_golpe <= 0:
                self.golpeando = False
                self.angulo_swing = 0.0
                self.enemigos_golpeados.clear()
            else:
                # Progreso del arco (0 -> 1): la hoja barre de SWING_INICIO a SWING_FIN
                p = 1.0 - (self.tiempo_ventana_golpe / self.DURACION_VENTANA_GOLPE)
                p = max(0.0, min(1.0, p))
                self.angulo_swing = self.SWING_INICIO + (self.SWING_FIN - self.SWING_INICIO) * p

        if jugador and self.activa and not self.roto:
            self.actualizar_hitbox(jugador)
        else:
            self.hitbox = None

    def calcular_dano(self, jugador):
        """Daño proporcional a la fuerza actual del personaje por el multiplicador del nivel."""
        if self.roto:
            return 0.0
        # Anillos de fuerza y de furia final y habilidades (Golpes electricos de Vestigios Miticos,
        # Caceria del Zorro): +% al daño del arma
        bono = (getattr(jugador, "bono_dano", 0.0) + getattr(jugador, "bono_dano_habilidades", 0.0)
                + getattr(jugador, "bono_dano_furia", 0.0) + self.bono_furia)
        maldad = getattr(jugador, "maldad", 0.0)          # la del Demonio superior
        return round(jugador.fuerza * self.multiplicador_dano * (1.0 + bono) * (1.0 - maldad), 2)

    def cadencia_efectiva(self, jugador=None):
        """Cadencia real (golpes/seg): la del arma por nivel mas el bonus del personaje (y el de
        la furia final, con 1 de vida)."""
        bonus = getattr(jugador, "cadencia", 0.0) + getattr(jugador, "cadencia_extra", 0.0) if jugador else 0.0
        return self.cadencia + bonus

    def recarga_efectiva(self, jugador=None):
        """Segundos entre golpes segun la cadencia efectiva."""
        ce = self.cadencia_efectiva(jugador)
        return (1.0 / ce) if ce > 0 else float("inf")

    def puede_atacar(self, jugador=None):
        """True si el arma puede iniciar un golpe (desenfundada, no rota, no escudo, recargada)."""
        return (self.activa and not self.roto and not self.es_escudo
                and self.cadencia_efectiva(jugador) > 0
                and self.tiempo_desde_golpe >= self.recarga_efectiva(jugador))

    def atacar(self, jugador=None):
        """Inicia un golpe si la cadencia lo permite. Abre la ventana activa de la hitbox."""
        if not self.puede_atacar(jugador):
            return False
        self.golpeando = True
        self.tiempo_ventana_golpe = self.DURACION_VENTANA_GOLPE
        self.tiempo_desde_golpe = 0.0
        self.angulo_swing = self.SWING_INICIO
        self.enemigos_golpeados.clear()
        if jugador is not None and hasattr(jugador, "romper_invisibilidad"):
            jugador.romper_invisibilidad()      # atacar cancela Paso 0
        return True

    # -----------------------------
    # GEOMETRÍA DE LA HOJA (común a todas las espadas)
    # -----------------------------
    def obtener_segmento(self, jugador, lado=1):
        """Extremos (pomo y punta) de la hoja. En reposo descansa en el flanco (lado=1 derecha,
        -1 izquierda). Durante el golpe hace un HACHAZO FRONTAL: la hoja nace delante del personaje,
        en la direccion a la que mira, con un amague corto, una bajada que cruza el frente y un
        pequeno avance. El 'lado' espeja el hachazo (las dagas pegan en 'V')."""
        pos_x = jugador.posicion.x
        pos_y = jugador.posicion.y
        radio = jugador.radio
        rad = math.radians(jugador.angulo)

        frente_x = math.sin(rad)
        frente_y = -math.cos(rad)
        derecha_x = math.cos(rad)
        derecha_y = math.sin(rad)

        largo_hoja = max(24.0, radio * 1.35) * self.factor_largo * getattr(jugador, "escala_arma", 1.0)
        mitad_largo = largo_hoja / 2.0

        # ---- HACHAZO FRONTAL (mientras dura el golpe) ----
        if self.golpeando:
            # Direccion de la hoja: el frente girado por el swing (espejado por 'lado')
            sw = math.radians(self.angulo_swing * lado)
            cos_s, sin_s = math.cos(sw), math.sin(sw)
            hoja_x = frente_x * cos_s + derecha_x * sin_s
            hoja_y = frente_y * cos_s + derecha_y * sin_s
            perp_x, perp_y = -hoja_y, hoja_x            # perpendicular a la hoja (para la guarda)

            # Avance: empujon al frente a mitad del golpe (0 -> 1 -> 0)
            if self.DURACION_VENTANA_GOLPE > 0:
                t = max(0.0, min(1.0, self.tiempo_ventana_golpe / self.DURACION_VENTANA_GOLPE))
                avance = math.sin(math.pi * t)
            else:
                avance = 0.0

            # El pomo sale justo delante del cuerpo y avanza; la hoja se extiende al frente
            base = radio + 4.0 + radio * self.AVANCE_HACHAZO * avance
            pomo_x = pos_x + frente_x * base
            pomo_y = pos_y + frente_y * base
            punta_x = pomo_x + hoja_x * largo_hoja
            punta_y = pomo_y + hoja_y * largo_hoja
            return (pomo_x, pomo_y), (punta_x, punta_y), (hoja_x, hoja_y), (perp_x, perp_y), largo_hoja

        # ---- REPOSO: la hoja descansa en el flanco ----
        distancia_flanco = radio + 6.0
        centro_esp_x = pos_x + (derecha_x * distancia_flanco * lado)
        centro_esp_y = pos_y + (derecha_y * distancia_flanco * lado)

        # Inclinar la hoja hacia afuera del flanco correspondiente
        inc = math.radians(self.inclinacion * lado)
        cos_i, sin_i = math.cos(inc), math.sin(inc)
        frente_x, frente_y, derecha_x, derecha_y = (
            frente_x * cos_i + derecha_x * sin_i,
            frente_y * cos_i + derecha_y * sin_i,
            derecha_x * cos_i - frente_x * sin_i,
            derecha_y * cos_i - frente_y * sin_i,
        )

        punta_x = centro_esp_x + (frente_x * mitad_largo)
        punta_y = centro_esp_y + (frente_y * mitad_largo)

        pomo_x = centro_esp_x - (frente_x * mitad_largo)
        pomo_y = centro_esp_y - (frente_y * mitad_largo)

        return (pomo_x, pomo_y), (punta_x, punta_y), (frente_x, frente_y), (derecha_x, derecha_y), largo_hoja

    def actualizar_hitbox(self, jugador):
        """Calcula el área de colisión (hitbox rectangular) de la herramienta."""
        (pomo_x, pomo_y), (punta_x, punta_y), _, _, _ = self.obtener_segmento(jugador, 1)
        min_x = min(pomo_x, punta_x) - 4
        min_y = min(pomo_y, punta_y) - 4
        max_x = max(pomo_x, punta_x) + 4
        max_y = max(pomo_y, punta_y) + 4
        self.hitbox = pygame.Rect(
            round(min_x),
            round(min_y),
            round(max_x - min_x),
            round(max_y - min_y)
        )

    def obtener_hitboxes(self):
        """Lista de hitboxes activas de la herramienta (las dagas tienen dos)."""
        return [self.hitbox] if self.hitbox else []

    def _colores_actuales(self):
        """A nivel máximo la hoja toma un tono ligeramente dorado (sutil, sin brillar)."""
        if self.nivel_maximo():
            oro = (205, 175, 90)
            mezcla = lambda c: tuple(round(c[i] * 0.7 + oro[i] * 0.3) for i in range(3))
            return mezcla(self.color_hoja), mezcla(self.color_empunadura), mezcla(self.color_filo)
        return self.color_hoja, self.color_empunadura, self.color_filo

    def dibujar(self, pantalla, jugador, desplazamiento=(0, 0)):
        """Dibuja la herramienta en el flanco derecho, girando con la dirección del personaje."""
        if not self.activa or self.roto:
            return
        self._dibujar_hoja(pantalla, jugador, 1, desplazamiento, self._colores_actuales())

    def _dibujar_hoja(self, pantalla, jugador, lado, desplazamiento, colores):
        """Dibuja una hoja en el flanco indicado (lado=1 derecha, -1 izquierda)."""
        color_hoja, color_empunadura, color_filo = colores

        (pomo_x, pomo_y), (punta_x, punta_y), (frente_x, frente_y), (derecha_x, derecha_y), largo_hoja = self.obtener_segmento(jugador, lado)
        pomo_x -= desplazamiento[0]
        pomo_y -= desplazamiento[1]
        punta_x -= desplazamiento[0]
        punta_y -= desplazamiento[1]

        # Grosores escalados por el factor de ancho (solo estético)
        fa = self.factor_ancho
        w_borde = max(1, round(4 * fa))
        w_hoja = max(1, round(3 * fa))
        w_filo = max(1, round(1 * fa))
        w_guarda = max(1, round(2 * fa))
        ancho_guarda = 3.5 * fa

        # 1. Borde de la hoja
        pygame.draw.line(
            pantalla,
            (18, 22, 28),
            (round(pomo_x + derecha_x), round(pomo_y + derecha_y)),
            (round(punta_x + derecha_x), round(punta_y + derecha_y)),
            w_borde
        )

        # 2. Hoja principal
        pygame.draw.line(
            pantalla,
            color_hoja,
            (round(pomo_x), round(pomo_y)),
            (round(punta_x), round(punta_y)),
            w_hoja
        )

        # 3. Filo con brillo metálico fino
        filo_inicio_x = pomo_x + (frente_x * 4.0)
        filo_inicio_y = pomo_y + (frente_y * 4.0)
        pygame.draw.line(
            pantalla,
            color_filo,
            (round(filo_inicio_x), round(filo_inicio_y)),
            (round(punta_x), round(punta_y)),
            w_filo
        )

        # Destello breve al golpear (Fase 1; el arco llega en Fase 2)
        if self.golpeando:
            pygame.draw.line(
                pantalla,
                (255, 255, 255),
                (round(filo_inicio_x), round(filo_inicio_y)),
                (round(punta_x), round(punta_y)),
                max(1, w_filo + 1)
            )

        # 4. Empuñadura / Guarda
        guarda_centro_x = pomo_x + (frente_x * (largo_hoja * 0.25))
        guarda_centro_y = pomo_y + (frente_y * (largo_hoja * 0.25))

        g_izq_x = guarda_centro_x - (derecha_x * ancho_guarda)
        g_izq_y = guarda_centro_y - (derecha_y * ancho_guarda)
        g_der_x = guarda_centro_x + (derecha_x * ancho_guarda)
        g_der_y = guarda_centro_y + (derecha_y * ancho_guarda)

        pygame.draw.line(
            pantalla,
            color_empunadura,
            (round(g_izq_x), round(g_izq_y)),
            (round(g_der_x), round(g_der_y)),
            w_guarda
        )


# -----------------------------
# HERRAMIENTA: ESPADA LIGERA
# -----------------------------
class EspadaLigera(HerramientaBase):
    def __init__(self):
        super().__init__(
            nombre="Espada Ligera",
            puntos_empuje=8,
            tecla=pygame.K_1,
            tecla_str="1",
            dano=(2.2, 3.0), debuff=(0.17, 0.05), durabilidad=(220, 300), cadencia=(1.475, 1.775),
            inclinacion=15.0,
            factor_largo=1.2,    # 20% más grande
            factor_ancho=1.0,
        )


# -----------------------------
# HERRAMIENTA: ESPADA LARGA
# -----------------------------
class EspadaLarga(HerramientaBase):
    def __init__(self):
        super().__init__(
            nombre="Espada Larga",
            puntos_empuje=12,
            tecla=pygame.K_1,
            tecla_str="1",
            dano=(3.4, 5.0), debuff=(0.34, 0.10), durabilidad=(190, 230), cadencia=(1.06, 1.30),
            inclinacion=20.0,
            factor_largo=1.8,   # 50% base + 20% extra
            factor_ancho=1.10,  # 10% más ancha
        )


# -----------------------------
# HERRAMIENTA: MANDOBLE
# -----------------------------
class Mandoble(HerramientaBase):
    def __init__(self):
        super().__init__(
            nombre="Mandoble",
            puntos_empuje=20,
            tecla=pygame.K_1,
            tecla_str="1",
            dano=(6.6, 9.0), debuff=(0.70, 0.30), durabilidad=(148, 180), cadencia=(0.64, 0.80),
            inclinacion=20.0,
            factor_largo=2.64,  # 120% base + 20% extra
            factor_ancho=1.30,  # 30% más ancha
        )


# -----------------------------
# HERRAMIENTA: DAGAS SIMPLES (dos hojas, una por flanco)
# -----------------------------
class DagasSimples(HerramientaBase):
    rareza = ESPECIAL

    def __init__(self, nombre="Dagas Simples", puntos_empuje=4, dano=(1.5, 2.5), debuff=(0.20, -0.10),
                 durabilidad=(150, 400), cadencia=(2.125, 2.625)):
        super().__init__(
            nombre=nombre,
            puntos_empuje=puntos_empuje,
            tecla=pygame.K_1,
            tecla_str="1",
            dano=dano, debuff=debuff, cadencia=cadencia,
            durabilidad=durabilidad,    # compartida por las dos dagas
            inclinacion=15.0,
            factor_largo=0.84,   # 30% más pequeñas que la Espada Ligera (1.2 * 0.7)
            factor_ancho=0.9,
        )
        self.hitbox_extra = None  # Segunda hoja (flanco izquierdo)

    def dibujar(self, pantalla, jugador, desplazamiento=(0, 0)):
        if not self.activa or self.roto:
            return
        colores = self._colores_actuales()
        self._dibujar_hoja(pantalla, jugador, 1, desplazamiento, colores)   # daga derecha
        self._dibujar_hoja(pantalla, jugador, -1, desplazamiento, colores)  # daga izquierda

    def _hitbox_lado(self, jugador, lado):
        (pomo_x, pomo_y), (punta_x, punta_y), _, _, _ = self.obtener_segmento(jugador, lado)
        min_x = min(pomo_x, punta_x) - 4
        min_y = min(pomo_y, punta_y) - 4
        max_x = max(pomo_x, punta_x) + 4
        max_y = max(pomo_y, punta_y) + 4
        return pygame.Rect(round(min_x), round(min_y), round(max_x - min_x), round(max_y - min_y))

    def actualizar_hitbox(self, jugador):
        self.hitbox = self._hitbox_lado(jugador, 1)
        self.hitbox_extra = self._hitbox_lado(jugador, -1)

    def obtener_hitboxes(self):
        return [h for h in (self.hitbox, self.hitbox_extra) if h]


# -----------------------------
# HERRAMIENTA: ESCUDO (protege, no golpea)
# -----------------------------
# Arco frontal que cubre el escudo desenfundado (grados totales, mitad a cada lado del frente)
ESCUDO_ARCO_BLOQUEO = 120.0
# Reducción del desgaste: del daño bloqueado, solo (1 - reducción) se resta a la durabilidad
ESCUDO_REDUCCION = (0.20, 0.70)     # nivel 1 y nivel máximo
# Bonus pasivo a los máximos de escudo físico y mágico del portador (mientras no esté roto)
ESCUDO_BONUS = (0.15, 0.30)
# Empuje que el escudo aplica al atacante en cada bloqueo (mayor que el de cualquier arma: máx. 25)
ESCUDO_EMPUJE_BLOQUEO = 40
# Dibujo del escudo: banda curva delante del personaje que ocupa exactamente el arco de bloqueo
ESCUDO_SEPARACION = 7      # px entre el borde del cuerpo y el centro de la banda
ESCUDO_GROSOR = 6          # grosor de la banda en px


class Escudo(HerramientaBase):
    """
    Desenfundado, bloquea por completo los ataques que llegan por su arco frontal
    (ESCUDO_ARCO_BLOQUEO): golpes de arma, proyectiles y mordidas, físicos o mágicos. El
    portador no recibe daño ni efectos; el escudo pierde de durabilidad el daño bloqueado
    menos su reducción (20 % a nivel 1 -> 70 % a nivel máximo), empuja al portador y repele al
    atacante con ESCUDO_EMPUJE_BLOQUEO. Se dibuja como una banda curva que ocupa justo su
    arco de bloqueo, para ver dónde cubre.
    No bloquea la Onda Sonora, el Aura Eléctrica, el terreno, el autodaño ni los efectos
    ya aplicados (esos ataques no consultan al escudo).
    Pasiva: mientras sea la herramienta del personaje y no esté roto (enfundado o no),
    sube sus escudos físico y mágico un 15 % (nivel 1) -> 30 % (nivel máximo).
    """
    def __init__(self):
        super().__init__(
            nombre="Escudo",
            puntos_empuje=ESCUDO_EMPUJE_BLOQUEO,  # empuje al atacante al bloquear
            tecla=pygame.K_1,
            tecla_str="1",
            dano=(0.0, 0.0), debuff=(0.34, 0.10), durabilidad=(100, 300), cadencia=(0.0, 0.0),   # no golpea
            inclinacion=0.0,
            factor_largo=2.64,   # mismo largo que el Mandoble
            factor_ancho=1.45,   # un poco más ancho que el Mandoble
        )
        self.es_escudo = True
        self.empuje_al_bloquear = 2   # El portador retrocede 2 de empuje al ser golpeado en el escudo
        self.color_hoja = (150, 158, 172)
        self.color_empunadura = (90, 97, 110)
        self.color_filo = (205, 212, 225)

    def _aplicar_nivel(self, reparar=False):
        super()._aplicar_nivel(reparar)
        self.reduccion_desgaste = round(self._segun_nivel(ESCUDO_REDUCCION), 4)
        self.bonus_escudos = round(self._segun_nivel(ESCUDO_BONUS), 4)

    def calcular_dano(self, jugador):
        return 0.0  # El escudo protege, no golpea

    def actualizar_hitbox(self, jugador):
        self.hitbox = None   # su hitbox es el arco frontal (ver cubre), no un rectángulo de hoja

    def radio_arco(self, jugador):
        """Distancia del centro del personaje al centro de la banda del escudo."""
        return jugador.radio + ESCUDO_SEPARACION

    def cubre(self, jugador, punto):
        """True si el escudo, desenfundado y sin romper, cubre el punto (arco frontal)."""
        if not self.activa or self.roto:
            return False
        hacia = pygame.Vector2(punto) - jugador.posicion
        if hacia.length_squared() == 0:
            return True
        rad = math.radians(jugador.angulo)
        frente = pygame.Vector2(math.sin(rad), -math.cos(rad))
        return frente.dot(hacia.normalize()) >= math.cos(math.radians(ESCUDO_ARCO_BLOQUEO / 2))

    def bloquear(self, jugador, cantidad, direccion_desde_atacante):
        """Bloquea un ataque entero: se desgasta el daño menos su reducción y empuja al portador."""
        if self.roto:
            return
        self.desgastar(round(cantidad * (1.0 - self.reduccion_desgaste), 2))
        jugador.aplicar_empuje(direccion_desde_atacante, self.empuje_al_bloquear)

    def puntos_arco(self, jugador, radio, pasos=12):
        """Puntos (mundo) del arco frontal que cubre el escudo a la distancia 'radio'."""
        mitad = ESCUDO_ARCO_BLOQUEO / 2
        puntos = []
        for i in range(pasos + 1):
            ang = math.radians(jugador.angulo - mitad + ESCUDO_ARCO_BLOQUEO * i / pasos)
            puntos.append((jugador.posicion.x + math.sin(ang) * radio, jugador.posicion.y - math.cos(ang) * radio))
        return puntos

    def dibujar(self, pantalla, jugador, desplazamiento=(0, 0)):
        """Banda curva delante del personaje que ocupa exactamente el arco de bloqueo."""
        if not self.activa or self.roto:
            return
        color_cara, _, color_brillo = self._colores_actuales()
        ox, oy = desplazamiento
        r = self.radio_arco(jugador)
        exterior = [(x - ox, y - oy) for x, y in self.puntos_arco(jugador, r + ESCUDO_GROSOR / 2)]
        interior = [(x - ox, y - oy) for x, y in self.puntos_arco(jugador, r - ESCUDO_GROSOR / 2)]
        banda = exterior + interior[::-1]
        pygame.draw.polygon(pantalla, color_cara, banda)
        pygame.draw.polygon(pantalla, (18, 22, 28), banda, 2)
        pygame.draw.lines(pantalla, color_brillo, False, exterior, 1)   # brillo del borde exterior
        # Umbo (jefe del escudo) en el centro del frente
        rad = math.radians(jugador.angulo)
        umbo = (jugador.posicion.x + math.sin(rad) * r - ox, jugador.posicion.y - math.cos(rad) * r - oy)
        pygame.draw.circle(pantalla, color_brillo, (round(umbo[0]), round(umbo[1])), 3)
        pygame.draw.circle(pantalla, (18, 22, 28), (round(umbo[0]), round(umbo[1])), 3, 1)


# -----------------------------
# PROYECTIL: FLECHA DE ENERGÍA (ARCO)
# -----------------------------
class Flecha:
    """Flecha del Arco: proyectil recto de daño FISICO con aspecto de energia. El mundo la
    detiene en el primer enemigo que toca y las rocas la bloquean; atraviesa los arbustos.
    Si no choca con nada, al llegar al final de su alcance se queda clavada en el suelo
    TIEMPO_CLAVADA segundos solo como ambientacion (ya no hace daño)."""
    VELOCIDAD = 12.0        # px por frame (como los demas proyectiles)
    LARGO = 16              # largo dibujado de la flecha
    TIEMPO_CLAVADA = 3.0    # segundos que queda en el suelo al final del alcance
    COLOR, COLOR_RESPLANDOR = (120, 230, 255), (40, 120, 170)
    radio = 3

    def __init__(self, x, y, direccion, dano, alcance, puntos_empuje, arco):
        self.posicion = pygame.Vector2(x, y)
        self.origen = pygame.Vector2(x, y)
        d = pygame.Vector2(direccion)
        self.direccion = d.normalize() if d.length_squared() > 0 else pygame.Vector2(0, -1)
        self.velocidad = self.VELOCIDAD
        self.dano = dano
        self.tipo_dano = "fisico"
        self.alcance = alcance
        self.puntos_empuje = puntos_empuje   # empuje fijo del arma al acertar
        self.arco = arco                     # se desgasta cuando la flecha hace daño
        self.activo = True
        self.clavada = False
        self.tiempo_clavada = 0.0
        self.hitbox = pygame.Rect(round(x - self.radio), round(y - self.radio), self.radio * 2, self.radio * 2)

    def actualizar(self, dt, limites_mundo):
        if self.clavada:
            self.tiempo_clavada -= dt
            if self.tiempo_clavada <= 0:
                self.activo = False
            return
        restante = self.alcance - (self.posicion - self.origen).length()
        paso = max(0.0, min(self.velocidad, restante))
        self.posicion += self.direccion * paso
        self.hitbox.x = round(self.posicion.x - self.radio)
        self.hitbox.y = round(self.posicion.y - self.radio)
        if paso >= restante:
            self.clavada = True
            self.tiempo_clavada = self.TIEMPO_CLAVADA
        min_x, min_y, max_x, max_y = limites_mundo
        if not (min_x <= self.posicion.x <= max_x and min_y <= self.posicion.y <= max_y):
            self.activo = False

    def dibujar(self, pantalla, desplazamiento=(0, 0)):
        punta = self.posicion - pygame.Vector2(desplazamiento)
        cola = punta - self.direccion * self.LARGO
        lateral = pygame.Vector2(-self.direccion.y, self.direccion.x)
        base_punta = punta - self.direccion * 5
        if self.clavada:
            col_cuerpo, col_punta = (90, 140, 160), (120, 175, 195)
        else:
            col_cuerpo, col_punta = self.COLOR, (235, 255, 255)
            pygame.draw.line(pantalla, self.COLOR_RESPLANDOR, cola, punta, 4)    # resplandor de energia
        pygame.draw.line(pantalla, col_cuerpo, cola, punta, 2)
        pygame.draw.polygon(pantalla, col_punta, [punta, base_punta + lateral * 3, base_punta - lateral * 3])
        pygame.draw.line(pantalla, col_cuerpo, cola, cola - self.direccion * 3 + lateral * 3, 1)   # plumas
        pygame.draw.line(pantalla, col_cuerpo, cola, cola - self.direccion * 3 - lateral * 3, 1)


# -----------------------------
# HERRAMIENTA: ARCO (daño físico a distancia, dispara flechas cargadas)
# -----------------------------
class Arco(HerramientaBase):
    """Arco: no golpea cuerpo a cuerpo. Manteniendo [Espacio] se carga la flecha y al soltar
    se dispara segun los segundos COMPLETOS de carga (menos de 1 s no dispara, para evitar el
    spam; a partir de 5 s se queda al 100 % hasta soltar). Mientras carga, el portador va un
    10 % mas lento. Las flechas salen de un carcaj que se rellena comprando lotes de 10 con
    energia; las que no caben se pierden (y la energia se cobra entera)."""
    # Segundos completos de carga -> (alcance en px, porcentaje del daño del arma)
    TRAMOS_CARGA = {1: (100, 0.20), 2: (150, 0.40), 3: (200, 0.60), 4: (250, 0.80), 5: (300, 1.00)}
    CARGA_MAX = 5.0
    RALENTIZACION_CARGA = 0.10
    CAPACIDAD_CARCAJ = (10, 30)     # flechas maximas (nivel 1 y nivel maximo)
    COSTO_LOTE_FLECHAS = (10, 30)   # energia por cada lote de 10 flechas
    FLECHAS_POR_LOTE = 10
    flechas_infinitas = False
    COLOR_MIRA = None               # linea de puntos hasta el alcance maximo (None: sin mira)
    SEPARACION_MIRA = 16            # px entre los puntos

    def __init__(self, nombre="Arco", puntos_empuje=25, dano=(5.0, 10.0), debuff=(0.15, 0.03), durabilidad=(100, 150)):
        self.flechas = 0   # se llena al final; _aplicar_nivel lo ajusta a la capacidad
        super().__init__(
            nombre=nombre,
            puntos_empuje=puntos_empuje,
            tecla=pygame.K_1,
            tecla_str="1",
            dano=dano, debuff=debuff, durabilidad=durabilidad,
            cadencia=(0.0, 0.0),   # no golpea cuerpo a cuerpo
            inclinacion=0.0,
            factor_largo=1.0,
        )
        self.cargando = False
        self.tiempo_carga = 0.0
        self.flechas = self.capacidad_carcaj   # empieza con el carcaj lleno
        self.color_hoja = (150, 105, 60)        # madera
        self.color_empunadura = (225, 225, 210) # cuerda
        self.color_filo = (120, 230, 255)       # flecha de energia

    def _aplicar_nivel(self, reparar=False):
        super()._aplicar_nivel(reparar)
        self.capacidad_carcaj = round(self._segun_nivel(self.CAPACIDAD_CARCAJ))
        self.costo_flechas = round(self._segun_nivel(self.COSTO_LOTE_FLECHAS))
        self.flechas = min(self.flechas, self.capacidad_carcaj)

    def _romper(self):
        super()._romper()
        self.cancelar_carga()
        self._aplicar_nivel()   # vuelve a nivel 1: el carcaj se reduce a su capacidad

    def toggle(self):
        cambiado = super().toggle()
        if not self.activa:
            self.cancelar_carga()
        return cambiado

    def actualizar_hitbox(self, jugador):
        self.hitbox = None   # sin hitbox cuerpo a cuerpo (no golpea ni choca con espadas)

    def puede_atacar(self, jugador=None):
        return False         # tampoco golpea aunque el personaje tenga cadencia propia

    @property
    def flechas_por_lote(self):
        return self.FLECHAS_POR_LOTE

    def barra_estado(self):
        if self.cargando and self.tramo_carga >= 1:
            alcance, pct = self.TRAMOS_CARGA[self.tramo_carga]
            texto, color = f"Carga {self.tiempo_carga:.1f}s · {alcance} px · {pct * 100:.0f}%", (130, 225, 255)
        elif self.cargando:
            texto, color = f"Carga {self.tiempo_carga:.1f}s · sin disparo (<1s)", (200, 170, 120)
        else:
            texto, color = "Mantén [Espacio] para cargar", (140, 150, 170)
        return texto, color, self.tiempo_carga / self.CARGA_MAX, (120, 220, 255)

    @property
    def texto_flechas(self):
        return "infinitas" if self.flechas_infinitas else f"{self.flechas}/{self.capacidad_carcaj}"

    # --- Carga y disparo ---
    @property
    def tramo_carga(self):
        """Segundos completos de carga (0 a 5)."""
        return int(min(self.tiempo_carga, self.CARGA_MAX))

    @property
    def ralentizacion_carga(self):
        return self.RALENTIZACION_CARGA if self.cargando else 0.0

    def iniciar_carga(self):
        """Empieza a tensar si esta desenfundado, sin romper y con flechas."""
        if self.activa and not self.roto and self.flechas > 0:
            self.cargando = True
            self.tiempo_carga = 0.0
            return True
        return False

    def cancelar_carga(self):
        self.cargando = False
        self.tiempo_carga = 0.0

    def actualizar(self, dt, jugador=None):
        super().actualizar(dt, jugador)
        if self.cargando:
            if not self.activa or self.roto:
                self.cancelar_carga()
            else:
                self.tiempo_carga = min(self.CARGA_MAX, self.tiempo_carga + dt)

    def soltar_carga(self, jugador):
        """Al soltar [Espacio]: devuelve la Flecha disparada, o None si la carga no llego a 1 s."""
        if not self.cargando:
            return None
        tramo = self.tramo_carga
        self.cancelar_carga()
        if tramo < 1 or self.flechas <= 0:
            return None
        return self._lanzar_flecha(jugador, tramo)

    def _lanzar_flecha(self, jugador, tramo):
        alcance, porcentaje = self.TRAMOS_CARGA[tramo]
        if not self.flechas_infinitas:
            self.flechas -= 1
        jugador.romper_invisibilidad()          # disparar cancela Paso 0
        rad = math.radians(jugador.angulo)
        frente = pygame.Vector2(math.sin(rad), -math.cos(rad))
        salida = jugador.posicion + frente * (jugador.radio + 4)
        dano = round(self.calcular_dano(jugador) * porcentaje, 2)
        return Flecha(salida.x, salida.y, frente, dano, alcance, self.puntos_empuje, self)

    def flecha_acierta(self, flecha, objetivo):
        """Una flecha suya hizo daño a 'objetivo'."""
        self.desgastar(1)

    def comprar_flechas(self, jugador):
        """Compra un lote de 10 flechas con energia. Las que no caben en el carcaj se pierden.
        No compra si el carcaj esta lleno o no hay energia suficiente."""
        if self.flechas_infinitas or self.flechas >= self.capacidad_carcaj or jugador.energia < self.costo_flechas:
            return False
        jugador.energia -= self.costo_flechas
        self.flechas = min(self.capacidad_carcaj, self.flechas + self.flechas_por_lote)
        return True

    def _dibujar_mira(self, pantalla, salida, frente):
        if self.COLOR_MIRA is None:
            return
        alcance = self.TRAMOS_CARGA[int(self.CARGA_MAX)][0]
        for d in range(self.SEPARACION_MIRA * 2, alcance + 1, self.SEPARACION_MIRA):
            pygame.draw.circle(pantalla, self.COLOR_MIRA, salida + frente * d, 2)

    def dibujar(self, pantalla, jugador, desplazamiento=(0, 0)):
        """Arco delante del personaje; la cuerda se tensa con la carga y muestra la flecha."""
        if not self.activa or self.roto:
            return
        color_madera, color_cuerda, color_flecha = self._colores_actuales()
        rad = math.radians(jugador.angulo)
        frente = pygame.Vector2(math.sin(rad), -math.cos(rad))
        derecha = pygame.Vector2(math.cos(rad), math.sin(rad))
        centro = jugador.posicion - pygame.Vector2(desplazamiento) + frente * (jugador.radio + 4)
        self._dibujar_mira(pantalla, centro, frente)
        media = max(12.0, jugador.radio * 0.9)   # media longitud del arco
        curva = media * 0.45
        puntos = []
        for i in range(9):
            t = -1.0 + 2.0 * i / 8
            puntos.append(centro + derecha * (t * media) + frente * (curva * (1 - t * t)))
        pygame.draw.lines(pantalla, (18, 22, 28), False, puntos, 5)
        pygame.draw.lines(pantalla, color_madera, False, puntos, 3)
        tension = (self.tiempo_carga / self.CARGA_MAX) * media * 0.6 if self.cargando else 0.0
        culata = centro - frente * tension
        pygame.draw.line(pantalla, color_cuerda, puntos[0], culata, 1)
        pygame.draw.line(pantalla, color_cuerda, culata, puntos[-1], 1)
        if self.cargando:
            punta = culata + frente * (Flecha.LARGO + curva + 4)
            pygame.draw.line(pantalla, color_flecha, culata, punta, 2)
            lateral = derecha * 3
            base = punta - frente * 5
            pygame.draw.polygon(pantalla, (235, 255, 255), [punta, base + lateral, base - lateral])


# -----------------------------
# ARMAS QUE GOLPEAN DE FRENTE (Lanza y Martillo de guerra)
# -----------------------------
class ArmaFrontal(HerramientaBase):
    """Arma que no barre: en reposo va en el flanco derecho y al golpear se centra delante del
    personaje y avanza hasta su alcance (ALCANCE, en radios del portador) para volver despues."""
    ALCANCE = 1.0

    @property
    def avance(self):
        """0 en reposo, 1 con el arma extendida del todo (a mitad del golpe)."""
        if not self.golpeando:
            return 0.0
        return math.sin(math.pi * max(0.0, min(1.0, self.tiempo_ventana_golpe / self.DURACION_VENTANA_GOLPE)))

    def obtener_segmento(self, jugador, lado=1):
        rad = math.radians(jugador.angulo)
        frente = pygame.Vector2(math.sin(rad), -math.cos(rad))
        derecha = pygame.Vector2(math.cos(rad), math.sin(rad))
        escala = getattr(jugador, "escala_arma", 1.0)
        largo = max(24.0, jugador.radio * 1.35) * self.factor_largo * escala
        avance = self.avance
        centro = (jugador.posicion + derecha * ((jugador.radio + 6.0) * lado * (1.0 - avance))
                  + frente * ((jugador.radio * self.ALCANCE * escala - largo / 2) * avance))
        return tuple(centro - frente * largo / 2), tuple(centro + frente * largo / 2), tuple(frente), tuple(derecha), largo

    def obtener_hitboxes(self):
        """Varios cuadros pequeños a lo largo del arma: en diagonal, uno solo seria enorme."""
        return self.cuadros if self.hitbox else []

    def actualizar_hitbox(self, jugador):
        pomo, punta, _, _, largo = self.obtener_segmento(jugador)
        n = max(2, math.ceil(largo / 8) + 1)
        self.cuadros = [pygame.Rect(round(pomo[0] + (punta[0] - pomo[0]) * i / (n - 1)) - 4,
                                    round(pomo[1] + (punta[1] - pomo[1]) * i / (n - 1)) - 4, 8, 8) for i in range(n)]
        self.hitbox = self.cuadros[0].unionall(self.cuadros[1:])

    def _dibujar_mango(self, pantalla, jugador, desplazamiento, color, grosor=3):
        """Dibuja el mango y devuelve (punta, frente, derecha) en la pantalla."""
        pomo, punta, frente, derecha, _ = self.obtener_segmento(jugador)
        pomo, punta = pygame.Vector2(pomo) - desplazamiento, pygame.Vector2(punta) - desplazamiento
        pygame.draw.line(pantalla, COLOR_BORDE_ARMA, pomo, punta, grosor + 2)
        pygame.draw.line(pantalla, color, pomo, punta, grosor)
        return punta, pygame.Vector2(frente), pygame.Vector2(derecha)


# -----------------------------
# HERRAMIENTA: LANZA
# -----------------------------
class Lanza(ArmaFrontal):
    """Estocada hacia delante con el doble de alcance que el Mandoble."""
    rareza = ESPECIAL
    ALCANCE = 5.2

    def __init__(self):
        super().__init__(
            nombre="Lanza",
            puntos_empuje=4,
            tecla=pygame.K_1,
            tecla_str="1",
            dano=(4.0, 7.0), debuff=(0.30, 0.05), durabilidad=(200, 250), cadencia=(1.4, 2.0),
            inclinacion=0.0,
            factor_largo=3.3,
        )
        self.color_empunadura = COLOR_MADERA

    def dibujar(self, pantalla, jugador, desplazamiento=(0, 0)):
        if not self.activa or self.roto:
            return
        color_hoja, color_mango, color_filo = self._colores_actuales()
        punta, frente, derecha = self._dibujar_mango(pantalla, jugador, desplazamiento, color_mango)
        base = punta - frente * 14
        hoja = [punta, base + derecha * 5, base - frente * 4, base - derecha * 5]
        pygame.draw.polygon(pantalla, (255, 255, 255) if self.golpeando else color_hoja, hoja)
        pygame.draw.polygon(pantalla, COLOR_BORDE_ARMA, hoja, 1)
        pygame.draw.line(pantalla, color_filo, base, punta, 1)


# -----------------------------
# HERRAMIENTA: MARTILLO DE GUERRA (golpe de frente y onda en el suelo)
# -----------------------------
class Martillo(ArmaFrontal):
    """Golpea de frente y, al caer al suelo, suelta una onda pequeña: los enemigos a los que no
    dio el martillo reciben ONDA_FRACCION de su daño y todos un pequeño empuje. La aplica el mundo
    (golpe_de_martillo)."""
    rareza = ESPECIAL
    ALCANCE = 2.4
    ONDA_RADIO = 70             # px desde donde cae el martillo
    ONDA_FRACCION = 0.5         # parte del daño del arma
    ONDA_EMPUJE = 6
    ONDA_DURACION = 0.3         # s que se ve

    def __init__(self):
        super().__init__(
            nombre="Martillo de guerra",
            puntos_empuje=0,       # solo empuja la onda
            tecla=pygame.K_1,
            tecla_str="1",
            dano=(4.0, 8.0), debuff=(0.60, 0.20), durabilidad=(150, 200), cadencia=(1.0, 2.0),
            inclinacion=0.0,
            factor_largo=1.7,
        )
        self.color_empunadura = COLOR_MADERA
        self.onda_pendiente = False
        self.ondas = []            # [centro, segundos] de las ondas que se estan viendo

    def atacar(self, jugador=None):
        golpea = super().atacar(jugador)
        self.onda_pendiente = self.onda_pendiente or golpea
        return golpea

    def caer(self, jugador):
        """Punto del suelo donde cae el martillo, una vez por golpe y con el arma ya extendida."""
        if not self.onda_pendiente or self.tiempo_ventana_golpe > self.DURACION_VENTANA_GOLPE / 2:
            return None
        self.onda_pendiente = False
        centro = pygame.Vector2(self.obtener_segmento(jugador)[1])
        self.ondas.append([centro, 0.0])
        return centro

    def actualizar(self, dt, jugador=None):
        super().actualizar(dt, jugador)
        for onda in self.ondas:
            onda[1] += dt
        self.ondas = [o for o in self.ondas if o[1] < self.ONDA_DURACION]

    def dibujar(self, pantalla, jugador, desplazamiento=(0, 0)):
        for centro, t in self.ondas:
            radio = round(self.ONDA_RADIO * (0.3 + 0.7 * t / self.ONDA_DURACION))
            pygame.draw.circle(pantalla, (205, 185, 150), centro - pygame.Vector2(desplazamiento), radio, 3)
        if not self.activa or self.roto:
            return
        color_hoja, color_mango, color_filo = self._colores_actuales()
        punta, frente, derecha = self._dibujar_mango(pantalla, jugador, desplazamiento, color_mango, 4)
        esquinas = [punta + derecha * 11, punta - derecha * 11, punta - derecha * 11 - frente * 12,
                    punta + derecha * 11 - frente * 12]
        pygame.draw.polygon(pantalla, color_hoja, esquinas)
        pygame.draw.polygon(pantalla, COLOR_BORDE_ARMA, esquinas, 1)
        pygame.draw.line(pantalla, color_filo, esquinas[0], esquinas[1], 2)


# -----------------------------
# HERRAMIENTA: BACULO (potencia la magia, no golpea)
# -----------------------------
class Baculo(HerramientaBase):
    """No golpea ni bloquea: desenfundado suma un % al daño magico del portador. Pierde 1 de
    durabilidad por cada habilidad de daño magico que lanza con el en la mano."""
    rareza = ESPECIAL
    BONO_MAGICO = (0.1, 0.9)       # nivel 1 y nivel maximo

    def __init__(self, nombre="Báculo", debuff=(0.20, 0.05), durabilidad=(50, 120)):
        super().__init__(
            nombre=nombre,
            puntos_empuje=0,
            tecla=pygame.K_1,
            tecla_str="1",
            dano=(0.0, 0.0), debuff=debuff, durabilidad=durabilidad, cadencia=(0.0, 0.0),   # no golpea
            inclinacion=0.0,
            factor_largo=2.2,
        )
        self.color_empunadura = COLOR_MADERA
        self.color_hoja = (150, 110, 255)      # gema
        self.color_filo = (225, 210, 255)

    def _aplicar_nivel(self, reparar=False):
        super()._aplicar_nivel(reparar)
        self.bono_magico = round(self._segun_nivel(self.BONO_MAGICO), 3)

    def puede_atacar(self, jugador=None):
        return False

    def actualizar_hitbox(self, jugador):
        self.hitbox = None

    def dibujar(self, pantalla, jugador, desplazamiento=(0, 0)):
        if not self.activa or self.roto:
            return
        color_gema, color_mango, color_brillo = self._colores_actuales()
        pomo, punta, _, _, _ = self.obtener_segmento(jugador)
        pomo, punta = pygame.Vector2(pomo) - desplazamiento, pygame.Vector2(punta) - desplazamiento
        pygame.draw.line(pantalla, COLOR_BORDE_ARMA, pomo, punta, 5)
        pygame.draw.line(pantalla, color_mango, pomo, punta, 3)
        pygame.draw.circle(pantalla, COLOR_BORDE_ARMA, punta, 7)
        pygame.draw.circle(pantalla, color_gema, punta, 6)
        pygame.draw.circle(pantalla, color_brillo, punta - pygame.Vector2(2, 2), 2)


# -----------------------------
# HERRAMIENTA: ARCO ELFICO
# -----------------------------
class ArcoElfico(Arco):
    """Arco con flechas infinitas y una mira de puntos rojos hasta su alcance maximo."""
    rareza = ESPECIAL
    flechas_infinitas = True
    COLOR_MIRA = COLOR_MIRA_ROJA

    def __init__(self):
        super().__init__("Arco Élfico", puntos_empuje=30, dano=(10.0, 20.0), debuff=(0.20, -0.10),
                         durabilidad=(150, 200))
        self.color_hoja = (120, 170, 110)


# -----------------------------
# HERRAMIENTA: HACHA DE BATALLA (gira alrededor del personaje)
# -----------------------------
class HachaBatalla(ArmaFrontal):
    """Mientras se mantiene el ataque gira alrededor del personaje y golpea a cada enemigo una vez por
    vuelta. Empieza despacio (GIRO_INICIAL de su cadencia) y acelera hasta dar tantas vueltas por
    segundo como su cadencia."""
    rareza = EPICO
    GIRO_INICIAL = 0.4          # parte de la cadencia con la que empieza a girar
    GIRO_ACELERACION = 0.2      # parte de la cadencia que gana por segundo (tope en 3 s)
    PASO_HITBOX = 12.0          # grados entre las hitboxes de un mismo frame

    def __init__(self):
        self.giro = 0.0             # fraccion de la cadencia a la que gira
        self.angulo_giro = 0.0      # hacia donde apunta el hacha (grados, 0 = norte)
        self.barrido = 0.0          # grados girados en este frame
        self.recorrido = 0.0        # grados de la vuelta actual
        super().__init__(
            nombre="Hacha de batalla",
            puntos_empuje=10,
            tecla=pygame.K_1,
            tecla_str="1",
            dano=(10.0, 20.0), debuff=(0.50, 0.10), durabilidad=(200, 300), cadencia=(1.5, 2.5),
            inclinacion=0.0,
            factor_largo=1.8,
        )
        self.color_empunadura = COLOR_MADERA

    def recarga_efectiva(self, jugador=None):
        """Para volver a empezar: lo que dura la primera vuelta (pulsar muchas veces no pega mas)."""
        return super().recarga_efectiva(jugador) / self.GIRO_INICIAL

    def atacar(self, jugador=None):
        if self.golpeando and self.activa and not self.roto:
            self.tiempo_ventana_golpe = self.DURACION_VENTANA_GOLPE     # sigue girando
            return True
        if not super().atacar(jugador):
            return False
        self.giro = self.GIRO_INICIAL
        self.recorrido = self.barrido = 0.0
        self.angulo_giro = getattr(jugador, "angulo", 0.0) + 90.0       # sale del flanco derecho
        return True

    def actualizar(self, dt, jugador=None):
        self.barrido = 0.0
        if self.golpeando:
            self.giro = min(1.0, self.giro + self.GIRO_ACELERACION * dt)
            self.barrido = 360.0 * self.cadencia_efectiva(jugador) * self.giro * dt
            self.angulo_giro = (self.angulo_giro + self.barrido) % 360.0
            self.recorrido += self.barrido
            if self.recorrido >= 360.0:
                self.recorrido %= 360.0
                self.enemigos_golpeados.clear()
        super().actualizar(dt, jugador)

    def obtener_segmento(self, jugador, lado=1):
        if not self.golpeando:
            return super().obtener_segmento(jugador, lado)
        rad = math.radians(self.angulo_giro)
        frente = pygame.Vector2(math.sin(rad), -math.cos(rad))
        derecha = pygame.Vector2(math.cos(rad), math.sin(rad))
        largo = max(24.0, jugador.radio * 1.35) * self.factor_largo * getattr(jugador, "escala_arma", 1.0)
        pomo = jugador.posicion + frente * jugador.radio * 0.8
        return tuple(pomo), tuple(pomo + frente * largo), tuple(frente), tuple(derecha), largo

    def actualizar_hitbox(self, jugador):
        """Cubre todo lo barrido en el frame: girando deprisa no se salta a nadie."""
        final, cuadros = self.angulo_giro, []
        pasos = max(1, math.ceil(self.barrido / self.PASO_HITBOX))
        for i in range(pasos):
            self.angulo_giro = final - self.barrido * i / pasos
            super().actualizar_hitbox(jugador)
            cuadros += self.cuadros
        self.angulo_giro = final
        self.cuadros = cuadros
        self.hitbox = cuadros[0].unionall(cuadros[1:])

    def barra_estado(self):
        if not self.golpeando:
            return "Mantén [Espacio] para girar", (140, 150, 170), 0.0, (255, 170, 90)
        return f"Giro {self.giro * 100:.0f}%", (255, 190, 120), self.giro, (255, 170, 90)

    def dibujar(self, pantalla, jugador, desplazamiento=(0, 0)):
        if not self.activa or self.roto:
            return
        color_hoja, color_mango, color_filo = self._colores_actuales()
        punta, frente, derecha = self._dibujar_mango(pantalla, jugador, desplazamiento, color_mango, 4)
        for lado in (1, -1):                # doble hoja
            lateral = derecha * lado
            hoja = [punta - frente * 5 + lateral * 2, punta + frente * 3 + lateral * 13,
                    punta - frente * 8 + lateral * 16, punta - frente * 19 + lateral * 13,
                    punta - frente * 11 + lateral * 2]
            pygame.draw.polygon(pantalla, color_hoja, hoja)
            pygame.draw.polygon(pantalla, COLOR_BORDE_ARMA, hoja, 1)
            pygame.draw.lines(pantalla, color_filo, False, hoja[1:4], 2)


# -----------------------------
# HERRAMIENTA: BALLESTA
# -----------------------------
class Ballesta(Arco):
    """Sin carga: cada pulsacion dispara con el daño y el alcance maximos, con RECARGA_DISPARO s como
    minimo entre disparos. Comprar flechas llena el carcaj entero."""
    rareza = EPICO
    COLOR_MIRA = COLOR_MIRA_ROJA
    CAPACIDAD_CARCAJ = (50, 100)
    COSTO_LOTE_FLECHAS = (10, 30)       # energia por llenar el carcaj
    RECARGA_DISPARO = 0.4

    def __init__(self, nombre="Ballesta", puntos_empuje=20, dano=(4.0, 8.0), debuff=(0.10, -0.20),
                 durabilidad=(300, 500)):
        super().__init__(nombre, puntos_empuje, dano, debuff, durabilidad)

    @property
    def flechas_por_lote(self):
        return self.capacidad_carcaj

    def iniciar_carga(self):
        return False

    def disparar(self, jugador):
        """Devuelve la Flecha disparada, o None si no puede."""
        if not self.activa or self.roto or self.flechas <= 0 or self.tiempo_desde_golpe < self.RECARGA_DISPARO:
            return None
        self.tiempo_desde_golpe = 0.0
        return self._lanzar_flecha(jugador, int(self.CARGA_MAX))

    def barra_estado(self):
        lista = min(1.0, self.tiempo_desde_golpe / self.RECARGA_DISPARO)
        return "Pulsa [Espacio] para disparar", (140, 150, 170), lista, (120, 220, 255)

    def dibujar(self, pantalla, jugador, desplazamiento=(0, 0)):
        if not self.activa or self.roto:
            return
        color_madera, color_cuerda, color_flecha = self._colores_actuales()
        rad = math.radians(jugador.angulo)
        frente = pygame.Vector2(math.sin(rad), -math.cos(rad))
        derecha = pygame.Vector2(math.cos(rad), math.sin(rad))
        culata = jugador.posicion - pygame.Vector2(desplazamiento) + frente * (jugador.radio - 2)
        punta = culata + frente * 20
        self._dibujar_mira(pantalla, culata, frente)
        brazos = [punta - frente * 7 - derecha * 14, punta - frente * 2, punta - frente * 7 + derecha * 14]
        for color, extra in ((COLOR_BORDE_ARMA, 2), (color_madera, 0)):
            pygame.draw.line(pantalla, color, culata, punta, 5 + extra)
            pygame.draw.lines(pantalla, color, False, brazos, 3 + extra)
        pygame.draw.lines(pantalla, color_cuerda, False, [brazos[0], culata + frente * 7, brazos[2]], 1)
        if self.flechas > 0 and self.tiempo_desde_golpe >= self.RECARGA_DISPARO:
            pygame.draw.line(pantalla, color_flecha, culata + frente * 7, punta + frente * 4, 2)


# -----------------------------
# ARMAS CON FURIA
# -----------------------------
class ConFuria:
    """Furia: sube FURIA_POR_SEGUNDO mientras atacas (aciertes o no) y baja FURIA_BAJADA si paras. Al
    llegar a FURIA_MAX, durante FURIA_DURACION s: +FURIA_BONO de vida maxima, velocidad y daño del
    arma, mas la cadencia y la cura de cada una. Despues espera FURIA_RECARGA s sin cargarse."""
    FURIA_MAX = 100.0
    FURIA_POR_SEGUNDO = FURIA_BAJADA = 1.0
    FURIA_BONO = 0.10
    FURIA_CADENCIA = 0.0
    FURIA_CURA = 0.0            # vida por segundo
    FURIA_DURACION = 10.0
    FURIA_RECARGA = 20.0
    MARGEN_ATAQUE = 0.5         # s desde el ultimo golpe en los que sigue contando como atacar
    tiene_furia = True          # puede cargarla (Darkness: solo en uno de sus modos)
    furia = 0.0
    t_furia = 0.0               # s que le quedan a la furia activa
    recarga_furia = 0.0

    @property
    def bono_furia(self):
        return self.FURIA_BONO if self.t_furia > 0 else 0.0

    def cadencia_efectiva(self, jugador=None):
        return super().cadencia_efectiva(jugador) + (self.FURIA_CADENCIA if self.t_furia > 0 else 0.0)

    def actualizar(self, dt, jugador=None):
        super().actualizar(dt, jugador)
        if self.t_furia > 0:
            self.t_furia -= dt
            if self.activa and self.FURIA_CURA and jugador.vida > 0:
                jugador.curar(self.FURIA_CURA * dt)
            if self.t_furia <= 0:
                self._terminar_furia()
        elif self.recarga_furia > 0:
            self.recarga_furia = max(0.0, self.recarga_furia - dt)
        elif self.tiene_furia and self.activa and self.tiempo_desde_golpe <= self.MARGEN_ATAQUE:
            self.furia += self.FURIA_POR_SEGUNDO * dt
            if self.furia >= self.FURIA_MAX:
                self.furia = 0.0
                self.t_furia = self.FURIA_DURACION
                if hasattr(jugador, "actualizar_bonos_arma"):       # un monstruo solo las lleva dibujadas
                    antes = jugador.vida_max
                    jugador.actualizar_bonos_arma()
                    jugador.curar(jugador.vida_max - antes)         # la vida extra llega llena
        else:
            self.furia = max(0.0, self.furia - self.FURIA_BAJADA * dt)

    def _terminar_furia(self):
        self.t_furia = 0.0
        self.recarga_furia = self.FURIA_RECARGA

    def barra_estado(self):
        rojo = (255, 80, 70)
        if self.t_furia > 0:
            return f"FURIA +{self.FURIA_BONO * 100:.0f}% · {self.t_furia:.0f}s", rojo, self.t_furia / self.FURIA_DURACION, rojo
        if self.recarga_furia > 0:
            return (f"Furia en recarga · {self.recarga_furia:.0f}s", (140, 150, 170),
                    1.0 - self.recarga_furia / self.FURIA_RECARGA, (110, 80, 85))
        return f"Furia {self.furia:.0f}/{self.FURIA_MAX:.0f}", (235, 150, 140), self.furia / self.FURIA_MAX, rojo


class DagasTirano(ConFuria, DagasSimples):
    rareza = EPICO

    def __init__(self):
        super().__init__("Dagas del tirano", puntos_empuje=10, dano=(3.0, 6.0), debuff=(0.10, -0.30),
                         durabilidad=(300, 600), cadencia=(3.0, 5.0))
        self.color_empunadura = (120, 30, 40)

    def _colores_actuales(self):
        hoja, empunadura, filo = super()._colores_actuales()
        return ((225, 45, 45), empunadura, (255, 170, 150)) if self.t_furia > 0 else (hoja, empunadura, filo)


# -----------------------------
# HERRAMIENTA: DARKNESS (tres modos y corrupcion)
# -----------------------------
class Darkness(ConFuria, HerramientaBase):
    """Mandoble legendario con MODOS que se desbloquean con su nivel ([Q] los cambia). Mientras esta en
    la mano da los 'efectos' del modo: Espectro (golpear a alguien lo quita ESPERA_ESPECTRO s) o Fuerza
    Colosal. El ultimo modo carga furia, y la furia activa la corrompe: al llegar a CORRUPCION_MAX el
    portador se divide (SistemaMonstruos.actualizar_corrupcion). La corrupcion no baja nunca."""
    rareza = LEGENDARIO
    FURIA_POR_SEGUNDO, FURIA_BONO, FURIA_CADENCIA, FURIA_CURA = 5.0, 0.20, 0.5, 10.0
    FURIA_DURACION, FURIA_RECARGA = 15.0, 10.0
    CORRUPCION_POR_SEGUNDO, CORRUPCION_MAX = 0.1, 100.0
    ESPERA_ESPECTRO = 2.0
    NOMBRE = "Darkness"
    DURABILIDAD = (498, 999)
    MODOS = (
        {"nombre": "Darkness Neutral", "nivel": 1, "dano": (20, 50), "debuff": (0.30, 0.0), "cadencia": (0.8, 1.0),
         "empuje": 40, "efectos": (H.Paso0,), "furia": False, "color": (58, 60, 74)},
        {"nombre": "Shadow Darkness", "nivel": 2, "dano": (60, 150), "debuff": (0.80, 0.40), "cadencia": (0.4, 0.9),
         "empuje": 49, "efectos": (H.BurstDeFuerza,), "furia": False, "color": (74, 34, 112)},
        {"nombre": "Darkness of the Crimson Shadow", "nivel": 3, "dano": (10, 40), "debuff": (0.0, -0.40),
         "cadencia": (3.0, 5.0), "empuje": 10, "efectos": (), "furia": True, "color": (150, 22, 40)},
    )

    def __init__(self):
        self._efectos = [[self._permanente(clase) for clase in m["efectos"]] for m in self.MODOS]
        self.modo = 0
        self.corrupcion = 0.0
        m = self.MODOS[0]
        super().__init__(
            nombre=self.NOMBRE,
            puntos_empuje=m["empuje"],
            tecla=pygame.K_1,
            tecla_str="1",
            dano=m["dano"], debuff=m["debuff"], durabilidad=self.DURABILIDAD, cadencia=m["cadencia"],
            inclinacion=20.0,
            factor_largo=2.64,
            factor_ancho=1.45,
        )
        self.color_empunadura = (120, 20, 40)

    def _permanente(self, clase):
        """Habilidad potenciada al maximo que no se acaba."""
        hab = H.al_maximo(clase, potenciada=True)
        hab.otorgada = True
        hab.duracion_activa = math.inf
        hab.duracion_cooldown = self.ESPERA_ESPECTRO
        return hab

    @property
    def efectos(self):
        return self._efectos[self.modo]

    @property
    def tiene_furia(self):
        return self.MODOS[self.modo]["furia"]

    def cambiar_modo(self):
        """Pasa al siguiente modo desbloqueado. Salir del de la furia la termina."""
        siguiente = (self.modo + 1) % len(self.MODOS)
        if self.nivel < self.MODOS[siguiente]["nivel"]:
            siguiente = 0
        if siguiente == self.modo:
            return False
        if self.t_furia > 0:
            self._terminar_furia()
        self.modo = siguiente
        m = self.MODOS[siguiente]
        self.rango_dano, self.rango_debuff, self.rango_cadencia = m["dano"], m["debuff"], m["cadencia"]
        self.puntos_empuje = m["empuje"]
        self._aplicar_nivel()
        return True

    def atacar(self, jugador=None):
        # con mucha cadencia el barrido se acorta para acabar antes del golpe siguiente
        self.DURACION_VENTANA_GOLPE = min(HerramientaBase.DURACION_VENTANA_GOLPE, self.recarga_efectiva(jugador))
        return super().atacar(jugador)

    def al_golpear(self, jugador):
        for efecto in self.efectos:
            if getattr(efecto, "da_invisibilidad", False) and efecto.estado == "ACTIVA":
                efecto.terminar_activo(jugador)

    def actualizar(self, dt, jugador=None):
        super().actualizar(dt, jugador)
        if not self.activa:
            return
        for efecto in self.efectos:
            efecto.actualizar(dt, jugador)
            if efecto.estado == "LISTA":
                efecto.ejecutar_activacion(jugador)
        if self.t_furia > 0:
            self.corrupcion = min(self.CORRUPCION_MAX, self.corrupcion + self.CORRUPCION_POR_SEGUNDO * dt)

    def barra_estado(self):
        if self.tiene_furia:
            texto, color, lleno, color_barra = super().barra_estado()
        else:
            efecto = self.efectos[0]
            activo = efecto.estado == "ACTIVA"
            texto = efecto.nombre_mostrado + ("" if activo or not self.activa else f" en {efecto.tiempo_restante_cooldown:.1f}s")
            color, lleno, color_barra = (190, 150, 235), float(activo), (130, 80, 190)
        if self.corrupcion > 0:
            texto += f" · Corrupción {self.corrupcion:.1f}%"
        return texto, color, lleno, color_barra

    def _colores_actuales(self):
        if self.t_furia > 0:
            return (235, 30, 45), self.color_empunadura, (255, 190, 170)
        color = self.MODOS[self.modo]["color"]
        return color, self.color_empunadura, tuple(min(255, c + 90) for c in color)


class EternalDarkness(Darkness):
    """Evolucion de Darkness al vencer al demonio corrupto: todos sus efectos a la vez y sin corrupcion."""
    NOMBRE, evolucion_de = "Eternal Darkness Requiem", "Darkness"
    FURIA_POR_SEGUNDO, FURIA_BAJADA, FURIA_BONO, FURIA_CADENCIA, FURIA_CURA = 10.0, 0.0, 0.99, 9.0, 99.0
    FURIA_DURACION = 30.0
    CORRUPCION_POR_SEGUNDO = 0.0
    DURABILIDAD = (9498, 9498)
    MODOS = ({"nombre": "Eternal Darkness Requiem", "nivel": 1, "dano": (299, 299), "debuff": (-0.49, -0.49),
              "cadencia": (4.0, 4.0), "empuje": 9, "efectos": (H.Paso0, H.BurstDeFuerza), "furia": True,
              "color": (30, 16, 44)},)

    def __init__(self):
        super().__init__()
        self.nivel = self.nivel_max         # ya no sube


# -----------------------------
# HERRAMIENTA: ORBE MAGICO
# -----------------------------
class OrbeMagico(Baculo):
    """Como el Baculo, pero en la mano ademas sube la energia maxima y la regenera."""
    rareza = EPICO
    BONO_MAGICO = (0.3, 1.5)
    bono_energia = 20
    REGEN_ENERGIA = 2           # energia por segundo

    def __init__(self, nombre="Orbe mágico", debuff=(0.15, 0.0), durabilidad=(70, 150)):
        super().__init__(nombre, debuff, durabilidad)
        self.color_hoja = (70, 150, 255)
        self._t_regen = 0.0

    def actualizar(self, dt, jugador=None):
        super().actualizar(dt, jugador)
        if jugador is None or not self.activa:
            self._t_regen = 0.0
            return
        self._t_regen += dt
        while self._t_regen >= 1.0:
            self._t_regen -= 1.0
            jugador.energia = max(jugador.energia, min(jugador.energia_max, jugador.energia + self.REGEN_ENERGIA))

    def dibujar(self, pantalla, jugador, desplazamiento=(0, 0)):
        if not self.activa or self.roto:
            return
        color_orbe, _, color_brillo = self._colores_actuales()
        rad = math.radians(jugador.angulo + 45.0)       # flota delante, a la derecha
        centro = (jugador.posicion - pygame.Vector2(desplazamiento)
                  + pygame.Vector2(math.sin(rad), -math.cos(rad)) * (jugador.radio + 13))
        pygame.draw.circle(pantalla, COLOR_BORDE_ARMA, centro, 10)
        pygame.draw.circle(pantalla, color_orbe, centro, 9)
        pygame.draw.circle(pantalla, color_brillo, centro, 6, 1)
        pygame.draw.circle(pantalla, (255, 255, 255), centro - pygame.Vector2(3, 3), 2)


# -----------------------------
# HERRAMIENTA: ORBE DIVINO DEL INFINITO
# -----------------------------
class OrbeDivino(OrbeMagico):
    rareza = LEGENDARIO
    BONO_MAGICO = (2.0, 5.0)
    bono_energia = 100
    REGEN_ENERGIA = 5

    def __init__(self):
        super().__init__("Orbe divino del infinito", debuff=(0.0, -0.20), durabilidad=(100, 200))
        self.color_hoja = COLOR_DIVINO


# -----------------------------
# HERRAMIENTA: JUICIO DIVINO
# -----------------------------
class FlechaDivina(Flecha):
    """Las que caen sobre un marcado por el Juicio divino: ni desgastan el arco ni marcan."""
    VELOCIDAD = 20.0
    COLOR, COLOR_RESPLANDOR = COLOR_DIVINO, (170, 120, 20)


class JuicioDivino(Ballesta):
    """Dispara como la Ballesta, sin gastar flechas. Cada objetivo herido queda marcado: a los
    MARCA_CARGA s, durante MARCA_DURACION s, le llegan flechas desde los cuatro puntos cardinales."""
    rareza = LEGENDARIO
    COLOR_MIRA = COLOR_DIVINO
    flechas_infinitas = True
    MARCA_CARGA, MARCA_DURACION, MARCA_INTERVALO = 10.0, 20.0, 0.3
    LLUVIA_DANO, LLUVIA_DISTANCIA, LLUVIA_ALCANCE = 50.0, 150, 300

    def __init__(self):
        super().__init__("Juicio divino", puntos_empuje=0, dano=(10.0, 30.0), debuff=(0.0, -0.30), durabilidad=(500, 999))
        self.marcas = []                # [objetivo, segundos hasta las proximas flechas, segundos de lluvia]
        self.color_hoja = (225, 190, 90)

    def flecha_acierta(self, flecha, objetivo):
        if isinstance(flecha, FlechaDivina):
            return
        super().flecha_acierta(flecha, objetivo)
        if not any(m[0] is objetivo for m in self.marcas):
            self.marcas.append([objetivo, self.MARCA_CARGA, self.MARCA_DURACION])

    def actualizar(self, dt, jugador=None):
        super().actualizar(dt, jugador)
        for m in self.marcas:
            m[1] -= dt
            while m[1] <= 0 < m[2]:
                m[1] += self.MARCA_INTERVALO
                m[2] -= self.MARCA_INTERVALO
                for lado in ((0, -1), (1, 0), (0, 1), (-1, 0)):
                    salida = m[0].posicion + pygame.Vector2(lado) * self.LLUVIA_DISTANCIA
                    jugador.proyectiles.append(FlechaDivina(salida.x, salida.y, -pygame.Vector2(lado), self.LLUVIA_DANO,
                                                            self.LLUVIA_ALCANCE, self.puntos_empuje, self))
        self.marcas = [m for m in self.marcas if m[2] > 0 and getattr(m[0], "vivo", True)]

    def dibujar(self, pantalla, jugador, desplazamiento=(0, 0)):
        super().dibujar(pantalla, jugador, desplazamiento)
        for objetivo, _, _ in self.marcas:
            centro = objetivo.posicion - pygame.Vector2(desplazamiento)
            r = objetivo.radio + 9
            pygame.draw.circle(pantalla, COLOR_DIVINO, centro, r, 2)
            for lado in (pygame.Vector2(1, 0).rotate(90 * i) for i in range(4)):
                pygame.draw.line(pantalla, COLOR_DIVINO, centro + lado * (r - 6), centro + lado * (r + 6), 2)


# -----------------------------
# CATÁLOGO DE HERRAMIENTAS DISPONIBLES
# -----------------------------
HERRAMIENTAS_DISPONIBLES = {
    "Espada Ligera": EspadaLigera,
    "Espada Larga": EspadaLarga,
    "Mandoble": Mandoble,
    "Dagas Simples": DagasSimples,
    "Escudo": Escudo,
    "Arco": Arco,
    "Martillo de guerra": Martillo,
    "Lanza": Lanza,
    "Báculo": Baculo,
    "Arco Élfico": ArcoElfico,
    "Hacha de batalla": HachaBatalla,
    "Ballesta": Ballesta,
    "Dagas del tirano": DagasTirano,
    "Orbe mágico": OrbeMagico,
    "Darkness": Darkness,
    "Orbe divino del infinito": OrbeDivino,
    "Juicio divino": JuicioDivino,
}
# Las que se pueden elegir al crear el personaje (las demas solo salen en el Gacha)
HERRAMIENTAS_INICIALES = [n for n, cls in HERRAMIENTAS_DISPONIBLES.items() if cls.rareza == COMUN]

def crear_herramienta(nombre):
    cls = HERRAMIENTAS_DISPONIBLES.get(nombre)
    if cls:
        return cls()
    return EspadaLigera()
