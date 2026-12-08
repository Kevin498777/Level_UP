"""
Talismanes: anillos y Tótem de vida (fase 1 del sistema de Gacha).

- Los anillos se consiguen (más adelante, en el Gacha) y se mejoran al conseguir uno repetido,
  hasta su nivel máximo. Solo dan su efecto si están EQUIPADOS en uno de los huecos
  (3, 4 desde el nivel 10 y 5 desde el 20; máximo 1 legendario, 2 épicos, 3 especiales y
  4 comunes a la vez). Todos los anillos de una rareza tienen el mismo nivel máximo (10/7/5/3).
- El Tótem de vida se acumula (hasta 5) y ocupa UN hueco con toda su pila. Si mueres con él
  equipado, gastas uno, vuelves al centro y no pierdes nada.
- Todo esto se pierde al morir sin tótem (vive dentro del Personaje).
- Objetos sin hueco (01/12/2026): el Campamento rápido (se acumula hasta 5; [G] lo monta y en
  él se duerme de noche) y el Anillo roto (sin efecto, sin tope, no se repara; lo da el Gacha en
  vez de "Nada" o de un premio repetido al máximo y el vendedor lo compra por 10 monedas).
- Anillos con durabilidad (regeneración vital, invocador maestro): al gastarla se rompen (más
  oscuros y con grietas, sin efecto) y otro igual los repara (y sube de nivel si puede).
- Anillo luminoso (07/12/2026): también tiene durabilidad, pero al gastarla solo se apaga (sin
  grietas) y se vuelve a encender con energía (LUMINOSO_RECARGA_ENERGIA) desde su tarjeta.
- Pluma de cuervo (07/12/2026): objeto sin hueco que se compra al vendedor (hasta PLUMA_MAX) y no
  se pierde al morir. Con la energía llena, [X] la gasta (y toda la energía): un cuervo trae tu
  tumba hasta donde lo invocaste (tumba.CuervoTumba).
"""
import math
import pygame

# ---------------------------------------------------------------- Rarezas
COMUN, ESPECIAL, EPICO, LEGENDARIO = "comun", "especial", "epico", "legendario"
TRASCENDENTAL = "trascendental"          # solo el Anillo Sol y Luna: ni se vende ni sale con los demás anillos
NOMBRE_RAREZA = {COMUN: "Común", ESPECIAL: "Especial", EPICO: "Épico", LEGENDARIO: "Legendario", TRASCENDENTAL: "Trascendental"}
COLOR_RAREZA = {COMUN: (170, 176, 188), ESPECIAL: (90, 170, 255), EPICO: (190, 110, 255), LEGENDARIO: (255, 190, 60),
                TRASCENDENTAL: (120, 245, 255)}
# Probabilidad de cada rareza cuando el Gacha da un anillo (fase 3)
PROB_RAREZA = {COMUN: 0.60, ESPECIAL: 0.30, EPICO: 0.09, LEGENDARIO: 0.01}
# Máximo de anillos equipados a la vez por rareza (el tótem no cuenta)
MAX_EQUIPADOS_RAREZA = {COMUN: 4, ESPECIAL: 3, EPICO: 2, LEGENDARIO: 1, TRASCENDENTAL: 1}
PLURAL_RAREZA = {COMUN: "comunes", ESPECIAL: "especiales", EPICO: "épicos", LEGENDARIO: "legendarios",
                 TRASCENDENTAL: "trascendentales"}
# Nivel máximo de todos los anillos de cada rareza (02/12/2026)
NIVEL_MAX_RAREZA = {COMUN: 10, ESPECIAL: 7, EPICO: 5, LEGENDARIO: 3, TRASCENDENTAL: 1}

# Huecos de equipamiento (anillos y tótem) según el nivel del personaje (02/12/2026):
# (desde el nivel, huecos)
HUECOS_POR_NIVEL = ((1, 3), (10, 4), (20, 5))
HUECOS = HUECOS_POR_NIVEL[0][1]          # al empezar
HUECOS_MAX = HUECOS_POR_NIVEL[-1][1]
PRECIO_ANILLO_ROTO = 10          # monedas que da el vendedor por cada anillo roto (menos que la tirada)


def huecos_de_nivel(nivel):
    """Huecos de anillos y tótem que tiene un personaje de este nivel."""
    return max(h for desde, h in HUECOS_POR_NIVEL if nivel >= desde)

# ---------------------------------------------------------------- Colores de cada anillo
BLANCO = (238, 238, 242)
NARANJA = (255, 140, 40)
AZUL_MARINO = (32, 52, 150)
ROSA = (255, 130, 185)
AMARILLO = (250, 220, 60)
GRIS = (150, 152, 162)
CELESTE = (120, 210, 255)
CAFE = (135, 88, 52)
DORADO = (245, 195, 60)
OSCURO = (52, 50, 66)
MORADO = (140, 70, 200)
AZUL = (70, 130, 235)
ROJO = (215, 50, 60)
VERDE_LIMA = (170, 230, 50)
VERDE_MENTA = (130, 230, 190)
ROJO_OSCURO = (130, 20, 30)
AMARILLO_BRILLANTE = (255, 235, 80)
VERDE = (60, 170, 80)
PLATEADO = (200, 206, 216)
BLANCO_BRILLANTE = (255, 255, 236)
VERDE_OSCURO = (26, 104, 58)

# Efectos por nivel
VIENTO_VEL_POR_NIVEL = 0.01            # +1 % de velocidad base por nivel (máx. +10 %)
FUERZA_DANO_POR_NIVEL = 0.01           # +1 % de daño del arma por nivel (máx. +10 %)
ENERGIA_POR_NIVEL = 2.5
VIDA_POR_NIVEL = 4                     # épico: +4 por nivel (máx. +20)
CADENCIA_POR_NIVEL = 0.5               # legendario: +0.5 golpes/s por nivel (máx. +1.5 en nv3)

