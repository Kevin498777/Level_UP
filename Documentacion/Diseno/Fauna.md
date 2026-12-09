# LEVEL_UP — Fauna del mundo

> Documento de información (no técnico) sobre los animales del mundo.
> Pensado como contexto de referencia para la IA y para el equipo.
> Actualizado: 3 de diciembre de 2026.

---

## Resumen

La fauna se divide en cuatro grupos según su comportamiento. Toda la fauna se
genera y se actualiza **solo cerca de la cámara** (lo que queda fuera de pantalla
no consume rendimiento), aunque las poblaciones "globales" (venados, jabalíes,
zorros) existen repartidas por todo el mundo.

**Reglas comunes de la fauna con vida** (pasivas y neutrales: conejo, venado,
jabalí, zorro):

- Tienen **hitbox sólido**: el jugador y las demás criaturas no las atraviesan.
- Tienen **vida** con **barra** visible cuando están heridas.
- **Reciben daño de todo**: armas cuerpo a cuerpo, arco/proyectiles, todas las
  habilidades con daño (Cortar, Onda Sonora, Aura Eléctrica, quemadura, veneno,
  desangrado…) y las **mascotas** (invocaciones de sombra).
- La **telaraña** de la Sombra Araña las **inmoviliza**.
- Al **golpearlas con un arma** son **empujadas** (puntos de empuje × 6 px).
- **Sigilo:** si el jugador está **oculto en un arbusto** o en **Paso 0**
  (indetectable), **ningún animal** lo detecta — los pasivos no huyen de él, los
  neutrales no reaccionan y los hostiles no lo persiguen.

---

## Fase 1 — Fauna ambiental (sin colisión, pura vida visual)

### Mariposas y luciérnagas
- **Dónde:** revolotean sobre praderas, con más densidad cerca de las flores.
- **Aspecto:** dos alitas que aletean en colores variados (blanco, amarillo,
  naranja, azul, rosa). **De noche** solo hay **luciérnagas** (un punto ámbar
  con un halo suave) y de día solo mariposas (desde el 01/12/2026).
- **Comportamiento:** te ignoran por completo. Población dinámica alrededor de la
  cámara, con un máximo de **6** visibles a la vez.

### Pájaros
- **Dónde:** posados sobre la copa de aproximadamente **1 de cada 5 árboles** de
  los bosques.
- **Aspecto:** silueta pequeña posada; en vuelo, una "V" que aletea.
- **Comportamiento:** alzan el vuelo si te acercas a **120 px** y **regresan a su
  árbol** cuando te alejas.

### Peces
- **Dónde:** dentro de los lagos medianos y grandes (radio ≥ 120), de **2 a 5**
  por lago.
- **Aspecto:** una **sombra ovalada** oscura justo bajo la superficie del agua
  (no se ve el pez, solo su sombra).
- **Comportamiento:** nadan en curvas sin salir del lago; si entras al agua cerca,
  se **dispersan** un momento.

### Ranas
- **Dónde:** en los lagos medianos y grandes, de **1 a 3** por lago. Aparecen en
  la **orilla** o, con un 50% de probabilidad, **encima de un nenúfar**.
- **Aspecto:** cuerpo verde con dos ojos; da pequeños saltos.
- **Comportamiento:** están quietas dando saltitos; si te acercas a **72 px**
  **saltan al agua y se sumergen** unos segundos, luego reaparecen.

---

## Fase 2 — Fauna pasiva (huye de ti y de tus sombras)

La fauna pasiva huye de la **amenaza más cercana**: el jugador, cualquiera de tus
**sombras** (invocaciones) y los **zorros hambrientos** visibles.

### Conejo salvaje
- **Vida:** 5 a 20.
- **Aspecto:** conejo natural (gris/café) con orejas largas y cola blanca.
- **Madrigueras:** hay **15 madrigueras** por mundo, situadas en el **bioma de
  pasto alto**. Cada madriguera alberga de **2 a 10** conejos.
- **Comportamiento:** deambulan alrededor de su madriguera en un radio amplio
  (180 a 320 px, se separan de forma progresiva). Si ven una amenaza a menos de
  **100 px**, **huyen a su madriguera** y se **esconden 60 s** antes de volver a
  salir. Si dejan de perseguirlos, retoman el deambular sin volver obligados.
- **Reproducción:** si una madriguera tiene **2 o más** conejos vivos, cada **30 s**
  nace **+1**, sin superar el máximo de la madriguera (10).
- **Madriguera vacía:** si se queda sin conejos, **desaparece** y aparece otra en
  otro pastizal (fuera de tu vista) con **2 a 10** conejos nuevos.
- **Velocidad:** paseo 45, huida 160.

### Venado / ciervo
- **Vida:** 20 a 40. Es de los **pocos que se regeneran**: **+1 de vida cada 2 s**
  después de recibir daño.
- **Aspecto:** cuerpo café con patas, cuello y cabeza; algunos con cornamenta.
  Más grande que el conejo.
