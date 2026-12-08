# LEVEL_UP — Gacha y talismanes

> Documento de información (no técnico) del sistema de Gacha y sus objetos.
> Se construye por fases. Actualizado: 24 de noviembre de 2026.

| Fase | Contenido | Estado |
|---|---|---|
| 1 | Talismanes: anillos, Tótem de vida, 3 huecos de equipo y pestaña en el inventario | **Hecha** |
| 2 | Colección de herramientas y habilidades: tener varias y elegir en el inventario cuáles llevar | **Hecha** |
| 3 | Gacha: tirada de 15 monedas (20 el mejorado desde el nivel 20) desde un botón del inventario, con ruleta animada; rediseño con regla proporcional, legendario garantizado a las 90 y habilidades potenciadas (24/11) | **Hecha** |
| 4 | Documentación, pruebas y simulación de la economía | Pendiente |

---

## 1. Gacha (rediseño del 24/11/2026)

Una tirada cuesta **15 monedas**. Al llegar al **nivel 20** se habilita el **Gacha mejorado** (con habilidades potenciadas), que cuesta **20 monedas**. Si te sale algo que ya no te sirve (o "Nada"), te dan un **Anillo roto** (desde el 01/12/2026; antes devolvían 10 monedas). Se hace en la pestaña **Gacha** del inventario [I] con el botón **TIRAR** y el mundo sigue en marcha mientras tanto.

- **El premio se aplica al momento de tirar.** La ruleta (≈2.6 s) solo lo muestra: cerrar el inventario o que te ataquen mientras gira no hace perder nada. Mientras gira no se puede volver a tirar.
- La pestaña muestra tus monedas, las tiradas, el premio, las **probabilidades reales de tu próxima tirada** (cambian según lo que ya tienes), cuántas tiradas faltan para el legendario garantizado y las **últimas 8 tiradas**.
- Los anillos y tótems van a la pestaña **Talismanes**; las herramientas y habilidades, a **Equipo** (una habilidad nueva se equipa sola si hay un hueco libre).

### 1.1 Probabilidades: regla proporcional

1. **Nada** vale siempre **15 %** y da un **Anillo roto**.
2. Una categoría **agotada** (ya no puede darte nada nuevo) baja a **5 %** fijo y, si sale, da un **Anillo roto**.
3. El resto se reparte entre las categorías que aún tienen premios, en proporción a su **peso base**: Herramienta 22 · Habilidad 13 · Anillo 41 · Tótem 9 · Campamento rápido 6 · Habilidad potenciada 20.

| Caso | Herramienta | Habilidad | Anillo | Tótem | Campamento | Nada |
|---|---|---|---|---|---|---|
| Normal | 20.5 % | 12.1 % | 38.3 % | 8.4 % | 5.6 % | 15 % |
| Todas las herramientas | 5 % | 15.1 % | 47.5 % | 10.4 % | 7 % | 15 % |
| Todas las habilidades | 22.6 % | 5 % | 42.1 % | 9.2 % | 6.2 % | 15 % |
| Herramientas + habilidades | 5 % | 5 % | 54.9 % | 12.1 % | 8 % | 15 % |
| 5 tótems | 21.5 % | 12.7 % | 40 % | 5 % | 5.9 % | 15 % |
| 5 campamentos | 20.7 % | 12.2 % | 38.6 % | 8.5 % | 5 % | 15 % |
| Herramientas + habilidades + 5 tótems | 5 % | 5 % | 61.1 % | 5 % | 8.9 % | 15 % |

Cuándo está agotada cada categoría: **Herramienta** si tienes las 17 y las legendarias están al máximo; **Habilidad** si tienes las 15; **Anillo** si todos están al máximo; **Tótem** y **Campamento** si tienes 5 (al gastarlos vuelven a su probabilidad normal); **Potenciada** si todas tus habilidades están potenciadas.

### 1.1b Herramientas por calidad (03/12/2026)

Cuando sale una herramienta, primero se sortea la **rareza** (60 / 30 / 9 / 1, como los anillos) entre las disponibles y luego un arma de esa rareza. La **legendaria** se queda siempre en el **1 %**: si solo te faltan legendarias, el otro 99 % da un anillo roto. Una legendaria repetida **sube un nivel** (máximo 3) y se repara.