# Anillos nuevos (27/11/2026). Pares = (valor en nivel 1, valor en nivel máximo), lineales.
REGEN_VITAL_NIVEL_MAX = NIVEL_MAX_RAREZA[COMUN]
REGEN_VITAL_ENERGIA = (0.05, 0.50)     # +% a la regeneración de energía
REGEN_VITAL_DURABILIDAD = (1000, 3000) # pierde 1 por segundo mientras la energía no está llena
BRUJULA_NIVEL_MAX = NIVEL_MAX_RAREZA[COMUN]
BRUJULA_VELOCIDAD = (0.05, 0.60)       # +% de velocidad mientras caminas hacia la tumba
BRUJULA_ANGULO = 30.0                  # grados de margen respecto a la dirección de la tumba
MAPA_NIVEL_MAX = NIVEL_MAX_RAREZA[ESPECIAL]
MAPA_RADIO = (2000, 3500)              # px de mundo que abarca el minimapa (radio), lineal
MAPA_NIVEL_MARCAS = 4                  # desde este nivel muestra la tumba y los vendedores
POTENCIADOR_NIVEL_MAX = NIVEL_MAX_RAREZA[ESPECIAL]
POTENCIADOR_MAGICO = (0.03, 0.20)      # +% al daño mágico
RECARGA_NIVEL_MAX = NIVEL_MAX_RAREZA[EPICO]
RECARGA_REDUCCION = (0.04, 0.20)       # -% a la recarga de las habilidades (tope: el del nv5)
SACRIFICIO_NIVEL_MAX = NIVEL_MAX_RAREZA[LEGENDARIO]
# Rebalance del 01/12/2026: valores por nivel (1, 2, 3), no lineales
SACRIFICIO_VIDA = (0.30, 0.50, 0.80)   # -% de la vida máxima (después de todos los bonus)
SACRIFICIO_DEFENSA = (10, 20, 40)      # escudo físico y mágico máximos
SACRIFICIO_VELOCIDAD = (0.03, 0.06, 0.18)
SACRIFICIO_DANO = (0.03, 0.06, 0.18)   # daño del arma
SACRIFICIO_MAGICO = (0.03, 0.06, 0.18) # daño mágico
SACRIFICIO_CADENCIA = (0.1, 0.2, 0.3)  # golpes/s
SACRIFICIO_REGEN = ((0.1, 2.0), (0.2, 2.0), (0.3, 1.0))   # (vida, cada cuántos s)
# Anillos del 01/12/2026. Pares = (valor en nivel 1, valor en nivel máximo), lineales.
SOBRECARGA_NIVEL_MAX = NIVEL_MAX_RAREZA[EPICO]
SOBRECARGA_DANO = (10.0, 30.0)         # daño mágico de la onda al perder el escudo mágico
SOBRECARGA_RADIO = 160                 # px alrededor del personaje
SOBRECARGA_EMPUJE = 20                 # puntos de empuje a cada enemigo alcanzado
SOBRECARGA_DURACION_ONDA = 0.35        # s que se ve el anillo de la onda (solo visual)
FANTASMA_NIVEL_MAX = NIVEL_MAX_RAREZA[COMUN]
FANTASMA_TRANSPARENCIA = (0.10, 0.50)  # visual
# Rebalance del 07/12/2026: los enemigos te detectan más cerca y, sin detectarte, vas más rápido
FANTASMA_DETECCION = (0.10, 0.40)      # -% de la distancia a la que te detectan
FANTASMA_VELOCIDAD = 0.10              # +% de velocidad mientras ningún enemigo te persigue ni te ataca
FANTASMA_MEMORIA_DETECCION = 1.0       # s que cuentas como detectado tras la última vez que te vieron
ACUATICA_NIVEL_MAX = NIVEL_MAX_RAREZA[ESPECIAL]
ACUATICA_VELOCIDAD = (0.05, 0.30)      # +% de velocidad en el agua (sin el -50 % del agua)
ACUATICA_DEBUFF_PROFUNDA = 0.30        # en la zona profunda el -80 % pasa a -30 %
CONCENTRACION_NIVEL_MAX = NIVEL_MAX_RAREZA[ESPECIAL]
CONCENTRACION_AGUA = (3.0, 6.0)        # x regeneración de energía en agua (sustituye al x2)
CONCENTRACION_PROFUNDA = (6.0, 8.0)    # x en la zona profunda (sustituye al x4)
CONCENTRACION_DEBUFF_AGUA = 0.60       # -60 % de velocidad en agua (sustituye al -50 %)
CONCENTRACION_DEBUFF_PROFUNDA = 0.90   # -90 % en la zona profunda (sustituye al -80 %)
CABALLERO_NIVEL_MAX = NIVEL_MAX_RAREZA[COMUN]
CABALLERO_VELOCIDAD = (0.01, 0.05)     # +% de velocidad de noche
CABALLERO_LUZ = (0.50, 1.00)           # parte de la oscuridad de la noche que te quita (07/12/2026)
RETIRADA_NIVEL_MAX = NIVEL_MAX_RAREZA[ESPECIAL]
RETIRADA_UMBRAL = 0.10                 # se activa por debajo del 10 % de la vida máxima
RETIRADA_VELOCIDAD = 0.90              # +90 % de velocidad
RETIRADA_DURACION = (2.0, 5.0)         # s que dura (nivel 1 y máximo)
RETIRADA_RECARGA = (160.0, 100.0)      # s de espera después de terminar
DEFENSA_MAXIMA = 20                    # especiales: +20 de escudo repartido en 7 niveles
DEFENSA_NIVEL_MAX = NIVEL_MAX_RAREZA[ESPECIAL]
REGEN_ESCUDO_ANILLO = 0.10             # +10 % fijo a la regeneración de ese escudo
# Anillos del 02/12/2026. Pares = (valor en nivel 1, valor en nivel máximo), lineales.
FURIA_NIVEL_MAX = NIVEL_MAX_RAREZA[LEGENDARIO]
FURIA_VIDA = 1.0                       # activo con 1 de vida o menos (y vivo)
FURIA_DANO = (0.10, 1.00)              # +% al daño del arma
FURIA_VELOCIDAD = (0.10, 0.50)         # +% de velocidad
FURIA_CADENCIA = (0.5, 2.0)            # +golpes/s
FURIA_MAGICO = (0.20, 0.50)            # +% al daño mágico
FURIA_ESCALA_ARMA = 1.20               # el arma (y su hitbox) crece un 20 %
INVOCADOR_NIVEL_MAX = NIVEL_MAX_RAREZA[EPICO]
INVOCADOR_DURABILIDAD = (30, 100)
INVOCADOR_GASTO = 3                    # durabilidad que gasta cada invocación (no cada criatura)
INVOCADOR_RECARGA_MUERTE = 25.0        # s de recarga al morir todos los lobos o conejos (fijo)
INVOCADOR_LOBOS_EXTRA = (1, 1, 2, 2, 2)          # por nivel del anillo
INVOCADOR_DESANGRADO = (0.35, 0.40)    # probabilidad de desangrado de los lobos (sustituye al 33 %)
INVOCADOR_DESCUENTO_ORDEN = (1, 2)     # energía menos por cada orden de ataque
INVOCADOR_LOBO_VIDA = (3, 13)
INVOCADOR_LOBO_DANO = (2, 10)
INVOCADOR_CONEJOS_INICIALES = (6, 7, 8, 9, 10)   # por nivel del anillo (sustituye a los 5)
INVOCADOR_CONEJOS_TOPE = (51, 60)      # sustituye al tope de 50
INVOCADOR_CONEJO_VIDA = (1, 5)
INVOCADOR_CONEJO_VELOCIDAD = (1.0, 2.5)
INVOCADOR_CONEJO_DANO = (0.4, 4.3)
INVOCADOR_TELARANAS = (3, 5)           # telarañas a la vez (sustituye a las 3)
INVOCADOR_RADIO_TELARANA = 1.25        # la telaraña es un 25 % más grande
INVOCADOR_INMOVILIZACION = (1.0, 5.0)  # s extra de inmovilización
INVOCADOR_DANO_TELARANA = (0.5, 4.0)   # daño/s extra de la telaraña (solo si ya hace daño: Sombra Araña nv20)
LADRON_NIVEL_MAX = NIVEL_MAX_RAREZA[ESPECIAL]
LADRON_MONEDAS = (0.10, 0.40)          # +% a las monedas de la caza y los cofres
# Anillo Sol y Luna (04/12/2026): de día te protege y de noche te potencia (Personaje.con_sol / con_luna)
SOL_LUNA = "sol_luna"
SOL_LUNA_NIVEL = 50                    # nivel del personaje desde el que da su efecto
SOL_ENERGIA = 9999                     # energía máxima de día
SOL_LLENAR_CADA = 1.0                  # s entre cada relleno de la energía
LUNA_BONO = 10.0                       # +1000 % al daño mágico y del arma, y a las invocaciones
LUNA_RADIO = 400                       # px en los que frena a los enemigos
LUNA_FRENO = 0.90
LUNA_EXPLOSION = (600, 9999)           # radio y daño al morir de noche (el anillo se rompe)
SOL_LUNA_CAMBIO = (60.0, 300.0)        # s que dura el cambio de hora y su recarga
# Anillo luminoso (07/12/2026): luz alrededor del personaje (de noche, en cuevas y en arbustos)
LUMINOSO = "luminoso"
LUMINOSO_NIVEL_MAX = NIVEL_MAX_RAREZA[COMUN]
LUMINOSO_RADIO = (300, 900)            # px que abarca la luz
LUMINOSO_FUERZA = (0.50, 1.00)         # parte de la oscuridad que quita en el centro (baja hacia el borde)
LUMINOSO_DURABILIDAD = (1000, 3000)    # gasta 1 por segundo mientras está equipado (también de día)
LUMINOSO_RECARGA_ENERGIA = 80          # energía que cuesta volver a llenar su durabilidad
# Anillo Pacto Botanico (08/12/2026): solo lo suelta el EverTree (ni Gacha ni vendedores)
PACTO = "pacto_botanico"
PACTO_NIVEL_MAX = NIVEL_MAX_RAREZA[EPICO]
PACTO_ENERGIA = (0.08, 0.40)           # +% a la regeneración de energía dentro de un bosque
PACTO_VELOCIDAD = (0.04, 0.20)         # +% de velocidad dentro de un bosque
PACTO_ENCENDIDO = False                # lo pone el mundo cada fotograma: el jugador está en un bosque
REGEN_VIDA_POR_NIVEL = 0.3             # legendario: vida por segundo por nivel
REGEN_VIDA_INTERVALO = 1.0             # se aplica cada segundo