- **Población:** **70** repartidos por todo el mundo (muy dispersos).
- **Comportamiento:** muy tímido; pasta tranquilo y **huye lejos** si una amenaza
  entra a menos de **160 px**.
- **Reproducción:** si hay **2 o más** venados en el mundo, cada **60 s** nace
  **+1** junto a otro venado, sin pasar de 50.
- **Velocidad:** paseo 40, huida 235.

---

## Fase 3 — Fauna neutral (te ignora, pero reacciona si la provocas)

### Jabalí
- **Vida:** 40 a 70. Resistente.
- **Aspecto:** cuerpo robusto marrón con colmillo; los **ojos se ponen rojos**
  mientras está en rabia.
- **Población:** **40** repartidos por los bosques del mundo.
- **Comportamiento:** neutral; te ignora mientras no lo golpees. Al recibir un
  golpe entra en **estado de RABIA** durante **6 s**: se mueve de forma
  **errática** y **embiste a quien lo golpeó** (jugador o sombra), haciendo **10 a
  18 de daño** y un **empuje muy alto (40 puntos)**. Si recibe otro golpe, su
  atención se **redirige** al nuevo atacante. Pasados los 6 s, **sale corriendo
  del jugador**; si le vuelven a pegar, entra en rabia otra vez.
- **Reproducción:** igual que el venado (cada 60 s si hay 2 o más, hasta 20).
- **Velocidad:** paseo 30, rabia 195, huida 175.

### Zorro
- **Vida:** 15 a 30.
- **Aspecto:** cuerpo naranja con orejas puntiagudas, hocico y cola de punta
  blanca.
- **Población:** **30** repartidos por el mapa.
- **Comportamiento base:** neutral; ronda manteniendo distancia. Si lo
  **acorralas** (a menos de 45 px) o lo **golpeas**, **muerde** a esa amenaza
  (**5 a 10 de daño**) y huye.

El zorro tiene **tres pasivas**:

1. **Cacería / robo de velocidad (siempre acierta).** Cuando fija un objetivo
   (un conejo que caza, o el jugador/sombra que lo golpeó o acorraló), le **roba
   un 30% de velocidad**: el objetivo queda **30% más lento** y el zorro **30%
   más rápido**. El robo afecta a **un solo objetivo a la vez** y es
   **permanente**: dura hasta que el **zorro muere** o hasta que **dejas de ser su
   objetivo**, es decir cuando **sales de su vista** (unos 500 px, prácticamente
   cuando deja de verse en tu pantalla). El zorro sigue robando **incluso mientras
   huye** de ti.

2. **Hambre y caza de conejos.** Al zorro le da **hambre cada 5 minutos**. Cuando
   tiene hambre, busca al **conejo más cercano** (dentro de 450 px), lo **persigue**
   (aplicando el robo de velocidad, así lo alcanza) y lo **mata al instante** al
   tocarlo, llenándose (reinicia el hambre). No muere de hambre, pero mientras la
   tiene, caza. Si el conejo **escapa** (se esconde en su madriguera), el zorro
   **suelta el robo** y se **aleja de la madriguera**.

3. **Paso 0 (invisibilidad total).** Tiene una recarga de **10 s**. Cuando la
   recarga está lista y el zorro **detecta** algo (un conejo, el jugador o una
   sombra), hace **un tiro del 30%**: si sale, se vuelve **completamente invisible
   durante 5 s** — no se dibuja y **nada puede detectarlo ni tocarlo** (ni el
   conejo huye de él, ni el jugador puede golpearlo). Si el tiro falla, reinicia la
   recarga de 10 s. Puede activarlo también mientras corre. Al activarlo **se
   desvanece en 0.4 s** (y reaparece con el mismo fundido), pero deja de poder
   tocarse desde el primer instante.
- **Reaparición:** cada **3 min** aparece un zorro nuevo en el mundo (fuera de tu
  vista) y cada **2 min** nace **+1** junto a otro si quedan 2 o más, sin pasar
  de 15.
- **Velocidad:** paseo 42, correr 150 (×1.3 mientras roba velocidad).

---

## Fase 4 — Fauna hostil (te caza)

### Lobo (en manada)
- **Manada de 4 lobos:** 1 **alfa** (vida 40, daño 15, 30% de desangrado) y 3
  normales (vida 25, daño 8, 10% de desangrado). Hay **8 manadas** por mundo,
  en los bosques.
- **Aspecto:** cuerpo gris con orejas puntiagudas y cola; el **alfa** es más
  grande y oscuro, con ojos amarillos y una marca sobre la cabeza.
- **Hostil:** si la manada **ve al jugador** (a 250 px, estando detectable), se
  **alerta** y lo **persigue hasta matarlo**, mordiendo (daño + posible
  **desangrado**; cada lobo muerde como mucho **una vez cada 2 s**). Ataca también a las **sombras** que se acerquen, siempre a la
  **amenaza más cercana**. Pierde el rastro si te alejas más de 600 px o te
  vuelves indetectable.
- **Retirada:** si la manada queda reducida a **1 lobo**, ese lobo **huye** del
  jugador con la **velocidad aumentada**.
