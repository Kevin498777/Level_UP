# LEVEL_UP — Especificaciones de juego

> Documento de información (no técnico) sobre el estado actual del juego.
> Pensado como contexto de referencia para la IA y para el equipo.
> Actualizado: 9 de diciembre de 2026 (Mapa Élfico).

---

## 1. Resumen general

Level_UP es un juego 2D de vista cenital en el que controlas a un personaje dentro de un mundo cuadrado. El personaje se mueve haciendo clic, explora el mapa, se enfrenta a terrenos con efectos (agua, lagos peligrosos), se esconde en la vegetación y mejora sus estadísticas, su arma y sus habilidades subiendo de nivel.

Actualmente el juego cuenta con la generación completa del mundo, el sistema de movimiento y cámara, un sistema de progresión por niveles con puntos de mejora, diecisiete armas de cuatro calidades y quince habilidades, además de una interfaz con paneles de información a ambos lados de la pantalla. El **combate con armas** ya funciona: con **[Espacio]** el personaje golpea según la **cadencia** de su arma (con el Arco, mantener carga y soltar dispara una flecha). En el centro del mapa hay un **maniquí de pruebas** (versión beta de enemigo): lleva una espada, **ataca** al personaje y a sus invocaciones, y **recibe el daño de todas las habilidades con daño**, del arma y de los efectos (desangrado, quemadura, inmovilización). Además, el mundo tiene **fauna** (ver 10.2): animales ambientales, pasivos que huyen, neutrales que reaccionan si los provocas y **hostiles que te cazan** (lobos en manada, osos y cocodrilos), que son los primeros enemigos reales con IA propia. Cazar animales da **experiencia** para subir de nivel (hasta el **50**; en el 20 se habilita el Gacha mejorado) y, si mueres, **reapareces desde el nivel 1** en el mismo mundo (ver 7 y 7.1). El sistema de **puntos de empuje** (retroceso al dar o recibir daño) está activo.

---

## 2. El mundo

- **Forma y tamaño:** mapa **cuadrado de 17 700 × 17 700 px** (27/11/2026; la misma superficie que el antiguo círculo de radio 10 000), rodeado por una franja oscura exterior que marca el límite. Nada se genera a menos de 300 px del borde.
- **Mapa fijo:** el mundo es siempre el mismo y se carga de `mapas/principal.json` (diseñado por reglas: gran bosque de los elfos al sur (C10–H10 y la mitad de D9–G9), más praderas al este (J5–J6 toda pradera), la Gran Montaña Antigua al oeste (A4–A7, piedras especiales indestructibles) y más rocas y cuevas por esa zona, un gran lago con cocodrilos en I8–J9 y la puerta de la Ciudad Humana al norte con dos guardianes con Mandoble; bosques pequeños, árboles, praderas, rocas, lagos y lagunas por todo el mapa). **Puertas** (aún no funcionan, se ve su nombre con "Próximamente"): Ciudad Humana (norte), Entrada a la Aldea Élfica (sur, ya funciona: ver abajo), Gran Montaña Antigua (oeste) y Aldea Semihumana (este), pegadas al límite del mapa. La fauna, los cofres y el botín siguen siendo aleatorios en cada partida.
- **Mapa Élfico (09/12/2026):** la **puerta sur ya funciona** y lleva a la Aldea Élfica, un segundo mapa de **20 000 × 10 000 px** (rectangular) con tres zonas: el **Bosque Oscuro** al oeste (al menos 60 % de oscuridad, muro de enredaderas con un hueco de 300 px, monstruos de noche, campamentos goblin y elfos oscuros), el **Bosque Élfico** en el centro (aldeas, castillo, lagos, cuevas de oso y 40 árboles gigantes indestructibles) y el **bosque nevado** al este (nieve, lagos helados, animales blancos, osos blancos y elfos del frío), con un río en el borde este (helado al norte, agua profunda al sur). Todo existe desde el principio ("¡Peligro! Criaturas de todos los niveles"). Si mueres allí reapareces en el mapa principal y la tumba se queda allí. Detalle en `Mapa_Elfico.md`.
- **ShadowGOD** (personaje de inspección, nombre clave `ShadowGOD`): no recibe daño, es invisible, lo atraviesa todo, se teletransporta al punto del clic, acerca y aleja la vista (rueda del ratón, teclas + / − o botones + / −) y muestra las capas del mapa (cuadrícula A–J / 1–10, zonas, puntos de aparición y cuevas) con [V] o el botón Capas.
- **Escalado con el tamaño:** las cantidades de **rocas y lagos** se calculan a partir del área del mundo. Su densidad se define para un mundo de referencia (un círculo de radio 5000) y se multiplica por área del mundo / área de referencia; con el cuadrado de 17 700 px el factor es **×3,99**. Si el mundo vuelve a cambiar de tamaño, se ajustan solas.
- **Biomas:** **bosques** (árboles densos, arbustos y pasto de sotobosque), **praderas** (pasto y flores) y **pastizales de pasto alto** (donde están las madrigueras de los conejos), repartidos por todo el mapa (ver 5).
- **Aparición:** el personaje aparece en el centro del mapa, dentro de una zona segura de 140 px sin obstáculos.
- **Cámara:** sigue al personaje con un movimiento suave, manteniéndolo centrado en el área de juego.
- **Fondo:** suelo de hierba en pixel art con manchas de tierra repartidas (3 tipos), con el borde del mapa marcado.

---

## 3. Terreno acuático: charcos y lagos

Cada mundo genera entre **24 y 40** masas de agua con forma de nube (6 – 10 por área de referencia ×4), con radios de **150 a 750**. No se solapan entre sí ni invaden la zona de aparición.

- **Flora acuática:** cada lago trae **nenúfares** (algunos con flor blanca o rosa) sobre el agua y **juncos/espadañas** en la orilla. Es solo decorativa. Es la **única** flora que crece en los lagos: el pasto y las flores de pradera nunca aparecen sobre el agua ni sobre el barro de la orilla.

- **Agua normal:** reduce la velocidad de movimiento un **50 %**.
- **Lago profundo (peligroso):** si un lago supera un radio de **300**, su zona central (el 35 % interior, azul más oscuro) reduce la movilidad un **80 %** y resta **10 puntos de vida por segundo**. El resto del lago conserva el −50 %.

---

## 4. Rocas

Cada mundo genera entre **600 y 1200** rocas (150 – 300 por área de referencia ×4). Son **sólidas** (no se atraviesan ni se empujan) y **bloquean los proyectiles**. No aparecen sobre el agua, los arbustos, los troncos de los árboles ni la zona segura. El pasto y las flores que quedarían debajo de una roca se retiran.

| Tipo de roca | Proporción | Tamaño (px) |
|---|---|---|
| Pequeña | 60 % | 22 – 45 |
| Grande | 35 % | 70 – 130 |
| Gigante | 5 % | 150 – 300 |

La habilidad **Cortar** puede destruir rocas pequeñas y grandes; las gigantes solo a nivel 20 (ver 9.14).

---

## 5. Vegetación

Los arbustos tienen forma de nube y los **tres tipos se ven idénticos** a simple vista. Diámetro **50 a 150 px** (frutales mín. 50). Un personaje solo entra y se esconde si cabe; si no cabe, el arbusto es un **obstáculo sólido**. Dentro, el personaje queda **oculto** y el mapa se oscurece. **Oculto, los enemigos no lo detectan**: no lo miran ni inician ataques contra él (lo que lo toque sí le hace daño), igual que con Paso 0 (ver 9.17).

### 5.1 Tipos de arbusto

| Tipo | Cantidad | Efecto |
|---|---|---|
| Escondite | 110 – 210 | Solo sirve para ocultarse. |
| Venenoso | 60 – 110 | Oculta, pero hace 1 de daño cada 2 s (ignora defensa). |
| Frutal | 20 – 32 | Oculta y contiene 1 – 5 orbes rojos; cada uno cura +2 de vida. |

El **70 %** de los arbustos se genera dentro de los bosques (vegetación agrupada).

### 5.2 Ciclo de los frutales

Al quedarse sin orbes, el frutal desaparece y **un minuto después** reaparece en **otro lugar libre** (a más de 300 px del personaje), pasando por tres fases: **brote** (20 px, sin fruta) → **joven** (tamaño normal, 1 fruta, tras 1 min) → **maduro** (frutas aleatorias 1–5, tras otro minuto). Nunca reaparece encima de una roca, un lago, un tronco u otro arbusto. El espacio de un frutal consumido, o de una roca, arbusto o árbol destruido con Cortar, queda libre para futuras reapariciones.

### 5.3 Matorrales

Un **40 % de probabilidad** por mundo genera entre **1 y 3 matorrales**: conjuntos densos de 5 a 8 arbustos de distintos tipos y tamaños, solapados como una sola masa de vegetación.

### 5.4 Bosques y árboles

El mapa principal tiene **unos 34 bosques pequeños** (radio 300 – 800) más el **gran bosque del sur** (radio 2400, más denso), y **650 árboles solitarios** repartidos por casi todo el mapa (en total, unos 1800 árboles).

| Tipo de árbol | Proporción | Aspecto |
|---|---|---|
| Frondoso | 55 % | Copa redonda verde claro. |
| Pino | 35 % | Copa verde oscuro con radios marcados. |
| Seco | 10 % | Sin copa: solo ramas marrones. |

- **Tamaño:** escala 1.0 – 1.9; copa de radio 34 – 65 y tronco de radio 7 – 13.
- **Tronco sólido:** el personaje y las criaturas chocan con él. La **copa** es solo visual y puede solaparse con la de otros árboles (bosque tupido).
- **Profundidad:** la sombra y el tronco se dibujan **debajo** de las entidades; las copas, **encima de todo**, incluidos los arbustos (los arbustos quedan bajo los árboles).
- **Copa transparente:** si **cualquier entidad** (personaje, maniquí, invocaciones o animales con cuerpo sólido) está bajo una copa, aunque sea en parte, esa copa se vuelve **semitransparente** para que se vea. Bajo un árbol **no te escondes**: para ocultarse están los arbustos.
- **Cortar** destruye un árbol al tocar **cualquier parte** (la copa), a cualquier nivel (ver 9.14).

### 5.5 Praderas: pasto y flores

Cada mundo tiene **8 – 14 praderas** (zonas de radio 600 – 1800) cubiertas de **pasto** (hierba de altura media) y **flores** de varios colores (20 – 60 por pradera). En los bosques también crece pasto, más ralo (sotobosque).

- **Pasto alto:** además hay **8 – 12 pastizales** (zonas de radio 300 – 700) de hierba más alta (×1.8 – ×2.8 del tamaño normal). Es el bioma de las **madrigueras de conejos** (ver 10.2).
- Son **decorativos**: sin colisión y dibujados **bajo las entidades**, así que nunca tapan al personaje.
- **No crecen en los lagos** ni en su orilla (ahí solo hay flora acuática, ver 3), ni debajo de las rocas. Esto vale también para el pasto alto.

---

## 6. El personaje

Se mueve haciendo clic; gira hacia donde se desplaza. Colisiona con rocas y arbustos sólidos y no sale del límite del mapa.

### 6.1 Estadísticas iniciales (nivel 1, fijas)

| Estadística | Valor inicial | Mejora por punto |
|---|---|---|
| Vida | 30 | +2 |
| Fuerza (Daño) | 2 | +0.2 |
| Velocidad | 1 | +0.1 |
| Cadencia (bonus) | +0 golpes/s | +0.1 golpes/s |
| Escudo (físico) | 0 | +5 hasta 15, luego +2 |
| Escudo mágico | 0 | +5 hasta 15, luego +2 |
| Energía | 100 | +5 |
| Regen. de energía | +0 % | +5 % (máx. +100 %) |
| Tamaño | 1 | — (estético) |

### 6.2 Significado de cada estadística

- **Vida:** puntos de vida; se recupera con los orbes de los frutales.
- **Fuerza (Daño):** base del golpe del arma; en el panel de mejora se muestra como **Daño**. Sube con la habilidad Burst de Fuerza.
- **Velocidad:** desplazamiento; cambia con el agua, el arma desenfundada y la habilidad Destello.
- **Cadencia:** golpes por segundo del arma. La cadencia real es la del arma (según su nivel) **más** este bonus del personaje (ver 8.5).
- **Escudo (físico):** reserva que absorbe el **daño físico** (armas e invocaciones). Se gasta al recibir golpes y se regenera.
- **Escudo mágico:** reserva que absorbe el **daño mágico** (habilidades que consumen energía). Se gasta y regenera igual que el físico.
- **Energía:** coste de las habilidades. Regenera **+1 cada 3 s** quieto y **+1 cada 6 s** en movimiento.
- **Regen. de energía:** acelera esa regeneración **+5 % por punto** hasta **+100 %** (20 puntos; el botón ya no gasta puntos en el tope). Un punto da ≈ **+1 de energía por minuto** quieto, lo mismo que 1 punto de Energía (+5) cada 5 minutos. Se multiplica con el agua (**x2**) y la zona profunda del lago (**x4**).

### 6.3 Tipos de daño y escudos

El daño se divide en dos tipos:

