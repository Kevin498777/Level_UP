import math
import random
import time
from collections import deque
import pygame
from juego.personajes.personaje import (Personaje, repartir_dano, REGEN_ESCUDO_RETRASO, REGEN_ESCUDO_POR_SEGUNDO,
                       AUTOAPUNTADO_MARGEN_CLIC, MONEDAS_POR_NIVEL, PUNTOS_MEJORA_POR_NIVEL,
                       REGEN_ENERGIA_POR_PUNTO, REGEN_ENERGIA_TOPE)
from juego.equipo.habilidades import (dibujar_panel_habilidades, dibujar_badge_ayuda, dibujar_tooltip, PIXELES_POR_PUNTO_EMPUJE,
                         actualizar_anulacion_escudo_magico, actualizar_ralentizacion, aplicar_quemadura,
                         aplicar_veneno, aplicar_corrosion, factor_dano_infligido, enemigo_en,
                         COLOR_VENENO, encender_combustible, dano_fuego,
                         animaciones_activas, set_animaciones_activas)
from juego.equipo.herramientas import EspadaLigera, EspadaLarga
from juego.terreno.vegetacion import SistemaVegetacion, OSCURECIMIENTO, RejillaEspacial, CELDA_REJILLA
from juego.nucleo.espacial import RejillaObstaculos, FondoPorTrozos
from juego.nucleo import sprites
from juego.terreno.navegacion import RejillaPaso, ColaRutas
from juego.npc.humanos import PoblacionHumanos, recompensa_por_humano, ASESINO_POR_HUMANO
from juego.npc.cerebro import regenerar_fuera_de_pelea
from juego.nucleo.limite_mundo import LIMITE as LIMITE_MUNDO, BORDE_LIBRE
from juego.terreno.diseno_mapa import Diseno
from juego.criaturas import fauna as FAUNA
from juego.npc import facciones as FC
from juego.npc import semihumanos as SH
from juego.npc import elfos as EL
from juego.npc import enanos as EN
from juego.npc import guardian as GU
from juego.personajes import titulos as TI
from juego.criaturas.fauna import SistemaFauna
from juego.terreno.spawn import Casa, RADIO_JARDIN
from juego.npc.vendedores import SistemaVendedores, dibujar_tienda, rect_tienda, todos_al_maximo
from juego.personajes.tumba import CraterLunar, CraterOscuro, CuervoTumba, Tumba, guardar_estado, restaurar_estado
from juego.interfaz.inventario import dibujar_inventario, rect_inventario, nuevo_estado_inventario, manejar_clic_inventario
from juego.equipo import talismanes as TL
from juego.equipo import gacha as GACHA
from juego.equipo import dominio as DO
from juego.nucleo import ciclo_dia as CD
from juego.nucleo import iluminacion as LUZ

# -----------------------------
# CONFIGURACIÓN DEL MAPA
# -----------------------------
# Mapa cuadrado (limite_mundo.LIMITE, Fase 2 del plan de NPC): lado 17 700 px, la misma
# superficie que el circulo de radio 10 000 de antes, con la casa del spawn en el centro.
LIMITE = LIMITE_MUNDO
TAMANO_MUNDO = LIMITE.tamano
CENTRO_MUNDO = pygame.Vector2(LIMITE.centro)

# Rocas y lagos escalan con el AREA del mundo: la densidad se define para un mundo de
# referencia (un circulo de radio 5000) y se multiplica por area / area de referencia.
RADIO_MUNDO_REFERENCIA = 5000
ESCALA_AREA_MUNDO = LIMITE.area / (math.pi * RADIO_MUNDO_REFERENCIA ** 2)
ROCAS_POR_AREA_REFERENCIA = (150, 300)
CHARCOS_POR_AREA_REFERENCIA = (6, 10)
MIN_ROCAS = round(ROCAS_POR_AREA_REFERENCIA[0] * ESCALA_AREA_MUNDO)       # 600 en radio 10000
MAX_ROCAS = round(ROCAS_POR_AREA_REFERENCIA[1] * ESCALA_AREA_MUNDO)       # 1200
MIN_CHARCOS = round(CHARCOS_POR_AREA_REFERENCIA[0] * ESCALA_AREA_MUNDO)   # 24
MAX_CHARCOS = round(CHARCOS_POR_AREA_REFERENCIA[1] * ESCALA_AREA_MUNDO)   # 40
INTENTOS_POR_ROCA = 30          # Intentos de colocacion por roca objetivo
INTENTOS_POR_CHARCO = 60        # Intentos de colocacion por lago objetivo
RADIO_CHARCO_MIN = 150
RADIO_CHARCO_MAX = 750
ANCHO_BARRO = 7             # Margen de barro alrededor del agua
ZONA_SEGURA_SPAWN = RADIO_JARDIN + 50   # Sin rocas, lagos ni plantas: la casa del spawn y su jardin
SEPARACION_ROCAS = 15       # px minimos entre una roca y cualquier otro obstaculo al generarla
SEPARACION_MONTANA = 4      # entre piedras de montaña: pegadas, para que la montaña sea maciza
SUAVIZADO_CAMARA = 8.0      # Más alto = la cámara sigue más pegada al personaje
# Semilla fija del terreno: lagos, vegetacion y rocas salen identicos en cada partida (mapa
# principal fijo). Paso intermedio hasta el mundo guardado en archivo (Fase 2 del plan de NPC).
# Solo fija el terreno: la fauna, los cofres y el botin siguen siendo aleatorios.
SEMILLA_MUNDO = 1
MAPA_POR_DEFECTO = "principal"   # mapas/principal.json (Fase 2); habra 4 mapas extra
# Interruptor general de los personajes NPC (plan de NPC): con False no aparece ninguno (y el juego
# queda como antes de los NPC). config['npc'] lo cambia para una partida (las pruebas lo usan).
NPC_ACTIVOS = True
TAMANO_CUADRICULA = 60

COLOR_FUERA_MAPA = (16, 18, 23)
COLOR_SUELO = (28, 32, 40)
COLOR_CUADRICULA = (36, 42, 52)
COLOR_BORDE_MAPA = (90, 105, 130)
COLOR_BARRO = (128, 98, 66)
COLOR_AGUA = (38, 104, 182)
COLOR_AGUA_CLARA = (62, 136, 214)
COLOR_AGUA_PROFUNDA = (16, 52, 104)   # Centro oscuro de los lagos grandes (zona de peligro)
COLOR_NENUFAR = (46, 120, 70)
COLOR_NENUFAR_BORDE = (28, 80, 48)
COLOR_FLOR = (235, 225, 240)
COLOR_FLOR_ROSA = (235, 150, 185)
COLOR_JUNCO = (70, 140, 70)
COLOR_JUNCO_PUNTA = (120, 85, 50)

# Lagos grandes: si el radio supera este umbral, su centro es una zona peligrosa
RADIO_LAGO_PELIGRO = 300
DEBUFF_LAGO_PROFUNDO = 0.80           # -80% de movilidad en la zona central
DANO_LAGO_PROFUNDO = 10               # Vida perdida por segundo en la zona central
FACTOR_ZONA_PELIGRO = 0.35            # Tamaño de la zona central respecto al radio del lago