- **Hambre compartida (cada 6 min):** si tiene hambre y no está en combate,
  **caza conejos y venados**; con que **un** lobo mate a una presa, **toda la
  manada** sacia el hambre. Aunque no tengan hambre, atacan al jugador o a las
  sombras que se acerquen o los ataquen.
- **Crecimiento:** cada **1 min**, si no está en combate, la manada gana **+1
  lobo** (hasta 4). Al llegar a 4 sin alfa, **uno evoluciona a alfa** (gana su
  vida, daño, desangrado y aspecto).
- **Manada nueva:** si la exterminas, al minuto **se inicia otra con 2 lobos en
  otro bosque** (a más de 1500 px y fuera de tu vista), que crece igual. Siempre
  hay como máximo **8 manadas**.
- **Velocidad:** paseo 40, persecución 165, retirada 210.

### Lobo solitario
- **Lobo único con la fuerza de un alfa:** vida **40**, mordida **15** (una cada
  2 s) con **20 %** de desangrado. No forma manada. Ojos rojos siempre, cuerpo gris
  oscuro.
- **Población:** siempre hay **6** repartidos por el mapa; **1 min** después de
  morir aparece otro (fuera de tu vista).
- **Hostil:** te detecta a **200 px** (la manada a 250), te persigue (165) y pierde
  el rastro a más de 600 px o si te vuelves indetectable.
- **Onda sonora:** en combate, cada **10 s** lanza una onda (radio 200) que te hace
  **5 de daño mágico** y te ralentiza un **10 %** durante 2 s.
- **Recompensa:** **10 XP** y **10 monedas** fijas (ver `sistema_xp.md`).

### Oso (en su cueva, roca gigante)
- **Tanque territorial:** vida **150**, muy resistente, lento pero demoledor.
  Hay **12 osos** por mundo; cada uno vive en una **roca gigante** que hace de
  su **cueva**.
- **Aspecto:** cuerpo grande marrón con orejas redondas y hocico; ojos rojos al
  atacar.
- **Zarpazo:** daño **15–25** (físico) **+ empuje fuerte**, y además **resta un
  30% extra directo al escudo** del jugador.
- **Territorial:** se enfurece si te acercas mucho a él o a su cueva (~180 px) o
  lo golpeas, y te **caza a zarpazos** mientras estés en su territorio (~1000 px);
  si te alejas, **regresa a su cueva**.
- **Rugido:** al alertarse (y cada 10 s en combate) lanza una **onda de choque**
  que te **ralentiza** (~30% por 2 s) y te hace **10 de daño mágico** (lo frena el
  escudo mágico).
- **Guarida:** vive metido en su cueva — ahí es **intocable** y se **regenera**.
  Sale si te detecta (**emboscada**) y, además, **cada 1 minuto sale 10 s** a
  acercarse al **lago más cercano** a "pescar" y vuelve.
- **Entrada de la cueva:** la roca del oso tiene una **entrada oscura** dibujada
  que la distingue de una roca normal. Las cuevas y la direccion de su entrada son
  parte del terreno fijo (`mundo.generar_terreno`): son las mismas en cada partida. La
  boca se calcula sobre el borde real de la roca cuadrada (`Oso.cueva_borde`), asi la
  entrada, la salida del oso y los orbes nunca quedan dentro de la roca (27/11/2026).
- **Orbe de la cueva:** solo se puede **entrar a la cueva cuando el oso muere**.
  Al llegar a la entrada, el **mapa se oscurece** (simula estar dentro de la cueva)
  y recoges un **orbe que cura +20** de vida y da **+2 XP** (un solo uso). En la
  boca de la cueva hay además un **orbe de XP (+5 XP)** y, con un **50 %** de
  probabilidad, un **orbe Gacha** dorado: al recogerlo gira una **ruleta gratis
  solo de anillos** (ver `Gacha_Talismanes.md`). Los orbes aparecen también si el oso muere por un
  efecto (desangrado, quemadura, veneno).
- **Reaparición:** **3 min** después de morir aparece un **oso nuevo en su
  cueva** (si no estás dentro). La cueva no se puede destruir: ni Cortar ni Estrella Ígnea
  la rompen. El orbe que no recogiste se pierde.
- **Velocidad:** lento (paseo 90, persecución 120).

### Cocodrilo (zona profunda del lago)
- **Depredador de emboscada acuática:** vive en la **zona profunda peligrosa** de
  los lagos grandes (**2 por lago**, **3** si el lago es muy grande, radio ≥ 600). Vida **70** y un **escudo físico de 30** con
  las mismas reglas que el del jugador (absorbe parte del daño físico y se
  regenera).
- **Acecho sumergido:** mientras espera es **intocable** — solo se ven una sombra
  y sus ojos sobre el agua. Patrulla el lago (temáticamente "caza" peces/ranas,
  que reaparecen).
- **Emboscada:** solo te detecta si **entras a la zona profunda peligrosa** del
  lago (el centro); entonces **emerge** y muerde fuerte (**18–30** + empuje).
  Solo es vulnerable mientras está emergido. Si una **mascota** (sombra) lo
  daña, **cambia de objetivo** y ataca al atacante.
