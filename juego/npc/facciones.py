"""Facciones (Fase 5 del plan de NPC): odio entre razas y relacion de cada raza con la fauna.

Todo lo ajustable esta aqui:
- ODIO: probabilidad de que una raza empiece una pelea "sin razon" con otra cada vez que se tira
  (ODIO_CADA s, si estan a la vista a ODIO_DISTANCIA px y ninguno esta peleando ya). Los
  semihumanos odian segun su tipo (lobo, conejo, oso, cocodrilo); el odio "hacia semihumanos" de
  elfos y enanos vale igual para los 4 tipos (respuesta del 01/12/2026). El jugador cuenta como
  humano. Los humanos y el guardian no odian a nadie: solo se defienden.
- Fuego amigo: las armas y habilidades de un NPC no hieren a los de su raza (01/12/2026).
- Fauna: los elfos solo atacan animales hostiles; los enanos no atacan osos ni los osos a ellos;
  ningun animal ataca al guardian. El resto, como el jugador.
- Lo que no es un personaje (sombras, maniqui, vendedores, tumba) solo es objetivo de un NPC si
  le ha atacado (01/12/2026): maniqui, vendedores y tumba nunca le atacan.
"""
import random

HUMANOS, SEMIHUMANOS, ELFOS, ENANOS, GUARDIAN = "Humanos", "Semihumanos", "Elfos", "Enanos", "Guardian"
TIPOS_SEMIHUMANO = ("lobo", "conejo", "oso", "cocodrilo")

# Odio de cada raza (o "Semihumanos:tipo") hacia cada raza. Lo que no aparece es 0.
ODIO = {
    "Semihumanos:lobo": {HUMANOS: 0.40, ELFOS: 0.0, ENANOS: 0.05},
    "Semihumanos:conejo": {HUMANOS: 0.05, ELFOS: 0.0, ENANOS: 0.05},
    "Semihumanos:oso": {HUMANOS: 0.20, ELFOS: 0.0, ENANOS: 0.05},
    "Semihumanos:cocodrilo": {HUMANOS: 0.20, ELFOS: 0.0, ENANOS: 0.05},
    ELFOS: {HUMANOS: 0.30, ENANOS: 0.20, SEMIHUMANOS: 0.0},
    "Elfos:frio": {HUMANOS: 0.60, ENANOS: 0.20, SEMIHUMANOS: 0.0},     # Mapa Elfico (09/12/2026)
    "Elfos:oscuro": {HUMANOS: 1.00, ENANOS: 0.20, SEMIHUMANOS: 0.0},
    ENANOS: {HUMANOS: 0.10, ELFOS: 0.30, SEMIHUMANOS: 0.10},
    HUMANOS: {},
    GUARDIAN: {},
}
ODIO_CADA = 5.0                 # s entre dos tiradas de odio
ODIO_DISTANCIA = 400            # px: "a la vista"

OSOS = ("Oso", "OsoBlanco")                # los enanos y los osos no se atacan
ANIMALES_HOSTILES = OSOS + ("Lobo", "LoboSolitario", "Cocodrilo", "SlimePequeno", "Slime", "GranSlime", "RanaVenenosa",
                            "Goblin", "GoblinArquero", "GoblinMago", "GoblinGeneral", "Ogro", "OgroGeneral", "LoboMascota",
                            "TigreBlanco", "ClonTigre", "Minotauro", "DemonioBajo", "DemonioSuperior", "Dragon", "Golem",
                            "SlimeUmbrio", "EspirituMaligno", "Esqueleto", "MicelioInfectado", "AbominacionFungica",
                            "MicelioInvocado")
# Monstruos florales que respetan a una raza (y esa raza a ellos): ni se atacan (08/12/2026)
RESPETO_FLORAL = {"PlantaCarnivora": (ELFOS,), "EverTree": (ELFOS, SEMIHUMANOS),
                  "MicelioInfectado": (ELFOS, SEMIHUMANOS), "AbominacionFungica": (ELFOS, SEMIHUMANOS),
                  "MicelioInvocado": (ELFOS, SEMIHUMANOS)}


def raza_de(p):
    """Raza de un personaje; el jugador (y cualquier personaje sin raza) cuenta como humano."""
    return getattr(p, "raza", None) or HUMANOS


def clave_odio(p):
    if getattr(p, "clave_odio", None):          # variantes de elfo del Mapa Elfico
        return p.clave_odio
    raza = raza_de(p)
    if raza == SEMIHUMANOS:
        return "%s:%s" % (raza, getattr(p, "tipo_raza", "lobo"))
    return raza


def odio(de, hacia):
    """Probabilidad de que 'de' empiece una pelea con 'hacia' en una tirada."""
    return ODIO.get(clave_odio(de), {}).get(raza_de(hacia), 0.0)


def tirar_odio(de, hacia, rng=random):
    p = odio(de, hacia)
    return p > 0 and rng.random() < p


def misma_raza(a, b):
    """Dos NPC de la misma raza (el jugador no cuenta: un humano NPC se defiende de el)."""
    ra, rb = getattr(a, "raza", None), getattr(b, "raza", None)
    return ra is not None and ra == rb


def puede_atacar_animal(p, animal):
    """¿Este personaje ataca (o hiere) a este animal?"""
    raza = raza_de(p)
    especie = type(animal).__name__
    if getattr(p, "aliado_monstruos", False) and getattr(animal, "es_monstruo", False):
        return False                            # elfos oscuros: ni atacan monstruos ni ellos a ellos
    if raza in RESPETO_FLORAL.get(especie, ()):
        return False
    if raza == ELFOS:
        return especie in ANIMALES_HOSTILES
    if raza == ENANOS:
        return especie not in OSOS
    return True


def animal_puede_atacar(especie, objetivo):
    """¿Un animal de esta especie (nombre de su clase, o None: cualquiera) ataca a este objetivo?"""
    raza = getattr(objetivo, "raza", None)
    if raza == GUARDIAN:
        return False
    if raza == ENANOS and especie in OSOS:
        return False
    return True


def objetivos_de_especie(especie, objetivos):
    """Los objetivos que puede atacar un animal de esta especie (filtro para la fauna)."""
    return [o for o in objetivos if animal_puede_atacar(especie, o)]
