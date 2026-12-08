"""
Gacha de Level_UP. Una tirada cuesta COSTO_TIRADA (15) monedas; desde NIVEL_POTENCIADAS (20) se
habilita el Gacha mejorado, que cuesta COSTO_TIRADA_MEJORADO (20). El premio se aplica al momento
(la ruleta del inventario solo lo muestra: cerrar el inventario o que te ataquen no hace perder nada).

Probabilidades (regla proporcional, ver probabilidades()):
- "Nada" vale siempre PROB_NADA (15 %) y da un Anillo roto (sin efecto; el vendedor lo compra
  por 10 monedas).
- Una categoria agotada (ya tienes todo lo que puede dar) vale PROB_AGOTADA (5 %) y tambien da un
  Anillo roto (antes devolvia 10 monedas).
- El resto se reparte entre las categorias con premios segun PESOS_BASE.
- Desde NIVEL_POTENCIADAS (20) aparece la Habilidad potenciada; con todas las habilidades
  normales conseguidas, ocupa el sitio de "Habilidad".
- Dentro de "Anillo" solo se sortean los anillos que aun pueden subir de nivel; la probabilidad
  de una rareza sin anillos disponibles pasa a las demas.
- Dentro de "Herramienta" se sortea primero la rareza (como los anillos) entre las armas que te
  faltan, pero la legendaria se queda siempre en su 1 %: si solo quedan legendarias, el resto da
  un Anillo roto.
- Dominio (Gacha azul, desde NIVEL_DOMINIOS): PROB_DOMINIO por tirada mientras no tengas uno, y seguro
  en la tirada GARANTIA_DOMINIO. Se puede rechazar (responder_dominio). Salen los de las potenciadas
  que tienes; Vacio infinito no pide nada, pero es 10 veces mas raro: si solo puede salir el, la
  probabilidad baja 10 veces y no hay garantia.
- Anillo Sol y Luna: PROB_SOL_LUNA por tirada desde el nivel 50, mientras no lo tengas.
- Garantia: la tirada GARANTIA_LEGENDARIO (90) sin legendario da el anillo legendario. Si sale
  antes (por suerte, en el Gacha o en el orbe del oso), la cuenta vuelve a 0.
"""
import math
import random
import pygame
from juego.equipo import talismanes as TL
from juego.equipo.dominio import DOMINIOS
from juego.equipo.herramientas import HERRAMIENTAS_DISPONIBLES

COSTO_TIRADA = 15                        # Gacha normal
COSTO_TIRADA_MEJORADO = 20               # Gacha mejorado (desde NIVEL_POTENCIADAS, con potenciadas)

HERRAMIENTA, HABILIDAD, ANILLO, TOTEM, POTENCIADA, NADA = ("herramienta", "habilidad", "anillo", "totem",
                                                           "potenciada", "nada")
CAMPAMENTO = "campamento"
DOMINIO = "dominio"
TRASCENDENTAL = "trascendental"
ROTO = "roto"                            # id del premio de "Nada" y de las categorias agotadas
# Peso de cada categoria cuando todavia tiene premios (se reparten lo que no es "Nada" ni agotado)
PESOS_BASE = {HERRAMIENTA: 22, HABILIDAD: 13, ANILLO: 41, TOTEM: 9, CAMPAMENTO: 6, POTENCIADA: 20}
PROB_NADA = 0.15                 # fija
PROB_AGOTADA = 0.05              # fija para cada categoria que ya no puede darte nada nuevo
NIVEL_POTENCIADAS = 20           # nivel del personaje que desbloquea las habilidades potenciadas
NIVEL_DOMINIOS = 50              # Gacha azul
PROB_DOMINIO = 0.005
GARANTIA_DOMINIO = 300
PROB_SOL_LUNA = 0.0005
GARANTIA_LEGENDARIO = 90         # tirada en la que el legendario sale seguro (si aun puede subir)
NOMBRE_CATEGORIA = {HERRAMIENTA: "Herramienta", HABILIDAD: "Habilidad", ANILLO: "Anillo",
                    TOTEM: "Tótem de vida", CAMPAMENTO: "Campamento rápido", POTENCIADA: "Potenciada",
                    DOMINIO: "Dominio", TRASCENDENTAL: "Sol y Luna", NADA: "Anillo roto"}

