"""Fauna y monstruos del Mapa Elfico (Notas futuras, 09/12/2026; ver terreno/mapa_elfico.py).

Cada criatura vive en su zona (zona_hogar) y no sale de ella: se la devuelve al borde cada
fotograma que esta cerca de la camara (lejos no se mueve). Ningun monstruo cruza el muro del
Bosque Oscuro, ni por su hueco.

- Centro: conejo, venado, jabali, zorro, oso, cocodrilo y lobos de manada; luciernagas de dia y de
  noche (sin mariposas), pajaros, peces y ranas. Monstruos: rana venenosa, armadillo y los cuatro
  espiritus elementales.
- Este: conejo, zorro, lobo de manada y lobo solitario blancos (solo cambia el color), venado y
  oso blanco; pajaros blancos y oscuros; ni mariposas ni luciernagas. Monstruos: grupos de ogros,
  tigre blanco y minotauro.
- Oeste (Bosque Oscuro): sin animales. Goblins (tres campamentos), ogros, tigre blanco, minotauro,
  demonio bajo, plantas carnivoras y devoradoras, EverTree, hongos, slime umbrio, espiritu maligno
  y esqueleto. Para sus criaturas siempre es de noche: los nocturnos estan siempre y los hongos
  tienen siempre su fuerza de noche.
Todas aparecen desde el principio (nivel NIVEL_ELFICO, sin mirar el nivel del mundo). Cuantos
animales hay: los del mapa principal por superficie de su zona.
"""
import random

import pygame

from juego.criaturas import fauna as F
from juego.criaturas import monstruos as M
from juego.criaturas.fauna import SistemaFauna
from juego.nucleo.limite_mundo import BORDE_LIBRE
from juego.terreno.mapa_elfico import OESTE, MEDIO, ESTE, NIVEL_ELFICO

AREA_PRINCIPAL = 17700.0 ** 2
# Animales: zonas donde viven y cuantos hay en el mapa principal (se reparten por superficie)
ANIMALES = {"Venado": ((MEDIO, ESTE), F.VENADO_MAX), "Jabali": ((MEDIO,), F.JABALI_MAX),
            "Zorro": ((MEDIO, ESTE), F.ZORRO_MAX), "Manada": ((MEDIO, ESTE), F.LOBO_MANADAS),
            "LoboSolitario": ((ESTE,), F.LOBO_SOL_CANTIDAD)}
MINIMO_POR_ZONA = {"LoboSolitario": 2}
MADRIGUERAS = (6, 8)
# Variantes blancas del este (solo el color)
BLANCOS = {"ConejoSalvaje": (236, 236, 240), "Zorro": (242, 242, 246), "Lobo": (222, 226, 234),
           "LoboSolitario": (212, 216, 226)}
BLANCO_ALFA = (248, 248, 252)
PAJAROS_ESTE = ((236, 236, 240), (30, 30, 36))
# Monstruos: cuantos hay en cada zona
MONSTRUOS = {
    M.RanaVenenosa: {MEDIO: 12}, M.Armadillo: {MEDIO: 10},
    M.EspirituFuego: {MEDIO: 1}, M.EspirituViento: {MEDIO: 1}, M.EspirituAgua: {MEDIO: 1}, M.EspirituTierra: {MEDIO: 1},
    M.TigreBlanco: {ESTE: 2, OESTE: 2}, M.Minotauro: {ESTE: 2, OESTE: 2},
    M.DemonioBajo: {OESTE: 2}, M.PlantaCarnivora: {OESTE: 12}, M.EverTree: {OESTE: 60},
    M.SlimeUmbrio: {OESTE: 14}, M.EspirituMaligno: {OESTE: 10}, M.Esqueleto: {OESTE: 12},
}
NOCTURNOS = (M.SlimeUmbrio, M.EspirituMaligno, M.Esqueleto)
GRUPOS_OGROS = {ESTE: 2, OESTE: 2}
CABANAS_POR_CAMPAMENTO = 2
COLONIAS_INFECTADAS, COLONIAS_DECORATIVAS = 6, 4
PROB_DEVORADORA = 0.5           # la mitad de las plantas carnivoras ya son devoradoras
REAPARICION_NOCTURNOS = 90.0    # s: en el Bosque Oscuro no amanece, asi que vuelven solos