- **Veloz en el agua, lento en tierra:** te persigue muy rápido dentro del lago y
  sale un poco a la orilla, pero en tierra es lento; si te alejas del lago, **vuelve
  a sumergirse**.
- **Velocidad:** agua 210, tierra 65.
- **Agua evaporada:** la explosión de Estrella Ígnea seca el agua que toca para
  siempre; esa zona ya no cuenta como lago (tampoco para el cocodrilo).

---

## Aparición por nivel y monstruos (03/12/2026)

Cuenta el **nivel más alto que has alcanzado** en la partida: al morir, el mundo no retrocede. Lo nuevo aparece fuera de tu vista.

| Nivel | Especies |
|---|---|
| 1 | Conejo, venado, zorro, jabalí, oso, slime pequeño |
| 5 | Lobos y alfa, cocodrilo, slime, Gran Slime, rana venenosa, armadillo mágico, goblin y goblin arquero |
| 7 | Lobo solitario, goblin mágico |
| 10 | Goblin General, oso blanco |
| 12 | Ogros con sus lobos, tigre blanco, espíritus elementales |
| 15 | Ogro General, minotauro |
| 30 | Demonio de rango bajo, dragón, golem del infinito |
| 35 | Demonio de rango superior |

| Monstruo | Vida | Daño | Vel. | Escudo F / M | Cantidad |
|---|---|---|---|---|---|
| Slime pequeño | 10 | 4 mágico | 20 | — | 40 |
| Slime | 40 | 16 mágico | 40 | — | 20 |
| Gran Slime | 80 | 22 mágico | 50 | — | 10 |
| Rana venenosa | 30 | 5 mágico + veneno (30 en 30 s) | 50 | — | 20 (máx. 2 por lago) |
| Armadillo mágico | 100 | 20 mágico | 80 | 50 / 50 | 20 |
| Goblin | 40 | 10 físico | 60 | 5 / 0 | 2 – 3 por cabaña |
| Goblin arquero | 30 | 8 físico (30 %: veneno, 10 en 10 s) | 40 | 0 / 10 | 2 – 3 por cabaña |
| Goblin mágico | 30 | Carga de Fuego | 50 | 0 / 15 | 30 % de las cabañas |
| Goblin General | 100 | 20 físico | 70 | 25 / 0 | 50 % de las cabañas |
| Oso blanco | 200 | 30 físico | 100 / 130 | — | 1 |
| Ogro | 70 | 12 físico | 50 | 10 / 0 | 4 grupos de 3, cada ogro con un lobo |
| Ogro General | 130 | 16 físico | 60 | 20 / 0 | 1 por grupo |
| Tigre blanco | 120 | 14 mágico | 120 | — | 3 |
| Minotauro | 120 | 14 mágico (Taurus: 18) | 80 (Taurus: 100) | 10 / 10 | 5 |
| Espíritu del Fuego | 90 | 12 mágico | 50 | 15 / 15 | 1 |
| Espíritu del Viento | 90 | 10 mágico | 100 | 10 / 10 | 1 |
| Espíritu del Agua | 110 | 12 mágico | 50 | 10 / 30 | 1 |
| Espíritu de la Tierra | 90 | 12 mágico | 50 | 20 / 20 | 1 |
| Demonio de rango bajo | 160 | 15 mágico | 100 | 15 / 15 | 1 |
| Dragón | 130 | 13 mágico | 120 | 15 / 15 | 1 |
| Golem del infinito | 130 | 18 mágico | 50 | 30 / 30 | 1 |
| Demonio de rango superior | 190 | 15 mágico | 150 | 20 / 20 | 1 |