# -----------------------------
# CHARCOS DE AGUA (RALENTIZAN -50%)
# -----------------------------
class Charco:
    """Charco con forma de nube: unión de un círculo central y varios lóbulos alrededor."""

    def __init__(self, x, y, radio):
        self.centro = pygame.Vector2(x, y)
        self.radio = radio

        # Círculos que forman la nube (en coordenadas del mundo)
        self.circulos = [(pygame.Vector2(x, y), radio * 0.62)]
        lobulos = random.randint(5, 8)
        for i in range(lobulos):
            ang = (i / lobulos) * math.tau + random.uniform(-0.3, 0.3)
            r_lobulo = radio * random.uniform(0.32, 0.45)
            dist = (radio - r_lobulo) * random.uniform(0.85, 1.0)
            pos = pygame.Vector2(x + math.cos(ang) * dist, y + math.sin(ang) * dist)
            self.circulos.append((pos, r_lobulo))

        self.evaporados = []      # circulos evaporados por Estrella Ignea (ya no son agua)

        # Pre-renderizar el charco una sola vez (barro + agua + brillo)
        extension = radio + ANCHO_BARRO + 18
        lado = int(extension * 2)
        self.superficie = pygame.Surface((lado, lado), pygame.SRCALPHA)
        origen = pygame.Vector2(x - extension, y - extension)
        self.rect = pygame.Rect(round(origen.x), round(origen.y), lado, lado)

        locales = [(c - origen, r) for c, r in self.circulos]
        for c, r in locales:
            pygame.draw.circle(self.superficie, COLOR_BARRO, (round(c.x), round(c.y)), round(r + ANCHO_BARRO))
        for c, r in locales:
            pygame.draw.circle(self.superficie, COLOR_AGUA, (round(c.x), round(c.y)), round(r))
        for c, r in locales:
            pygame.draw.circle(self.superficie, COLOR_AGUA_CLARA,
                               (round(c.x - r * 0.15), round(c.y - r * 0.15)), round(r * 0.6))

        # Lago profundo: zona central oscura con efectos peligrosos (-80% vel y daño por segundo)
        self.es_lago_profundo = radio > RADIO_LAGO_PELIGRO
        self.radio_peligro = radio * FACTOR_ZONA_PELIGRO if self.es_lago_profundo else 0
        if self.es_lago_profundo:
            centro_local = self.centro - origen
            pygame.draw.circle(self.superficie, COLOR_AGUA_PROFUNDA,
                               (round(centro_local.x), round(centro_local.y)), round(self.radio_peligro))

        # Flora acuatica: nenufares sobre el agua y juncos/espadanas en las orillas
        self.nenufares = []  # posiciones (mundo) de los nenufares, para la fauna
        for _ in range(max(2, int(radio / 45))):
            c, r = random.choice(locales)
            pr = random.randint(5, 9)
            ang = random.uniform(0, math.tau)
            d = random.uniform(0, max(0.0, r - pr - 3))
            lx = c.x + math.cos(ang) * d
            ly = c.y + math.sin(ang) * d
            self.nenufares.append((pygame.Vector2(origen.x + lx, origen.y + ly), pr))
            pygame.draw.circle(self.superficie, COLOR_NENUFAR_BORDE, (round(lx), round(ly)), pr + 1)
            pygame.draw.circle(self.superficie, COLOR_NENUFAR, (round(lx), round(ly)), pr)
            na = random.uniform(0, math.tau)
            pygame.draw.line(self.superficie, COLOR_AGUA, (round(lx), round(ly)),
                             (round(lx + math.cos(na) * pr), round(ly + math.sin(na) * pr)), 2)
            if random.random() < 0.4:
                pygame.draw.circle(self.superficie, random.choice((COLOR_FLOR, COLOR_FLOR_ROSA)), (round(lx), round(ly)), 2)
        for _ in range(max(3, int(radio / 35))):
            c, r = random.choice(locales)
            ang = random.uniform(0, math.tau)
            bx = c.x + math.cos(ang) * r
            by = c.y + math.sin(ang) * r
            for _ in range(random.randint(2, 4)):
                tx = bx + random.uniform(-4, 4)
                ty = by + random.uniform(-3, 3)
                h = random.randint(8, 16)
                pygame.draw.line(self.superficie, COLOR_JUNCO, (round(tx), round(ty)), (round(tx), round(ty - h)), 1)
                if random.random() < 0.5:
                    pygame.draw.circle(self.superficie, COLOR_JUNCO_PUNTA, (round(tx), round(ty - h)), 2)

    def evaporar(self, centro, radio):
        """Estrella Ignea: el agua dentro del circulo desaparece para siempre (queda la orilla)."""
        self.evaporados.append((pygame.Vector2(centro), radio))
        origen = pygame.Vector2(self.rect.topleft)
        # Mancha de orilla solo dentro de la forma del charco (con su borde de barro)
        forma = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        for c, r in self.circulos:
            pygame.draw.circle(forma, (255, 255, 255, 255), (round(c.x - origen.x), round(c.y - origen.y)), round(r + ANCHO_BARRO))
        mancha = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        pygame.draw.circle(mancha, (*COLOR_BARRO, 255), (round(centro.x - origen.x), round(centro.y - origen.y)), round(radio))
        mancha.blit(forma, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        self.superficie.blit(mancha, (0, 0))

    def _evaporado(self, punto):
        return any((punto - c).length() <= r for c, r in self.evaporados)

    def contiene(self, punto):
        """True si el punto (centro del jugador) está sobre el agua."""
        if not self.rect.collidepoint(punto):      # descarte rapido: fuera de su caja
            return False
        return any((punto - c).length() <= r for c, r in self.circulos) and not self._evaporado(punto)

    def en_zona_peligro(self, punto):
        """True si el punto está en la zona central peligrosa de un lago grande."""
        return (self.es_lago_profundo and (punto - self.centro).length() <= self.radio_peligro
                and not self._evaporado(punto))

    def dibujar(self, pantalla, desplazamiento):
        pantalla.blit(self.superficie, (self.rect.x - desplazamiento[0], self.rect.y - desplazamiento[1]))


def fuera_de_zonas_libres(p, extension, diseno):
    """True si un objeto de 'extension' px en 'p' no pisa el jardin de la casa ni las zonas
    despejadas del diseno (puertas, caminos, guardianes)."""
    if (p - CENTRO_MUNDO).length() - extension < ZONA_SEGURA_SPAWN:
        return False
    return not any(f.contiene(p, extension) for f in diseno.zonas_libres_abs(LIMITE))


def generar_charcos(diseno=None):
    """Genera los lagos (por defecto MIN_CHARCOS a MAX_CHARCOS, que escalan con el area del
    mundo) dentro del cuadrado y sin solaparse. Las 'lagunas' del diseno (lagos grandes, con
    zona profunda) se colocan primero."""
    d = diseno if diseno is not None else Diseno()
    # Lagos fijos del diseno (p. ej. el gran lago del este, que llega al borde)
    charcos = [Charco(*d.absoluto(LIMITE, u, v), radio) for u, v, radio, _nombre in d.lagos_fijos]
    objetivo = len(charcos) + random.randint(*(d.lagos or (MIN_CHARCOS, MAX_CHARCOS)))
    radios_lagunas = [random.randint(*d.laguna_radio) for _ in range(d.lagunas)]
    intentos = 0
    while len(charcos) < objetivo and intentos < objetivo * INTENTOS_POR_CHARCO:
        intentos += 1
        if len(charcos) - len(d.lagos_fijos) < len(radios_lagunas):
            radio = radios_lagunas[len(charcos) - len(d.lagos_fijos)]
        else:
            radio = random.randint(*(d.lago_radio or (RADIO_CHARCO_MIN, RADIO_CHARCO_MAX)))
        extension = radio + ANCHO_BARRO + 10
        p = d.punto(LIMITE, "lago", extension + BORDE_LIBRE)
        if not fuera_de_zonas_libres(p, extension, d):
            continue
        nuevo = Charco(p.x, p.y, radio)

        if any(nuevo.rect.inflate(40, 40).colliderect(c.rect) for c in charcos):
            continue
        charcos.append(nuevo)
    return charcos


# -----------------------------
# ROCAS (OBSTÁCULOS DECORATIVOS)
# -----------------------------
LADO_ROCA_GIGANTE = 150     # Desde este lado la roca es gigante (Cortar solo la destruye a nivel 20)


class Roca:
    def __init__(self, x, y, lado):
        self.rect = pygame.Rect(round(x - lado / 2), round(y - lado / 2), lado, lado)
        self.gigante = lado >= LADO_ROCA_GIGANTE
        # Tono café pálido con ligera variación para que no todas se vean iguales
        v = random.randint(-14, 14)
        self.color = (186 + v, 160 + v, 124 + v)
        self.color_borde = (138 + v, 114 + v, 84 + v)
        self.color_brillo = (206 + v, 184 + v, 150 + v)

    def dibujar(self, superficie, desplazamiento=(0, 0)):
        rect = self.rect.move(-desplazamiento[0], -desplazamiento[1])
        radio_borde = max(3, rect.width // 8)
        pygame.draw.rect(superficie, self.color, rect, border_radius=radio_borde)
        # Brillo superior izquierdo para dar volumen
        brillo = pygame.Rect(rect.x + 4, rect.y + 4, rect.width // 2, max(3, rect.height // 5))
        pygame.draw.rect(superficie, self.color_brillo, brillo, border_radius=radio_borde)
        pygame.draw.rect(superficie, self.color_borde, rect, width=2, border_radius=radio_borde)


class PiedraMontana(Roca):
    """Piedra especial de montaña (p. ej. la Gran Montaña Antigua): mucho mas grande que una roca
    normal, gris azulada e indestructible (nada la rompe y el Cuerpo de niebla no la atraviesa).
    No puede ser cueva de oso."""
    indestructible = True

    def __init__(self, x, y, lado):
        super().__init__(x, y, lado)
        v = random.randint(-10, 10)
        self.color = (128 + v, 132 + v, 140 + v)
        self.color_borde = (84 + v, 88 + v, 98 + v)
        self.color_brillo = (156 + v, 160 + v, 170 + v)


# -----------------------------
# PUERTAS A OTROS MAPAS (aun no funcionan)
# -----------------------------
ANCHO_PUERTA_MAPA = 180         # px a lo largo del borde
FONDO_PUERTA_MAPA = 70          # px hacia dentro del mapa
DISTANCIA_AVISO_PUERTA = 400    # px a los que se ve su nombre
COLOR_PUERTA_PIEDRA = (120, 112, 100)
COLOR_PUERTA_BORDE = (70, 64, 58)
COLOR_PUERTA_HUECO = (20, 16, 14)
COLOR_PUERTA_TEXTO = (240, 220, 160)
COLOR_PUERTA_PELIGRO = (255, 120, 100)
# Mapas (Mapa Elfico, 09/12/2026): las puertas que ya llevan a algun sitio y el aviso de cada una
MAPA_PRINCIPAL = "principal"
MAPA_ELFICO = "aldea_elfica"
DESTINOS_MAPA = (MAPA_PRINCIPAL, MAPA_ELFICO)
AVISO_PUERTA = {MAPA_ELFICO: "¡Peligro! Criaturas de todos los niveles"}
LLEGADA_PUERTA = 150            # px delante de la puerta del mapa principal al volver


class SinCasa:
    """El Mapa Elfico no tiene casa del spawn."""
    radio_jardin = 0

    def dibujar_suelo(self, *args):
        pass

    def dibujar_techo(self, *args):
        pass

    def contiene(self, punto):
        return False


class SinManiqui:
    """Ni maniqui de pruebas."""
    vivo = False
    en_agua = False

    def __init__(self):
        self.posicion = pygame.Vector2(-100000, -100000)

    def actualizar(self, *args):
        pass

    def dibujar(self, *args):
        pass


class SinVendedores:
    """Ni vendedores ambulantes."""

    def objetivos(self):
        return []

    def cercano(self, jugador):
        return None

    def alguno_cerca(self, jugador):
        return False

    def actualizar(self, *args):
        pass

    def tomar_recompensa(self):
        return 0, 0

    def dibujar(self, *args):
        pass

    def brujula(self):
        return []


def rect_puerta(puerta):
    """Rectangulo del arco de piedra de una puerta, pegado al borde de su lado."""
    x, y, lado = puerta["x"], puerta["y"], puerta["lado"]
    if lado in ("norte", "sur"):
        r = pygame.Rect(0, 0, ANCHO_PUERTA_MAPA, FONDO_PUERTA_MAPA)
        if lado == "norte":
            r.midtop = (round(x), round(y))
        else:
            r.midbottom = (round(x), round(y))
    else:
        r = pygame.Rect(0, 0, FONDO_PUERTA_MAPA, ANCHO_PUERTA_MAPA)
        if lado == "oeste":
            r.midleft = (round(x), round(y))
        else:
            r.midright = (round(x), round(y))
    return r


def dibujar_puertas(pantalla, vista, desplazamiento, puertas, jugador, fuente, disponibles=()):
    """Arcos de piedra de las puertas a otros mapas. Al acercarse se ve su nombre; las que aun
    no llevan a ningun sitio dicen 'Proximamente' y la del Mapa Elfico avisa del peligro."""
    ox, oy = desplazamiento
    for p in puertas:
        r = rect_puerta(p)
        if not r.colliderect(vista):
            continue
        rp = r.move(-ox, -oy)
        pygame.draw.rect(pantalla, COLOR_PUERTA_PIEDRA, rp, border_radius=6)
        pygame.draw.rect(pantalla, COLOR_PUERTA_BORDE, rp, 3, border_radius=6)
        hueco = rp.inflate(-rp.width * 0.45, -16) if p["lado"] in ("norte", "sur") else rp.inflate(-16, -rp.height * 0.45)
        pygame.draw.rect(pantalla, COLOR_PUERTA_HUECO, hueco, border_radius=4)
        if (pygame.Vector2(r.center) - jugador.posicion).length() < DISTANCIA_AVISO_PUERTA:
            if p["destino"] in disponibles:
                texto = p["nombre"] + ("  -  " + AVISO_PUERTA[p["destino"]] if p["destino"] in AVISO_PUERTA else "")
            else:
                texto = "%s  (Próximamente)" % p["nombre"]
            txt = fuente.render(texto, True, COLOR_PUERTA_PELIGRO if p["destino"] in AVISO_PUERTA else COLOR_PUERTA_TEXTO)
            pos = (rp.centerx - txt.get_width() // 2, rp.bottom + 6 if p["lado"] == "norte" else rp.top - 22)
            pantalla.blit(txt, pos)


def _lado_roca(prob_gigante=0.05):
    """60 % pequeñas (22-45), el resto grandes (70-130) salvo 'prob_gigante' gigantes (150-300)."""
    r = random.random()
    if r < prob_gigante:
        return random.randint(LADO_ROCA_GIGANTE, 300)
    if r < prob_gigante + 0.35:
        return random.randint(70, 130)
    return random.randint(22, 45)


def generar_rocas(zonas_ocupadas=(), diseno=None):
    """
    Genera las rocas (por defecto MIN_ROCAS a MAX_ROCAS, que escalan con el area del mundo;
    pequeñas, grandes y gigantes) dentro del cuadrado, sin solaparse ni caer sobre zonas
    ocupadas (charcos, arbustos, arboles: cualquier objeto con .rect). Primero las montañas del
    diseno (grupos de rocas grandes y gigantes) y despues las sueltas.
    """
    d = diseno if diseno is not None else Diseno()
    rocas = []
    rejilla = RejillaEspacial(CELDA_REJILLA)
    for z in zonas_ocupadas:
        rejilla.agregar(z.rect)

    def colocar(x, y, lado):
        media_diagonal = lado * 0.75
        p = pygame.Vector2(x, y)
        if not LIMITE.dentro(p, media_diagonal + BORDE_LIBRE) or not fuera_de_zonas_libres(p, media_diagonal, d):
            return False
        nueva = Roca(x, y, lado)
        # Separacion minima con rocas/charcos/vegetacion (rejilla espacial = rapido)
        if rejilla.hay_colision(nueva.rect.inflate(SEPARACION_ROCAS * 2, SEPARACION_ROCAS * 2)):
            return False
        rejilla.agregar(nueva.rect)
        rocas.append(nueva)
        return True

    # Montañas de piedras especiales (indestructibles) que llenan una region y pueden llegar al
    # borde del mapa: primero las grandes y luego otras mas pequeñas para tapar los huecos
    for _nombre, rect_rel, (lado_min, lado_max) in d.montanas_region:
        region = d.rect_absoluto(LIMITE, rect_rel)
        for minimo, maximo, intentos in ((lado_min, lado_max, 900), (160, lado_min, 1500), (80, 160, 2500), (40, 80, 4000)):
            for _ in range(intentos):
                lado = random.randint(minimo, maximo)
                x = random.uniform(region.left, region.right)
                y = random.uniform(region.top, region.bottom)
                p = pygame.Vector2(x, y)
                if not LIMITE.dentro(p, lado / 2) or not fuera_de_zonas_libres(p, lado * 0.75, d):
                    continue
                piedra = PiedraMontana(x, y, lado)
                if rejilla.hay_colision(piedra.rect.inflate(SEPARACION_MONTANA * 2, SEPARACION_MONTANA * 2)):
                    continue
                rejilla.agregar(piedra.rect)
                rocas.append(piedra)

    # Montañas: grupos de rocas alrededor de un punto (u, v) del diseno
    for u, v, radio, n, prob_gigante in d.montanas:
        centro = d.absoluto(LIMITE, u, v)
        puestas = intentos = 0
        while puestas < n and intentos < n * INTENTOS_POR_ROCA:
            intentos += 1
            ang = random.uniform(0, math.tau)
            dist = math.sqrt(random.random()) * radio
            lado = _lado_roca(prob_gigante) if random.random() < 0.85 else random.randint(70, 130)
            puestas += colocar(centro.x + math.cos(ang) * dist, centro.y + math.sin(ang) * dist, lado)

    # Rocas sueltas, repartidas segun los factores del diseno
    cantidad = len(rocas) + random.randint(*(d.rocas or (MIN_ROCAS, MAX_ROCAS)))
    intentos = 0
    while len(rocas) < cantidad and intentos < cantidad * INTENTOS_POR_ROCA:
        intentos += 1
        lado = _lado_roca()
        p = d.punto(LIMITE, "roca", lado * 0.75 + BORDE_LIBRE)
        colocar(p.x, p.y, lado)
    return rocas


def generar_terreno(semilla=SEMILLA_MUNDO, diseno=None):
    """Genera el terreno (lagos, vegetacion, rocas y cuevas de oso) con una semilla fija y las
    reglas de un diseno (diseno_mapa; por defecto todo al azar). Es lo que usa el generador del
    mapa (mapa.py) y el respaldo si falta el archivo del mapa. Usa el generador global durante
    la generacion y despues lo devuelve a su estado anterior, asi lo que se sortea luego (fauna,
    cofres, botin...) sigue siendo imprevisible."""
    estado_azar = random.getstate()
    random.seed(semilla)
    try:
        charcos = generar_charcos(diseno)
        vegetacion = SistemaVegetacion(LIMITE, ZONA_SEGURA_SPAWN, charcos, diseno)
        rocas = generar_rocas(list(charcos) + vegetacion.arbustos + vegetacion.arboles, diseno)
        vegetacion.registrar_obstaculos(rocas)
        FAUNA.marcar_cuevas(rocas, diseno, LIMITE)
    finally:
        random.setstate(estado_azar)
    return charcos, vegetacion, rocas


def pegar_texto(pantalla, texto, pos):
    """Texto de la interfaz sobre el mundo, con fondo oscuro para leerse sobre el suelo claro."""
    fondo_texto = pygame.Surface((texto.get_width() + 10, texto.get_height() + 4), pygame.SRCALPHA)
    pygame.draw.rect(fondo_texto, (18, 22, 28, 190), fondo_texto.get_rect(), border_radius=4)
    fondo_texto.set_alpha(texto.get_alpha())
    pantalla.blit(fondo_texto, (pos[0] - 5, pos[1] - 2))
    pantalla.blit(texto, pos)


def dibujar_suelo(pantalla, vista, desplazamiento):
    """
    Dibuja solo la parte visible del suelo: el mosaico del campo (sprites) con el borde del mapa.
    Si faltan sus imágenes: color liso, cuadrícula recortada al cuadrado y marca del centro.
    """
    ox, oy = desplazamiento
    mapa = LIMITE.rect
    visible = mapa.clip(vista)
    if visible != vista:            # los trozos del fondo reutilizan su lienzo: limpiar lo de fuera
        pantalla.fill(COLOR_FUERA_MAPA, vista.move(-ox, -oy))
    if visible.width <= 0 or visible.height <= 0:
        return
    if sprites.dibujar_campo(pantalla, visible, desplazamiento):
        pygame.draw.rect(pantalla, COLOR_BORDE_MAPA, mapa.move(-ox, -oy), 3)
        return
    pygame.draw.rect(pantalla, COLOR_SUELO, visible.move(-ox, -oy))

    # Cuadrícula: solo las líneas visibles, recortadas al cuadrado
    inicio_x = (visible.left // TAMANO_CUADRICULA) * TAMANO_CUADRICULA
    for gx in range(inicio_x, visible.right + 1, TAMANO_CUADRICULA):
        if gx >= visible.left:
            pygame.draw.line(pantalla, COLOR_CUADRICULA, (gx - ox, visible.top - oy), (gx - ox, visible.bottom - oy), 1)
    inicio_y = (visible.top // TAMANO_CUADRICULA) * TAMANO_CUADRICULA
    for gy in range(inicio_y, visible.bottom + 1, TAMANO_CUADRICULA):
        if gy >= visible.top:
            pygame.draw.line(pantalla, COLOR_CUADRICULA, (visible.left - ox, gy - oy), (visible.right - ox, gy - oy), 1)

    # Borde del mapa y marca del centro (spawn)
    pygame.draw.rect(pantalla, COLOR_BORDE_MAPA, mapa.move(-ox, -oy), 3)
    pygame.draw.circle(pantalla, (45, 52, 66), (round(CENTRO_MUNDO.x - ox), round(CENTRO_MUNDO.y - oy)), 30, 1)

# -----------------------------
# DIBUJAR PANEL LATERAL IZQUIERDO (ESTADÍSTICAS Y HERRAMIENTA)
# -----------------------------
def dibujar_panel_estadisticas(pantalla, x, y, ancho, alto, jugador, fuentes, mostrar_hitboxes, info_abierta=None,
                              es_pruebas=False):
    fuente_titulo = fuentes["titulo"]
    fuente_sub = fuentes["sub"]
    fuente_mini = fuentes["mini"]
    fuente_val = fuentes["valor"]

    panel = pygame.Surface((ancho, alto))
    panel.fill((20, 23, 30))
    pantalla.blit(panel, (x, y))

    pygame.draw.line(pantalla, (45, 52, 68), (x + ancho, y), (x + ancho, y + alto), 2)

    botones = {}  # Botones (clave -> Rect): claves de stat, "__arma__" y "__info_stats__"

    # Cabecera
    titulo = fuente_titulo.render("FICHA PERSONAJE", True, (255, 215, 0))
    pantalla.blit(titulo, (x + 14, y + 15))

    # Icono de ayuda (?) -> explica las estadísticas como tooltip
    botones["__info_stats__"] = dibujar_badge_ayuda(pantalla, x + ancho - 20, y + 42, fuente_sub, info_abierta == "stats")

    color_pts = (120, 255, 150) if jugador.puntos_mejora > 0 else (130, 140, 160)
    sub = fuente_sub.render(f"Nivel {jugador.nivel}  ·  Puntos: {jugador.puntos_mejora}", True, color_pts)
    pantalla.blit(sub, (x + 14, y + 38))

    pygame.draw.line(pantalla, (45, 52, 68), (x + 14, y + 58), (x + ancho - 14, y + 58), 1)

    # Experiencia hacia el siguiente nivel (MÁX en el nivel máximo)
    if jugador.xp_siguiente is None:
        txt_xp = fuente_mini.render("XP: MÁX", True, COLOR_XP_MAX)
        prog_xp, col_xp = 1.0, COLOR_XP_MAX
    else:
        txt_xp = fuente_mini.render(f"XP: {jugador.xp:.1f} / {jugador.xp_siguiente}", True, COLOR_XP)
        prog_xp, col_xp = max(0.0, min(1.0, jugador.xp / jugador.xp_siguiente)), COLOR_XP
    pantalla.blit(txt_xp, (x + 14, y + 62))
    txt_monedas = fuente_mini.render(f"Monedas: {jugador.monedas}", True, COLOR_MONEDAS)
    pantalla.blit(txt_monedas, (x + ancho - 14 - txt_monedas.get_width(), y + 62))
    pygame.draw.rect(pantalla, (40, 45, 55), (x + 14, y + 78, ancho - 28, 5), border_radius=3)
    if prog_xp > 0:
        pygame.draw.rect(pantalla, col_xp, (x + 14, y + 78, int((ancho - 28) * prog_xp), 5), border_radius=3)

    # Mini tarjeta de avatar con ángulo de orientación
    avatar_y = y + 90
    pygame.draw.rect(pantalla, (26, 30, 40), (x + 12, avatar_y, ancho - 24, 52), border_radius=6)
    pygame.draw.rect(pantalla, (50, 60, 80), (x + 12, avatar_y, ancho - 24, 52), width=1, border_radius=6)

    pygame.draw.circle(pantalla, jugador.color, (x + 38, avatar_y + 26), 15)
    pygame.draw.circle(pantalla, (255, 255, 255), (x + 38, avatar_y + 26), 15, 2)

    nom_surf = fuente_sub.render(jugador.nombre, True, (255, 255, 255))
    pantalla.blit(nom_surf, (x + 64, avatar_y + 8))
    if TI.es_hereje(jugador):
        her_surf = fuente_mini.render(TI.texto_hereje(jugador), True, COLOR_HEREJE)
        pantalla.blit(her_surf, (x + ancho - 18 - her_surf.get_width(), avatar_y + 10))

    estado_mov = "En movimiento" if jugador.esta_en_movimiento() else "Parado (Regen x2)"
    color_mov = (100, 200, 255) if jugador.esta_en_movimiento() else (100, 255, 140)
    mov_surf = fuente_mini.render(f"{estado_mov} | {jugador.angulo:.0f}°", True, color_mov)
    pantalla.blit(mov_surf, (x + 64, avatar_y + 29))

    # Tarjeta de Herramienta / Arma
    arma = jugador.herramienta
    arma_y = avatar_y + 60
    es_arco = arma is not None and hasattr(arma, "comprar_flechas")
    barra = arma.barra_estado() if arma else None      # carga, giro o furia
    arma_h = 110 if barra else 84
    con_modos = arma is not None and len(arma.MODOS) > 1
    if con_modos or (es_arco and not arma.flechas_infinitas):      # fila del modo o de comprar flechas
        arma_h = 136
    pygame.draw.rect(pantalla, (28, 33, 44), (x + 12, arma_y, ancho - 24, arma_h), border_radius=6)
    if arma and arma.roto:
        color_borde_arma = (210, 80, 70)
    elif arma and arma.activa:
        color_borde_arma = (100, 255, 140)
    else:
        color_borde_arma = (50, 60, 80)
    pygame.draw.rect(pantalla, color_borde_arma, (x + 12, arma_y, ancho - 24, arma_h), width=1, border_radius=6)

    nombre_arma = arma.nombre if arma else "Sin arma"
    fuente_arma = fuente_sub if len(nombre_arma) < LARGO_NOMBRE_ARMA else fuente_mini
    txt_arma_nom = fuente_arma.render(f"🗡 [1] {nombre_arma}", True, (255, 255, 255))
    pantalla.blit(txt_arma_nom, (x + 20, arma_y + 6))

    if arma:
        # Nivel (o ROTA) a la derecha del nombre
        if arma.roto:
            txt_nv = fuente_mini.render("ROTA", True, (255, 90, 80))
        else:
            color_nv = (255, 215, 120) if arma.nivel_maximo() else (160, 200, 255)
            txt_nv = fuente_mini.render(f"Nv {arma.nivel}/{arma.nivel_max}", True, color_nv)
        nv_x = x + ancho - 20 - txt_nv.get_width()
        pantalla.blit(txt_nv, (nv_x, arma_y + 8))

        # Botón [+] del arma (gasta un punto de mejora compartido; repara o sube de nivel)
        if jugador.puntos_mejora >= arma.costo_mejora and arma.mejorable:
            bsize = 16
            rect_btn_arma = pygame.Rect(nv_x - bsize - 8, arma_y + 6, bsize, bsize)
            pygame.draw.rect(pantalla, (34, 78, 44), rect_btn_arma, border_radius=4)
            pygame.draw.rect(pantalla, (100, 230, 130), rect_btn_arma, width=1, border_radius=4)
            signo_arma = fuente_val.render("+", True, (150, 255, 180))
            pantalla.blit(signo_arma, signo_arma.get_rect(center=rect_btn_arma.center))
            botones["__arma__"] = rect_btn_arma

        if arma.roto:
            txt_est_arma = fuente_mini.render("ROTA — [+] para reparar", True, (255, 110, 100))
            txt_dano = fuente_mini.render("Daño inactivo", True, (120, 130, 150))
        elif arma.activa:
            db = arma.debuff_velocidad
            if db <= 0:  # Valor negativo = buff de velocidad (ej. dagas a nivel máx)
                txt_vel = f"+{int(round(-db * 100))}% Vel"
                color_est = (120, 230, 150)
            else:
                txt_vel = f"-{int(round(db * 100))}% Vel"
                color_est = (255, 130, 80)
            txt_est_arma = fuente_mini.render(f"DESENFUNDADA ({txt_vel})", True, color_est)
            if arma.es_escudo:
                txt_dano = fuente_mini.render(f"Bloquea · desgaste -{arma.reduccion_desgaste * 100:g}% · Esc +{arma.bonus_escudos * 100:g}%", True, (120, 200, 255))
            elif es_arco:
                dano_arma = arma.calcular_dano(jugador)
                txt_dano = fuente_mini.render(f"Daño {dano_arma:.1f} · Flechas {arma.texto_flechas}", True, (255, 215, 0))
            elif arma.bono_magico > 0:
                energia = f" · Energía +{arma.bono_energia}" if arma.bono_energia else ""
                txt_dano = fuente_mini.render(f"Daño mágico +{arma.bono_magico * 100:.0f}%{energia}", True, (200, 165, 255))
            else:
                dano_arma = arma.calcular_dano(jugador)
                txt_dano = fuente_mini.render(f"Daño {dano_arma:.1f} · Cad {arma.cadencia_efectiva(jugador):.2f}/s", True, (255, 215, 0))
        else:
            txt_est_arma = fuente_mini.render("GUARDADA (Pulsa [1])", True, (140, 150, 170))
            if arma.es_escudo:
                txt_dano = fuente_mini.render(f"Escudos +{arma.bonus_escudos * 100:g}% · [1] para bloquear", True, (120, 150, 180))
            elif es_arco:
                txt_dano = fuente_mini.render(f"Daño: Fuerza x{arma.multiplicador_dano:.2f} · Flechas {arma.texto_flechas}", True, (180, 160, 90))
            elif arma.bono_magico > 0:
                txt_dano = fuente_mini.render(f"Daño mágico +{arma.bono_magico * 100:.0f}% en la mano", True, (150, 130, 190))
            else:
                txt_dano = fuente_mini.render(f"Daño: Fuerza x{arma.multiplicador_dano:.1f}", True, (180, 160, 90))

        pantalla.blit(txt_est_arma, (x + 20, arma_y + 25))
        pantalla.blit(txt_dano, (x + 20, arma_y + 40))

        # Barra de durabilidad
        txt_dur = fuente_mini.render(f"Durabilidad: {arma.durabilidad:g}/{arma.durabilidad_max}", True, (150, 160, 180))
        pantalla.blit(txt_dur, (x + 20, arma_y + 55))
        bw = ancho - 40
        prog_dur = max(0.0, min(1.0, arma.durabilidad / max(1, arma.durabilidad_max)))
        col_dur = (100, 220, 120) if prog_dur > 0.5 else ((230, 200, 70) if prog_dur > 0.2 else (230, 90, 70))
        pygame.draw.rect(pantalla, (40, 45, 55), (x + 20, arma_y + 71, bw, 6), border_radius=3)
        if not arma.roto and prog_dur > 0:
            pygame.draw.rect(pantalla, col_dur, (x + 20, arma_y + 71, int(bw * prog_dur), 6), border_radius=3)

        if barra:
            texto, color_txt, lleno, color_barra = barra
            pantalla.blit(fuente_mini.render(texto, True, color_txt), (x + 20, arma_y + 82))
            pygame.draw.rect(pantalla, (40, 45, 55), (x + 20, arma_y + 97, bw, 6), border_radius=3)
            if lleno > 0:
                pygame.draw.rect(pantalla, color_barra, (x + 20, arma_y + 97, int(bw * lleno), 6), border_radius=3)

        if con_modos:
            rect_modo = pygame.Rect(x + 20, arma_y + 108, bw, 20)
            pygame.draw.rect(pantalla, (48, 30, 62), rect_modo, border_radius=5)
            pygame.draw.rect(pantalla, (170, 110, 220), rect_modo, width=1, border_radius=5)
            txt_modo = fuente_mini.render(f"[Q] Modo: {arma.MODOS[arma.modo]['nombre']}", True, (225, 200, 245))
            pantalla.blit(txt_modo, txt_modo.get_rect(center=rect_modo.center))
            botones["__modo_arma__"] = rect_modo

        if es_arco and not arma.flechas_infinitas:
            # Boton de compra de flechas (lote de 10). Gris si el carcaj esta lleno o falta energia
            puede_comprar = arma.flechas < arma.capacidad_carcaj and jugador.energia >= arma.costo_flechas
            rect_flechas = pygame.Rect(x + 20, arma_y + 108, bw, 20)
            pygame.draw.rect(pantalla, (34, 60, 78) if puede_comprar else (36, 40, 50), rect_flechas, border_radius=5)
            pygame.draw.rect(pantalla, (120, 210, 255) if puede_comprar else (70, 78, 92), rect_flechas, width=1, border_radius=5)
            txt_comprar = fuente_mini.render(f"[R] Comprar {arma.flechas_por_lote} flechas · {arma.costo_flechas} En.", True,
                                             (190, 235, 255) if puede_comprar else (120, 128, 140))
            pantalla.blit(txt_comprar, txt_comprar.get_rect(center=rect_flechas.center))
            botones["__flechas__"] = rect_flechas

    # Lista de Estadísticas
    offset_y = arma_y + arma_h + 12
    pct_vel = int(round((jugador.velocidad / jugador.velocidad_base - 1.0) * 100))
    str_pct = f" ({pct_vel:+d}%)" if pct_vel != 0 else ""

    # Cada stat: (etiqueta, valor, color, clave_mejora). clave None = no se puede subir.
    arma_cad = jugador.herramienta
    if arma_cad and arma_cad.cadencia > 0 and not arma_cad.roto:
        cad_txt = f"{arma_cad.cadencia_efectiva(jugador):.2f}/s"
    else:
        cad_txt = f"+{jugador.cadencia:.2f}/s"
    stats = [
        ("Tamaño (Nivel)", f"{jugador.tamano}", (200, 220, 255), None),
        ("Vida", f"{jugador.vida:g} / {jugador.vida_max:g}", (255, 95, 95), "vida"),
        ("Daño", f"{jugador.fuerza:.2f}", (255, 120, 60) if jugador.fuerza > jugador.fuerza_base else (220, 220, 220), "fuerza"),
        ("Velocidad", f"{jugador.velocidad:.2f}{str_pct}", (90, 220, 255) if pct_vel > 0 else ((255, 100, 70) if pct_vel < 0 else (220, 220, 220)), "velocidad"),
        ("Cadencia", cad_txt, (255, 200, 120) if jugador.cadencia > 0 else (220, 220, 220), "cadencia"),
        ("Energía", f"{jugador.energia} / {jugador.energia_max}", (180, 130, 255), "energia"),
        ("Escudo", f"{jugador.escudo:.1f} / {jugador.escudo_max:.0f}", (120, 255, 150), "escudo"),
        ("Escudo M.", f"ANULADO {jugador.anulacion_escudo_magico:.0f}s" if jugador.anulacion_escudo_magico > 0
                      else f"{jugador.escudo_magico:.1f} / {jugador.escudo_magico_max:.0f}",
         (220, 60, 60) if jugador.anulacion_escudo_magico > 0 else (90, 200, 255), "escudo_magico"),
        ("Regen En.", f"+{jugador.bono_regen_energia * 100:.0f}%" + (" (máx)" if jugador.regen_energia_al_tope else ""),
         (150, 210, 255), "regen_energia")
    ]

    puede_subir = jugador.puntos_mejora > 0

    for etiqueta, valor, color_val, clave in stats:
        txt_etiq = fuente_mini.render(f"{etiqueta}:", True, (160, 170, 190))
        pantalla.blit(txt_etiq, (x + 14, offset_y))

        if clave is not None and puede_subir:
            # Botón [+] a la derecha; el valor se corre a su izquierda
            bsize = 16
            rect_btn = pygame.Rect(x + ancho - 14 - bsize, offset_y - 1, bsize, bsize)
            pygame.draw.rect(pantalla, (34, 78, 44), rect_btn, border_radius=4)
            pygame.draw.rect(pantalla, (100, 230, 130), rect_btn, width=1, border_radius=4)
            signo = fuente_val.render("+", True, (150, 255, 180))
            pantalla.blit(signo, signo.get_rect(center=rect_btn.center))
            botones[clave] = rect_btn

            txt_val = fuente_val.render(str(valor), True, color_val)
            pantalla.blit(txt_val, (rect_btn.x - 6 - txt_val.get_width(), offset_y))
        else:
            txt_val = fuente_val.render(str(valor), True, color_val)
            pantalla.blit(txt_val, (x + ancho - 14 - txt_val.get_width(), offset_y))

        # Barra de progreso de Energía
        if etiqueta == "Energía":
            bw = ancho - 28
            bh = 6
            prog_en = max(0.0, min(1.0, jugador.energia / max(1, jugador.energia_max)))
            pygame.draw.rect(pantalla, (40, 35, 55), (x + 14, offset_y + 19, bw, bh), border_radius=3)
            pygame.draw.rect(pantalla, (180, 130, 255), (x + 14, offset_y + 19, int(bw * prog_en), bh), border_radius=3)
            offset_y += 10

        offset_y += 26

    # Boton para volver a la pantalla de seleccion (reprobar rapido)
    rect_menu = pygame.Rect(x + 12, alto - 100, ancho - 24, 24)
    pygame.draw.rect(pantalla, (40, 46, 60), rect_menu, border_radius=6)
    pygame.draw.rect(pantalla, (120, 160, 220), rect_menu, width=1, border_radius=6)
    txt_menu = fuente_sub.render("Volver a selección [M]", True, (180, 210, 255))
    pantalla.blit(txt_menu, txt_menu.get_rect(center=rect_menu.center))
    botones["__menu__"] = rect_menu

    # Pie de página con indicadores
    txt_lvl = fuente_mini.render("[Espacio] golpe · [I] inventario" + (" · [L] nivel" if es_pruebas else ""), True, (150, 200, 255))
    pantalla.blit(txt_lvl, (x + 14, alto - 68))

    if es_pruebas:
        color_hb = (100, 255, 140) if mostrar_hitboxes else (120, 130, 150)
        txt_hb = fuente_mini.render(f"[H] Hitboxes: {'ACTIVAS' if mostrar_hitboxes else 'OCULTAS'}", True, color_hb)
        pantalla.blit(txt_hb, (x + 14, alto - 48))

    txt_salir = fuente_mini.render("[ESC] Salir del juego", True, (110, 120, 140))
    pantalla.blit(txt_salir, (x + 14, alto - 28))

    # Tooltip de estadísticas (al pulsar el icono '?' de la cabecera)
    if info_abierta == "stats":
        lineas_info = [
            "Vida: puntos de vida (se cura con orbes de frutales).",
            "Daño: fuerza del personaje; sube con [+] y con Burst de Fuerza. Es la base del golpe del arma.",
            "Velocidad: desplazamiento; cambia con agua, arma y Destello.",
            "Energía: coste de habilidades. Regenera +1 cada 3s parado, cada 6s en movimiento.",
            "Escudo: absorbe daño físico; se gasta y regenera tras 10s sin recibir golpes.",
            "Escudo M.: absorbe daño mágico (habilidades); se gasta y regenera igual.",
            f"Regen En.: acelera la regeneración de energía (+{REGEN_ENERGIA_POR_PUNTO * 100:.0f}%/punto, máx. +{REGEN_ENERGIA_TOPE * 100:.0f}%); x2 en agua, x4 en zona profunda.",
            "",
            "Clic derecho sobre un enemigo: Autoapuntado (lo miras siempre; -40% Vel;",
            "se suelta a más de 500, en terreno libre o sobre el mismo objetivo).",
            "",
            "Mejora con [+]: cuesta 1 punto (el arma, según su calidad).",
        ]
        if es_pruebas:
            lineas_info.append(f"[L] sube de nivel y otorga {PUNTOS_MEJORA_POR_NIVEL} puntos.")
        dibujar_tooltip(pantalla, x + ancho + 6, y + 40, "Estadísticas",
                        lineas_info, fuente_sub, fuente_mini)

    return botones


# -----------------------------
# EJECUCIÓN PRINCIPAL DEL MUNDO (PYGAME)
# -----------------------------
ITERACIONES_SEPARACION = 2   # pasadas por frame para resolver solapamientos entre cuerpos
# Cuerpo de niebla (Espectro): al terminar, busqueda del hueco libre mas cercano en anillos
PASO_BUSQUEDA_HUECO = 8      # px entre anillos de la busqueda
ALCANCE_BUSQUEDA_HUECO = 1500  # px maximos de busqueda (una roca gigante mide 150-300)


def rect_circulo_colisionan(rect, centro, radio):
    """Colision entre un rectangulo (hitbox del arma) y un circulo (enemigo)."""
    cx = max(rect.left, min(centro.x, rect.right))
    cy = max(rect.top, min(centro.y, rect.bottom))
    dx = centro.x - cx
    dy = centro.y - cy
    return (dx * dx + dy * dy) <= radio * radio


def punto_libre(punto, radio, rocas, circulares, cuerpos, limite=LIMITE):
    """True si un circulo en 'punto' no toca rocas, obstaculos circulares (centro, radio),
    cuerpos solidos ni sale del mapa."""
    if not limite.dentro(punto, radio):
        return False
    if any(rect_circulo_colisionan(r.rect, punto, radio) for r in rocas):
        return False
    if any((punto - c).length() < r + radio for c, r in circulares):
        return False
    return not any((punto - c.posicion).length() < c.radio + radio for c in cuerpos)


def sacar_a_hueco_libre(entidad, rocas, circulares, cuerpos, limite=LIMITE, alcance_max=None):
    """Cuerpo de niebla al terminar: si la entidad quedo dentro de algo, la mueve al punto libre
    mas cercano (anillos cada PASO_BUSQUEDA_HUECO px). Devuelve True si la movio."""
    radio = entidad.radio
    origen = pygame.Vector2(entidad.posicion)
    alcance_max = alcance_max or ALCANCE_BUSQUEDA_HUECO
    alcance = alcance_max + radio
    zona = pygame.Rect(0, 0, alcance * 2, alcance * 2)
    zona.center = (round(origen.x), round(origen.y))
    rocas = [r for r in rocas if zona.colliderect(r.rect)]
    circulares = [(c, r) for c, r in circulares if (c - origen).length() <= alcance + r]
    cuerpos = [c for c in cuerpos if c is not entidad and (c.posicion - origen).length() <= alcance + c.radio]
    libre = lambda p: punto_libre(p, radio, rocas, circulares, cuerpos, limite)
    if libre(origen):
        return False
    for d in range(PASO_BUSQUEDA_HUECO, alcance_max + 1, PASO_BUSQUEDA_HUECO):
        pasos = max(8, int(math.tau * d / PASO_BUSQUEDA_HUECO))
        for k in range(pasos):
            ang = math.tau * k / pasos
            p = origen + pygame.Vector2(math.cos(ang), math.sin(ang)) * d
            if libre(p):
                entidad.posicion = p
                entidad.destino = p.copy()
                entidad.empuje.update(0, 0)
                return True
    return False


def hitboxes_de_armas_chocan(arma_a, arma_b):
    """True si alguna hitbox del arma A toca alguna del arma B (choque de filos)."""
    rects_b = [h for h in arma_b.obtener_hitboxes() if h]
    if not rects_b:
        return False
    for ha in arma_a.obtener_hitboxes():
        if ha and ha.collidelist(rects_b) != -1:
            return True
    return False


COLOR_MIRA = (255, 60, 60)

# Experiencia y muerte del jugador
COLOR_XP = (120, 200, 255)
COLOR_XP_MAX = (255, 215, 120)
COLOR_HEREJE = (235, 90, 90)          # titulo Hereje (panel y avisos)
COLOR_MONEDAS = (245, 200, 70)
DURACION_TEXTO_FLOTANTE = 1.4      # s que dura un "+2 XP" / "NIVEL 5" sobre el personaje
SUBIDA_TEXTO_FLOTANTE = 40         # px que sube en ese tiempo
ALFA_PANTALLA_MUERTE = 170
DURACION_AVISO_TOTEM = 3.5         # s que se ve "El Tótem de vida te salvó"
COLOR_TOTEM_AVISO = (120, 240, 150)
# Teclas para probar: solo le funcionan al personaje de pruebas (shadow498)
def _invocar_delante(fauna, jugador, clave):
    """Invoca la criatura 'clave' 100px delante del jugador, subiendo su nivel si hace falta."""
    nivel = next((n for c, _, n, _ in FAUNA.CRIATURAS_INVOCABLES if c == clave), 1)
    objetivo = min(nivel, jugador.nivel_maximo)
    while jugador.nivel < objetivo:
        jugador.subir_nivel()
    rad = math.radians(jugador.angulo)
    p = jugador.posicion + pygame.Vector2(math.sin(rad), -math.cos(rad)) * 100
    return fauna.invocar(clave, p.x, p.y)


TECLAS_PRUEBA = (pygame.K_h, pygame.K_j, pygame.K_k, pygame.K_l, pygame.K_n, pygame.K_p, pygame.K_t, pygame.K_y,
                 pygame.K_0, pygame.K_f, pygame.K_u, pygame.K_o, pygame.K_z)
TECLA_CAMBIAR_MAPA = pygame.K_z    # [Z] (shadow498): saltar al otro mapa (principal <-> elfico)
CORRUPCION_PRUEBA = 25.0           # [U] (prueba): corrupcion que gana Darkness
LARGO_NOMBRE_ARMA = 20             # desde aqui el nombre del arma va en letra pequeña en el panel
COLOR_CORRUPCION = (225, 60, 95)
COLOR_PENUMBRA = (150, 120, 200)   # aviso de la Penumbra del slime umbrio
TEXTO_CORRUPCION = {"divide": "La corrupción te divide: vence a tu demonio",
                    "vence": "Darkness evoluciona: Eternal Darkness Requiem"}
MONEDAS_PRUEBA = 100               # [K] (prueba): monedas para probar el Gacha
PROB_DEBUG_TOTEM = 0.2             # [T] (prueba): probabilidad de dar un tótem en vez de un anillo
PUNTOS_PRUEBA_SHADOW = 999         # shadow498: puntos de mejora extra para editar las stats con el panel ([L] o botones +)


# Parpadeo rojo al perder vida (cualquier ser vivo: jugador, maniqui, fauna y sombras)
PARPADEO_DURACION = 0.3        # s que dura el parpadeo tras perder vida
PARPADEO_PERIODO = 0.075       # s de cada fase encendido/apagado (2 destellos)
PARPADEO_ALFA = 170            # opacidad maxima del rojo
PARPADEO_COLOR = (255, 40, 40)
_cache_parpadeo = {}


def actualizar_parpadeos(entidades, dt):
    """Detecta quien perdio vida desde el cuadro anterior (golpes, efectos, terreno...) y
    arranca su parpadeo. Guarda en cada entidad su vida previa y el tiempo de parpadeo."""
    for e in entidades:
        vida = getattr(e, "vida", None)
        if vida is None:
            continue
        previa = getattr(e, "_vida_parpadeo", None)
        if previa is not None and vida < previa:
            e._t_parpadeo = PARPADEO_DURACION
        elif getattr(e, "_t_parpadeo", 0.0) > 0:
            e._t_parpadeo = max(0.0, e._t_parpadeo - dt)
        e._vida_parpadeo = vida


def _visible_para_parpadeo(e):
    if getattr(e, "vivo", True) is False:
        return False
    return not (getattr(e, "invisible", False) or getattr(e, "en_cueva", False)
                or getattr(e, "sumergido", False) or getattr(e, "estado", "") == "escondido")


def dibujar_parpadeos(pantalla, entidades, desplazamiento):
    """Tinte rojo sobre el cuerpo mientras dura el parpadeo: dos destellos que se apagan."""
    for e in entidades:
        t = getattr(e, "_t_parpadeo", 0.0)
        if t <= 0 or not _visible_para_parpadeo(e):
            continue
        transcurrido = PARPADEO_DURACION - t
        if int(transcurrido / PARPADEO_PERIODO) % 2:
            continue                                   # fase apagada
        radio = max(4, int(getattr(e, "radio", 12)))
        alfa = int(PARPADEO_ALFA * t / PARPADEO_DURACION)
        if getattr(e, "sprite", None) is not None:
            e.sprite.dibujar_tinte(pantalla, e, round(e.posicion.x - desplazamiento[0]),
                                   round(e.posicion.y - desplazamiento[1]), (*PARPADEO_COLOR, alfa))
            continue
        clave = (radio, alfa // 10)
        sup = _cache_parpadeo.get(clave)
        if sup is None:
            sup = pygame.Surface((radio * 2 + 2, radio * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(sup, (*PARPADEO_COLOR, (alfa // 10) * 10), (radio + 1, radio + 1), radio)
            _cache_parpadeo[clave] = sup
        pantalla.blit(sup, (round(e.posicion.x - desplazamiento[0]) - radio - 1,
                            round(e.posicion.y - desplazamiento[1]) - radio - 1))


def dibujar_mira(pantalla, objetivo, desplazamiento):
    """Mira roja del Autoapuntado sobre el objetivo: anillo con cuatro marcas."""
    cx = round(objetivo.posicion.x - desplazamiento[0])
    cy = round(objetivo.posicion.y - desplazamiento[1])
    r = objetivo.radio + 10
    pygame.draw.circle(pantalla, COLOR_MIRA, (cx, cy), r, 2)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        pygame.draw.line(pantalla, COLOR_MIRA, (cx + dx * (r - 5), cy + dy * (r - 5)),
                         (cx + dx * (r + 6), cy + dy * (r + 6)), 2)


def resolver_solapamientos(entidades):
    """Separa los cuerpos circulares que se solapan (jugador, invocaciones, maniqui) para que
    no queden uno encima de otro. Cada uno necesita `posicion`, `radio` y `masa`: el de menos
    masa cede mas (masa infinita = no se mueve). Si dos cuerpos coinciden exactamente se
    separan en una direccion aleatoria."""
    for _ in range(ITERACIONES_SEPARACION):
        for i in range(len(entidades)):
            a = entidades[i]
            for j in range(i + 1, len(entidades)):
                b = entidades[j]
                minima = a.radio + b.radio
                delta = b.posicion - a.posicion
                dist2 = delta.length_squared()
                if dist2 >= minima * minima:
                    continue
                ma, mb = a.masa, b.masa
                if math.isinf(ma) and math.isinf(mb):
                    continue
                if dist2 == 0:
                    ang = random.uniform(0, math.tau)
                    normal = pygame.Vector2(math.cos(ang), math.sin(ang))
                    solape = minima
                else:
                    dist = math.sqrt(dist2)
                    normal = delta / dist
                    solape = minima - dist
                # Parte del solape que cede cada uno (proporcional a la masa del otro)
                if math.isinf(ma):
                    parte_a, parte_b = 0.0, 1.0
                elif math.isinf(mb):
                    parte_a, parte_b = 1.0, 0.0
                else:
                    parte_a, parte_b = mb / (ma + mb), ma / (ma + mb)
                a.posicion -= normal * (solape * parte_a)
                b.posicion += normal * (solape * parte_b)


# -----------------------------
# COMBATIENTES (Fase 1 del plan de NPC)
# -----------------------------
# Todo personaje que pelea (el jugador y, mas adelante, los NPC) pasa por las mismas funciones:
# combatiente_golpes -> combatiente_habilidades -> combatiente_estado. El jugador las llama desde
# el bucle de iniciar_mundo en el orden de siempre (entre medias van pasos solo del mundo); los
# demas combatientes las llaman seguidas en actualizar_combatiente. Las ordenes llegan como
# "intenciones" del Personaje (mover_a, pulsar_ataque, pulsar_habilidad...): el jugador las genera
# con el teclado y el raton; un bot las generara con su inteligencia (Fase 4).
VISTA_COMBATIENTE = (1800, 1200)    # px alrededor de un combatiente no jugador en los que ve enemigos
ZONA_OBSTACULOS_MOVER = 400         # px alrededor de un combatiente cuyos obstaculos mira mover()


class Contexto:
    """Lo que comparten todos los combatientes del mundo (antes, variables sueltas del bucle)."""

    def __init__(self, rocas, vegetacion, charcos, fauna, limites_mundo):
        self.rocas = rocas
        self.vegetacion = vegetacion
        self.charcos = charcos
        self.fauna = fauna
        self.limites_mundo = limites_mundo
        self.combatientes = []          # personajes que no son el jugador (NPC)
        # Fase 3: obstaculos por celdas (mover y dibujar preguntan solo por lo cercano) y zonas
        # del fondo que hay que redibujar (lagos evaporados; lo destruido lo anota la vegetacion)
        self.obstaculos = RejillaObstaculos(rocas, vegetacion)
        self.cambios_fondo = []
        # Fase 4: limite del mapa, rejilla de paso y cola de rutas de los bots (si hay NPC)
        self.limite = LIMITE
        self.rejilla_paso = None
        self.cola_rutas = None
        self.cambios_vistos = 0         # obstaculos destruidos ya aplicados a la rejilla de paso

    def salir_a_hueco(self, c):
        """Antiatascos de un bot: al hueco libre mas cercano."""
        materializar(c, self)

    def actualizar_paso(self):
        """Lo destruido desde la ultima vez vuelve a ser pisable en la rejilla de paso."""
        if self.rejilla_paso is None:
            return
        nuevos = self.vegetacion.cambios[self.cambios_vistos:]
        self.cambios_vistos = len(self.vegetacion.cambios)
        for rect in nuevos:
            self.rejilla_paso.actualizar_zona(rect, self.obstaculos, _PERSONAJE_PASO,
                                              lambda p, r, rocas, circ: punto_libre(p, r, rocas, circ, [], LIMITE))

    def agregar_combatiente(self, personaje, cerebro=None):
        """Mete un personaje en el mundo. 'cerebro(c, ctx, jugador)' (opcional) decide sus
        intenciones; se llama cada 'pensar_cada' s, repartido entre fotogramas (IA escalonada)."""
        personaje.es_combatiente = True
        personaje.cerebro = cerebro
        personaje.modo = "activo"            # activo, intermedio o resumido (nivel de detalle)
        personaje.pensar_cada = random.uniform(*PENSAR_CADA)
        personaje.t_pensar = random.uniform(0, personaje.pensar_cada)   # desfase: no piensan todos a la vez
        personaje.t_resumen = 0.0
        self.combatientes.append(personaje)
        return personaje


def vista_de(c):
    """Rectangulo del mundo que 've' un combatiente (para buscar a sus enemigos)."""
    ancho, alto = VISTA_COMBATIENTE
    return pygame.Rect(round(c.posicion.x - ancho / 2), round(c.posicion.y - alto / 2), ancho, alto)


def enemigos_de(c, ctx, jugador, animales=None):
    """Objetivos de un combatiente que no es el jugador: el jugador, los demas combatientes y los
    animales que tiene cerca. 'animales': los de la zona activa ya buscados en este fotograma (asi
    no se recorre toda la fauna por cada NPC). Facciones (Fase 5): nunca los de su raza (sin fuego
    amigo), solo los animales que su raza ataca, y lo que no es un personaje (tus sombras) solo si
    le ha atacado; el maniqui, los vendedores y la tumba nunca."""
    rivales = ([jugador] if jugador is not c and jugador.vida > 0 else []) + \
        [o for o in ctx.combatientes if o is not c and o.vida > 0 and not FC.misma_raza(c, o)]
    agresor = getattr(c, "ultimo_agresor", None)
    if agresor is not None and not isinstance(agresor, Personaje) and getattr(c, "t_agresor", 0) > 0 \
            and getattr(agresor, "vivo", True) and not getattr(agresor, "es_tumba", False) \
            and agresor not in rivales and hasattr(agresor, "recibir_dano"):
        rivales.append(agresor)                # una sombra que le ataco
    vista = vista_de(c)
    if animales is None:
        animales = ctx.fauna.animales_con_vida(vista)
    else:
        zona = vista.inflate(FAUNA.MARGEN_CULL * 2, FAUNA.MARGEN_CULL * 2)
        animales = [a for a in animales if zona.collidepoint(a.posicion.x, a.posicion.y)]
    if getattr(c, "raza", None) in (FC.ELFOS, FC.ENANOS):
        animales = [a for a in animales if FC.puede_atacar_animal(c, a)]
    return rivales + animales


SOMBRA_AGRESORA = 80            # px: una sombra tuya asi de cerca de un NPC herido es quien le ataco...
JUGADOR_LEJOS = 120             # ... si tu estas mas lejos que esto (no le diste tu)


def criaturas_de(p):
    return [cr for h in p.fuentes_criaturas() for cr in getattr(h, "criaturas", ()) if getattr(cr, "vivo", True)]


def agresor_del_jugador(npc, jugador):
    """Quien hirio a 'npc' en tu turno: tu, o la sombra tuya pegada a el si tu estas lejos. Asi el
    NPC se defiende de esa sombra (y solo ataca a tus sombras si le atacan, Fase 5)."""
    if (jugador.posicion - npc.posicion).length() <= JUGADOR_LEJOS:
        return jugador
    cerca = [cr for cr in criaturas_de(jugador) if (cr.posicion - npc.posicion).length() <= SOMBRA_AGRESORA]
    if not cerca:
        return jugador
    return min(cerca, key=lambda cr: (cr.posicion - npc.posicion).length_squared())


def es_del_jugador(x, jugador):
    """El jugador o una de sus sombras."""
    return x is not None and (x is jugador or any(x is cr for h in jugador.fuentes_criaturas()
                                                  for cr in getattr(h, "criaturas", ())))


def golpear_personaje(atacante, obj, dano, arma):
    """Golpe de arma a un personaje (jugador o NPC), con las mismas reglas que el golpe del maniqui:
    invulnerable tras otro golpe, el Escudo desenfundado lo bloquea (repele al atacante y desgasta
    su arma) y marca al agresor para que sus sombras de anillo lo defiendan."""
    if obj.invulnerable:
        return
    TL.marcar_agresor(obj, atacante)
    if getattr(atacante, "ultimo_agresor", None) is obj:
        atacante.t_agresor = TL.AGRESION_MEMORIA    # mientras le siga golpeando no lo olvida
    if dano > 0 and obj.bloquear_con_escudo(dano, atacante.posicion):
        if hasattr(atacante, "aplicar_empuje"):
            atacante.aplicar_empuje(atacante.posicion - obj.posicion, obj.herramienta.puntos_empuje)
        arma.desgastar(1)
        return
    if dano > 0:
        atacante.golpear_con_arma(obj, dano, arma.tipo_dano)
        obj.aplicar_empuje(obj.posicion - atacante.posicion, arma.puntos_empuje)
        obj.marcar_golpe()
        arma.desgastar(1)


def golpe_de_martillo(c, arma, enemigos):
    """Martillo de guerra: al caer al suelo suelta una onda que hiere a los que no golpeo de frente
    y empuja un poco a todos. Entre todos los animales gasta 1 de durabilidad como mucho."""
    centro = arma.caer(c)
    if centro is None:
        return
    dano = round(arma.calcular_dano(c) * arma.ONDA_FRACCION * factor_dano_infligido(c), 2)
    gasta = not arma.enemigos_golpeados
    for e in enemigos:
        hacia = e.posicion - centro
        if not getattr(e, "vivo", True) or hacia.length() > arma.ONDA_RADIO + e.radio:
            continue
        if id(e) not in arma.enemigos_golpeados and dano > 0:
            arma.enemigos_golpeados.add(id(e))
            if isinstance(e, Personaje):
                golpear_personaje(c, e, dano, arma)
            elif hasattr(e, "recibir_dano"):
                c.golpear_con_arma(e, dano, arma.tipo_dano)
                if gasta:
                    arma.desgastar(1)
                    gasta = False
        if hasattr(e, "aplicar_empuje"):
            e.aplicar_empuje(e.posicion - c.posicion, arma.ONDA_EMPUJE)


def combatiente_golpes(c, dt, enemigos):
    """Arma del combatiente: su animacion, el ataque mantenido y el golpe (choque de armas con
    prioridad o golpe al cuerpo del enemigo)."""
    if c.herramienta:
        c.herramienta.actualizar(dt, c)
        c.actualizar_bonos_arma()
    # Mantener el ataque repite el golpe segun la cadencia del arma
    if c.mantiene_ataque and c.herramienta and not c.controlado:
        c.herramienta.atacar(c)
    arma_actual = c.herramienta
    if not (arma_actual and getattr(arma_actual, "golpeando", False)):
        return
    for enemigo in enemigos:
        if id(enemigo) in arma_actual.enemigos_golpeados:
            continue
        arma_enemiga = getattr(enemigo, "herramienta", None)
        # 1) Choque de armas: mi filo toca su espada -> repelido mutuo igual + ambas se desgastan
        if (arma_enemiga and not arma_enemiga.roto
                and hitboxes_de_armas_chocan(arma_actual, arma_enemiga)):
            arma_actual.enemigos_golpeados.add(id(enemigo))
            fuerza_choque = max(arma_actual.puntos_empuje, arma_enemiga.puntos_empuje)
            dir_al_enemigo = enemigo.posicion - c.posicion
            c.aplicar_empuje(-dir_al_enemigo, fuerza_choque)                # yo retrocedo
            if hasattr(enemigo, "aplicar_empuje"):
                enemigo.aplicar_empuje(dir_al_enemigo, fuerza_choque)       # el enemigo retrocede igual
            arma_actual.desgastar(1)
            arma_enemiga.desgastar(1)
            continue
        # 2) Golpe al cuerpo del enemigo
        tocado = any(
            hb and rect_circulo_colisionan(hb, enemigo.posicion, enemigo.radio)
            for hb in arma_actual.obtener_hitboxes()
        )
        if not tocado:
            continue
        arma_actual.enemigos_golpeados.add(id(enemigo))
        dano = arma_actual.calcular_dano(c)
        dano = round(dano * factor_dano_infligido(c), 2)    # corroido o debilitado: pega menos
        if isinstance(enemigo, Personaje):
            golpear_personaje(c, enemigo, dano, arma_actual)
        elif dano > 0 and hasattr(enemigo, "recibir_dano"):
            c.golpear_con_arma(enemigo, dano, arma_actual.tipo_dano)
            if hasattr(enemigo, "aturdir_ataque"):
                enemigo.aturdir_ataque()     # retrasa su siguiente ataque (animales)
            if hasattr(enemigo, "aplicar_empuje"):
                enemigo.aplicar_empuje(enemigo.posicion - c.posicion, arma_actual.puntos_empuje)
            arma_actual.desgastar(1)
    if hasattr(arma_actual, "caer"):
        golpe_de_martillo(c, arma_actual, enemigos)


def combatiente_habilidades(c, ctx, dt, enemigos):
    """Proyectiles, regeneracion, habilidades (equipadas y guardadas), sombras de los anillos,
    cuchillas, explosiones y combustible del combatiente."""
    c.actualizar_bonos_dominio()
    # Proyectiles (Disparo Veloz, Carga de Fuego, Disparo Venenoso, flechas): chocan con las rocas
    c.actualizar_proyectiles(dt, ctx.limites_mundo, ctx.rocas)
    # Los proyectiles desaparecen al salir del mapa
    c.proyectiles = [p for p in c.proyectiles if LIMITE.dentro(p.posicion, -p.radio)]
    for p in c.proyectiles:
        if not p.activo or getattr(p, "clavada", False):
            continue
        for enemigo in enemigos:
            if not getattr(enemigo, "vivo", True):
                continue
            if rect_circulo_colisionan(p.hitbox, enemigo.posicion, enemigo.radio):
                if hasattr(p, "puntos_empuje"):
                    # Flecha: daño fisico, empuje fijo del arma y desgaste del arco si hace daño
                    aplicado = c.golpear_con_arma(enemigo, p.dano, p.tipo_dano)
                    enemigo.aplicar_empuje(p.direccion, p.puntos_empuje)
                    if aplicado > 0:
                        p.arco.flecha_acierta(p, enemigo)
                        if getattr(c, "flecha_especial", None):
                            EL.efecto_flecha(c, enemigo)        # elfos del frio y oscuros
                elif hasattr(enemigo, "recibir_dano"):
                    tipo_p = getattr(p, "tipo_dano", "magico")
                    dano_p = c.potenciar_magico(p.dano) if tipo_p == "magico" else p.dano
                    if hasattr(p, "quemadura_dano"):
                        dano_p = dano_fuego(enemigo, dano_p)        # floral: doble de fuego
                    enemigo.recibir_dano(dano_p, tipo_p, enemigo.posicion - p.posicion)
                if hasattr(p, "quemadura_dano") and hasattr(enemigo, "quemadura"):
                    aplicar_quemadura(enemigo, p.quemadura_dano, p.quemadura_duracion)
                    encender_combustible(enemigo, p.dano)   # combustible pegado: +50 % por carga
                if hasattr(p, "veneno_total") and hasattr(enemigo, "veneno"):
                    aplicar_veneno(enemigo, c.potenciar_magico(p.veneno_total), p.veneno_duracion)
                    if p.corrosion_tope is not None:
                        aplicar_corrosion(enemigo, p.corrosion_tope, p.veneno_duracion, impacto=True)
                if hasattr(p, "impactar"):
                    p.impactar()            # Estrella Ignea: explota 0.5 s despues
                p.activo = False
                break
    c.proyectiles = [p for p in c.proyectiles if p.activo]

    # Regeneración de energía y de los escudos físico y mágico
    c.actualizar_regeneracion(dt)
    c.actualizar_regeneracion_escudo(dt)
    c.actualizar_regeneracion_escudo_magico(dt)

    # Habilidades equipadas; las guardadas en la colección siguen su recarga
    for hab in c.habilidades:
        hab.actualizar(dt, c)
    for hab in c.habilidades_guardadas():
        hab.actualizar(dt, c)
    # Sombras de los anillos (lo siguen y lo defienden)
    c.sombras_anillo.actualizar(dt, c)

    # Cuchillas de Cortar: golpean al primer enemigo o destruyen una roca/arbusto
    for hab in c.habilidades:
        if hasattr(hab, "actualizar_cuchillas"):
            destruidas = hab.actualizar_cuchillas(ctx.rocas, ctx.vegetacion.arbustos, ctx.vegetacion.arboles,
                                                  enemigos, LIMITE, ctx.obstaculos)
            ctx.vegetacion.liberar_obstaculos(destruidas)
            ctx.obstaculos.quitar(destruidas)
    # Estrella Ignea: choques con troncos/arbustos, explosiones y suelo en llamas
    for hab in c.habilidades:
        if hasattr(hab, "actualizar_explosiones"):
            destruidas, evaporado = hab.actualizar_explosiones(dt, c, enemigos, ctx.rocas, ctx.vegetacion.arbustos,
                                                               ctx.vegetacion.arboles, ctx.charcos)
            ctx.vegetacion.liberar_obstaculos(destruidas)
            for centro_ev, radio_ev in evaporado:
                ctx.fauna.quitar_fauna_acuatica(centro_ev, radio_ev)
                ctx.cambios_fondo.append(pygame.Rect(round(centro_ev.x - radio_ev), round(centro_ev.y - radio_ev),
                                                     round(radio_ev * 2) + 1, round(radio_ev * 2) + 1))

    # Dominio y esferas del infinito
    for hab in c.habilidades:
        if hasattr(hab, "actualizar_mundo"):
            hab.actualizar_mundo(dt, c, ctx, enemigos)

    # Combustible de Desmantelar: suelto, pegado a enemigos, explosiones y suelo en llamas
    c.combustible.actualizar(dt, c, enemigos, ctx.charcos)


def combatiente_estado(c, ctx, dt, enemigos, enemigos_sin_tumba):
    """Ondas, auras y telarañas del combatiente, sus efectos y estados, el terreno (agua y zona
    profunda), el autoapuntado y el movimiento con empuje."""
    # Ondas Sonoras: anillos que golpean una vez a cada enemigo (atraviesan obstaculos)
    for hab in c.habilidades:
        if hasattr(hab, "actualizar_ondas"):
            hab.actualizar_ondas(dt, enemigos)
    # Auras (Aura Electrica, Relampago, humo de Corrosion), tambien las otorgadas
    for hab in c.habilidades_en_efecto():
        if hasattr(hab, "actualizar_dano_enemigos"):
            hab.actualizar_dano_enemigos(dt, enemigos_sin_tumba, c)
    # Sombra Araña: las telaranas atrapan a los enemigos que las pisan
    for hab in c.habilidades:
        if hasattr(hab, "actualizar_telaranas"):
            hab.actualizar_telaranas(dt, enemigos_sin_tumba)
    # Efectos temporales otorgados (ej. por Golpe de Suerte), desangrado, invulnerabilidad,
    # veneno, ralentizacion, fundido de Paso 0 y anillo de regeneracion
    c.actualizar_efectos(dt)
    c.actualizar_desangrado(dt)
    c.actualizar_invulnerabilidad(dt)
    c.actualizar_reloj(dt)
    c.actualizar_bloqueos(dt)
    c.actualizar_maldad(dt)
    c.actualizar_veneno(dt)
    c.actualizar_ralentizacion(dt)
    c.actualizar_desvanecimiento(dt)
    c.actualizar_talismanes(dt)
    c.actualizar_sobrecarga(dt, enemigos_sin_tumba)    # anillo de sobrecarga
    c.actualizar_sol_luna(dt, enemigos_sin_tumba)
    # Estados puestos por otros combatientes (quemadura, corrosion, sueno, huida, telarana)
    c.actualizar_estados(dt)

    # Terreno: ¿pisa agua? ¿zona profunda de un lago grande? (10 de daño por segundo; ninguno
    # con el anillo de velocidad acuática)
    c.en_agua = not c.en_vacio and any(ch.contiene(c.posicion) for ch in ctx.charcos)
    c.en_agua_profunda = not c.en_vacio and any(ch.en_zona_peligro(c.posicion) for ch in ctx.charcos)
    if c.en_agua_profunda and c.bono_agua <= 0 and not c.aislado:
        c.tiempo_dano_lago += dt
        while c.tiempo_dano_lago >= 1.0:
            c.tiempo_dano_lago -= 1.0
            c.vida = max(0, c.vida - DANO_LAGO_PROFUNDO)
    else:
        c.tiempo_dano_lago = 0.0

    # Autoapuntado: mira al objetivo (o lo suelta si muere o sale de rango) antes de moverse
    c.actualizar_autoapuntado(dt)
    # Velocidad acumulando debuffs y buffs
    c.actualizar_velocidad()
    # Mover respetando el cuadrado del mapa y las rocas. Con Cuerpo de niebla (Espectro) solo lo
    # frenan las cuevas de oso y los arbustos en los que no cabe.
    # Solo los obstaculos cercanos (en un fotograma nadie se mueve ni la mitad de esto): el
    # resultado es el mismo y mover() no recorre todas las rocas del mapa en cada sub-paso
    lado = 2 * max(ZONA_OBSTACULOS_MOVER, math.ceil(c.velocidad) + 2 * c.radio)
    zona = pygame.Rect(0, 0, lado, lado)
    zona.center = (round(c.posicion.x), round(c.posicion.y))
    rocas_cerca = ctx.obstaculos.rocas_en(zona)
    if c.inspector or c.en_vacio:               # ShadowGOD y Vacio infinito: lo atraviesan todo
        c.mover(ctx.limites_mundo, LIMITE, [], [])
    elif c.cuerpo_de_niebla:
        c.mover(ctx.limites_mundo, LIMITE,
                [r for r in rocas_cerca if getattr(r, "es_cueva", False) or getattr(r, "indestructible", False)],
                ctx.obstaculos.obstaculos_cerca(c, zona, con_troncos=False))
    else:
        c.mover(ctx.limites_mundo, LIMITE, rocas_cerca, ctx.obstaculos.obstaculos_cerca(c, zona))
    # Retroceso acumulado por empuje
    c.actualizar_empuje(dt, LIMITE)
    if c.inspector:
        c.vida = c.vida_max                     # ShadowGOD no pierde vida (lagos, hierba, quemadura...)


def salud_de(objetivos):
    """Vida de cada objetivo que no es un personaje (animales, vendedores...) antes de un turno."""
    return [(o, o.vida) for o in objetivos if not isinstance(o, Personaje)]


def marcar_autor(salud_antes, de_npc, autor=None):
    """Quien hirio por ultima vez a cada objetivo: si lo remata un NPC (o sus efectos y sombras
    despues de su golpe), la XP y las monedas no son para el jugador (respuesta del 27/11): la XP
    es para ese NPC ('autor')."""
    for o, vida in salud_antes:
        if o.vida < vida:
            o.ultimo_golpe_npc = de_npc
            o.ultimo_golpe_por = autor if de_npc else None


def actualizar_combatiente(c, ctx, dt, jugador, animales=None):
    """Un fotograma completo de un combatiente que no es el jugador (sus intenciones ya puestas)."""
    enemigos = enemigos_de(c, ctx, jugador, animales)
    antes = salud_de(enemigos)
    combatiente_golpes(c, dt, enemigos)
    combatiente_habilidades(c, ctx, dt, enemigos)
    combatiente_estado(c, ctx, dt, enemigos, enemigos)
    cerca = pygame.Rect(round(c.posicion.x) - c.radio, round(c.posicion.y) - c.radio, c.radio * 2 + 1, c.radio * 2 + 1)
    ctx.vegetacion.actualizar_personaje(dt, c, ctx.obstaculos.arbustos_en(cerca))
    marcar_autor(antes, True, c)
    quedarse_en_territorio(c)


def quedarse_en_territorio(c):
    """Los NPC con territorio (elfos del Mapa Elfico: cada uno en su zona) no salen de el."""
    terr = getattr(c, "territorio", None)
    if terr is not None and not terr.dentro(c.posicion):
        c.posicion = terr.acotar(c.posicion)
        c.hitbox.center = (round(c.posicion.x), round(c.posicion.y))


# -----------------------------
# NIVEL DE DETALLE DE LOS NPC (Fase 3 del plan de NPC)
# -----------------------------
MAX_NPC_ACTIVOS = 8             # NPC con simulacion completa a la vez (los mas cercanos al jugador)
ZONA_ACTIVA_FACTOR = 2.0        # zona activa = la vista de la camara agrandada (media pantalla por lado)
PENSAR_CADA = (0.2, 0.5)        # s entre dos "pensamientos" de un NPC activo (repartidos entre fotogramas)
FACTOR_PENSAR_INTERMEDIO = 3    # un NPC intermedio piensa 3 veces menos a menudo
RESUMEN_CADA = 2.0              # s entre dos pasos de la simulacion resumida (lejos de la camara)
ALCANCE_MATERIALIZAR = 1500     # px que busca hueco libre un NPC que se materializa dentro de algo
                                # (en una montaña el hueco puede quedar lejos)
# XP por minuto segun el nivel en la simulacion resumida, para que un NPC gane lo mismo lejos que
# cerca de la camara. Recalibrada el 02/12/2026 (Fase 7) con los humanos reales en simulacion
# completa y sin Artes de las Sombras (pruebas/resistencia_npc.py, 30 min de juego por partida):
# nv1-9 = media de 3 semillas (0.87 / 1.50 / 1.74 -> 1.38, 513 humano-min); nv10-14, nv15-19 y
# nv20+ = 1 semilla (180 humano-min cada una). Antes (01/12, con invocaciones): 2.56 / 5.55 / 5.25 /
# 5.14. Con esta tabla un NPC que no muere tarda ~6.6 h en llegar al 20 (el jugador simulado, 2.2 h).
XP_POR_MINUTO_RESUMEN = ((1, 1.38), (10, 4.32), (15, 2.62), (20, 5.64))
# Muertes por minuto en la simulacion resumida (x el peligro de la zona: mas en el borde del mapa).
# Medido igual el 02/12/2026: 9 muertes en 1080 humano-min (antes 1 / 350, con pocos datos).
MUERTES_POR_MINUTO_RESUMEN = 1 / 120
PELIGRO_CENTRO, PELIGRO_BORDE = 0.5, 1.5


def dibujo_del_fondo(casa, charcos, vegetacion, obstaculos):
    """Funcion que dibuja lo fijo del mundo en el orden de siempre (suelo, casa, agua, rocas,
    pasto y flores y la base de los arboles: sombra y tronco). FondoPorTrozos la usa una vez por
    trozo; dibujarla directamente en la pantalla da la misma imagen."""
    def dibujar_fondo(superficie, vista_fondo, desplazamiento_fondo):
        dibujar_suelo(superficie, vista_fondo, desplazamiento_fondo)
        casa.dibujar_suelo(superficie, vista_fondo, desplazamiento_fondo)
        for charco in charcos:
            if charco.rect.colliderect(vista_fondo):
                charco.dibujar(superficie, desplazamiento_fondo)
        for roca in obstaculos.rocas_en(vista_fondo):
            roca.dibujar(superficie, desplazamiento_fondo)
        vegetacion.dibujar_cobertura(superficie, vista_fondo, desplazamiento_fondo)
        vegetacion.dibujar_arboles_base(superficie, vista_fondo, desplazamiento_fondo)
        DO.dibujar_quemados(superficie, vista_fondo, desplazamiento_fondo, vegetacion.quemados)
    return dibujar_fondo


def dibujo_del_fondo_elfico(mapa_el, charcos, vegetacion, obstaculos):
    """Como dibujo_del_fondo, con el suelo de las zonas del Mapa Elfico (sin casa)."""
    def dibujar_fondo(superficie, vista_fondo, desplazamiento_fondo):
        dibujar_suelo(superficie, vista_fondo, desplazamiento_fondo)
        mapa_el.geo.pintar_suelo(superficie, vista_fondo, desplazamiento_fondo, mapa_el)
        for charco in charcos:
            if charco.rect.colliderect(vista_fondo):
                charco.dibujar(superficie, desplazamiento_fondo)
        for roca in obstaculos.rocas_en(vista_fondo):
            roca.dibujar(superficie, desplazamiento_fondo)
        vegetacion.dibujar_cobertura(superficie, vista_fondo, desplazamiento_fondo)
        vegetacion.dibujar_arboles_base(superficie, vista_fondo, desplazamiento_fondo)
        DO.dibujar_quemados(superficie, vista_fondo, desplazamiento_fondo, vegetacion.quemados)
    return dibujar_fondo


def cargar_rejilla_paso(nombre_mapa, charcos, vegetacion, rocas):
    """Rejilla de paso de los bots: de la rejilla de rutas guardada con el mapa; si falta, se
    calcula ahora (tarda algo mas)."""
    from juego.terreno import mapa as MAPA
    try:
        return RejillaPaso.cargar(MAPA.ruta_rutas(nombre_mapa), LIMITE.rect.topleft, charcos)
    except (OSError, ValueError):
        r = MAPA.Rejilla(charcos, vegetacion, rocas, MAPA.RADIO_PERSONAJE)
        return RejillaPaso.desde_rutas(LIMITE.rect.topleft, r.celda, r.ancho, r.alto, r.bloqueo, charcos)


# Personaje de referencia para recalcular la rejilla de paso (los arbustos en los que un personaje
# de tamano 1 no cabe son solidos)
_PERSONAJE_PASO = type("PersonajePaso", (), {"radio": 20})()


def zona_activa(vista):
    """Rectangulo del mundo con simulacion completa: la vista agrandada ZONA_ACTIVA_FACTOR veces."""
    return vista.inflate(round(vista.width * (ZONA_ACTIVA_FACTOR - 1)), round(vista.height * (ZONA_ACTIVA_FACTOR - 1)))


def xp_por_minuto_resumen(nivel):
    valor = XP_POR_MINUTO_RESUMEN[0][1]
    for desde, xp in XP_POR_MINUTO_RESUMEN:
        if nivel >= desde:
            valor = xp
    return valor


def peligro_zona(p):
    """Peligro de la zona (multiplica las muertes): de PELIGRO_CENTRO en el centro a PELIGRO_BORDE
    en el borde del mapa (anillos de peligro del Anexo E)."""
    frac = max(0.0, min(1.0, 1 - LIMITE.distancia_al_borde(p) / LIMITE.mitad))
    return PELIGRO_CENTRO + (PELIGRO_BORDE - PELIGRO_CENTRO) * frac


def simular_resumido(c, t, rng=random):
    """Paso de la simulacion resumida de un NPC lejos de la camara durante 't' segundos: avanza
    hacia su destino a su velocidad (sin choques finos, dentro del mapa), gana la XP por minuto
    de su nivel y puede morir segun el peligro de la zona. Las peleas lejos (Fase 5, facciones)
    y el gasto de puntos (Fase 4, inteligencia) llegaran con esas fases."""
    nav = getattr(getattr(c, "cerebro", None), "nav", None)
    puesto = getattr(c, "puesto", None)            # guardianes: vuelven a su puesto y alli se quedan
    if puesto is not None:
        hacia = puesto - c.posicion
        paso = c.velocidad * 60.0 * t
        if hacia.length() > paso:
            hacia.scale_to_length(paso)
        c.posicion = LIMITE.acotar(c.posicion + hacia, c.radio)
        c.destino = pygame.Vector2(c.posicion)
        if nav is not None:
            nav.objetivo, nav.puntos = None, []
        regenerar_fuera_de_pelea(c, t)
        return
    objetivo = nav.objetivo if nav is not None and nav.objetivo is not None else c.destino
    hacia = objetivo - c.posicion
    paso = c.velocidad * 60.0 * t             # 'velocidad' son px por fotograma a 60 fps
    if hacia.length() > paso:
        hacia.scale_to_length(paso)
    elif nav is not None:                     # llego: otro punto al azar para seguir explorando
        ang = rng.uniform(0, math.tau)
        nav.objetivo = LIMITE.acotar(c.posicion + pygame.Vector2(math.cos(ang), math.sin(ang)) * rng.uniform(900, 2500), 400)
        nav.puntos = []
    c.posicion = LIMITE.acotar(c.posicion + hacia, c.radio)
    quedarse_en_territorio(c)
    c.destino = pygame.Vector2(c.posicion)
    # ganar_xp redondea a centesimas: se acumula y se da en centesimas enteras (si no, con poca XP
    # por paso se perderia hasta un 6 % por el redondeo)
    acumulada = getattr(c, "_xp_resumen", 0.0) + xp_por_minuto_resumen(c.nivel) * t / 60.0
    entera = math.floor(acumulada * 100) / 100
    c._xp_resumen = acumulada - entera
    if entera > 0:
        c.ganar_xp(entera)
    if getattr(c, "cerebro", None) is not None:
        regenerar_fuera_de_pelea(c, t)          # lejos no pelea: se regenera como fuera de pelea
        if hasattr(c.cerebro, "_gastar_puntos"):
            c.cerebro._gastar_puntos(c)
    prob_muerte = 1 - (1 - min(1.0, MUERTES_POR_MINUTO_RESUMEN * peligro_zona(c.posicion))) ** (t / 60.0)
    if rng.random() < prob_muerte:
        c.vida = 0


def materializar(c, ctx):
    """Un NPC resumido entra en la zona activa: si cayo dentro de algo, sale al hueco libre mas
    cercano (como al terminar el Cuerpo de niebla)."""
    zona = pygame.Rect(0, 0, (ALCANCE_MATERIALIZAR + 100) * 2, (ALCANCE_MATERIALIZAR + 100) * 2)
    zona.center = (round(c.posicion.x), round(c.posicion.y))
    sacar_a_hueco_libre(c, ctx.obstaculos.rocas_en(zona), ctx.obstaculos.obstaculos_cerca(c, zona), [], LIMITE,
                        ALCANCE_MATERIALIZAR)
    c.destino = pygame.Vector2(c.destino)
    c.hitbox.center = (round(c.posicion.x), round(c.posicion.y))
    nav = getattr(getattr(c, "cerebro", None), "nav", None)
    if nav is not None and nav.objetivo is not None:
        nav.ir_a(c, nav.objetivo, forzar=True)  # la ruta se vuelve a calcular desde aqui


def actualizar_otros_combatientes(ctx, dt, jugador, zona):
    """Nivel de detalle de los NPC: dentro de 'zona' los MAX_NPC_ACTIVOS mas cercanos al jugador
    se simulan completos y piensan a su ritmo; el resto de la zona tambien se mueve y se ve pero
    piensa menos a menudo (intermedio); fuera, simulacion resumida cada RESUMEN_CADA s."""
    dentro = sorted((c for c in ctx.combatientes if zona.collidepoint(c.posicion)),
                    key=lambda c: (c.posicion - jugador.posicion).length_squared())
    # la fauna de la zona activa se busca una vez por fotograma para todos los NPC
    animales = ctx.fauna.animales_con_vida(zona.inflate(*VISTA_COMBATIENTE)) if dentro else []   # cubre la vista de todos
    activos = set(id(c) for c in dentro[:MAX_NPC_ACTIVOS])
    en_zona = set(id(c) for c in dentro)
    for c in list(ctx.combatientes):
        if id(c) not in en_zona:
            c.modo = "resumido"
            c.t_resumen += dt
            if c.t_resumen >= RESUMEN_CADA:
                simular_resumido(c, c.t_resumen)
                c.t_resumen = 0.0
            continue
        if c.modo == "resumido":
            materializar(c, ctx)
            c.t_resumen = 0.0
        c.modo = "activo" if id(c) in activos else "intermedio"
        if c.cerebro is not None:
            c.t_pensar -= dt
            if c.t_pensar <= 0:
                c.t_pensar += c.pensar_cada * (1 if c.modo == "activo" else FACTOR_PENSAR_INTERMEDIO)
                c.cerebro(c, ctx, jugador)
            if hasattr(c.cerebro, "fotograma"):
                c.cerebro.fotograma(c, ctx, dt)  # seguir la ruta y soltar cargas: cada fotograma
            if getattr(c.cerebro, "agresor", None) is jugador:
                TL.marcar_detectado(jugador)     # va a por el jugador (anillo fantasma)
        actualizar_combatiente(c, ctx, dt, jugador, animales)
    if ctx.cola_rutas is not None:
        ctx.cola_rutas.procesar()
    actualizar_odio(ctx, jugador, dt)


# -----------------------------
# ODIO ENTRE RAZAS (Fase 5 del plan de NPC; valores en facciones.py)
# -----------------------------
XP_POR_NPC_LEJOS = 2            # XP x nivel del perdedor que gana el vencedor de una pelea lejos


def peleando(p):
    """Ya esta en una pelea: tiene un agresor reciente o su cerebro defiende o huye."""
    estado = getattr(getattr(p, "cerebro", None), "estado", None)
    return getattr(p, "t_agresor", 0) > 0 or estado in ("Defenderse", "Huir")


def actualizar_odio(ctx, jugador, dt, rng=random):
    """Cada FC.ODIO_CADA s: un NPC que no esta peleando y ve (a FC.ODIO_DISTANCIA px) a alguien
    de otra raza que tampoco pelea tira su odio hacia el; si sale, lo toma por agresor y va a por
    el (el otro se defendera al recibir el golpe). Lejos de la camara las peleas se resuelven con
    una tirada (resolver_peleas_lejos). Devuelve las peleas que empezaron [(quien, contra)]."""
    ctx.t_odio = getattr(ctx, "t_odio", 0.0) + dt
    if ctx.t_odio < FC.ODIO_CADA:
        return []
    ctx.t_odio -= FC.ODIO_CADA
    cerca = [c for c in ctx.combatientes if c.vida > 0 and getattr(c, "modo", "activo") != "resumido"]
    todos = cerca + ([jugador] if jugador.vida > 0 and not jugador.inspector else [])
    peleas = []
    for c in cerca:
        if peleando(c) or getattr(c, "cerebro", None) is None:
            continue
        for o in todos:
            if o is c or FC.misma_raza(c, o) or peleando(o) or not getattr(o, "detectable", True):
                continue
            if TL.distancia_deteccion(o, (o.posicion - c.posicion).length()) > FC.ODIO_DISTANCIA:
                continue
            if FC.tirar_odio(c, o, rng):
                TL.marcar_agresor(c, o)
                c.odio_contra = o
                peleas.append((c, o))
                break
    lejos = [c for c in ctx.combatientes if c.vida > 0 and getattr(c, "modo", None) == "resumido"]
    peleas += resolver_peleas_lejos(lejos, rng)
    return peleas


def poder_npc(c):
    """Poder estimado para las peleas lejos: vida maxima x fuerza (las dos crecen con el nivel)."""
    return max(1.0, c.vida_max * max(0.5, c.fuerza))


def resolver_peleas_lejos(lejos, rng=random):
    """Peleas entre NPC resumidos (lejos de la camara): si se ven y uno odia al otro, gana uno al
    azar segun su poder; el perdedor muere y el ganador se lleva XP_POR_NPC_LEJOS x su nivel y
    queda herido en proporcion al poder del rival."""
    peleas = []
    for i, a in enumerate(lejos):
        for b in lejos[i + 1:]:
            if a.vida <= 0 or b.vida <= 0 or FC.misma_raza(a, b):
                continue
            if (a.posicion - b.posicion).length() > FC.ODIO_DISTANCIA:
                continue
            if not (FC.tirar_odio(a, b, rng) or FC.tirar_odio(b, a, rng)):
                continue
            pa, pb = poder_npc(a), poder_npc(b)
            ganador, perdedor = (a, b) if rng.random() < pa / (pa + pb) else (b, a)
            herida = poder_npc(perdedor) / (pa + pb)
            perdedor.vida = 0
            perdedor.ultimo_agresor = ganador
            ganador.vida = max(1, round(ganador.vida * (1 - herida), 2))
            ganador.ganar_xp(XP_POR_NPC_LEJOS * perdedor.nivel)
            peleas.append((ganador, perdedor))
    return peleas


def retirar_combatientes_muertos(ctx):
    """Quita del mundo a los combatientes sin vida (y a sus sombras). Devuelve los retirados."""
    muertos = [c for c in ctx.combatientes if c.vida <= 0]
    monstruos = getattr(ctx.fauna, "monstruos", None)
    for c in muertos:
        if monstruos is not None:
            monstruos.infectar_muerte(c)        # murio con esporas: ahi nace un hongo
        sombras = []
        for hab in c.coleccion_habilidades + [c.sombras_anillo]:
            for cr in getattr(hab, "criaturas", ()):
                cr.vivo = False
                sombras.append(cr)
        ctx.fauna.olvidar_objetivos([c] + sombras)
        ctx.combatientes.remove(c)
    return muertos


def cuerpos_de_combatiente(c):
    """Cuerpos solidos de un combatiente: el suyo (salvo con Cuerpo de niebla) y sus sombras."""
    cuerpos = [] if c.cuerpo_de_niebla or c.inspector else [c]
    for hab in c.fuentes_criaturas():
        cuerpos.extend(getattr(hab, "criaturas", ()))
    return cuerpos


# -----------------------------
# SHADOWGOD (personaje de inspeccion del mapa, Fase 2 del plan de NPC)
# -----------------------------
NIVELES_ZOOM = (1.0, 0.8, 0.6, 0.4, 0.25, 0.15, 0.1, 0.06)   # 0.06: el mapa entero en pantalla
ZOOM_LIENZO_MIN = 0.4         # hasta aqui se dibuja el mundo real; mas lejos, el mapa (imagen fija)
ESCALA_MAPA_LEJANO = 0.1      # resolucion de la imagen del mapa entero (1770 px)
TECLAS_ACERCAR = (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS)
TECLAS_ALEJAR = (pygame.K_MINUS, pygame.K_KP_MINUS)
COLOR_BOTON_INSPECTOR = (40, 44, 56)
COLOR_BORDE_INSPECTOR = (150, 120, 230)
CUADROS_REFERENCIA = 10       # misma cuadricula A-J / 1-10 que la vista previa del mapa


def dibujar_mapa_lejano(pantalla, area, imagen, vista, z):
    """Vista lejana de ShadowGOD: el trozo visible de la imagen del mapa entero, escalado."""
    e = ESCALA_MAPA_LEJANO
    origen = pygame.Vector2(LIMITE.rect.topleft)
    fuente = pygame.Rect(round((vista.x - origen.x) * e), round((vista.y - origen.y) * e),
                         max(1, round(vista.width * e)), max(1, round(vista.height * e)))
    recorte = fuente.clip(imagen.get_rect())
    if recorte.width <= 0 or recorte.height <= 0:
        return
    destino = pygame.Rect(area.x + round((recorte.x - fuente.x) * z / e), area.y + round((recorte.y - fuente.y) * z / e),
                          max(1, round(recorte.width * z / e)), max(1, round(recorte.height * z / e)))
    pantalla.blit(pygame.transform.scale(imagen.subsurface(recorte), destino.size), destino.topleft)
    pygame.draw.rect(pantalla, COLOR_BORDE_MAPA, pygame.Rect(
        area.x + round((LIMITE.rect.x - vista.x) * z), area.y + round((LIMITE.rect.y - vista.y) * z),
        round(LIMITE.ancho * z), round(LIMITE.alto * z)), 2)


# Anillo de mapa (minimapa) y anillo de brujula (flecha a la tumba junto al personaje)
ESCALA_MINIMAPA = 0.05        # resolucion de la imagen del terreno del minimapa (885 px)
MINIMAPA_LADO = 180           # px en pantalla
MINIMAPA_MARGEN = 12
COLOR_TUMBA_MINIMAPA = (220, 220, 235)
COLOR_JUGADOR_MINIMAPA = (90, 255, 140)
COLOR_FLECHA_BRUJULA = (150, 210, 255)
COLOR_FLECHA_BRUJULA_ACTIVA = (255, 215, 90)
DISTANCIA_FLECHA_BRUJULA = 40  # px desde el centro del personaje


def dibujar_minimapa(pantalla, area, imagen, centro, radio, marcas):
    """Minimapa arriba a la derecha: el terreno alrededor de 'centro' ('radio' px de mundo), el
    jugador en el centro y las marcas [(posicion, color)] que caen dentro."""
    e = ESCALA_MINIMAPA
    origen = pygame.Vector2(LIMITE.rect.topleft)
    fuente = pygame.Rect(round((centro.x - radio - origen.x) * e), round((centro.y - radio - origen.y) * e),
                         max(1, round(radio * 2 * e)), max(1, round(radio * 2 * e)))
    destino = pygame.Rect(area.right - MINIMAPA_LADO - MINIMAPA_MARGEN, area.y + MINIMAPA_MARGEN,
                          MINIMAPA_LADO, MINIMAPA_LADO)
    pygame.draw.rect(pantalla, (12, 14, 18), destino)
    recorte = fuente.clip(imagen.get_rect())
    if recorte.width > 0 and recorte.height > 0:
        k = MINIMAPA_LADO / fuente.width
        trozo = pygame.transform.scale(imagen.subsurface(recorte),
                                       (max(1, round(recorte.width * k)), max(1, round(recorte.height * k))))
        pantalla.blit(trozo, (destino.x + round((recorte.x - fuente.x) * k), destino.y + round((recorte.y - fuente.y) * k)))
    escala = MINIMAPA_LADO / (radio * 2)
    for pos, color in marcas:
        d = (pygame.Vector2(pos) - centro) * escala
        if abs(d.x) <= MINIMAPA_LADO / 2 and abs(d.y) <= MINIMAPA_LADO / 2:
            pygame.draw.circle(pantalla, color, (round(destino.centerx + d.x), round(destino.centery + d.y)), 3)
    pygame.draw.circle(pantalla, COLOR_JUGADOR_MINIMAPA, destino.center, 4)
    pygame.draw.rect(pantalla, COLOR_BORDE_MAPA, destino, 2)


def dibujar_flecha_brujula(pantalla, jugador, destino, desplazamiento):
    """Flecha junto al personaje que apunta a su tumba; dorada mientras camina hacia ella."""
    d = pygame.Vector2(destino) - jugador.posicion
    if d.length_squared() < 1:
        return
    dn = d.normalize()
    perp = pygame.Vector2(-dn.y, dn.x)
    base = jugador.posicion - pygame.Vector2(desplazamiento) + dn * (jugador.radio + DISTANCIA_FLECHA_BRUJULA)
    color = COLOR_FLECHA_BRUJULA_ACTIVA if jugador.caminando_hacia_tumba() else COLOR_FLECHA_BRUJULA
    puntos = [base + dn * 10, base - dn * 6 + perp * 7, base - dn * 6 - perp * 7]
    pygame.draw.polygon(pantalla, color, puntos)
    pygame.draw.polygon(pantalla, (20, 24, 30), puntos, 1)


def dibujar_capas(pantalla, area, datos_mapa, rocas, vista, z, fuente):
    """Capas del mapa (ShadowGOD, tecla [V] o boton): cuadricula de referencia, zonas con nombre,
    puntos de aparicion por raza y cuevas de oso."""
    from juego.terreno import mapa as MAPA
    a_pantalla = lambda p: (round(area.x + (p[0] - vista.x) * z), round(area.y + (p[1] - vista.y) * z))
    paso, paso_y = LIMITE.ancho / CUADROS_REFERENCIA, LIMITE.alto / CUADROS_REFERENCIA
    for k in range(CUADROS_REFERENCIA + 1):
        x = LIMITE.rect.x + k * paso
        y = LIMITE.rect.y + k * paso_y
        pygame.draw.line(pantalla, (235, 235, 235), a_pantalla((x, LIMITE.rect.top)), a_pantalla((x, LIMITE.rect.bottom)), 1)
        pygame.draw.line(pantalla, (235, 235, 235), a_pantalla((LIMITE.rect.left, y)), a_pantalla((LIMITE.rect.right, y)), 1)
    for k in range(CUADROS_REFERENCIA):
        for i in range(CUADROS_REFERENCIA):
            centro = a_pantalla((LIMITE.rect.x + (i + 0.08) * paso, LIMITE.rect.y + (k + 0.08) * paso_y))
            if area.collidepoint(centro):
                txt = fuente.render("%s%d" % ("ABCDEFGHIJ"[i], k + 1), True, (240, 240, 240))
                pantalla.blit(txt, centro)
    for z_ in datos_mapa.get("zonas", []):
        color = MAPA.COLORES_RAZA.get(z_["nombre"], (255, 255, 255))
        c = a_pantalla((z_["x"], z_["y"]))
        if z_.get("rects"):                     # zona con forma de casillas (bosque de los elfos)
            for r in z_["rects"]:
                esquina = a_pantalla((r[0], r[1]))
                pygame.draw.rect(pantalla, color, (esquina, (max(2, round(r[2] * z)), max(2, round(r[3] * z)))), 2)
        else:
            pygame.draw.circle(pantalla, color, c, max(3, round(z_["radio"] * z)), 2)
        txt = fuente.render(z_["nombre"], True, color)
        pantalla.blit(txt, txt.get_rect(center=c))
    for p in datos_mapa.get("puertas", []):
        txt = fuente.render("Puerta: %s" % p["nombre"], True, COLOR_PUERTA_TEXTO)
        destino = pygame.Vector2(a_pantalla(rect_puerta(p).center))
        hacia_dentro = pygame.Vector2(a_pantalla(LIMITE.centro)) - destino
        if hacia_dentro.length_squared() > 0:
            destino += hacia_dentro.normalize() * 40
        pantalla.blit(txt, txt.get_rect(center=(round(destino.x), round(destino.y))))
    for raza, puntos in datos_mapa.get("aparicion", {}).items():
        color = MAPA.COLORES_RAZA.get(raza, (255, 255, 255))
        for p in puntos:
            pygame.draw.circle(pantalla, (0, 0, 0), a_pantalla(p), 7)
            pygame.draw.circle(pantalla, color, a_pantalla(p), 5)
    for r in rocas:
        if hasattr(r, "angulo_entrada"):        # cuevas de oso (las paredes de la casa no)
            pygame.draw.circle(pantalla, (255, 255, 255), a_pantalla(r.rect.center), max(6, round(r.rect.width * z)), 2)


def dibujar_botones_inspector(pantalla, area, zoom, capas, fuente, es_pruebas=False):
    """Botones de vista arriba a la derecha del mundo: dia/noche (solo shadow498), capas y zoom."""
    botones = {}
    x = area.right - 12
    opciones = ([("__dia_noche__", "Dia/Noche [N]")] if es_pruebas else []) + [
        ("__capas__", "Capas [V]" + (" *" if capas else "")),
        ("__zoom_menos__", "-"), ("__zoom_mas__", "+")]
    for clave, texto in opciones:
        sup = fuente.render(texto, True, (235, 235, 245))
        rect = pygame.Rect(0, 0, max(34, sup.get_width() + 16), 30)
        rect.topright = (x, area.y + 12)
        pygame.draw.rect(pantalla, COLOR_BOTON_INSPECTOR, rect, border_radius=6)
        pygame.draw.rect(pantalla, COLOR_BORDE_INSPECTOR, rect, 2, border_radius=6)
        pantalla.blit(sup, sup.get_rect(center=rect.center))
        botones[clave] = rect
        x = rect.left - 8
    txt = fuente.render("zoom x%.2f  (rueda, + / -)" % zoom, True, COLOR_BORDE_INSPECTOR)
    pantalla.blit(txt, (x - txt.get_width() - 8, area.y + 18))
    return botones


class Maniqui:
    """Maniqui de pruebas en el centro del mapa: 100 de vida y escudos fisico y magico de 50,
    lleva una Espada Larga y ataca en intervalos (IA simple); recibe dano y desangrado. Los escudos siguen las mismas reglas que los del
    personaje (reparto, regeneracion tras 10 s sin dano y anulacion del escudo magico por
    Cortar). Al destruirse reaparece a los 5 s con vida y escudos llenos. Es un cuerpo fijo:
    nada lo atraviesa ni lo desplaza (solo su propio retroceso al recibir dano)."""
    VIDA_MAX = 100
    ESCUDO_MAX = 50
    ESCUDO_MAGICO_MAX = 50
    RESPAWN = 5.0
    masa = float("inf")

    def __init__(self, centro):
        self.posicion = pygame.Vector2(centro)
        self.ancla = pygame.Vector2(centro)      # vuelve aqui tras el retroceso
        self.vida_max = self.VIDA_MAX
        self.escudo_max = float(self.ESCUDO_MAX)
        self.escudo_magico_max = float(self.ESCUDO_MAGICO_MAX)
        self.radio = 18
        self.empuje = pygame.Vector2(0, 0)
        # Combate del maniqui (IA simple con espada)
        self.angulo = 0.0
        self.fuerza = 2.0
        self.RANGO_ATAQUE = 150
        self.INTERVALO_ATAQUE = 2.0
        self._reiniciar()

    def _reiniciar(self):
        """Vida y escudos llenos, sin efectos (al crearse y al reaparecer)."""
        self.vida = self.vida_max
        self.escudo = self.escudo_max
        self.escudo_magico = self.escudo_magico_max
        self.tiempo_sin_dano_escudo = 0.0
        self.tiempo_sin_dano_escudo_magico = 0.0
        self.anulacion_escudo_magico = 0.0
        self.escudo_magico_guardado = 0.0
        self.vivo = True
        self.desangrado = None
        self.veneno = None
        self.corrosion = None
        self.ralentizacion = 0.0          # no se mueve, pero la muestra (Onda Sonora)
        self.tiempo_ralentizacion = 0.0
        self.en_agua = False
        self.empuje.update(0, 0)
        self._t_respawn = 0.0
        self.tiempo_desde_ataque = 0.0
        self.herramienta = EspadaLarga()
        self.herramienta.activa = True
        self.quemadura = None
        self.inmovilizado = None
        self.dormido = None               # Palabras Malditas: Duerme
        self.huida = None                 # Palabras Malditas: Huye (no se mueve: solo deja de atacar)

    @property
    def controlado(self):
        """Paralizado, dormido o asustado: no ataca (igual que la fauna)."""
        return self.inmovilizado is not None or self.dormido is not None or self.huida is not None

    def recibir_dano(self, cantidad, tipo_dano="fisico", direccion_empuje=None):
        """Reparte el dano entre su escudo y la vida (mismas reglas que el personaje).
        Devuelve el dano aplicado."""
        d = max(0.0, float(cantidad))
        if d <= 0 or not self.vivo:
            return 0.0
        magico = tipo_dano == "magico"
        absorbido, dano_vida = repartir_dano(d, tipo_dano, self.escudo_magico if magico else self.escudo)
        if magico:
            self.escudo_magico = max(0.0, round(self.escudo_magico - absorbido, 2))
            self.tiempo_sin_dano_escudo_magico = 0.0
        else:
            self.escudo = max(0.0, round(self.escudo - absorbido, 2))
            self.tiempo_sin_dano_escudo = 0.0
        self.vida = max(0.0, round(self.vida - dano_vida, 2))
        total = round(absorbido + dano_vida, 2)
        if direccion_empuje is not None:
            self.aplicar_empuje(direccion_empuje, total)
        if self.vida <= 0:
            self.vivo = False
            self._t_respawn = self.RESPAWN
        return total

    def _regenerar_escudos(self, dt):
        """Tras REGEN_ESCUDO_RETRASO s sin dano, +REGEN_ESCUDO_POR_SEGUNDO por segundo.
        El escudo magico no se regenera mientras esta anulado."""
        if self.escudo < self.escudo_max:
            self.tiempo_sin_dano_escudo += dt
            if self.tiempo_sin_dano_escudo >= REGEN_ESCUDO_RETRASO:
                self.escudo = min(self.escudo_max, round(self.escudo + REGEN_ESCUDO_POR_SEGUNDO * dt, 2))
        if actualizar_anulacion_escudo_magico(self, dt):
            return
        if self.escudo_magico < self.escudo_magico_max:
            self.tiempo_sin_dano_escudo_magico += dt
            if self.tiempo_sin_dano_escudo_magico >= REGEN_ESCUDO_RETRASO:
                self.escudo_magico = min(self.escudo_magico_max, round(self.escudo_magico + REGEN_ESCUDO_POR_SEGUNDO * dt, 2))

    def aplicar_empuje(self, direccion, puntos):
        """Retroceso al recibir dano; luego regresa a su ancla (ver actualizar)."""
        if puntos <= 0:
            return
        dirv = pygame.Vector2(direccion)
        if dirv.length_squared() == 0:
            return
        self.empuje += dirv.normalize() * (puntos * PIXELES_POR_PUNTO_EMPUJE)

    def curar(self, cantidad):
        return 0.0  # el maniqui no se cura

    def actualizar(self, dt, jugador=None):
        if not self.vivo:
            self._t_respawn -= dt
            if self._t_respawn <= 0:
                self._reiniciar()
                self.posicion.update(self.ancla)   # reaparece centrado
            return
        self._regenerar_escudos(dt)
        actualizar_ralentizacion(self, dt)
        # IA simple: mirar al jugador y lanzar golpes en intervalos. No detecta al jugador
        # oculto en un arbusto ni invisible (Paso 0); un golpe ya en marcha sigue su curso.
        if jugador is not None and getattr(jugador, "detectable", True) and not self.controlado:
            hacia = jugador.posicion - self.posicion
            if hacia.length_squared() > 0:
                self.angulo = math.degrees(math.atan2(hacia.x, -hacia.y)) % 360.0
            self.tiempo_desde_ataque += dt
            if (hacia.length() <= self.RANGO_ATAQUE + jugador.radio
                    and self.tiempo_desde_ataque >= self.INTERVALO_ATAQUE):
                if self.herramienta.atacar(self):
                    self.tiempo_desde_ataque = 0.0
        self.herramienta.actualizar(dt, self)
        if self.desangrado is not None:
            self.desangrado.actualizar(dt, self)
            if not self.desangrado.activo:
                self.desangrado = None
            if self.vida <= 0:
                self.vivo = False
                self._t_respawn = self.RESPAWN
        if self.quemadura is not None:
            self.quemadura.actualizar(dt, self)
            if not self.quemadura.activo:
                self.quemadura = None
            if self.vida <= 0:
                self.vivo = False
                self._t_respawn = self.RESPAWN
        if self.veneno is not None:
            self.veneno.actualizar(dt, self)     # recibir_dano ya gestiona la muerte
            if not self.veneno.activo:
                self.veneno = None
        if self.corrosion is not None:
            self.corrosion.actualizar(dt, self)
            if not self.corrosion.activo:
                self.corrosion = None
        if self.huida is not None:
            self.huida.actualizar(dt, self, mover=False)
            if not self.huida.activo:
                self.huida = None
        if self.dormido is not None:
            self.dormido.actualizar(dt, self)
            if not self.dormido.activo:
                self.dormido = None
        if self.inmovilizado is not None:
            self.inmovilizado.actualizar(dt, self)
            if not self.inmovilizado.activo:
                self.inmovilizado = None
            if self.vida <= 0:
                self.vivo = False
                self._t_respawn = self.RESPAWN
        # Movimiento (retroceso + regreso a ancla): bloqueado mientras esta inmovilizado
        if self.inmovilizado is None:
            if self.empuje.length_squared() >= 0.25:
                paso = self.empuje * min(1.0, dt * 14.0)
                self.posicion += paso
                self.empuje -= paso
            hacia_ancla = self.ancla - self.posicion
            if hacia_ancla.length() > 0.5:
                self.posicion += hacia_ancla * min(1.0, dt * 3.0)

    def dibujar(self, pantalla, desplazamiento=(0, 0), fuente=None):
        if not self.vivo:
            return
        px = round(self.posicion.x - desplazamiento[0])
        py = round(self.posicion.y - desplazamiento[1])
        r = self.radio
        sangrando = self.desangrado is not None and self.desangrado.activo
        # Poste
        pygame.draw.line(pantalla, (90, 70, 50), (px, py + r), (px, py + r + 16), 4)
        # Cuerpo (saco de pruebas) y diana
        pygame.draw.circle(pantalla, (200, 180, 140), (px, py), r)
        pygame.draw.circle(pantalla, (120, 100, 70), (px, py), r, 2)
        pygame.draw.circle(pantalla, (200, 70, 60), (px, py), r // 2, 2)
        pygame.draw.circle(pantalla, (200, 70, 60), (px, py), 2)
        # Indicador de veneno (anillo verde)
        if self.veneno is not None and self.veneno.activo:
            pygame.draw.circle(pantalla, COLOR_VENENO, (px, py), r + 8, 2)
        # Indicador de quemadura (anillo naranja)
        if getattr(self, "quemadura", None) is not None and self.quemadura.activo:
            pygame.draw.circle(pantalla, (255, 140, 40), (px, py), r + 4, 2)
        if getattr(self, "inmovilizado", None) is not None and self.inmovilizado.activo:
            pygame.draw.circle(pantalla, (170, 185, 210), (px, py), r + 6, 1)
        # Espada del maniqui (coordenadas de mundo)
        if getattr(self, "herramienta", None):
            self.herramienta.dibujar(pantalla, self, desplazamiento)
        # Barra de vida
        bw = 46
        bx = px - bw // 2
        by = py - r - 12
        pygame.draw.rect(pantalla, (40, 40, 40), (bx, by, bw, 5), border_radius=2)
        prop = max(0.0, self.vida / self.vida_max)
        if prop > 0:
            col = (200, 90, 90) if sangrando else (90, 200, 110)
            pygame.draw.rect(pantalla, col, (bx, by, int(bw * prop), 5), border_radius=2)
        # Barras de escudo (fisico verde, magico azul) encima de la vida
        for i, (valor, maximo, color) in enumerate((
                (self.escudo, self.escudo_max, (120, 255, 150)),
                (self.escudo_magico, self.escudo_magico_max, (90, 200, 255)))):
            sy = by - 5 - i * 5
            pygame.draw.rect(pantalla, (40, 40, 40), (bx, sy, bw, 3))
            if maximo > 0 and valor > 0:
                pygame.draw.rect(pantalla, color, (bx, sy, int(bw * valor / maximo), 3))
        if self.anulacion_escudo_magico > 0:
            # Escudo magico anulado: barra tachada en rojo
            pygame.draw.rect(pantalla, (220, 30, 40), (bx - 1, by - 11, bw + 2, 5), 1)
        # Marca de desangrado: tres gotas rojas
        if sangrando:
            for i in range(3):
                pygame.draw.circle(pantalla, (210, 70, 70), (px - 8 + i * 8, by - 16), 2)
        # Indicador de ralentizacion (no se mueve, pero se ve el debuff recibido)
        if fuente is not None and self.tiempo_ralentizacion > 0:
            txt = fuente.render(f"Vel -{self.ralentizacion * 100:g}%", True, (235, 235, 255))
            pantalla.blit(txt, txt.get_rect(midleft=(bx + bw + 4, by - 3)))


def dibujar_pantalla_muerte(pantalla, area, fuentes):
    """Velo oscuro sobre el mundo con el aviso de muerte y dos botones.
    Devuelve {"reaparecer": Rect, "menu": Rect}."""
    velo = pygame.Surface(area.size, pygame.SRCALPHA)
    velo.fill((0, 0, 0, ALFA_PANTALLA_MUERTE))
    pantalla.blit(velo, area.topleft)
    caja = pygame.Rect(0, 0, 360, 190)
    caja.center = area.center
    pygame.draw.rect(pantalla, (26, 20, 24), caja, border_radius=10)
    pygame.draw.rect(pantalla, (200, 70, 70), caja, width=2, border_radius=10)
    titulo = fuentes["hab_contador"].render("HAS MUERTO", True, (235, 90, 90))
    pantalla.blit(titulo, titulo.get_rect(center=(caja.centerx, caja.y + 34)))
    aviso = fuentes["texto"].render("Reapareces en el centro desde el nivel 1.", True, (200, 200, 210))
    pantalla.blit(aviso, aviso.get_rect(center=(caja.centerx, caja.y + 66)))
    botones = {}
    for i, (clave, texto, borde) in enumerate((("reaparecer", "Reaparecer [R]", (100, 230, 130)),
                                               ("menu", "Volver al menú principal [M]", (120, 160, 220)))):
        r = pygame.Rect(caja.x + 30, caja.y + 92 + i * 42, caja.width - 60, 32)
        pygame.draw.rect(pantalla, (40, 46, 60), r, border_radius=6)
        pygame.draw.rect(pantalla, borde, r, width=1, border_radius=6)
        t = fuentes["sub"].render(texto, True, (230, 235, 245))
        pantalla.blit(t, t.get_rect(center=r.center))
        botones[clave] = r
    return botones


def iniciar_mundo(config):
    """
    Inicia y gestiona el bucle del mundo del juego en pantalla completa.
    Recibe un diccionario `config` con los datos del personaje y habilidades.
    """
    pygame.init()

    info_pantalla = pygame.display.Info()
    ancho_pantalla = info_pantalla.current_w
    alto_pantalla = info_pantalla.current_h

    pantalla = pygame.display.set_mode((ancho_pantalla, alto_pantalla), pygame.FULLSCREEN)
    pygame.display.set_caption("Level - Mundo (Pantalla Completa)")

    # Proporciones optimizadas: laterales compactos para maximizar el mundo central
    ancho_panel_izq = 230
    ancho_panel_der = 320

    mundo_x = ancho_panel_izq
    mundo_y = 0
    mundo_w = ancho_pantalla - ancho_panel_izq - ancho_panel_der
    mundo_h = alto_pantalla

    # Coordenadas del mundo: cuadrado que contiene el círculo de radio 3000.
    # La cámara dibuja solo la porción visible dentro del área central de la pantalla.
    limites_mundo = (0, 0, TAMANO_MUNDO, TAMANO_MUNDO)
    area_mundo_pantalla = pygame.Rect(mundo_x, mundo_y, mundo_w, mundo_h)

    # Mapa fijo guardado (mapas/<nombre>.json). Si falta o esta roto: aviso y generador con la
    # semilla fija, asi el juego nunca se queda sin mundo. config['mapa'] elige otro mapa.
    from juego.terreno import mapa as MAPA                    # aqui: mapa.py importa este modulo
    cargado, motivo = MAPA.cargar_terreno(config.get("mapa", MAPA_POR_DEFECTO))
    if cargado is not None:
        charcos, vegetacion, rocas, datos_mapa = cargado
    else:
        print("Aviso: no se pudo cargar el mapa (%s); se genera con la semilla fija." % motivo)
        charcos, vegetacion, rocas = generar_terreno()
        datos_mapa = {"zonas": [], "aparicion": {}}
    fauna = SistemaFauna(LIMITE, vegetacion, charcos, rocas, config.get("nivel_mundo", 1))

    # Casa del spawn: paredes solidas e indestructibles (van con las rocas, despues de la fauna
    # para que ningun oso las elija de cueva) y jardin sin fauna
    casa = Casa(CENTRO_MUNDO)
    rocas.extend(casa.paredes)
    FAUNA.ZONA_PROHIBIDA = (pygame.Vector2(CENTRO_MUNDO), casa.radio_jardin)

    # Maniqui de pruebas en el jardin, al sur de la puerta
    maniqui = Maniqui(casa.punto_maniqui)

    # Contexto compartido por los combatientes (Fase 1 del plan de NPC). 'combatientes' en la
    # configuracion: personajes extra que pelean en el mundo (por ahora solo en las pruebas).
    ctx = Contexto(rocas, vegetacion, charcos, fauna, limites_mundo)
    for otro in config.get("combatientes", ()):
        ctx.agregar_combatiente(otro)

    fondo = FondoPorTrozos(dibujo_del_fondo(casa, charcos, vegetacion, ctx.obstaculos))

    # NPC (Fases 4 y 6): una poblacion por raza, con la rejilla de paso y la cola de rutas comunes
    poblaciones = []
    if config.get("npc", NPC_ACTIVOS):
        ctx.rejilla_paso = cargar_rejilla_paso(config.get("mapa", MAPA_POR_DEFECTO), charcos, vegetacion, rocas)
        ctx.cola_rutas = ColaRutas(ctx.rejilla_paso)
        aparicion = datos_mapa.get("aparicion", {})
        semilla_npc = config.get("semilla_npc")
        razas = config.get("npc_razas")         # pruebas: solo estas razas (por defecto, todas)
        if razas is None or "Humanos" in razas:
            poblaciones.append(PoblacionHumanos(ctx, aparicion.get("Humanos", []), random.Random(semilla_npc)))
        if razas is None or "Semihumanos" in razas:
            poblaciones.append(PoblacionHumanos(
                ctx, aparicion.get("Semihumanos", []), random.Random(None if semilla_npc is None else semilla_npc + 1),
                cantidad=SH.SEMIHUMANOS_CANTIDAD, crear=SH.crear_por_indice, reaparicion=SH.REAPARICION))
        if razas is None or "Elfos" in razas:
            poblaciones.append(PoblacionHumanos(
                ctx, aparicion.get("Elfos", []), random.Random(None if semilla_npc is None else semilla_npc + 2),
                cantidad=EL.ELFOS_CANTIDAD, crear=EL.crear_elfo, reaparicion=EL.REAPARICION,
                clase_cerebro=EL.CerebroElfo, elegir_punto=EL.elegir_punto(vegetacion, aparicion.get("Elfos", []))))
        if razas is None or "Enanos" in razas:
            poblaciones.append(PoblacionHumanos(
                ctx, aparicion.get("Enanos", []), random.Random(None if semilla_npc is None else semilla_npc + 3),
                cantidad=EN.ENANOS_CANTIDAD, crear=EN.crear_enano, reaparicion=EN.REAPARICION,
                elegir_punto=EN.elegir_punto(fauna, ctx.rejilla_paso, aparicion.get("Enanos", []))))
        if razas is None or "Guardian" in razas:
            poblaciones.append(PoblacionHumanos(
                ctx, aparicion.get("Guardian", []), random.Random(None if semilla_npc is None else semilla_npc + 4),
                cantidad=GU.GUARDIAN_CANTIDAD, crear=GU.creador(aparicion.get("Guardian", [])), reaparicion=GU.REAPARICION,
                clase_cerebro=GU.CerebroGuardian, elegir_punto=GU.elegir_punto(aparicion.get("Guardian", []))))

    # Capa oscura de la noche y de estar oculto (arbusto, Paso 0, cueva), con sus luces
    capa_oscuridad = LUZ.CapaOscuridad((mundo_w, mundo_h))

    # Instanciar personaje en el centro del mapa (los mismos datos sirven para reaparecer)
    def datos_jugador(habilidades, herramienta):
        return dict(
            nombre=config.get("nombre", "Héroe"),
            x=CENTRO_MUNDO.x,
            y=CENTRO_MUNDO.y,
            tamano=config.get("tamano", 1),
            velocidad=config.get("velocidad", 3),
            vida=config.get("vida", 20),
            fuerza=config.get("fuerza", 3),
            energia=config.get("energia", 80),
            escudo=config.get("escudo", 0),
            escudo_magico=config.get("escudo_magico", 0),
            color=config.get("color", (0, 150, 255)),
            habilidades=habilidades,
            herramienta=herramienta
        )

    jugador = Personaje(
        nombre=config.get("nombre", "Héroe"),
        x=CENTRO_MUNDO.x,
        y=CENTRO_MUNDO.y,
        tamano=config.get("tamano", 1),
        velocidad=config.get("velocidad", 3),
        vida=config.get("vida", 20),
        fuerza=config.get("fuerza", 3),
        energia=config.get("energia", 80),
        escudo=config.get("escudo", 0),
        escudo_magico=config.get("escudo_magico", 0),
        color=config.get("color", (0, 150, 255)),
        habilidades=config.get("habilidades", []),
        herramienta=config.get("herramienta", EspadaLigera())
    )

    jugador.sprite = sprites.cargar_guerrero()     # se conserva al reaparecer

    def aplicar_extras_pruebas(j):
        """Opciones del personaje de pruebas (shadow498), elegidas en la creación:
        - 'puntos_extra': un gran lote de puntos de mejora para subir las stats a gusto con el
          panel existente (botones + o la tecla [L]).
        - 'dar_todo': todas las armas, todas las habilidades y todos los objetos (anillos al
          máximo + tótems) en el inventario."""
        j.inspector = bool(config.get("inspector"))     # ShadowGOD (ver Personaje.inspector)
        j.es_pruebas = bool(config.get("es_pruebas", False))   # shadow498: pestanas extra del inventario
        if config.get("puntos_extra"):
            j.puntos_mejora += PUNTOS_PRUEBA_SHADOW
        if config.get("dar_todo"):
            for n in j.herramientas_faltantes():
                arma = j.agregar_herramienta(n)
                while arma.rareza == TL.LEGENDARIO and arma.subir_nivel():      # no suben con puntos
                    pass
            for n in j.habilidades_faltantes():
                j.agregar_habilidad(n)
            for id_anillo, datos in TL.ANILLOS.items():
                for _ in range(datos["nivel_max"]):
                    j.talismanes.agregar_anillo(id_anillo)
            for _ in range(TL.TOTEM_MAX):
                j.talismanes.agregar_totem()
            j.recalcular_talismanes()

    aplicar_extras_pruebas(jugador)
    es_pruebas = config.get("es_pruebas", False)   # shadow498: el unico con las TECLAS_PRUEBA

    fuentes = {
        "titulo": pygame.font.SysFont("Segoe UI", 14, bold=True),
        "sub": pygame.font.SysFont("Segoe UI", 11, bold=True),
        "texto": pygame.font.SysFont("Segoe UI", 11),
        "mini": pygame.font.SysFont("Segoe UI", 10),
        "valor": pygame.font.SysFont("Segoe UI", 12, bold=True),
        "contador": pygame.font.SysFont("Segoe UI", 20, bold=True),
        "nombre": pygame.font.SysFont("Segoe UI", 11, bold=True),
        "hab_nom": pygame.font.SysFont("Segoe UI", 14, bold=True),
        "hab_sub": pygame.font.SysFont("Segoe UI", 12, bold=True),
        "hab_det": pygame.font.SysFont("Segoe UI", 12),
        "hab_mini": pygame.font.SysFont("Segoe UI", 11),
        "hab_contador": pygame.font.SysFont("Segoe UI", 22, bold=True)
    }

    reloj = pygame.time.Clock()
    ejecutando = True
    muerto = False            # Vida a 0: el mundo se congela y sale la pantalla de muerte
    tumba = None              # Tumba de la ultima muerte sin totem (guarda el progreso 10 min)
    crateres = []             # tumbas destruidas por el demonio corrupto
    cuervo = None             # Pluma de cuervo en vuelo (tumba.CuervoTumba)
    inventario_abierto = False  # [I]: inventario superpuesto (NO pausa el mundo)
    tienda_abierta = None       # [E] junto a un vendedor: su tienda (NO pausa el mundo)
    mensaje_tienda = None
    estado_inv = nuevo_estado_inventario()
    aviso_totem = None          # [texto, segundos transcurridos] tras salvarte un tótem
    cola_ruletas = []           # premios de orbes Gacha por mostrar
    ruleta_mundo = None         # ruleta de anillos que se está mostrando sobre el mundo
    botones_muerte = {}
    textos_flotantes = []     # [texto, color, posicion en el mundo, segundos transcurridos]
    motivo_salida = "salir"   # "salir" = cerrar juego; "menu" = volver a seleccion
    mostrar_hitboxes = False  # Alternable con la tecla [H]
    mostrar_brujula = False   # Alternable con la tecla [C]
    mostrar_rendimiento = False  # [P] (prueba): ms por fotograma
    tiempos_fotograma = deque(maxlen=60)    # ms de logica y dibujo de los ultimos fotogramas
    botones_stats = {}        # Botones del panel (clave -> Rect), se actualizan cada frame
    info_abierta = None       # Tooltip de ayuda abierto: None, "stats" o "hab"

    # Cámara: punto del mundo que queda en el centro del área visible
    camara = pygame.Vector2(jugador.posicion)

    def vista_camara():
        """Rectángulo (en coordenadas del mundo) que la cámara está mostrando con la vista normal.
        Es la que usa la logica (fauna, enemigos cercanos) aunque ShadowGOD aleje la vista."""
        return pygame.Rect(
            round(camara.x - mundo_w / 2),
            round(camara.y - mundo_h / 2),
            mundo_w,
            mundo_h
        )

    # ShadowGOD: nivel de zoom (indice en NIVELES_ZOOM), capas y la imagen del mapa entero
    zoom_inspector = [0]
    mostrar_capas = False
    imagen_lejana = [None]
    imagen_minimapa = [None]   # terreno del anillo de mapa (se crea la primera vez que se necesita)

    def zoom_actual():
        return NIVELES_ZOOM[zoom_inspector[0]] if (jugador.inspector or jugador.es_pruebas) else 1.0

    def vista_dibujo():
        """Rectángulo del mundo que se dibuja (más grande con la vista alejada de ShadowGOD)."""
        z = zoom_actual()
        ancho, alto = round(mundo_w / z), round(mundo_h / z)
        return pygame.Rect(round(camara.x - ancho / 2), round(camara.y - alto / 2), ancho, alto)

    def raton_a_mundo(mx, my):
        """Punto del mundo bajo el ratón (tiene en cuenta el zoom de ShadowGOD)."""
        v, z = vista_dibujo(), zoom_actual()
        return pygame.Vector2(v.x + (mx - mundo_x) / z, v.y + (my - mundo_y) / z)

    def cambiar_zoom(paso):
        zoom_inspector[0] = max(0, min(len(NIVELES_ZOOM) - 1, zoom_inspector[0] + paso))

    def salvar_con_totem():
        """Un Tótem de vida equipado evita la muerte: vuelves al centro con la vida, la energía
        y los escudos llenos y sin efectos; conservas nivel, XP, monedas y objetos. Tus sombras
        desaparecen, como en una muerte normal."""
        objetivos_viejos = [jugador]
        for hab in jugador.fuentes_criaturas():
            for cr in getattr(hab, "criaturas", ()):
                cr.vivo = False
                objetivos_viejos.append(cr)
        jugador.sombras_anillo.matar_todas()      # vuelven tras su tiempo de reaparición
        if jugador.dominio is not None:
            jugador.dominio.interrumpir(jugador)
        fauna.olvidar_objetivos(objetivos_viejos)
        cambiar_mapa(MAPA_PRINCIPAL)                  # siempre vuelves a la casa del mapa principal
        jugador.posicion = pygame.Vector2(CENTRO_MUNDO)
        jugador.destino = pygame.Vector2(CENTRO_MUNDO)
        jugador.empuje.update(0, 0)
        jugador.vida = jugador.vida_max
        jugador.energia = jugador.energia_max
        jugador.escudo = jugador.escudo_max
        jugador.escudo_magico = jugador.escudo_magico_max
        jugador.desangrado = None
        jugador.veneno = None
        jugador.ralentizacion = 0.0
        jugador.tiempo_ralentizacion = 0.0
        jugador.tiempo_dano_lago = 0.0
        jugador.objetivo_apuntado = None
        camara.update(jugador.posicion)

    def cambiar_hora():
        """[B] o su boton: el Anillo Sol y Luna cambia el dia por la noche un rato."""
        if not (jugador.con_sol or jugador.con_luna) or jugador.recarga_sol_luna > 0:
            return
        duracion, jugador.recarga_sol_luna = TL.SOL_LUNA_CAMBIO
        ciclo.prestar(duracion)

    def explotar_luna():
        """Morir de noche con el Anillo Sol y Luna: se rompe, arrasa todo alrededor y te salva."""
        radio, dano = TL.LUNA_EXPLOSION
        centro = pygame.Vector2(jugador.posicion)
        crateres.append(CraterLunar(centro))
        crateres[-1].mapa = mapa_actual
        DO.destruir(ctx, centro, radio, todo=True)
        zona = pygame.Rect(0, 0, radio * 2, radio * 2)
        zona.center = (round(centro.x), round(centro.y))
        for e in (fauna.animales_con_vida(zona) + ctx.combatientes + vendedores.objetivos() + ([maniqui] if maniqui.vivo else [])):
            if (e.posicion - centro).length() <= radio + e.radio:
                e.recibir_dano(dano, "magico", e.posicion - centro)
        jugador.talismanes.romper_anillo(TL.SOL_LUNA)
        jugador.recalcular_talismanes()
        salvar_con_totem()

    def dar_talisman_prueba():
        """[T] (prueba): un anillo al azar con las probabilidades de rareza del Gacha, o un tótem."""
        col = jugador.talismanes
        if random.random() < PROB_DEBUG_TOTEM:
            res, id_obj = col.agregar_totem(), TL.TOTEM
        else:
            r, acum, rareza = random.random(), 0.0, TL.COMUN
            for rz, prob in TL.PROB_RAREZA.items():
                acum += prob
                if r < acum:
                    rareza = rz
                    break
            id_obj = random.choice(TL.anillos_de_rareza(rareza))
            roto = col.esta_roto(id_obj)
            res = col.agregar_anillo(id_obj)
        if res == "maximo":
            col.agregar_roto()
            texto = f"{TL.nombre_objeto(id_obj)} al máximo: anillo roto (x{col.anillos_rotos})"
        elif id_obj == TL.TOTEM:
            texto = f"+1 Tótem de vida (x{col.totems})"
        else:
            texto = f"{TL.nombre_objeto(id_obj)} Nv {col.anillos[id_obj]} ({TL.texto_resultado(res, roto)})"
        jugador.recalcular_talismanes()
        textos_flotantes.append([texto, TL.color_objeto(id_obj), jugador.posicion - pygame.Vector2(0, 48), 0.0])

    # Equipo de la creación: al morir sin tótem se vuelve a él (se pierde lo del Gacha)
    equipo_inicial = ([(type(h), h.tecla, h.tecla_str) for h in jugador.habilidades],
                      type(jugador.herramienta) if jugador.herramienta else None)

    def dar_objeto_prueba():
        """[Y] (prueba): una herramienta o habilidad que no tengas, a nivel 1."""
        opciones = ([("herr", n) for n in jugador.herramientas_faltantes()]
                    + [("hab", n) for n in jugador.habilidades_faltantes()])
        if not opciones:
            texto, color = "Ya lo tienes todo", (200, 200, 210)
        else:
            tipo, nombre = random.choice(opciones)
            if tipo == "herr":
                jugador.agregar_herramienta(nombre)
                texto, color = f"Herramienta nueva: {nombre}", (255, 200, 120)
            else:
                jugador.agregar_habilidad(nombre)
                texto, color = f"Habilidad nueva: {nombre}", (170, 205, 255)
        textos_flotantes.append([texto, color, jugador.posicion - pygame.Vector2(0, 48), 0.0])

    def cambiar_modo_arma():
        """[Q] o el boton "Modo": siguiente modo desbloqueado del arma (Darkness)."""
        arma = jugador.herramienta
        if arma is None or len(arma.MODOS) < 2:
            return
        texto = arma.MODOS[arma.modo]["nombre"] if arma.cambiar_modo() else "Sus otros modos se desbloquean con su nivel"
        textos_flotantes.append([texto, COLOR_CORRUPCION, jugador.posicion - pygame.Vector2(0, 48), 0.0])

    def limpiar_cooldowns():
        """[0] (shadow498): pone a 0 el cooldown de todas las habilidades que esten en recarga,
        dejandolas listas al instante. Es de un solo uso por pulsacion: al reutilizar la
        habilidad vuelve su cooldown normal. Tambien quita los bloqueos (castigo del dominio)."""
        n = len(jugador.bloqueos)
        jugador.bloqueos = {}
        jugador.recarga_sol_luna = 0.0
        for hab in jugador.coleccion_habilidades:
            if getattr(hab, "estado", None) == "COOLDOWN":
                hab.tiempo_restante_cooldown = 0.0
                hab.estado = "LISTA"
                n += 1
        if n:
            texto, color = f"Cooldown eliminado ({n})", (120, 230, 255)
        else:
            texto, color = "Ninguna habilidad en recarga", (200, 200, 210)
        textos_flotantes.append([texto, color, jugador.posicion - pygame.Vector2(0, 48), 0.0])

    def dominio_prueba():
        """[O] (prueba): el siguiente dominio, al nivel maximo."""
        nombres = list(DO.DOMINIOS)
        actual = jugador.dominio.nombre if jugador.dominio is not None else nombres[-1]
        dominio = DO.DOMINIOS[nombres[(nombres.index(actual) + 1) % len(nombres)]]()
        for hab in [dominio] + dominio.habilidades_propias:
            while hab.subir_nivel():
                pass
        jugador.recibir_dominio(dominio)
        textos_flotantes.append([f"Dominio: {dominio.nombre}", GACHA.COLOR_DOMINIO, jugador.posicion - pygame.Vector2(0, 48), 0.0])

    def regenerar_stats():
        """[F] (shadow498): rellena vida, energia, escudo y escudo magico a su maximo
        (incluye los bonos de talisman). Si hay una anulacion de escudo magico activa, el
        relleno se aplica al valor que recupera al terminar."""
        jugador.vida = jugador.vida_max
        jugador.energia = jugador.energia_max
        jugador.escudo = jugador.escudo_max
        if getattr(jugador, "anulacion_escudo_magico", 0.0) > 0:
            jugador.escudo_magico_guardado = jugador.escudo_magico_max
        else:
            jugador.escudo_magico = jugador.escudo_magico_max
        textos_flotantes.append(["Estadisticas al 100%", (150, 255, 180),
                                 jugador.posicion - pygame.Vector2(0, 48), 0.0])

    def reaparecer():
        """El jugador vuelve al centro desde cero (nivel 1, XP 0, la herramienta y las
        habilidades de la creación a nivel 1, vida y energía llenas). Pierde todo lo conseguido
        (talismanes, herramientas y habilidades extra). Sus sombras desaparecen; el mundo sigue igual."""
        objetivos_viejos = [jugador]
        for hab in jugador.coleccion_habilidades + [jugador.sombras_anillo]:
            for cr in getattr(hab, "criaturas", ()):
                cr.vivo = False
                objetivos_viejos.append(cr)
        fauna.olvidar_objetivos(objetivos_viejos)
        cambiar_mapa(MAPA_PRINCIPAL)                  # reapareces en el mapa principal
        nuevas = []
        for cls, tecla, tecla_str in equipo_inicial[0]:
            nueva = cls()
            nueva.asignar_tecla(tecla, tecla_str)
            nuevas.append(nueva)
        herramienta = equipo_inicial[1]() if equipo_inicial[1] else None
        # Se reinicia el mismo objeto: quien lo referencia (maniqui, fauna) sigue valiendo
        asesino = jugador.asesino               # estadistica oculta: se conserva al morir
        hereje = jugador.hereje                 # titulo: se conserva al morir (lo quita perder la tumba)
        permanentes = jugador.talismanes.permanentes()   # anillo de brujula: no se pierde al morir
        plumas = jugador.talismanes.plumas               # plumas de cuervo: tampoco
        jugador.__init__(**datos_jugador(nuevas, herramienta))
        jugador.asesino = asesino
        jugador.hereje = hereje
        jugador.talismanes.conservar(permanentes)
        jugador.talismanes.plumas = plumas
        jugador.recalcular_talismanes()
        aplicar_extras_pruebas(jugador)
        camara.update(jugador.posicion)
        textos_flotantes.clear()

    vendedores = SistemaVendedores(LIMITE, casa, charcos, jugador)
    ciclo = CD.CicloDiaNoche()          # dia y noche de 10 min cada uno (empieza de dia)
    campamento = None                   # Campamento rapido montado (uno a la vez)

    def usar_campamento():
        """[G]: junto al campamento de noche, dormir hasta el amanecer (se gasta); si no hay ninguno
        montado, montar uno de los que tienes donde estas."""
        nonlocal campamento
        if campamento is not None and getattr(campamento, "mapa", MAPA_PRINCIPAL) != mapa_actual:
            return "Tu campamento está en el otro mapa", (200, 200, 210)
        if campamento is not None and campamento.cerca(jugador):
            if not ciclo.es_noche:
                return "Solo se puede dormir de noche", (200, 200, 210)
            CD.dormir(jugador, ciclo)
            campamento = None
            return "Dormiste hasta el amanecer", (255, 220, 140)
        if campamento is not None:
            return "Ya tienes un campamento montado", (200, 200, 210)
        if not jugador.talismanes.usar_campamento():
            return "No tienes campamentos rápidos", (200, 200, 210)
        campamento = CD.Campamento(jugador.posicion)
        campamento.mapa = mapa_actual
        return f"Campamento montado (te quedan {jugador.talismanes.campamentos})", TL.COLOR_CAMPAMENTO

    def usar_pluma():
        """[X]: con la energia llena, gasta una pluma de cuervo y toda la energia; un cuervo trae la
        tumba hasta aqui."""
        nonlocal cuervo
        if jugador.talismanes.plumas <= 0:
            return "No tienes plumas de cuervo", (200, 200, 210)
        if tumba is None or not tumba.vivo:
            return "No tienes ninguna tumba", (200, 200, 210)
        if cuervo is not None:
            return "El cuervo ya está volando", (200, 200, 210)
        if not tumba_aqui():
            return "El cuervo no cruza a otro mapa: tu tumba está en el otro", (200, 200, 210)
        if geo_mapa is not None and geo_mapa.zona_de(tumba.posicion) == "oeste":
            return "El cuervo no entra en el Bosque Oscuro", (200, 200, 210)
        if jugador.energia < jugador.energia_max:
            return "La pluma necesita toda tu energía", (200, 200, 210)
        jugador.talismanes.usar_pluma()
        jugador.energia = 0.0
        cuervo = CuervoTumba(jugador.posicion, tumba)
        return f"Un cuervo va por tu tumba (te quedan {jugador.talismanes.plumas})", TL.COLOR_PLUMA

    npc_cerca = []                  # NPC con simulacion completa o intermedia (se rehace cada fotograma)

    # -----------------------------
    # MAPAS (Mapa Elfico, 09/12/2026): cada mapa guarda su mundo; el que no se ve queda en pausa
    # -----------------------------
    class EstadoMapa:
        def __init__(self, **datos):
            self.__dict__.update(datos)

    estados = {MAPA_PRINCIPAL: EstadoMapa(
        forma=LIMITE.forma(), charcos=charcos, vegetacion=vegetacion, rocas=rocas, datos_mapa=datos_mapa, fauna=fauna,
        casa=casa, maniqui=maniqui, ctx=ctx, fondo=fondo, poblaciones=poblaciones, vendedores=vendedores,
        imagen_lejana=imagen_lejana, imagen_minimapa=imagen_minimapa, zona_prohibida=FAUNA.ZONA_PROHIBIDA,
        geo=None, fondo_previa=None, nombre="Mapa principal")}
    mapa_actual = MAPA_PRINCIPAL
    geo_mapa = None                 # zonas del Mapa Elfico (None en el principal)
    fondo_previa = None             # suelo propio para la vista lejana y el minimapa

    def crear_mapa_elfico():
        """Genera el Mapa Elfico (la primera vez que se entra; luego se queda en memoria)."""
        from juego.terreno import mapa_elfico as ME
        from juego.criaturas.fauna_elfica import SistemaFaunaElfica
        LIMITE.configurar(ME.ANCHO_ELFICO, ME.ALTO_ELFICO)
        m = ME.generar()
        rocas_e = m.rocas + m.estructuras
        fauna_e = SistemaFaunaElfica(LIMITE, m)
        ctx_e = Contexto(rocas_e, m.vegetacion, m.charcos, fauna_e, (0, 0, LIMITE.tamano_x, LIMITE.tamano_y))
        poblaciones_e = []
        if config.get("npc", NPC_ACTIVOS):
            r = MAPA.Rejilla(m.charcos, m.vegetacion, rocas_e, MAPA.RADIO_PERSONAJE, casa=False)
            ctx_e.rejilla_paso = RejillaPaso.desde_rutas(LIMITE.rect.topleft, r.celda, r.ancho, r.alto, r.bloqueo, m.charcos)
            ctx_e.cola_rutas = ColaRutas(ctx_e.rejilla_paso)
            semilla = config.get("semilla_npc")
            poblaciones_e = EL.poblaciones_elficas(ctx_e, m, semilla)
        return EstadoMapa(
            forma=LIMITE.forma(), charcos=m.charcos, vegetacion=m.vegetacion, rocas=rocas_e, datos_mapa=m.datos(),
            fauna=fauna_e, casa=SinCasa(), maniqui=SinManiqui(), ctx=ctx_e,
            fondo=FondoPorTrozos(dibujo_del_fondo_elfico(m, m.charcos, m.vegetacion, ctx_e.obstaculos)),
            poblaciones=poblaciones_e, vendedores=SinVendedores(), imagen_lejana=[None], imagen_minimapa=[None],
            zona_prohibida=None, geo=m.geo, fondo_previa=m.geo.pintar_previa(m), nombre="Aldea Élfica", mapa=m)

    def llegada_a(destino, origen):
        """Donde apareces al cruzar al mapa 'destino' desde 'origen'."""
        if destino == MAPA_ELFICO:
            return pygame.Vector2(estados[MAPA_ELFICO].mapa.llegada)
        puerta = next((p for p in estados[MAPA_PRINCIPAL].datos_mapa.get("puertas", []) if p["destino"] == origen), None)
        if puerta is None:
            return pygame.Vector2(CENTRO_MUNDO)
        r = rect_puerta(puerta)
        return pygame.Vector2(r.centerx, r.top - LLEGADA_PUERTA)

    def cambiar_mapa(destino, llegada=None):
        """Pasa al mapa 'destino' (lo genera la primera vez). El otro mapa se queda en pausa; el
        dia y la noche y la tumba siguen. Tus sombras te acompañan."""
        nonlocal charcos, vegetacion, rocas, datos_mapa, fauna, casa, maniqui, ctx, fondo, poblaciones, vendedores
        nonlocal imagen_lejana, imagen_minimapa, mapa_actual, geo_mapa, fondo_previa, npc_cerca, tienda_abierta, cuervo
        if destino == mapa_actual:
            return False
        origen = mapa_actual
        if destino not in estados:
            estados[destino] = crear_mapa_elfico()
        est = estados[destino]
        LIMITE.configurar(*est.forma)
        charcos, vegetacion, rocas, datos_mapa = est.charcos, est.vegetacion, est.rocas, est.datos_mapa
        fauna, casa, maniqui, ctx, fondo = est.fauna, est.casa, est.maniqui, est.ctx, est.fondo
        poblaciones, vendedores = est.poblaciones, est.vendedores
        imagen_lejana, imagen_minimapa = est.imagen_lejana, est.imagen_minimapa
        geo_mapa, fondo_previa = est.geo, est.fondo_previa
        FAUNA.ZONA_PROHIBIDA = est.zona_prohibida
        mapa_actual = destino
        punto = pygame.Vector2(llegada) if llegada is not None else llegada_a(destino, origen)
        if jugador.dominio is not None:
            jugador.dominio.interrumpir(jugador)
        jugador.objetivo_apuntado = None
        jugador.proyectiles.clear()
        for hab in jugador.fuentes_criaturas():         # tus sombras cruzan contigo
            for i, cr in enumerate(getattr(hab, "criaturas", ())):
                cr.posicion = punto + pygame.Vector2(60, 0).rotate(i * 47)
        jugador.posicion = pygame.Vector2(punto)
        jugador.destino = pygame.Vector2(punto)
        jugador.empuje.update(0, 0)
        jugador.hitbox.center = (round(punto.x), round(punto.y))
        camara.update(punto)
        tienda_abierta = None
        cuervo = None
        npc_cerca = []
        textos_flotantes.clear()
        textos_flotantes.append([est.nombre, COLOR_PUERTA_TEXTO, jugador.posicion - pygame.Vector2(0, 60), 0.0])
        return True

    def tumba_aqui():
        """Hay tumba y esta en el mapa en el que estas."""
        return tumba is not None and getattr(tumba, "mapa", MAPA_PRINCIPAL) == mapa_actual

    def cruzar_puertas():
        """Tocar una puerta que ya lleva a algun sitio te pasa a su mapa."""
        for p in datos_mapa.get("puertas", []):
            if p["destino"] in DESTINOS_MAPA and rect_puerta(p).inflate(jugador.radio * 2, jugador.radio * 2).collidepoint(jugador.posicion):
                return cambiar_mapa(p["destino"])
        return False

    while ejecutando:
        dt = reloj.tick(60) / 1000.0  # Delta time en segundos
        t_inicio_fotograma = time.perf_counter()

        # Tumba: su tiempo corre siempre (tambien con la pantalla de muerte o el inventario)
        if tumba is not None:
            tumba.actualizar(dt)
            if tumba.caducada:
                if getattr(tumba, "hereje", False) and TI.es_hereje(jugador):
                    TI.quitar_hereje(jugador)       # moriste siendo Hereje y perdiste la tumba
                    textos_flotantes.append(["Ya no eres Hereje", COLOR_HEREJE,
                                             jugador.posicion - pygame.Vector2(0, 70), 0.0])
                tumba = None
                if not muerto:
                    textos_flotantes.append(["La tumba desapareció", (200, 200, 210),
                                             jugador.posicion - pygame.Vector2(0, 48), 0.0])
        for crater in crateres:
            crater.actualizar(dt)
        if cuervo is not None:
            cuervo.actualizar(dt, vista_camara())
            if cuervo.terminado:
                cuervo = None
                if tumba is not None and tumba.vivo:
                    textos_flotantes.append(["El cuervo trajo tu tumba", TL.COLOR_PLUMA,
                                             jugador.posicion - pygame.Vector2(0, 48), 0.0])
        # Titulo Hereje: se quita pasada 1 hora de juego
        if TI.actualizar_hereje(jugador, dt):
            textos_flotantes.append(["Ya no eres Hereje", COLOR_HEREJE, jugador.posicion - pygame.Vector2(0, 70), 0.0])
        # Dia y noche: se para con la pantalla de muerte, como el resto del mundo
        if not muerto:
            ciclo.actualizar(dt)
        fauna.noche = ciclo.es_noche
        # En el Bosque Oscuro del Mapa Elfico siempre es de noche
        jugador.es_noche = ciclo.es_noche or (geo_mapa is not None and geo_mapa.zona_de(jugador.posicion) == "oeste")
        jugador.hora_dia = ciclo.tiempo
        # Bosque (anillo Pacto Botanico: sus bonos y el color del anillo)
        jugador.en_bosque = TL.PACTO_ENCENDIDO = vegetacion.en_bosque(jugador.posicion)
        # Anillo de brujula: el jugador sabe donde esta su tumba (None si no hay)
        jugador.posicion_tumba = pygame.Vector2(tumba.posicion) if tumba_aqui() and tumba.vivo else None

        # Modo combate de las sombras: mantener la tecla de una invocacion activa pone a
        # sus criaturas en guardia (se dirigen con el clic derecho).
        teclas_estado = pygame.key.get_pressed()
        for hab in jugador.habilidades:
            if hasattr(hab, "ordenar"):
                hab.modo_combate = (hab.estado == "INVOCADO" and teclas_estado[hab.tecla])

        # Enemigos actuales (por ahora solo el maniqui de pruebas)
        enemigos_sin_tumba = (([maniqui] if maniqui.vivo else []) + fauna.animales_con_vida(vista_camara())
                              + vendedores.objetivos() + [c for c in ctx.combatientes if c.vida > 0 and c.modo != "resumido"])
        # La tumba y las cabañas goblin reciben solo los golpes directos (arma, proyectiles, cuchillas...)
        enemigos = (enemigos_sin_tumba + ([tumba] if tumba_aqui() and tumba.vivo else [])
                    + fauna.monstruos.cabanas_cerca(vista_camara()))

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                ejecutando = False

            # Muerto: solo valen reaparecer y volver al menú (teclas o botones)
            elif muerto:
                accion = None
                if evento.type == pygame.KEYDOWN:
                    if evento.key in (pygame.K_r, pygame.K_RETURN):
                        accion = "reaparecer"
                    elif evento.key == pygame.K_m:
                        accion = "menu"
                    elif evento.key == pygame.K_ESCAPE:
                        ejecutando = False
                elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                    for clave, rect in botones_muerte.items():
                        if rect.collidepoint(evento.pos):
                            accion = clave
                if accion == "reaparecer":
                    reaparecer()
                    muerto = False
                elif accion == "menu":
                    motivo_salida = "menu"
                    ejecutando = False

            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    ejecutando = False

                elif evento.key in TECLAS_PRUEBA and not es_pruebas:
                    pass

                # [M] Volver a la pantalla de seleccion/creacion (sin cerrar el juego)
                elif evento.key == pygame.K_m:
                    motivo_salida = "menu"
                    ejecutando = False

                # [I] Abrir / cerrar el inventario (el mundo sigue en marcha)
                elif evento.key == pygame.K_i:
                    inventario_abierto = not inventario_abierto

                # [H] Alternar visualización de hitboxes para depuración
                elif evento.key == pygame.K_h:
                    mostrar_hitboxes = not mostrar_hitboxes
                elif evento.key == pygame.K_c:
                    mostrar_brujula = not mostrar_brujula
                elif evento.key == pygame.K_p:
                    mostrar_rendimiento = not mostrar_rendimiento

                # [E] Comerciar con el vendedor cercano (o cerrar su tienda)
                elif evento.key == pygame.K_e and not muerto:
                    if tienda_abierta is not None:
                        tienda_abierta = None
                    else:
                        cercano = vendedores.cercano(jugador)
                        if cercano is not None:
                            tienda_abierta, mensaje_tienda = cercano, None
                            inventario_abierto = False
                        elif todos_al_maximo(jugador) and vendedores.alguno_cerca(jugador):
                            textos_flotantes.append(["Ya tienes todos los anillos al máximo", COLOR_XP_MAX,
                                                     jugador.posicion - pygame.Vector2(0, 48), 0.0])

                # [1] Exclusivo para Herramientas (Espada Ligera sacar/guardar)
                elif evento.key == pygame.K_1:
                    jugador.alternar_arma()

                # [K] (prueba) +100 monedas para probar el Gacha
                elif evento.key == pygame.K_k:
                    jugador.monedas += MONEDAS_PRUEBA
                    textos_flotantes.append([f"+{MONEDAS_PRUEBA} monedas (prueba)", COLOR_MONEDAS,
                                             jugador.posicion - pygame.Vector2(0, 48), 0.0])

                # [Y] (prueba) Conseguir una herramienta o habilidad nueva al azar
                elif evento.key == pygame.K_y:
                    dar_objeto_prueba()

                # [T] (prueba) Conseguir un talismán al azar (hasta que exista el Gacha)
                elif evento.key == pygame.K_t:
                    dar_talisman_prueba()

                # [G] Campamento rápido: montarlo o dormir en él (de noche)
                elif evento.key == pygame.K_g:
                    texto_g, color_g = usar_campamento()
                    textos_flotantes.append([texto_g, color_g, jugador.posicion - pygame.Vector2(0, 48), 0.0])

                # [X] Pluma de cuervo: el cuervo trae la tumba
                elif evento.key == pygame.K_x:
                    texto_x, color_x = usar_pluma()
                    textos_flotantes.append([texto_x, color_x, jugador.posicion - pygame.Vector2(0, 48), 0.0])

                elif evento.key == pygame.K_b:
                    cambiar_hora()

                # [N] (prueba) Pasar al principio del día o de la noche (con El Único, antes al mediodía)
                elif evento.key == pygame.K_n:
                    if isinstance(jugador.dominio, DO.ElUnico) and ciclo.tiempo < DO.ElUnico.INICIO_MEDIODIA:
                        ciclo.tiempo = DO.ElUnico.INICIO_MEDIODIA
                    else:
                        ciclo.saltar_fase()

                # [O] (prueba) Siguiente expansión de dominio
                elif evento.key == pygame.K_o:
                    dominio_prueba()

                # [Z] (shadow498) Saltar al otro mapa (principal <-> Mapa Elfico)
                elif evento.key == TECLA_CAMBIAR_MAPA:
                    cambiar_mapa(MAPA_ELFICO if mapa_actual == MAPA_PRINCIPAL else MAPA_PRINCIPAL)

                # [L] (debug) Subir de nivel: otorga PUNTOS_MEJORA_POR_NIVEL puntos de mejora
                elif evento.key == pygame.K_l:
                    jugador.subir_nivel()

                # [0] (shadow498) Eliminar el cooldown actual de todas las habilidades (un solo uso)
                elif evento.key == pygame.K_0:
                    limpiar_cooldowns()

                # [F] (shadow498) Rellenar todas las estadisticas al 100%
                elif evento.key == pygame.K_f:
                    regenerar_stats()

                # [U] (prueba) Corromper el arma
                elif evento.key == pygame.K_u:
                    arma = jugador.herramienta
                    if getattr(arma, "CORRUPCION_POR_SEGUNDO", 0) > 0:
                        arma.corrupcion = min(arma.CORRUPCION_MAX, arma.corrupcion + CORRUPCION_PRUEBA)

                # [Q] Cambiar el modo del arma
                elif evento.key == pygame.K_q:
                    cambiar_modo_arma()

                # ShadowGOD: [+] / [-] acercan y alejan la vista, [V] muestra las capas del mapa
                elif (jugador.inspector or jugador.es_pruebas) and evento.key in TECLAS_ACERCAR:
                    cambiar_zoom(-1)
                elif (jugador.inspector or jugador.es_pruebas) and evento.key in TECLAS_ALEJAR:
                    cambiar_zoom(1)
                elif (jugador.inspector or jugador.es_pruebas) and evento.key == pygame.K_v:
                    mostrar_capas = not mostrar_capas

                # [Espacio] Golpe cuerpo a cuerpo con el arma (manual); con el Arco empieza a cargar
                elif evento.key == pygame.K_SPACE:
                    jugador.pulsar_ataque()
                # [R] Arco: comprar un lote de 10 flechas con energia
                elif evento.key == pygame.K_r:
                    if jugador.herramienta and hasattr(jugador.herramienta, "comprar_flechas"):
                        jugador.herramienta.comprar_flechas(jugador)
                # [J] (debug) Simular un golpe del arma (desgasta 1) para probar la rotura
                elif evento.key == pygame.K_j:
                    if jugador.herramienta:
                        jugador.herramienta.desgastar()

                # Teclas dinámicas [2], [3] y [4] para Habilidades y [5] para el dominio
                else:
                    # Cargables: empiezan a cargar; invocacion activa: modo combate; si no, se activa
                    for hab in jugador.habilidades:
                        if evento.key == hab.tecla:
                            jugador.pulsar_habilidad(hab)

            # Soltar la tecla de una habilidad cargable: dispara la carga acumulada.
            # Soltar la de una invocacion: si no se dio otra orden, vuelve al estado pasivo.
            elif evento.type == pygame.KEYUP:
                # Soltar [Espacio] con el Arco: dispara la flecha si la carga llego a 1 s
                if evento.key == pygame.K_SPACE:
                    jugador.soltar_ataque()
                for hab in jugador.habilidades:
                    if evento.key == hab.tecla:
                        jugador.soltar_habilidad(hab)

            elif evento.type == pygame.MOUSEWHEEL:
                if inventario_abierto and not muerto:   # rueda = desplazar la coleccion del inventario
                    estado_inv["scroll"] = max(0, estado_inv.get("scroll", 0) - evento.y * 40)
                elif (jugador.inspector or jugador.es_pruebas):                 # rueda arriba = acercar, abajo = alejar
                    cambiar_zoom(-1 if evento.y > 0 else 1)

            elif evento.type == pygame.MOUSEBUTTONDOWN:
                if evento.button == 1:
                    mouse_x, mouse_y = evento.pos

                    # ¿Clic en un botón [+] (stats, arma o habilidad)? Todos gastan puntos de mejora.
                    click_btn = None
                    for nombre_btn, rect_btn in botones_stats.items():
                        if rect_btn.collidepoint(mouse_x, mouse_y):
                            click_btn = nombre_btn
                            break

                    if click_btn == "__info_stats__":
                        info_abierta = None if info_abierta == "stats" else "stats"
                    elif click_btn == "__info_hab__":
                        info_abierta = None if info_abierta == "hab" else "hab"
                    elif click_btn == "__arma__":
                        info_abierta = None
                        jugador.mejorar_herramienta()
                    elif click_btn and click_btn.startswith("__hab__"):
                        info_abierta = None
                        indice = int(click_btn.split("_")[-1])
                        if 0 <= indice < len(jugador.habilidades):
                            hab_mejora = jugador.habilidades[indice]
                            # Cada habilidad define cuántos puntos cuesta su mejora (1 por defecto)
                            costo = hab_mejora.costo_mejora     # coste del siguiente nivel (leer antes de subir)
                            if jugador.puntos_mejora >= costo and hab_mejora.subir_nivel():
                                jugador.puntos_mejora -= costo
                    elif click_btn and click_btn.startswith("__modo__"):
                        info_abierta = None
                        indice = int(click_btn.split("_")[-1])
                        if 0 <= indice < len(jugador.habilidades):
                            jugador.habilidades[indice].cambiar_modo(jugador)
                    elif click_btn == "__hora__":
                        cambiar_hora()
                    elif click_btn == "__modo_arma__":
                        info_abierta = None
                        cambiar_modo_arma()
                    elif click_btn == "__zoom_mas__":
                        cambiar_zoom(-1)
                    elif click_btn == "__zoom_menos__":
                        cambiar_zoom(1)
                    elif click_btn == "__capas__":
                        mostrar_capas = not mostrar_capas
                    elif click_btn == "__dia_noche__":
                        if isinstance(jugador.dominio, DO.ElUnico) and ciclo.tiempo < DO.ElUnico.INICIO_MEDIODIA:
                            ciclo.tiempo = DO.ElUnico.INICIO_MEDIODIA
                        else:
                            ciclo.saltar_fase()
                    elif click_btn == "__toggle_anim__":
                        info_abierta = None
                        set_animaciones_activas(not animaciones_activas())
                    elif click_btn == "__flechas__":
                        info_abierta = None
                        jugador.herramienta.comprar_flechas(jugador)
                    elif click_btn == "__menu__":
                        info_abierta = None
                        motivo_salida = "menu"
                        ejecutando = False
                    elif click_btn == "__cerrar_inv__":
                        inventario_abierto = False
                    elif click_btn == "__cerrar_tienda__":
                        tienda_abierta = None
                    elif click_btn == "__tienda_fondo__":
                        pass                      # clic dentro de la tienda: no mueve al personaje
                    elif click_btn == "__comprar_pluma__":
                        if tienda_abierta is not None:
                            mensaje_tienda = tienda_abierta.comprar_pluma(jugador)
                    elif click_btn in ("__vender_roto__", "__vender_rotos__"):
                        if tienda_abierta is not None:
                            mensaje_tienda = tienda_abierta.comprar_rotos(jugador, click_btn == "__vender_rotos__")
                    elif click_btn and click_btn.startswith("__tienda__"):
                        if tienda_abierta is not None:
                            mensaje_tienda = tienda_abierta.comprar(int(click_btn.split("_")[-1]), jugador)
                    elif click_btn == "__inv_fondo__":
                        pass                      # clic dentro del inventario: no mueve al personaje
                    elif click_btn and click_btn.startswith("__inv__"):
                        manejar_clic_inventario(click_btn, jugador, estado_inv, pygame.time.get_ticks() / 1000.0)
                        clave_inv = estado_inv.pop("invocar", None)
                        if clave_inv:
                            ok_inv, msg_inv = _invocar_delante(fauna, jugador, clave_inv)
                            estado_inv["mensaje"] = (msg_inv, pygame.time.get_ticks() / 1000.0, not ok_inv)
                    elif click_btn:
                        info_abierta = None
                        jugador.subir_stat(click_btn)
                    # Clic fuera de cualquier botón: cerrar tooltip y, si cae en el mundo, mover
                    elif mundo_x <= mouse_x <= (mundo_x + mundo_w):
                        info_abierta = None
                        # Convertir clic de pantalla a coordenadas del mundo según la cámara
                        jugador.mover_a(raton_a_mundo(mouse_x, mouse_y), LIMITE)

                elif evento.button == 3:
                    # Clic derecho: dirige a las sombras en modo combate (mantener su tecla).
                    # Sobre un enemigo lo persiguen aunque se mueva; en terreno libre van al
                    # punto; cerca del jugador vuelven a seguirlo. El clic izquierdo sigue
                    # libre para mover al personaje.
                    # Sin ninguna invocacion en modo combate, el clic derecho es el Autoapuntado:
                    # sobre un enemigo lo fija; en terreno libre o sobre el mismo objetivo lo quita.
                    mouse_x, mouse_y = evento.pos
                    sobre_inventario = ((inventario_abierto and rect_inventario(area_mundo_pantalla).collidepoint(mouse_x, mouse_y))
                                        or (tienda_abierta is not None and rect_tienda(area_mundo_pantalla).collidepoint(mouse_x, mouse_y)))
                    if mundo_x <= mouse_x <= (mundo_x + mundo_w) and not sobre_inventario:
                        punto = raton_a_mundo(mouse_x, mouse_y)
                        en_combate = jugador.ordenar_sombras(punto, enemigos_sin_tumba)
                        # Con la tecla de una invocacion mantenida el clic derecho es una orden aunque
                        # esa invocacion no pueda recibirla ahora (Sombra Arana en recarga): nunca
                        # cambia el Autoapuntado
                        tecla_invocacion = any(hasattr(h, "ordenar") and teclas_estado[h.tecla]
                                               for h in jugador.habilidades)
                        if not en_combate and not tecla_invocacion:
                            jugador.apuntar(enemigo_en(punto, enemigos, AUTOAPUNTADO_MARGEN_CLIC))

        # Muerto: el mundo queda congelado detrás de la pantalla de muerte
        if not muerto:
            # El jugador es un combatiente mas (Fase 1 del plan de NPC): pasa por las mismas
            # funciones que los NPC, en el orden de siempre, con los pasos del mundo entre medias.
            # Mantener [Espacio] = intencion de mantener el ataque (golpes segun la cadencia).
            jugador.mantiene_ataque = bool(teclas_estado[pygame.K_SPACE])
            salud_antes = salud_de(enemigos)        # lo que hiera el jugador vuelve a ser suyo
            salud_npc = [(c, c.vida) for c in npc_cerca]
            combatiente_golpes(jugador, dt, enemigos)

            # Golpe del arma del enemigo (maniqui): dana al jugador y a sus invocaciones de sombra
            for enemigo in enemigos:
                arma_enemiga = getattr(enemigo, "herramienta", None)
                if not (arma_enemiga and getattr(arma_enemiga, "golpeando", False)):
                    continue
                if getattr(enemigo, "es_combatiente", False):
                    continue                            # un combatiente golpea en su propio turno
                objetivos = [jugador]
                for hab in jugador.fuentes_criaturas():
                    objetivos.extend(getattr(hab, "criaturas", ()))
                for obj in objetivos:
                    if id(obj) in arma_enemiga.enemigos_golpeados:
                        continue
                    toca = any(
                        hb and rect_circulo_colisionan(hb, obj.posicion, obj.radio)
                        for hb in arma_enemiga.obtener_hitboxes()
                    )
                    if not toca:
                        continue
                    arma_enemiga.enemigos_golpeados.add(id(obj))
                    if obj is jugador and jugador.invulnerable:
                        continue                        # invulnerable tras otro golpe
                    TL.marcar_agresor(obj, enemigo)     # las sombras de los anillos te defienden
                    dano = round(arma_enemiga.calcular_dano(enemigo) * factor_dano_infligido(enemigo), 2)
                    # Escudo desenfundado cubriendo el golpe: como un choque, no hace daño, el
                    # atacante sale repelido con el empuje del escudo y su arma se desgasta 1
                    if obj is jugador and dano > 0 and jugador.bloquear_con_escudo(dano, enemigo.posicion):
                        if hasattr(enemigo, "aplicar_empuje"):
                            enemigo.aplicar_empuje(enemigo.posicion - jugador.posicion, jugador.herramienta.puntos_empuje)
                        arma_enemiga.desgastar(1)
                        continue
                    if dano > 0 and hasattr(obj, "recibir_dano"):
                        obj.recibir_dano(dano, arma_enemiga.tipo_dano, obj.posicion - enemigo.posicion)
                        if obj is jugador:
                            jugador.marcar_golpe()
                        arma_enemiga.desgastar(1)

            combatiente_habilidades(jugador, ctx, dt, enemigos)

            # Tumba rota: se recupera el personaje guardado (se descarta la vida nueva)
            if tumba is not None and tumba.rota:
                # Las sombras de la vida nueva desaparecen (se descarta esa vida)
                objetivos_viejos = []
                for hab in jugador.coleccion_habilidades + [jugador.sombras_anillo]:
                    for cr in getattr(hab, "criaturas", ()):
                        cr.vivo = False
                        objetivos_viejos.append(cr)
                fauna.olvidar_objetivos(objetivos_viejos)
                restaurar_estado(jugador, tumba.estado)
                tumba = None
                textos_flotantes.append(["¡Recuperaste todo lo de la tumba!", COLOR_XP_MAX,
                                         jugador.posicion - pygame.Vector2(0, 48), 0.0])

            maniqui.en_agua = any(c.contiene(maniqui.posicion) for c in charcos)
            combatiente_estado(jugador, ctx, dt, enemigos, enemigos_sin_tumba)
            marcar_autor(salud_antes, False)
            for c, vida_c in salud_npc:             # NPC heridos por el jugador: se defienden de el
                if c.vida < vida_c:                 # (o de la sombra que le mordio, Fase 5)
                    TL.marcar_agresor(c, agresor_del_jugador(c, jugador))
                    c.ultimo_golpe_jugador = True

            # Arbustos: ocultarse, veneno, orbes de curación y reaparición de frutales
            vegetacion.actualizar(dt, jugador)

            # Los demas combatientes (NPC). En una partida normal todavia no hay ninguno. Cerca de
            # la camara: simulacion completa (como mucho MAX_NPC_ACTIVOS; el resto piensa menos);
            # lejos: simulacion resumida cada RESUMEN_CADA s (Fase 3, nivel de detalle).
            ctx.actualizar_paso()
            actualizar_otros_combatientes(ctx, dt, jugador, zona_activa(vista_camara()))
            for caido in retirar_combatientes_muertos(ctx):
                # Un NPC muerto por el jugador (o sus sombras): XP y monedas; si es humano, +10 de "asesino"
                if (getattr(caido, "raza", None) is not None and getattr(caido, "ultimo_golpe_jugador", False)
                        and es_del_jugador(getattr(caido, "ultimo_agresor", None), jugador)):
                    xp_h, monedas_h = GU.recompensa(caido) if caido.raza == FC.GUARDIAN else recompensa_por_humano(caido)
                    niveles = jugador.ganar_xp(xp_h)
                    monedas_h = jugador.ganar_monedas(monedas_h)
                    if caido.raza == FC.HUMANOS:
                        jugador.asesino += ASESINO_POR_HUMANO
                    if caido.raza == FC.GUARDIAN:
                        TI.dar_hereje(jugador)      # +30 % en los vendedores durante 1 h de juego
                        textos_flotantes.append(["Título: HEREJE (vendedores +30 %)", COLOR_HEREJE,
                                                 jugador.posicion - pygame.Vector2(0, 64), 0.0])
                    textos_flotantes.append([f"+{xp_h:g} XP  +{monedas_h} monedas", COLOR_XP, pygame.Vector2(jugador.posicion), 0.0])
                    if niveles:
                        textos_flotantes.append([f"NIVEL {jugador.nivel}  +{niveles * MONEDAS_POR_NIVEL} monedas", COLOR_XP_MAX,
                                                 jugador.posicion - pygame.Vector2(0, 32), 0.0])
                for poblacion in poblaciones:
                    poblacion.murio(caido)
            for poblacion in poblaciones:
                poblacion.actualizar(dt)
            # NPC que se simulan y se ven (los resumidos estan lejos: ni chocan ni se dibujan)
            npc_cerca = [c for c in ctx.combatientes if c.modo != "resumido"]

            # Maniqui de pruebas (tiquea su desangrado y su reaparicion)
            maniqui.actualizar(dt, jugador)

            # Cuerpos solidos: combatientes, maniqui e invocaciones no se solapan entre si
            # (con Cuerpo de niebla el combatiente no entra: atraviesa a todos)
            todos = [jugador] + npc_cerca
            cuerpos = ([] if jugador.cuerpo_de_niebla or jugador.inspector else [jugador]) + ([maniqui] if maniqui.vivo else [])
            for hab in jugador.fuentes_criaturas():
                cuerpos.extend(getattr(hab, "criaturas", ()))
            for otro in npc_cerca:
                cuerpos.extend(cuerpos_de_combatiente(otro))
            cuerpos.extend(fauna.cuerpos_solidos(vista_camara()))
            if tumba_aqui():
                cuerpos.append(tumba)           # solida: nada la atraviesa ni la mueve
            # Fin del Cuerpo de niebla: si quedo dentro de algo, sale al hueco libre mas cercano
            for c in todos:
                niebla = c.cuerpo_de_niebla
                if getattr(c, "niebla_previa", False) and not niebla:
                    propias = {id(cr) for hab in c.fuentes_criaturas() for cr in getattr(hab, "criaturas", ())}
                    ajenos = [o for o in cuerpos if id(o) not in propias]   # sus sombras se apartan solas
                    sacar_a_hueco_libre(c, rocas, vegetacion.obstaculos_para(c), ajenos,
                                        LIMITE)
                c.niebla_previa = niebla
            resolver_solapamientos(cuerpos)
            for c in todos:
                c.hitbox.x = round(c.posicion.x - c.radio)
                c.hitbox.y = round(c.posicion.y - c.radio)

        # Cámara que sigue suavemente al personaje
        factor = min(1.0, SUAVIZADO_CAMARA * dt)
        camara += (jugador.posicion - camara) * factor
        if jugador.inspector:
            camara.update(jugador.posicion)

        # -----------------------------
        # RENDERIZADO
        # -----------------------------
        pantalla.fill(COLOR_FUERA_MAPA)

        # 1. Dibujar el mundo (solo lo visible), recortado al área central entre paneles
        vista = vista_camara()
        desplazamiento = (vista.x - mundo_x, vista.y - mundo_y)  # mundo -> pantalla
        if not muerto:
            fauna.actualizar(dt, jugador, vista, vendedores.objetivos(),
                             [c for c in ctx.combatientes if c.modo != "resumido"])
            vendedores.actualizar(dt, jugador)
            if tienda_abierta is not None and not tienda_abierta.puede_comerciar(jugador):
                tienda_abierta = None          # se alejo, huyo, murio o se fue a casa
            xp_vend, monedas_vend = vendedores.tomar_recompensa()
            for aviso in fauna.monstruos.tomar_avisos():        # anillo Pacto Botanico recogido
                textos_flotantes.append([aviso, TL.COLOR_RAREZA[TL.EPICO], jugador.posicion - pygame.Vector2(0, 50), 0.0])
            # Experiencia de los animales (y vendedores) que mataste tú o tus sombras
            xp = fauna.tomar_xp() + xp_vend
            if xp > 0:
                niveles = jugador.ganar_xp(xp)
                textos_flotantes.append([f"+{xp:g} XP", COLOR_XP, pygame.Vector2(jugador.posicion), 0.0])
                if niveles:
                    textos_flotantes.append([f"NIVEL {jugador.nivel}  +{niveles * MONEDAS_POR_NIVEL} monedas", COLOR_XP_MAX,
                                             jugador.posicion - pygame.Vector2(0, 32), 0.0])
            # Slime umbrio: Penumbra para quien lo mato
            penumbra = fauna.tomar_penumbra()
            if penumbra > 0:
                jugador.penumbra = max(jugador.penumbra, penumbra)
                textos_flotantes.append(["Penumbra: la noche te ciega", COLOR_PENUMBRA,
                                         jugador.posicion - pygame.Vector2(0, 64), 0.0])
            # Monedas de la caza
            monedas = fauna.tomar_monedas() + monedas_vend
            if monedas > 0:
                monedas = jugador.ganar_monedas(monedas)
                textos_flotantes.append([f"+{monedas} monedas", COLOR_MONEDAS,
                                         jugador.posicion - pygame.Vector2(0, 16), 0.0])
            # Orbes Gacha de la cueva del oso: ruleta gratis de anillos (el premio se aplica ya)
            for _ in range(fauna.tomar_ruletas()):
                premio = GACHA.tirar_anillo(jugador)
                cola_ruletas.append(premio)
                estado_inv.setdefault("historial", []).insert(0, premio)
                del estado_inv["historial"][8:]
            if fauna.nivel:                         # 0: fauna sin aparicion por nivel (pruebas)
                fauna.subir_nivel(jugador.nivel, vista.inflate(FAUNA.MARGEN_CULL * 2, FAUNA.MARGEN_CULL * 2))
            if jugador.vida > 0:
                suceso = fauna.monstruos.actualizar_corrupcion(jugador)
                if suceso:
                    textos_flotantes.append([TEXTO_CORRUPCION[suceso], COLOR_CORRUPCION,
                                             jugador.posicion - pygame.Vector2(0, 64), 0.0])
            if jugador.vida <= 0 and jugador.talismanes.usar_totem():
                salvar_con_totem()
                aviso_totem = [f"El Tótem de vida te salvó (quedan {jugador.talismanes.totems})", 0.0]
            elif jugador.vida <= 0 and jugador.con_luna:
                explotar_luna()
                aviso_totem = ["El Anillo Sol y Luna te salvó y se rompió", 0.0]
            elif jugador.vida <= 0 and fauna.monstruos.corrupto is not None:
                # Morir con tu demonio corrupto vivo: destruye la tumba y el progreso se pierde
                muerto = True
                tumba = None
                crateres.append(CraterOscuro(jugador.posicion))
                crateres[-1].mapa = mapa_actual
                fauna.monstruos.quitar_corrupto()
                if TI.es_hereje(jugador):
                    TI.quitar_hereje(jugador)
                inventario_abierto = False
            elif jugador.vida <= 0:
                muerto = True
                # Sin totem: el progreso queda en una tumba donde caiste (sustituye a la anterior)
                tumba = Tumba(jugador.posicion, guardar_estado(jugador))
                tumba.mapa = mapa_actual                # se queda en este mapa (reapareces en el principal)
                tumba.hereje = TI.es_hereje(jugador)    # si se pierde, se pierde el titulo
                inventario_abierto = False   # la pantalla de muerte manda
            if muerto:
                fauna.monstruos.infectar_muerte(jugador)    # con esporas: donde caiste nace un hongo
            elif jugador.vida > 0:
                cruzar_puertas()                            # puerta a otro mapa
        # ShadowGOD con la vista alejada: hasta ZOOM_LIENZO_MIN el mundo se dibuja de verdad en un
        # lienzo mas grande que se reduce a la pantalla; mas lejos se ve el mapa entero (imagen fija
        # del terreno). Con zoom 1 (siempre, salvo ShadowGOD) todo es exactamente como antes.
        z = zoom_actual()
        pantalla_real = pantalla
        lejana = z < ZOOM_LIENZO_MIN
        if z < 1.0:
            vista = vista_dibujo()
            if not lejana:
                pantalla = pygame.Surface(vista.size)
                pantalla.fill(COLOR_FUERA_MAPA)
                desplazamiento = (vista.x, vista.y)
        if not lejana:
            pantalla.set_clip(area_mundo_pantalla if pantalla is pantalla_real else None)

            # Fondo fijo (suelo, casa, agua, rocas, pasto, flores y troncos): trozos ya dibujados
            # (Fase 3). Lo que cambio (rocas destruidas, lagos evaporados) se redibuja antes.
            for rect_cambio in vegetacion.cambios + ctx.cambios_fondo:
                fondo.invalidar(rect_cambio.inflate(8, 8))
            vegetacion.cambios.clear()
            ctx.cambios_vistos = 0
            ctx.cambios_fondo.clear()
            fondo.dibujar(pantalla, vista, desplazamiento)

            # Peces y ranas (ambiental): se omiten con las animaciones pausadas (rendimiento)
            if animaciones_activas():
                fauna.dibujar_peces(pantalla, vista, desplazamiento)
                fauna.dibujar_ranas(pantalla, vista, desplazamiento)
            fauna.dibujar_entradas_cueva(pantalla, vista, desplazamiento)
            dibujar_puertas(pantalla, vista, desplazamiento, datos_mapa.get("puertas", []), jugador, fuentes["sub"], DESTINOS_MAPA)
            fauna.dibujar_madrigueras(pantalla, vista, desplazamiento)
            # Cofres escondidos (a ras de suelo; arboles y arbustos los tapan)
            fauna.dibujar_cofres(pantalla, vista, desplazamiento)
            # Telaranas de la Sombra Araña (en el suelo, bajo las entidades)
            for c in [jugador] + npc_cerca:
                for hab in c.habilidades:
                    if hasattr(hab, "dibujar_telaranas"):
                        hab.dibujar_telaranas(pantalla, desplazamiento)
                    if hasattr(hab, "dibujar_suelo"):
                        hab.dibujar_suelo(pantalla, desplazamiento)
                c.combustible.dibujar_suelo(pantalla, desplazamiento)
            for crater in crateres:
                if getattr(crater, "mapa", MAPA_PRINCIPAL) == mapa_actual:
                    crater.dibujar(pantalla, desplazamiento)
            if tumba_aqui() and tumba.vivo:
                tumba.dibujar(pantalla, desplazamiento, fuentes["mini"])
            if campamento is not None and getattr(campamento, "mapa", MAPA_PRINCIPAL) == mapa_actual:
                campamento.dibujar(pantalla, desplazamiento, fuentes["mini"], jugador, ciclo.es_noche)
            # Maniqui de pruebas en el centro
            maniqui.dibujar(pantalla, desplazamiento, fuentes["mini"])

            # Dibujar personaje, auras interiores, herramienta rotada y proyectiles (y los demas
            # combatientes, con el mismo dibujo; solo el jugador tiene paneles, inventario y textos)
            if jugador.con_luna:
                pygame.draw.circle(pantalla, (120, 150, 255), jugador.posicion - pygame.Vector2(desplazamiento), TL.LUNA_RADIO, 2)
            elif jugador.con_sol:
                pygame.draw.circle(pantalla, (255, 225, 90), jugador.posicion - pygame.Vector2(desplazamiento), jugador.radio + 9, 3)
            jugador.dibujar(pantalla, fuentes["nombre"], desplazamiento)
            for otro in npc_cerca:
                otro.dibujar(pantalla, fuentes["nombre"], desplazamiento)
            fauna.dibujar_conejos(pantalla, vista, desplazamiento)
            fauna.dibujar_venados(pantalla, vista, desplazamiento)
            fauna.dibujar_jabalies(pantalla, vista, desplazamiento)
            fauna.dibujar_zorros(pantalla, vista, desplazamiento)
            fauna.dibujar_lobos(pantalla, vista, desplazamiento)
            fauna.dibujar_osos(pantalla, vista, desplazamiento)
            fauna.dibujar_cocodrilos(pantalla, vista, desplazamiento)
            fauna.monstruos.dibujar(pantalla, vista, desplazamiento)
            vendedores.dibujar(pantalla, vista, desplazamiento, fuentes["mini"], jugador)
            if cuervo is not None:
                cuervo.dibujar(pantalla, desplazamiento)

            # Mira roja sobre el enemigo autoapuntado
            if jugador.objetivo_apuntado is not None:
                dibujar_mira(pantalla, jugador.objetivo_apuntado, desplazamiento)

            # Dibujar invocaciones (conejos y futuras) de las habilidades que las tengan
            for c in [jugador] + npc_cerca:
                for hab in c.habilidades:
                    if hasattr(hab, "dibujar_invocaciones"):
                        hab.dibujar_invocaciones(pantalla, desplazamiento)
                    if hasattr(hab, "dibujar_cuchillas"):
                        hab.dibujar_cuchillas(pantalla, desplazamiento)
                    if hasattr(hab, "dibujar_ondas"):
                        hab.dibujar_ondas(pantalla, desplazamiento)
                    if hasattr(hab, "dibujar_explosiones"):
                        hab.dibujar_explosiones(pantalla, desplazamiento)
                c.sombras_anillo.dibujar_invocaciones(pantalla, desplazamiento)
                c.combustible.dibujar(pantalla, desplazamiento)

            # Parpadeo rojo de todo lo vivo que acaba de perder vida (jugador, maniqui, fauna, sombras)
            vivos_parpadeo = ([jugador] + ([maniqui] if maniqui.vivo else []) + fauna.animales_con_vida(vista)
                              + vendedores.objetivos())
            for c in [jugador] + npc_cerca:
                if c is not jugador:
                    vivos_parpadeo.append(c)
                for hab in c.fuentes_criaturas():
                    vivos_parpadeo.extend(getattr(hab, "criaturas", ()))
            actualizar_parpadeos(vivos_parpadeo, 0.0 if muerto else dt)
            if animaciones_activas():
                dibujar_parpadeos(pantalla, vivos_parpadeo, desplazamiento)

            # Arbustos por encima de los personajes (el que te oculta se ve semitransparente)
            if not jugador.en_vacio:
                vegetacion.dibujar(pantalla, vista, desplazamiento, jugador)
            if animaciones_activas() and not jugador.en_vacio:
                fauna.dibujar_mariposas(pantalla, vista, desplazamiento)
            # Copas de los arboles encima de todo, arbustos incluidos (profundidad). Se vuelven
            # semitransparentes si hay una entidad debajo: jugador, maniqui, invocaciones o fauna.
            entidades = [jugador] + ([maniqui] if maniqui.vivo else [])
            for c in [jugador] + npc_cerca:
                if c is not jugador:
                    entidades.append(c)
                for hab in c.fuentes_criaturas():
                    entidades.extend(getattr(hab, "criaturas", ()))
            entidades.extend(fauna.cuerpos_solidos(vista))
            if not jugador.en_vacio:
                vegetacion.dibujar_arboles_copas(pantalla, vista, desplazamiento, entidades,
                                                 ctx.obstaculos.arboles_en(vista))
                # Techo de la casa (casi transparente con el jugador dentro)
                casa.dibujar_techo(pantalla, vista, desplazamiento, casa.contiene(jugador.posicion))
            # Pajaros (ambiental): se omiten con las animaciones pausadas (rendimiento)
            if animaciones_activas() and not jugador.en_vacio:
                fauna.dibujar_pajaros(pantalla, vista, desplazamiento)

            # Oscuridad: la mayor entre la noche (menos lo que quite el anillo caballero de la noche;
            # ShadowGOD, el unico con zoom, no la ve) y estar en un arbusto, invisible (Paso 0) o en
            # una cueva. Las luces (anillo luminoso, hoguera, fuego, electricidad) la aclaran.
            oculto = ((jugador.oculto or jugador.invisible or fauna.jugador_en_cueva(jugador))
                      and not (jugador.inspector or jugador.en_vacio))
            base_noche = ciclo.oscuridad() if geo_mapa is None else geo_mapa.oscuridad(jugador.posicion, ciclo.oscuridad())
            noche = 0.0 if jugador.inspector else LUZ.oscuridad_con_penumbra(base_noche, jugador)
            alfa_osc, color_osc = LUZ.alfa_oscuridad(noche, jugador.luz_noche, oculto, OSCURECIMIENTO)
            if alfa_osc > 0:
                capa_oscuridad.dibujar(pantalla, area_mundo_pantalla, alfa_osc, color_osc,
                                       LUZ.luces_visibles(jugador, npc_cerca, campamento if campamento is not None
                                                          and getattr(campamento, "mapa", MAPA_PRINCIPAL) == mapa_actual else None),
                                       desplazamiento)
                fauna.monstruos.dibujar_brillo(pantalla, vista, desplazamiento)   # hongos de noche
            # En el arbusto solo tú ves sus orbes
            if oculto:
                vegetacion.dibujar_interior(pantalla, desplazamiento, jugador)
            fauna.dibujar_orbes_cueva(pantalla, vista, desplazamiento)
        if z < 1.0:
            lienzo = pantalla
            pantalla = pantalla_real
            pantalla.set_clip(area_mundo_pantalla)
            if not lejana:
                pantalla.blit(pygame.transform.scale(lienzo, area_mundo_pantalla.size), area_mundo_pantalla.topleft)
            else:
                if imagen_lejana[0] is None:
                    imagen_lejana[0] = MAPA.imagen_terreno(charcos, vegetacion, rocas, ESCALA_MAPA_LEJANO, fondo_previa)
                dibujar_mapa_lejano(pantalla, area_mundo_pantalla, imagen_lejana[0], vista, z)
        if mostrar_capas and (jugador.inspector or jugador.es_pruebas):
            dibujar_capas(pantalla, area_mundo_pantalla, datos_mapa, rocas, vista, z, fuentes["mini"])
        if (jugador.inspector or jugador.es_pruebas) and z < 1.0:
            # el propio jugador, siempre visible aunque la vista este muy lejos
            px = area_mundo_pantalla.x + (jugador.posicion.x - vista.x) * z
            py = area_mundo_pantalla.y + (jugador.posicion.y - vista.y) * z
            pygame.draw.circle(pantalla, (0, 0, 0), (round(px), round(py)), 8)
            pygame.draw.circle(pantalla, jugador.color, (round(px), round(py)), 6)
            desplazamiento = (vista.x - mundo_x, vista.y - mundo_y)

        # Aviso del Tótem de vida (arriba, en el centro del mundo)
        if aviso_totem is not None:
            aviso_totem[1] += dt
            if aviso_totem[1] >= DURACION_AVISO_TOTEM:
                aviso_totem = None
            else:
                sup_t = fuentes["hab_contador"].render(aviso_totem[0], True, COLOR_TOTEM_AVISO)
                alfa_t = 255 if aviso_totem[1] < DURACION_AVISO_TOTEM - 0.8 else int(255 * (DURACION_AVISO_TOTEM - aviso_totem[1]) / 0.8)
                fondo_t = pygame.Surface((sup_t.get_width() + 40, sup_t.get_height() + 16), pygame.SRCALPHA)
                pygame.draw.rect(fondo_t, (10, 30, 16, 200), fondo_t.get_rect(), border_radius=10)
                pygame.draw.rect(fondo_t, (*COLOR_TOTEM_AVISO, 255), fondo_t.get_rect(), width=2, border_radius=10)
                fondo_t.blit(sup_t, (20, 8))
                fondo_t.set_alpha(alfa_t)
                pantalla.blit(fondo_t, fondo_t.get_rect(center=(area_mundo_pantalla.centerx, area_mundo_pantalla.y + 70)))

        # Reloj del dia y la noche (arriba, en el centro del mundo)
        sup_ciclo = fuentes["sub"].render(ciclo.texto(), True, (170, 190, 255) if ciclo.es_noche else (255, 225, 140))
        pegar_texto(pantalla, sup_ciclo, (area_mundo_pantalla.centerx - sup_ciclo.get_width() // 2, area_mundo_pantalla.y + 8))

        # Textos flotantes de XP y subida de nivel (con la vista normal)
        for tf in (textos_flotantes if z == 1.0 else ()):
            tf[3] += dt
            prog = tf[3] / DURACION_TEXTO_FLOTANTE
            sup = fuentes["sub"].render(tf[0], True, tf[1])
            sup.set_alpha(int(255 * max(0.0, 1.0 - prog)))
            pos_tf = (round(tf[2].x - desplazamiento[0]) - sup.get_width() // 2,
                      round(tf[2].y - desplazamiento[1] - jugador.radio - 32 - SUBIDA_TEXTO_FLOTANTE * prog))
            pegar_texto(pantalla, sup, pos_tf)
        textos_flotantes[:] = [tf for tf in textos_flotantes if tf[3] < DURACION_TEXTO_FLOTANTE]

        # Tumba: flecha en el borde hacia ella, con la distancia y el tiempo que le queda
        if tumba_aqui() and not muerto:
            tumba.dibujar_indicador(pantalla, area_mundo_pantalla, jugador, fuentes["mini"])
            # Anillo de brujula: flecha junto al personaje (dorada mientras da su velocidad)
            if jugador.bono_brujula > 0 and z == 1.0:
                dibujar_flecha_brujula(pantalla, jugador, tumba.posicion, desplazamiento)

        # Anillo de mapa: minimapa arriba a la derecha del area del mundo
        if jugador.nivel_mapa > 0 and not muerto and z == 1.0:
            if imagen_minimapa[0] is None:
                imagen_minimapa[0] = MAPA.imagen_terreno(charcos, vegetacion, rocas, ESCALA_MINIMAPA, fondo_previa)
            marcas = []
            if jugador.nivel_mapa >= TL.MAPA_NIVEL_MARCAS:
                marcas = [(pos_v, color_v) for _, color_v, pos_v in vendedores.brujula()]
                if tumba_aqui() and tumba.vivo:
                    marcas.append((pygame.Vector2(tumba.posicion), COLOR_TUMBA_MINIMAPA))
            dibujar_minimapa(pantalla, area_mundo_pantalla, imagen_minimapa[0], jugador.posicion,
                             TL.radio_mapa(jugador.nivel_mapa), marcas)

        # Brujula [C]: flechas hacia el conejo, lobo, oso y maniqui mas cercanos
        if mostrar_brujula and z == 1.0:
            ox, oy = desplazamiento
            cx = round(jugador.posicion.x - ox); cy = round(jugador.posicion.y - oy)
            objetivos_b = fauna.brujula(jugador.posicion)
            if maniqui.vivo:
                objetivos_b.append(("M", (230, 120, 120), pygame.Vector2(maniqui.posicion)))
            objetivos_b.extend(vendedores.brujula())
            for raza_b, letra_b, color_rb in ((FC.HUMANOS, "H", (214, 176, 120)), (FC.SEMIHUMANOS, "S", (150, 120, 100)),
                                               (FC.ELFOS, "E", EL.COLOR_ELFO), (FC.ENANOS, "N", EN.COLOR_ENANO),
                                               (FC.GUARDIAN, "G", GU.COLOR_GUARDIAN)):
                de_raza = [c for c in ctx.combatientes if getattr(c, "raza", None) == raza_b]
                if de_raza:
                    cercano_h = min(de_raza, key=lambda c: (c.posicion - jugador.posicion).length_squared())
                    objetivos_b.append((letra_b, color_rb, pygame.Vector2(cercano_h.posicion)))
            fuente_b = fuentes["mini"]
            for etiqueta_b, color_b, pos_b in objetivos_b:
                d_b = pos_b - jugador.posicion
                dist_b = d_b.length()
                if dist_b < 1:
                    continue
                dn = d_b.normalize()
                bx = cx + int(dn.x * 58); by = cy + int(dn.y * 58)
                perp = pygame.Vector2(-dn.y, dn.x)
                p1 = (bx + int(dn.x * 9), by + int(dn.y * 9))
                p2 = (bx - int(dn.x * 5) + int(perp.x * 5), by - int(dn.y * 5) + int(perp.y * 5))
                p3 = (bx - int(dn.x * 5) - int(perp.x * 5), by - int(dn.y * 5) - int(perp.y * 5))
                pygame.draw.polygon(pantalla, color_b, [p1, p2, p3])
                txt_b = fuente_b.render("%s %d" % (etiqueta_b, int(dist_b)), True, color_b)
                pantalla.blit(txt_b, (cx + int(dn.x * 76) - txt_b.get_width() // 2, cy + int(dn.y * 76) - txt_b.get_height() // 2))
            leyenda = fuente_b.render("[C] Brujula  C=conejo  L=lobo  O=oso  M=maniqui  V=vendedor  H=humano", True, (200, 210, 225))
            pantalla.blit(leyenda, (mundo_x + 12, mundo_y + 12))

        # Dibujar Hitboxes si está activada la visualización [H]
        if mostrar_hitboxes and z == 1.0:
            ox, oy = desplazamiento
            # Arbustos con su tipo revelado (solo en modo depuración)
            vegetacion.dibujar_hitboxes(pantalla, vista, desplazamiento, fuentes["mini"])

            # Hitbox del personaje (rectángulo verde brillante y círculo exterior)
            pygame.draw.rect(pantalla, (0, 255, 120), jugador.hitbox.move(-ox, -oy), 1)
            pygame.draw.circle(pantalla, (0, 255, 120), (round(jugador.posicion.x - ox), round(jugador.posicion.y - oy)), jugador.radio, 1)

            # Hitbox del maniqui y de las invocaciones (círculo magenta)
            for cuerpo in cuerpos:
                if cuerpo is not jugador:
                    pygame.draw.circle(pantalla, (255, 90, 220), (round(cuerpo.posicion.x - ox), round(cuerpo.posicion.y - oy)), cuerpo.radio, 1)

            # Hitbox de la espada si está desenfundada (rectángulo amarillo)
            if jugador.herramienta and jugador.herramienta.activa:
                if jugador.herramienta.es_escudo:
                    # Escudo: su hitbox es el arco frontal que bloquea
                    arco = jugador.herramienta.puntos_arco(jugador, jugador.herramienta.radio_arco(jugador))
                    pygame.draw.lines(pantalla, (255, 235, 50), False, [(px - ox, py - oy) for px, py in arco], 1)
                else:
                    for hb in jugador.herramienta.obtener_hitboxes():
                        pygame.draw.rect(pantalla, (255, 235, 50), hb.move(-ox, -oy), 1)

            # Hitbox de cada proyectil activo (rectángulo rojo)
            for p in jugador.proyectiles:
                if p.hitbox:
                    pygame.draw.rect(pantalla, (255, 70, 70), p.hitbox.move(-ox, -oy), 1)

            # Filo de cada cuchilla de Cortar (segmento rojo: es lo que colisiona)
            for hab in jugador.habilidades:
                for c in getattr(hab, "cuchillas", ()):
                    a, b = c.extremos()
                    pygame.draw.line(pantalla, (255, 70, 70), (a.x - ox, a.y - oy), (b.x - ox, b.y - oy), 1)

            # Hitbox de cada roca (rectángulo naranja)
            for roca in rocas:
                if roca.rect.colliderect(vista):
                    pygame.draw.rect(pantalla, (255, 160, 60), roca.rect.move(-ox, -oy), 1)

            # Zona de agua de cada charco (círculos azul claro)
            for charco in charcos:
                if charco.rect.colliderect(vista):
                    for c, r in charco.circulos:
                        pygame.draw.circle(pantalla, (120, 200, 255), (round(c.x - ox), round(c.y - oy)), round(r), 1)

        pantalla.set_clip(None)

        # Coordenadas del jugador respecto al centro (para ver cuánto avanzas)
        rel = jugador.posicion - LIMITE.centro
        al_borde = LIMITE.distancia_al_borde(jugador.posicion)
        if geo_mapa is not None:
            from juego.terreno.mapa_elfico import NOMBRES_ZONA
            txt_mapa = "Aldea Élfica · %s  |  " % NOMBRES_ZONA[geo_mapa.zona_de(jugador.posicion)]
        else:
            txt_mapa = ""
        if jugador.en_agua_profunda:
            txt_agua = "  |  LAGO PROFUNDO: -80% Vel, -10 Vida/s"
        elif jugador.en_agua:
            txt_agua = "  |  EN AGUA: -50% Vel"
        else:
            txt_agua = ""
        txt_oculto = (("  |  OCULTO EN ARBUSTO" if jugador.oculto else "") + ("  |  INVISIBLE" if jugador.invisible else "")
                      + ("  |  AUTOAPUNTADO: -40% Vel" if jugador.objetivo_apuntado is not None else ""))
        if jugador.oculto or jugador.invisible:
            color_info = (140, 230, 140)
        elif jugador.en_agua_profunda:
            color_info = (90, 150, 230)
        elif jugador.en_agua:
            color_info = (120, 200, 255)
        else:
            color_info = (150, 160, 180)
        txt_coord = fuentes["mini"].render(
            f"{txt_mapa}Posición: ({rel.x:.0f}, {rel.y:.0f})  |  Al borde: {al_borde:.0f}  |  Rocas: {len(rocas)}  |  Charcos: {len(charcos)}{txt_agua}{txt_oculto}",
            True, color_info
        )
        pegar_texto(pantalla, txt_coord, (mundo_x + 12, mundo_h - 22))
        # [P] (prueba) tiempo de cada fotograma: media del ultimo segundo
        if mostrar_rendimiento:
            ms_media = sum(tiempos_fotograma) / max(1, len(tiempos_fotograma))
            txt_ms = fuentes["valor"].render("%.1f ms/fotograma  (%d fps)" % (ms_media, round(1000 / max(0.1, ms_media))),
                                             True, (255, 230, 120) if ms_media > 16.7 else (150, 255, 160))
            pegar_texto(pantalla, txt_ms, (mundo_x + 12, mundo_h - 64))
        if jugador.mensaje_apuntado:
            txt_aviso = fuentes["sub"].render(jugador.mensaje_apuntado, True, (255, 150, 90))
            pegar_texto(pantalla, txt_aviso, (mundo_x + 12, mundo_h - 42))

        # 2. Dibujar Interfaces Laterales (Fuera del mundo)
        # Panel Izquierdo: Ficha del Personaje y Estado del Arma
        botones_stats = dibujar_panel_estadisticas(pantalla, 0, 0, ancho_panel_izq, alto_pantalla, jugador, fuentes, mostrar_hitboxes, info_abierta,
                                                   es_pruebas)

        # Panel Derecho: Habilidades y Manual (sus botones [+] se suman a los del panel izquierdo)
        botones_hab = dibujar_panel_habilidades(pantalla, ancho_pantalla - ancho_panel_der, 0, ancho_panel_der, alto_pantalla, jugador.habilidades, jugador, fuentes, info_abierta)
        if botones_hab:
            botones_stats.update(botones_hab)

        # Anillo Sol y Luna: boton bajo el reloj
        if (jugador.con_sol or jugador.con_luna) and not muerto:
            espera = math.ceil(jugador.recarga_sol_luna)
            texto = f"Sol y Luna · {espera} s" if espera else f"[B] Hacer de {'día' if ciclo.es_noche else 'noche'}"
            rect_hora = pygame.Rect(0, area_mundo_pantalla.y + 30, 150, 22)
            rect_hora.centerx = area_mundo_pantalla.centerx
            color_hora = (110, 118, 135) if espera else TL.COLOR_RAREZA[TL.TRASCENDENTAL]
            pygame.draw.rect(pantalla, (18, 24, 38), rect_hora, border_radius=8)
            pygame.draw.rect(pantalla, color_hora, rect_hora, 1, border_radius=8)
            sup_hora = fuentes["mini"].render(texto, True, color_hora)
            pantalla.blit(sup_hora, sup_hora.get_rect(center=rect_hora.center))
            botones_stats["__hora__"] = rect_hora

        # Inventario [I]: encima del mundo, que sigue en marcha detrás
        if inventario_abierto and not muerto:
            botones_stats.update(dibujar_inventario(pantalla, area_mundo_pantalla, jugador, fuentes,
                                                    pygame.time.get_ticks() / 1000.0, estado_inv))
        if tienda_abierta is not None and not muerto:
            botones_stats.update(dibujar_tienda(pantalla, area_mundo_pantalla, tienda_abierta, jugador, fuentes,
                                                pygame.time.get_ticks() / 1000.0, mensaje_tienda))

        # Ruleta del orbe Gacha (encima del mundo y del inventario; no bloquea)
        t_ruleta = pygame.time.get_ticks() / 1000.0
        if ruleta_mundo is None and cola_ruletas:
            ruleta_mundo = GACHA.nueva_ruleta(cola_ruletas.pop(0), t_ruleta, solo_anillos=True)
        if ruleta_mundo is not None:
            if GACHA.ruleta_mundo_terminada(ruleta_mundo, t_ruleta):
                ruleta_mundo = None
            else:
                GACHA.dibujar_ruleta_mundo(pantalla, area_mundo_pantalla, ruleta_mundo, t_ruleta, fuentes)

        botones_muerte = dibujar_pantalla_muerte(pantalla, area_mundo_pantalla, fuentes) if muerto else {}
        if (jugador.inspector or jugador.es_pruebas):
            botones_stats.update(dibujar_botones_inspector(pantalla, area_mundo_pantalla, zoom_actual(),
                                                           mostrar_capas, fuentes["sub"], jugador.es_pruebas))

        tiempos_fotograma.append((time.perf_counter() - t_inicio_fotograma) * 1000.0)
        pygame.display.flip()

    pygame.quit()
    return motivo_salida