COLOR_HERRAMIENTA = (255, 200, 120)
COLOR_HABILIDAD = (130, 190, 255)
COLOR_POTENCIADA = (255, 120, 220)
COLOR_DOMINIO = (70, 150, 255)
COLOR_NADA = (120, 126, 140)


def _sortear(rng, tabla):
    r, acum = rng.random(), 0.0
    for clave, prob in tabla.items():
        acum += prob
        if r < acum:
            return clave
    return list(tabla)[-1]


# ---------------------------------------------------------------- Que queda por conseguir
def anillos_disponibles(jugador):
    """Anillos que todavia pueden subir de nivel o repararse (los que estan al maximo y sin gastar
    salen del sorteo)."""
    col = jugador.talismanes
    return [a for a, d in TL.ANILLOS.items() if d["rareza"] in TL.PROB_RAREZA and not d.get("solo_botin")
            and col.puede_mejorar(a)]


def potenciadas_disponibles(jugador):
    """Habilidades de tu coleccion con version potenciada disenada y aun no desbloqueada."""
    return [h.nombre for h in jugador.coleccion_habilidades
            if h.tiene_potenciada and h.nombre not in jugador.habilidades_potenciadas]


def armas_disponibles(jugador):
    """Las armas que te faltan y las legendarias que tienes y pueden subir de nivel o repararse."""
    tuyas = ((n, jugador.buscar_herramienta(n)) for n, c in HERRAMIENTAS_DISPONIBLES.items() if c.rareza == TL.LEGENDARIO)
    return jugador.herramientas_faltantes() + [n for n, h in tuyas if h and (h.roto or h.nivel < h.nivel_max)]


def gacha_azul(jugador):
    return jugador.nivel >= NIVEL_DOMINIOS


def dominios_disponibles(jugador):
    """Dominios que pueden tocarle (ninguno si ya tiene uno)."""
    if not gacha_azul(jugador) or jugador.dominio is not None:
        return []
    return [n for n, c in DOMINIOS.items() if c.REQUISITO is None or c.REQUISITO in jugador.habilidades_potenciadas]


def garantia_dominio_activa(jugador):
    return any(DOMINIOS[n].REQUISITO is not None for n in dominios_disponibles(jugador))


def probabilidad_dominio(jugador):
    if garantia_dominio_activa(jugador):
        return PROB_DOMINIO
    raros = [DOMINIOS[n].PESO for n in dominios_disponibles(jugador)]
    return PROB_DOMINIO * sum(raros) / max(c.PESO for c in DOMINIOS.values())


def probabilidad_sol_luna(jugador):
    return PROB_SOL_LUNA if gacha_azul(jugador) and TL.SOL_LUNA not in jugador.talismanes.anillos else 0.0


def responder_dominio(jugador, acepta):
    """Se queda el dominio que le ofrecio el Gacha o lo rechaza y puede seguir tirando."""
    nombre, jugador.dominio_ofrecido = jugador.dominio_ofrecido, None
    if acepta:
        jugador.recibir_dominio(DOMINIOS[nombre]())


def categorias_activas(jugador):
    """Categorias que existen para este jugador. Desde NIVEL_POTENCIADAS aparece la potenciada;
    si ademas ya tiene todas las habilidades normales, la potenciada ocupa su sitio."""
    cats = [HERRAMIENTA, HABILIDAD, ANILLO, TOTEM, CAMPAMENTO]
    if gacha_mejorado(jugador):
        if not jugador.habilidades_faltantes():
            cats[cats.index(HABILIDAD)] = POTENCIADA
        else:
            cats.append(POTENCIADA)
    return cats


def categoria_agotada(jugador, cat):
    if cat == HERRAMIENTA:
        return not armas_disponibles(jugador)
    if cat == HABILIDAD:
        return not jugador.habilidades_faltantes()
    if cat == ANILLO:
        return not anillos_disponibles(jugador)
    if cat == TOTEM:
        return jugador.talismanes.totems >= TL.TOTEM_MAX
    if cat == CAMPAMENTO:
        return jugador.talismanes.campamentos >= TL.CAMPAMENTO_MAX
    if cat == POTENCIADA:
        return not potenciadas_disponibles(jugador)
    return False