- **Slimes:** el Gran Slime se divide en 2 slimes y el slime en 4 pequeños. El Gran Slime salta cada 5 s: onda pequeña de 10 de daño mágico y 15 % de ralentización.
- **Armadillo:** neutral, solo pelea si le atacas. *Coraza Dual:* bajo el 50 % de vida gana +150 de cada escudo, una vez. *Caparazón de acero:* bajo el 10 % parpadea en azul 3 s y después es invulnerable y se cura 5 por segundo hasta el máximo. **Cortar** o **Desmantelar** se lo quitan para siempre.
- **Goblins:** 5 cabañas, hasta 6 goblins en cada una; si atacas a uno se alerta todo el grupo. El arquero tarda 3 s en disparar. El mágico carga su fuego de 3 a 5 s y el nivel de la habilidad es el tuyo menos 2 (entre 5 y 20). *Golpe brutal* del General (cada 10 s): onda de 40 de daño mágico y 20 % de ralentización.
- **Cabañas:** 100 de vida; solo las rompen tus golpes directos y dan 1 moneda. Si matas a todo el grupo vuelve a los 3 min; si la destruyes, a los 3 min hay otra en otro bosque.
- **Oso blanco:** sustituye a un oso al azar en su cueva. Rugido cada 10 s (35 de daño mágico, 20 % de ralentización) y se cura 1 de vida cada 2 s mientras pelea.
- **Ogros (04/12/2026):** en los bosques. Primero atacan los normales y los lobos; el General, cuando muere un ogro o si le golpeas a él. A los 3 min de morir todo el grupo sale otro en otro bosque.
- **Tigre blanco:** en los bosques; 30 % de desangrar. *Ilusión* (cada 20 s): 2 clones con el 25 % de su vida, daño y empuje durante 10 s, sin XP ni monedas. *Rugido intimidante* (cada 15 s): 1 de daño mágico, 20 % de ralentización y **bloquea tu habilidad [4] 10 s**.
- **Minotauro:** junto a la Gran Montaña Antigua; 20 % de desangrar. Rugido cada 10 s (10 de daño mágico, 20 % de ralentización). *Taurus* bajo el 50 % de vida: ojos rojos, más rápido y más daño.
- **Espíritus:** neutrales, con las habilidades al nivel máximo pero al 40 % de daño (`POTENCIA_MAGIAS`; el Reforzamiento de Tierra absorbe 30). Fuego (bosque de los elfos): Carga de Fuego, Estrella Ígnea y Paso 0. Viento (bosque de los elfos): Cortar, 3 cuchillas de Desmantelar (sin combustible) y Destello. Agua (un lago, del que no sale): Onda Sonora. Tierra (rocas de los enanos): Reforzamiento Mágico, Onda Sonora y Burst de Fuerza.
- Tigres, minotauros y espíritus reaparecen a los 3 min. Nada de nivel 12 o más aparece a menos de 3000 px de la casa. Los NPC no los cazan. Valores rebajados el 04/12/2026 tras medirlos con duelos: un NPC del nivel en que aparecen gana a solas cerca de 1 de cada 5 (al ogro suelto, más de la mitad; al grupo entero, casi nunca).
- **Demonio de rango bajo (04/12/2026):** en cualquier sitio. Palabras Malditas al máximo con la mitad de efecto (nunca *Muere*), pagando su vida; regenera 1 de vida/s.
- **Dragón:** junto a la Gran Montaña Antigua. Estrella Ígnea cada 5 s (19.6), Rugido ancestral cada 10 s (−50 % de velocidad, sin daño), Alas cada 12 s (8 de daño y te empujan). Escamas: +15 de cada escudo cada 10 s, hasta 30. *Cataclismo* al morir: círculo rojo de 200 px de radio, 1.5 s de aviso, 50 mágico.
- **Golem del infinito:** junto a la Gran Montaña Antigua. Puño tectónico cada 10 s (2 s de aviso, 150 px de radio, 35 físico), Fortaleza pétrea (escudos x2, 30 s), Núcleo regenerativo (5 s quieto, escudos x4, 4 de vida/s) y *Juicio terrenal* con menos del 10 % de vida (meteoro: 5 s de aviso, 200 px de radio, 60 físico + 60 mágico). Pasivas: −20 % de daño los primeros 60 s de pelea, −30 % de daño mágico, los estados le duran la mitad y pega hasta un 30 % más al perder vida.
- **Demonio de rango superior:** en cualquier sitio. Dagas del tirano (daño mágico; una corrosión cada 5 s), Palabras Malditas gratis, *Espectro* 20 s (casi no se le ve, pero se le puede golpear; el primer golpe hace el doble) y *Maldad*: a 300 px o menos pierdes un 1 % de vida máxima, velocidad, daño del arma y escudo mágico cada 2 s, hasta el 30 %; fuera se recupera igual. Con menos del 5 % de vida dentro del radio, mueres (el tótem te salva).
- Los cuatro reaparecen a los 3 min y sus habilidades no destruyen nada. Un NPC del nivel en que aparecen gana entre el 12 y el 26 % de los duelos.
- Las rocas paran sus flechas y su fuego, y el **Escudo** los bloquea. No destruyen rocas, árboles ni lagos.

---

## Jardín del spawn y vendedores

- **Zona segura:** ningún animal entra en el jardín de la casa del spawn (350 px alrededor del centro); se le saca al borde (`fauna.ZONA_PROHIBIDA`, en `AnimalCombatible._fuera_del_jardin`).
- **Vendedores ambulantes:** los hostiles (manadas, lobo solitario, osos y cocodrilos) los cazan como a una amenaza más cuando están cerca y visibles (`SistemaFauna.actualizar(..., presas_hostiles)`). Al ser golpeados activan Paso 0 y dejan de ser objetivo. Si los mata la fauna no dan recompensa. Detalle en la especificación (10.0b).

## Cofres escondidos

- Entre **20 y 40 cofres** por mundo, escondidos junto a árboles y arbustos (nunca
  dentro del agua). Al tocarlos dan **5 monedas** y **2 XP** una sola vez y **no
  reaparecen**.

---

## De noche (01/12/2026)

El ciclo de día y noche (`ciclo_dia.py`, 10 min cada uno) cambia a la fauna
(`fauna.NOCHE`, puesto por `SistemaFauna.noche`):