# Anillos de sombra: el nivel del anillo usa la vida y la velocidad de la habilidad de
# invocación a este nivel (1-20); el daño y la reaparición van en línea recta. El conejo es
# común (10 niveles) y el lobo épico (5 niveles, mismo rango que cuando tenía 10).
NIVEL_HABILIDAD_SOMBRA = {"conejo": (1, 3, 5, 7, 9, 12, 14, 16, 18, 20), "lobo": (1, 5, 9, 16, 20)}
SOMBRA_NIVEL_MAX = {"conejo": NIVEL_MAX_RAREZA[COMUN], "lobo": NIVEL_MAX_RAREZA[EPICO]}
SOMBRA_CONEJO_DANO = (0.5, 5.0)        # daño del conejo en nivel 1 y 10 del anillo
SOMBRA_CONEJO_REAPARICION = (10.0, 5.0)
SOMBRA_LOBO_DANO = (4.0, 30.0)
SOMBRA_LOBO_REAPARICION = (8.0, 4.0)
AGRESION_MEMORIA = 6.0                 # s que la sombra recuerda a quien te atacó

TOTEM = "totem_vida"
TOTEM_MAX = 5
COLOR_TOTEM = (90, 200, 120)
CAMPAMENTO_MAX = 5                     # campamentos rápidos acumulables
COLOR_CAMPAMENTO = (225, 150, 70)
PLUMA_MAX = 2                          # plumas de cuervo acumulables
COLOR_PLUMA = (150, 90, 210)           # morado del centro de la pluma
COLOR_PLUMA_NEGRO = (24, 20, 30)
COLOR_ROTO = (150, 84, 46)             # anillo roto del Gacha: hierro oxidado
COLOR_OXIDO_OSCURO = (92, 48, 26)
COLOR_GRIETA = (28, 22, 20)                 # grietas del anillo oxidado
COLOR_GRIETA_GASTADO = (175, 178, 186)      # grietas claras: se ven sobre el aro oscurecido
OSCURECER_GASTADO = 0.40               # un anillo con durabilidad gastado conserva el 40 % de su color


def _lineal(par, n, n_max, decimales=2):
    a, b = par
    return round(a + (b - a) * (n - 1) / (n_max - 1), decimales)


def _entero(valor):
    """Redondeo al entero más cercano (los .5 hacia arriba)."""
    return int(math.floor(valor + 0.5))


def _defensa(n):
    return round(DEFENSA_MAXIMA * n / DEFENSA_NIVEL_MAX, 2)


def stats_sombra(tipo, n):
    """Vida, velocidad, daño y segundos de reaparición de la sombra de un anillo de nivel n."""
    from juego.equipo import habilidades as H
    nivel_hab = NIVEL_HABILIDAD_SOMBRA[tipo][n - 1]
    n_max = SOMBRA_NIVEL_MAX[tipo]
    if tipo == "conejo":
        h = H.InvocacionConejos()
        while h.nivel < nivel_hab and h.subir_nivel():
            pass
        return dict(vida=h.vida_conejo, velocidad=h.velocidad_conejo, dano=_lineal(SOMBRA_CONEJO_DANO, n, n_max),
                    reaparicion=_lineal(SOMBRA_CONEJO_REAPARICION, n, n_max))
    h = H.InvocacionLobos()
    while h.nivel < nivel_hab and h.subir_nivel():
        pass
    return dict(vida=h.vida_lobo, velocidad=h.velocidad_lobo, dano=_lineal(SOMBRA_LOBO_DANO, n, n_max),
                reaparicion=_lineal(SOMBRA_LOBO_REAPARICION, n, n_max))


def _efecto_viento(n): return {"velocidad_pct": round(VIENTO_VEL_POR_NIVEL * n, 4)}
def _efecto_fuerza(n): return {"dano_pct": round(FUERZA_DANO_POR_NIVEL * n, 4)}
def _efecto_energia(n): return {"energia_max": ENERGIA_POR_NIVEL * n}
def _efecto_vida(n): return {"vida_max": VIDA_POR_NIVEL * n}
def _efecto_cadencia(n): return {"cadencia": round(CADENCIA_POR_NIVEL * n, 2)}
def _efecto_def_magica(n): return {"escudo_magico": _defensa(n), "regen_escudo_magico": REGEN_ESCUDO_ANILLO}
def _efecto_def_fisica(n): return {"escudo": _defensa(n), "regen_escudo": REGEN_ESCUDO_ANILLO}
def _efecto_regeneracion(n): return {"regen_vida": (round(REGEN_VIDA_POR_NIVEL * n, 2), REGEN_VIDA_INTERVALO)}
def _efecto_sombra_conejo(n): return {"sombra_conejo": n}
def _efecto_sombra_lobo(n): return {"sombra_lobo": n}
def _efecto_regen_vital(n): return {"regen_energia_pct": _lineal(REGEN_VITAL_ENERGIA, n, REGEN_VITAL_NIVEL_MAX, 4)}
def _efecto_brujula(n): return {"brujula_pct": _lineal(BRUJULA_VELOCIDAD, n, BRUJULA_NIVEL_MAX, 4)}
def _efecto_mapa(n): return {"mapa": n}
def _efecto_potenciador(n): return {"magico_pct": _lineal(POTENCIADOR_MAGICO, n, POTENCIADOR_NIVEL_MAX, 4)}
def _efecto_recarga(n): return {"recarga_pct": _lineal(RECARGA_REDUCCION, n, RECARGA_NIVEL_MAX, 4)}


def _efecto_sacrificio(n):
    i = n - 1
    return {"vida_factor": SACRIFICIO_VIDA[i], "escudo": SACRIFICIO_DEFENSA[i], "escudo_magico": SACRIFICIO_DEFENSA[i],
            "velocidad_pct": SACRIFICIO_VELOCIDAD[i], "dano_pct": SACRIFICIO_DANO[i],
            "magico_pct": SACRIFICIO_MAGICO[i], "cadencia": SACRIFICIO_CADENCIA[i],
            "regen_vida": SACRIFICIO_REGEN[i]}


def _efecto_sobrecarga(n): return {"sobrecarga": _lineal(SOBRECARGA_DANO, n, SOBRECARGA_NIVEL_MAX)}
def _efecto_fantasma(n):
    return {"transparencia": _lineal(FANTASMA_TRANSPARENCIA, n, FANTASMA_NIVEL_MAX, 4),
            "deteccion_pct": _lineal(FANTASMA_DETECCION, n, FANTASMA_NIVEL_MAX, 4), "sigilo_pct": FANTASMA_VELOCIDAD}


def _efecto_acuatica(n): return {"agua_pct": _lineal(ACUATICA_VELOCIDAD, n, ACUATICA_NIVEL_MAX, 4)}
def _efecto_caballero(n):
    return {"noche_pct": _lineal(CABALLERO_VELOCIDAD, n, CABALLERO_NIVEL_MAX, 4),
            "noche_luz": _lineal(CABALLERO_LUZ, n, CABALLERO_NIVEL_MAX, 4)}


def _efecto_retirada(n):
    return {"retirada": (_lineal(RETIRADA_DURACION, n, RETIRADA_NIVEL_MAX), _lineal(RETIRADA_RECARGA, n, RETIRADA_NIVEL_MAX))}


def _efecto_concentracion(n):
    return {"concentracion": (_lineal(CONCENTRACION_AGUA, n, CONCENTRACION_NIVEL_MAX),
                              _lineal(CONCENTRACION_PROFUNDA, n, CONCENTRACION_NIVEL_MAX))}


def _efecto_furia(n):
    return {"furia": (_lineal(FURIA_DANO, n, FURIA_NIVEL_MAX, 4), _lineal(FURIA_VELOCIDAD, n, FURIA_NIVEL_MAX, 4),
                      _lineal(FURIA_CADENCIA, n, FURIA_NIVEL_MAX), _lineal(FURIA_MAGICO, n, FURIA_NIVEL_MAX, 4))}


def _efecto_invocador(n): return {"invocador": n}
def _efecto_ladron(n): return {"monedas_pct": _lineal(LADRON_MONEDAS, n, LADRON_NIVEL_MAX, 4)}


def stats_invocador(n):
    """Mejoras del anillo invocador maestro de nivel n a las invocaciones de las habilidades."""
    m = INVOCADOR_NIVEL_MAX
    return dict(
        lobos_extra=INVOCADOR_LOBOS_EXTRA[n - 1], desangrado=_lineal(INVOCADOR_DESANGRADO, n, m, 4),
        descuento_orden=_entero(_lineal(INVOCADOR_DESCUENTO_ORDEN, n, m)),
        lobo_vida=_entero(_lineal(INVOCADOR_LOBO_VIDA, n, m)), lobo_dano=_entero(_lineal(INVOCADOR_LOBO_DANO, n, m)),
        conejos_iniciales=INVOCADOR_CONEJOS_INICIALES[n - 1],
        conejos_tope=_entero(_lineal(INVOCADOR_CONEJOS_TOPE, n, m)),
        conejo_vida=_entero(_lineal(INVOCADOR_CONEJO_VIDA, n, m)),
        conejo_velocidad=_lineal(INVOCADOR_CONEJO_VELOCIDAD, n, m), conejo_dano=_lineal(INVOCADOR_CONEJO_DANO, n, m),
        recarga_muerte=INVOCADOR_RECARGA_MUERTE,
        telaranas=_entero(_lineal(INVOCADOR_TELARANAS, n, m)), radio_telarana=INVOCADOR_RADIO_TELARANA,
        inmovilizacion=_lineal(INVOCADOR_INMOVILIZACION, n, m), dano_telarana=_lineal(INVOCADOR_DANO_TELARANA, n, m))