- **Físico:** el de las herramientas (espadas, dagas, mandoble, las flechas del Arco y también la espada del maniquí) y las invocaciones (conejos y lobos).
- **Mágico:** el de las habilidades que consumen energía (Disparo Veloz, Carga de Fuego, Aura Eléctrica, Cortar, Onda Sonora, el veneno de Disparo Venenoso). Burst de Fuerza no cuenta como daño mágico: solo sube la fuerza, el golpe lo sigue dando el arma (físico).

Cada tipo lo amortigua su propio escudo del personaje:

| Escudo | Bloqueo del daño total | Reparto (escudo / vida) |
|---|---|---|
| Físico | 20 % | 70 % / 30 % |
| Mágico | 10 % | 90 % / 10 % |

El escudo absorbe su parte hasta agotarse; si esa parte supera el escudo disponible, el sobrante pasa también a la vida. El **bloqueo y el reparto solo existen si ese escudo tiene al menos 1 punto**: sin escudo (o con el mágico anulado por Cortar) el daño llega **entero** a la vida. Ambos escudos empiezan en **0**, se mejoran **+5 por punto hasta un máximo de 15** y luego **+2 por punto**, y **se regeneran +1 por segundo tras 10 s sin recibir ese tipo de daño** (cada uno con su propio contador). El daño de terreno (lago profundo, hierba venenosa) ignora los escudos y se aplica directo a la vida. **El veneno nunca mata a un personaje** (27/11/2026): el de Disparo Venenoso / Corrosión, el autoveneno de Golpe de Suerte y la hierba venenosa lo dejan, como mucho, a **1 de vida** (a los enemigos sí los matan).

**Anulación del escudo mágico (pasiva de Cortar):** el escudo absorbe el golpe con las reglas normales y, si el golpe llegó a hacer daño, el escudo restante queda **anulado 8 s**: se muestra en 0, no absorbe nada (el daño mágico va directo a la vida) y no se regenera. Al terminar **vuelve al valor que le quedó tras el golpe** (ej. 100 → el corte lo deja en 25 → 0 durante 8 s → vuelve a 25). Otro corte durante la anulación reinicia los 8 s. En el panel se ve como **ANULADO**.

Si el **Reforzamiento Mágico** está activo, su campo de fuerza recibe primero cualquier daño físico o mágico; solo lo que sobra cuando se rompe llega a los escudos y a la vida (ver 9.7).


### 6.4 Autoapuntado

Con el **clic derecho sobre un enemigo** (sin mantener la tecla de una invocación) el personaje lo **fija como objetivo** y se queda **mirándolo siempre**, aunque se mueva con el clic izquierdo (camina de lado). Como golpes, flechas y disparos salen hacia donde mira, todos van hacia el objetivo, aunque **no lo persiguen**: van al punto donde estaba al disparar.

- **Activación:** solo sobre un enemigo a **500 o menos** de distancia. **No se puede activar mientras se mantiene una carga**: Carga de Fuego cargando o el Arco tensando (aviso "No puedes autoapuntar mientras cargas"). Con la tecla de una invocación mantenida el clic derecho da órdenes a las sombras y **nunca cambia el Autoapuntado**, aunque esa invocación no pueda recibir la orden en ese momento (p. ej. Sombra Araña en recarga) (27/11/2026). La curación mantenida (Regeneración Inversa) no lo impide. **Una vez activo sí se puede cargar.**
- **Debuff:** **−40 % de velocidad** mientras está activo; se suma a los demás modificadores (arma, agua…), con el mínimo de velocidad de siempre.
- **Se desactiva:** con otro clic derecho en **terreno libre** o sobre **el mismo objetivo**, si el objetivo **muere**, si te alejas **más de 500** o si el objetivo **deja de estar al alcance** (animales: zorro invisible por su Paso 0, oso dentro de su cueva, cocodrilo sumergido o conejo escondido en la madriguera). Un clic derecho sobre **otro enemigo** cambia de objetivo.
- **Cómo se ve:** **mira roja** sobre el objetivo y el aviso **"AUTOAPUNTADO: -40% Vel"** en la barra inferior. No se muestra la distancia: la calcula el jugador.
- **Con el Escudo:** el arco de bloqueo mira siempre al objetivo, así que bloquea sus golpes de frente (la espalda sigue expuesta).
---

## 7. Progresión y puntos de mejora

El personaje empieza con **5 puntos de mejora** y gana **5 por cada nivel** (además de **+20 monedas** por nivel). Son un **recurso compartido** para mejorar estadísticas, arma o habilidades con los botones **[+]** verdes.

- **Coste:** una estadística cuesta **1 punto**, una habilidad **1 punto** y el arma según su **calidad** (común 1, especial 2, épica 3; ver 8).
- **Subir de nivel:** con **experiencia (XP)** al cazar animales (tú o tus sombras). Nivel máximo **50**: llegar al 20 cuesta **1048 XP** (unas **2 horas** de juego) y del 20 al 40 otras **8410 XP** y del 40 al 50 otras **9630**, pensadas para enemigos futuros que darán más XP. En el **nivel 20** se habilita el **Gacha mejorado** (habilidades potenciadas). Al subir, la XP vuelve a 0 más lo que sobró. La tecla de prueba **[L]** sigue subiendo un nivel. Tablas de XP por nivel y por animal en `sistema_xp.md`.

| Animal | XP | Monedas (probabilidad) |
|---|---|---|
| Conejo salvaje | 0.5 | 1 (5 %) |
| Venado | 2 | 1 – 2 (25 %) |
| Zorro | 3 | 1 – 3 (40 %) |
| Jabalí | 5 | 2 – 5 (70 %) |
| Lobo / lobo alfa | 5 / 8 | 5 – 10 / 7 – 10 (100 %) |
| Cocodrilo | 10 | 6 – 12 (100 %) |
| Oso | 15 (+2 al recoger el orbe de su cueva) | 8 – 12 (100 %) |
| Manada completa, alfa incluido (bono) | +3 | — |

- **Monedas:** al matar un animal puede soltar monedas según la tabla; se suman al momento ("+X monedas"). Cada subida de nivel da **+20 monedas**. Se gastan en el **Gacha** y se pierden al morir (salvo con un Tótem de vida).
- Lo que cazan los depredadores salvajes no da XP ni monedas, y el maniquí tampoco.

### 7.1 Muerte

Si la vida llega a **0**, el mundo se congela tras un aviso **"HAS MUERTO"** con **Reaparecer [R]** y **Volver al menú principal [M]**. Al reaparecer vuelves al **centro** desde cero: nivel 1, XP 0, **sin monedas**, 5 puntos, estadísticas iniciales, arma y habilidades a nivel 1 (en las mismas teclas), vida y energía llenas; tus **sombras desaparecen**. El **mundo sigue igual** (solo se genera uno nuevo al crear otra partida).

**Tumba (desde el 25/11/2026).** Si mueres **sin Tótem**, donde caíste queda una **tumba** (lápida gris sólida) que guarda **todo** tu personaje durante **10 minutos** de juego (el tiempo corre también con la pantalla de muerte o el inventario abiertos). Si vuelves y la rompes con **3 golpes directos tuyos** (arma, flechas, proyectiles, cuchillas, ondas o explosiones; **cada golpe cuenta 1**, sin importar el daño) recuperas **exactamente** lo que tenías al morir: nivel, XP, puntos y estadísticas, arma y habilidades con sus niveles y potenciadas, colección, monedas y talismanes equipados. **Se descarta lo de la vida nueva** (nivel, monedas y objetos conseguidos desde que reapareciste) para que no se pueda abusar. Te quedas donde estás, con la vida, la energía y los escudos llenos y sin efectos. **No cuentan** los daños por segundo (quemadura, veneno, aura, suelo en llamas), tus invocaciones ni la fauna; el combustible de Desmantelar no se pega a ella. Si **mueres otra vez antes de recogerla**, la tumba vieja **desaparece** y la nueva guarda la vida que llevabas (desde cero). Una **flecha en el borde** de la pantalla apunta a la tumba con la distancia y el tiempo que queda; sobre la lápida se ven los golpes que faltan y **parpadea en el último minuto**. Morir con Tótem no cambia: no hay tumba.

**Excepción:** si mueres con tu **demonio corrupto** vivo (ver 8.2, Darkness), la tumba estalla, deja un **cráter rojo** y el progreso se pierde.

---

## 8. Herramientas (armas)

Se saca o guarda con la tecla **[1]** y se golpea con **[Espacio]** (ver 8.5; el Arco carga y dispara, ver 8.6). Desenfundada reduce la velocidad. Hay **diecisiete**; en la creación se elige una de las cinco **comunes**; las cinco **especiales**, las cuatro **épicas** y las tres **legendarias** solo salen en el Gacha. Nivel máximo **10** (**5** las épicas, **3** las legendarias); al alcanzarlo, la hoja toma un tono dorado.

**Calidad de las armas** (las mismas rarezas que los anillos): **común** nivel 10 y 1 punto por nivel; **especial** nivel 10 y 2 puntos; **épica** nivel 5 y 3 puntos; **legendaria** nivel 3, solo sube repitiéndola en el Gacha (los puntos solo la reparan).

### 8.1 Comparativa

| Arma | Nivel | Daño (×Fuerza) | Debuff velocidad | Durabilidad | Cadencia (golpes/s) | Empuje |
|---|---|---|---|---|---|---|
| Espada Ligera | 1 → 10 | ×2.2 → ×3.0 | −17 % → −5 % | 220 → 300 | 1.475 → 1.775 | 8 |
| Espada Larga | 1 → 10 | ×3.4 → ×5.0 | −34 % → −10 % | 190 → 230 | 1.06 → 1.30 | 12 |
| Mandoble | 1 → 10 | ×6.6 → ×9.0 | −70 % → −30 % | 148 → 180 | 0.64 → 0.80 | 20 |
| Dagas Simples (especial) | 1 → 10 | ×1.5 → ×2.5 | −20 % → **+10 % (buff)** | 150 → 400 (compartida) | 2.125 → 2.625 | 4 |
| Escudo | 1 → 10 | — (bloquea, ver 8.2) | −34 % → −10 % | 100 → 300 | — | 40 (al bloquear) |
| Arco | 1 → 10 | ×5.0 → ×10.0 (según la carga) | −15 % → −3 % | 100 → 150 | — (carga, ver 8.6) | 25 |
| Martillo de guerra (especial) | 1 → 10 | ×4.0 → ×8.0 | −60 % → −20 % | 150 → 200 | 1.0 → 2.0 | 0 (la onda, 6) |
| Lanza (especial) | 1 → 10 | ×4.0 → ×7.0 | −30 % → −5 % | 200 → 250 | 1.4 → 2.0 | 4 |
| Báculo (especial) | 1 → 10 | — (daño mágico +10 % → +90 %) | −20 % → −5 % | 50 → 120 | — | — |
| Arco Élfico (especial) | 1 → 10 | ×10.0 → ×20.0 (según la carga) | −20 % → **+10 % (buff)** | 150 → 200 | — (carga, ver 8.6) | 30 |
| Hacha de batalla (épica) | 1 → 5 | ×10 → ×20 | −50 % → −10 % | 200 → 300 | 1.5 → 2.5 (vueltas/s) | 10 |
| Ballesta (épica) | 1 → 5 | ×4 → ×8 | −10 % → **+20 % (buff)** | 300 → 500 | — (0.4 s entre disparos) | 20 |
| Dagas del tirano (épica) | 1 → 5 | ×3 → ×6 | −10 % → **+30 % (buff)** | 300 → 600 | 3 → 5 | 10 |
| Orbe mágico (épica) | 1 → 5 | — (daño mágico +30 % → +150 %) | −15 % → 0 % | 70 → 150 | — | — |
| Darkness: Neutral (legendaria) | 1 → 3 | ×20 → ×50 | −30 % → 0 % | 498 → 999 | 0.8 → 1 | 40 |
| Darkness: Shadow | 2 → 3 | ×105 → ×150 | −60 % → −40 % | 748 → 999 | 0.65 → 0.9 | 49 |
| Darkness: Crimson Shadow | 3 | ×40 | **+40 % (buff)** | 999 | 5 | 10 |
| Eternal Darkness Requiem | — | ×299 | **+49 % (buff)** | 9498 | 4 | 9 |
| Orbe divino del infinito (legendaria) | 1 → 3 | — (daño mágico +200 % → +500 %) | 0 % → **+20 % (buff)** | 100 → 200 | — | — |
| Juicio divino (legendaria) | 1 → 3 | ×10 → ×30 | 0 % → **+30 % (buff)** | 500 → 999 | — (0.4 s entre disparos) | 0 |

> El daño se calcula sobre la **fuerza actual**, así que también se beneficia de Burst de Fuerza.

### 8.2 Particularidades