- **Mariposas / luciérnagas:** de noche solo luciérnagas; al cambiar de fase
  desaparecen las del otro tipo.
- **Conejo salvaje:** de noche vuelve a su madriguera (`CONEJO_VEL_A_CASA`) y
  se mete; no sale hasta el amanecer.
- **Venado:** se tumba (`descansa`, sin moverse) y su distancia de alerta baja
  al 70 % (`VENADO_SUSTO_NOCHE`); si algo se acerca más, huye como de día.
- **Lobos** (manada y solitario): +10 % de velocidad (`LOBO_VEL_NOCHE`).

### Monstruos de día y de noche (07/12/2026)

- **Población:** de día cada especie suelta, las cabañas goblin y los grupos de
  ogros bajan al **75 %** de su tope y de noche suben al **150 %**
  (`monstruos.FACTOR_DIA` / `FACTOR_NOCHE`; los de tope 1, como dragón, gólem,
  demonios y espíritus elementales, no cambian). Al anochecer aparecen de golpe
  los que faltan (fuera de la vista); al amanecer los que sobran se van poco a
  poco, solo fuera de la vista y si no están peleando. El demonio corrupto no cuenta.
- **Nocturnos** (nivel 1, en todo el mapa): salen todos al anochecer y desaparecen
  al amanecer; los que mueren no vuelven hasta la noche siguiente.

| | Slime umbrío | Espíritu maligno |
|---|---|---|
| Población | 40 | 40 |
| Vida / escudo mágico | 40 / 0 | 60 / 20 |
| Velocidad | 40 px/s | 30 px/s (80 si te alejas 2 s seguidos) |
| Radio | 14 px | 15 px |
| Golpe | 20 mágico cada 1 s, empuje 20 | 20 mágico cada 1 s, empuje 20 |
| Te ve / te pierde | 250 / 400 px | 200 / 400 px |
| Recompensa | 3.5 XP y 5 monedas | 10 XP y 10 monedas |
| Ataca a | todos | solo humanos (jugador y NPC humanos) |

- **Slime umbrío** (slime oscuro de ojos rojos, no se divide). *Penumbra*: si lo
  matas tú o tus invocaciones, durante 10 s la noche te oscurece el doble (con un
  50 % de noche la pantalla queda negra) y el anillo luminoso alumbra la mitad.
- **Espíritu maligno** (espectro blanco y azul). Te ataca 3 veces y se vuelve
  invisible 6 s: te sigue sin atacar y se cura 1 de vida por segundo; después
  repite. *Terror* cada 12 s: una onda de 120 px que te obliga a huir de él 2 s
  (sin atacar ni usar habilidades). Por debajo del 10 % de vida lanza Terror y
  reaparece a más de 1500 px con toda la vida, **siempre**: solo muere con un
  golpe que lo baje de más del 10 % a 0. Los lobos invocados no lo atacan; el resto
  de invocaciones sí.
- **Esqueleto** (08/12/2026, muerto viviente; por ahora una calavera blanca con arco).
  30 cada noche, vida 25, 60 px/s, te ve a 300 px y te pierde a 500. Se para a 250 px
  y dispara una flecha **mágica** de 8 (empuje 20) cada 2 s. Solo ataca a humanos.
  Huye de cualquier lobo a 250 px (fauna, el del general goblin, semihumano lobo o
  invocado); de tus lobos invocados, al doble de velocidad (120 px/s). 6 XP y 8 monedas.
- Los **nocturnos y muertos vivientes son inmunes al veneno** (slime umbrío, espíritu
  maligno y esqueleto).

### Monstruos florales (08/12/2026)

Familia nueva: se disfrazan de plantas. Todos son **inmunes al veneno**, reciben el
**doble del fuego** (Carga de Fuego, Estrella Ígnea, quemadura y suelo en llamas:
`habilidades.dano_fuego`) y **no les afecta el empuje**. Con el anillo **Pacto
Botánico** dentro de un bosque no te atacan. Plantilla para diseñar más:
`Diseno/Plantillas/Plantilla_Monstruo_Floral.md`.

| | Planta carnívora | Devoradora voraz | EverTree |
|---|---|---|---|
| Aparece | nivel 1, todo el mapa | la planta desde el nivel 10 | nivel 5, bosque de los elfos (sur) |
| Población | 30 (igual de día y de noche) | | 5 (igual de día y de noche) |
| Reaparición | 1 cada 3 min (en otro sitio) | | 1 cada 5 min |
| Vida / escudo | 30 / 0 | 80 / 0 | 120 / 40 físico |
| Velocidad | 0 | 0 | 0 dormido, 20 px/s despierto |
| Ataque | 3 mágico cada 1.5 s, sin empuje | 10 mágico cada 1 s | raíz: 8 mágico cada 1 s a 60 px, radio 20, empuje 20 |
| Efecto | veneno 5 s (1/s) al cerrarse | veneno mientras sigas dentro | ralentización −30 % 5 s (se reinicia) |
| Recompensa | 10 XP, 10 monedas, orbe de vida +20 | 20 XP, 15 monedas, orbe +30 | 12 XP, 12 monedas, 20 % orbe del Pacto Botánico |
| Respeta a | elfos | elfos | elfos y semihumanos (y ellos a él) |

