# LEVEL_UP — Medidas para pixel art

> Medidas sacadas del código actual (personaje de **tamaño 1**, radio 20 px).
> "Tamaño en juego" = lo que ocupa hoy en pantalla (1 unidad del mundo = 1 px; la cámara no hace zoom).
> **Lienzo ×1**: dibujas 1 píxel de arte = 1 píxel de pantalla. **Lienzo ×2**: dibujas a la mitad y el juego lo escala ×2 (píxel más grueso, menos trabajo).
> Elige **una sola escala** para todo el juego, para que todos los sprites tengan el mismo grosor de píxel.

---

## 0. Reglas generales para los dibujos

- **Formato:** PNG con fondo transparente, sin antialiasing ni bordes difuminados.
- **Orientación:** todo lo que gira con el personaje (armas, flecha, cuchilla) se dibuja **apuntando hacia arriba** (norte); el juego lo rota.
- **Centro:** el centro del lienzo = centro del objeto (el punto de su hitbox). Usa lienzos de medida **par**.
- **Hitbox:** la colisión no cambia con el dibujo. El sprite debe **ocupar aproximadamente su hitbox** (círculo o cuadrado indicado), si no se verá que choca "en el aire" o que lo atraviesa.
- **Margen:** lo que sobresale (orejas, patas, brillo) puede salirse un poco del círculo; las medidas de lienzo ya lo incluyen.

---

## 1. Personajes y criaturas

| Objeto | Hitbox (código) | Tamaño en juego | Lienzo ×1 | Lienzo ×2 | Notas |
|---|---|---|---|---|---|
| Personaje (jugador) | círculo radio 20 | Ø 40 | **40 × 40** | 20 × 20 | Gira hacia donde se mueve. Hoy el cuerpo se tiñe con el color elegido en la creación: si quieres conservarlo, dibuja el cuerpo en **gris/blanco** y el juego lo colorea. Los ojos pueden seguir dibujándose por código. |
| Personaje invisible (Paso 0) | — | Ø 40 | 40 × 40 | 20 × 20 | Opcional: silueta. Si no, el juego aplica transparencia al sprite normal. |
| Maniquí de pruebas | círculo radio 18 | Ø 36 | **36 × 36** | 18 × 18 | Lleva Espada Larga (sprite aparte). |
| Conejo (invocación) | círculo radio 8 | Ø 16 (+orejas) | **16 × 20** | 8 × 10 | Orejas hacia arriba fuera del círculo. Variante "modo combate" con ojos brillantes. |
| Lobo (invocación) | círculo radio 11 | Ø 22 (+orejas) | **24 × 28** | 12 × 14 | Orejas sobresalen ~4 px arriba. Variante modo combate. |
| Araña (Sombra Araña) | círculo radio 5 | Ø 10 cuerpo, patas hasta Ø 22 | **22 × 22** | 11 × 11 | Variante modo combate (ojos rojos más vivos). |
| Conejo salvaje (fauna) | círculo radio 7 | Ø 14 | **14 × 14** | 7 × 7 | Orejas largas y cola blanca fuera del círculo; gris/café. |
| Venado (fauna) | círculo radio 12 | Ø 24 | **24 × 24** | 12 × 12 | Cuerpo con patas, cuello y cabeza; variante con cornamenta. |
| Jabalí (fauna) | círculo radio 14 | Ø 28 | **28 × 28** | 14 × 14 | Con colmillo; variante con ojos rojos (rabia). |
| Zorro (fauna) | círculo radio 9 | Ø 18 | **18 × 18** | 9 × 9 | Orejas puntiagudas, hocico y cola de punta blanca fuera del círculo. |
| Lobo salvaje (fauna) | círculo radio 10 | Ø 20 | **20 × 20** | 10 × 10 | Orejas y cola fuera del círculo. |
| Lobo alfa (fauna) | círculo radio 12 | Ø 24 | **24 × 24** | 12 × 12 | Más oscuro, ojos amarillos y marca sobre la cabeza. |
| Oso (fauna) | círculo radio 16 | Ø 32 | **32 × 32** | 16 × 16 | Orejas redondas y hocico; variante con ojos rojos (ataque). |
| Cocodrilo (fauna) | círculo radio 13 | Ø 26 | **26 × 26** | 13 × 13 | Variante sumergida: solo sombra y ojos sobre el agua. |
| Orbe de la cueva del oso | círculo radio 9 | Ø 18 | **18 × 18** | 9 × 9 | Se recoge al entrar en la cueva de un oso muerto. |

La fauna ambiental (mariposas, luciérnagas, pájaros, peces y ranas) no tiene hitbox y hoy se dibuja por código; sus medidas se fijarán cuando se haga su pixel art. Detalle de la fauna en `Fauna.md`. Las medidas de la fauna son la hitbox (cuerpo); orejas, colas y patas pueden sobresalir del lienzo indicado.

---

## 2. Armas (dibujar en vertical, punta hacia arriba)