- **Dagas Simples:** son **dos** hojas (una por flanco), más pequeñas; a **nivel máximo** su debuff se convierte en un **buff de +10 %** de velocidad. Las dos comparten la misma durabilidad.
- **Escudo:** no inflige daño, **protege**.
  - **Bloqueo (desenfundado):** su hitbox es un **arco frontal de 120°** (60° a cada lado de hacia donde mira el portador) y el escudo **se dibuja como una banda curva que ocupa exactamente ese arco**, así se ve dónde bloquea. Lo que llega por ese arco se **bloquea entero**: golpes de arma, proyectiles y mordidas, físicos o mágicos, incluidos los ataques de la **fauna** (embestida del jabalí, mordidas de zorro, lobo y cocodrilo y zarpazo del oso, que entonces tampoco desangra ni resta el 30 % extra al escudo). El portador no recibe daño ni efectos (un ataque bloqueado no aplica efectos). Solo bloquea desenfundado, que es cuando aplica su debuff de velocidad. Con [H] se marca el arco sobre el dibujo.
  - **Desgaste:** pierde de durabilidad el daño bloqueado **menos su reducción**: **20 %** a nivel 1 → **70 %** a nivel 10 (lineal). Ej.: a nivel 10, un golpe de 100 le quita 30 de durabilidad. Cada bloqueo **empuja al portador** 2 puntos.
  - **Empuje al bloquear:** cada vez que recibe un golpe, el escudo **repele al atacante con 40 puntos de empuje**, más que cualquier arma (el mayor es el Arco con 25). Contra una espada funciona como un choque: el golpe no hace daño y el arma atacante pierde 1 de durabilidad.
  - **No bloquea:** la Onda Sonora, el Aura Eléctrica, el daño de terreno, el autodaño (Aura Eléctrica, autoveneno de Golpe de Suerte) ni los efectos ya aplicados (quemadura, veneno, desangrado), que siguen haciendo daño.
  - **Pasiva:** mientras sea la herramienta del personaje y **no esté roto** (enfundado o no), sube los **máximos** de escudo físico y mágico un **15 %** (nivel 1) → **30 %** (nivel 10) de su base. Es un porcentaje: con 0 de escudo sigue en 0. Si el escudo se rompe, el bonus desaparece hasta repararlo.

- **Martillo de guerra:** golpea de frente y, al caer, suelta una **onda** de 70 px: hace el **50 %** del daño a los enemigos que el martillo no tocó y empuja un poco (6) a todos. Entre todos los animales alcanzados por la onda gasta como mucho 1 de durabilidad.
- **Lanza:** estocada hacia delante con el **doble de alcance** que el Mandoble; no golpea a los lados.
- **Báculo:** no golpea ni bloquea. **En la mano** aumenta el daño mágico del portador (también el de Cortar y el de la onda del anillo de sobrecarga). Pierde 1 de durabilidad por cada habilidad de daño mágico que lanza.
- **Arco Élfico:** como el Arco, con **flechas infinitas** y una **mira** de puntos rojos hasta los 300 px.
- **Hacha de batalla:** manteniendo [Espacio] **gira alrededor** del personaje y golpea a cada enemigo una vez por vuelta. Empieza al 40 % de su velocidad y llega al tope en 3 s.
- **Ballesta:** cada pulsación de [Espacio] dispara con el daño y el alcance máximos (0.4 s como mínimo entre disparos). Comprar flechas **llena el carcaj** (50 → 100 flechas por 10 → 30 de energía).
- **Dagas del tirano:** cargan **furia** (+1/s atacando, aciertes o no; −1/s sin atacar). A 100, durante **10 s**: +10 % de vida máxima (y esa vida), velocidad y daño del arma, con las dagas en la mano. Después, 20 s de recarga.
- **Orbe mágico:** como el Báculo y, en la mano, **+20 de energía máxima** y **+2 de energía por segundo**.
- **Orbe divino del infinito:** igual, con **+100 de energía máxima** y **+5 por segundo**.
- **Juicio divino:** dispara como la Ballesta con **flechas infinitas** y una mira dorada. Cada objetivo herido queda **marcado**: a los 10 s, durante 20 s, cada 0.3 s le llegan **4 flechas de 50 de daño** desde los puntos cardinales. No lo persiguen.
- **Darkness:** mandoble con **3 modos** que se desbloquean con su nivel; se cambian con **[Q]** o con el botón "Modo" del panel. Solo hacen efecto con ella en la mano.
  - **Neutral:** **Espectro** permanente. Golpear a alguien lo quita 2 s.
  - **Shadow Darkness:** **Fuerza Colosal** permanente, al máximo.
  - **Darkness of the Crimson Shadow:** **furia** (+5/s atacando, −1/s sin atacar). A 100, durante 15 s: +20 % de vida máxima, velocidad y daño, +0.5 de cadencia y 10 de vida por segundo. Después, 10 s de recarga. Cada segundo de furia suma **0.1 de corrupción**.
  - **Corrupción:** se queda en el arma (también en la tumba o con un Tótem). Al llegar a **100** te divides: un **demonio corrupto** con el **doble** de tus estadísticas te persigue a todas partes, incluida la casa y aunque seas invisible.
    - **Si mueres** con él vivo, pierdes el progreso para siempre (ver 7.1). Un Tótem te salva, pero el demonio sigue.
    - **Si lo vences**, tus estadísticas se duplican y la espada evoluciona a **Eternal Darkness Requiem**: Espectro y Fuerza Colosal a la vez, sin corrupción, y furia +10/s que no baja (30 s: +99 % de vida máxima, velocidad y daño, +9 de cadencia y 99 de vida por segundo).

### 8.3 Durabilidad y rotura

- **Desgaste:** cada golpe que hace daño gasta 1 punto de durabilidad, y cada **choque de armas** gasta 1 punto a cada arma (ver 8.5).
- **Rotura:** al llegar a 0, el arma se rompe, pierde todos los niveles (vuelve a nivel 1; las legendarias conservan el suyo) y queda inutilizable.
- **Reparación:** la única forma de repararla es **subirla de nivel**; recupera toda su durabilidad. Las legendarias se reparan por **4 puntos** o si vuelven a salir en el Gacha.

### 8.4 Diferencias estéticas de tamaño

Solo visual: Espada Ligera 20 % más grande; Espada Larga 20 % más larga y 10 % más ancha; Mandoble 20 % más largo y 30 % más ancho.

### 8.5 Golpe con el arma (combate cuerpo a cuerpo)

- **Golpear:** con el arma desenfundada (y sin romper), **[Espacio]** lanza un golpe. **Mantener [Espacio]** encadena golpes seguidos al ritmo de la cadencia. El Escudo no golpea.
- **Animación:** la hoja barre un **arco** (de 70° a −40°) durante **0.18 s**, con un destello blanco en el filo. La **hitbox del arma está activa durante toda la animación**, y cada golpe solo puede dañar **una vez** a cada enemigo.
- **Cadencia:** golpes por segundo = cadencia del arma (sube con su nivel) **+** bonus de cadencia del personaje (+0.1 por punto). El tiempo entre golpes es 1 / cadencia. El panel izquierdo muestra la cadencia real.
- **Al acertar en el cuerpo:** hace el daño del arma (físico, Fuerza × multiplicador), gasta 1 de durabilidad y **empuja** al enemigo con los puntos de empuje fijos del arma (dagas 4, ligera 8, larga 12, mandoble 20).
- **Choque de armas:** si durante el golpe tu hoja toca la espada del enemigo, **chocan**: ambos salen repelidos con la misma fuerza (la mayor de los empujes de las dos armas), las **dos armas pierden 1 de durabilidad** y ese golpe ya no daña el cuerpo. El choque tiene **prioridad** sobre el golpe al cuerpo.
- **Aturdir (animales):** cada golpe de arma que acierta a un animal **retrasa su siguiente ataque 0.3 s** (si ya estaba en recarga, no se la alarga). Después ese animal queda **1 s** sin poder aturdirse otra vez, para que las armas rápidas no lo bloqueen del todo. Pegar primero tiene ventaja.
- **Invulnerabilidad tras un golpe:** al recibir un golpe (mordida, zarpazo, embestida o la espada del maniquí) el personaje queda **0.5 s** sin poder recibir otro golpe: ni daño, ni desangrado, ni desgaste del Escudo. Así una manada no encadena mordidas. No protege de efectos que ya tienes (desangrado, veneno, quemadura), de las ondas (rugido del oso, onda del lobo solitario) ni del terreno.
- **Parpadeo rojo:** todo lo que tiene vida (personaje, maniquí, animales y sombras) **parpadea en rojo** dos veces durante 0.3 s cada vez que pierde vida, por cualquier causa. No se ve si el ser está invisible, en su cueva, sumergido o escondido.

### 8.6 Arco (daño físico a distancia)

Arma de **daño físico** que dispara **flechas de energía** (la energía es solo su aspecto y lo que cuesta comprarlas; el daño es físico y lo amortigua el escudo físico). No golpea cuerpo a cuerpo y no tiene hitbox de hoja, así que **no choca** con las espadas.

- **Cargar y disparar:** con el arco desenfundado, **mantén [Espacio]** para tensar la cuerda y **suelta** para disparar hacia donde mira el personaje. Cuentan los **segundos completos** de carga:

| Carga | Alcance | Daño (% del daño del arma) |
|---|---|---|
| menos de 1 s | — (no dispara ni gasta flecha, para evitar el spam) | — |
| 1 s | 100 | 20 % |
| 2 s | 150 | 40 % |
| 3 s | 200 | 60 % |
| 4 s | 250 | 80 % |
| 5 s o más | 300 | **100 %** (se queda al máximo hasta soltar) |

- **Moverse cargando:** se puede, con una ralentización extra de **−10 %** de velocidad mientras se tensa (se suma al debuff del arma). Guardar el arco cancela la carga.
- **La flecha:** el daño se calcula al soltar (Fuerza actual × multiplicador × % de la carga). Se detiene en el **primer enemigo** que toca: le hace el daño físico, lo **empuja 25 puntos** y gasta **1 de durabilidad** del arco. Las **rocas la bloquean** (desaparece) y **atraviesa los arbustos** sin romperlos. Si no choca con nada, se queda **clavada** al final de su alcance **3 s** solo como ambientación (ya no hace daño).
- **Carcaj y compra de flechas:** el arco empieza con el carcaj lleno. Las flechas se compran en **lotes de 10** con energía, con **[R]** o con el botón del panel izquierdo. Las que **no caben se pierden** y la energía se cobra entera (ej. con 9 de 10 y comprando 10, solo se suma 1). No se puede comprar con el carcaj lleno ni sin energía suficiente. Si el arco **se rompe**, vuelve a nivel 1 y el carcaj se reduce a 10.

| Nivel | Daño (×Fuerza) | Daño con Fuerza 2 (5 s) | Debuff velocidad | Durabilidad | Carcaj | Lote de 10 flechas |
|---|---|---|---|---|---|---|
| 1 | ×5.0 | 10 | −15 % | 100 | 10 | 10 En. |
| 2 | ×6.25 | 12.5 | −12 % | 110 | 15 | 15 En. |
| 3 | ×7.5 | 15 | −9 % | 120 | 20 | 20 En. |
| 4 | ×8.75 | 17.5 | −6 % | 130 | 25 | 25 En. |
| 5 | ×10.0 | 20 | −3 % | 150 | 30 | 30 En. |

El coste del lote **sube** con el nivel a propósito. **Aspecto:** arco de madera delante del personaje; la cuerda se tensa según la carga y muestra la flecha cian encajada. En el panel izquierdo se ven las flechas (x / carcaj), la carga actual (alcance y %) con su barra, y el botón de compra (gris si no se puede).

---

## 9. Habilidades

Se equipan en las teclas **[2]**, **[3]** y **[4]** (hasta 3 elegidas en la creación). Consumen energía y tienen recarga. Nivel máximo **20** (Regeneración Inversa y Paso 0: **10**).

### 9.1 Destello

Buff de velocidad **+52 % → +90 %**, duración **10 → 18 s**, recarga **5 → 1 s**, debuff de fatiga al acabar **−20 % → 0 %**, coste **10 → 40 En.**

**Potenciada: Relámpago (niveles 21 – 30).** Sale en el **Gacha mejorado** (desde el nivel 20 del personaje). Si sale con Destello por debajo del 20 queda desbloqueada pero inactiva hasta subirlo al 20; entonces la habilidad pasa a llamarse **Relámpago**, su máximo sube a **30** y cada nivel cuesta **2 puntos**. Buff de velocidad **+100 % (nv21) → +180 % (nv29) y +200 % en el 30**; duración **19.2 → 30 s** y coste **42 → 60 En.** (lineales); recarga **1 s**; sin fatiga. **Aura eléctrica** mientras está activo: radio **70 px** (Aura Eléctrica: 100), **5 de daño mágico cada 0.5 s** a cada enemigo dentro y **0.5 de daño mágico por segundo** al portador (lo frena su escudo mágico). El Destello que otorga Golpe de Suerte es siempre el normal. Se pierde al morir sin tótem.

**Habilidades potenciadas (común a todas):** cada habilidad puede tener una versión potenciada (`HabilidadBase.POTENCIADA`) que solo sale en el Gacha mejorado si ya está diseñada. Se ve con un **borde eléctrico animado** y el nombre en dorado en el panel derecho y en el inventario.

### 9.2 Burst de Fuerza

Buff de fuerza **+21 % → +40 %**, duración **6 → 10 s**, recarga **12 → 8 s**, coste **15 → 35 En.**