def durabilidad_max_invocador(n):
    return _entero(_lineal(INVOCADOR_DURABILIDAD, n, INVOCADOR_NIVEL_MAX))


def durabilidad_max_luminoso(n):
    return round(_lineal(LUMINOSO_DURABILIDAD, n, LUMINOSO_NIVEL_MAX))


def _efecto_luminoso(n):
    return {"luz": (round(_lineal(LUMINOSO_RADIO, n, LUMINOSO_NIVEL_MAX)), _lineal(LUMINOSO_FUERZA, n, LUMINOSO_NIVEL_MAX, 4))}


def _txt_luminoso(n):
    radio, fuerza = _efecto_luminoso(n)["luz"]
    return (f"Camina hacia la luz: de noche, en cuevas y en arbustos te ilumina {radio} px (quita hasta un "
            f"{_pct(fuerza)} de la oscuridad) · durabilidad {durabilidad_max_luminoso(n)} (gasta 1/s equipado; "
            f"apagado se recarga con {LUMINOSO_RECARGA_ENERGIA} de energía) · no se pierde al morir")


def durabilidad_max_regen_vital(n):
    return round(_lineal(REGEN_VITAL_DURABILIDAD, n, REGEN_VITAL_NIVEL_MAX))


def radio_mapa(n):
    return round(_lineal(MAPA_RADIO, n, MAPA_NIVEL_MAX))


def _txt_viento(n): return f"+{VIENTO_VEL_POR_NIVEL * n * 100:g}% de velocidad base"
def _txt_fuerza(n): return f"+{FUERZA_DANO_POR_NIVEL * n * 100:g}% de daño del arma"
def _txt_energia(n): return f"+{ENERGIA_POR_NIVEL * n:g} de energía máxima"
def _txt_vida(n): return f"+{VIDA_POR_NIVEL * n:g} de vida máxima"
def _txt_cadencia(n): return f"+{CADENCIA_POR_NIVEL * n:g} golpes/s de cadencia"
def _txt_def_magica(n): return f"+{_defensa(n):g} de escudo mágico máx. · +10% regeneración"
def _txt_def_fisica(n): return f"+{_defensa(n):g} de escudo físico máx. · +10% regeneración"
def _txt_regeneracion(n): return f"+{REGEN_VIDA_POR_NIVEL * n:g} de vida por segundo"


def _pct(v): return f"{v * 100:.4g}%"


def _txt_regen_vital(n):
    return (f"+{_pct(_efecto_regen_vital(n)['regen_energia_pct'])} de regeneración de energía · durabilidad "
            f"{durabilidad_max_regen_vital(n)} (gasta 1/s mientras la energía no está llena; otro igual lo repara)")


def _txt_brujula(n):
    return (f"Flecha hacia tu tumba y +{_pct(_efecto_brujula(n)['brujula_pct'])} de velocidad mientras caminas "
            f"hacia ella · no se pierde al morir")


def _txt_mapa(n):
    marcas = " con la tumba y los vendedores" if n >= MAPA_NIVEL_MARCAS else ""
    return f"Minimapa arriba a la derecha (radio {radio_mapa(n)} px){marcas}"


def _txt_potenciador(n): return f"+{_pct(_efecto_potenciador(n)['magico_pct'])} de daño mágico"
def _txt_recarga(n): return f"-{_pct(_efecto_recarga(n)['recarga_pct'])} de recarga de las habilidades"


def _txt_sacrificio(n):
    e = _efecto_sacrificio(n)
    vida, cada = e["regen_vida"]
    return (f"-{_pct(e['vida_factor'])} de vida máxima · +{e['escudo']:g} de escudo físico y mágico · "
            f"+{_pct(e['velocidad_pct'])} de velocidad · +{_pct(e['dano_pct'])} de daño del arma · "
            f"+{_pct(e['magico_pct'])} de daño mágico · +{e['cadencia']:g} golpes/s · "
            f"+{vida:g} de vida cada {cada:g} s")


def _txt_sobrecarga(n):
    return (f"Al perder el escudo mágico suelta una onda de {_efecto_sobrecarga(n)['sobrecarga']:g} de daño mágico "
            f"que empuja a los enemigos a {SOBRECARGA_RADIO} px")


def _txt_fantasma(n):
    e = _efecto_fantasma(n)
    return (f"Transparente un {_pct(e['transparencia'])}; los enemigos te detectan a un -{_pct(e['deteccion_pct'])} "
            f"de distancia y, mientras ninguno te persigue, +{_pct(FANTASMA_VELOCIDAD)} de velocidad")


def _txt_acuatica(n):
    return (f"Sin el -50% del agua: +{_pct(_efecto_acuatica(n)['agua_pct'])} de velocidad en ella; en la zona "
            f"profunda -{_pct(ACUATICA_DEBUFF_PROFUNDA)} (en vez de -80%) y no te hace daño")


def _txt_concentracion(n):
    agua, profunda = _efecto_concentracion(n)["concentracion"]
    return (f"Energía x{agua:g} en agua y x{profunda:g} en la zona profunda · velocidad "
            f"-{_pct(CONCENTRACION_DEBUFF_AGUA)} en agua y -{_pct(CONCENTRACION_DEBUFF_PROFUNDA)} en la profunda")


def _txt_caballero(n):
    e = _efecto_caballero(n)
    return f"De noche te quita un {_pct(e['noche_luz'])} de la oscuridad y tienes +{_pct(e['noche_pct'])} de velocidad"


def _txt_retirada(n):
    duracion, recarga = _efecto_retirada(n)["retirada"]
    return (f"Por debajo del {_pct(RETIRADA_UMBRAL)} de vida: +{_pct(RETIRADA_VELOCIDAD)} de velocidad "
            f"{duracion:g} s; luego {recarga:g} s de recarga")


def _txt_furia(n):
    dano, vel, cad, mag = _efecto_furia(n)["furia"]
    return (f"Último recurso, pelear hasta la muerte: con {FURIA_VIDA:g} de vida o menos, +{_pct(dano)} de daño "
            f"del arma, +{_pct(vel)} de velocidad, +{cad:g} golpes/s, +{_pct(mag)} de daño mágico y el arma "
            f"+{_pct(FURIA_ESCALA_ARMA - 1)} más grande")


def _txt_ladron(n):
    return (f"Lo ajeno siempre encuentra tu bolsillo: +{_pct(_efecto_ladron(n)['monedas_pct'])} de monedas "
            f"de la caza y los cofres")


def _efecto_pacto(n):
    return {"pacto": n, "bosque_regen_pct": _lineal(PACTO_ENERGIA, n, PACTO_NIVEL_MAX, 4),
            "bosque_vel_pct": _lineal(PACTO_VELOCIDAD, n, PACTO_NIVEL_MAX, 4)}


def _txt_pacto(n):
    e = _efecto_pacto(n)
    return (f"Los monstruos florales te reconocen. En el bosque: no te atacan, +{_pct(e['bosque_regen_pct'])} "
            f"de regeneración de energía y +{_pct(e['bosque_vel_pct'])} de velocidad")


def _efecto_sol_luna(n): return {"sol_luna": n}


def _txt_sol_luna(n):
    return (f"Desde el nivel {SOL_LUNA_NIVEL}. Día: inmortal, sin recargas y {SOL_ENERGIA} de energía. Noche: "
            f"+{LUNA_BONO * 100:.0f}% de daño e invocaciones, llegas al instante a donde pulsas, frena a los enemigos y, si "
            f"mueres, explota, te salva y se rompe. [B] cambia la hora {SOL_LUNA_CAMBIO[0]:.0f} s")