- **Planta carnívora / Devoradora voraz** (`monstruos.PlantaCarnivora`): un arbusto
  nuevo (`vegetacion.TIPO_CARNIVORO`, cabe el jugador) igual que los demás. Dentro
  hay un orbe de vida **falso** (se ve desde dentro, como las frutas): al tocarlo se
  cierra (líquido morado y fauces) y quedas encerrado; nada entra (tus sombras
  tampoco) y atrapado **no cuentas como escondido**. Se le hace daño golpeando sus
  paredes. Muerta: el arbusto desaparece y suelta un orbe de vida de verdad. Con
  Espectro (Cuerpo de niebla) puedes salir; si la rompes desde fuera da la mitad de
  XP y monedas; sin nadie dentro se vuelve a abrir a los 20 s. Quemada o cortada
  siendo un arbusto desaparece sin dar nada. Al llegar el mundo al nivel 10 todas
  pasan a Devoradora (salvo la que tenga a alguien dentro).
- **EverTree** (`monstruos.EverTree`): se ve como un árbol frondoso grande. Dormido
  no se mueve; si te acercas a 120 px despierta (ojos rojos), te sigue a 20 px/s y cada
  segundo te saca una raíz bajo los pies (aviso de 0.3 s para esquivarla). Te pierde a
  250 px y no se aleja más de 200 px de donde nació; luego vuelve y se duerme.

### Hongos: Micelio infectado y Abominación Fúngica (09/12/2026)

Monstruos florales (`monstruos.MicelioInfectado`, `AbominacionFungica`). A diferencia
de los otros, **sí les afecta el empuje** (despiertos). Viven en **colonias**
(`ColoniaMicelio`): manchas de hongos de 60 px de radio en bosques y praderas. Hay
**13 infectadas** (con hongos enterrados) y **13 de decoración**; de día se ven igual.

| | Micelio infectado | De noche | Abominación Fúngica | De noche |
|---|---|---|---|---|
| Aparece | nivel 1 | | nivel 15 (cada colonia pasa a 1 Abominación) | |
| Población | 40 (3 por colonia, 39 al empezar) | igual | 13 (1 por colonia) | igual |
| Vida / escudo F / M | 20 / 0 / 10 | 40 / 0 / 10 | 50 / 20 / 20 | 100 / 40 / 40 |
| Velocidad, radio, masa | 40 px/s, 14, 28 | | 60 px/s, 22, 44 | |
| Golpe (mágico, cada 1 s) | 12, empuje 10 | 24 | 20, empuje 20 | 40 |
| Esporas infectadas | 60 %: veneno 2/s 2 s | 4/s 4 s | 80 %: veneno 4/s 4 s | 8/s 4 s |
| Nube de la trampa | −30 %, veneno 10 s (1/s) | −60 %, 20 s | −40 %, 20 s | −70 %, 30 s |
| Detección / pierde / casa | 150 / 250 / 300 px | | 200 / 300 / 400 px | |
| Reaparición en su colonia | 1 cada 20 s | | 1 cada 40 s | |
| Colonia limpia que se infecta | 1 cada 60 s (si faltan) | | 1 cada 120 s | |
| Recompensa | 4 XP, 3 monedas | igual | 12 XP, 15 monedas | igual |

- **Trampa**: pisar la mancha despierta a sus hongos (ojos morados y rosas; la Abominación,
  morados y rojos) y, si estaban todos enterrados, suelta una **nube de esporas** (80 px, 3 s;
  `NubeEsporas`) una sola vez por despertar. La nube ralentiza mientras sigas dentro y 2 s más
  y pone su propio veneno (aparte del normal: **se suman**). Enterrados no se les puede tocar.
  Sin nadie a quien perseguir vuelven a su sitio y a los 5 s se entierran con la vida llena.
- **Infección de esporas**: el veneno no mata a un personaje, así que quien **muere por
  cualquier golpe** mientras le duran las Esporas infectadas o el veneno de la nube se
  convierte: donde cae nace una colonia infectada con un hongo (`SistemaMonstruos.infectar_muerte`).
  Vale para el jugador (además de su tumba), los NPC y tus sombras; no para la fauna. Si el
  Tótem o el Anillo Sol y Luna te salvan, no pasa. Si su clase está en el tope, no nace ninguno.
- **Colonias**: si muere un hongo y quedan otros, vuelve uno cada 20 s; si muere el último, la
  mancha queda limpia (decoración). Si hay menos de 13 infectadas, cada 60 s se infecta una
  limpia fuera de la vista.
- **Abominación**: mientras pelea invoca cada 10 s un Micelio (`MicelioInvocado`) que se deshace
  a los 20 s (como mucho 2 a la vez; 1 XP y sin monedas si lo matas). Al morir se queda quieta,
  tiembla 2 s y explota en una nube como la de su trampa.