**Potenciada: Fuerza Colosal (niveles 21 – 30).** Sale en el **Gacha mejorado**; se usa con Burst de Fuerza en el nivel 20 (antes queda desbloqueada pero inactiva) y cada nivel cuesta **2 puntos**. Todo **lineal** desde el nivel 20: fuerza **+46 % (nv21) → +100 % (nv30)**, duración **11.5 → 25 s**, recarga **7.6 → 4 s**, coste **39 → 70 En.** **Pasiva mientras está activa:** cada golpe del arma o flecha del Arco le quita al **escudo físico** del enemigo un **30 % más** de lo que este absorbe; el daño a la vida no cambia (rompe escudos más rápido; hoy solo tienen escudo físico el cocodrilo y el maniquí). Las habilidades y las invocaciones no la usan. Se ve con un **halo rojo que late** alrededor del personaje. El Burst que otorga Golpe de Suerte es el normal.

### 9.3 Disparo Veloz

Esfera recta **muy rápida**: su punto fuerte es la velocidad del proyectil, **14 → 35** (lineal). Daño mágico **fijo 8 → 25** (lineal; no depende del arma), coste fijo **15 → 35 En.** (15 +5 cada 5 niveles), recarga **4 → 2 s** (lineal). Ajuste (nerf) del 24/11/2026: antes era velocidad 14 → 40, daño 8 → 30 y recarga 2 → 0.5 s. Se detiene en el **primer enemigo** que toca (daño mágico) o en las rocas (se comprueba su trayecto en cada frame para que no salte rocas pequeñas).

**Potenciada: Ráfaga Veloz (niveles 21 – 30).** Sale en el **Gacha mejorado**; se usa con Disparo Veloz en el nivel 20 y cada nivel cuesta **2 puntos**. Cada activación lanza una **ráfaga**: **2 disparos (nv21) → 10 (nv29 y nv30)**, uno cada **0.5 s**, cada uno hacia donde miras en ese momento con un desvío al azar dentro de un **cono de 15°**. En el nivel 30, **2 de los 10 son rojos** (al azar) y hacen **35** de daño. Lineal desde el 20: velocidad **36 → 45**, daño **25.5 → 30**, coste **37 → 50 En.** (una vez por ráfaga) y recarga **1.85 → 0.5 s**, que empieza tras el último disparo. Cada disparo se detiene en el primer enemigo (daño mágico). Durante la ráfaga no se puede relanzar; si la guardas a mitad se cancelan los disparos que faltan.

### 9.4 Invocar Conejos

Invoca **5 conejos** detrás del personaje (esferas verdes con cara `:3`). No se puede reinvocar hasta que todos mueran; con 2 o más vivos nacen **floor(vivos/2)** cada **10 s × (1 + vivos / 10)** (más lento cuantos más hay: 15 s con 5 vivos, 30 s con 20), hasta un máximo de **50** (de 5 a 20 conejos en ~77 s; a 50 en ~3.5 min). Por conejo: Vida **5 → 20** (+3 cada 4 niveles), Velocidad **3 → 12.5**, Daño **0.1 → 7.7**. Coste fijo **80 En.** Al morir todos, **30 s de recarga** antes de reinvocar. Se les puede poner en **modo combate** (ver 9.11).

### 9.5 Carga de Fuego

Esfera de fuego con **dos modos**: pulsar = disparo rápido; mantener la tecla hasta **5 s** = carga más daño y tamaño, y dispara al soltar. Daño base **20 → 39** (+1 por nivel). Se detiene en el **primer enemigo** que toca y le aplica **quemadura**: 1 de daño por segundo (**ignora escudos**, como el desangrado). Cada segundo completo de carga cambia el daño, el tamaño, la quemadura y la recarga:

| Carga | Daño (× base) | Nv 1 | Nv 20 | Quemadura | Recarga |
|---|---|---|---|---|---|
| Toque | ×0.6 | 12 | 23.4 | 2 s | 8 s |
| 1 s | ×0.8 | 16 | 31.2 | 3 s | 9.4 s |
| 2 s | ×1.0 | 20 | 39 | 4 s | 10.8 s |
| 3 s | ×1.3 | 26 | 50.7 | 5 s | 12.2 s |
| 4 s | ×1.6 | 32 | 62.4 | 6 s | 13.6 s |
| 5 s | ×2.0 | 40 | 78 | 7 s | 15 s |

**No es acumulable**: reaplicarla reinicia la duración y se queda con el mayor daño por segundo. El enemigo quemado muestra un **anillo naranja**.

La energía se gasta **en tiempo real**: al pulsar se cobran 15 y cada segundo completo de carga cobra su parte (+5, +5, +5, +5 y +10; 45 en total a 5 s). Si no queda energía para el siguiente segundo, la carga se detiene en el nivel ya pagado y dispara con él al soltar.

**Potenciada: Estrella Ígnea (niveles 21 – 30).** Sale en el Gacha mejorado; se usa con Carga de Fuego en el nivel 20 y cada nivel cuesta **2 puntos**. Daño base **40 → 49** (+1 por nivel). La carga llega a **8 s** (×2.2, ×2.4, ×2.6); la recarga sigue la regla de siempre (8 s + 1.4 s por segundo de carga) y la quemadura dura **1 s más** que en Carga de Fuego (3 → 11 s). Lleva una **estrella roja** en el centro. Al chocar con **cualquier cosa** (enemigo, roca, tronco o arbusto) se apaga y **0.5 s después explota** en **100 px**: **30 % del daño del impacto** (mágico) a todos los enemigos dentro, incluido el golpeado (al jugador no le hace daño); **destruye** rocas (salvo gigantes y cuevas de oso), árboles y arbustos (salvo el arbusto donde estás escondido); el **agua** que toca se **evapora para siempre** (queda tierra del color de la orilla: ya no frena, no hace daño de lago profundo y desaparecen sus peces y ranas); y deja **suelo en llamas 10 s** que hace **1 de daño por segundo** a los enemigos dentro (ignora escudos; varias zonas no se suman).
Tabla completa en `Tablas_Escalado.md` (2.5).

### 9.6 Aura Eléctrica

Aura de 100 px de radio que sigue al personaje. Buff de velocidad **+5 % → +15 %** y **1 → 5** de daño mágico por segundo a cada enemigo dentro del aura (lo amortigua su escudo mágico). Mientras está activa, el portador recibe **0.5 de daño mágico por segundo** (lo amortigua su escudo mágico). Duración **10 → 20 s**, recarga **40 → 60 s**, coste **20 → 58 En.** (+2 por nivel).

**Potenciada: Vestigios Míticos (niveles 21 – 30).** Sale en el Gacha mejorado; se usa con Aura Eléctrica en el nivel 20 y cada nivel cuesta **2 puntos**. Todo lineal desde el nivel 20: radio **100 → 120 px**, velocidad **+15 % → +50 %**, daño **5 → 12 por segundo** a cada enemigo dentro (mágico), autodaño **0.5 → 1 por segundo** (mágico), duración **20 → 40 s**, recarga **60 → 80 s** y coste **58 → 80 En.** **Pasiva "Golpes eléctricos"** (solo con el aura activa): los golpes del arma y las flechas hacen **+1 % → +10 %** de daño (se suma al anillo de Fuerza) y **aturden** al enemigo **0.1 → 1 s** (no se mueve ni ataca; no acorta una telaraña más larga); el mismo enemigo no se vuelve a aturdir hasta **1.5 s** después. El aura y el marco son **azules y amarillos** con chispas de esos dos colores.

### 9.7 Reforzamiento Mágico

Campo de fuerza **azul celeste** (solo el contorno, delgado) un **10 % más grande** que el personaje. Bloquea **daño físico y mágico**: absorbe todo el daño hasta agotar su **dureza**. Si la dureza se agota antes de terminar la duración, el campo **se rompe**, entra en recarga y el daño sobrante pasa a los escudos y a la vida.

| Nivel | Dureza | Duración | Recarga | Coste En. |
|---|---|---|---|---|
| 1 | 200 | 1 s | 20 s | 10 |
| 5 | 260 | 3 s | 18 s | 15 |
| 10 | 335 | 5 s | 15 s | 20 |
| 15 | 410 | 7 s | 10 s | 25 |
| 20 | **500** | 10 s | 8 s | 30 |

Todo sube **lineal** entre los niveles de la tabla (ej. nivel 3: 230 de dureza, 2 s, 19 s, 13 En.). Golpe de Suerte otorga el campo con estos mismos valores.

**Potenciada: Reforzamiento Inverso (niveles 21 – 30).** Sale en el Gacha mejorado; se usa con Reforzamiento Mágico en el nivel 20 y cada nivel cuesta **2 puntos**. Campo **azul marino** (mismo contorno) y marco azul marino y celeste. Se **enciende y se apaga con la misma tecla** y **no tiene duración**: gasta **energía por segundo** y encenderlo cuesta lo mismo que un segundo (sin esa energía no se enciende). La regeneración de energía sigue normal. Si se queda sin energía **se apaga solo**. La dureza **no se regenera**: solo se rellena al apagarlo y volver a encenderlo. Al apagarse por cualquier motivo (tecla, rotura o sin energía) entra en **recarga**. Con el campo de Golpe de Suerte activo a la vez, absorbe primero el otorgado y luego el Inverso al 50 % (regla general).

| Nivel | Dureza | Duración | Recarga | Energía por segundo |
|---|---|---|---|---|
| 20 | 500 | Infinita | 8 s | 5 |
| 22 | 600 | Infinita | 7 s | 4.5 |
| 25 | 700 | Infinita | 6 s | 4 |
| 27 | 800 | Infinita | 5 s | 3.5 |
| 30 | **900** | Infinita | 3 s | 3 |

Lineal entre los niveles de la tabla (ej. nivel 21: 550 de dureza, 7.5 s, 4.75 En./s).

### 9.8 Regeneración Inversa

Habilidad **mágica** que se **mantiene pulsada** y **no tiene recarga**. Mientras la tecla sigue pulsada, cada intervalo completo cobra energía y cura vida (sin pasar de la vida máxima; con la vida llena no cobra; si falta menos de lo que cura, cura solo eso con el coste normal). Si no hay energía para el siguiente intervalo, deja de curar hasta volver a pulsar. Mientras mantienes la tecla vas un **20 % más lento** (la Regeneración que otorga Golpe de Suerte no frena). Mientras está activa muestra el mismo contorno que el Reforzamiento Mágico, en **rosa**. Nivel máximo **10**; cada mejora cuesta **2 puntos** (como las armas).

| Nivel | Cura | Energía | Cada |
|---|---|---|---|
| 1 – 2 | +2 | −5 | 4 s |
| 3 – 5 | +4 | −10 | 3.5 s |
| 6 – 8 | +8 | −20 | 3 s |
| 9 | +10 | −20 | 2.5 s |
| 10 | +12 | −25 | 2 s |

**Potenciada: Inversión Vital (niveles 11 – 15).** Sale en el Gacha mejorado; se usa con la habilidad en el nivel 10 y los niveles 11 – 15 cuestan **3 puntos**. Aparece un botón **Modo** en la tarjeta del panel y del inventario que alterna entre dos modos con el **mismo nivel**: cambiar corta la canalización y hay **4 s** de espera entre cambios. Los dos se mantienen pulsados, actúan cada **2 s** y frenan lo que marca la tabla.

- **Regeneración Inversa:** igual que la normal, con más curación.
- **Inversión Vital:** cobra **vida directa** (no pasa por escudos ni por Reforzamiento) y da **energía** sin pasar del máximo; con la energía llena no cobra. **No te puede matar:** no se enciende ni sigue si el cobro te dejaría con menos de **5 de vida**. Cada cobro lanza una **onda rosa** de **150 px** que cura a todas las sombras aliadas (invocaciones y sombras de anillo), no al personaje. Contorno **rosa y azul marino**.

| Nivel | Regeneración (vida / energía) | Inversión (vida / energía) | Onda a sombras | Velocidad |
|---|---|---|---|---|
| 10 | +12 / −25 | −4 / +5 | +2 | −20 % |
| 11 | +14 / −28 | −8 / +10 | +4 | −16 % |
| 12 | +16 / −32 | −12 / +14 | +6 | −12 % |
| 13 | +18 / −36 | −16 / +19 | +8 | −8 % |
| 14 | +20 / −40 | −20 / +24 | +10 | −4 % |
| 15 | **+22 / −44** | **−25 / +30** | **+12** | 0 % |

**Antiabuso:** Regeneración cuesta ~2 En. por vida e Inversión da 1.2 En. por vida, así que una vuelta completa siempre pierde (nv15: 25 vida → 30 En. → 15 vida); no se puede fabricar vida ni energía alternando los modos.

### 9.9 Golpe de Suerte

Al lanzarla otorga un **resultado aleatorio**: Burst de Fuerza, Destello, Reforzamiento Mágico, Regeneración Inversa, Aura Eléctrica o **Paso 0** (como efecto temporal, sin coste extra), **energía al máximo**, **escudos al máximo** (físico y mágico), **Disparo Venenoso** o **nada**. "Nada" tiene un **30 %** y los otros **9** resultados se reparten el resto a partes iguales (**≈7.78 %** cada uno); en **nivel 20** "nada" baja al **5 %** y el resto se reparte igual (**≈10.56 %** cada uno).