def _txt_invocador(n):
    s = stats_invocador(n)
    return (f"Mejora tus invocaciones: lobos +{s['lobos_extra']} (+{s['lobo_vida']} vida, +{s['lobo_dano']} daño, "
            f"{_pct(s['desangrado'])} desangrado), conejos {s['conejos_iniciales']} (tope {s['conejos_tope']}), "
            f"araña {s['telaranas']} telarañas (+{s['inmovilizacion']:g} s) · durabilidad "
            f"{durabilidad_max_invocador(n)}, gasta {INVOCADOR_GASTO} por invocación")


def _txt_sombra(tipo, nombre):
    def texto(n):
        s = stats_sombra(tipo, n)
        return (f"Sombra de {nombre}: vida {s['vida']:g} · daño {s['dano']:g} · reaparece en {s['reaparicion']:g} s. "
                f"Te defiende de quien te ataque")
    return texto


# id -> definición
ANILLOS = {
    "viento":     dict(nombre="Anillo de viento", rareza=COMUN, colores=(BLANCO,), nivel_max=NIVEL_MAX_RAREZA[COMUN],
                       efecto=_efecto_viento, texto=_txt_viento),
    "fuerza":     dict(nombre="Anillo de fuerza", rareza=COMUN, colores=(NARANJA,), nivel_max=NIVEL_MAX_RAREZA[COMUN],
                       efecto=_efecto_fuerza, texto=_txt_fuerza),
    "energia":    dict(nombre="Anillo de energía", rareza=COMUN, colores=(AZUL_MARINO,), nivel_max=NIVEL_MAX_RAREZA[COMUN],
                       efecto=_efecto_energia, texto=_txt_energia),
    "sombra_conejo": dict(nombre="Anillo sombra conejo", rareza=COMUN, colores=(OSCURO,), nivel_max=SOMBRA_NIVEL_MAX["conejo"],
                          efecto=_efecto_sombra_conejo, texto=_txt_sombra("conejo", "conejo")),
    "def_magica": dict(nombre="Anillo de defensa mágica", rareza=ESPECIAL, colores=(AZUL,), nivel_max=DEFENSA_NIVEL_MAX,
                       efecto=_efecto_def_magica, texto=_txt_def_magica),
    "def_fisica": dict(nombre="Anillo de defensa física", rareza=ESPECIAL, colores=(CAFE,), nivel_max=DEFENSA_NIVEL_MAX,
                       efecto=_efecto_def_fisica, texto=_txt_def_fisica),
    "vida":       dict(nombre="Anillo de vida", rareza=EPICO, colores=(ROSA, ROJO), nivel_max=NIVEL_MAX_RAREZA[EPICO],
                       efecto=_efecto_vida, texto=_txt_vida),
    "cadencia":   dict(nombre="Anillo de cadencia", rareza=LEGENDARIO, colores=(AMARILLO, AZUL), nivel_max=NIVEL_MAX_RAREZA[LEGENDARIO],
                       efecto=_efecto_cadencia, texto=_txt_cadencia),
    "sombra_lobo": dict(nombre="Anillo sombra lobo", rareza=EPICO, colores=(OSCURO, MORADO), nivel_max=SOMBRA_NIVEL_MAX["lobo"],
                        efecto=_efecto_sombra_lobo, texto=_txt_sombra("lobo", "lobo")),
    "regeneracion": dict(nombre="Anillo de regeneración inversa", rareza=LEGENDARIO,
                         colores=(ROSA, AZUL_MARINO, DORADO), nivel_max=NIVEL_MAX_RAREZA[LEGENDARIO],
                         efecto=_efecto_regeneracion, texto=_txt_regeneracion),
    # Anillos nuevos (27/11/2026)
    "regen_vital": dict(nombre="Anillo de regeneración vital", rareza=COMUN, colores=(AZUL_MARINO, VERDE_LIMA),
                        nivel_max=REGEN_VITAL_NIVEL_MAX, efecto=_efecto_regen_vital, texto=_txt_regen_vital,
                        durabilidad=durabilidad_max_regen_vital),
    "brujula":    dict(nombre="Anillo de brújula", rareza=COMUN, colores=(GRIS, CELESTE), nivel_max=BRUJULA_NIVEL_MAX,
                       efecto=_efecto_brujula, texto=_txt_brujula, permanente=True),
    "mapa":       dict(nombre="Anillo de mapa", rareza=ESPECIAL, colores=(VERDE_MENTA,), nivel_max=MAPA_NIVEL_MAX,
                       efecto=_efecto_mapa, texto=_txt_mapa),
    "potenciador": dict(nombre="Anillo potenciador", rareza=ESPECIAL, colores=(ROJO, GRIS),
                        nivel_max=POTENCIADOR_NIVEL_MAX, efecto=_efecto_potenciador, texto=_txt_potenciador),
    "recarga":    dict(nombre="Anillo de recarga", rareza=EPICO, colores=(AMARILLO, GRIS), nivel_max=RECARGA_NIVEL_MAX,
                       efecto=_efecto_recarga, texto=_txt_recarga),
    "sacrificio": dict(nombre="Anillo de sacrificio", rareza=LEGENDARIO, colores=(MORADO, DORADO),
                       nivel_max=SACRIFICIO_NIVEL_MAX, efecto=_efecto_sacrificio, texto=_txt_sacrificio),
    # Anillos del 01/12/2026
    "fantasma":   dict(nombre="Anillo fantasma", rareza=COMUN, colores=(BLANCO, GRIS), nivel_max=FANTASMA_NIVEL_MAX,
                       efecto=_efecto_fantasma, texto=_txt_fantasma),
    "caballero":  dict(nombre="Anillo caballero de la noche", rareza=COMUN, colores=(AZUL_MARINO, OSCURO),
                       nivel_max=CABALLERO_NIVEL_MAX, efecto=_efecto_caballero, texto=_txt_caballero),
    "acuatica":   dict(nombre="Anillo de velocidad acuática", rareza=ESPECIAL, colores=(CELESTE, BLANCO),
                       nivel_max=ACUATICA_NIVEL_MAX, efecto=_efecto_acuatica, texto=_txt_acuatica),
    "concentracion": dict(nombre="Anillo de concentración marina", rareza=ESPECIAL, colores=(AZUL, VERDE_MENTA),
                          nivel_max=CONCENTRACION_NIVEL_MAX, efecto=_efecto_concentracion, texto=_txt_concentracion),
    "retirada":   dict(nombre="Anillo de retirada veloz", rareza=ESPECIAL, colores=(BLANCO, ROJO), nivel_max=RETIRADA_NIVEL_MAX,
                       efecto=_efecto_retirada, texto=_txt_retirada),
    "sobrecarga": dict(nombre="Anillo de sobrecarga", rareza=EPICO, colores=(AZUL, AMARILLO),
                       nivel_max=SOBRECARGA_NIVEL_MAX, efecto=_efecto_sobrecarga, texto=_txt_sobrecarga),
    # Anillos del 02/12/2026
    "furia":      dict(nombre="Anillo de furia final", rareza=LEGENDARIO, colores=(ROJO_OSCURO, AMARILLO_BRILLANTE),
                       nivel_max=FURIA_NIVEL_MAX, efecto=_efecto_furia, texto=_txt_furia),
    "invocador":  dict(nombre="Anillo invocador maestro", rareza=EPICO, colores=(VERDE, OSCURO, PLATEADO),
                       nivel_max=INVOCADOR_NIVEL_MAX, efecto=_efecto_invocador, texto=_txt_invocador,
                       durabilidad=durabilidad_max_invocador),
    # Anillo del 03/12/2026
    "ladron":     dict(nombre="Anillo del ladrón", rareza=ESPECIAL, colores=(DORADO,), nivel_max=LADRON_NIVEL_MAX,
                       efecto=_efecto_ladron, texto=_txt_ladron),
    # Anillo del 07/12/2026
    LUMINOSO:     dict(nombre="Anillo luminoso", rareza=COMUN, colores=(BLANCO_BRILLANTE,), nivel_max=LUMINOSO_NIVEL_MAX,
                       efecto=_efecto_luminoso, texto=_txt_luminoso, durabilidad=durabilidad_max_luminoso,
                       permanente=True, recargable=True),
    # Anillo del 08/12/2026: solo lo suelta el EverTree
    PACTO:        dict(nombre="Anillo Pacto Botánico", rareza=EPICO, colores=(VERDE_MENTA, VERDE_OSCURO),
                       nivel_max=PACTO_NIVEL_MAX, efecto=_efecto_pacto, texto=_txt_pacto, solo_botin=True),
    SOL_LUNA:     dict(nombre="Anillo Sol y Luna", rareza=TRASCENDENTAL, colores=(AMARILLO_BRILLANTE, AZUL_MARINO),
                       nivel_max=NIVEL_MAX_RAREZA[TRASCENDENTAL], efecto=_efecto_sol_luna, texto=_txt_sol_luna),
}