def probabilidades(jugador):
    """{categoria: probabilidad} para la proxima tirada (suma 1). "Nada" fija, agotadas fijas
    y el resto repartido en proporcion a PESOS_BASE."""
    cats = categorias_activas(jugador)
    agotadas = [c for c in cats if categoria_agotada(jugador, c)]
    libres = [c for c in cats if c not in agotadas]
    raros = {DOMINIO: probabilidad_dominio(jugador), TRASCENDENTAL: probabilidad_sol_luna(jugador)}
    raros = {c: p for c, p in raros.items() if p}
    posible = 1.0 - PROB_NADA - sum(raros.values())
    resto = posible - PROB_AGOTADA * len(agotadas)
    prob = {}
    if libres:
        total = sum(PESOS_BASE[c] for c in libres)
        for c in cats:
            prob[c] = PROB_AGOTADA if c in agotadas else resto * PESOS_BASE[c] / total
    else:                                  # todo conseguido: lo que no es "Nada" se reparte igual
        for c in cats:
            prob[c] = posible / len(cats)
    prob.update(raros)
    prob[NADA] = PROB_NADA
    return prob


def probabilidades_rareza(jugador):
    """Probabilidad de cada rareza dentro de "Anillo", solo entre rarezas con anillos disponibles."""
    disp = anillos_disponibles(jugador)
    rarezas = {r: p for r, p in TL.PROB_RAREZA.items() if any(TL.ANILLOS[a]["rareza"] == r for a in disp)}
    total = sum(rarezas.values())
    return {r: p / total for r, p in rarezas.items()} if total else {}


def probabilidades_rareza_arma(jugador):
    """Probabilidad de cada rareza dentro de "Herramienta", entre las armas disponibles. La
    legendaria es fija; lo que no se puede repartir entre las demas es NADA (Anillo roto)."""
    rarezas = {HERRAMIENTAS_DISPONIBLES[n].rareza for n in armas_disponibles(jugador)}
    prob = {r: p for r, p in TL.PROB_RAREZA.items() if r in rarezas}
    legendaria = prob.pop(TL.LEGENDARIO, 0.0)
    total = sum(prob.values())
    prob = {r: p / total * (1.0 - legendaria) for r, p in prob.items()}
    if legendaria:
        prob[TL.LEGENDARIO] = legendaria
        if not total:
            prob[NADA] = 1.0 - legendaria
    return prob


def gacha_mejorado(jugador):
    """True desde NIVEL_POTENCIADAS: Gacha mejorado (con habilidades potenciadas, otro coste)."""
    return jugador.nivel >= NIVEL_POTENCIADAS


def costo_tirada(jugador):
    return COSTO_TIRADA_MEJORADO if gacha_mejorado(jugador) else COSTO_TIRADA


def legendario_disponible(jugador):
    return any(TL.ANILLOS[a]["rareza"] == TL.LEGENDARIO for a in anillos_disponibles(jugador))


def tiradas_para_garantia(jugador):
    """Tiradas que faltan para el legendario garantizado (contando la que lo da)."""
    return max(1, GARANTIA_LEGENDARIO - jugador.tiradas_sin_legendario)


# ---------------------------------------------------------------- Premios
def _nuevo_resultado(categoria):
    return {"categoria": categoria, "id": None, "texto": "", "color": COLOR_NADA, "rareza": None,
            "agotada": False, "garantia": False}


def _dar_anillo(jugador, rng, res, rareza=None):
    """Sortea la rareza (o usa la dada) y un anillo disponible de esa rareza y se lo da."""
    disp = anillos_disponibles(jugador)
    if rareza is None:
        rareza = _sortear(rng, probabilidades_rareza(jugador))
    _entregar_anillo(jugador, rng.choice([a for a in disp if TL.ANILLOS[a]["rareza"] == rareza]), res)