**Disparo Venenoso es un resultado negativo:** no dispara nada; **envenena al portador** con el veneno del nivel que marca el tramo, pero a la **mitad del daño** y en la **mitad de la duración** (ej. tramo nv1: 10 de daño en 10 s; nv20: 50 de daño en 20 s). Es daño mágico, así que lo amortigua su escudo mágico. Cuenta como resultado instantáneo (espera básica). Paso 0 otorgado no pasa de su nivel máximo (10).

| Nivel | Coste En. | Nivel de la habilidad otorgada | Duración otorgada | Espera (instantáneos) | Recarga |
|---|---|---|---|---|---|
| 1 – 4 | 15 | 1 | 5 s | 5 s | 5 s |
| 5 – 9 | 20 | 5 | 10 s | 5 s | 8 s |
| 10 – 14 | 25 | 10 | 15 s | 5 s | 12 s |
| 15 – 19 | 30 | 15 | 20 s | 5 s | 15 s |
| 20 | 50 | 20 | 30 s | **2 s** | 20 s |

- **Bloqueo:** no se puede volver a lanzar hasta que termine lo otorgado; **después** empieza la recarga. Así nunca hay dos resultados a la vez.
- **Habilidad otorgada:** tiene las estadísticas de su nivel pero dura lo que marca la tabla. Si termina antes (por ejemplo, el Reforzamiento se rompe), la recarga empieza en ese momento. El Destello otorgado no deja fatiga.
- **Regeneración otorgada:** cura sola, sin pulsar ni gastar energía, con sus propios tiempos: 4 s (+1 cada 2 s) en nv 1–4, 6 s en nv 5–9, 8 s en nv 10–14, 10 s (+2 cada 2 s) en nv 15–19 y 10 s (+2 cada 1 s) en nv 20.
- **Resultado instantáneo** (energía, escudos o nada): bloquea durante la espera básica y luego empieza la recarga.
- **Misma habilidad activa dos veces** (equipada y otorgada): sus efectos buenos **se suman**. La otorgada por Golpe de Suerte aporta siempre el **100 %** y la equipada solo el **50 %**, sin importar su nivel ni el orden en que se activen (ej. Burst otorgado +21 % y equipado +35 % = +21 % + 17.5 % = **+38.5 %**). Reforzamiento: absorbe primero el campo otorgado y luego el equipado al 50 % de eficacia. Regeneración: la equipada cura al 50 %. Cuando una termina, la otra vuelve al 100 %. Costes, recargas, combo y efectos negativos (fatiga del Destello, autodaño del Aura) no cambian.

**Potenciada: Afortunado (niveles 21 – 30).** Sale en el Gacha mejorado; cada nivel cuesta **2 puntos**. Los niveles impares usan los valores del par anterior. Al lanzarla otorga un resultado al azar entre **10** (y "nada"): **Fuerza Colosal, Relámpago, Reforzamiento Inverso, Vestigios Míticos, Espectro** (la potenciada al nivel de Afortunado, sin pasar de su máximo: Espectro sale al 15), **Nube de Corrosión** (solo el humo de Corrosión, con el tope del nivel: 10 % → 30 %, sin veneno), **Inversión Vital (vida)** y **(energía)** (curan o dan energía solas, sin gastar nada, con sus propios tiempos), **Energía +100 %** y **Escudos +100 %** (el máximo se duplica y se rellena durante **40 s**; al terminar vuelve a su máximo y se recorta lo que sobre). El resultado negativo de Disparo Venenoso desaparece. No hace falta tener desbloqueada la potenciada que sale.

- **"Nada":** 5 % (**1 % en el nivel 30**); el resto se reparte igual (9.5 % cada uno; 9.9 % en el 30).
- **Coste al azar:** para lanzarla hace falta el **mínimo** del rango; se cobra el mínimo y después el resto del coste sorteado **sin bajar de 0** (con 30 de energía y un coste de 40 te quedas en 0). En el 30 cuesta **77** fijo.
- **Bloqueo:** las cinco potenciadas y la Nube bloquean Afortunado mientras duran (después empieza la recarga). **Energía +100 %, Escudos +100 % e Inversión Vital** no bloquean (espera básica y recarga), pero **no pueden volver a salir hasta que terminen**: salen del sorteo y su parte se reparte entre los demás.
- **Otorgadas:** Reforzamiento Inverso otorgado no gasta energía por segundo y dura lo que marca la tabla (o hasta romperse); Relámpago otorgado **mantiene su autodaño**; Espectro otorgado no se rompe al atacar. Las pasivas (Fuerza Colosal, golpes eléctricos de Vestigios) y las auras también funcionan otorgadas.
- **Misma habilidad dos veces** (equipada y otorgada): la otorgada aporta el 100 % y la equipada el 50 %, igual que en Golpe de Suerte (también el daño del aura).
- Contorno de la tarjeta dorado y verde.
- **Corrección (26/11/2026):** las auras otorgadas (Aura Eléctrica, Relámpago) ahora sí hacen daño a los enemigos; antes solo se aplicaba el de las habilidades equipadas.

| Nivel | Coste En. | Nivel otorgado | Duración otorgada | Espera (no bloquean) | Recarga | Inversión Vital (vida) | Inversión Vital (energía) | Tope nube | Nada |
|---|---|---|---|---|---|---|---|---|---|
| 20 | 20 – 40 (al azar) | 20 | 30 s | 8 s | 20 s | 2/s × 10 s = 20 | 6/s × 10 s = 60 | 10 % | 5 % |
| 22 | 30 – 60 (al azar) | 22 | 32 s | 8 s | 22 s | 2/s × 12 s = 24 | 6/s × 12 s = 72 | 14 % | 5 % |
| 24 | 40 – 80 (al azar) | 24 | 34 s | 8 s | 24 s | 2/s × 14 s = 28 | 6/s × 14 s = 84 | 18 % | 5 % |
| 26 | 50 – 100 (al azar) | 26 | 36 s | 8 s | 26 s | 3/s × 16 s = 48 | 6/s × 16 s = 96 | 22 % | 5 % |
| 28 | 60 – 100 (al azar) | 28 | 38 s | 5 s | 28 s | 3/s × 18 s = 54 | 7/s × 18 s = 126 | 26 % | 5 % |
| 30 | 77 | 30 | 30 – 50 s (al azar) | 1 – 5 s (al azar) | 10 – 40 s (al azar) | 4/s × 20 s = 80 | 8/s × 20 s = 160 | 30 % | 1 % |

### 9.10 Regla de combo

Lanzar una habilidad mientras otra sigue activa cuesta un **+5 % de la energía actual**.

---

### 9.11 Invocar Lobos

Invocación **mágica** (segunda de las 10 Artes de las Sombras): la habilidad gasta energía, pero las **mordidas de los lobos hacen daño físico** (las amortigua el escudo físico del objetivo). Invoca **3 lobos** detrás del personaje (cuerpo gris con orejas y ojos rojos). No se puede reinvocar hasta que mueran todos; al morir el último hay **30 s de recarga**. Cada golpe tiene un **33 %** de aplicar **desangrado** al objetivo: recibe **5 golpes de 1 de vida, uno cada 2 s** (ignora escudos). Se cuenta **por golpes, no por tiempo**, así el daño total es siempre 5 sin importar los FPS. El efecto sigue **activo hasta que cae el último golpe** y mientras dura reduce **toda curación un 50 %**. **No es acumulable**: reaplicarlo solo reinicia los 5 golpes.

| Nivel | Vida | Velocidad | Daño | Coste En. |
|---|---|---|---|---|
| 1 | 10 | 10 | 8 | 90 |
| 5 | 22 | 12 | 12.6 | 90 |
| 10 | 37 | 14 | 18.4 | 90 |
| 15 | 52 | 16 | 24.2 | 90 |
| 20 | 67 | 18 | 30 | 90 |

La vida sube **+3 por nivel**, la velocidad **+2 cada 5 niveles** y el daño escala de forma lineal de **8 a 30** (nivel 1 a 20). Coste fijo **90 En.** Nivel máximo **20**. **Ordenar el ataque** a un enemigo en modo combate (clic derecho sobre él) cuesta **5 En.** (nivel 1) → **10 En.** (nivel 20); sin energía suficiente la orden no se da (ir a un punto o llamarlos es gratis). Tabla completa en `Tablas_Escalado.md` (2.10).

No confundir con los **lobos salvajes** de la fauna (ver 10.2), que son enemigos.

### 9.12 Modo combate (invocaciones sombrías)

Conejos, lobos y la araña (ver 9.16) comparten el **modo combate**. Con la invocación ya activa, **mantener su tecla** ([2], [3] o [4]) las pone en guardia (se les **encienden los ojos** al instante). Mientras mantienes la tecla, el **clic derecho** da la orden:

- **Clic derecho sobre un enemigo** (p. ej. el maniquí): lo fijan como objetivo y lo **persiguen aunque se mueva**, atacándolo hasta que muera. Al morir el objetivo vuelven a seguirte.
- **Clic derecho en terreno libre**: van a ese punto.
- **Clic derecho junto a ti**: las llama de vuelta (vuelven a seguirte).

La orden **persiste aunque sueltes la tecla**, así conservas tu movilidad (el **clic izquierdo** sigue moviendo solo a tu personaje) mientras las sombras siguen atacando. Con una orden en curso, **volver a mantener la tecla y soltarla sin dar otra orden** las devuelve al **estado pasivo** (te siguen); si mientras la mantienes das otra orden con el clic derecho, se queda la nueva. Atacan **por intervalos** (1 golpe/s por criatura) y, por el retroceso al golpear (ver sección 10), no apilan todo su daño de golpe.

Los conejos tienen la cara `:3` con los **ojos rojos**, que en modo combate brillan con un halo. La araña es la excepción: el clic derecho **siempre la manda a un punto** (no persigue enemigos).

### 9.13 Cuerpos sólidos (sin solapamientos)

El personaje, el maniquí, las invocaciones y los **animales con cuerpo** de la fauna (conejos fuera de la madriguera, venados, jabalíes, zorros visibles, lobos, osos fuera de la cueva y cocodrilos emergidos) tienen **hitbox circular** (su radio): pueden **recibir daño** y **no se solapan** entre sí. Al chocar se separan según su **masa**: araña 0.6, conejo 1, lobo 3, personaje 100 (sus invocaciones apenas lo desplazan) y maniquí fijo (nada lo mueve, salvo su propio retroceso). Con [H] se ven las hitboxes del maniquí y de las invocaciones (círculos magenta).

### 9.14 Cortar

Habilidad de **daño mágico** (categoría Ataque Mágico). Lanza hacia donde mira el personaje una **cuchilla delgada** en línea recta, del largo aproximado de la Espada Ligera, **negra con contorno rojo**. Sale desde el centro del personaje (se hace visible al salir de su cuerpo) y se detiene en lo primero que toque:

- **Enemigo:** se detiene en el **primero**. Hace su daño mágico (lo amortigua el escudo mágico) y, si llega a hacer daño, **anula su escudo mágico 8 s** (ver 6.3).
- **Roca o arbusto:** lo **destruye** y la cuchilla se rompe con él (**solo un objeto** por cuchilla). Las **rocas gigantes** y los **arbustos grandes** (más de 100 de diámetro) solo se destruyen a **nivel 20**; antes, la cuchilla se rompe y el objeto queda intacto. Las **cuevas de oso** no se destruyen nunca (ni con Cortar ni con Estrella Ígnea). Si hay arbustos solapados (matorral), corta el más cercano.
- **Árbol:** lo **destruye al tocar cualquier parte** (incluida la copa), **a cualquier nivel**, y la cuchilla se rompe con él.
- Los objetos destruidos **no reaparecen** (tampoco los frutales) y, si estabas escondido en un arbusto que se destruye, quedas a la vista. **Lanzada desde dentro de un arbusto**, la cuchilla sale de dentro hacia afuera **sin cortarlo** (sí corta el siguiente objeto de su camino).

| Nivel | Daño | Velocidad | Coste En. | Recarga |
|---|---|---|---|---|
| 1 | 2 | 5 | 15 | 2 s |
| 5 | 10 | 9 | 23 | 4 s |
| 10 | 20 | 14 | 33 | 6 s |
| 15 | 30 | 19 | 43 | 8 s |
| 19 | 38 | 23 | 51 | 8 s |
| 20 | 40 | 24 | 53 | 10 s |

Daño **2 por nivel** (2 → 40), velocidad **5 +1 por nivel**, coste **15 +2 por nivel** y recarga **2 s +2 s cada 5 niveles** (sube a propósito). Nivel máximo **20**. Tabla completa en `Tablas_Escalado.md` (2.11).