class GestorSombras:
    """Sombras de los anillos (conejo y lobo): una de cada, te siguen y solo atacan a quien
    te haya atacado a ti o a ellas en los últimos segundos. Si mueren reaparecen tras su
    tiempo. No se controlan. Expone 'criaturas' como las habilidades de invocación."""

    def __init__(self):
        self.niveles = {}        # "conejo"/"lobo" -> nivel del anillo equipado
        self.entidades = {}      # tipo -> entidad viva (o ausente)
        self.esperas = {}        # tipo -> segundos que faltan para reaparecer

    @property
    def criaturas(self):
        return [e for e in self.entidades.values() if e.vivo]

    def configurar(self, niveles, jugador):
        """Anillos de sombra equipados ahora: {"conejo": n, "lobo": n}. Quita las que ya no van
        y hace aparecer al instante las nuevas (o mejora las que cambian de nivel)."""
        for tipo in list(self.entidades):
            if tipo not in niveles:
                self.entidades.pop(tipo).vivo = False
        for tipo in list(self.esperas):
            if tipo not in niveles:
                del self.esperas[tipo]
        for tipo, n in niveles.items():
            if self.niveles.get(tipo) != n:
                vieja = self.entidades.pop(tipo, None)
                if vieja is not None:
                    vieja.vivo = False
                self.esperas[tipo] = 0.0          # aparece ya con el nivel nuevo
        self.niveles = dict(niveles)

    def matar_todas(self):
        """Al morir o al salvarte un tótem: desaparecen y vuelven tras su tiempo de reaparición."""
        for tipo, e in list(self.entidades.items()):
            e.vivo = False
            self.esperas[tipo] = stats_sombra(tipo, self.niveles[tipo])["reaparicion"]
        self.entidades.clear()

    def _crear(self, tipo, jugador):
        from juego.equipo import habilidades as H
        import random as _r
        s = stats_sombra(tipo, self.niveles[tipo])
        off = pygame.Vector2(_r.uniform(-30, 30), _r.uniform(-30, 30))
        cls = H.Conejo if tipo == "conejo" else H.Lobo
        e = cls(jugador.posicion.x + off.x, jugador.posicion.y + off.y, s["vida"], s["velocidad"], s["dano"])
        e.es_sombra_anillo = True
        return e

    @staticmethod
    def _agresor(obj):
        a = getattr(obj, "ultimo_agresor", None)
        if a is None or getattr(obj, "t_agresor", 0.0) <= 0 or not getattr(a, "vivo", True):
            return None
        if getattr(a, "invisible", False) or getattr(a, "en_cueva", False) or getattr(a, "sumergido", False):
            return None
        return a

    def actualizar(self, dt, jugador):
        if hasattr(jugador, "t_agresor"):
            jugador.t_agresor = max(0.0, jugador.t_agresor - dt)
        for tipo in self.niveles:
            e = self.entidades.get(tipo)
            if e is not None and not e.vivo:
                self.entidades.pop(tipo)
                self.esperas[tipo] = stats_sombra(tipo, self.niveles[tipo])["reaparicion"]
                e = None
            if e is None:
                self.esperas[tipo] = self.esperas.get(tipo, 0.0) - dt
                if self.esperas[tipo] <= 0:
                    self.entidades[tipo] = e = self._crear(tipo, jugador)
                    del self.esperas[tipo]
                else:
                    continue
            if hasattr(e, "t_agresor"):
                e.t_agresor = max(0.0, e.t_agresor - dt)
            objetivo = self._agresor(e) or self._agresor(jugador)
            if objetivo is not None and (objetivo.posicion - jugador.posicion).length() > 600:
                objetivo = None
            e.actualizar(dt, jugador, objetivo, False)

    def dibujar_invocaciones(self, pantalla, desplazamiento=(0, 0)):
        for e in self.criaturas:
            e.dibujar(pantalla, desplazamiento)


def marcar_agresor(objetivo, atacante):
    """Lo llaman los ataques de la fauna y del maniquí: las sombras de los anillos defienden
    al jugador (o a sí mismas) de este atacante durante AGRESION_MEMORIA segundos."""
    try:
        objetivo.ultimo_agresor = atacante
        objetivo.t_agresor = AGRESION_MEMORIA
    except AttributeError:
        pass
    marcar_detectado(objetivo)


def marcar_detectado(objetivo):
    """Un enemigo persigue o ataca a este objetivo: durante FANTASMA_MEMORIA_DETECCION s pierde la
    velocidad del anillo fantasma."""
    if hasattr(objetivo, "t_detectado"):
        objetivo.t_detectado = FANTASMA_MEMORIA_DETECCION


def distancia_deteccion(objetivo, distancia):
    """Distancia a la que un enemigo 've' al objetivo: con el anillo fantasma parece más lejos, así
    que lo detectan a un -10 % -> -40 % de su distancia de siempre."""
    return distancia / getattr(objetivo, "factor_deteccion", 1.0)


def anillos_de_rareza(rareza):
    """Los que pueden salir al azar (Gacha, tienda): no los que solo suelta un monstruo."""
    return [i for i, d in ANILLOS.items() if d["rareza"] == rareza and not d.get("solo_botin")]


