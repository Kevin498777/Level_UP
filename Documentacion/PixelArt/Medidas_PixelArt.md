# LEVEL_UP — Medidas para pixel art

> Medidas y colores sacados del código el 04/12/2026, con el personaje de tamaño 1 (40 × 40 px). Incluye todo el juego menos los anillos.
> Actualizada el 09/12/2026: monstruos de noche, planta carnívora, esqueleto, hongos, cuervo de la tumba y todo el Mapa Élfico (árboles gigantes, nieve y hielo, construcciones élficas, animales blancos y elfos del frío y oscuros). Lo nuevo va marcado con **(nuevo)**. El `.docx` todavía no tiene estas filas ni sus miniaturas.
> La misma guía, con miniaturas de cómo se ve hoy cada objeto: `Medidas_PixelArt.docx`.

## Reglas para todos los dibujos

- Escala 1 a 1: cada píxel que dibujas es un píxel en pantalla. No uses tamaños distintos a los del lienzo.
- PNG con fondo transparente (los suelos no), sin bordes difuminados.
- El centro del lienzo es el centro del objeto, salvo en los árboles (base del tronco abajo y en el centro).
- Si hay varias casillas, van en un solo PNG, pegadas, del mismo tamaño y sin líneas de separación.
- El campo es verde claro (#8FDE5D): usa un contorno oscuro en todo lo que sea verde.
- Cuando termines un dibujo, guárdalo en Documentacion/PixelArt/Sprits_PixelArt. El juego no lee esa carpeta: hay que conectarlo después.

## Resumen

| Fase | Contenido | PNG |
|---|---|---|
| — | Terminado | 12 |
| 1 | Flora | 17 |
| 2 | Suelos, lagos, rocas y construcciones | 43 |
| 3 | Personaje y razas | 13 |
| 4 | Animales | 22 |
| 5 | Enemigos | 31 |
| 6 | Herramientas (armas) | 20 |
| 7 | Habilidades | 54 |
| 8 | Gacha y objetos | 12 |
| 9 | Paneles e interfaz | 15 |
| | **Total pendiente** | **227** (192 + 35 nuevos) |

## Terminado (ya está en el juego)

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Campo: pasto | 64 × 64 | 1 PNG | `#8FDE5D` `#74C04E` `#3CA370` `#3D6E70` `#F5FF3B` | 92.5 % de las casillas |
| Campo: tierra pequeña | 64 × 64 | 1 PNG | `#B58A55` `#8A6240` `#D0A870` | 4 % de las casillas |
| Campo: tierra grande | 64 × 64 | 1 PNG | `#B58A55` `#8A6240` `#D0A870` | 2.5 % de las casillas |
| Campo: tierra en X | 64 × 64 | 1 PNG | `#B58A55` `#8A6240` `#D0A870` | 1 % de las casillas |
| Personaje: 8 direcciones | 40 × 40 | 1 PNG de 120 × 120 | `#272736` `#43434F` `#26262A` `#FFFFEB` `#4DA6FF` | Orden: S, SE, E, NE, N, NO, O, SO |
| Personaje: caminar al sur | 40 × 40 | 1 PNG de 160 × 120 (12 casillas) | `#272736` `#43434F` `#26262A` `#FFFFEB` `#4DA6FF` | 0.06 s por fotograma. Parpadea cada 6 s |
| Personaje: caminar al norte | 40 × 40 | 1 PNG de 160 × 160 (16 casillas) | `#272736` `#43434F` `#26262A` | 0.06 s por fotograma |
| Personaje: caminar al noreste | 40 × 40 | 1 PNG de 160 × 160 (16 casillas) | `#272736` `#43434F` `#26262A` `#FFFFEB` `#4DA6FF` | 0.06 s por fotograma. El noroeste sale en espejo |
| Personaje: caminar al este | 40 × 40 | 1 PNG de 200 × 160 (17 casillas; las vacías se ignoran) | `#272736` `#43434F` `#26262A` `#FFFFEB` `#4DA6FF` `#FFFFFF` `#B0305C` | 0.06 s por fotograma. El oeste sale en espejo |
| Árbol frondoso pequeño | 80 × 112 | 1 PNG de 160 × 112: [árbol completo \| tronco solo] | `#5DBB63` `#146E41` `#13422B` `#000000` `#8A6240` `#5C4030` `#41332B` | La copa sale restando el tronco. Se usa hasta escala 1.45; el centro del tronco (lo que choca) va en el píxel (40, 100) |
| Árbol frondoso grande | 112 × 144 | 1 PNG de 224 × 144: [árbol completo \| tronco solo] | `#5DBB63` `#6FD675` `#146E41` `#13422B` `#000000` `#8A6240` `#5C4030` `#41332B` | Escala 1.45 a 1.9; el centro del tronco va en el píxel (56, 129). El original (`Arbol_Grande.png`, 224 × 288 con tronco, copa y completo) se reacomodó al formato del juego |
| Pino pequeño | 80 × 112 | 1 PNG de 160 × 112: [pino completo \| tronco solo], como el frondoso | `#13422B` `#0F1814` `#11241B` `#146E41` `#000000` `#41332B` `#231D1A` `#2E2520` `#4B392E` | 735 pinos. Hasta escala 1.45; centro del tronco en el píxel (40, 100), como el frondoso. El original (`Pino_Pequeño.png`, 160 × 224) se reacomodó al formato del juego. |

## Fase 1. Flora

Lo que más se repite en el mapa. Empieza por el árbol frondoso: hay 1161 y cambia el aspecto de todo el juego.

### 1.1 Árboles

Vista frontal, con la base del tronco abajo y en el centro. El tronco y la copa van en dos PNG del mismo lienzo: la copa se vuelve transparente cuando pasas por debajo. El tronco mide 16 px de ancho en el pequeño y 24 px en el grande (es la parte que choca).

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Pino grande | 112 × 144 | 1 PNG de 224 × 144: [pino completo \| tronco solo], como el frondoso grande | Los del pino pequeño | Escala 1.45 a 1.9; centro del tronco en el píxel (56, 129). Hecho (08/12/2026): el original (`Pino_Grande.png`, 224 × 144, venía como [tronco \| pino sin tronco]) se reacomodó a [completo \| tronco] |
| Árbol seco pequeño | 80 × 112 | 1 PNG | `#B58A55` `#8A6240` `#5C4030` | Sin copa, una sola capa. 216 secos |
| Árbol seco grande | 112 × 144 | 1 PNG | `#B58A55` `#8A6240` `#5C4030` | Sin copa, una sola capa |
| **(nuevo)** Árbol gigante | 336 × 432 | 1 PNG de 672 × 432: [árbol completo \| tronco solo] | `#347038` `#18381E` `#4E8C46` `#4E3624` | Mapa Élfico: 40 en el centro y 15 en el Bosque Oscuro. Escala 5.7 (3 veces el frondoso grande). Tronco de 72 px; centro del tronco en el píxel (168, 387). Indestructible: que se note más viejo y robusto que los demás |
| **(nuevo)** Pino nevado pequeño | 80 × 112 | 1 PNG de 160 × 112: [pino completo \| tronco solo] | `#E2EAF2` `#284E3E` `#B0C0D2` + los del pino | Bosque nevado del este (700). Como el pino pequeño, con las ramas cubiertas de nieve. Contorno verde oscuro: el suelo también es blanco |
| **(nuevo)** Pino nevado grande | 112 × 144 | 1 PNG de 224 × 144: [pino completo \| tronco solo] | Los del pino nevado pequeño | Como el pino grande, nevado |

### 1.2 Arbustos y frutas

Los 3 tipos (escondite, venenoso y frutal) se ven iguales a propósito: no los diferencies.

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Arbusto pequeño | 64 × 64 | 1 PNG | `#70AA4A` `#488E3A` `#2C6832` `#183A1E` | Forma de nube. Borde oscuro para que resalte sobre el campo |
| Arbusto mediano | 96 × 96 | 1 PNG | `#70AA4A` `#488E3A` `#2C6832` `#183A1E` | Igual, más grande |
| Arbusto grande | 144 × 144 | 1 PNG | `#70AA4A` `#488E3A` `#2C6832` `#183A1E` | Igual, más grande |
| Brote de frutal | 24 × 24 | 1 PNG | `#70AA4A` `#488E3A` `#2C6832` `#183A1E` | Frutal que vuelve a crecer |
| Fruta (orbe) | 8 × 8 | 1 PNG | `#DC2430` `#FF9696` | De 1 a 5 por arbusto frutal |

### 1.3 Hierba y flores

Van debajo del personaje y no chocan.

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Hierba normal | 24 × 24 | 1 PNG de 72 × 24 (3 casillas en fila) | `#8FDE5D` `#569C4A` `#3A7838` | 3 variantes |
| Hierba alta (pastizal) | 32 × 48 | 1 PNG de 96 × 48 (3 casillas en fila) | `#E0D070` `#C9B458` `#9A8438` | 3 variantes, dorada y seca |
| Flor | 12 × 16 | 1 PNG de 60 × 16 (5 casillas en fila) | `#EB5C68` `#F0C448` `#9678E6` `#F0F0F5` `#F08CBE` `#468242` `#FADC78` | 5 colores de pétalo; tallo y centro iguales |

## Fase 2. Suelos, lagos, rocas y construcciones

Los suelos son texturas repetibles: el borde derecho debe continuar en el izquierdo y el de abajo en el de arriba. Sin transparencia. Las uniones entre suelos las hace el código.

### 2.1 Suelos

Ninguno más oscuro que el del bosque: el personaje es casi negro y se perdería.

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Pradera | 64 × 64 | 1 PNG | `#CFFF70` `#8FDE5D` `#3CA370` | 13 % del mapa. Más clara que el campo |
| Bosque | 64 × 64 | 1 PNG | `#5F7F4A` `#4B6A3C` `#7A9A58` `#8A6240` | 18 % del mapa. Hojas caídas y raíces |
| Pastizal | 64 × 64 | 1 PNG | `#C9B458` `#A8923F` `#E0D070` | 2 % del mapa. Hierba seca |
| Montaña | 64 × 64 | 1 PNG | `#9A9488` `#7C766C` `#B8B2A6` | Gran Montaña Antigua. Tierra gris y piedrecitas |
| Camino | 64 × 64 | 1 PNG | `#B79B6C` `#967C52` `#D0B88A` | Jardín de la casa. Tierra pisada |
| Piso de la casa | 64 × 64 | 1 PNG | `#A87B50` `#8A6240` `#C29A6C` | Tablas de madera |
| **(nuevo)** Bosque élfico (centro) | 64 × 64 | 1 PNG | `#64B240` `#3C6E2C` `#8FDE5D` | Mapa Élfico, zona central: el campo un poco más oscuro (hoy es el pasto × `#B2CCB0`) |
| **(nuevo)** Bosque Oscuro (oeste) | 64 × 64 | 1 PNG | `#284D1B` `#18301A` `#3C5A30` | Mapa Élfico, oeste. Casi negro: es la única excepción a la regla de arriba, porque allí siempre hay al menos 60 % de oscuridad y el personaje se ve por su contorno |
| **(nuevo)** Nieve | 64 × 64 | 1 PNG | `#E2E9F2` `#CED8E6` | Mapa Élfico, este. Blanco azulado con motas |
| **(nuevo)** Zona de cuevas del este | 64 × 64 | 1 PNG | `#9698A0` `#7E8088` `#B0B2BA` | Óvalo gris de 2600 × 1800 px alrededor de las cuevas de los osos blancos; el contorno lo hace el código |
| **(nuevo)** Campamento goblin | 64 × 64 | 1 PNG | `#705C40` `#5A4A34` `#8A7456` | Tierra pisada, círculo de 430 px de radio (3 en el Bosque Oscuro) |
| **(nuevo)** Círculo élfico | 64 × 64 | 1 PNG | `#96AA78` `#7C9060` `#B4C496` | Claro de 300 px de radio en el centro del mapa, rodeado de 10 piedras |

### 2.2 Lagos

La forma la recorta el código: solo dibujas las texturas. Hay 27 lagos.

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Agua normal | 64 × 64 | 1 PNG de 256 × 64 (4 casillas en fila) | `#3E8ED6` `#2A72BA` `#7CC0F0` | 4 fotogramas (puedes empezar con 1) |
| Agua profunda | 64 × 64 | 1 PNG de 256 × 64 (4 casillas en fila) | `#2A5FA0` `#103468` `#3E7CC0` | Hace daño: debe distinguirse de un vistazo |
| Orilla | 64 × 64 | 1 PNG | `#D9C48A` `#B8A06A` `#806242` | Arena o barro |
| Nenúfar | 20 × 20 | 1 PNG de 40 × 20 (2 casillas en fila) | `#468C46` `#2E7846` `#1C5030` `#EB96B9` | 2 variantes: sin flor y con flor |
| Juncos | 16 × 20 | 1 PNG de 32 × 20 (2 casillas en fila) | `#5DBB63` `#468C46` `#785532` | 2 variantes |
| **(nuevo)** Hielo | 64 × 64 | 1 PNG | `#B2D4E8` `#78A0BE` `#DCEEFA` | Lagos helados del este (5) y mitad norte del río: se camina encima. Grietas o brillos claros. El borde (`#78A0BE`) lo hace el código |

En el Mapa Élfico el río del borde este usa el agua normal y el agua profunda de arriba: su mitad sur es agua con el centro profundo.

### 2.3 Rocas

La colisión es cuadrada: llena casi todo el lienzo. 1364 rocas en el mapa.

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Roca pequeña (24) | 24 × 24 | 1 PNG | `#CDB795` `#B99F7B` `#897153` |  |
| Roca pequeña (32) | 32 × 32 | 1 PNG | `#CDB795` `#B99F7B` `#897153` |  |
| Roca pequeña (40) | 40 × 40 | 1 PNG | `#CDB795` `#B99F7B` `#897153` |  |
| Roca grande (80) | 80 × 80 | 1 PNG | `#CDB795` `#B99F7B` `#897153` |  |
| Roca grande (112) | 112 × 112 | 1 PNG | `#CDB795` `#B99F7B` `#897153` |  |
| Textura de roca gigante y cueva | 64 × 64 | 1 PNG | `#CDB795` `#B99F7B` `#897153` | Repetible. Rocas de 150 a 300 px; el contorno lo hace el código |
| Textura de piedra de montaña | 64 × 64 | 1 PNG | `#9A9EA8` `#7E828A` `#525660` | Repetible, gris azulada: son indestructibles (40 a 494 px) |
| Entrada de cueva | 24 × 24 | 1 PNG | `#221C1A` `#0C0A0A` | Hueco oscuro |

### 2.4 Construcciones y objetos del mapa

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Techo de la casa | 300 × 300 | 1 PNG | `#963A2E` `#782C24` `#B85444` | Se vuelve transparente al entrar |
| Pared de la casa | 16 × 16 | 1 PNG | `#968066` `#604E3C` `#B09A7E` | Repetible. Las paredes miden 16 px de grosor |
| Puerta a otro mapa (norte y sur) | 180 × 70 | 1 PNG | `#787064` `#46403A` `#14100E` | Arco de piedra |
| Puerta a otro mapa (este y oeste) | 70 × 180 | 1 PNG | `#787064` `#46403A` `#14100E` | Arco de piedra |
| Madriguera | 44 × 60 | 1 PNG | `#604A36` `#1A130F` `#4E8E46` `#3A7638` | Agujero con hierba alrededor. El agujero va en el centro del lienzo |
| Cofre | 20 × 20 | 1 PNG | `#78522D` `#96683C` `#46301C` `#EBC85A` `#FFE682` | Desaparece al abrirse: no hace falta el abierto |
| Cabaña goblin | 64 × 68 | 1 PNG | `#694E32` `#606E34` `#1C1612` `#323A1E` | Se puede destruir |
| Tumba | 32 × 40 | 1 PNG | `#9696A0` `#464650` `#28282D` | Donde moriste |
| Cráter oscuro | 120 × 120 | 1 PNG | `#871218` `#46080E` `#3C040A` | Marca en el suelo; la explosión la hace el código |
| Maniquí de pruebas | 40 × 72 | 1 PNG | `#C8B48C` `#786446` `#C8463C` `#5A4632` | Saco con diana sobre un poste. El saco va en el centro |

### 2.5 Construcciones élficas (nuevo)

Todas son sólidas, indestructibles y sin interior: no se entra en ellas. Vista desde arriba, como el techo de la casa. Las piezas largas (muro y murallas) son texturas repetibles; el tamaño exacto de cada bloque lo pone el código.

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Muro de enredaderas | 72 × 72 | 1 PNG de 144 × 72 (2 variantes) | `#2C4628` `#182816` `#466E38` | Separa el centro del Bosque Oscuro. Bloques de 72 px cada 48 px a lo largo de una curva (se solapan): que no se note la unión. Tiene un hueco de 300 px a media altura |
| Casa élfica | 190 × 150 | 1 PNG | `#D6C4A0` `#78644A` `#5C8054` | Pared clara, borde de madera y tejado verde. 16 casas en 4 aldeas |
| Muralla del castillo | 64 × 64 | 1 PNG | `#969EAA` `#585E6C` `#B0B8C4` | Repetible. Murallas de 70 px de grosor; el castillo mide 3500 × 1500 con la puerta (320 px) al norte |
| Torre | 190 × 190 | 1 PNG | `#8C94A2` `#505664` `#5A78A0` | Una en cada esquina del castillo; las 2 de la puerta son más pequeñas (115 × 115, el mismo dibujo reducido) |
| Torreón | 900 × 420 | 1 PNG | `#A0A6B2` `#585E6C` `#506E96` | Al fondo del patio del castillo |
| Cabaña de elfos oscuros | 130 × 100 | 1 PNG | `#46362C` `#241C18` `#2E2834` | 8 en el Bosque Oscuro |
| Piedra del círculo élfico | 44 × 32 | 1 PNG | `#B0B6A8` `#6E7468` `#CED4C6` | 10 alrededor del círculo élfico |

## Fase 3. Personaje y razas

Tu personaje ya está en el juego; aquí va lo que le falta y las demás razas, que pueden partir de él.

### 3.1 Lo que le falta a tu personaje

En cada casilla, el juego borra la zona de x 33 a 39 e y 21 a 27 (ahí iba la marca de dirección): no dibujes nada ahí. Dibuja los ojos siempre abiertos.

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Caminar al sureste | 40 × 40 | 1 PNG de 120 × 80 (3 columnas × 2 filas) | `#272736` `#43434F` `#26262A` `#FFFFEB` `#4DA6FF` | 6 fotogramas; el suroeste sale en espejo |

### 3.2 Razas

Misma plantilla que tu personaje (8 poses de 40 × 40 en 120 × 120). Las armas se dibujan aparte. Para caminar, los mismos fotogramas que tu personaje.

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Humano | 40 × 40 | 1 PNG de 120 × 120 (8 poses) | `#D6B078` `#BE966E` `#E2C496` `#AA8460` `#F0D2AA` `#C8A082` | 6 tonos de piel: dibuja 1 y se recolorea |
| Elfo | 40 × 40 | 1 PNG de 120 × 120 (8 poses) | `#96CD8C` `#6E9E66` `#C4E8BC` `#272736` | Orejas largas. Usa arco |
| Enano | 40 × 40 | 1 PNG de 120 × 120 (8 poses) | `#B07850` `#845838` `#D8A47C` `#272736` | Barba. Ancho y bajo dentro de los 40 px |
| Semihumano lobo | 40 × 40 | 1 PNG de 120 × 120 (8 poses) | `#786E7D` `#544C58` `#A49AAA` `#272736` | Orejas y cola |
| Semihumano conejo | 40 × 40 | 1 PNG de 120 × 120 (8 poses) | `#C4AC8C` `#96805F` `#E6D4BA` `#272736` | Orejas largas |
| Semihumano oso | 40 × 40 | 1 PNG de 120 × 120 (8 poses) | `#6E4E34` `#4A3422` `#966E4C` `#272736` | Orejas redondas, robusto |
| Semihumano cocodrilo | 40 × 40 | 1 PNG de 120 × 120 (8 poses) | `#547846` `#385230` `#7CA068` `#272736` | Hocico y escamas |
| Guardián | 80 × 80 | 1 PNG de 240 × 240 (8 poses) | `#D4AF37` `#9A7C20` `#F5DC82` `#272736` | El doble de grande que tú. 2 en el mapa |
| **(nuevo)** Elfo del frío | 40 × 40 | 1 PNG de 120 × 120 (8 poses) | `#AAD7F0` + los del elfo | Mapa Élfico, este (6). El elfo recoloreado en azul hielo |
| **(nuevo)** Elfo oscuro | 40 × 40 | 1 PNG de 120 × 120 (8 poses) | `#4E466E` + los del elfo | Mapa Élfico, Bosque Oscuro (6). El elfo recoloreado en morado oscuro: dale ojos o contorno claros, el suelo es casi negro |
| **(nuevo)** Flechas especiales | 24 × 8 | 1 PNG de 48 × 8 (2 casillas en fila) | `#AAD7F0` `#DCEEFA` / `#4E466E` `#78FF96` | Hielo (elfo del frío) y veneno (elfo oscuro). Apuntan a la derecha |
| Vendedor ambulante | 40 × 68 | 1 PNG de 160 × 204 (4 columnas × 3 filas) | `#C4A070` `#785C3C` `#C83232` `#F5F5F5` `#468C46` | Gorro rojo y mochila verde. 3 vistas × 4 fotogramas |

## Fase 4. Animales

Se dibujan de lado mirando a la derecha; para la izquierda el juego los voltea. 4 fotogramas de caminar en una tira (puedes empezar con 1). El cuerpo va en el centro del lienzo.

### 4.1 Con los que se pelea

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Conejo salvaje | 20 × 28 | 1 PNG de 80 × 28 (4 casillas en fila) | `#847462` `#EBEBE6` `#141210` | Orejas largas y cola blanca. Cuerpo de 14 px |
| Venado | 32 × 36 | 1 PNG de 128 × 72 (4 columnas × 2 filas) | `#785234` `#5C402A` `#ECE2D8` `#463020` | Cuerpo de 24 px. 2 filas: sin cuernos y con cuernos |
| Jabalí | 44 × 28 | 1 PNG de 176 × 56 (4 columnas × 2 filas) | `#6A523E` `#3C2E24` `#281E18` `#E1DCCD` `#191410` | Cuerpo de 28 px. 2 filas: normal y con ojos rojos (furioso) |
| Zorro | 28 × 20 | 1 PNG de 112 × 20 (4 casillas en fila) | `#CE7E42` `#F5F0EB` `#784623` `#14100C` | Cuerpo de 18 px. Punta de la cola blanca |
| Lobo | 36 × 24 | 1 PNG de 144 × 24 (4 casillas en fila) | `#5A5C64` `#3A3C44` `#EBEBF0` `#D2D2E1` | Cuerpo de 20 px. El lobo de los ogros es el mismo |
| Lobo alfa | 44 × 32 | 1 PNG de 176 × 32 (4 casillas en fila) | `#3A3C46` `#3A3C44` `#EBC83C` `#EBEBF0` | Cuerpo de 24 px. Más oscuro y con marca amarilla |
| Lobo solitario | 44 × 32 | 1 PNG de 176 × 32 (4 casillas en fila) | `#463E46` `#302E36` `#E1E1E6` `#AA3237` `#E62828` | Cuerpo de 24 px. Ojos y marca rojos |
| Oso | 48 × 32 | 1 PNG de 192 × 64 (4 columnas × 2 filas) | `#463428` `#36281E` `#3C2C22` `#E64637` | Cuerpo de 32 px. 2 filas: normal y con ojos rojos (ataca) |
| Oso blanco | 48 × 32 | 1 PNG de 192 × 64 (4 columnas × 2 filas) | `#E8ECF0` `#36281E` `#3C2C22` `#E64637` | Igual que el oso, recoloreado. Uno en el mapa |
| Cocodrilo | 56 × 20 | 1 PNG de 224 × 20 (4 casillas en fila) | `#465C3C` `#3C5034` `#34462E` `#F0F0E6` `#E1E1AA` | Cuerpo de 26 px más la cola. Fuera del agua o atacando |
| Cocodrilo sumergido | 24 × 8 | 1 PNG de 48 × 8 (2 casillas en fila) | `#283E38` `#E1E1BE` | Solo la sombra y los ojos |
| **(nuevo)** Conejo blanco | 20 × 28 | 1 PNG de 80 × 28 | `#ECECF0` `#141210` | Este nevado del Mapa Élfico. Mismo dibujo que el conejo; contorno oscuro (la nieve es blanca) |
| **(nuevo)** Zorro blanco | 28 × 20 | 1 PNG de 112 × 20 | `#F2F2F6` `#14100C` | Mismo dibujo que el zorro |
| **(nuevo)** Lobo blanco | 36 × 24 | 1 PNG de 144 × 24 | `#DEE2EA` `#3A3C44` | Mismo dibujo que el lobo |
| **(nuevo)** Lobo alfa blanco | 44 × 32 | 1 PNG de 176 × 32 | `#F8F8FC` `#EBC83C` | El más blanco de la manada, con la marca amarilla |
| **(nuevo)** Lobo solitario blanco | 44 × 32 | 1 PNG de 176 × 32 | `#D4D8E2` `#AA3237` `#E62828` | Conserva los ojos y la marca rojos |

El oso blanco de arriba vive ahora en las 3 cuevas del este del Mapa Élfico.

### 4.2 De ambiente

No chocan ni pelean.

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Mariposa | 12 × 8 | 1 PNG de 24 × 40 (2 columnas × 5 filas) | `#F5F5EB` `#FAD246` `#F08C32` `#5F9BE6` `#E678B4` `#2D2620` | 2 fotogramas de aleteo × 5 colores |
| Luciérnaga | 16 × 16 | 1 PNG de 32 × 16 (2 casillas en fila) | `#FFD778` `#FFF0B4` | De noche. 2 fotogramas de brillo |
| Pájaro | 24 × 20 | 1 PNG de 72 × 20 (3 casillas en fila) | `#5F412D` `#2D2826` `#1C1C22` | 3 casillas: posado y 2 de vuelo |
| Pez | 16 × 8 | 1 PNG de 32 × 8 (2 casillas en fila) | `#0A1928` `#1C3C5A` | Sombra bajo el agua. 2 fotogramas |
| Rana | 12 × 12 | 1 PNG de 24 × 12 (2 casillas en fila) | `#5A9B48` `#46823C` `#3A6E37` `#0F140F` | 2 casillas: quieta y saltando |
| **(nuevo)** Pájaros del este | 24 × 20 | 1 PNG de 72 × 40 (3 columnas × 2 filas) | `#ECECF0` `#1E1E24` | Fila blanca y fila negra. En el Bosque Oscuro no hay pájaros |

## Fase 5. Enemigos

Los slimes y espíritus llevan una sola vista. Los que hoy giran (goblins, ogros, demonios...) van en 3 filas: frente, derecha y espalda; la izquierda sale en espejo. Puedes empezar con un solo fotograma por fila. Dibújalos sin arma: usan las de la fase 6.

### 5.1 Nivel 1 a 10

Los verdes se confunden con el campo: ponles contorno oscuro.

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Slime pequeño | 20 × 20 | 1 PNG de 80 × 20 (4 casillas en fila) | `#78CD6E` `#3C6637` `#142819` `#E1FFDC` | Nivel 1. Una vista, 4 fotogramas de rebote |
| Slime | 32 × 32 | 1 PNG de 128 × 32 (4 casillas en fila) | `#50B478` `#285A3C` `#142819` `#E1FFDC` | Nivel 5. Se divide en 4 pequeños |
| Gran slime | 52 × 48 | 1 PNG de 208 × 48 (4 casillas en fila) | `#3C9682` `#1E4B41` `#142819` `#E1FFDC` | Nivel 5. Salta; la sombra la pone el código |
| Rana venenosa | 24 × 20 | 1 PNG de 96 × 20 (4 casillas en fila) | `#46A54B` `#8C46B9` `#F0E678` `#286E32` `#141414` | Nivel 5. De lado. Espalda morada |
| Armadillo mágico | 44 × 24 | 1 PNG de 176 × 48 (4 columnas × 2 filas) | `#967D69` `#5F4E42` `#AA8C78` `#BEA08C` `#141414` | Nivel 5. De lado. 2 filas: normal y en su caparazón (azul) |
| Goblin | 40 × 40 | 1 PNG de 160 × 120 (4 columnas × 3 filas) | `#6EA046` `#496A2E` `#F5E678` | Nivel 5. 3 filas (frente, derecha y espalda) × 4 fotogramas |
| Goblin arquero | 40 × 40 | 1 PNG de 160 × 120 (4 columnas × 3 filas) | `#87A555` `#5A6E38` `#F5E678` | Nivel 5. 3 filas (frente, derecha y espalda) × 4 fotogramas |
| Goblin mago | 40 × 40 | 1 PNG de 160 × 120 (4 columnas × 3 filas) | `#5F8296` `#3F5664` `#F5E678` | Nivel 7. 3 filas (frente, derecha y espalda) × 4 fotogramas |
| Goblin general | 52 × 52 | 1 PNG de 208 × 156 (4 columnas × 3 filas) | `#557D37` `#385324` `#F5E678` | Nivel 10. 3 filas (frente, derecha y espalda) × 4 fotogramas |

### 5.2 Nivel 12 a 15

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Ogro | 56 × 56 | 1 PNG de 224 × 168 (4 columnas × 3 filas) | `#968C5F` `#645D3F` `#F0EBD7` `#F5E678` | Nivel 12. Colmillos. 3 filas (frente, derecha y espalda) × 4 fotogramas |
| Ogro general | 64 × 64 | 1 PNG de 256 × 192 (4 columnas × 3 filas) | `#7D5F4B` `#533F32` `#F0EBD7` `#F5E678` | Nivel 15. 3 filas (frente, derecha y espalda) × 4 fotogramas |
| Tigre blanco | 64 × 40 | 1 PNG de 256 × 40 (4 casillas en fila) | `#EEF0F4` `#464A54` `#46A0FF` | Nivel 12. De lado. Sus clones usan el mismo dibujo |
| Minotauro | 60 × 60 | 1 PNG de 240 × 180 (4 columnas × 3 filas) | `#704830` `#865A3C` `#462C1E` `#EBE1C8` `#BE9678` | Nivel 15. 3 filas (frente, derecha y espalda) × 4 fotogramas. Con ojos rojos a media vida |
| Espíritu de fuego | 48 × 56 | 1 PNG de 192 × 56 (4 casillas en fila) | `#FF7D2D` `#994B1B` `#FFD3B9` `#191923` | Nivel 12. Flota: una vista |
| Espíritu del viento | 48 × 56 | 1 PNG de 192 × 56 (4 casillas en fila) | `#AAEBCD` `#668D7B` `#E2F8EE` `#191923` | Nivel 12. Flota: una vista. Mismo dibujo, otro color |
| Espíritu del agua | 48 × 56 | 1 PNG de 192 × 56 (4 casillas en fila) | `#4B96F0` `#2D5A90` `#C3DCFA` `#191923` | Nivel 12. Flota: una vista. Mismo dibujo, otro color |
| Espíritu de la tierra | 48 × 56 | 1 PNG de 192 × 56 (4 casillas en fila) | `#A57D50` `#634B30` `#E1D3C4` `#191923` | Nivel 12. Flota: una vista. Mismo dibujo, otro color |

### 5.3 Nivel 30 o más

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Demonio bajo | 64 × 64 | 1 PNG de 256 × 192 (4 columnas × 3 filas) | `#96282D` `#4B1416` `#E6D7BE` `#FFDC46` | Nivel 30. Cuernos y alas. 3 filas (frente, derecha y espalda) × 4 fotogramas |
| Demonio superior | 68 × 68 | 1 PNG de 272 × 204 (4 columnas × 3 filas) | `#461955` `#230C2A` `#E6D7BE` `#FFDC46` | Nivel 35. 3 filas (frente, derecha y espalda) × 4 fotogramas |
| Demonio corrupto | 68 × 68 | 1 PNG de 272 × 204 (4 columnas × 3 filas) | `#6E0A19` `#37050C` `#E6D7BE` `#FFDC46` | Sale al corromperte con Darkness. 3 filas (frente, derecha y espalda) × 4 fotogramas |
| Dragón | 100 × 100 | 1 PNG de 400 × 300 (4 columnas × 3 filas) | `#B93228` `#6E1C1A` `#EB963C` `#EBDCBE` `#FFE150` | Nivel 30. Cuerpo de 52 px con alas y cola. 3 filas (frente, derecha y espalda) × 4 fotogramas |
| Gólem | 80 × 80 | 1 PNG de 320 × 240 (4 columnas × 3 filas) | `#807E84` `#4E4C54` `#5AAAFF` | Nivel 30. Núcleo azul. 3 filas (frente, derecha y espalda) × 4 fotogramas |

### 5.4 De noche, del bosque y hongos (nuevo)

Todos son de nivel 1 o más (en el Mapa Élfico salen todos desde el principio).

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Slime umbrío | 32 × 28 | 1 PNG de 128 × 28 (4 casillas en fila) | `#362848` `#E6282D` | Solo de noche. Cuerpo de 28 px, ojos rojos. Contorno claro: es casi negro |
| Espíritu maligno | 36 × 44 | 1 PNG de 144 × 44 (4 casillas en fila) | `#E1E8FF` `#7896E1` | Solo de noche. Flota: una vista. Su onda de terror la hace el código |
| Esqueleto | 28 × 32 | 1 PNG de 112 × 96 (4 columnas × 3 filas) | `#E8E6DA` `#6E6C64` | Cuerpo de 22 px. 3 filas (frente, derecha y espalda) |
| Planta carnívora | 64 a 144 | 1 PNG por tamaño de arbusto, 2 filas: normal y devoradora | `#963CBE` `#6E1A2C` + los del arbusto | Es un arbusto con fauces: usa el mismo lienzo que el arbusto en el que vive. La devoradora, más grande y oscura |
| EverTree | — | Sin PNG nuevo | — | Usa el dibujo del árbol frondoso; los ojos rojos del tronco los pone el código |
| Micelio infectado | 32 × 32 | 1 PNG de 128 × 32 (4 casillas en fila) | `#CDBEA0` `#734830` `#8C46AF` `#3C261C` `#963CDC` `#F582C8` | Hongo de pie y sombrero café con manchas moradas. Ojos morados |
| Abominación fúngica | 48 × 48 | 1 PNG de 192 × 48 (4 casillas en fila) | `#CDBEA0` `#5C3626` `#7832A5` `#120C10` `#963CDC` `#E62828` | La evolución del micelio: más grande y oscura, ojos rojos. Tiembla 2 s antes de explotar (código) |
| Hongo de colonia | 16 × 16 | 1 PNG de 48 × 16 (3 casillas en fila) | `#CDBEA0` `#734830` | Decoración de las colonias. De noche brillan (`#AF6EFF` las infectadas, `#5AAFFF` las normales; el halo lo pone el código). La nube de esporas (`#966EAA`, Ø 160) es por código |
| Cuervo de la tumba | 24 × 20 | 1 PNG de 72 × 20 (3 casillas en fila) | `#18141E` `#966ED2` `#D2B45A` `#C878FF` | Lo manda la pluma de cuervo a por tu tumba: posado y 2 de vuelo |

### 5.5 Ataques de los enemigos

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Zona de aviso del golpe | Ø 300 y Ø 400 | Por código | `#EB3C28` `#FFAA50` | Círculo rojo en el suelo: mejor por código |
| Meteoro del gólem | 60 × 60 | 1 PNG | `#5F463C` `#FF8C32` `#FFD75A` | Roca en llamas |

## Fase 6. Herramientas (armas)

Dibújalas en vertical con la punta hacia arriba: el juego las gira. Una sola imagen por arma, sin la mano. El dorado del nivel máximo lo puede poner el código.

### 6.1 Comunes

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Espada Ligera | 8 × 32 | 1 PNG | `#12161C` `#AFB6C3` `#E1E6F2` `#5F6673` | Mango en el cuarto de abajo |
| Espada Larga | 8 × 48 | 1 PNG | `#12161C` `#AFB6C3` `#E1E6F2` `#5F6673` |  |
| Mandoble | 12 × 72 | 1 PNG | `#AFB6C3` `#12161C` `#E1E6F2` `#5F6673` |  |
| Escudo | 56 × 20 | 1 PNG | `#969EAC` `#12161C` `#CDD4E1` | Banda curva, con la curva hacia arriba |
| Arco | 40 × 16 | 1 PNG | `#96693C` `#12161C` `#E1E1D2` | Sin cuerda: la tensa el código |
| Flecha | 8 × 20 | 1 PNG de 16 × 20 (2 casillas en fila) | `#78E6FF` `#2878AA` `#EBFFFF` | 2 casillas: en vuelo y clavada (apagada) |

### 6.2 Especiales

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Dagas Simples | 8 × 24 | 1 PNG | `#AFB6C3` `#12161C` `#E1E6F2` `#5F6673` | Dibuja una; la otra sale en espejo |
| Lanza | 12 × 92 | 1 PNG | `#7D5834` `#12161C` `#AFB6C3` `#E1E6F2` |  |
| Martillo de guerra | 24 × 48 | 1 PNG | `#AFB6C3` `#7D5834` `#12161C` `#E1E6F2` | La onda del suelo la hace el código |
| Báculo | 16 × 68 | 1 PNG | `#7D5834` `#12161C` `#966EFF` `#E1D2FF` | Gema morada en la punta |
| Arco Élfico | 40 × 16 | 1 PNG | `#78AA6E` `#12161C` `#E1E1D2` | Sin cuerda |

### 6.3 Épicas

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Hacha de batalla | 36 × 56 | 1 PNG | `#AFB6C3` `#7D5834` `#12161C` `#E1E6F2` | Doble hoja |
| Ballesta | 32 × 28 | 1 PNG | `#96693C` `#12161C` `#78E6FF` `#E1E1D2` | Sin cuerda ni flecha |
| Dagas del tirano | 8 × 24 | 1 PNG de 16 × 24 (2 casillas en fila) | `#AFB6C3` `#E1E6F2` `#781E28` `#12161C` `#E12D2D` | 2 casillas: normal y furia (roja). Dibuja una daga |
| Orbe mágico | 20 × 20 | 1 PNG | `#4696FF` `#12161C` `#E1D2FF` `#FFFFFF` | Flota junto a ti |

### 6.4 Legendarias

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Darkness | 12 × 72 | 1 PNG de 48 × 72 (4 casillas en fila) | `#3A3C4A` `#4A2270` `#961628` `#EB1E2D` `#12161C` | 4 casillas: Neutral, Shadow, Crimson y furia |
| Eternal Darkness Requiem | 12 × 72 | 1 PNG de 24 × 72 (2 casillas en fila) | `#1E102C` `#786A86` `#781428` `#EB1E2D` | 2 casillas: normal y furia |
| Orbe divino del infinito | 20 × 20 | 1 PNG | `#FFD75A` `#12161C` `#E1D2FF` `#FFFFFF` | Flota junto a ti |
| Juicio divino | 32 × 28 | 1 PNG | `#E1BE5A` `#12161C` `#78E6FF` `#E1E1D2` | Ballesta dorada |
| Flecha divina | 8 × 20 | 1 PNG | `#FFD75A` `#AA7814` `#FFFFFF` | La del Juicio divino |

## Fase 7. Habilidades

Cada habilidad lleva un icono de 32 × 32 (hoy las tarjetas no tienen) y algunas, además, un dibujo en el mundo. Los círculos que crecen se quedan por código: en pixel art se deformarían.

### 7.1 Iconos de las habilidades normales

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Destello | 32 × 32 | 1 PNG | `#00DCFF` `#FFFFFF` `#0A5A78` | Silueta con estela |
| Burst de Fuerza | 32 × 32 | 1 PNG | `#FF5A3C` `#FFC878` `#78201A` | Puño |
| Disparo Veloz | 32 × 32 | 1 PNG | `#FFEB5A` `#FFFFFF` `#FFAF14` | Esfera con velocidad |
| Cortar | 32 × 32 | 1 PNG | `#0A0A0C` `#DC1E28` `#FF9696` | Media luna negra y roja |
| Onda Sonora | 32 × 32 | 1 PNG | `#FFFFFF` `#96D2FF` `#3C5A78` | Anillos de sonido |
| Invocar Conejos | 32 × 32 | 1 PNG | `#1A4222` `#3A7446` `#DC3C3C` | Cara de conejo |
| Invocar Lobos | 32 × 32 | 1 PNG | `#60656E` `#3C4048` `#DC3C3C` | Cara de lobo |
| Carga de Fuego | 32 × 32 | 1 PNG | `#FF6E14` `#FFAA37` `#FFF0B4` | Bola de fuego |
| Aura Eléctrica | 32 × 32 | 1 PNG | `#50B4FF` `#82DCFF` `#FFFFFF` | Rayos en círculo |
| Reforzamiento Mágico | 32 × 32 | 1 PNG | `#87CEFA` `#FFFFFF` `#19508C` | Escudo celeste |
| Regeneración Inversa | 32 × 32 | 1 PNG | `#FF69B4` `#FFC8E1` `#8C2860` | Corazón rosa |
| Golpe de Suerte | 32 × 32 | 1 PNG | `#FFD700` `#3CC85A` `#FFFFFF` | Trébol o dado |
| Sombra Araña | 32 × 32 | 1 PNG | `#1E1A28` `#483E5C` `#C83C3C` | Araña |
| Paso 0 | 32 × 32 | 1 PNG | `#9696A5` `#E6E6F0` `#3C3C4A` | Silueta medio invisible |
| Disparo Venenoso | 32 × 32 | 1 PNG | `#5ADC5A` `#287828` `#9646C8` | Gota verde y morada |
| Cacería del Zorro | 32 × 32 | 1 PNG | `#FF9632` `#F5F0EB` `#784623` | Cabeza de zorro |

### 7.2 Iconos de las habilidades potenciadas

Parte del icono normal y cámbiale los colores.

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Relámpago | 32 × 32 | 1 PNG | `#FFEB6E` `#8CE6FF` `#FFFFFF` | De Destello |
| Fuerza Colosal | 32 × 32 | 1 PNG | `#FF281E` `#FF783C` `#FFEB6E` | De Burst de Fuerza |
| Ráfaga Veloz | 32 × 32 | 1 PNG | `#FF5A50` `#FFDCDC` `#DC1E1E` | De Disparo Veloz |
| Desmantelar | 32 × 32 | 1 PNG | `#C8141E` `#FF4646` `#FF8C78` | De Cortar |
| Palabras Malditas | 32 × 32 | 1 PNG | `#E62828` `#5A0A0A` `#FFFFFF` | De Onda Sonora |
| Estrella Ígnea | 32 × 32 | 1 PNG | `#DC1E1E` `#FF6E14` `#FFC850` | De Carga de Fuego |
| Vestigios Míticos | 32 × 32 | 1 PNG | `#4696FF` `#FFDC3C` `#FFFFFF` | De Aura Eléctrica |
| Reforzamiento Inverso | 32 × 32 | 1 PNG | `#193296` `#87CEFA` `#FFFFFF` | De Reforzamiento Mágico |
| Inversión Vital | 32 × 32 | 1 PNG | `#FF69B4` `#193296` `#FFFFFF` | De Regeneración Inversa |
| Afortunado | 32 × 32 | 1 PNG | `#FFD700` `#3CC85A` `#FFFFFF` | De Golpe de Suerte, con corona |
| Espectro | 32 × 32 | 1 PNG | `#9696A5` `#AA5AE6` `#FFFFFF` | De Paso 0 |
| Corrosión | 32 × 32 | 1 PNG | `#78522D` `#5FA546` `#9646C8` | De Disparo Venenoso |
| Festín del Cazador | 32 × 32 | 1 PNG | `#E62828` `#FF9632` `#FFFFFF` | De Cacería del Zorro |

### 7.3 Dibujos en el mundo

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Disparo Veloz | 16 × 16 | 1 PNG de 32 × 16 (2 casillas en fila) | `#FFEB5A` `#FFFFFF` `#FFAF14` | 2 fotogramas de brillo |
| Ráfaga Veloz | 16 × 16 | 1 PNG de 32 × 16 (2 casillas en fila) | `#FF5A50` `#FFDCDC` `#DC1E1E` | 2 fotogramas de brillo |
| Cuchilla de Cortar | 36 × 8 | 1 PNG | `#0A0A0C` `#DC1E28` | Media luna con la curva hacia arriba |
| Cuchilla de Desmantelar | 36 × 8 | 1 PNG | `#C8141E` `#FF4646` | La misma, toda roja |
| Carga de Fuego y Estrella Ígnea | 68 × 68 | 1 PNG de 612 × 68 (9 casillas en fila) | `#FF6E14` `#FFAA37` `#FFF0B4` | 9 tamaños centrados: Ø 16, 20, 26, 32, 38, 48, 54, 60 y 68 |
| Estrella de la Estrella Ígnea | 24 × 24 | 1 PNG | `#DC1E1E` `#FF6E14` | Estrella roja dentro de la bola |
| Combustible | 16 × 16 | 1 PNG | `#0C0A0A` `#DC1E28` | Bola negra con borde rojo |
| Conejo invocado | 16 × 16 | 1 PNG de 32 × 32 (2 columnas × 2 filas) | `#1A4222` `#3A7446` `#DC3C3C` `#C8F0CD` | 2 filas: normal y combate (ojos brillantes) × 2 fotogramas |
| Lobo invocado | 24 × 32 | 1 PNG de 48 × 64 (2 columnas × 2 filas) | `#60656E` `#3C4048` `#464A52` `#DC3C3C` | 2 filas: normal y combate × 2 fotogramas |
| Araña | 24 × 24 | 1 PNG de 48 × 48 (2 columnas × 2 filas) | `#12101A` `#1E1A28` `#483E5C` `#C83C3C` | 2 filas: normal y combate × 2 fotogramas |
| Telaraña | 64 × 64 | 1 PNG | `#AAB9D2` `#E1E6F2` | En el suelo, muy fina |
| Disparo Venenoso | 16 × 16 | 1 PNG | `#287828` `#5ADC5A` `#9646C8` |  |
| Disparo de Corrosión | 16 × 16 | 1 PNG | `#6E4826` `#5FA546` `#9646C8` |  |
| Aura Eléctrica | 200 × 200 | 1 PNG de 600 × 200 (3 casillas en fila) | `#82DCFF` `#C8F0FF` `#FFFFFF` | Semitransparente, 3 fotogramas de chispas. Opcional |
| Relámpago | Ø 140 | Por código | `#FFEB6E` `#8CE6FF` | Área y rayos |
| Vestigios Míticos | Ø 240 como máximo | Por código | `#4696FF` `#FFDC3C` | Crece |
| Fuerza Colosal | Ø 58 | Por código | `#FF281E` `#FF783C` | Halo que late |
| Reforzamiento Mágico | Ø 44 | Por código | `#87CEFA` `#193296` | Contorno |
| Regeneración Inversa | Ø 44 | Por código | `#FF69B4` `#193296` | Contorno |
| Humo de Corrosión | Ø 120 | Por código | `#78522D` `#5FA546` `#9646C8` | Humo |
| Onda Sonora y Cacería del Zorro | Hasta Ø 1000 | Por código | `#FFFFFF` `#FF9632` `#E62828` | Anillos que crecen |
| Explosión de Estrella Ígnea | Ø 200 | Por código | `#FFC850` `#FF5028` | Destello y fuego en el suelo |
| Golpe de Suerte, Destello y Burst | — | Por código | `#FFD700` `#00DCFF` `#FF5A3C` | Solo llevan icono |

### 7.4 Dominios

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Icono: Templo del mal | 32 × 32 | 1 PNG | `#1A080C` `#D2141E` `#E63232` | Lápidas rojas |
| Icono: JackPot | 32 × 32 | 1 PNG | `#FFD700` `#3CDC64` `#FFFFFF` | Tres sietes o monedas |
| Icono: El Único | 32 × 32 | 1 PNG | `#FF8214` `#E61E14` `#FFEB6E` | Sol |
| Icono: Vacío infinito | 32 × 32 | 1 PNG | `#08040F` `#461E78` `#EBD7FF` | Agujero negro |
| Icono: Azul | 32 × 32 | 1 PNG | `#3CE1FF` `#FFFFFF` `#14508C` | Esfera que atrae |
| Icono: Rojo | 32 × 32 | 1 PNG | `#AA141E` `#F05A64` `#FFFFFF` | Esfera que repele |
| Icono: Barrera infinita | 32 × 32 | 1 PNG | `#00EBFF` `#FFFFFF` `#0A5A78` | Campo cian |
| Templo del mal | 112 × 112 | 1 PNG | `#1A080C` `#BE141E` `#E63232` `#961F19` | 5 lápidas con cara. El círculo lo hace el código |
| Monedas de JackPot | 8 × 8 | 1 PNG de 16 × 8 (2 casillas en fila) | `#FFD700` `#3CDC64` | 2 colores; giran a tu alrededor |
| Esfera Azul | 48 × 48 | 1 PNG de 288 × 48 (6 casillas en fila) | `#3CE1FF` `#82FFFF` `#FFFFFF` | 6 tamaños centrados: Ø 16, 20, 26, 32, 38 y 48 |
| Esfera Rojo | 48 × 48 | 1 PNG de 288 × 48 (6 casillas en fila) | `#AA141E` `#F05A64` `#FFFFFF` | Los mismos 6 tamaños |
| Vacío Púrpura | Crece | Por código | `#A53CEB` `#EB82FF` `#FFFFFF` | Crece mientras se carga |
| Vacío infinito | Ø 600 a 1000 | Por código | `#08040F` `#461E78` `#965AE6` `#EBD7FF` | Espacio con agujero negro |
| El Único | Crece con el sol | Por código | `#FF8214` `#E61E14` | Halo |

## Fase 8. Gacha y objetos

Los anillos no entran: se quedan como están.

### 8.1 Iconos de la ruleta

Se ven dentro de una casilla de 88 × 98.

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Herramienta | 48 × 48 | 1 PNG | `#E1E6F0` `#FFC878` `#7D5834` | Espada en diagonal |
| Habilidad | 48 × 48 | 1 PNG | `#284682` `#82BEFF` `#C8E6FF` | Rombo azul |
| Habilidad potenciada | 48 × 48 | 1 PNG | `#6E2864` `#FF78DC` `#C8E6FF` | El mismo rombo en rosa |
| Dominio | 48 × 48 | 1 PNG | `#0E1E50` `#4696FF` `#C8E6FF` | Esfera azul |
| Tótem de vida | 48 × 48 | 1 PNG | `#5AC878` `#286E3C` `#0A0C10` `#3CA05A` `#F5C33C` | También se ve en Talismanes |
| Campamento | 48 × 48 | 1 PNG | `#E19646` `#78461E` `#3C2210` `#6E4628` `#FF9628` `#FFE678` | El mismo dibujo se usa al montarlo en el mundo |

### 8.2 Ruleta

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Casilla | 88 × 98 | 1 PNG de 176 × 98 (2 casillas en fila) | `#1E222E` `#342E18` `#FFD700` | 2 casillas: normal y premio |
| Marcador | 16 × 12 | 1 PNG | `#FFD700` `#B4821E` | Triángulo hacia abajo; el de abajo sale en espejo |

### 8.3 Objetos nuevos (nuevo)

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Pluma de cuervo | 24 × 24 | 1 PNG | `#18141E` `#966ED2` | Icono del inventario. No funciona en el Bosque Oscuro ni entre mapas |

### 8.4 Orbes de la cueva del oso

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Orbe de vida | 24 × 24 | 1 PNG de 48 × 24 (2 casillas en fila) | `#78F096` `#3CB45A` `#F0FAFF` | 2 fotogramas |
| Orbe de XP | 24 × 24 | 1 PNG de 48 × 24 (2 casillas en fila) | `#78C8FF` `#3C78C8` `#EBF5FF` `#F0FAFF` | 2 fotogramas |
| Orbe Gacha | 36 × 36 | 1 PNG de 144 × 36 (4 casillas en fila) | `#FFD75A` `#C89628` `#BE78FF` `#F0FAFF` | 4 fotogramas de destellos |

## Fase 9. Paneles e interfaz

Los paneles cambian de tamaño según la pantalla, así que no se dibujan enteros: se dibuja un marco de 48 × 48 con esquinas de 16 px y el juego estira el centro. Los textos, las barras y el velo de la noche siguen por código.

### 9.1 Marcos

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Marco de panel | 48 × 48 | 1 PNG | `#12151D` `#1B1F2A` `#374258` `#78A0E6` | Para todos los paneles de la tabla de abajo |
| Marco de tarjeta | 48 × 48 | 1 PNG de 96 × 48 (2 casillas en fila) | `#1B1F2A` `#222837` `#374258` `#78A0E6` | 2 casillas: normal y con el ratón encima |
| Marco de tarjeta potenciada | 48 × 48 | 1 PNG | `#FFEB6E` `#8CE6FF` `#1B1F2A` | Los rayos animados siguen por código |
| Botón | 48 × 24 | 1 PNG de 144 × 24 (3 casillas en fila) | `#282E3C` `#64E682` `#789FDC` | 3 casillas: normal, ratón encima y desactivado |
| Pestaña del inventario | 48 × 28 | 1 PNG de 96 × 28 (2 casillas en fila) | `#1A1E28` `#303A52` `#FFD700` | 2 casillas: normal y activa |
| Marco del minimapa | 180 × 180 | 1 PNG | `#5A6982` `#374258` | Centro transparente |

### 9.2 Medidas de los paneles (usan el marco, no son PNG)

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Panel izquierdo: ficha | 230 × alto de la pantalla | Por código | `#14171E` `#2D3444` `#FFD700` | Estadísticas y arma |
| Panel derecho: habilidades | 320 × alto de la pantalla | Por código | `#14171E` `#2D3444` `#FFD700` | Tarjetas de 292 px de ancho |
| Inventario | 820 × 580 | Por código | `#12151D` `#5A6E96` `#FFD700` | Personaje, Equipo, Talismanes y Gacha |
| Tienda del vendedor | 640 × 330 | Por código | `#12151D` `#96783C` `#FFD700` |  |
| Ruleta del orbe Gacha | 560 × 168 | Por código | `#100E1A` `#FFAA3C` |  |
| Has muerto | 360 × 190 | Por código | `#1A1418` `#C84646` | 2 botones de 300 × 32 |
| Ayuda emergente | 250 de ancho | Por código | `#181C26` `#5A6E8C` |  |
| Creación del personaje | Tarjetas de 240 × 46 | Por código | `#12151D` `#374258` | Reutiliza los iconos de 32 × 32 |

### 9.3 Iconos

| Objeto | Lienzo (px) | PNG | Colores | Notas |
|---|---|---|---|---|
| Iconos de armas | 32 × 32 | 1 PNG de 192 × 96 (6 columnas × 3 filas) | `#AFB6C3` `#E1E6F2` `#7D5834` `#12161C` | Uno por arma, en diagonal |
| Estadísticas | 16 × 16 | 1 PNG de 128 × 16 (8 casillas en fila) | `#FF5F5F` `#FF8C50` `#5ADCFF` `#FFC878` `#B482FF` `#78FF96` `#5AC8FF` `#96D2FF` | 8, en orden: vida, daño, velocidad, cadencia, energía, escudo, escudo mágico y regeneración |
| Estados de habilidad | 16 × 16 | 1 PNG de 48 × 16 (3 casillas en fila) | `#FFC83C` `#B4821E` | 3: fuego, rayo y reloj |
| Moneda | 24 × 24 | 1 PNG | `#F5C846` `#B4821E` `#FFF0B4` |  |
| Retrato del personaje | 32 × 32 | 1 PNG | `#272736` `#43434F` `#FFFFEB` `#4DA6FF` | Para la ficha |
| Botón de subir nivel (+) | 18 × 18 | 1 PNG | `#224E2C` `#64E682` `#96FFB4` |  |
| Botón de ayuda (?) | 16 × 16 | 1 PNG de 32 × 16 (2 casillas en fila) | `#2D3444` `#5F697D` `#D2DCEB` | 2 casillas: normal y activo |
| Botón de cerrar (X) | 30 × 30 | 1 PNG de 60 × 30 (2 casillas en fila) | `#3C2228` `#AA3737` `#E66E6E` | 2 casillas: normal y ratón encima |
| Flecha de brújula y de tumba | 16 × 16 | 1 PNG de 32 × 16 (2 casillas en fila) | `#96D2FF` `#FFD75A` `#14181E` | Apunta hacia arriba. 2 colores |
| Mira del autoapuntado | Ø 60 o más | Por código | `#FF3C3C` | Se ajusta al enemigo |