class SistemaFaunaElfica(SistemaFauna):
    def __init__(self, limite, mapa):
        self.mapa = mapa
        self.geo = mapa.geo
        self._zona = None               # zona en la que aparece lo que se crea ahora
        self._colas = {}
        for especie, (zonas, principal) in ANIMALES.items():
            cola = []
            for z in zonas:
                n = max(MINIMO_POR_ZONA.get(especie, 1), round(principal * self.geo.area(z) / AREA_PRINCIPAL))
                cola += [z] * n
            self._colas[especie] = cola
        self.VENADOS, self.JABALIES = len(self._colas["Venado"]), len(self._colas["Jabali"])
        self.ZORROS, self.MANADAS = len(self._colas["Zorro"]), len(self._colas["Manada"])
        self.LOBOS_SOLITARIOS = len(self._colas["LoboSolitario"])
        self.MADRIGUERAS = MADRIGUERAS
        super().__init__(limite, mapa.vegetacion, mapa.charcos, mapa.rocas + mapa.estructuras, nivel_mundo=None)
        # osos blancos en las cuevas del este
        este = set(id(r) for r in mapa.cuevas[ESTE])
        self.osos = [o.renacer(F.OsoBlanco) if id(o.roca) in este else o for o in self.osos]
        for o in self.osos:
            o.zona_hogar = ESTE if id(o.roca) in este else MEDIO
        # pajaros: ninguno en el Bosque Oscuro; en el este, blancos y oscuros
        self.pajaros = [p for p in self.pajaros if self.geo.zona_de(p.arbol.centro) != OESTE]
        for p in self.pajaros:
            if self.geo.zona_de(p.arbol.centro) == ESTE:
                p.color = random.choice(PAJAROS_ESTE)
        self.monstruos.subir_nivel(NIVEL_ELFICO)

    def crear_monstruos(self):
        return SistemaMonstruosElficos(self)

    # ---- Zonas
    def _siguiente_zona(self, especie):
        cola = self._colas.get(especie)
        if cola:
            return cola.pop(0)
        zonas = ANIMALES[especie][0] if especie in ANIMALES else (MEDIO, ESTE)
        return random.choices(zonas, [self.geo.area(z) for z in zonas])[0]

    def _crear(self, especie, crear, *args):
        self._zona = self._siguiente_zona(especie)
        try:
            animal = crear(*args)
        finally:
            zona, self._zona = self._zona, None
        animal.zona_hogar = zona
        return animal

    def _punto_mundo(self, evitar=None):
        zona = self._zona or random.choices((MEDIO, ESTE), (self.geo.area(MEDIO), self.geo.area(ESTE)))[0]
        p = None
        for _ in range(40):
            p = self.geo.punto(zona, random, BORDE_LIBRE)
            if any(c.contiene(p) for c in self.charcos) or not self.mapa.libre(p, 30):
                continue
            if evitar is not None and evitar.collidepoint(p.x, p.y):
                continue
            return p
        return p

    def _centro_manada(self, evitar=None, lejos_de=None):
        if self._zona is None and lejos_de is not None:          # la manada repuebla en su zona
            self._zona = self.geo.zona_de(lejos_de)
            try:
                return self._centro_manada(evitar, lejos_de)
            finally:
                self._zona = None
        centro = None
        for _ in range(15):
            centro = self._punto_mundo(evitar)
            if lejos_de is not None and (centro - lejos_de).length() < F.MANADA_DIST_NUEVA:
                continue
            break
        return centro

    def _nuevo_venado(self):
        return self._crear("Venado", super()._nuevo_venado)

    def _nuevo_jabali(self):
        return self._crear("Jabali", super()._nuevo_jabali)

    def _nuevo_zorro(self, evitar=None):
        return self._crear("Zorro", super()._nuevo_zorro, evitar)

    def _nuevo_lobo_solitario(self, evitar=None):
        return self._crear("LoboSolitario", super()._nuevo_lobo_solitario, evitar)

    def _crear_manadas(self, evitar=None):
        for _ in range(self.n_manadas):
            self._zona = self._siguiente_zona("Manada")
            try:
                manada = F.Manada(self._centro_manada(evitar))
            finally:
                zona, self._zona = self._zona, None
            for lobo in manada.lobos:
                lobo.zona_hogar = zona
            self.manadas.append(manada)

    def _crear_cocodrilos(self):
        """Solo en los lagos profundos del centro (en el rio no)."""
        for c in self.charcos:
            if getattr(c, "es_lago_profundo", False) and not getattr(c, "es_rio", False):
                self.cocodrilos.extend(F.Cocodrilo(c) for _ in range(F.COCODRILO_POR_LAGO))

    def luciernagas_ahora(self):
        return True                     # en el centro, luciernagas de dia y de noche

    def _punto_mariposa(self, zona):
        p = super()._punto_mariposa(zona)
        return None if p is None or self.geo.zona_de(p) == ESTE else p

    # ---- Cada fotograma
    def actualizar(self, dt, jugador, vista, presas_hostiles=(), combatientes=()):
        super().actualizar(dt, jugador, vista, presas_hostiles, combatientes)
        for a in self.animales_con_vida(vista):
            self.en_su_zona(a)

    def en_su_zona(self, a):
        """Devuelve al borde de su zona a quien se sale (y pinta de blanco a los del este)."""
        zona = getattr(a, "zona_hogar", None)
        if zona is None:
            zona = a.zona_hogar = self.geo.zona_de(a.posicion)
        margen = getattr(a, "radio", 10) + 10
        if not self.geo.dentro(zona, a.posicion, margen):
            a.posicion.update(self.geo.acotar(zona, a.posicion, margen))
            if getattr(a, "_pos_frenado", None) is not None:
                a._pos_frenado = pygame.Vector2(a.posicion)
        if zona == ESTE:
            nombre = type(a).__name__
            blanco = BLANCO_ALFA if getattr(a, "es_alfa", False) else BLANCOS.get(nombre)
            if blanco is not None and a.color != blanco:
                a.color = blanco