**Potenciada: Desmantelar (niveles 21 – 30).** Sale en el Gacha mejorado; cada nivel cuesta **2 puntos**. Lanza **1 → 8 cuchillas totalmente rojas** alrededor del personaje (el **norte es hacia donde mira**; orden n, s, e, o, ne, no, so, se) con **600 px** de alcance. Cada una **atraviesa hasta 3 objetos** (rocas, arbustos y árboles, incluidas rocas gigantes y arbustos grandes; las **cuevas de oso** la rompen sin destruirse ni contar) y **se detiene en el primer enemigo** (daño 40 mágico y anula su escudo mágico 8 s). Al pararse deja **combustible**: pegado al enemigo que golpea, o en el suelo donde se rompió o donde terminó su alcance. **Combustible:** esfera negra con contorno rojo que dura lo que marca la tabla (1 → 10 s; tiempos independientes en el suelo y pegado). **En el suelo** se prende con una esfera de Carga de Fuego / Estrella Ígnea que pase por encima, una explosión o un suelo en llamas, y **explota 2 s después** (aunque se le acabe el tiempo); si un enemigo lo pisa sin estar prendido, se le pega con su tiempo desde cero. **Pegado** (máx. **3** por enemigo, se quitan al instante al tocar el agua de un lago y desaparecen si muere) explota **al instante** con cualquier quemadura: con el golpe de una esfera o explosión de Carga de Fuego / Estrella Ígnea suma **+50 % de ese golpe por carga** (×1.5 / ×2 / ×2.5 en total); con un tick de quemadura, un suelo en llamas o otra explosión de combustible hace **20 fijos** (así las cadenas terminan solas). **Explosión de combustible:** 20 de daño mágico en **100 px** (como Estrella Ígnea) y **suelo en llamas 5 s** (1/s, cuenta como quemadura); solo daña a enemigos, nunca al jugador ni al terreno. Lineal entre los niveles 20, 22, 24, 26, 28 y 30; las cuchillas cambian en el nivel indicado.

| Nivel | Velocidad | Coste En. | Recarga | Combustible | Cuchillas |
|---|---|---|---|---|---|
| 20 | 24 | 60 | 10 s | 1 s | 1 (n) |
| 22 | 26 | 70 | 12 s | 2 s | 2 (n, s) |
| 24 | 28 | 80 | 14 s | 4 s | 3 (n, s, e) |
| 26 | 30 | 90 | 16 s | 6 s | 4 (n, s, e, o) |
| 28 | 32 | 100 | 18 s | 8 s | 6 (+ ne, no) |
| 30 | **35** | **120** | **20 s** | **10 s** | **8** (+ so, se) |

El daño se queda en **40** por cuchilla. Ejemplo: Estrella Ígnea nv30 cargada al máximo (127.4) contra un enemigo con 3 cargas pegadas: 127.4 + 191.1 de la explosión = **318.5**.

### 9.15 Onda Sonora

Habilidad de **daño mágico** (categoría Ataque Mágico). Emite **anillos blancos finos** que se expanden en **360°** hasta el radio máximo, donde se desvanecen. Las ondas salen **una cada 0.8 s**, todas desde el **punto donde se lanzó** (no siguen al personaje aunque se mueva):

- **Nivel 1–9:** 1 onda de **10** de daño.
- **Nivel 10–19:** 2 ondas (**10** y **20**).
- **Nivel 20:** 3 ondas (**10**, **20** y **30**).

Atraviesan rocas y arbustos **sin destruir nada** y **solo afectan a enemigos** (no al lanzador ni a sus invocaciones). Cada onda golpea **una sola vez** a cada objetivo; tras golpear sigue visible y las ondas siguientes sí pueden golpearlo. El escudo mágico amortigua su daño.

**Pasiva (ralentización):** según cuántas ondas del mismo lanzamiento golpeen al objetivo: **-5 % / -10 % / -20 %** de velocidad de movimiento durante **3 s** (también a la fauna desde el 26/11/2026: antes solo frenaba al maniquí). No se suma: se queda la más fuerte y cada impacto reinicia los 3 s.

**Medio (agua):** cuenta el punto de lanzamiento (agua o tierra, igual para todas sus ondas) y dónde está el objetivo al recibir cada onda.

| Lanzador → objetivo | Daño | Ralentización |
|---|---|---|
| Tierra → tierra | normal | -5 / -10 / -20 % |
| Agua → agua | **x2** (20 / 40 / 60) | **x2** (-10 / -20 / -40 %) |
| Cambio de medio (tierra ↔ agua) | **x0.5** (5 / 10 / 15) | **x0.5** (-2.5 / -5 / -10 %) |

La onda viaja a **300 px/s** y al **doble (600 px/s)** si se lanza desde el agua; el alcance no cambia.

| Nivel | Ondas | Radio | Coste En. | Recarga |
|---|---|---|---|---|
| 1 | 1 | 200 | 10 | 10 s |
| 5 | 1 | 242 | 15 | 14.2 s |
| 10 | 2 | 295 | 20 | 19.5 s |
| 15 | 2 | 347 | 25 | 24.7 s |
| 20 | 3 | 400 | 30 | 30 s |

Radio **200 → 400** y recarga **10 → 30 s** lineales (la recarga sube a propósito); coste **10 +5 cada 5 niveles** (máx. 30). Nivel máximo **20**. Tabla completa en `Tablas_Escalado.md` (2.12).

**Potenciada: Palabras Malditas (niveles 21 – 30).** Sale en el Gacha mejorado; cada nivel cuesta **2 puntos**. La onda pasa a ser **un solo anillo rojo** de **30** de daño mágico que ralentiza **20 %**, con radio **480** (antes 400), y solo afecta a los **primeros enemigos que alcanza** (los más cercanos): **3 en el nivel 20 → 6 en el 30** (4 desde el 23, 5 desde el 27). La tumba no cuenta.

- **Pulsar la tecla:** el anillo **sin palabra** (30 En., recarga 8 s, sin coste de vida).
- **Mantener la tecla** (0.25 s): se abre la **ruleta** de las 6 palabras alrededor del personaje; al **soltar** se pronuncia la que está bajo el ratón (en el centro o sobre una bloqueada no se lanza nada). El anillo lleva el efecto de la palabra a cada enemigo alcanzado.
- **Coste:** cada palabra cuesta su energía y **vida directa** (sin escudos); pronunciar nunca te deja por debajo de **1** de vida. La recarga es la de la palabra.
- **Eco:** si el anillo no alcanza a nadie, la palabra te cobra la vida **otra vez**.
- **Agua:** el doble o la mitad solo cambia el daño y la ralentización del anillo, no las palabras.
- Los efectos suben **lineales** desde el nivel en que se desbloquea cada palabra hasta el 30. Los enemigos dormidos llevan un anillo azul y los que huyen uno amarillo. El maniquí no se mueve: con Huye, Duerme o No te muevas deja de atacar.

| Palabra | Desde | Efecto | Energía | Vida propia | Recarga |
|---|---|---|---|---|---|
| Huye | 21 | Huye de ti (no ataca) (2 → 5 s de huida) | 20 | 1 | 6 s |
| Sal volado | 21 | Sale despedido (×6 px por punto) (30 → 60 de empuje) | 25 | 2 | 6 s |
| No te muevas | 23 | Paralizado: ni se mueve ni ataca (no acorta una telaraña) (1.5 → 3 s paralizado) | 35 | 4 | 10 s |
| Duerme | 25 | No ve ni detecta nada; **despierta al recibir daño** (4 → 10 s dormido) | 40 | 5 | 12 s |
| Explota | 27 | Explosión instantánea en el objetivo; la **mitad** a todo lo que esté a **60 px**, **tú incluido** (20 → 40 de daño extra) | 50 | 8 | 15 s |
| Muere | 30 | Al **enemigo con más vida** dentro del radio (solo a él): si tiene menos del **30 %** de su vida máxima, **muere**; si no, pierde el **90 % de su vida actual** | 100 | 50 % de tu vida actual (90 % si tienes menos del 30 %) | 60 s |

### 9.16 Sombra Araña

Invocación **mágica** (tercera de las 10 Artes de las Sombras). Invoca **una araña** detrás del personaje: esfera oscura pequeña con 8 patas y ojos rojos, **1 de vida**, sin ataque. Si no recibe orden, te sigue como las demás invocaciones.

- **Orden:** mantén la tecla (los ojos se encienden) y marca un **punto** con el clic derecho. La araña va hasta allí (no persigue enemigos).
- **Telaraña:** al llegar teje una **telaraña en el suelo** (círculo con radios, algo más grande que el personaje: 1.6 veces su radio) y desaparece. Es una **trampa de un solo uso**: el **primer enemigo** que la pisa queda **inmovilizado** (no puede moverse, pero sí atacar) y la telaraña se consume. Los enemigos no la ven ni la evitan. El enemigo inmovilizado muestra un **anillo gris azulado**.
- **Límite:** máximo **3 telarañas** a la vez; tejer una cuarta quita la más vieja.
- **Recarga:** **5 s** fijos, que empiezan al tejer o si la araña muere antes de llegar (en ese caso no hay telaraña).
- **Nivel 20:** la telaraña además hace **1 de daño mágico por segundo** mientras dura la inmovilización: lo amortigua el **escudo mágico** del enemigo (bloqueo 10 %, reparto 90 / 10, ver 6.3) y no lo empuja.

| Nivel | Coste En. | Inmovilización |
|---|---|---|
| 1 | 50 | 5 s |
| 5 | 61 | 8.2 s |
| 10 | 74 | 12.1 s |
| 15 | 87 | 16.1 s |
| 20 | 100 | 20 s (+1 daño mágico/s) |

Coste **50 → 100 En.** e inmovilización **5 → 20 s**, ambos lineales. Nivel máximo **20**. En el panel derecho muestra la inmovilización actual y las telarañas colocadas (x/3). Tabla completa en `Tablas_Escalado.md` (2.13).

### 9.17 Paso 0

Habilidad **mágica** de la categoría **Potenciadores**. Vuelve **invisible** al personaje durante un tiempo (sus **invocaciones no**).

- **Enemigos:** mientras eres invisible **no te detectan**: no te miran ni inician ataques contra ti. Pero **sí puedes recibir daño** de lo que te toque igualmente: un golpe que ya estaba en marcha, el agua profunda, los arbustos venenosos, etc.
- **Duración:** sigues invisible hasta que se acaba el tiempo aunque recibas daño, pero **el primer ataque la cancela**: golpe del arma, flecha disparada o lanzar una habilidad de daño (Disparo Veloz, Disparo Venenoso, Cortar, Onda Sonora, Carga de Fuego al soltarla, Aura Eléctrica, Relámpago). Tus invocaciones atacando no la cancelan. La **recarga** empieza al terminar o al cancelarse.
- **Cómo se ve:** al activarse **te desvaneces en 0.4 s** (y al terminar vuelves a verte con el mismo fundido); es solo visual, para los enemigos la invisibilidad empieza y acaba al instante. Invisible te ves como una **silueta casi transparente** (contorno tenue y ojos) para saber dónde estás. Se ocultan el **nombre**, el **arma** (cualquiera, también el arco o el escudo), las **auras** de habilidades (Destello, Burst, Aura Eléctrica, Reforzamiento, Regeneración) y el **círculo de destino**. Siguen viéndose las **invocaciones**, los **ataques** (Carga de Fuego, Disparo Veloz, Cortar, flechas, Onda Sonora, telarañas) y la **animación del golpe** del arma.
- **Pantalla:** el mapa se **oscurece** igual que dentro de un arbusto; si estás invisible y en un arbusto a la vez **no se oscurece el doble**.
- **Combo:** lanzarla con otra habilidad activa cuesta el **+5 %** de la energía actual (ver 9.10). También puede salir en **Golpe de Suerte** (ver 9.9).

| Nivel | Invisibilidad | Coste En. | Recarga |
|---|---|---|---|
| 1 | 6 s | 20 | 8 s |
| 5 | 10 s | 38 | 11.56 s |
| 10 | 15 s | 60 | 16 s |

Escalado **lineal** (+1 s de invisibilidad por nivel; rebalance del 26/11/2026). Nivel máximo **10**; cada mejora cuesta **2 puntos** (como Regeneración Inversa). Tabla completa en `Tablas_Escalado.md` (2.14).

**Potenciada: Espectro (niveles 11 – 15).** Sale en el Gacha mejorado; se usa con la habilidad en el nivel 10 y cada nivel extra cuesta **3 puntos**. **Atacar ya no cancela** la invisibilidad, que dura **16 → 20 s** (coste **64 → 80 En.**, recarga **16 s** fija). Mientras dura:

- **Emboscada:** el primer golpe del arma o flecha a cada enemigo hace **+50 % → +100 %** de daño (una vez por enemigo y activación). Una chispa violeta lo marca.
- **Cuerpo de niebla:** atraviesas la fauna, el maniquí, las rocas (no las cuevas de oso) y los troncos, y no recibes empuje. Los arbustos en los que no cabes siguen bloqueando y el agua sigue frenando. Al terminar, si quedaste dentro de algo, **sales al hueco libre más cercano**.
- **Ejecución (nivel 15):** rematar a un enemigo con la Emboscada alarga la invisibilidad **2 s** (máximo **+6 s** por activación).

Contorno gris humo y violeta.

### 9.18 Disparo Venenoso

Habilidad de **daño mágico** (categoría Ataque Mágico). Dispara hacia donde mira el personaje una **esfera verde con una pequeña esfera morada** en el centro (velocidad **12**, sin alcance máximo, como Disparo Veloz). Se detiene en el **primer enemigo** y las **rocas la bloquean**.