### 1.2 Anillos

- **Solo se sortean anillos que aún pueden subir de nivel**: nunca sale uno que ya está al máximo.
- Primero se sortea la rareza (60 / 30 / 9 / 1) y luego un anillo de esa rareza. Si una rareza ya no tiene anillos por subir, su probabilidad **pasa a las demás** en proporción (ej. con los 4 comunes al máximo: Especial 75 %, Épico 22.5 %, Legendario 2.5 %).
- **Legendario garantizado:** la **tirada 90** sin legendario lo da seguro. Puede salir antes por suerte; cuando sale (por suerte, por la garantía o en el orbe del oso) **la cuenta vuelve a 0** para el siguiente. Si el legendario ya está al máximo no hay garantía. Las tiradas gratis del orbe no suman a la cuenta.
- **Orbe Gacha:** al matar un oso, con un 50 % aparece un orbe dorado en la boca de su cueva. Gira una **ruleta gratis solo de anillos** (mismas reglas: solo anillos que pueden subir); si todos están al máximo da un anillo roto.

### 1.3 Habilidades potenciadas (desde el nivel 20)

- Al llegar al **nivel 20** aparece la categoría **Habilidad potenciada** (peso 20): desbloquea la versión potenciada de una habilidad de tu colección. **Solo salen las que ya están diseñadas** (por ahora: Destello → **Relámpago** y Burst de Fuerza → **Fuerza Colosal** , Disparo Veloz → **Ráfaga Veloz**, Carga de Fuego → **Estrella Ígnea**, Aura Eléctrica → **Vestigios Míticos** Reforzamiento Mágico → **Reforzamiento Inverso** Regeneración Inversa → **Inversión Vital**, Cortar → **Desmantelar**, Paso 0 → **Espectro** , Disparo Venenoso → **Corrosión** , Onda Sonora → **Palabras Malditas** y Golpe de Suerte → **Afortunado**); si no te queda ninguna, la categoría cuenta como agotada.
- Si ya tienes las 15 habilidades normales, la potenciada **ocupa el sitio de "Habilidad"**; si no, conviven las dos.
- Si sale con la habilidad por debajo de su nivel máximo normal queda **desbloqueada pero inactiva** (en Equipo aparece "Pot. al Nv 20"); al llegar al máximo se convierte en la potenciada, sube hasta el **nivel 30** y cada nivel extra cuesta **2 puntos**. Detalle de cada una en `Level_UP_Especificaciones.md` (9.x). Se pierden al morir sin tótem.

| Nivel 20 (herramientas completas, 5 tótems) | Herramienta | Potenciada | Anillo | Tótem | Nada |
|---|---|---|---|---|---|
| Sin potenciadas | 5 % | 24.6 % | 50.4 % | 5 % | 15 % |
| Con todas las potenciadas | 5 % | 5 % | 70 % | 5 % | 15 % |

### 1.3.1 Dominios: Gacha azul (desde el nivel 50)

- Categoría **Dominio**: **0.5 %** por tirada y **garantizado en la 300**, solo mientras no tengas uno.
- Salen los de las potenciadas que tienes (Desmantelar: Templo del mal; Afortunado: JackPot; Fuerza Colosal: El Único). **Vacío infinito** no pide nada, pero es 10 veces más raro: si solo puede salir él, es un 0.05 % y no hay garantía.
- Antes de volver a tirar hay que **aceptarlo** (va en [5]) o **rechazarlo** (el contador vuelve a 0). Detalle en `Futuro/03_Dominios.md`.

- **Anillo Sol y Luna** (rareza **Trascendental**, un solo nivel): **0.05 %** por tirada desde el nivel 50, mientras no lo tengas. No sale en la tienda ni en el orbe del oso. Efectos en `Futuro/04_Mapas_y_Anillos.md`.

### 1.4 Economía

El Anillo roto se vende por **10**, siempre **menos** que la tirada: con todo conseguido, cada tirada del Gacha mejorado cuesta 20 y da un anillo roto (pierdes 10 al venderlo), así que no puede dar monedas infinitas. Hasta el 01/12/2026 los premios repetidos devolvían 10 monedas y "Nada" no daba nada (la simulación de abajo es de entonces).