class ColeccionTalismanes:
    """Anillos conseguidos (id -> nivel), tótems acumulados y los huecos equipados (3, 4 o 5 según
    el nivel del personaje: ajustar_huecos)."""

    def __init__(self):
        self.anillos = {}
        self.totems = 0
        self.huecos = [None] * HUECOS          # id de anillo, TOTEM o None
        self.durabilidad = {}                  # id -> durabilidad actual (solo anillos con "durabilidad")
        self.campamentos = 0                   # campamentos rápidos (sin hueco: se montan con [G])
        self.anillos_rotos = 0                 # sin efecto ni tope: se venden al vendedor
        self.plumas = 0                        # plumas de cuervo (sin hueco; no se pierden al morir)

    # ---- Conseguir
    def agregar_anillo(self, id_anillo):
        """'nuevo' (nivel 1), 'mejorado' (+1 nivel), 'reparado' (al máximo pero gastado: vuelve a su
        durabilidad máxima) o 'maximo' (ya al máximo: devuelve monedas). Subir de nivel también repara."""
        d = ANILLOS[id_anillo]
        nivel = self.anillos.get(id_anillo, 0)
        if nivel >= d["nivel_max"]:
            if self.esta_gastado(id_anillo):
                self.durabilidad[id_anillo] = self.durabilidad_max(id_anillo)
                return "reparado"
            return "maximo"
        self.anillos[id_anillo] = nivel + 1
        if "durabilidad" in d:
            self.durabilidad[id_anillo] = self.durabilidad_max(id_anillo)
        return "nuevo" if nivel == 0 else "mejorado"

    def puede_mejorar(self, id_anillo):
        """True si conseguir otro igual sirve de algo (sube de nivel o lo repara)."""
        return self.anillos.get(id_anillo, 0) < ANILLOS[id_anillo]["nivel_max"] or self.esta_gastado(id_anillo)

    # ---- Durabilidad (anillos de regeneración vital e invocador maestro)
    def durabilidad_max(self, id_anillo):
        return ANILLOS[id_anillo]["durabilidad"](self.anillos[id_anillo])

    def esta_gastado(self, id_anillo):
        """True si un anillo con durabilidad no está al máximo (otro igual lo repararía)."""
        if ("durabilidad" not in ANILLOS[id_anillo] or id_anillo not in self.anillos
                or ANILLOS[id_anillo].get("recargable")):     # el luminoso se recarga con energía
            return False
        return self.durabilidad_actual(id_anillo) < self.durabilidad_max(id_anillo)

    def durabilidad_actual(self, id_anillo):
        """Durabilidad que le queda (sin registrar = entera, p. ej. si el nivel se puso a mano)."""
        return self.durabilidad.get(id_anillo, self.durabilidad_max(id_anillo))

    def esta_roto(self, id_anillo):
        return (id_anillo in self.anillos and "durabilidad" in ANILLOS[id_anillo]
                and self.durabilidad_actual(id_anillo) <= 0)

    def desgastar(self, id_anillo, cantidad):
        """Gasta durabilidad de un anillo equipado. Devuelve True si se acaba de romper."""
        if self.esta_roto(id_anillo):
            return False
        self.durabilidad[id_anillo] = max(0.0, round(self.durabilidad_actual(id_anillo) - cantidad, 3))
        return self.durabilidad[id_anillo] <= 0

    def recargar(self, id_anillo):
        """Anillo recargable (luminoso): vuelve a su durabilidad máxima."""
        self.durabilidad[id_anillo] = self.durabilidad_max(id_anillo)

    def puede_recargar(self, id_anillo):
        return (id_anillo in self.anillos and ANILLOS[id_anillo].get("recargable", False)
                and self.durabilidad_actual(id_anillo) < self.durabilidad_max(id_anillo))

    # ---- Anillos permanentes (brújula y luminoso): no se pierden al morir
    def permanentes(self):
        """{id: (nivel, equipado, durabilidad o None)} de los anillos que sobreviven a la muerte."""
        return {a: (n, self.esta_equipado(a), self.durabilidad_actual(a) if "durabilidad" in ANILLOS[a] else None)
                for a, n in self.anillos.items() if ANILLOS[a].get("permanente")}

    def conservar(self, permanentes):
        """Devuelve a esta colección los permanentes de otra vida: el nivel más alto de las dos (con
        la mayor durabilidad, sin pasar del máximo) y, si estaba equipado y hay un hueco libre, lo
        vuelve a equipar."""
        for a, (n, equipado, durabilidad) in permanentes.items():
            otra = self.durabilidad_actual(a) if a in self.anillos and durabilidad is not None else 0
            self.anillos[a] = max(n, self.anillos.get(a, 0))
            if durabilidad is not None:
                self.durabilidad[a] = min(max(durabilidad, otra), self.durabilidad_max(a))
            if equipado and not self.esta_equipado(a) and None in self.huecos:
                self.huecos[self.huecos.index(None)] = a

    def agregar_totem(self):
        """'nuevo' / 'mas' o 'maximo' (ya tienes 5: devuelve monedas)."""
        if self.totems >= TOTEM_MAX:
            return "maximo"
        self.totems += 1
        return "nuevo" if self.totems == 1 else "mas"

    def agregar_campamento(self):
        """'nuevo' / 'mas' o 'maximo' (ya tienes CAMPAMENTO_MAX)."""
        if self.campamentos >= CAMPAMENTO_MAX:
            return "maximo"
        self.campamentos += 1
        return "nuevo" if self.campamentos == 1 else "mas"

    def usar_campamento(self):
        """Gasta un campamento rápido. False si no te queda ninguno."""
        if self.campamentos <= 0:
            return False
        self.campamentos -= 1
        return True

    def agregar_pluma(self):
        """'nuevo' / 'mas' o 'maximo' (ya tienes PLUMA_MAX)."""
        if self.plumas >= PLUMA_MAX:
            return "maximo"
        self.plumas += 1
        return "nuevo" if self.plumas == 1 else "mas"

    def usar_pluma(self):
        """Gasta una pluma de cuervo. False si no te queda ninguna."""
        if self.plumas <= 0:
            return False
        self.plumas -= 1
        return True

    def agregar_roto(self):
        self.anillos_rotos += 1

    def romper_anillo(self, id_anillo):
        """El anillo se pierde y deja un Anillo roto."""
        del self.anillos[id_anillo]
        if id_anillo in self.huecos:
            self.huecos[self.huecos.index(id_anillo)] = None
        self.agregar_roto()

    def vender_rotos(self, cantidad):
        """Quita hasta 'cantidad' anillos rotos y devuelve cuántos quitó."""
        vendidos = max(0, min(cantidad, self.anillos_rotos))
        self.anillos_rotos -= vendidos
        return vendidos

    # ---- Huecos según el nivel
    def ajustar_huecos(self, cantidad):
        """Deja 'cantidad' huecos. Si sobran anillos equipados se juntan a la izquierda y se quitan los
        de los últimos huecos (vuelven a la colección). Devuelve los que se quitaron."""
        if cantidad >= len(self.huecos):
            self.huecos += [None] * (cantidad - len(self.huecos))
            return []
        puestos = self.equipados()
        self.huecos = puestos[:cantidad] + [None] * max(0, cantidad - len(puestos))
        return puestos[cantidad:]

    # ---- Equipar
    def equipados(self):
        return [h for h in self.huecos if h is not None]

    def esta_equipado(self, id_obj):
        return id_obj in self.huecos

    def motivo_no_equipar(self, id_obj):
        """None si se puede equipar; si no, el motivo (texto para la interfaz)."""
        if self.esta_equipado(id_obj):
            return "Ya está equipado"
        if None not in self.huecos:
            return f"Los {len(self.huecos)} huecos están ocupados: quita uno primero"
        if id_obj == TOTEM:
            return None if self.totems > 0 else "No tienes tótems"
        if id_obj not in self.anillos:
            return "No tienes ese anillo"
        rareza = ANILLOS[id_obj]["rareza"]
        tope = MAX_EQUIPADOS_RAREZA.get(rareza)
        if tope is not None:
            n = sum(1 for h in self.equipados() if h != TOTEM and ANILLOS[h]["rareza"] == rareza)
            if n >= tope:
                nombre = PLURAL_RAREZA[rareza] if tope > 1 else NOMBRE_RAREZA[rareza].lower()
                return f"Solo puedes equipar {tope} {nombre} a la vez"
        return None

    def equipar(self, id_obj):
        motivo = self.motivo_no_equipar(id_obj)
        if motivo is not None:
            return False, motivo
        self.huecos[self.huecos.index(None)] = id_obj
        return True, None

    def quitar(self, hueco):
        if 0 <= hueco < len(self.huecos):
            self.huecos[hueco] = None

    # ---- Tótem
    def usar_totem(self):
        """Al morir: si el tótem está equipado y queda alguno, gasta uno y devuelve True."""
        if TOTEM not in self.huecos or self.totems <= 0:
            return False
        self.totems -= 1
        if self.totems == 0:
            self.huecos[self.huecos.index(TOTEM)] = None
        return True

    # ---- Efectos
    def bonos(self):
        """Suma de los efectos de los anillos equipados."""
        total = {}
        for h in self.equipados():
            if h == TOTEM or self.esta_roto(h):
                continue
            d = ANILLOS[h]
            for clave, valor in d["efecto"](self.anillos[h]).items():
                if isinstance(valor, tuple):           # regen_vida, concentracion, furia: no se suman
                    total[clave] = valor
                else:
                    total[clave] = round(total.get(clave, 0) + valor, 4)
        return total


def texto_resultado(resultado, estaba_roto=False):
    """Texto corto de lo que pasó al conseguir un anillo (agregar_anillo)."""
    texto = {"nuevo": "conseguido", "mejorado": "mejorado", "reparado": "reparado", "maximo": "al máximo"}[resultado]
    return texto + " y reparado" if resultado == "mejorado" and estaba_roto else texto


def texto_efecto(id_obj, nivel):
    if id_obj == TOTEM:
        return "Si mueres con él equipado, gastas 1, vuelves al centro y no pierdes nada"
    return ANILLOS[id_obj]["texto"](nivel)


# ---------------------------------------------------------------- Dibujo
def _dibujar_grietas(pantalla, cx, cy, radio, grosor, color):
    """Grietas en zigzag que atraviesan el aro (anillos rotos)."""
    for ang in (math.radians(55), math.radians(200), math.radians(320)):
        ux, uy = math.cos(ang), -math.sin(ang)
        px, py = -uy, ux
        fuera, dentro = radio + 1, radio - grosor - 1
        medio = (fuera + dentro) / 2
        puntos = [(cx + ux * fuera, cy + uy * fuera),
                  (cx + ux * medio + px * 2, cy + uy * medio + py * 2),
                  (cx + ux * dentro - px, cy + uy * dentro - py)]
        pygame.draw.lines(pantalla, color, False, [(round(x), round(y)) for x, y in puntos], 2)


def _dibujar_halo(pantalla, cx, cy, radio, tiempo, color=BLANCO_BRILLANTE):
    """Brillo que late alrededor del anillo luminoso encendido (y del Pacto Botánico en el bosque)."""
    r = radio * 2
    capa = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
    pulso = 0.75 + 0.25 * math.sin(tiempo * 3)
    for k in range(4, 0, -1):
        pygame.draw.circle(capa, (*color, round(22 * pulso * (5 - k))), (r, r), round(radio + (r - radio) * k / 4))
    pantalla.blit(capa, (cx - r, cy - r))