- **Impacto:** no hace daño ni empuja; **envenena** al enemigo.
- **Veneno:** daño **mágico** repartido en el tiempo, un golpe por segundo (y la fracción que falte al terminar, para que siempre llegue el total). Lo **amortigua el escudo mágico** del enemigo y no empuja. El enemigo envenenado muestra un **anillo verde**.
- **No acumulable:** volver a envenenar al mismo enemigo **reinicia** el veneno con los valores del nuevo disparo. Puede estar activo a la vez que la quemadura, el desangrado o la inmovilización.
- **Golpe de Suerte:** puede salir como resultado **negativo** que envenena al portador (ver 9.9).

| Nivel | Coste En. | Veneno total | Duración | Daño por segundo | Recarga |
|---|---|---|---|---|---|
| 1 | 20 | 20 | 20 s | 1 | 15 s |
| 5 | 25 | 31.9 | 24.2 s | 1.32 | 13.9 s |
| 10 | 32 | 50.4 | 29.5 s | 1.71 | 12.6 s |
| 15 | 38 | 73.2 | 34.7 s | 2.11 | 11.3 s |
| 20 | 45 | 100 | 40 s | 2.5 | 10 s |

Todo **lineal** (rebalance del 26/11/2026, ajustado tras simular con bots): coste **20 → 45 En.**, daño **1 → 2.5 por segundo** durante **20 → 40 s** (total **20 → 100**) y recarga **15 → 10 s** (a 1 decimal). Es un veneno largo: la recarga siempre es menor que la duración, así que puedes mantener **varios enemigos envenenados a la vez**. Antes: 20 → 40 de daño en 20 → 10 s y recarga 30 → 15 s. Nivel máximo **20**. Tabla completa en `Tablas_Escalado.md` (2.15).

**Potenciada: Corrosión (niveles 21 – 30).** Sale en el Gacha mejorado; se usa con la habilidad en el nivel 20 y cada nivel extra cuesta **2 puntos**. El veneno pasa a **2.5 → 3.0 por segundo durante 60 s** (150 → 180), coste **45 → 60 En.** y recarga **10 s**. Además:

- **Corrosión:** el enemigo alcanzado queda corroído mientras dure el veneno (60 s). Cada segundo la corrosión sube **1 %** hasta el **tope** del nivel (**10 % → 30 %**). Volver a dispararle reinicia el veneno pero **conserva la corrosión acumulada**.
- **Daño:** el corroído hace un **−X %** de daño (X = corrosión acumulada) en sus golpes: mordidas, embestidas y zarpazos de la fauna y la espada del maniquí. Las ondas del lobo solitario y del oso no se reducen.
- **Velocidad:** se mueve un **−X %** (se recorta su desplazamiento). No se suma con la ralentización de Onda Sonora: se queda la más fuerte.
- **Escudos físico y mágico:** cada subida de la corrosión les quita **1 % de su máximo** (hasta el tope) y **no se regeneran** mientras dure.
- **Energía** (si la tiene): no se regenera y pierde **1 % de su máximo por segundo**, sin tope. Hoy ningún enemigo usa energía.
- **Arma** (si la lleva): **1 de durabilidad al impactar** el disparo y **1 cada 5 s** mientras dure (hoy solo el maniquí lleva arma).
- **Humo (aura pasiva de 60 px):** mientras Corrosión esté equipada, el portador suelta humo café, verde y morado que corroe a los enemigos dentro (mismo tope) **sin el daño del veneno**. Al salir del humo la corrosión les dura **3 s**. No afecta a tus invocaciones ni a ti; con Paso 0 el humo no se ve pero sigue actuando.
- **Aspecto:** disparo café, verde y morado; los enemigos corroídos llevan un anillo café y morado; contorno de la tarjeta café y morado.

| Nivel | Coste En. | Veneno total | Daño por segundo | Recarga | Tope corrosión |
|---|---|---|---|---|---|
| 20 | 45 | 150 | 2.5 | 10 s | 10 % |
| 21 | 47 | 153 | 2.55 | 10 s | 12 % |
| 25 | 53 | 165 | 2.75 | 10 s | 20 % |
| 30 | 60 | 180 | 3 | 10 s | 30 % |

### 9.19 Cacería del Zorro (02/12/2026)

Habilidad **potenciadora** (categoría Potenciadores). Al activarla sale una **onda sonora naranja** de **500 px** de radio que **sigue al personaje**. **No hace daño** (no cancela Paso 0) y puede tocar a **varios enemigos**. La onda sale una sola vez: a cada enemigo que toca lo **debilita** hasta que termina la habilidad, aunque luego se aleje. Al llegar al borde, la onda **vuelve al personaje**, como si absorbiera la energía de alrededor, y aparecen unos **"+"** a su alrededor.

- **Debilitado:** **−X %** de velocidad y **−X %** del daño que hace (golpes de arma, mordidas y embestidas de la fauna y su daño mágico). No se suma con la ralentización de Onda Sonora ni con la corrosión: se queda la más fuerte.
- **El lanzador:** gana **+X %** de velocidad y **+X %** de daño (arma y mágico) mientras dura y, una vez, **+20 → +40 de energía**.
- **Si no toca a nadie:** solo **+10 %** de velocidad y de daño, sin energía.
- Por ahora solo la usa el jugador: ningún NPC sale con ella.

| Nivel | X | Energía ganada | Coste En. | Recarga | Duración |
|---|---|---|---|---|---|
| 1 | 10 % | 20 | 10 | 60 s | 6 s |
| 10 | 24.21 % | 29.47 | 29 | 45.79 s | 12.63 s |
| 20 | 40 % | 40 | 50 | 30 s | 20 s |

Todo lineal del nivel 1 al 20.

**Potenciada: Festín del Cazador (niveles 20 – 30).** Sale en el Gacha mejorado; se usa con la habilidad en el nivel 20 y cada nivel extra cuesta **2 puntos**. La onda es **roja** y X pasa a **40 % → 70 %**, el coste a **50 → 80 En.**, la recarga a **30 → 10 s** y la duración a **20 → 40 s** (todo lineal). Si toca a alguien gana **40 de energía** y, mientras dura, **+1 de vida y +1 de energía por segundo**. Si no toca a nadie: solo **+15 %** y no se cura. El marco de la tarjeta es eléctrico rojo y naranja, como las demás potenciadas.

## 10. Puntos de empuje (retroceso)

Cada punto de **daño** aplica **1 punto de empuje** (retroceso) a quien lo recibe, alejándolo del atacante. Además, **quien genera el daño también retrocede** un poco al golpear: así un grupo de invocaciones no inflige todo su daño a la vez (daño explosivo en conjunto), sino **por intervalos**, al tener que reacercarse tras cada golpe (junto con su recarga de ataque de 1 s). El **Escudo** aplica 2 puntos de empuje a su propio portador al bloquear. Los **golpes con arma** no usan esta regla: empujan con los puntos fijos de cada arma (ver 8.5), y en el **choque de armas** ambos retroceden con la misma fuerza.

### 10.0 Casa del spawn

En el centro del mapa hay una **casa cuadrada de 300 × 300 px** (paredes de 16 px) con una **puerta de 60 px** en la pared sur y un **jardín circular de 350 px** de radio (césped, camino de piedras y una valla baja decorativa que no bloquea). El personaje **empieza y reaparece** en el centro del salón.

- **Paredes:** sólidas como las rocas (bloquean al jugador y los proyectiles) e **indestructibles**: ni Cortar, ni Desmantelar, ni Estrella Ígnea; el Cuerpo de niebla de Espectro tampoco las atraviesa (son como las rocas de las cuevas de oso).
- **Techo:** se ve desde fuera y se vuelve casi transparente cuando estás dentro.
- **Jardín = zona segura:** ningún animal entra; si llega al borde, se queda fuera. Sin rocas, lagos ni plantas alrededor (`ZONA_SEGURA_SPAWN` = 400).
- El **maniquí** de pruebas está en el jardín, 120 px al sur de la puerta.

### 10.0b Vendedores ambulantes de anillos

Hay **3 vendedores** por el mapa a la vez: bolita como el personaje (cuerpo café claro) con **gorrito rojo** y **mochila verde**, con su nombre encima. Pasean despacio (45 px/s) por puntos al azar, lejos del spawn (más de 1500 px) y fuera del agua. La **brújula [C]** los señala (V, dorado).

- **Tienda:** a **80 px**, **[E]** abre su ventana (no pausa el juego; [E] o la X la cierran). Lleva **5 anillos distintos** (dos vendedores sí pueden repetir): primero se sortea la rareza (**común 50 %, especial 30 %, épico 15 %, legendario 5 %**, entre las que aún tienen anillos que puedas subir) y luego un anillo de esa rareza. Precios: **común 100, especial 200, épico 400, legendario 1000 monedas**. Comprar funciona como el Gacha: anillo nuevo o **+1 nivel**; los que ya tienes al máximo salen en gris.
- **Sin nada que venderte** camina hasta la casa del spawn y **entra por la puerta**; **5 min** después sale otro en un punto al azar con anillos nuevos. Con **todos tus anillos al máximo** ya no abre tienda ni vuelve a casa: solo deambula.
- **Combate:** **20 de vida**, sin escudos. Le hacen daño tus ataques (también los de área) y la fauna hostil (lobos, lobo solitario, osos y cocodrilos lo cazan). Al recibir daño activa **Paso 0 durante 10 s** (invisible del todo, nadie puede golpearlo) y **huye** del golpe a 140 px/s; al terminar se cura entero. Si muere, otro aparece a los **5 min**. **Si lo matas tú** da **20 XP y 20 monedas**; si lo mata la fauna, nada.

### 10.1 Maniquí de pruebas (beta de enemigos)

En el jardín de la casa del spawn hay un **maniquí**: **100 de vida** y **escudos físico y mágico de 50** (mismas reglas que los del personaje: reparto, regeneración y anulación por Cortar).

- **Ataque:** lleva una **Espada Larga** (nivel 1, Fuerza 2). Con una IA simple **gira hacia el personaje** y, si está a menos de 150 de distancia, lanza un golpe cada **2 s**. **No detecta** al personaje **oculto en un arbusto** ni **invisible** (Paso 0): deja de girarse hacia él y no inicia golpes, aunque un golpe que ya estaba en marcha termina y puede dañarlo. Su filo hace **daño físico** y empuja tanto al personaje como a sus **invocaciones**. Si el personaje lleva el **Escudo** desenfundado y el golpe le llega por el frente, lo **bloquea** (ver 8.2). Su espada también se desgasta y puede chocar con la del personaje (ver 8.5).
- **Daño recibido:** le afectan el arma del personaje y **todas las habilidades con daño**: Disparo Veloz, Carga de Fuego (con quemadura), Disparo Venenoso (veneno, anillo verde), Cortar, Onda Sonora, Aura Eléctrica, las invocaciones (con el desangrado de los lobos) y la telaraña de la Sombra Araña (inmovilización). Muestra una **barra de vida** (roja mientras sangra) y encima sus dos escudos (verde físico, azul mágico; recuadro rojo si el mágico está anulado). Como no se mueve, muestra la ralentización recibida como texto (**"Vel -X%"**) junto a sus barras. Al recibir un golpe retrocede y luego **vuelve a su posición** (sigue siendo un blanco centrado); mientras está **inmovilizado** no retrocede ni vuelve. Si lo destruyen, **reaparece a los 5 s** con la vida y los escudos llenos y una espada nueva.

### 10.2 Fauna

El mundo tiene animales en cuatro grupos (detalle y valores en `Fauna.md`). Solo se actualizan y dibujan **cerca de la cámara**, por rendimiento.

- **Ambiental (sin colisión):** mariposas y luciérnagas sobre las praderas, pájaros posados en las copas que alzan el vuelo si te acercas, peces (sombras bajo el agua) y ranas en orillas y nenúfares que saltan al agua.
- **Pasiva (huye):** **conejos salvajes** (15 madrigueras en el pasto alto, se esconden 60 s y se reproducen; una madriguera vacía se muda a otro pastizal) y **venados** (70 en el mundo, se regeneran y se reproducen). Huyen del jugador, de sus sombras y de los zorros hambrientos.
- **Neutral (reacciona si la provocas):** **jabalí** (rabia de 6 s al recibir un golpe: embiste con 10 – 18 de daño y 40 de empuje) y **zorro** (muerde si lo acorralas o golpeas, roba un 30 % de velocidad a su objetivo, caza conejos cuando tiene hambre y tiene su propio **Paso 0**, con el mismo fundido de 0.4 s).
- **Hostil (te caza):** **lobos en manada** (8 manadas de 4 con un alfa; desangran, se retiran si queda uno y cazan presas con hambre compartida), **osos** (150 de vida, viven en una roca gigante que hace de cueva; zarpazo de 15 – 25 que resta un 30 % extra al escudo y rugido que ralentiza y hace 10 de daño mágico; al morir se puede entrar a la cueva, que oscurece el mapa, y recoger un orbe que cura +20 y da +2 XP, un orbe de +5 XP y, con un 50 %, un orbe Gacha que gira una ruleta gratis de anillos) **cocodrilos** (2 en la zona profunda de cada lago grande, 3 en los muy grandes; intocables sumergidos, con escudo físico de 30) y **lobos solitarios** (6 en el mapa, vida 40, mordida 15 con 20 % de desangrado y una onda que hace 5 de daño mágico; 10 XP y 10 monedas).
- **Monstruos (03/12/2026):** slimes que se dividen al morir, ranas venenosas en los lagos, armadillos mágicos en la montaña, goblins en 5 cabañas de los bosques y un oso blanco. Valores en `Fauna.md`.
- **Fauna media y alta (04/12/2026):** ogros con lobos, tigres blancos, minotauros, espíritus elementales, demonios, dragones y golems. Valores en `Fauna.md`.
- **Aparición por nivel:** cada especie llega cuando **alcanzas** su nivel, fuera de tu vista. Desde el 1: conejo, venado, zorro, jabalí, oso y slime pequeño. Desde el **5**: lobos, cocodrilos, slimes, ranas venenosas, armadillos y goblins. Desde el **7**: lobo solitario y goblin mágico. Desde el **10**: goblin General y oso blanco. Las del nivel 12 al 35, en `Fauna.md`. Al morir el mundo **no retrocede**.
- **Cofres:** 20 – 40 por mundo escondidos junto a árboles y arbustos; dan 5 monedas y 2 XP una vez y no reaparecen.