Simulación del 24/11/2026 (10 000 partidas con el bot, combate cuerpo a cuerpo nuevo y 4 puntos por nivel):

| | Tirada a 10 | Tirada a 25 | **15 / 20 mejorado (actual)** |
|---|---|---|---|
| Llegan al nivel 20 | 92.1 % | 71.4 % | **83.3 %** |
| Tiempo mediano al nivel 20 | 125 min | 135 min | **134 min** |
| Llegan al nivel 15 / 10 | 95 % / 96 % | 76 % / 81 % | **88 % / 90 %** |
| Muertes por partida | 3.8 | 8.8 | **5.9** |
| Tiradas hasta el nivel 20 | 231 | 62 | **114** |
| Al llegar al 20: todos los objetos | 52 % | 1.4 % | **80 %** |
| Al llegar al 20: legendario | 61 % | 27 % | **100 %** (por la garantía) |

Jugando **2 horas más** en el nivel 20 con el Gacha mejorado (≈43 tiradas más), de los que siguen vivos en el 20: 99 % tiene todos los objetos, 9.6 de 10 anillos al máximo y 13.4 de 15 potenciadas (**76 % las 15**). El primer legendario sale de media en la tirada 77.

---|---|---|
| Llegan al nivel 20 | 92.1 % (mediana 125 min) | 71.4 % (mediana 135 min) |
| Muertes por partida | 3.8 | 8.8 (menos tótems: el Gacha da menos) |
| Tiradas hasta el nivel 20 | 231 | 62 |
| Al llegar al 20: todos los objetos | 52 % | 1.4 % |
| Al llegar al 20: legendario | 61 % | 27 % |

Jugando **2 horas más** en el nivel 20 (≈55 tiradas más), de los que siguen vivos en el 20: 88 % tiene las 15 habilidades, 74 % los 10 anillos, 94 % el legendario, **69 % todos los objetos**, 5.6 de 10 anillos al máximo y 11.7 de 15 potenciadas (46 % las 15). El legendario sale de media en la tirada 74; el 61 % de las veces llega por la garantía de la tirada 90.

---

## 2. Talismanes

Solo dan efecto si están **equipados** en uno de los **huecos**, que dependen del nivel del personaje (02/12/2026): **3** del nivel 1 al 9, **4** del 10 al 19 y **5** desde el 20. Como máximo a la vez: **1 legendario**, **2 épicos**, **3 especiales** y **4 comunes** (el Tótem no cuenta para estos límites). Si alguna vez tienes menos huecos que anillos equipados, se juntan a la izquierda y los que sobran se quitan solos (vuelven a la colección). Un anillo repetido **sube un nivel** ese anillo, hasta su máximo, que es **el mismo para toda la rareza**: común **10**, especial **7**, épico **5** y legendario **3**. Se equipan y se quitan en la pestaña **Talismanes** del inventario [I].

Cuando el Gacha da un anillo, primero se sortea la rareza y luego un anillo de esa rareza al azar, solo entre los que aún pueden subir (ver 1.2).

| Rareza | Probabilidad | Anillo | Color | Por nivel | Nivel máx. | Al máximo |
|---|---|---|---|---|---|---|
| Común | 60 % | Viento | Blanco | +1 % de velocidad base | 10 | +10 % |
| Común | | Fuerza | Naranja | +1 % de daño del arma | 10 | +10 % |
| Común | | Energía | Azul marino | +2.5 de energía máxima | 10 | +25 |
| Común | | Sombra conejo | Oscuro | Una sombra de conejo que te defiende (ver abajo) | 10 | daño 7.7, reaparece en 5 s |
| Especial | 30 % | Defensa mágica | Azul | +20/7 (≈2.86) de escudo mágico máximo, y +10 % de regeneración del escudo mágico (fijo) | 7 | +20 |
| Especial | | Defensa física | Café | +20/7 (≈2.86) de escudo físico máximo, y +10 % de regeneración del escudo físico (fijo) | 7 | +20 |
| Épico | 9 % | Vida | Rosa y rojo | +4 de vida máxima | 5 | +20 |
| Épico | | Cadencia | Amarillo y azul | +0.3 golpes/s | 5 | +1.5 |
| Épico | | Sombra lobo | Oscuro y morado | Una sombra de lobo que te defiende (ver abajo) | 5 | daño 30, reaparece en 4 s |
| Legendario | 1 % | Regeneración inversa | Rosa, azul marino y dorado | +0.3 de vida por segundo (siempre, también en combate) | 3 | +0.9/s |