def dibujar_anillo(pantalla, centro, radio, id_anillo, tiempo=0.0, gastado=False):
    """Anillo visto de frente: aro grueso con su color (o sus colores por tramos). 'gastado': un
    anillo con durabilidad que se quedó sin ella: más oscuro, sin brillo y con grietas (perdió su
    magia hasta que otro igual lo repare)."""
    colores = ANILLOS[id_anillo]["colores"]
    if gastado:
        colores = tuple(tuple(round(c * OSCURECER_GASTADO) for c in col) for col in colores)
    elif id_anillo == PACTO and not PACTO_ENCENDIDO:          # fuera del bosque se ve apagado
        colores = tuple(tuple(round(c * 0.55) for c in col) for col in colores)
    cx, cy = centro
    grosor = max(3, radio // 3)
    if id_anillo == LUMINOSO and not gastado:
        _dibujar_halo(pantalla, cx, cy, radio, tiempo)
    elif id_anillo == PACTO and PACTO_ENCENDIDO:
        _dibujar_halo(pantalla, cx, cy, radio, tiempo, VERDE_MENTA)
    # sombra
    pygame.draw.circle(pantalla, (10, 12, 16), (cx + 2, cy + 3), radio, grosor)
    if len(colores) == 1:
        pygame.draw.circle(pantalla, colores[0], (cx, cy), radio, grosor)
    else:
        n = len(colores)
        rect = pygame.Rect(cx - radio, cy - radio, radio * 2, radio * 2)
        for i, col in enumerate(colores):
            a0 = math.tau * i / n
            a1 = math.tau * (i + 1) / n
            pygame.draw.arc(pantalla, col, rect, a0, a1 + 0.05, grosor)
    # contorno claro para que el azul marino se vea en fondo oscuro
    pygame.draw.circle(pantalla, (200, 205, 220), (cx, cy), radio, 1)
    pygame.draw.circle(pantalla, (60, 64, 76), (cx, cy), radio - grosor, 1)
    recargable = ANILLOS[id_anillo].get("recargable", False)
    if gastado and not recargable:
        _dibujar_grietas(pantalla, cx, cy, radio, grosor, COLOR_GRIETA_GASTADO)
    elif not gastado:
        # brillo
        pygame.draw.arc(pantalla, (255, 255, 255), pygame.Rect(cx - radio + 2, cy - radio + 2, radio * 2 - 4, radio * 2 - 4),
                        math.radians(100), math.radians(150), 2)
    rareza = ANILLOS[id_anillo]["rareza"]
    con_gema = {EPICO: CELESTE, LEGENDARIO: DORADO, TRASCENDENTAL: BLANCO}
    if gastado and rareza in con_gema:
        pygame.draw.circle(pantalla, (70, 70, 76), (cx, cy - radio), max(3, radio // 4))     # gema apagada
    elif rareza in con_gema:
        # gema arriba
        pulso = 1 + int(abs(math.sin(tiempo * 3)) * 2)
        pygame.draw.circle(pantalla, con_gema[rareza], (cx, cy - radio), max(3, radio // 4) + pulso // 2)
        pygame.draw.circle(pantalla, (255, 255, 255), (cx - 1, cy - radio - 1), 1)


def dibujar_totem(pantalla, centro, radio):
    """Tótem de vida: pequeño tótem tallado verde con ojos dorados."""
    cx, cy = centro
    ancho = radio
    alto = int(radio * 1.8)
    cuerpo = pygame.Rect(cx - ancho // 2, cy - alto // 2, ancho, alto)
    pygame.draw.rect(pantalla, (10, 12, 16), cuerpo.move(2, 3), border_radius=4)
    pygame.draw.rect(pantalla, COLOR_TOTEM, cuerpo, border_radius=4)
    pygame.draw.rect(pantalla, (40, 110, 60), cuerpo, width=2, border_radius=4)
    # alas
    pygame.draw.polygon(pantalla, (60, 160, 90), [(cuerpo.left, cy - alto // 6), (cuerpo.left - ancho // 2, cy - alto // 3),
                                                   (cuerpo.left, cy)])
    pygame.draw.polygon(pantalla, (60, 160, 90), [(cuerpo.right, cy - alto // 6), (cuerpo.right + ancho // 2, cy - alto // 3),
                                                   (cuerpo.right, cy)])
    # ojos y boca
    pygame.draw.circle(pantalla, DORADO, (cx - ancho // 5, cy - alto // 5), max(2, radio // 7))
    pygame.draw.circle(pantalla, DORADO, (cx + ancho // 5, cy - alto // 5), max(2, radio // 7))
    pygame.draw.line(pantalla, (30, 70, 40), (cx - ancho // 4, cy + alto // 8), (cx + ancho // 4, cy + alto // 8), 2)


def dibujar_anillo_roto(pantalla, centro, radio):
    """Anillo roto del Gacha (no se repara, solo se vende): aro abierto de hierro oxidado, con
    manchas de óxido y grietas."""
    cx, cy = centro
    grosor = max(3, radio // 3)
    rect = pygame.Rect(cx - radio, cy - radio, radio * 2, radio * 2)
    pygame.draw.arc(pantalla, (10, 12, 16), rect.move(2, 3), 0.5, math.tau - 0.3, grosor)
    pygame.draw.arc(pantalla, COLOR_ROTO, rect, 0.5, math.tau - 0.3, grosor)
    r_medio = radio - grosor / 2
    for ang in (1.0, 2.1, 3.3, 4.4, 5.4):           # manchas de óxido
        pygame.draw.circle(pantalla, COLOR_OXIDO_OSCURO,
                           (round(cx + math.cos(ang) * r_medio), round(cy - math.sin(ang) * r_medio)), max(1, grosor // 3))
    _dibujar_grietas(pantalla, cx, cy, radio, grosor, COLOR_GRIETA)


def dibujar_campamento(pantalla, centro, radio):
    """Campamento rápido: tienda triangular con una hoguera al lado."""
    cx, cy = centro
    base = cy + radio * 0.7
    tienda = [(cx - radio, base), (cx + radio * 0.6, base), (cx - radio * 0.2, cy - radio * 0.8)]
    pygame.draw.polygon(pantalla, COLOR_CAMPAMENTO, tienda)
    pygame.draw.polygon(pantalla, (120, 70, 30), tienda, 2)
    pygame.draw.polygon(pantalla, (60, 34, 16), [(cx - radio * 0.35, base), (cx - radio * 0.05, base),
                                                 (cx - radio * 0.2, cy)])
    fx, fy = round(cx + radio * 0.85), round(base - 3)
    pygame.draw.line(pantalla, (110, 70, 40), (fx - 4, fy + 2), (fx + 4, fy - 1), 2)
    pygame.draw.circle(pantalla, (255, 150, 40), (fx, fy - 3), max(2, radio // 6))
    pygame.draw.circle(pantalla, (255, 230, 120), (fx, fy - 3), max(1, radio // 10))


def dibujar_pluma(pantalla, centro, radio):
    """Pluma de cuervo: pluma negra inclinada con una franja morada en medio."""
    cx, cy = centro
    eje = pygame.Vector2(0.55, -1).normalize()
    lado = pygame.Vector2(-eje.y, eje.x)
    punta, base = pygame.Vector2(cx, cy) + eje * radio, pygame.Vector2(cx, cy) - eje * radio
    contorno = [punta, pygame.Vector2(cx, cy) + lado * radio * 0.45, base + eje * radio * 0.3,
                pygame.Vector2(cx, cy) - lado * radio * 0.45]
    pygame.draw.polygon(pantalla, COLOR_PLUMA_NEGRO, contorno)
    pygame.draw.polygon(pantalla, COLOR_PLUMA, [punta - eje * radio * 0.5, pygame.Vector2(cx, cy) + lado * radio * 0.2,
                                                base + eje * radio * 0.6, pygame.Vector2(cx, cy) - lado * radio * 0.2])
    pygame.draw.line(pantalla, (70, 60, 80), base, punta, 1)          # cañón


def dibujar_objeto(pantalla, centro, radio, id_obj, tiempo=0.0, gastado=False):
    if id_obj == TOTEM:
        dibujar_totem(pantalla, centro, radio)
    else:
        dibujar_anillo(pantalla, centro, radio, id_obj, tiempo, gastado)


def nombre_objeto(id_obj):
    return "Tótem de vida" if id_obj == TOTEM else ANILLOS[id_obj]["nombre"]


def color_objeto(id_obj):
    return COLOR_TOTEM if id_obj == TOTEM else COLOR_RAREZA[ANILLOS[id_obj]["rareza"]]