El largo depende del tamaño del personaje: `largo = max(24, radio × 1.35) × factor`. Con tamaño 1 (radio 20) la base es 27 px.

| Arma | Largo en juego | Ancho aprox. | Lienzo ×1 | Lienzo ×2 | Notas |
|---|---|---|---|---|---|
| Espada Ligera | 32 | 4–6 | **8 × 32** | 4 × 16 | Empuñadura en el extremo de abajo (¼ del largo). |
| Espada Larga | 48 | 5–7 | **8 × 48** | 4 × 24 | También la usa el maniquí. |
| Mandoble | 72 | 6–8 | **10 × 72** | 5 × 36 | |
| Dagas Simples (×2) | 22 | 4–5 | **6 × 22** | 3 × 11 | Un sprite; el juego lo pone en ambos flancos (espejo). |
| Escudo | banda curva de 120° (radio 27 al centro del personaje, grosor 6) | 52 de cuerda | **52 × 18** | 26 × 9 | Ya no es un escudo alargado: es una banda curva delante del personaje que ocupa justo su arco de bloqueo, con el umbo en el centro del frente. Dibujarla con la curva hacia arriba (hacia donde mira). |
| Arco | 36 de ancho | 10 de curva | **36 × 12** | 18 × 6 | Dibujar el arco **sin cuerda** (la cuerda se tensa por código según la carga). Va delante del personaje, perpendicular a la mirada. |
| Versión nivel máximo (todas) | — | — | igual | igual | Opcional: variante dorada. Si no, el juego tiñe de dorado. |

---

## 3. Proyectiles y efectos de ataque

| Objeto | Tamaño en juego | Lienzo ×1 | Lienzo ×2 | Notas |
|---|---|---|---|---|
| Disparo Veloz (esfera de energía) | Ø 16 (radio 6 + brillo 2) | **16 × 16** | 8 × 8 | |
| Carga de Fuego, sin carga | Ø 16 | **16 × 16** | 8 × 8 | El radio crece con la carga: |
| Carga de Fuego, 1 s | Ø 20 | **20 × 20** | 10 × 10 | radio 8 |
| Carga de Fuego, 2 s | Ø 26 | **26 × 26** | 13 × 13 | radio 11 |
| Carga de Fuego, 3 s | Ø 32 | **32 × 32** | 16 × 16 | radio 14 |
| Carga de Fuego, 4 s | Ø 38 | **38 × 38** | 19 × 19 | radio 17 |
| Carga de Fuego, 5 s | Ø 48 | **48 × 48** | 24 × 24 | radio 22. Alternativa: un solo sprite de 48 × 48 que el juego reduce (pierde nitidez). |
| Flecha del Arco (en vuelo) | 20 de largo, 6 de ancho | **6 × 20** | 3 × 10 | Punta hacia arriba. Aspecto de energía (cian). |
| Flecha clavada | 20 × 6 | **6 × 20** | 3 × 10 | Opcional: versión apagada (si no, se oscurece por código). |
| Cuchilla de Cortar | 32 de largo, muy fina | **4 × 32** | 2 × 16 | Negra con contorno rojo, vertical. |
| Telaraña (Sombra Araña) | Ø 64 (1.6 × radio del personaje) | **64 × 64** | 32 × 32 | En el suelo, debajo de todo. |

---

## 4. Auras y estados (encima o alrededor del personaje)

| Objeto | Tamaño en juego | Lienzo ×1 | Lienzo ×2 | Notas |
|---|---|---|---|---|
| Aura Eléctrica | Ø 200 (radio 100) | **200 × 200** | 100 × 100 | Semitransparente; ideal 2–4 fotogramas de animación. |
| Reforzamiento Mágico (campo) | Ø 44 (1.1 × radio) | **44 × 44** | 22 × 22 | Solo contorno azul celeste. |
| Regeneración Inversa (contorno) | Ø 44 | **44 × 44** | 22 × 22 | Igual que el Reforzamiento, en rosa. |
| Anillos interiores Destello / Burst / fatiga | dentro del Ø 40 | 40 × 40 | 20 × 20 | Hoy son anillos por código; pueden quedarse así. |
| Quemadura en enemigo (anillo naranja) | Ø 44 sobre el maniquí | 44 × 44 | 22 × 22 | Opcional. |
| Inmovilizado (anillo gris azulado) | Ø 48 sobre el maniquí | 48 × 48 | 24 × 24 | Opcional. |
| Onda Sonora | anillos de radio 0 → 200–400 | — | — | **Mejor por código** (crece de forma continua). |

---

## 5. Terreno y vegetación

> Medidas a escala **×1** (la del personaje de 40 × 40), sacadas del código y de `mapas/principal.json` el 04/12/2026.
> Ya está en el juego el **campo** (`assets/sprites/suelo/`), que por ahora cubre todo el mapa. El resto aún no está conectado: los tamaños fijos de árboles, rocas y arbustos son la propuesta para dibujarlos sin deformar píxeles.