def _entregar_anillo(jugador, id_anillo, res):
    rareza = TL.ANILLOS[id_anillo]["rareza"]
    roto = jugador.talismanes.esta_roto(id_anillo)
    resultado = jugador.talismanes.agregar_anillo(id_anillo)
    nombre = TL.ANILLOS[id_anillo]["nombre"]
    res.update(categoria=ANILLO, id=id_anillo, rareza=rareza, color=TL.COLOR_RAREZA[rareza])
    nivel = jugador.talismanes.anillos[id_anillo]
    if resultado == "nuevo":
        res["texto"] = f"{nombre} ({TL.NOMBRE_RAREZA[rareza]}) nuevo"
    elif resultado == "reparado":
        res["texto"] = f"{nombre} reparado (Nv {nivel})"
    else:
        res["texto"] = f"{nombre} sube a Nv {nivel}" + (" y se repara" if roto else "")
    if rareza == TL.LEGENDARIO:
        jugador.tiradas_sin_legendario = 0        # la garantia vuelve a empezar
    jugador.recalcular_talismanes()               # por si ese anillo estaba equipado


def _ofrecer_dominio(jugador, rng, res):
    nombres = dominios_disponibles(jugador)
    nombre = rng.choices(nombres, weights=[DOMINIOS[n].PESO for n in nombres])[0]
    jugador.dominio_ofrecido = nombre
    jugador.tiradas_sin_dominio = 0
    res.update(categoria=DOMINIO, id=nombre, color=COLOR_DOMINIO, texto=f"Expansión de dominio: {nombre}")


def _dar_roto(jugador, res, texto=None):
    """Anillo roto: el premio de "Nada" y de lo que ya tienes al maximo (sustituye a la devolucion)."""
    jugador.talismanes.agregar_roto()
    aviso = f"Anillo roto (x{jugador.talismanes.anillos_rotos})"
    res.update(categoria=NADA, id=ROTO, color=TL.COLOR_ROTO, texto=f"{texto} · {aviso}" if texto else aviso)


def _agotada(jugador, res, texto):
    _dar_roto(jugador, res, texto)
    res["agotada"] = True


def tirar_anillo(jugador, rng=random):
    """Ruleta gratis solo de anillos (orbe Gacha de la cueva del oso). Solo sortea anillos que
    aun pueden subir; si todos estan al maximo da un Anillo roto. No cuenta para la garantia,
    pero si da el legendario la reinicia."""
    res = _nuevo_resultado(ANILLO)
    res["solo_anillos"] = True
    if anillos_disponibles(jugador):
        _dar_anillo(jugador, rng, res)
    else:
        _agotada(jugador, res, "Todos los anillos al máximo")
    return res