Reglas comunes:

- Los animales con vida **reciben daño de todo** (armas, proyectiles, habilidades, efectos e invocaciones), los inmoviliza la telaraña y los empuja el arma. Cuentan como **enemigos** para el modo combate de las sombras y para el **Autoapuntado** (ver 6.4).
- **Sigilo:** oculto en un arbusto o invisible (Paso 0), **ningún animal** te detecta.
- **Escudo:** sus golpes y mordidas consultan al Escudo igual que la espada del maniquí: de frente con el Escudo desenfundado se bloquean enteros y el animal sale repelido con 40 de empuje (ver 8.2).
- **Experiencia y monedas:** al morir a tus manos dan XP y pueden soltar monedas (ver 7).
- **Reaparición:** sin pasar el máximo de cada especie, los **zorros** vuelven (uno nuevo cada 3 min y +1 cada 2 min si quedan 2), las **manadas** crecen +1 lobo por minuto hasta 4 (al llegar a 4 sin alfa, uno evoluciona) y una manada exterminada se **reinicia con 2 lobos en otro bosque**, y cada **oso** muerto es sustituido por otro en su cueva a los **3 min**. Conejos, venados y jabalíes se reproducen; el cocodrilo no vuelve. Detalle en `sistema_xp.md`.

### 10.3 Ciclo de día y noche (01/12/2026)

- El **día** y la **noche** duran **10 min** cada uno; la partida empieza de día y el reloj se ve arriba, en el centro ("Día · 9:41"). Se para con la pantalla de muerte.
- **De noche** el mapa se oscurece según la hora (07/12/2026), con fundidos de 10 s entre tramos:

  | Minuto de la noche | 1 – 2 | 3 – 4 | 5 – 8 | 9 | 10 |
  |---|---|---|---|---|---|
  | Oscuridad | 10 → 20 % | 20 → 60 % | **90 %** | 40 % | 20 % (y amanece) |

  Es solo visual: la fauna y los NPC ven igual. En un arbusto, invisible o en una cueva de noche **no se suma**: manda la mayor de las dos oscuridades. El **anillo caballero de la noche** quita del 50 % (nv1) al 100 % (nv10) de la oscuridad de la noche.
- **Luces:** aclaran la oscuridad (más en el centro, menos hacia el borde): el **Anillo luminoso** (300 → 900 px), la **hoguera** del campamento, el **fuego** (Carga de Fuego, Estrella Ígnea, suelo en llamas y explosiones del combustible) y, muy poco, las habilidades **eléctricas** (Aura Eléctrica, Vestigios Míticos, Relámpago). Detalle en `iluminacion.py`.
- **Fauna de noche:** no hay mariposas, solo **luciérnagas** (de día, al revés). Los **conejos** vuelven a su madriguera y no salen hasta el amanecer. Los **venados** se tumban a descansar y su distancia de alerta baja al 70 %, pero si los asustas huyen igual. Los **lobos** (manada y solitarios) van un **10 % más rápido**.
- **Dormir:** con un **Campamento rápido** (ver Gacha_Talismanes.md), [G] de noche a su lado salta al amanecer con todo lleno.
- **Monstruos de noche (07/12/2026):** de día hay un 75 % de cada especie de monstruo y de noche un 150 % (los únicos de su especie no cambian). Al anochecer salen 40 **slimes umbríos** (su muerte te deja *Penumbra*: noche al doble y anillo luminoso a la mitad 10 s) y 40 **espíritus malignos** (solo atacan a los humanos; invisibles tras 3 golpes, *Terror* que te hace huir 2 s y reaparecen lejos con toda la vida bajo el 10 %). Al amanecer desaparecen. Detalle en Fauna.md.
- **Pluma de cuervo (07/12/2026):** se compra al vendedor (máximo 2, no se pierde al morir). [X] con la energía llena la gasta: un cuervo trae tu tumba hasta ti. Detalle en Gacha_Talismanes.md.

---

## 11. Interfaz

- **Pantalla de creación (a pantalla completa y adaptable):** se escala al tamaño de la pantalla (diseño base 1600x900, factor 0.6–1.6) y se reorganiza al ancho disponible: en pantallas anchas va en **dos columnas** (personaje, herramienta y estadísticas a la izquierda; habilidades a la derecha) y en estrechas en **una**. Las tarjetas se reparten en filas según quepan, los nombres largos reducen su fuente para no cortarse y, si el contenido no cabe en alto, aparece una **barra de desplazamiento** (rueda del ratón). El botón **Comenzar mundo** queda **fijo abajo**, siempre visible. [ESC] sale de pantalla completa y la interfaz se reacomoda sola. Contiene nombre, color con vista previa, y **tarjetas de selección** para la herramienta (una) y las habilidades (hasta 3). Las habilidades se agrupan **por categorías en columnas** (Artes de las Sombras, Potenciadores, Ataque Mágico, Defensa y Soporte, Especiales), pensado para escalar al añadir más. Cada tarjeta tiene un botón **[?]** que muestra su descripción en un recuadro; el texto de cada habilidad vive **solo** en ese **[?]**.
- **Panel izquierdo (en juego):** nivel y puntos, **barra de experiencia** (XP actual / necesaria, o MÁX en el nivel 20) con las **monedas** a la derecha, tarjeta del arma (nombre, nivel, daño y cadencia real "Daño X · Cad Y/s", debuff/buff y barra de durabilidad; con el **Arco**: flechas en el carcaj, carga actual con su barra y botón de compra de flechas) y la lista de estadísticas con su botón **[+]**: Vida, **Daño**, **Velocidad** (ya muestran el valor efectivo, sin filas separadas de base/actual), **Cadencia** (la real con el arma desenfundada; si no, el bonus del personaje), Energía, **Escudo** y **Escudo M.** (actual / máximo). Abajo, el botón **Volver a selección [M]**.
- **Panel derecho (en juego):** más ancho y con letra más grande y de alto contraste. Una tarjeta por habilidad con tecla, nivel, coste, estado, recarga, resumen del efecto según el nivel y botón **[+]**.
- **Volver a selección:** el botón del panel izquierdo o **[M]** cierran el mundo y reabren la pantalla de creación para probar otro personaje sin salir del juego.
- **Iconos de ayuda [?]:** en ambos paneles abren un tooltip con las explicaciones, manteniendo la interfaz despejada.
- **Indicadores de terreno:** avisan cuando estás en agua, en un lago profundo, oculto en un arbusto, **invisible** (Paso 0) o en **autoapuntado**. Dentro de la cueva de un oso muerto el mapa se oscurece como en un arbusto.
- **Textos flotantes:** **"+X XP"** y **"+X monedas"** sobre el personaje al cazar y **"NIVEL N"** al subir.
- **Pantalla de muerte:** velo oscuro sobre el mundo con **Reaparecer [R]** y **Volver al menú principal [M]** (ver 7.1). Si tienes un **Tótem de vida** equipado no sale: vuelves al centro sin perder nada y aparece "El Tótem de vida te salvó (quedan N)".
- **Inventario [I]:** ventana sobre el mundo con el **nivel y la XP** (cuánto falta para el siguiente), las **monedas**, los **puntos de mejora**, las **estadísticas** (con barras de vida, energía y escudos), la **herramienta** elegida (nivel, daño, cadencia, velocidad, estado y durabilidad) y **solo las 3 habilidades equipadas** (tecla, nivel, coste, estado o recarga y resumen). Tiene cuatro pestañas: **Personaje** (lo anterior), **Equipo** (las 6 herramientas y las 15 habilidades: equipar la herramienta y elegir qué habilidad va en [2] [3] [4]; las que faltan salen bloqueadas) **Gacha** (tirada de 15 monedas; 20 el Gacha mejorado desde el nivel 20 con ruleta, probabilidades e historial; ver `Gacha_Talismanes.md`) y **Talismanes** (los huecos equipados (3; 4 desde el nivel 10 y 5 desde el 20; los que faltan salen bloqueados con su nivel) y la colección de anillos y tótems, con botones Equipar y Quitar; ver `Gacha_Talismanes.md`). Es **interactivo**: las tarjetas se iluminan al pasar el ratón y abajo se muestra su descripción, y sus botones **[+]** gastan puntos igual que los paneles. **No pausa el juego**: el mundo sigue detrás (se puede morir con él abierto; con poca vida el borde parpadea en rojo). Se cierra con **[I]** o con la **X**; al morir se cierra solo. Un clic dentro no mueve al personaje.
- **Brújula [C]:** flechas alrededor del personaje hacia el **conejo (C)**, **lobo (L)** y **oso (O)** más cercanos y hacia el **maniquí (M)**, con la distancia a cada uno y una leyenda arriba a la izquierda.

---

## 12. Controles

| Entrada | Acción |
|---|---|
| Clic izquierdo | Mover el personaje (o pulsar botones [+] y [?] de la interfaz) |
| [1] | Sacar / guardar la herramienta |
| [Espacio] | Golpear con el arma (mantener = golpes seguidos según la cadencia). Con el **Arco**: mantener = cargar, soltar = disparar |
| [R] | Arco: comprar un lote de 10 flechas con energía (también con el botón del panel izquierdo) |
| [Q] | Darkness: cambiar de **modo** (también con el botón del panel izquierdo) |
| [2] [3] [4] | Usar las habilidades equipadas (mantener pulsado para cargar la Carga de Fuego) |
| Mantener [2] [3] [4] | Poner esa invocación sombría en **modo combate** (ojos encendidos) |
| Clic derecho (en modo combate) | Enviar a las sombras a un punto o a perseguir y atacar al enemigo bajo el clic (la orden persiste al soltar la tecla) |
| Mantener y soltar [2] [3] [4] con una orden en curso | Devolver esa invocación al estado pasivo (te siguen) |
| Clic derecho junto a ti | Llamar de vuelta a las sombras (vuelven a seguirte) |
| Clic derecho sobre un enemigo (sin modo combate) | **Autoapuntado**: el personaje mira siempre a ese enemigo (−40 % Vel, rango 500). En terreno libre o sobre el mismo objetivo lo quita (ver 6.4) |
| [H] | (Prueba) Mostrar / ocultar las hitboxes |
| [P] | (Prueba) Mostrar / ocultar el tiempo de cada fotograma en ms y los fps (verde por debajo de 16,7 ms = 60 fps) |
| [C] | Mostrar / ocultar la **brújula** a los animales más cercanos (conejo, lobo, oso), al maniquí y a los vendedores |
| [I] | Abrir / cerrar el **inventario** (no pausa el juego; también se cierra con la X) |
| [E] | Junto a un **vendedor ambulante**: abrir / cerrar su tienda de anillos |
| [T] | (Prueba) Conseguir un talismán al azar (anillo o Tótem de vida; si ya está al máximo, un anillo roto) |
| [G] | **Campamento rápido**: montar uno donde estás o, de noche y a su lado, dormir hasta el amanecer |
| [X] | **Pluma de cuervo** (con la energía llena): un cuervo trae tu tumba hasta donde estás |
| [N] | (Prueba) Pasar al principio de la noche o del día |
| [Y] | (Prueba) Conseguir una herramienta o habilidad que no tengas, a nivel 1 |
| [K] | (Prueba) +100 monedas para probar el Gacha |
| [L] | (Prueba) Subir de nivel al personaje (+5 puntos, hasta el 50) |
| [R] / [M] (al morir) | Reaparecer desde el nivel 1 / volver al menú principal |
| [J] | (Prueba) Simular un golpe del arma (desgasta durabilidad) |
| [U] | (Prueba) +25 de corrupción a Darkness |
| [0] / [F] | (Prueba) Quitar las recargas / rellenar vida, energía y escudos |
| [M] | Volver a la pantalla de selección (también con el botón del panel izquierdo) |
| [ESC] | Salir del juego |

Las teclas marcadas **(Prueba)** solo funcionan con el personaje **Shadow498** (03/12/2026); con cualquier otro no hacen nada y no se anuncian en pantalla.

---

## 13. Pendiente (a futuro)

- **Enemigos reales:** la fauna hostil (lobos, osos, cocodrilos) ya da enemigos con IA propia y experiencia; faltan más recompensas en las cuevas de los osos y **medir en partida** que el nivel 20 se alcance en unas 2 horas.
- Mecánica adicional prevista a partir del **nivel 20** del personaje.
