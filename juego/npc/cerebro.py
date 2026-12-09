"""Inteligencia de los bots (Fase 4 del plan de NPC).

CerebroBot es una maquina de estados que decide las intenciones de un personaje (las mismas que
el teclado y el raton piden para el jugador):

| Estado      | Que hace                                              | Cuando cambia                         |
|-------------|-------------------------------------------------------|---------------------------------------|
| Explorar    | camina por el mapa buscando presas de su nivel        | ve una presa que puede ganar: Cazar   |
| Cazar       | se acerca, usa el arma y sus habilidades              | gana: Explorar; vida < 30 %: Huir     |
| Huir        | se aleja; Destello, Paso 0, "Huye", "Sal volado"...   | a salvo: Curarse                      |
| Curarse     | se queda quieto y se regenera (Regeneracion Inversa)  | vida >= 80 %: Explorar                |
| Defenderse  | contraataca a quien le golpea (o huye si va mal)      | agresor muerto o lejos: Explorar      |

- "piensa" (__call__) cada 0.2-0.5 s, repartido entre fotogramas (mundo.actualizar_otros_combatientes);
  fotograma() se llama en cada fotograma para seguir la ruta y soltar las cargas a tiempo.
- Sin odio (Humanos): nunca empieza una pelea con otro personaje; solo se defiende.
- Sus invocaciones funcionan como los anillos de sombra: solo atacan a quien ataca a su dueno o
  a ellas.
- Al subir de nivel reparte los puntos con su estilo (tanque, dano, equilibrado o habilidades) y
  en el nivel NIVEL_POTENCIADA desbloquea la potenciada de una de sus habilidades (solo una).
- No toca nada del jugador: ni frutales, ni cofres, ni orbes.
"""
import math
import random

import pygame

from juego.npc import facciones as FC

EXPLORAR, CAZAR, HUIR, CURARSE, DEFENDERSE = "Explorar", "Cazar", "Huir", "Curarse", "Defenderse"
UMBRAL_HUIR = 0.30              # fraccion de vida para huir
UMBRAL_CURADO = 0.80            # fraccion de vida para volver a explorar
VISION = 700                    # px a los que ve presas
DISTANCIA_EXPLORAR = (900, 2500)    # px del siguiente punto al que camina explorando
RASTREO = 4000                  # px a los que "rastrea" presas de su nivel al elegir hacia donde explorar
PROB_RASTREAR = 0.75            # el resto de las veces explora al azar
# Hambre: sin ganar XP se arriesga con presas mas fuertes (+1 nivel por minuto, hasta +MARGEN_MAX)
HAMBRE_CADA = 60.0
HAMBRE_MAX = 10
DISTANCIA_A_SALVO = 650         # px sin amenazas cerca para dejar de huir
TIEMPO_MAX_CAZA = 20.0          # s persiguiendo una presa sin herirla: la deja (se escapa)
IGNORAR_PRESA = 40.0            # s que no vuelve a por una presa que se le escapo
OLVIDAR_AGRESOR = 900           # px a los que deja de perseguir a quien le ataco
NIVEL_POTENCIADA = 20
# Nivel minimo para que una presa le parezca ganable. Medido el 01/12/2026 con duelos de humanos
# reales (arma y 3 habilidades al azar, cerebro) contra cada especie: el jabali (40-70 de vida,
# 10-18 de dano con empuje fuerte) les gana casi siempre hasta el nivel 16; el lobo solitario se
# gana desde el nivel 8 cuerpo a cuerpo y desde el 3 con ataques a distancia; zorros y venados solo
# se cazan a distancia (huyen) y desde el nivel 1. La manada (5), el cocodrilo (12) y el oso (15)
# siguen con los duelos de Balance_Estado.md. Monstruos (03/12/2026): duelos con slimes, ranas y goblins
# (estos, unos niveles mas porque van en grupo); el armadillo, el General y el oso blanco, estimados. Si una especie le mato, la evita EVITAR_SI_MATO
# niveles mas.
NIVEL_PRESA = {"ConejoSalvaje": 1, "Venado": 1, "Zorro": 1, "Jabali": 16, "Lobo": 8,
               "LoboSolitario": 8, "Cocodrilo": 12, "Oso": 15, "OsoBlanco": 25,
               "SlimePequeno": 1, "Slime": 12, "GranSlime": 16, "RanaVenenosa": 5, "Armadillo": 20,
               "Goblin": 16, "GoblinArquero": 16, "GoblinMago": 20, "GoblinGeneral": 25}