class SistemaMonstruosElficos(M.SistemaMonstruos):
    """Monstruos por zonas, todos desde el principio y sin cambio de dia y noche."""

    def __init__(self, fauna):
        super().__init__(fauna)
        self.geo = fauna.geo
        self.especies = tuple(c for c in MONSTRUOS if c not in NOCTURNOS)
        self.nocturnos = NOCTURNOS
        self.maximos = {c: sum(z.values()) for c, z in MONSTRUOS.items()}
        self.max_cabanas = CABANAS_POR_CAMPAMENTO * len(fauna.mapa.campamentos)
        self.max_grupos_ogros = sum(GRUPOS_OGROS.values())
        self.colonias_infectadas, self.colonias_decorativas = COLONIAS_INFECTADAS, COLONIAS_DECORATIVAS
        self.evolucionan_hongos = self.evolucionan_plantas = False
        self._zona = None
        self._t_nocturnos = 0.0

    def es_noche(self):
        return True                     # sus criaturas de noche solo viven en el Bosque Oscuro

    def tope(self, maximo):
        return maximo                   # poblacion fija (no cambia con la hora)

    def clase_hongo(self):
        """Colonias de Micelio y de Abominacion a partes iguales."""
        abominaciones = sum(c.clase is M.AbominacionFungica for c in self.colonias if c.hongos_vivos())
        micelios = sum(c.clase is M.MicelioInfectado for c in self.colonias if c.hongos_vivos())
        return M.AbominacionFungica if abominaciones < micelios else M.MicelioInfectado

    # ---- Zonas
    def _zona_para(self, clase):
        objetivo = MONSTRUOS.get(clase, {OESTE: 1})
        hay = {z: sum(type(m) is clase and getattr(m, "zona_hogar", None) == z for m in self.vivos) for z in objetivo}
        return max(objetivo, key=lambda z: (objetivo[z] - hay[z], objetivo[z]))

    def _aparecer(self, clase, evitar=None):
        zona = self._zona_para(clase)
        self._zona = self.fauna._zona = zona
        antes = len(self.vivos)
        try:
            if clase is M.PlantaCarnivora:
                arbusto = self.fauna.vegetacion.crear_carnivoro(evitar, dentro=lambda p: self.geo.dentro(zona, p, 80))
                if arbusto is not None:
                    self.vivos.append(M.PlantaCarnivora(arbusto, random.random() < PROB_DEVORADORA))
                ok = arbusto is not None
            else:
                ok = super()._aparecer(clase, evitar)
        finally:
            self._zona = self.fauna._zona = None
        for m in self.vivos[antes:]:
            m.zona_hogar = zona
        return ok

    def _punto_de_zona(self, zona, evitar=None, radio=25):
        z = self._zona or OESTE
        for _ in range(200):
            p = self.geo.punto(z, random, BORDE_LIBRE + radio)
            if (self.geo.dentro(z, p, radio + 40) and (evitar is None or not evitar.collidepoint(p))
                    and self._libre(p, radio)):
                return p
        return None

    def _punto_montana(self, evitar):
        return self._punto_de_zona(None, evitar, M.Armadillo.RADIO) or self.fauna._punto_mundo(evitar)

    def _lagos_centro(self):
        return [c for c in self.fauna.charcos if not getattr(c, "es_rio", False) and c.radio >= F.PEZ_MIN_RADIO_LAGO]

    def _nueva_rana(self, evitar):
        ocupados = [id(m.lago) for m in self.vivos if isinstance(m, M.RanaVenenosa)]
        lagos = [c for c in self._lagos_centro() if ocupados.count(id(c)) < M.RanaVenenosa.POR_LAGO]
        if not lagos:
            return None
        lago = random.choice(lagos)
        p = lago.centro + pygame.Vector2(lago.radio * 0.95, 0).rotate(random.uniform(0, 360))
        return None if evitar is not None and evitar.collidepoint(p) else M.RanaVenenosa(p.x, p.y, lago)

    def _nuevo_espiritu_agua(self, evitar):
        lagos = [c for c in self._lagos_centro() if evitar is None or not evitar.collidepoint(c.centro)]
        llanos = [c for c in lagos if not getattr(c, "es_lago_profundo", False)]
        if not (llanos or lagos):
            return None
        lago = random.choice(llanos or lagos)
        return M.EspirituAgua(lago.centro.x, lago.centro.y, lago)

    def _nueva_cabana(self, evitar=None, vieja=None):
        """En el campamento goblin con menos cabañas."""
        campamentos = self.fauna.mapa.campamentos
        cercano = lambda p: min(range(len(campamentos)), key=lambda i: (campamentos[i] - p).length_squared())
        cuenta = [0] * len(campamentos)
        for c in self.cabanas:
            if c is not vieja:
                cuenta[cercano(c.posicion)] += 1
        centro = campamentos[cuenta.index(min(cuenta))]
        p = pygame.Vector2(centro)
        for _ in range(60):
            q = centro + pygame.Vector2(random.uniform(60, 300), 0).rotate(random.uniform(0, 360))
            if self._libre(q, M.CabanaGoblin.RADIO + 10) and all((q - c.posicion).length() >= 170 for c in self.cabanas if c is not vieja):
                p = q
                break
        cabana = M.CabanaGoblin(p)
        if vieja is not None:
            self.cabanas.remove(vieja)
        self.cabanas.append(cabana)
        self.vivos += cabana.poblar(self.nivel)
        for g in cabana.goblins:
            g.zona_hogar = OESTE

    def _nuevo_grupo_ogros(self, evitar=None, viejo=None):
        hay = {z: sum(getattr(g, "zona_hogar", None) == z for g in self.ogros if g is not viejo) for z in GRUPOS_OGROS}
        zona = max(GRUPOS_OGROS, key=lambda z: GRUPOS_OGROS[z] - hay[z])
        self._zona = zona
        antes = set(id(g) for g in self.ogros)
        try:
            super()._nuevo_grupo_ogros(evitar, viejo)
        finally:
            self._zona = None
        for grupo in self.ogros:
            if id(grupo) not in antes:
                grupo.zona_hogar = zona
                for m in grupo.miembros:
                    m.zona_hogar = zona

    def _reaparecer(self, dt, zona):
        super()._reaparecer(dt, zona)
        self._t_nocturnos += dt
        if self._t_nocturnos >= REAPARICION_NOCTURNOS:
            self._t_nocturnos = 0.0
            for clase in self.nocturnos:
                if sum(type(m) is clase for m in self.vivos) < self.maximos[clase]:
                    self._aparecer(clase, zona)

    def actualizar(self, dt, jugador, zona, hostiles):
        super().actualizar(dt, jugador, zona, hostiles)
        for m in self.vivos:
            if m.vivo and zona.collidepoint(m.posicion):
                self.fauna.en_su_zona(m)