def tirar(jugador, rng=random):
    """Hace una tirada. Devuelve None si no hay monedas suficientes; si no, el premio:
    {categoria, id, texto, color, rareza, agotada, garantia} (ya aplicado al jugador)."""
    costo = costo_tirada(jugador)
    if jugador.monedas < costo or jugador.dominio_ofrecido:     # antes decide si lo quieres
        return None
    jugador.monedas -= costo
    if garantia_dominio_activa(jugador):
        jugador.tiradas_sin_dominio += 1
        if jugador.tiradas_sin_dominio >= GARANTIA_DOMINIO:
            res = _nuevo_resultado(DOMINIO)
            _ofrecer_dominio(jugador, rng, res)
            return res
    jugador.tiradas_sin_legendario += 1
    if jugador.tiradas_sin_legendario >= GARANTIA_LEGENDARIO and legendario_disponible(jugador):
        res = _nuevo_resultado(ANILLO)
        _dar_anillo(jugador, rng, res, TL.LEGENDARIO)
        res["garantia"] = True
        res["texto"] += " (garantizado)"
        return res

    categoria = _sortear(rng, probabilidades(jugador))
    res = _nuevo_resultado(categoria)
    if categoria == NADA:
        _dar_roto(jugador, res)
    elif categoria == DOMINIO:
        _ofrecer_dominio(jugador, rng, res)
    elif categoria == TRASCENDENTAL:
        _entregar_anillo(jugador, TL.SOL_LUNA, res)
    elif categoria_agotada(jugador, categoria):
        textos = {HERRAMIENTA: "Todas las herramientas conseguidas",
                  HABILIDAD: "Ya tienes todas las habilidades",
                  ANILLO: "Todos los anillos al máximo",
                  TOTEM: f"Tótem de vida (ya tienes {TL.TOTEM_MAX})",
                  CAMPAMENTO: f"Campamento rápido (ya tienes {TL.CAMPAMENTO_MAX})",
                  POTENCIADA: "Ya tienes todas las potenciadas disponibles"}
        _agotada(jugador, res, textos[categoria])
    elif categoria == HERRAMIENTA:
        rareza = _sortear(rng, probabilidades_rareza_arma(jugador))
        if rareza == NADA:
            _dar_roto(jugador, res)
        else:
            nombre = rng.choice([n for n in armas_disponibles(jugador)
                                 if HERRAMIENTAS_DISPONIBLES[n].rareza == rareza])
            texto = f"Herramienta nueva: {nombre} ({TL.NOMBRE_RAREZA[rareza]})"
            if jugador.agregar_herramienta(nombre) is None:         # legendaria repetida
                arma = jugador.buscar_herramienta(nombre)
                texto = f"{arma.nombre} se repara" if arma.roto else arma.nombre
                if arma.subir_nivel():
                    texto += f" · Nv {arma.nivel}"
            res.update(id=nombre, rareza=rareza, color=TL.COLOR_RAREZA[rareza], texto=texto)
    elif categoria == HABILIDAD:
        nombre = rng.choice(jugador.habilidades_faltantes())
        jugador.agregar_habilidad(nombre)
        res.update(id=nombre, texto=f"Habilidad nueva: {nombre}", color=COLOR_HABILIDAD)
    elif categoria == ANILLO:
        _dar_anillo(jugador, rng, res)
    elif categoria == TOTEM:
        jugador.talismanes.agregar_totem()
        res.update(id=TL.TOTEM, color=TL.COLOR_TOTEM, texto=f"Tótem de vida (x{jugador.talismanes.totems})")
    elif categoria == CAMPAMENTO:
        jugador.talismanes.agregar_campamento()
        res.update(color=TL.COLOR_CAMPAMENTO,
                   texto=f"Campamento rápido (x{jugador.talismanes.campamentos}) · [G] para montarlo")
    elif categoria == POTENCIADA:
        nombre = rng.choice(potenciadas_disponibles(jugador))
        jugador.potenciar_habilidad(nombre)
        hab = next(h for h in jugador.coleccion_habilidades if h.nombre == nombre)
        aviso = "" if hab.potenciada_activa else f" (súbela al Nv {hab._nivel_max_base} para usarla)"
        res.update(id=nombre, texto=f"Potenciada: {hab.POTENCIADA['nombre']} ({nombre}){aviso}", color=COLOR_POTENCIADA)

    return res


# ---------------------------------------------------------------- Ruleta (animación)
DURACION_RULETA = 2.6          # s que gira la ruleta hasta pararse en el premio
ANCHO_CASILLA = 96
CASILLAS_ANTES = 38            # casillas de relleno antes del premio (lo que "gira")


# Proporcion de las casillas de relleno (solo visual): la de un personaje que empieza
_PESO_VISUAL = {c: PESOS_BASE[c] for c in (HERRAMIENTA, HABILIDAD, ANILLO, TOTEM, CAMPAMENTO)}
PROB_VISUAL = {c: (1.0 - PROB_NADA) * p / sum(_PESO_VISUAL.values()) for c, p in _PESO_VISUAL.items()}
PROB_VISUAL[NADA] = PROB_NADA


def casilla_aleatoria(rng=random, solo_anillos=False):
    """Casilla de relleno para la ruleta (solo visual), con la misma proporción que el Gacha
    (o solo anillos, para la ruleta del orbe Gacha)."""
    cat = ANILLO if solo_anillos else _sortear(rng, PROB_VISUAL)
    if cat == ANILLO:
        rareza = _sortear(rng, TL.PROB_RAREZA)
        return {"categoria": cat, "id": rng.choice(TL.anillos_de_rareza(rareza)), "rareza": rareza,
                "color": TL.COLOR_RAREZA[rareza]}
    if cat == TOTEM:
        return {"categoria": cat, "id": TL.TOTEM, "rareza": None, "color": TL.COLOR_TOTEM}
    color = {HERRAMIENTA: COLOR_HERRAMIENTA, HABILIDAD: COLOR_HABILIDAD, CAMPAMENTO: TL.COLOR_CAMPAMENTO,
             NADA: TL.COLOR_ROTO}[cat]
    return {"categoria": cat, "id": ROTO if cat == NADA else None, "rareza": None, "color": color}