NIVEL_PRESA_A_DISTANCIA = {"LoboSolitario": 3, "Lobo": 5, "Slime": 5, "Goblin": 12, "GoblinArquero": 12}   # con Arco o habilidades a distancia
EVITAR_SI_MATO = 5
# Exito de las cacerias (Fase 7, 02/12/2026): cada cerebro aprende que parte de las presas de cada
# especie consigue cazar y elige por XP x exito / distancia. Antes solo miraba la XP / distancia y
# perseguia sobre todo venados y zorros cercanos que casi nunca alcanzaba (en el nivel 15, 64 cacerias
# de venado para 11 presas: el 76 % del tiempo cazando y 1.6-2.4 XP/min). Empieza con EXITO_PREVIO
# (como si hubiera cazado EXITO_PREVIO[0] de EXITO_PREVIO[1]) y se conserva al reaparecer.
EXITO_PREVIO = (1.0, 2.0)
# Y no pierde el tiempo con presas que no compensan a su nivel: solo caza lo que da de media al menos
# XP_ESPERADA_POR_NIVEL x su nivel (XP x exito); con hambre (hambre()) baja hasta 0.
XP_ESPERADA_POR_NIVEL = 0.04
# Alcance de cada arma para empezar a golpear: px desde el centro del personaje (tamano 1) hasta el
# borde de la presa. Medido con las hitboxes del golpe (01/12/2026: Ligera 31, Larga 41, Mandoble
# 53, Dagas 25) y con un margen del ~10 % porque la presa se mueve. Antes eran 55/70/85/40: los bots
# golpeaban al aire desde demasiado lejos y casi nunca acertaban.
PUNTOS_ARMA_POR_ELECCION = 2    # puntos que gasta en el arma cada vez que la elige (2 niveles si es comun)
ALCANCE_ARMA = {"Espada Ligera": 28, "Espada Larga": 37, "Mandoble": 48, "Dagas Simples": 22, "Escudo": 30}
DISTANCIA_ARCO = 220            # px a los que el Arco se pone a disparar
CARGA_ARCO = (2.0, 3.5)         # s que tensa el arco (mas carga = mas alcance y dano)
CARGA_ARCO_LEJOS = (3.5, 4.5)   # contra presas huidizas: mas carga para llegar desde lejos
# Presas que huyen mas rapido que un personaje (y se asustan a ~160 px): se cazan desde lejos
PRESAS_HUIDIZAS = ("ConejoSalvaje", "Venado", "Zorro")
DISTANCIA_CAZA_A_DISTANCIA = 300    # px a los que se queda para disparar habilidades
DISTANCIA_ESCUDO = 110          # px a los que se planta con el Escudo (Aura, Burst, Onda al alcance)
DISTANCIA_SACAR_ARMA = 150      # px antes del alcance en los que desenfunda
HABILIDADES_A_DISTANCIA = ("Disparo Veloz", "Disparo Venenoso", "Cortar", "Carga de Fuego")
# Invocaciones: sus sombras persiguen a la presa (tambien a las que huyen)
INVOCACIONES = ("Invocar Conejos", "Invocar Lobos")
CARGA_FUEGO = (1.2, 3.0)        # s que carga la Carga de Fuego / Estrella Ignea
RANGO_DISPARO = 450             # px para Disparo Veloz, Disparo Venenoso y Cortar
RANGO_ONDA = 260                # px para Onda Sonora
RANGO_AURA = 150                # px para Aura Electrica
RANGO_BURST = 100               # px para Burst de Fuerza
# Estilos para repartir los puntos de mejora: peso de cada destino
ESTILOS = {
    "tanque": {"vida": 4, "escudo": 2, "escudo_magico": 2, "fuerza": 1, "habilidad": 1},
    "dano": {"fuerza": 4, "cadencia": 2, "arma": 2, "vida": 1, "habilidad": 1},
    "equilibrado": {"vida": 2, "fuerza": 2, "energia": 1, "escudo": 1, "arma": 1, "habilidad": 2},
    "habilidades": {"habilidad": 6, "energia": 2, "regen_energia": 1, "vida": 1},
}
# Regeneracion de los NPC fuera de pelea (tu indicacion del 27/11): mas rapida que la normal
FUERA_DE_PELEA_TRAS = 5.0       # s sin recibir dano ni pelear
REGEN_VIDA_FUERA = 0.03         # fraccion de la vida maxima por segundo
REGEN_EXTRA_FUERA = 2.0         # energia y escudos se regeneran este numero de veces mas rapido
# Huida: guarda energia para escapar y se cura huyendo si la amenaza queda lejos
HABILIDADES_HUIDA = ("Destello", "Paso 0", "Reforzamiento Mágico")
HABILIDADES_CERCA = ("Aura Electrica", "Burst de Fuerza", "Onda Sonora")
DISTANCIA_CURARSE_HUYENDO = 250 # px: sin amenazas mas cerca, canaliza Regeneracion Inversa al huir