Detalles:

- **Fuerza:** sube el daño de los golpes del **arma** (también las flechas). No afecta a habilidades ni a invocaciones, y no cambia la Fuerza del panel.
- **Viento:** se suma a los demás modificadores de velocidad sobre la velocidad base.
- **Defensas:** el escudo del anillo se suma **aunque tu escudo base sea 0**, y así ya bloquea y absorbe daño.
- **Vida y energía:** suben el máximo, pero **equiparlos no cura**. Al quitarlos, la vida y la energía se recortan al nuevo máximo.

### Anillos de sombra (conejo y lobo)

- Cada uno da **una** sombra (no se reproduce) que **te sigue** y **no se controla**.
- **Solo ataca** a quien te haya atacado **a ti o a ella** en los últimos 6 s (animales o el maniquí). Si tú atacas a algo que no te ataca (p. ej. un venado), no te ayuda.
- Su vida y velocidad son las de la habilidad de invocación al nivel equivalente: conejo 1 – 10 = habilidad 1, 3, 5, 7, 9, 12, 14, 16, 18, 20; lobo 1 – 5 = habilidad 1, 5, 9, 16, 20. El **daño** va en línea recta: conejo **1 → 7.7**, lobo **4 → 30** (el lobo conserva el 33 % de desangrado).
- Si muere, reaparece a tu lado: conejo **10 s → 5 s**, lobo **8 s → 4 s** según el nivel.
- Cuenta como una de **tus sombras**: los animales pasivos huyen de ella, lo que mate te da XP y monedas, y desaparece si quitas el anillo, si mueres o si te salva un tótem (después vuelve con su tiempo de reaparición). Es independiente de las habilidades Invocar Conejos e Invocar Lobos.

### Tótem de vida

- Se acumula hasta **5**. Si ya tienes 5, el Tótem baja al 5 % y, si sale, da un anillo roto. Se puede conseguir de forma infinita (tras gastarlos).
- Ocupa **un hueco con toda su pila**.
- Si mueres con él equipado: gastas 1, **vuelves al centro** con la vida, la energía y los escudos llenos y sin efectos, y **no pierdes nada** (nivel, XP, monedas, objetos). Tus sombras desaparecen. En pantalla sale **"El Tótem de vida te salvó (quedan N)"**. Al gastar el último se libera su hueco.

### Colección de herramientas y habilidades (fase 2)

- Puedes tener **las 6 herramientas** y **las 15 habilidades**. Las nuevas llegan a **nivel 1**.
- Se eligen en la pestaña **Equipo** del inventario [I], que muestra todas: las que tienes y las que faltan (bloqueadas, "se consigue en el Gacha").
- **Herramienta:** botón **Equipar**. La que dejas conserva su nivel y su durabilidad; la nueva empieza **guardada** (se saca con [1]). Si dejas el Escudo, pierdes su pasiva de escudos.
- **Habilidades:** cada tarjeta tiene los botones **[2] [3] [4]** para ponerla en ese hueco. Si ya estaba en otro hueco, **se intercambian**; si el hueco tenía otra, esa se **guarda**. La tecla siempre es la del hueco.
- **Al guardar una habilidad** terminan sus efectos: desaparecen sus lobos, conejos o arañas y sus telarañas, se cancela la carga o la curación mantenida, y si estaba activa (Paso 0, Destello, Aura…) se acaba. **Conserva su nivel y su recarga**, y la recarga sigue corriendo mientras está guardada: no se puede "resetear" cambiándola.
- Una habilidad nueva se equipa sola si hay un hueco libre; si no, queda guardada.
- Se puede cambiar **en cualquier momento**, pero el mundo sigue en marcha mientras tanto.