def nueva_ruleta(resultado, tiempo, rng=random, solo_anillos=False):
    """Tira de casillas que termina en el premio, y el momento en que empieza a girar."""
    casillas = [casilla_aleatoria(rng, solo_anillos) for _ in range(CASILLAS_ANTES)]
    casillas.append(resultado)
    casillas += [casilla_aleatoria(rng, solo_anillos) for _ in range(4)]
    return {"casillas": casillas, "t0": tiempo, "indice": CASILLAS_ANTES, "resultado": resultado,
            "desfase": rng.uniform(-0.3, 0.3)}


def progreso_ruleta(ruleta, tiempo):
    """0 -> 1 con frenado suave (ease-out cúbico)."""
    t = max(0.0, min(1.0, (tiempo - ruleta["t0"]) / DURACION_RULETA))
    return 1 - (1 - t) ** 3


def ruleta_girando(ruleta, tiempo):
    return ruleta is not None and tiempo - ruleta["t0"] < DURACION_RULETA


def dibujar_icono(pantalla, casilla, centro, radio, tiempo=0.0):
    """Icono de una casilla: anillo, tótem, herramienta, habilidad o nada."""
    cat = casilla["categoria"]
    cx, cy = centro
    if cat == ANILLO:
        TL.dibujar_anillo(pantalla, centro, radio, casilla["id"], tiempo)
    elif cat == TOTEM:
        TL.dibujar_totem(pantalla, centro, radio)
    elif cat == CAMPAMENTO:
        TL.dibujar_campamento(pantalla, centro, radio)
    elif cat == DOMINIO:
        pygame.draw.circle(pantalla, (14, 30, 80), centro, radio)
        pygame.draw.circle(pantalla, COLOR_DOMINIO, centro, radio, 3)
        pygame.draw.circle(pantalla, (200, 230, 255), centro, int(radio * (0.35 + 0.1 * math.sin(tiempo * 5))))
    elif casilla.get("id") == ROTO:
        TL.dibujar_anillo_roto(pantalla, centro, radio)
    elif cat == HERRAMIENTA:
        # espada en diagonal
        hoja_a = (cx - radio * 0.7, cy + radio * 0.7)
        hoja_b = (cx + radio * 0.8, cy - radio * 0.8)
        pygame.draw.line(pantalla, (225, 230, 240), hoja_a, hoja_b, max(3, radio // 5))
        pygame.draw.line(pantalla, COLOR_HERRAMIENTA, (cx - radio * 0.55, cy + radio * 0.15),
                         (cx - radio * 0.15, cy + radio * 0.55), max(3, radio // 5))
        pygame.draw.circle(pantalla, COLOR_HERRAMIENTA, (int(cx - radio * 0.75), int(cy + radio * 0.75)), max(3, radio // 5))
    elif cat in (HABILIDAD, POTENCIADA):
        # rombo mágico con brillo (rosa si es potenciada)
        color = COLOR_POTENCIADA if cat == POTENCIADA else COLOR_HABILIDAD
        pts = [(cx, cy - radio), (cx + radio * 0.8, cy), (cx, cy + radio), (cx - radio * 0.8, cy)]
        pygame.draw.polygon(pantalla, (40, 70, 130) if cat == HABILIDAD else (110, 40, 100), pts)
        pygame.draw.polygon(pantalla, color, pts, 3)
        pulso = 0.5 + 0.5 * math.sin(tiempo * 5)
        pygame.draw.circle(pantalla, (200, 230, 255), (cx, cy), int(radio * (0.25 + 0.1 * pulso)))
    else:
        pygame.draw.circle(pantalla, (60, 64, 76), centro, radio, 3)
        d = int(radio * 0.5)
        pygame.draw.line(pantalla, COLOR_NADA, (cx - d, cy - d), (cx + d, cy + d), 3)
        pygame.draw.line(pantalla, COLOR_NADA, (cx - d, cy + d), (cx + d, cy - d), 3)


# ---------------------------------------------------------------- Ruleta del orbe Gacha (sobre el mundo)
DURACION_RESULTADO_MUNDO = 2.5   # s que se ve el premio tras pararse la ruleta
ANCHO_RULETA_MUNDO = 560


def ruleta_mundo_terminada(ruleta, tiempo):
    return tiempo - ruleta["t0"] >= DURACION_RULETA + DURACION_RESULTADO_MUNDO


def dibujar_ruleta_mundo(pantalla, area, ruleta, tiempo, fuentes):
    """Ventana pequeña arriba del mundo con la ruleta de anillos del orbe Gacha. No bloquea:
    el juego sigue y el premio ya está aplicado."""
    ancho = min(ANCHO_RULETA_MUNDO, area.width - 40)
    caja = pygame.Rect(0, 0, ancho, 168)
    caja.midtop = (area.centerx, area.y + 112)
    fondo = pygame.Surface(caja.size, pygame.SRCALPHA)
    pygame.draw.rect(fondo, (16, 14, 26, 225), fondo.get_rect(), border_radius=12)
    pantalla.blit(fondo, caja.topleft)
    pulso = 0.5 + 0.5 * math.sin(tiempo * 5)
    pygame.draw.rect(pantalla, (int(200 + 55 * pulso), 170, 60), caja, width=2, border_radius=12)
    titulo = fuentes["hab_nom"].render("Orbe Gacha · ruleta de anillos", True, (255, 215, 90))
    pantalla.blit(titulo, titulo.get_rect(midtop=(caja.centerx, caja.y + 8)))
    # tira
    r_rul = pygame.Rect(caja.x + 12, caja.y + 32, caja.width - 24, 92)
    pygame.draw.rect(pantalla, (10, 10, 16), r_rul, border_radius=8)
    prog = progreso_ruleta(ruleta, tiempo)
    distancia = (ruleta["indice"] + 0.5 + ruleta["desfase"] * 0.5) * ANCHO_CASILLA - r_rul.width / 2
    desplazado = distancia * prog
    clip = pantalla.get_clip()
    pantalla.set_clip(r_rul.clip(clip) if clip else r_rul)
    girando = ruleta_girando(ruleta, tiempo)
    for i, cas in enumerate(ruleta["casillas"]):
        cx = r_rul.x + i * ANCHO_CASILLA - desplazado
        if cx + ANCHO_CASILLA < r_rul.x or cx > r_rul.right:
            continue
        rc = pygame.Rect(int(cx) + 4, r_rul.y + 6, ANCHO_CASILLA - 8, r_rul.height - 12)
        premio = not girando and i == ruleta["indice"]
        pygame.draw.rect(pantalla, (52, 46, 24) if premio else (30, 34, 46), rc, border_radius=8)
        pygame.draw.rect(pantalla, cas["color"], rc, width=3 if premio else 2, border_radius=8)
        dibujar_icono(pantalla, cas, (rc.centerx, rc.centery - 8), 18, tiempo)
        et = fuentes["hab_mini"].render(TL.NOMBRE_RAREZA.get(cas.get("rareza"), ""), True, cas["color"])
        pantalla.blit(et, et.get_rect(center=(rc.centerx, rc.bottom - 10)))
    pantalla.set_clip(clip)
    cxm = r_rul.centerx
    pygame.draw.polygon(pantalla, (255, 215, 0), [(cxm - 8, r_rul.y), (cxm + 8, r_rul.y), (cxm, r_rul.y + 10)])
    pygame.draw.polygon(pantalla, (255, 215, 0), [(cxm - 8, r_rul.bottom), (cxm + 8, r_rul.bottom), (cxm, r_rul.bottom - 10)])
    # premio
    if girando:
        txt, col = "Girando" + "." * (1 + int(tiempo * 3) % 3), (180, 186, 200)
    else:
        res = ruleta["resultado"]
        txt, col = res["texto"], res["color"]
    sup = fuentes["hab_det"].render(txt, True, col)
    pantalla.blit(sup, sup.get_rect(midtop=(caja.centerx, r_rul.bottom + 10)))