class CerebroBot:
    def __init__(self, navegador, rng=None, estilo=None, odio=False):
        self.nav = navegador
        self.rng = rng or random.Random()
        self.estilo = estilo or self.rng.choice(tuple(ESTILOS))
        self.odio = odio                # Humanos: False (solo se defienden)
        self.estado = EXPLORAR
        self.presa = None
        self.agresor = None
        self.carga = None               # (habilidad o "arco", segundos que faltan)
        self.temidos = {}               # especie -> veces que le mato
        self.cacerias = {}              # especie -> [cazadas, intentos] (exito_caza)
        self.vida_previa = None
        self.t_sin_pelea = 0.0
        self.potenciada_elegida = False
        self.vida_criaturas = {}
        self.t_caza = 0.0               # s persiguiendo la presa actual sin herirla
        self.vida_presa = None
        self.ignoradas = {}             # id(animal) -> segundos que la ignora
        self.t_sin_xp = 0.0             # s sin ganar XP (hambre)
        self._xp_previa = None

    # ------------------------------------------------------------ percepcion
    def _animales_cerca(self, c, ctx, radio=VISION):
        zona = pygame.Rect(0, 0, radio * 2, radio * 2)
        zona.center = (round(c.posicion.x), round(c.posicion.y))
        return [a for a in ctx.fauna.animales_con_vida(zona) if (a.posicion - c.posicion).length() <= radio]

    def nivel_presa(self, animal, c=None):
        """Nivel que necesita para cazar 'animal' (con 'c', segun pueda atacar a distancia o no)."""
        especie = type(animal).__name__
        base = NIVEL_PRESA.get(especie, 99)
        if c is not None and especie in NIVEL_PRESA_A_DISTANCIA and puede_atacar_a_distancia(c):
            base = NIVEL_PRESA_A_DISTANCIA[especie]
        return base + EVITAR_SI_MATO * self.temidos.get(especie, 0)

    def recordar_muerte(self, asesino):
        """Lo mato 'asesino': esa especie le parecera mas dificil a partir de ahora."""
        if asesino is not None:
            especie = type(asesino).__name__
            self.temidos[especie] = self.temidos.get(especie, 0) + 1

    def _agresor_valido(self, c):
        a = getattr(c, "ultimo_agresor", None)
        if a is None or getattr(c, "t_agresor", 0) <= 0:
            return None
        if not getattr(a, "vivo", True) or getattr(a, "vida", 1) <= 0:
            return None
        if (a.posicion - c.posicion).length() > OLVIDAR_AGRESOR:
            return None
        return a

    # ------------------------------------------------------------ pensar
    def __call__(self, c, ctx, jugador):
        frac = c.vida / max(1, c.vida_max)
        herido = self.vida_previa is not None and c.vida < self.vida_previa - 0.01
        self.vida_previa = c.vida
        agresor = self._agresor_valido(c)
        self._gastar_puntos(c)

        # Transiciones
        if frac < UMBRAL_HUIR and self.estado not in (HUIR, CURARSE):
            self._cambiar(c, HUIR)
        elif agresor is not None and self.estado in (EXPLORAR, CURARSE, CAZAR) and frac >= UMBRAL_HUIR:
            self.agresor = agresor
            self._cambiar(c, DEFENDERSE)
        if self.estado == DEFENDERSE and agresor is None:
            self.agresor = None
            self._cambiar(c, EXPLORAR)
        if self.estado == CAZAR and self.presa is not None:
            if self.vida_presa is None or self.presa.vida < self.vida_presa - 0.01:
                self.t_caza = 0.0               # le esta haciendo dano: sigue
            self.vida_presa = self.presa.vida
            if self.t_caza > TIEMPO_MAX_CAZA:
                self.ignoradas[id(self.presa)] = IGNORAR_PRESA
                self._anotar_caza(self.presa, False)
                self.presa = None
        if self.estado == CAZAR and (self.presa is None or not self.presa.vivo or
                                     (self.presa.posicion - c.posicion).length() > VISION * 1.5):
            if self.presa is not None:
                self._anotar_caza(self.presa, not self.presa.vivo)
            self.presa = None
            self._cambiar(c, EXPLORAR)
        if self.estado == HUIR and not self._amenazas(c, ctx, DISTANCIA_A_SALVO):
            self._cambiar(c, CURARSE)
        if self.estado == CURARSE:
            if self._amenazas(c, ctx, DISTANCIA_A_SALVO * 0.6) and frac < UMBRAL_HUIR:
                self._cambiar(c, HUIR)
            elif frac >= UMBRAL_CURADO:
                self._cambiar(c, EXPLORAR)
        if self.estado == EXPLORAR:
            presa = self._elegir_presa(c, ctx)
            if presa is not None:
                self.presa = presa
                self.t_caza = 0.0
                self.vida_presa = None
                self._cambiar(c, CAZAR)

        # Acciones del estado
        if self.estado == EXPLORAR:
            if self.nav.objetivo is None or self.nav.llegado or self.nav.sin_ruta:
                self._nuevo_destino(c, ctx)
        elif self.estado in (CAZAR, DEFENDERSE):
            objetivo = self.presa if self.estado == CAZAR else self.agresor
            if objetivo is not None:
                self._pelear(c, ctx, objetivo, herido)
        elif self.estado == HUIR:
            self._huir(c, ctx)
        elif self.estado == CURARSE:
            self._curarse(c)
        self._ordenar_sombras(c, ctx)
        en_pelea = self.estado in (CAZAR, DEFENDERSE, HUIR) or herido
        self.t_sin_pelea = 0.0 if en_pelea else self.t_sin_pelea

    def _cambiar(self, c, estado):
        if estado == self.estado:
            return
        self.estado = estado
        c.mantiene_ataque = False
        if c.objetivo_apuntado is not None:
            c.apuntar(None)
        if estado in (EXPLORAR, HUIR, CURARSE) and c.herramienta and c.herramienta.activa:
            c.alternar_arma()                   # enfundada camina mas rapido
        if estado == CURARSE:
            self.nav.parar(c)

    # ------------------------------------------------------------ explorar y cazar
    def exito_caza(self, especie):
        """Parte de las cacerias de 'especie' que acaban con la presa muerta (aprendida)."""
        cazadas, intentos = self.cacerias.get(especie, (0, 0))
        return (cazadas + EXITO_PREVIO[0]) / (intentos + EXITO_PREVIO[1])

    def _anotar_caza(self, presa, cazada):
        r = self.cacerias.setdefault(type(presa).__name__, [0, 0])
        r[0] += 1 if cazada else 0
        r[1] += 1

    def hambre(self):
        """Niveles de mas que se atreve a cazar tras un rato sin ganar XP."""
        return min(HAMBRE_MAX, int(self.t_sin_xp // HAMBRE_CADA))

    def _cazable(self, c, a, a_distancia):
        if self.nivel_presa(a, c) > c.nivel + self.hambre() or not getattr(a, "apuntable", True):
            return False
        if not FC.puede_atacar_animal(c, a):    # elfos: solo hostiles; enanos: nunca osos
            return False
        especie = type(a).__name__
        minimo = XP_ESPERADA_POR_NIVEL * c.nivel * (1 - self.hambre() / HAMBRE_MAX)
        if getattr(a, "xp", 1.0) * self.exito_caza(especie) < minimo:
            return False                        # no compensa (a su nivel y con lo que suele fallar)
        # huye mas rapido que el: sin ataques a distancia, no
        return a_distancia or especie not in PRESAS_HUIDIZAS

    def _elegir_presa(self, c, ctx):
        """La presa ganable que mas XP da por distancia (como el simulador: XP esperada / tiempo)."""
        mejor, valor = None, 0.0
        a_distancia = puede_atacar_a_distancia(c)
        for a in self._animales_cerca(c, ctx):
            if id(a) in self.ignoradas or not self._cazable(c, a, a_distancia):
                continue
            d = (a.posicion - c.posicion).length()
            v = getattr(a, "xp", 1.0) * self.exito_caza(type(a).__name__) / (60.0 + d)
            if v > valor:
                mejor, valor = a, v
        return mejor

    def _nuevo_destino(self, c, ctx):
        """Explorar: casi siempre hacia una presa de su nivel que "rastrea" (a RASTREO px como
        mucho); si no hay, o el resto de las veces, a un punto al azar."""
        limite = ctx.limite
        terr = getattr(c, "territorio", None)       # elfos del Mapa Elfico: solo por su zona
        if self.rng.random() < PROB_RASTREAR:
            a_distancia = puede_atacar_a_distancia(c)
            presas = [a for a in self._animales_cerca(c, ctx, RASTREO)
                      if id(a) not in self.ignoradas and self._cazable(c, a, a_distancia)]
            if presas:
                presas.sort(key=lambda a: (a.posicion - c.posicion).length_squared())
                destino = self.rng.choice(presas[:3]).posicion
                self.nav.ir_a(c, limite.acotar(pygame.Vector2(destino), 400), forzar=True)
                return
        for _ in range(12):
            ang = self.rng.uniform(0, math.tau)
            d = self.rng.uniform(*DISTANCIA_EXPLORAR)
            p = c.posicion + pygame.Vector2(math.cos(ang), math.sin(ang)) * d
            if limite.dentro(p, 400) and (terr is None or terr.dentro(p)):
                self.nav.ir_a(c, p, forzar=True)
                return
        self.nav.ir_a(c, terr.centro if terr is not None else limite.centro, forzar=True)

    def _pelear(self, c, ctx, objetivo, herido):
        d = (objetivo.posicion - c.posicion).length()
        arma = c.herramienta
        es_arco = arma is not None and hasattr(arma, "iniciar_carga")
        huidiza = type(objetivo).__name__ in PRESAS_HUIDIZAS
        es_escudo = getattr(arma, "es_escudo", False)       # no hace dano: bloquea y usa habilidades
        if es_escudo:
            alcance = DISTANCIA_CAZA_A_DISTANCIA if huidiza else DISTANCIA_ESCUDO
        elif huidiza:
            # Se asusta si se acerca: se caza desde lejos (arco o habilidades a distancia)
            alcance = DISTANCIA_ARCO if es_arco else DISTANCIA_CAZA_A_DISTANCIA
        else:
            alcance = DISTANCIA_ARCO if es_arco else \
                ALCANCE_ARMA.get(arma.nombre if arma else "", 30) * c.radio / 20.0 + getattr(objetivo, "radio", 15)
        # el arma desenfundada frena: se saca solo al llegar cerca
        if arma and arma.activa != (d <= alcance + DISTANCIA_SACAR_ARMA):
            c.alternar_arma()
        if d > alcance:
            self.nav.ir_a(c, objetivo.posicion)
            c.mantiene_ataque = False
            if d > 500 and c.objetivo_apuntado is not None:
                c.apuntar(None)
        else:
            self.nav.parar(c)
            if c.objetivo_apuntado is not objetivo:
                c.apuntar(objetivo)
            if es_arco:
                if self.carga is None and not getattr(arma, "cargando", False):
                    c.pulsar_ataque()
                    self.carga = ("arco", self.rng.uniform(*(CARGA_ARCO_LEJOS if huidiza else CARGA_ARCO)))
            else:
                c.mantiene_ataque = not huidiza and not es_escudo
        self._usar_habilidades(c, ctx, objetivo, d, herido)

    # ------------------------------------------------------------ huir y curarse
    def _amenazas(self, c, ctx, radio):
        hostiles = [a for a in self._animales_cerca(c, ctx, radio)
                    if FC.animal_puede_atacar(type(a).__name__, c)          # a un enano el oso no le ataca
                    and (getattr(a, "estado", "") in ("ataca", "rabia", "caza") or self.nivel_presa(a, c) > c.nivel)]
        if self.agresor is not None and (self.agresor.posicion - c.posicion).length() <= radio:
            hostiles.append(self.agresor)
        return hostiles

    def _huir(self, c, ctx):
        c.mantiene_ataque = False
        amenazas = self._amenazas(c, ctx, VISION)
        if amenazas:
            centro = sum((a.posicion for a in amenazas), pygame.Vector2()) / len(amenazas)
            lejos = c.posicion - centro
            if lejos.length_squared() == 0:
                lejos = pygame.Vector2(1, 0)
            destino = ctx.limite.acotar(c.posicion + lejos.normalize() * 900, 400)
            self.nav.ir_a(c, destino)
        cerca = [a for a in amenazas if (a.posicion - c.posicion).length() <= DISTANCIA_CURARSE_HUYENDO]
        for h in c.habilidades:
            if h.nombre == "Regeneración Inversa":
                if getattr(h, "canalizando", False):
                    if cerca:
                        c.soltar_habilidad(h)       # le alcanzan: deja de canalizar para correr
                elif h.estado == "LISTA" and not cerca:
                    c.pulsar_habilidad(h)           # se cura mientras se aleja (algo mas lento)
                continue
            if h.estado != "LISTA":
                continue
            if h.nombre in HABILIDADES_HUIDA:
                c.pulsar_habilidad(h)
                c.soltar_habilidad(h)
            elif h.nombre == "Onda Sonora" and getattr(h, "cargable", False) and amenazas:
                for clave in ("huye", "sal_volado"):
                    if c.elegir_palabra(clave):
                        break

    def _curarse(self, c):
        for h in c.habilidades:
            if h.nombre == "Regeneración Inversa" and h.estado == "LISTA" and not getattr(h, "canalizando", False):
                c.pulsar_habilidad(h)               # se mantiene hasta curarse (fotograma suelta)

    # ------------------------------------------------------------ habilidades
    def _reserva_huida(self, c):
        """Energia que guarda para escapar: el coste de su habilidad de huida mas cara que pueda usar."""
        return max((h.obtener_costo_base(c) for h in c.habilidades
                    if h.nombre in HABILIDADES_HUIDA and h.estado == "LISTA"), default=0)

    @staticmethod
    def _apuntar(c, objetivo):
        """Fija el autoapuntado en 'objetivo' para disparar (antes solo se fijaba al llegar al
        alcance del arma: un bot cuerpo a cuerpo no usaba sus habilidades a distancia hasta estar
        pegado). True si queda apuntado."""
        if c.objetivo_apuntado is not objetivo:
            c.apuntar(objetivo)
        return c.objetivo_apuntado is objetivo

    def _reserva_cerca(self, c, d):
        """Con arma cuerpo a cuerpo y aun lejos: energia que guarda para sus habilidades de cerca
        (Aura, Burst, Onda Sonora) en vez de gastarla toda en disparos al acercarse."""
        arma = c.herramienta
        if arma is None or hasattr(arma, "iniciar_carga") or d <= RANGO_ONDA:
            return 0
        return max((h.obtener_costo_base(c) for h in c.habilidades
                    if h.nombre in HABILIDADES_CERCA and h.estado == "LISTA"), default=0)

    def _usar_habilidades(self, c, ctx, objetivo, d, herido):
        huida = self._reserva_huida(c)
        cerca = self._reserva_cerca(c, d)
        # en orden al azar: si no, la primera habilidad de la lista se gastaria siempre la energia
        for h in self.rng.sample(c.habilidades, len(c.habilidades)):
            n = h.nombre
            if h.estado == "LISTA" and n not in HABILIDADES_HUIDA and n != "Regeneración Inversa":
                reserva = huida + (cerca if n not in HABILIDADES_CERCA else 0)
                if reserva and c.energia - h.obtener_costo_base(c) < reserva:
                    continue                # guarda energia para escapar o para pelear de cerca
            if n in ("Invocar Conejos", "Invocar Lobos", "Sombra Araña"):
                # cazando solo si la presa huye (sus sombras la alcanzan); si no, gasta su energia
                # en el resto de habilidades
                caza_huidiza = n in INVOCACIONES and type(objetivo).__name__ in PRESAS_HUIDIZAS
                if h.estado == "LISTA" and (self.estado == DEFENDERSE or caza_huidiza):
                    c.pulsar_habilidad(h)
                    c.soltar_habilidad(h)
                continue
            # mientras carga (Arco o Carga de Fuego) no empieza otra carga, pero si usa lo demas
            if h.estado != "LISTA" or (self.carga is not None and n == "Carga de Fuego"):
                continue
            if n == "Carga de Fuego":
                if 150 <= d <= 500 and self._apuntar(c, objetivo):
                    c.pulsar_habilidad(h)
                    self.carga = (h, self.rng.uniform(*CARGA_FUEGO))
            elif n in ("Disparo Veloz", "Disparo Venenoso", "Cortar"):
                if d <= RANGO_DISPARO and self._apuntar(c, objetivo):
                    c.pulsar_habilidad(h)
            elif n == "Onda Sonora":
                if getattr(h, "cargable", False):          # Palabras Malditas
                    for clave in ("muere", "explota", "duerme", "no_te_muevas"):
                        if d <= 400 and c.elegir_palabra(clave):
                            break
                elif d <= RANGO_ONDA:
                    c.pulsar_habilidad(h)
            elif n == "Aura Electrica":
                if d <= RANGO_AURA:
                    c.pulsar_habilidad(h)
            elif n == "Burst de Fuerza":
                if d <= RANGO_BURST:
                    c.pulsar_habilidad(h)
            elif n == "Destello":
                if d > 300:
                    c.pulsar_habilidad(h)
            elif n == "Reforzamiento Mágico":
                if herido:
                    c.pulsar_habilidad(h)
                    c.soltar_habilidad(h)
            elif n == "Golpe de Suerte":
                c.pulsar_habilidad(h)
            elif n == "Regeneración Inversa":
                if c.vida < c.vida_max * 0.5 and d > 300:
                    c.pulsar_habilidad(h)

    def _ordenar_sombras(self, c, ctx):
        """Sombras como los anillos: atacan a quien ataca a su dueno o a ellas."""
        objetivo = self._agresor_valido(c)
        if objetivo is None and self.estado == CAZAR and self.presa is not None and self.presa.vivo:
            objetivo = self.presa               # sus sombras cazan con el
        for h in c.fuentes_criaturas():
            for cr in getattr(h, "criaturas", ()):
                previa = self.vida_criaturas.get(id(cr), cr.vida)
                self.vida_criaturas[id(cr)] = cr.vida
                if objetivo is None and cr.vida < previa:
                    cerca = [a for a in self._animales_cerca(c, ctx, 220) if (a.posicion - cr.posicion).length() < 120]
                    if cerca:
                        objetivo = min(cerca, key=lambda a: (a.posicion - cr.posicion).length())
        if objetivo is None:
            return
        for h in c.habilidades:
            if hasattr(h, "ordenar") and h.estado == "INVOCADO":
                h.modo_combate = True
                h.ordenar(pygame.Vector2(objetivo.posicion), c, [objetivo])
                h.modo_combate = False

    # ------------------------------------------------------------ cada fotograma
    def fotograma(self, c, ctx, dt):
        """Seguir la ruta, soltar las cargas a tiempo, terminar de curarse y regenerarse fuera de
        pelea. Se llama en cada fotograma (pensar es mas espaciado)."""
        self.nav.actualizar(c, dt, ctx.salir_a_hueco)
        if self.carga is not None:
            que, falta = self.carga
            falta -= dt
            if falta <= 0:
                if que == "arco":
                    c.soltar_ataque()
                else:
                    c.soltar_habilidad(que)
                self.carga = None
            else:
                self.carga = (que, falta)
        for h in c.habilidades:
            if h.nombre == "Regeneración Inversa" and getattr(h, "canalizando", False) and \
                    (c.vida >= c.vida_max * UMBRAL_CURADO or self.estado in (CAZAR, DEFENDERSE)):
                c.soltar_habilidad(h)
        if self.estado == CAZAR:
            self.t_caza += dt
        marca = (c.nivel, c.xp)
        self.t_sin_xp = 0.0 if marca != self._xp_previa else self.t_sin_xp + dt
        self._xp_previa = marca
        for k in list(self.ignoradas):
            self.ignoradas[k] -= dt
            if self.ignoradas[k] <= 0:
                del self.ignoradas[k]
        self.t_sin_pelea += dt
        if self.t_sin_pelea >= FUERA_DE_PELEA_TRAS and c.vida > 0:
            regenerar_fuera_de_pelea(c, dt)

    # ------------------------------------------------------------ puntos de mejora
    def _gastar_puntos(self, c):
        """Reparte los puntos con su estilo; en el nivel 20 elige su unica potenciada."""
        pesos = ESTILOS[self.estilo]
        intentos, maximo = 0, c.puntos_mejora * 4 + 20
        while c.puntos_mejora > 0 and intentos < maximo:
            intentos += 1
            destino = self.rng.choices(tuple(pesos), weights=tuple(pesos.values()))[0]
            if destino == "habilidad":
                opciones = [h for h in c.habilidades if h.nivel < h.nivel_max and c.puntos_mejora >= h.costo_mejora]
                if opciones:
                    h = self.rng.choice(opciones)
                    costo = h.costo_mejora
                    if h.subir_nivel():
                        c.puntos_mejora -= costo
            elif destino == "arma":
                gastado = 0
                while gastado < PUNTOS_ARMA_POR_ELECCION and c.mejorar_herramienta():
                    gastado += c.herramienta.costo_mejora
            else:
                c.subir_stat(destino)
        if c.nivel >= NIVEL_POTENCIADA and not self.potenciada_elegida:
            self.potenciada_elegida = True
            con_potenciada = [h for h in c.habilidades if getattr(h, "tiene_potenciada", False)]
            if con_potenciada:
                c.potenciar_habilidad(self.rng.choice(con_potenciada).nombre)


def puede_atacar_a_distancia(c):
    """Lleva el Arco o alguna habilidad que dana desde lejos."""
    if c.herramienta is not None and hasattr(c.herramienta, "iniciar_carga"):
        return True
    return any(h.nombre in HABILIDADES_A_DISTANCIA or h.nombre in INVOCACIONES for h in c.habilidades)


def regenerar_fuera_de_pelea(c, dt):
    """NPC fuera de pelea: recupera REGEN_VIDA_FUERA de su vida maxima por segundo y la energia y
    los escudos REGEN_EXTRA_FUERA veces mas rapido (lo normal ya lo hace su turno)."""
    # se acumula y se cura de 0.1 en 0.1 (curar redondea a centesimas: por fotograma se inflaria)
    c._regen_fuera = getattr(c, "_regen_fuera", 0.0) + c.vida_max * REGEN_VIDA_FUERA * dt
    if c._regen_fuera >= 0.1:
        c.curar(c._regen_fuera)
        c._regen_fuera = 0.0
    extra = dt * (REGEN_EXTRA_FUERA - 1)
    if extra > 0:
        c.actualizar_regeneracion(extra)
        c.actualizar_regeneracion_escudo(extra)
        c.actualizar_regeneracion_escudo_magico(extra)