### Muerte sin tótem

Se pierde **todo**: nivel, XP, monedas, talismanes, tótems y lo que hayas sacado del Gacha. Vuelves con la herramienta y las 3 habilidades de la creación, a nivel 1.

### Economía anterior (simulación del 23/11/2026 con la tirada a 30, ya no vigente)

Con las monedas de caza más **+20 por nivel**, un bot que tiraba en cuanto juntaba 30 monedas (coste de entonces) consiguió:

| | Jugador cuidadoso | Con encuentros de lobos y osos |
|---|---|---|
| Monedas ganadas por partida (media) | 290 | 567 (muere y vuelve a subir muchas veces) |
| Tiradas por partida (media / mediana) | 8.9 / 5 | 14.3 / 10 |
| Partidas que acabaron con el anillo legendario | 131 de 5000 | 23 de 5000 |
| Veces que un tótem evitó la muerte | 1908 | 6653 |
| Llegaron al nivel 20 (de 5000) | 48 | 2 |

### Anillos y objetos nuevos (01/12/2026)

| Rareza | Anillo | Efecto | Nivel máx. | Nv 1 → máx. |
|---|---|---|---|---|
| Común | Fantasma | Tu cuerpo se vuelve transparente (solo visual: no es invisibilidad). **Rebalance del 07/12/2026:** ver abajo | 10 | 10 % → 50 % |
| Común | Caballero de la noche | De noche, +velocidad. **Desde el 07/12/2026** quita del 50 % al 100 % de la oscuridad de la noche (antes, toda) | 10 | +1 % → +5 % |
| Especial | Velocidad acuática | En el agua no te frena y vas más rápido; en la zona profunda la penalización es −30 % (con el nivel máximo se anula) y no recibes daño | 7 | +5 % → +30 % |
| Especial | Concentración marina | Regeneración de energía en agua x3 → x6 y en la profunda x6 → x8, pero en el agua vas un −60 % y en la profunda un −90 % (sigue haciendo −10/s) | 7 | x6 / x8 |
| Especial | Retirada veloz | Por debajo del 10 % de vida: +90 % de velocidad unos segundos; luego una recarga | 7 | 2 s / 160 s → 5 s / 100 s |
| Épico | Sobrecarga | Al perder el escudo mágico suelta una onda sónica (160 px) que hace daño mágico y empuja a los enemigos cercanos (la anulación de Cortar no la dispara) | 5 | 10 → 30 |

Con el nivel máximo fijo por rareza (02/12/2026) los valores del nivel 1 y del máximo no cambiaron, solo se repartieron en más o menos niveles: brújula en 10 niveles (y su velocidad hacia la tumba sube a +5 → +60 %), mapa (radio 2000 → 3500 px; tumba y vendedores desde el nivel 4) en 7 y sombra lobo en 5.

**Sacrificio (rebalance del 01/12/2026)**, por nivel:

| Efecto | Nv 1 | Nv 2 | Nv 3 |
|---|---|---|---|
| Vida máxima | −30 % | −50 % | −80 % |
| Escudo físico y mágico | +10 | +20 | +40 |
| Velocidad, daño del arma y daño mágico | +3 % | +6 % | +18 % |
| Cadencia | +0.1 | +0.2 | +0.3 |
| Regeneración de vida | 0.1 cada 2 s | 0.2 cada 2 s | 0.3 cada 1 s |

- **Campamento rápido** (Gacha, peso 6): una pequeña tienda triangular. Se acumulan hasta **5**. **[G]** monta uno donde estás (uno a la vez); de noche, **[G]** a su lado duerme hasta el amanecer, te levanta con la vida, la energía y los escudos llenos y lo gasta. De día no se puede dormir.
- **Anillo roto** (del Gacha): un aro abierto de **hierro oxidado**, con manchas de óxido y grietas. No hace nada, **no se puede reparar** y se acumula sin límite. Sale en lugar de "Nada" y de los premios repetidos (categoría agotada, orbe del oso o [T] con todo al máximo). El **vendedor ambulante** te compra cada uno por **10 monedas** (botones para vender uno o todos en su tienda, que se abre aunque ya no te pueda vender ningún anillo).