### 5.1 Suelos (texturas repetibles, sin costuras, sin transparencia)

| Suelo | Lienzo | Parte del mapa | Color base sugerido | Aspecto |
|---|---|---|---|---|
| Campo (suelo normal) | **64 × 64** | ~66 % | `#7D9A55` | Hierba corta con algo de tierra |
| Bosque | **64 × 64** | ~18 % | `#5F7F4A` | Hierba oscura, hojas y raíces |
| Pradera | **64 × 64** | ~13 % | `#93BF5A` | Hierba viva y lisa (las flores van aparte) |
| Pastizal | **64 × 64** | ~2 % | `#C9B458` | Hierba seca y dorada |
| Montaña | **64 × 64** | Gran Montaña Antigua (A4-A7) | `#9A9488` | Tierra gris y piedrecitas |
| Camino | **64 × 64** | Jardín de la casa | `#B79B6C` | Tierra pisada |
| Piso de la casa | **64 × 64** | Casa del inicio | `#A87B50` | Tablas de madera |

- Color base no más oscuro que el del bosque: el personaje es casi negro y se perdería.
- Las uniones entre suelos las hará el código: no hay que dibujar bordes ni esquinas.
- Opcional: 1 o 2 variantes de cada suelo para que no se note la repetición.

### 5.2 Lagos (la forma la recorta el código)

| Objeto | Lienzo | Color base sugerido | Notas |
|---|---|---|---|
| Agua normal | **64 × 64** | `#3E8ED6` | Repetible. Opcional: 2-4 fotogramas |
| Agua profunda | **64 × 64** | `#2A5FA0` | Repetible. Es peligrosa: debe distinguirse bien |
| Orilla | **64 × 64** | `#D9C48A` | Repetible, arena o barro |
| Nenúfar | **20 × 20** | | Con y sin flor |
| Juncos | **16 × 20** | | |

### 5.3 Árboles (dos capas con el mismo lienzo: tronco y copa)

La copa va encima del personaje y se vuelve transparente al pasar debajo; por eso va en un PNG aparte. Vista frontal como el personaje, con la base del tronco abajo y en el centro.

| Árbol | Pequeño | Grande | Capas |
|---|---|---|---|
| Frondoso | **80 × 112** | **112 × 144** | Tronco + copa |
| Pino | **80 × 112** | **112 × 144** | Tronco + copa |
| Seco | **80 × 112** | **112 × 144** | Una sola |

Ancho del tronco: 16 px el pequeño y 24 px el grande (es la parte que choca).

### 5.4 Rocas (la colisión es cuadrada: llenar casi todo el lienzo)

| Roca | Lienzo | Notas |
|---|---|---|
| Pequeñas | **24 × 24**, **32 × 32**, **40 × 40** | |
| Grandes | **80 × 80**, **112 × 112** | |
| Gigantes y cuevas (150-300) | textura **64 × 64** | Repetible; el contorno lo hace el código |
| Piedras de montaña (40-494) | textura **64 × 64** | Gris azulada: son indestructibles |
| Entrada de cueva | **24 × 24** | Hueco oscuro |

### 5.5 Arbustos, hierba y flores

| Objeto | Lienzo | Notas |
|---|---|---|
| Arbusto | **64 × 64**, **96 × 96**, **144 × 144** | Los 3 tipos se ven iguales a propósito: un dibujo por tamaño |
| Brote de frutal | **24 × 24** | |
| Orbe de fruta | **8 × 8** | |
| Hierba normal | **24 × 24** | 2-3 variantes |
| Hierba alta (pastizal) | **32 × 48** | 2-3 variantes |
| Flor | **12 × 16** | Hasta 5 colores |

### 5.6 Objetos del mapa

| Objeto | Lienzo |
|---|---|
| Madriguera | **40 × 40** |
| Cofre | **20 × 20** |
| Cabaña goblin | **60 × 60** |
| Tumba | **32 × 36** |
| Puerta norte / sur | **180 × 70** |
| Puerta este / oeste | **70 × 180** |

---

## 6. Interfaz (opcional)

| Objeto | Lienzo ×1 | Notas |
|---|---|---|
| Icono de habilidad (panel derecho y creación) | **32 × 32** | Uno por habilidad (14). Hoy las tarjetas no tienen icono. |
| Icono de arma (panel izquierdo y creación) | **32 × 32** | Uno por arma (6). |
| Icono pequeño de estado (agua, oculto, invisible…) | **16 × 16** | Para la barra inferior. |

---

## 7. Animación (opcional, por prioridad)

| Objeto | Fotogramas sugeridos | Para qué |
|---|---|---|
| Carga de Fuego | 2–3 | Llama parpadeando |
| Aura Eléctrica | 3–4 | Chispas |
| Lobo / conejo / araña | 2 (caminar) | Movimiento |
| Personaje | 1–2 | Reposo / andar |
| Disparo Veloz, flecha | 1–2 | Brillo |

Cada fotograma va en un PNG aparte o en una tira horizontal (todos del mismo tamaño).