- **De noche** las manchas brillan por encima de la oscuridad (no iluminan alrededor): las
  infectadas morado azulado y las limpias azul (`SistemaMonstruos.dibujar_brillo`).
- Respetan a elfos, semihumanos y a quien lleva el Pacto Botánico en un bosque (y ellos a los
  hongos); el anillo fantasma deja pisar la mancha sin despertarlos. Fuego doble, inmunes al
  veneno; Cortar y Desmantelar los atraviesan (`INMUNE_CORTE`). Sin pixel art: se dibujan por código.

## Mapa Élfico (09/12/2026)

Todo existe desde el principio y los monstruos van al nivel 50 (detalle en `Mapa_Elfico.md`):

- **Bosque Oscuro (oeste)**: sin animales ni pájaros; para sus monstruos siempre es de noche (60
  EverTree, 12 plantas carnívoras —la mitad devoradoras—, 14 slimes umbríos, 10 espíritus malignos,
  12 esqueletos, 2 tigres, 2 minotauros, 2 demonios bajos, 2 grupos de ogros, 3 campamentos goblin con
  2 cabañas cada uno y 3 + 3 colonias de Micelio y Abominación). Los nocturnos vuelven cada 90 s. Los
  hongos y las plantas no evolucionan: ya salen como son.
- **Centro**: venados, jabalíes, zorros y manadas (cuántos: los del mapa principal por superficie),
  3 osos con cueva, cocodrilos en los lagos (no en el río), 12 ranas venenosas, 10 armadillos y los 4
  espíritus elementales; luciérnagas también de día.
- **Este nevado**: variantes **blancas** de conejo, zorro, lobo de manada, alfa y lobo solitario
  (al menos 2), 3 osos blancos en sus cuevas, pájaros blancos y negros, 2 tigres, 2 minotauros y 2
  grupos de ogros. Sin mariposas ni luciérnagas.
- Ningún animal ni monstruo sale de su zona; los monstruos del oeste no cruzan el muro.

## Fauna y razas NPC (02/12/2026)

Los personajes NPC (`Razas.md`) cazan la fauna igual que el jugador, con estas excepciones
(`facciones.py`):

- **Elfos:** solo atacan animales **hostiles** (lobos, osos, cocodrilos).
- **Enanos:** no atacan **osos** y los osos no los atacan.
- **Guardianes:** **ningún animal** los ataca y ellos no cazan.
- **Lo que remata un NPC** le da la XP al NPC (a ti no) y **no deja orbes de oso**.
- **Reposición:** la especie que pierde un animal a manos de un NPC se regenera **5 veces más
  rápido** (`RITMO_TRAS_NPC`) hasta reponerlo, sin pasar del máximo, para que los NPC no
  vacíen el mapa.
- Los animales hostiles atacan a los NPC igual que a ti (salvo las excepciones de arriba).

---

## Notas de diseño

- **Reaparición:** venados y jabalíes se recuperan por **reproducción**; zorros,
  lobos y osos además **reaparecen** con el tiempo, y las madrigueras vacías se
  mudan (ver cada animal y `sistema_xp.md`). Nada pasa nunca del máximo de su
  especie. El cocodrilo no vuelve.
- **Experiencia y monedas:** cada animal muerto a manos del jugador o de sus
  sombras da XP y puede soltar monedas, más y con más probabilidad cuanto más
  difícil es (tabla en `sistema_xp.md`); lo que cazan zorros y lobos salvajes no
  cuenta.
- Mientras un zorro está **invisible** (Paso 0) queda fuera de la lista de objetivos
  y de las colisiones: es intencional, para mostrar la característica estrella de
  Paso 0.
- Los efectos de estado (quemadura, veneno, inmovilización) de un animal solo
  "corren" mientras está cerca de la cámara; si se aleja de la pantalla, el efecto
  se congela hasta que vuelvas (decisión por rendimiento).
- **Escudo (herramienta):** los golpes y mordidas de jabalí, zorro, lobo, oso y
  cocodrilo consultan al Escudo igual que la espada del maniquí: si está desenfundado
  y su arco frontal cubre al animal, el ataque se bloquea entero (sin daño, sin
  desangrado, sin el desgaste extra de escudo del oso), el escudo se desgasta y el
  animal sale repelido con el empuje del escudo (40).
- **Empuje de sus golpes (24/11/2026):** jabalí (40), oso (25) y cocodrilo (20) empujan
  **solo** con su empuje propio; antes se sumaba además 1 punto por punto de daño y el
  zarpazo del oso te lanzaba ~270 px (ahora 150). Lobos, lobo solitario y zorro no tienen
  empuje propio: empujan 1 punto por punto de daño.
- **Combate cuerpo a cuerpo:** cada golpe de arma retrasa 0.3 s el siguiente ataque del
  animal (como mucho una vez por segundo), y tras recibir un golpe el jugador es
  invulnerable a golpes 0.5 s (ver 8.5 de la especificación).
- **Autoapuntado:** se suelta solo si el animal fijado deja de estar al alcance
  (zorro invisible, oso en su cueva, cocodrilo sumergido o conejo en la madriguera).