### Anillos gastados: se rompen y se reparan (02/12/2026)

Los anillos con **durabilidad** (**regeneración vital** e **invocador maestro**) se **rompen** al gastarla: pierden su magia y no dan ningún efecto, aunque sigan equipados. Se ven con su diseño de siempre pero **más oscuros** (40 % de su color), sin brillo, con la gema apagada (épicos y legendarios) y con **grietas** claras. En el inventario su tarjeta dice **ROTO** (si no, muestra la durabilidad que les queda, p. ej. "Dur. 97/100").

- **Reparar:** consigue **otro igual** (Gacha, orbe del oso o vendedor). Si no está al máximo, sube de nivel y se repara; si ya está al máximo, solo se repara (vuelve a su durabilidad máxima).
- Por eso un anillo **al máximo pero roto** sigue saliendo en el Gacha y en los vendedores; reparado y al máximo ya no sale.
- No es lo mismo que el **anillo roto del Gacha** (ver arriba): ese no se repara, solo se vende.

### Anillos nuevos (02/12/2026)

**Anillo de furia final** (legendario, 3 niveles; rojo oscuro y amarillo brillante): "Último recurso, pelear hasta la muerte". Solo funciona mientras tengas **1 de vida o menos** (contando decimales, p. ej. 0.7). No tiene recarga: se apaga en cuanto tienes más de 1 de vida. Mientras está activo, el personaje brilla en rojo oscuro y amarillo y el arma (y su hitbox) es un **20 %** más grande (espadas y dagas). Se suma con los demás anillos.

| Efecto (con 1 de vida o menos) | Nv 1 | Nv 2 | Nv 3 |
|---|---|---|---|
| Daño del arma | +10 % | +55 % | +100 % |
| Velocidad | +10 % | +30 % | +50 % |
| Cadencia | +0.5 | +1.25 | +2 golpes/s |
| Daño mágico | +20 % | +35 % | +50 % |

**Anillo invocador maestro** (épico, 5 niveles; verde, oscuro y plateado). Mejora las invocaciones de las **habilidades** (no las sombras de los anillos). Se puede llevar sin habilidades de invocación, pero entonces no hace nada. Las mejoras se toman **al invocar**. Tiene **durabilidad 30 → 100**: cada invocación gasta **3**, sin importar cuántas criaturas salgan. Roto deja de mejorar; otro igual lo sube de nivel y lo repara.

| Mejora | Nv 1 | Nv 2 | Nv 3 | Nv 4 | Nv 5 |
|---|---|---|---|---|---|
| Lobos extra (base 3) | +1 | +1 | +2 | +2 | +2 |
| Vida / daño físico de cada lobo | +3 / +2 | +6 / +4 | +8 / +6 | +11 / +8 | +13 / +10 |
| Desangrado de los lobos (base 33 %) | 35 % | 36.25 % | 37.5 % | 38.75 % | 40 % |
| Orden de ataque de los lobos | −1 En. | −1 | −2 | −2 | −2 |
| Conejos al invocar (base 5) | 6 | 7 | 8 | 9 | 10 |
| Tope de conejos (base 50) | 51 | 53 | 56 | 58 | 60 |
| Vida / velocidad / daño de cada conejo | +1 / +1 / +0.4 | +2 / +1.38 / +1.38 | +3 / +1.75 / +2.35 | +4 / +2.12 / +3.32 | +5 / +2.5 / +4.3 |
| Telarañas a la vez (base 3) | 3 | 4 | 4 | 5 | 5 |
| Inmovilización de la telaraña | +1 s | +2 s | +3 s | +4 s | +5 s |
| Daño/s de la telaraña (solo con Sombra Araña en nv20) | +0.5 | +1.38 | +2.25 | +3.12 | +4 |
| Durabilidad | 30 | 48 | 65 | 83 | 100 |

Con cualquier nivel: la recarga al morir todos los lobos o todos los conejos baja de **30 s** a **25 s** y las telarañas son un **25 %** más grandes.

### Anillo del ladrón (03/12/2026)

Especial, 7 niveles, dorado. "Lo ajeno siempre encuentra tu bolsillo": **+10 % → +40 %** de monedas de la caza y los cofres (no las de subir de nivel ni las de vender anillos rotos). Los decimales se guardan para la siguiente moneda.

### Anillo luminoso y rebalance del fantasma (07/12/2026)

**Anillo luminoso** (común, 10 niveles, blanco brillante): "Camina hacia la luz".

| | Nv 1 | Nv 10 |
|---|---|---|
| Radio de la luz | 300 px | 900 px |
| Oscuridad que quita en el centro (baja hacia el borde) | 50 % | 100 % |
| Durabilidad | 1000 | 3000 |

- Ilumina de noche, en las cuevas y dentro de los arbustos. No cambia la detección de los enemigos.
- Gasta **1 de durabilidad por segundo** mientras está equipado, también de día. Sin durabilidad **se apaga** (blanco oscuro, sin grietas) pero no se rompe ni se pierde: el botón **Recargar** de su tarjeta (pestaña Talismanes) gasta **80 de energía** y la llena. Se puede recargar en cualquier momento si le falta durabilidad. En el inventario brilla mientras está encendido.
- Es **permanente** como la brújula: al morir conserva su nivel, su durabilidad y su hueco.
- Sale en el Gacha y en los vendedores como cualquier común; al nivel máximo ya no sale (no se repara con otro igual, se recarga con energía).

**Anillo fantasma** (rebalance):

| | Nv 1 | Nv 10 |
|---|---|---|
| Distancia a la que te detectan | −10 % | −40 % |
| Velocidad mientras ningún enemigo te persigue ni te ataca | +10 % | +10 % |
| Transparencia (visual) | 10 % | 50 % |

- Vale para lobos (manada y solitario), osos, monstruos y NPC (la distancia "a la vista" del odio). La distancia a la que dejan de perseguirte no cambia.
- "Detectado": un enemigo te persigue o te ataca; el +10 % vuelve 1 s después de la última vez.

### Pluma de cuervo (07/12/2026)

Pluma negra con una franja morada en medio. Objeto sin hueco, como el Campamento rápido.

- Se **compra a los vendedores ambulantes** por **200 monedas** (provisional; +30 % con el título Hereje). No sale en el Gacha. Se tienen como mucho **2**.
- **No se pierde al morir** (tampoco al recuperar la tumba: quedan las plumas que tengas ahora).
- **[X]** con la **energía llena**: gasta una pluma y **toda la energía** e invoca un cuervo oscuro. El cuervo vuela rápido (900 px/s) hacia tu tumba; si la alcanza, o 1 s después de salir de la pantalla, vuelve con ella y la deja donde lo invocaste. Sin tumba no se puede usar.

### Anillo Pacto Botánico (08/12/2026)

Épico (5 niveles), verde menta y verde oscuro. **Solo lo suelta el EverTree** (20 %, orbe
verde en el suelo): no sale en el Gacha ni en los vendedores. Otro orbe lo sube de nivel.

- Dentro de **cualquier bosque**: los monstruos florales no te atacan desde el nivel 1,
  +8 % → +40 % de regeneración de energía y +4 % → +20 % de velocidad (lineal, se suma
  con los anillos parecidos, sin tope).
- Fuera del bosque no hace nada y en el inventario se ve apagado; dentro brilla con un
  halo verde (no ilumina el mapa).
- Se pierde al morir (con la vida), como los demás.

### Prueba

Teclas de prueba: **[K]** da 100 monedas para probar el Gacha, **[T]** da un talismán al azar (un anillo con las probabilidades de rareza de arriba o, 1 de cada 5 veces, un tótem) y **[Y]** da una herramienta o habilidad que no tengas.

## Vendedores ambulantes (26/11/2026)

Otra forma de conseguir anillos: **3 vendedores** por el mapa con **5 anillos distintos** cada uno (rareza al azar: común 50 %, especial 30 %, épico 15 %, legendario 5 %) a **100 / 200 / 400 / 1000 monedas** según la rareza. Comprar da el anillo o **+1 nivel**, como el Gacha. También te **compran los anillos rotos** a 10 monedas cada uno. Detalle en `vendedores.py` y en la especificación (10.0b).
