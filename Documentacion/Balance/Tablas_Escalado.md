# LEVEL_UP — Tablas de escalado por nivel

> Valores generados a partir del código actual (`herramientas.py` y `habilidades.py`).
> Los daños de ejemplo usan la fuerza inicial del personaje (2); el daño real escala con la fuerza actual.

---

## 1. Herramientas (armas)

Se sacan o guardan con **[1]**. Nivel máximo **10** (**5** las épicas). Cada mejora cuesta **1 punto** (**2** las especiales: Dagas Simples, Martillo de guerra, Lanza, Báculo y Arco Élfico; **3** las épicas: Hacha de batalla, Ballesta, Dagas del tirano y Orbe mágico) y repara toda la durabilidad. La velocidad indica el modificador mientras el arma está desenfundada (negativo = debuff, positivo = buff).

**Cadencia** (golpes por segundo con [Espacio]): la del arma por nivel **más** el bonus de cadencia del personaje (+0.1 por punto de mejora). El tiempo entre golpes es 1 / cadencia; la tabla muestra el del arma sola (bonus 0). **Empuje**: puntos de empuje fijos que aplica cada golpe al enemigo.

### 1.1 Espada Ligera

Arma equilibrada: daño moderado y poca penalización de velocidad.

| Nivel | Daño (× Fuerza) | Daño con Fuerza 2 | Velocidad | Durabilidad máx. | Cadencia (golpes/s) | Tiempo entre golpes | Empuje |
|---|---|---|---|---|---|---|---|
| 1 | ×2.2 | 4.4 | -17 % | 220 | 1.475 | 0.68 s | 8 |
| 2 | ×2.289 | 4.58 | -15.7 % | 229 | 1.508 | 0.66 s | 8 |
| 3 | ×2.378 | 4.76 | -14.3 % | 238 | 1.542 | 0.65 s | 8 |
| 4 | ×2.467 | 4.93 | -13 % | 247 | 1.575 | 0.63 s | 8 |
| 5 | ×2.556 | 5.11 | -11.7 % | 256 | 1.608 | 0.62 s | 8 |
| 6 | ×2.644 | 5.29 | -10.3 % | 264 | 1.642 | 0.61 s | 8 |
| 7 | ×2.733 | 5.47 | -9 % | 273 | 1.675 | 0.6 s | 8 |
| 8 | ×2.822 | 5.64 | -7.7 % | 282 | 1.708 | 0.59 s | 8 |
| 9 | ×2.911 | 5.82 | -6.3 % | 291 | 1.742 | 0.57 s | 8 |
| 10 | ×3 | 6 | -5 % | 300 | 1.775 | 0.56 s | 8 |

### 1.2 Espada Larga

Más larga y potente que la ligera, a cambio de más lentitud.

| Nivel | Daño (× Fuerza) | Daño con Fuerza 2 | Velocidad | Durabilidad máx. | Cadencia (golpes/s) | Tiempo entre golpes | Empuje |
|---|---|---|---|---|---|---|---|
| 1 | ×3.4 | 6.8 | -34 % | 190 | 1.06 | 0.94 s | 12 |
| 2 | ×3.578 | 7.16 | -31.3 % | 194 | 1.087 | 0.92 s | 12 |
| 3 | ×3.756 | 7.51 | -28.7 % | 199 | 1.113 | 0.9 s | 12 |
| 4 | ×3.933 | 7.87 | -26 % | 203 | 1.14 | 0.88 s | 12 |
| 5 | ×4.111 | 8.22 | -23.3 % | 208 | 1.167 | 0.86 s | 12 |
| 6 | ×4.289 | 8.58 | -20.7 % | 212 | 1.193 | 0.84 s | 12 |
| 7 | ×4.467 | 8.93 | -18 % | 217 | 1.22 | 0.82 s | 12 |
| 8 | ×4.644 | 9.29 | -15.3 % | 221 | 1.247 | 0.8 s | 12 |
| 9 | ×4.822 | 9.64 | -12.7 % | 226 | 1.273 | 0.79 s | 12 |
| 10 | ×5 | 10 | -10 % | 230 | 1.3 | 0.77 s | 12 |

### 1.3 Mandoble

Arma pesada: el mayor daño del juego con una fuerte penalización de velocidad.

| Nivel | Daño (× Fuerza) | Daño con Fuerza 2 | Velocidad | Durabilidad máx. | Cadencia (golpes/s) | Tiempo entre golpes | Empuje |
|---|---|---|---|---|---|---|---|
| 1 | ×6.6 | 13.2 | -70 % | 148 | 0.64 | 1.56 s | 20 |
| 2 | ×6.867 | 13.73 | -65.6 % | 152 | 0.658 | 1.52 s | 20 |
| 3 | ×7.133 | 14.27 | -61.1 % | 155 | 0.676 | 1.48 s | 20 |
| 4 | ×7.4 | 14.8 | -56.7 % | 159 | 0.693 | 1.44 s | 20 |
| 5 | ×7.667 | 15.33 | -52.2 % | 162 | 0.711 | 1.41 s | 20 |
| 6 | ×7.933 | 15.87 | -47.8 % | 166 | 0.729 | 1.37 s | 20 |
| 7 | ×8.2 | 16.4 | -43.3 % | 169 | 0.747 | 1.34 s | 20 |
| 8 | ×8.467 | 16.93 | -38.9 % | 173 | 0.764 | 1.31 s | 20 |
| 9 | ×8.733 | 17.47 | -34.4 % | 176 | 0.782 | 1.28 s | 20 |
| 10 | ×9 | 18 | -30 % | 180 | 0.8 | 1.25 s | 20 |

### 1.4 Dagas Simples

Dos dagas pequeñas, una por flanco, que comparten durabilidad. A nivel máximo dan un buff de velocidad.

| Nivel | Daño (× Fuerza) | Daño con Fuerza 2 | Velocidad | Durabilidad máx. | Cadencia (golpes/s) | Tiempo entre golpes | Empuje |
|---|---|---|---|---|---|---|---|
| 1 | ×1.5 | 3 | -20 % | 150 | 2.125 | 0.47 s | 4 |
| 2 | ×1.611 | 3.22 | -16.7 % | 178 | 2.181 | 0.46 s | 4 |
| 3 | ×1.722 | 3.44 | -13.3 % | 206 | 2.236 | 0.45 s | 4 |
| 4 | ×1.833 | 3.67 | -10 % | 233 | 2.292 | 0.44 s | 4 |
| 5 | ×1.944 | 3.89 | -6.7 % | 261 | 2.347 | 0.43 s | 4 |
| 6 | ×2.056 | 4.11 | -3.3 % | 289 | 2.403 | 0.42 s | 4 |
| 7 | ×2.167 | 4.33 | +0 % | 317 | 2.458 | 0.41 s | 4 |
| 8 | ×2.278 | 4.56 | +3.3 % | 344 | 2.514 | 0.4 s | 4 |
| 9 | ×2.389 | 4.78 | +6.7 % | 372 | 2.569 | 0.39 s | 4 |
| 10 | ×2.5 | 5 | +10 % | 400 | 2.625 | 0.38 s | 4 |

### 1.5 Escudo

No inflige daño, protege. **Desenfundado** ([1]) bloquea **por completo** los ataques que llegan por su **arco frontal de 120°** (60° a cada lado de hacia donde mira el portador): golpes de arma, proyectiles y mordidas, físicos o mágicos. Se dibuja como una banda curva que ocupa exactamente ese arco. El portador no recibe daño ni efectos; el escudo pierde de durabilidad el **daño bloqueado menos su reducción** y empuja al portador 2 puntos. No bloquea la Onda Sonora, el Aura Eléctrica, el terreno, el autodaño ni los efectos ya aplicados. Cada bloqueo **repele al atacante con 40 puntos de empuje** (más que cualquier arma; el mayor es el Arco con 25). Contra una espada funciona como un choque: el golpe no hace daño y el arma atacante pierde 1 de durabilidad.

**Pasiva:** mientras sea la herramienta del personaje y **no esté roto** (enfundado o no), sube los **máximos** de escudo físico y mágico un porcentaje de su base (con 0 de escudo sigue en 0).

| Nivel | Velocidad (desenfundado) | Durabilidad máx. | Reducción del desgaste | Durabilidad gastada por 100 de daño | Bonus a los escudos |
|---|---|---|---|---|---|
| 1 | -34 % | 100 | 20 % | 80 | +15 % |
| 2 | -31.3 % | 122 | 25.56 % | 74.44 | +16.67 % |
| 3 | -28.7 % | 144 | 31.11 % | 68.89 | +18.33 % |
| 4 | -26 % | 167 | 36.67 % | 63.33 | +20 % |
| 5 | -23.3 % | 189 | 42.22 % | 57.78 | +21.67 % |
| 6 | -20.7 % | 211 | 47.78 % | 52.22 | +23.33 % |
| 7 | -18 % | 233 | 53.33 % | 46.67 | +25 % |
| 8 | -15.3 % | 256 | 58.89 % | 41.11 | +26.67 % |
| 9 | -12.7 % | 278 | 64.44 % | 35.56 | +28.33 % |
| 10 | -10 % | 300 | 70 % | 30 | +30 % |

### 1.6 Arco

Arma de **daño físico** a distancia: no golpea cuerpo a cuerpo. Mantener **[Espacio]** carga la flecha y soltar la dispara; cuentan los segundos completos de carga (menos de 1 s no dispara; desde 5 s se queda al 100 %). Mientras carga, **−10 %** de velocidad extra. La flecha se detiene en el primer enemigo (empuje **25**, gasta 1 de durabilidad si hace daño), las rocas la bloquean y atraviesa los arbustos; si no choca, queda clavada 3 s al final del alcance. Flechas en **lotes de 10** comprados con energía ([R]); lo que no cabe en el carcaj se pierde.

| Nivel | Daño (× Fuerza) | Daño con Fuerza 2 (carga 5 s) | Velocidad | Durabilidad máx. | Carcaj | Lote de 10 flechas | Empuje |
|---|---|---|---|---|---|---|---|
| 1 | ×5 | 10 | -15 % | 100 | 10 | 10 En. | 25 |
| 2 | ×5.556 | 11.11 | -13.7 % | 106 | 12 | 12 En. | 25 |
| 3 | ×6.111 | 12.22 | -12.3 % | 111 | 14 | 14 En. | 25 |
| 4 | ×6.667 | 13.33 | -11 % | 117 | 17 | 17 En. | 25 |
| 5 | ×7.222 | 14.44 | -9.7 % | 122 | 19 | 19 En. | 25 |
| 6 | ×7.778 | 15.56 | -8.3 % | 128 | 21 | 21 En. | 25 |
| 7 | ×8.333 | 16.67 | -7 % | 133 | 23 | 23 En. | 25 |
| 8 | ×8.889 | 17.78 | -5.7 % | 139 | 26 | 26 En. | 25 |
| 9 | ×9.444 | 18.89 | -4.3 % | 144 | 28 | 28 En. | 25 |
| 10 | ×10 | 20 | -3 % | 150 | 30 | 30 En. | 25 |

**Escalado por segundo de carga** (igual en todos los niveles):

| Carga | Alcance | Daño (% del daño del arma) | Daño con Fuerza 2, nivel 1 |
|---|---|---|---|
| < 1 s | — | no dispara | — |
| 1 s | 100 | 20 % | 2 |
| 2 s | 150 | 40 % | 4 |
| 3 s | 200 | 60 % | 6 |
| 4 s | 250 | 80 % | 8 |
| 5 s o más | 300 | 100 % | 10 |

### 1.7 Martillo de guerra

Especial. Golpea de frente y suelta una onda de 70 px desde donde cae: 50 % del daño a los que no golpeó y 6 de empuje a todos.

| Nivel | Daño (× Fuerza) | Daño con Fuerza 2 | Velocidad | Durabilidad máx. | Cadencia (golpes/s) | Tiempo entre golpes | Empuje (puntos) |
|---|---|---|---|---|---|---|---|
| 1 | ×4 | 8 | -60 % | 150 | 1 | 1 s | 0 |
| 2 | ×4.444 | 8.89 | -55.6 % | 156 | 1.111 | 0.9 s | 0 |
| 3 | ×4.889 | 9.78 | -51.1 % | 161 | 1.222 | 0.82 s | 0 |
| 4 | ×5.333 | 10.67 | -46.7 % | 167 | 1.333 | 0.75 s | 0 |
| 5 | ×5.778 | 11.56 | -42.2 % | 172 | 1.444 | 0.69 s | 0 |
| 6 | ×6.222 | 12.44 | -37.8 % | 178 | 1.556 | 0.64 s | 0 |
| 7 | ×6.667 | 13.33 | -33.3 % | 183 | 1.667 | 0.6 s | 0 |
| 8 | ×7.111 | 14.22 | -28.9 % | 189 | 1.778 | 0.56 s | 0 |
| 9 | ×7.556 | 15.11 | -24.4 % | 194 | 1.889 | 0.53 s | 0 |
| 10 | ×8 | 16 | -20 % | 200 | 2 | 0.5 s | 0 |

### 1.8 Lanza

Especial. Estocada hacia delante con el doble de alcance que el Mandoble.

| Nivel | Daño (× Fuerza) | Daño con Fuerza 2 | Velocidad | Durabilidad máx. | Cadencia (golpes/s) | Tiempo entre golpes | Empuje (puntos) |
|---|---|---|---|---|---|---|---|
| 1 | ×4 | 8 | -30 % | 200 | 1.4 | 0.71 s | 4 |
| 2 | ×4.333 | 8.67 | -27.2 % | 206 | 1.467 | 0.68 s | 4 |
| 3 | ×4.667 | 9.33 | -24.4 % | 211 | 1.533 | 0.65 s | 4 |
| 4 | ×5 | 10 | -21.7 % | 217 | 1.6 | 0.62 s | 4 |
| 5 | ×5.333 | 10.67 | -18.9 % | 222 | 1.667 | 0.6 s | 4 |
| 6 | ×5.667 | 11.33 | -16.1 % | 228 | 1.733 | 0.58 s | 4 |
| 7 | ×6 | 12 | -13.3 % | 233 | 1.8 | 0.56 s | 4 |
| 8 | ×6.333 | 12.67 | -10.6 % | 239 | 1.867 | 0.54 s | 4 |
| 9 | ×6.667 | 13.33 | -7.8 % | 244 | 1.933 | 0.52 s | 4 |
| 10 | ×7 | 14 | -5 % | 250 | 2 | 0.5 s | 4 |

### 1.9 Báculo

Especial. No golpea. En la mano, aumenta el daño mágico. Pierde 1 de durabilidad por cada habilidad de daño mágico lanzada.

| Nivel | Daño mágico | Velocidad | Durabilidad máx. |
|---|---|---|---|
| 1 | +10 % | -20 % | 50 |
| 2 | +18.9 % | -18.3 % | 58 |
| 3 | +27.8 % | -16.7 % | 66 |
| 4 | +36.7 % | -15 % | 73 |
| 5 | +45.6 % | -13.3 % | 81 |
| 6 | +54.4 % | -11.7 % | 89 |
| 7 | +63.3 % | -10 % | 97 |
| 8 | +72.2 % | -8.3 % | 104 |
| 9 | +81.1 % | -6.7 % | 112 |
| 10 | +90 % | -5 % | 120 |

### 1.10 Arco Élfico

Especial. Como el Arco (misma carga y alcance), con flechas infinitas y una mira de puntos rojos.

| Nivel | Daño (× Fuerza) | Daño con Fuerza 2 (carga 5 s) | Velocidad | Durabilidad máx. | Empuje |
|---|---|---|---|---|---|
| 1 | ×10 | 20 | -20 % | 150 | 30 |
| 2 | ×11.111 | 22.22 | -16.7 % | 156 | 30 |
| 3 | ×12.222 | 24.44 | -13.3 % | 161 | 30 |
| 4 | ×13.333 | 26.67 | -10 % | 167 | 30 |
| 5 | ×14.444 | 28.89 | -6.7 % | 172 | 30 |
| 6 | ×15.556 | 31.11 | -3.3 % | 178 | 30 |
| 7 | ×16.667 | 33.33 | +0 % | 183 | 30 |
| 8 | ×17.778 | 35.56 | +3.3 % | 189 | 30 |
| 9 | ×18.889 | 37.78 | +6.7 % | 194 | 30 |
| 10 | ×20 | 40 | +10 % | 200 | 30 |

### 1.11 Hacha de batalla

Épica. Manteniendo [Espacio] gira alrededor del personaje y golpea a cada enemigo una vez por vuelta. Empieza al 40 % de su cadencia y gana un 20 % por segundo: en 3 s da tantas vueltas por segundo como indica la cadencia.

| Nivel | Daño (× Fuerza) | Daño con Fuerza 2 | Velocidad | Durabilidad máx. | Cadencia | Empuje |
|---|---|---|---|---|---|---|
| 1 | ×10 | 20 | -50 % | 200 | 1.5 | 10 |
| 2 | ×12.5 | 25 | -40 % | 225 | 1.75 | 10 |
| 3 | ×15 | 30 | -30 % | 250 | 2 | 10 |
| 4 | ×17.5 | 35 | -20 % | 275 | 2.25 | 10 |
| 5 | ×20 | 40 | -10 % | 300 | 2.5 | 10 |

### 1.12 Ballesta

Épica. Sin carga: cada pulsación de [Espacio] dispara a 300 px con todo el daño, con 0.4 s como mínimo entre disparos. Mira de puntos rojos.

| Nivel | Daño (× Fuerza) | Daño con Fuerza 2 | Velocidad | Durabilidad máx. | Flechas | Energía por llenar el carcaj | Empuje |
|---|---|---|---|---|---|---|---|
| 1 | ×4 | 8 | -10 % | 300 | 50 | 10 | 20 |
| 2 | ×5 | 10 | -2.5 % | 350 | 62 | 15 | 20 |
| 3 | ×6 | 12 | +5 % | 400 | 75 | 20 | 20 |
| 4 | ×7 | 14 | +12.5 % | 450 | 88 | 25 | 20 |
| 5 | ×8 | 16 | +20 % | 500 | 100 | 30 | 20 |

### 1.13 Dagas del tirano

Épica. Furia: +1 por segundo atacando (aciertes o no) y −1 sin atacar. Al llegar a 100, durante 10 s: +10 % de vida máxima, velocidad y daño del arma. Después, 20 s de recarga.

| Nivel | Daño (× Fuerza) | Daño con Fuerza 2 | Velocidad | Durabilidad máx. | Cadencia | Empuje |
|---|---|---|---|---|---|---|
| 1 | ×3 | 6 | -10 % | 300 | 3 | 10 |
| 2 | ×3.75 | 7.5 | 0 % | 375 | 3.5 | 10 |
| 3 | ×4.5 | 9 | +10 % | 450 | 4 | 10 |
| 4 | ×5.25 | 10.5 | +20 % | 525 | 4.5 | 10 |
| 5 | ×6 | 12 | +30 % | 600 | 5 | 10 |

### 1.14 Orbe mágico

Épica. Como el Báculo y, en la mano, +20 de energía máxima y +2 de energía por segundo.

| Nivel | Daño mágico | Velocidad | Durabilidad máx. |
|---|---|---|---|
| 1 | +30 % | -15 % | 70 |
| 2 | +60 % | -11.2 % | 90 |
| 3 | +90 % | -7.5 % | 110 |
| 4 | +120 % | -3.8 % | 130 |
| 5 | +150 % | 0 % | 150 |

---

## 2. Habilidades

Se equipan en **[2] [3] [4]**. Nivel máximo **20**. Cada mejora cuesta **1 punto**. Lanzar una habilidad con otra activa cuesta además un **+5 % de la energía actual** (combo).

### 2.1 Destello

Buff de velocidad temporal. Al terminar deja una fatiga (debuff de velocidad) durante la recarga.

| Nivel | Buff velocidad | Duración | Recarga | Fatiga (debuff) | Coste En. |
|---|---|---|---|---|---|
| 1 | +52 % | 10 s | 5 s | -20 % | 10 |
| 2 | +54 % | 10 s | 5 s | -20 % | 10 |
| 3 | +56 % | 10 s | 5 s | -20 % | 15 |
| 4 | +58 % | 10 s | 5 s | -20 % | 15 |
| 5 | +60 % | 12 s | 4 s | -15 % | 15 |
| 6 | +62 % | 12 s | 4 s | -15 % | 20 |
| 7 | +64 % | 12 s | 4 s | -15 % | 20 |
| 8 | +66 % | 12 s | 4 s | -15 % | 20 |
| 9 | +68 % | 12 s | 4 s | -15 % | 25 |
| 10 | +70 % | 14 s | 3 s | -10 % | 25 |
| 11 | +72 % | 14 s | 3 s | -10 % | 25 |
| 12 | +74 % | 14 s | 3 s | -10 % | 30 |
| 13 | +76 % | 14 s | 3 s | -10 % | 30 |
| 14 | +78 % | 14 s | 3 s | -10 % | 30 |
| 15 | +80 % | 16 s | 2 s | -5 % | 35 |
| 16 | +82 % | 16 s | 2 s | -5 % | 35 |
| 17 | +84 % | 16 s | 2 s | -5 % | 35 |
| 18 | +86 % | 16 s | 2 s | -5 % | 40 |
| 19 | +88 % | 16 s | 2 s | -5 % | 40 |
| 20 | +90 % | 18 s | 1 s | 0 % | 40 |
| 21 | +100 % | 19.2 s | 1 s | 0 % | 42 |
| 22 | +110 % | 20.4 s | 1 s | 0 % | 44 |
| 23 | +120 % | 21.6 s | 1 s | 0 % | 46 |
| 24 | +130 % | 22.8 s | 1 s | 0 % | 48 |
| 25 | +140 % | 24 s | 1 s | 0 % | 50 |
| 26 | +150 % | 25.2 s | 1 s | 0 % | 52 |
| 27 | +160 % | 26.4 s | 1 s | 0 % | 54 |
| 28 | +170 % | 27.6 s | 1 s | 0 % | 56 |
| 29 | +180 % | 28.8 s | 1 s | 0 % | 58 |
| 30 | +200 % | 30 s | 1 s | 0 % | 60 |

**Niveles 21 – 30: Relámpago** (versión potenciada, sale en el Gacha mejorado; solo se usa con Destello en el nivel 20 y cada nivel cuesta **2 puntos**). Buff **+10 % por nivel** (nv29 +180 %) y **salto a +200 % en el nivel 30**; duración y coste lineales de 18 s / 40 En. a 30 s / 60 En. Mientras está activo lleva un **aura eléctrica de 70 px** que hace **5 de daño mágico cada 0.5 s** a cada enemigo dentro y **0.5 de daño mágico por segundo** al portador.

### 2.2 Burst de Fuerza

Buff de fuerza temporal; potencia el golpe del arma (el daño sigue siendo físico).

| Nivel | Buff fuerza | Duración | Recarga | Coste En. |
|---|---|---|---|---|
| 1 | +21 % | 6 s | 12 s | 15 |
| 2 | +22 % | 6 s | 12 s | 15 |
| 3 | +23 % | 6 s | 12 s | 15 |
| 4 | +24 % | 6 s | 12 s | 15 |
| 5 | +25 % | 7 s | 11 s | 20 |
| 6 | +26 % | 7 s | 11 s | 20 |
| 7 | +27 % | 7 s | 11 s | 20 |
| 8 | +28 % | 7 s | 11 s | 20 |
| 9 | +29 % | 7 s | 11 s | 20 |
| 10 | +30 % | 8 s | 10 s | 25 |
| 11 | +31 % | 8 s | 10 s | 25 |
| 12 | +32 % | 8 s | 10 s | 25 |
| 13 | +33 % | 8 s | 10 s | 25 |
| 14 | +34 % | 8 s | 10 s | 25 |
| 15 | +35 % | 9 s | 9 s | 30 |
| 16 | +36 % | 9 s | 9 s | 30 |
| 17 | +37 % | 9 s | 9 s | 30 |
| 18 | +38 % | 9 s | 9 s | 30 |
| 19 | +39 % | 9 s | 9 s | 30 |
| 20 | +40 % | 10 s | 8 s | 35 |
| 21 | +46 % | 11.5 s | 7.6 s | 39 |
| 22 | +52 % | 13 s | 7.2 s | 42 |
| 23 | +58 % | 14.5 s | 6.8 s | 46 |
| 24 | +64 % | 16 s | 6.4 s | 49 |
| 25 | +70 % | 17.5 s | 6 s | 53 |
| 26 | +76 % | 19 s | 5.6 s | 56 |
| 27 | +82 % | 20.5 s | 5.2 s | 60 |
| 28 | +88 % | 22 s | 4.8 s | 63 |
| 29 | +94 % | 23.5 s | 4.4 s | 67 |
| 30 | +100 % | 25 s | 4 s | 70 |

**Niveles 21 – 30: Fuerza Colosal** (versión potenciada, sale en el Gacha mejorado; solo se usa con Burst de Fuerza en el nivel 20 y cada nivel cuesta **2 puntos**). Todo lineal desde el nivel 20: fuerza **+40 % → +100 %**, duración **10 → 25 s**, recarga **8 → 4 s** y coste **35 → 70 En.** (redondeado). **Pasiva mientras está activa:** los golpes del arma y las flechas le quitan al escudo físico enemigo un **30 % más** de lo que absorbe (la vida recibe lo mismo).

### 2.3 Disparo Veloz

Esfera de energía recta (daño mágico) **muy rápida**: la velocidad del proyectil es su punto fuerte. Daño **fijo** (no depende del arma). Se destruye al chocar con rocas (también comprueba el trayecto de cada frame para no saltarse rocas pequeñas). **Ajuste del 24/11/2026 (nerf):** velocidad 14 → 35 (antes 40), daño 8 → 25 (antes 30) y recarga 4 → 2 s (antes 2 → 0.5 s), todo lineal; el coste no cambia.

| Nivel | Velocidad proyectil | Daño | Recarga | Coste En. |
|---|---|---|---|---|
| 1 | 14 | 8 | 4 s | 15 |
| 2 | 15.1 | 8.9 | 3.89 s | 15 |
| 3 | 16.2 | 9.8 | 3.79 s | 15 |
| 4 | 17.3 | 10.7 | 3.68 s | 15 |
| 5 | 18.4 | 11.6 | 3.58 s | 20 |
| 6 | 19.5 | 12.5 | 3.47 s | 20 |
| 7 | 20.6 | 13.4 | 3.37 s | 20 |
| 8 | 21.7 | 14.3 | 3.26 s | 20 |
| 9 | 22.8 | 15.2 | 3.16 s | 20 |
| 10 | 23.9 | 16.1 | 3.05 s | 25 |
| 11 | 25.1 | 16.9 | 2.95 s | 25 |
| 12 | 26.2 | 17.8 | 2.84 s | 25 |
| 13 | 27.3 | 18.7 | 2.74 s | 25 |
| 14 | 28.4 | 19.6 | 2.63 s | 25 |
| 15 | 29.5 | 20.5 | 2.53 s | 30 |
| 16 | 30.6 | 21.4 | 2.42 s | 30 |
| 17 | 31.7 | 22.3 | 2.32 s | 30 |
| 18 | 32.8 | 23.2 | 2.21 s | 30 |
| 19 | 33.9 | 24.1 | 2.11 s | 30 |
| 20 | 35 | 25 | 2 s | 35 |

**Niveles 21 – 30: Ráfaga Veloz** (versión potenciada, sale en el Gacha mejorado; solo se usa con Disparo Veloz en el nivel 20 y cada nivel cuesta **2 puntos**). Lanza una **ráfaga**: un disparo cada **0.5 s** hacia donde miras en ese momento, con un desvío al azar dentro de un **cono de 15°** (±7.5°). En el nivel 30, **2 de los 10 disparos (al azar) son rojos** y hacen 35. El coste se paga una vez por ráfaga y la recarga empieza tras el último disparo. Todo lo demás, lineal desde el nivel 20.

| Nivel | Disparos | Velocidad | Daño | Recarga | Coste En. |
|---|---|---|---|---|---|
| 21 | 2 | 36 | 25.5 | 1.85 s | 37 |
| 22 | 3 | 37 | 26 | 1.7 s | 38 |
| 23 | 4 | 38 | 26.5 | 1.55 s | 40 |
| 24 | 5 | 39 | 27 | 1.4 s | 41 |
| 25 | 6 | 40 | 27.5 | 1.25 s | 43 |
| 26 | 7 | 41 | 28 | 1.1 s | 44 |
| 27 | 8 | 42 | 28.5 | 0.95 s | 46 |
| 28 | 9 | 43 | 29 | 0.8 s | 47 |
| 29 | 10 | 44 | 29.5 | 0.65 s | 49 |
| 30 | 10 (2 rojos) | 45 | 30 (rojos 35) | 0.5 s | 50 |

### 2.4 Invocar Conejos

Invoca **5 conejos** (daño físico) detrás del personaje. No se puede reinvocar hasta que mueran todos. Con 2 o más vivos nacen floor(vivos/2) cada **10 s × (1 + vivos / 10)** (5 vivos: 15 s; 20 vivos: 30 s; 40 vivos: 50 s), hasta **50**: de 5 a 20 conejos en ~77 s y a 50 en ~3.5 min. Al morir todos hay **30 s de recarga**. Las estadísticas son por conejo.

| Nivel | Vida | Velocidad | Daño | Coste En. |
|---|---|---|---|---|
| 1 | 5 | 3 | 0.1 | 80 |
| 2 | 5 | 3.5 | 0.5 | 80 |
| 3 | 5 | 4 | 0.9 | 80 |
| 4 | 8 | 4.5 | 1.3 | 80 |
| 5 | 8 | 5 | 1.7 | 80 |
| 6 | 8 | 5.5 | 2.1 | 80 |
| 7 | 8 | 6 | 2.5 | 80 |
| 8 | 11 | 6.5 | 2.9 | 80 |
| 9 | 11 | 7 | 3.3 | 80 |
| 10 | 11 | 7.5 | 3.7 | 80 |
| 11 | 11 | 8 | 4.1 | 80 |
| 12 | 14 | 8.5 | 4.5 | 80 |
| 13 | 14 | 9 | 4.9 | 80 |
| 14 | 14 | 9.5 | 5.3 | 80 |
| 15 | 14 | 10 | 5.7 | 80 |
| 16 | 17 | 10.5 | 6.1 | 80 |
| 17 | 17 | 11 | 6.5 | 80 |
| 18 | 17 | 11.5 | 6.9 | 80 |
| 19 | 17 | 12 | 7.3 | 80 |
| 20 | 20 | 12.5 | 7.7 | 80 |

### 2.5 Carga de Fuego

Esfera de fuego (daño mágico). Pulsar = disparo rápido; mantener hasta 5 s = más daño, tamaño y quemadura. Al golpear aplica **quemadura** (1 de daño por segundo, ignora escudos) con una duración que depende de la carga. La **recarga** también depende de la carga: **8 s** sin carga hasta **15 s** a carga máxima.

**Energía en tiempo real:** al pulsar se cobra el coste base y cada segundo completo de carga cobra su parte. Si no hay energía para el siguiente segundo, la carga se detiene en el nivel ya pagado.

**Escalado por nivel de la habilidad:**

| Nivel | Daño base | Daño sin carga (x0.6) | Daño a carga máx. (x2.0) |
|---|---|---|---|
| 1 | 20 | 12 | 40 |
| 2 | 21 | 12.6 | 42 |
| 3 | 22 | 13.2 | 44 |
| 4 | 23 | 13.8 | 46 |
| 5 | 24 | 14.4 | 48 |
| 6 | 25 | 15 | 50 |
| 7 | 26 | 15.6 | 52 |
| 8 | 27 | 16.2 | 54 |
| 9 | 28 | 16.8 | 56 |
| 10 | 29 | 17.4 | 58 |
| 11 | 30 | 18 | 60 |
| 12 | 31 | 18.6 | 62 |
| 13 | 32 | 19.2 | 64 |
| 14 | 33 | 19.8 | 66 |
| 15 | 34 | 20.4 | 68 |
| 16 | 35 | 21 | 70 |
| 17 | 36 | 21.6 | 72 |
| 18 | 37 | 22.2 | 74 |
| 19 | 38 | 22.8 | 76 |
| 20 | 39 | 23.4 | 78 |

**Escalado por segundo de carga** (igual en todos los niveles):

| Carga | Multiplicador del daño base | Quemadura | Recarga | Energía cobrada en ese segundo | Coste total acumulado | Radio de la esfera |
|---|---|---|---|---|---|---|
| Sin carga | x0.6 | 2 s | 8 s | 15 | 15 | 6 px |
| 1 s | x0.8 | 3 s | 9.4 s | 5 | 20 | 8 px |
| 2 s | x1.0 | 4 s | 10.8 s | 5 | 25 | 11 px |
| 3 s | x1.3 | 5 s | 12.2 s | 5 | 30 | 14 px |
| 4 s | x1.6 | 6 s | 13.6 s | 5 | 35 | 17 px |
| 5 s | x2.0 | 7 s | 15 s | 10 | 45 | 22 px |

**Estrella Ígnea (potenciada, niveles 21 – 30).** Sale en el Gacha mejorado; se usa con Carga de Fuego en el nivel 20 y cada nivel cuesta **2 puntos**. Daño base **40 → 49** (+1 por nivel). La carga llega a **8 s** (×2.2, ×2.4, ×2.6); la recarga sigue la regla de siempre (8 s + 1.4 s por segundo de carga) y la quemadura dura **1 s más** que en Carga de Fuego (3 → 11 s). Lleva una **estrella roja** en el centro. Al chocar con **cualquier cosa** (enemigo, roca, tronco o arbusto) se apaga y **0.5 s después explota** en **100 px**: **30 % del daño del impacto** (mágico) a todos los enemigos dentro, incluido el golpeado (al jugador no le hace daño); **destruye** rocas (salvo gigantes y cuevas de oso), árboles y arbustos (salvo el arbusto donde estás escondido); el **agua** que toca se **evapora para siempre** (queda tierra del color de la orilla: ya no frena, no hace daño de lago profundo y desaparecen sus peces y ranas); y deja **suelo en llamas 10 s** que hace **1 de daño por segundo** a los enemigos dentro (ignora escudos; varias zonas no se suman).

| Carga | Multiplicador | Daño nv30 (base 49) | Quemadura | Recarga | Energía en ese segundo | Coste acumulado | Radio |
|---|---|---|---|---|---|---|---|
| Sin carga | x0.6 | 29.4 | 3 s | 8 s | 15 | 15 | 6 px |
| 1 s | x0.8 | 39.2 | 4 s | 9.4 s | 5 | 20 | 8 px |
| 2 s | x1 | 49 | 5 s | 10.8 s | 5 | 25 | 11 px |
| 3 s | x1.3 | 63.7 | 6 s | 12.2 s | 5 | 30 | 14 px |
| 4 s | x1.6 | 78.4 | 7 s | 13.6 s | 5 | 35 | 17 px |
| 5 s | x2 | 98 | 8 s | 15 s | 10 | 45 | 22 px |
| 6 s | x2.2 | 107.8 | 9 s | 16.4 s | 8 | 53 | 25 px |
| 7 s | x2.4 | 117.6 | 10 s | 17.8 s | 9 | 62 | 28 px |
| 8 s | x2.6 | 127.4 | 11 s | 19.2 s | 8 | 70 | 32 px |

### 2.6 Aura Eléctrica

Aura de radio 100 px que sigue al personaje: buff de velocidad y daño por segundo a los enemigos cercanos. Mientras está activa, el portador recibe un autodaño mágico (lo amortigua su escudo mágico).

| Nivel | Buff velocidad | Daño/s a enemigos | Autodaño/s | Duración | Recarga | Coste En. |
|---|---|---|---|---|---|---|
| 1 | +5 % | 1 | 0.5 | 10 s | 40 s | 20 |
| 2 | +5 % | 1 | 0.5 | 10 s | 40 s | 22 |
| 3 | +5 % | 1 | 0.5 | 10 s | 40 s | 24 |
| 4 | +5 % | 1 | 0.5 | 10 s | 40 s | 26 |
| 5 | +7.5 % | 2 | 0.5 | 12.5 s | 45 s | 28 |
| 6 | +7.5 % | 2 | 0.5 | 12.5 s | 45 s | 30 |
| 7 | +7.5 % | 2 | 0.5 | 12.5 s | 45 s | 32 |
| 8 | +7.5 % | 2 | 0.5 | 12.5 s | 45 s | 34 |
| 9 | +7.5 % | 2 | 0.5 | 12.5 s | 45 s | 36 |
| 10 | +10 % | 3 | 0.5 | 15 s | 50 s | 38 |
| 11 | +10 % | 3 | 0.5 | 15 s | 50 s | 40 |
| 12 | +10 % | 3 | 0.5 | 15 s | 50 s | 42 |
| 13 | +10 % | 3 | 0.5 | 15 s | 50 s | 44 |
| 14 | +10 % | 3 | 0.5 | 15 s | 50 s | 46 |
| 15 | +12.5 % | 4 | 0.5 | 17.5 s | 55 s | 48 |
| 16 | +12.5 % | 4 | 0.5 | 17.5 s | 55 s | 50 |
| 17 | +12.5 % | 4 | 0.5 | 17.5 s | 55 s | 52 |
| 18 | +12.5 % | 4 | 0.5 | 17.5 s | 55 s | 54 |
| 19 | +12.5 % | 4 | 0.5 | 17.5 s | 55 s | 56 |
| 20 | +15 % | 5 | 0.5 | 20 s | 60 s | 58 |

**Vestigios Míticos (potenciada, niveles 21 – 30).** Sale en el Gacha mejorado; se usa con Aura Eléctrica en el nivel 20 y cada nivel cuesta **2 puntos**. Todo lineal desde el nivel 20: radio **100 → 120 px**, velocidad **+15 % → +50 %**, daño **5 → 12 por segundo** a cada enemigo dentro (mágico), autodaño **0.5 → 1 por segundo** (mágico), duración **20 → 40 s**, recarga **60 → 80 s** y coste **58 → 80 En.** **Pasiva "Golpes eléctricos"** (solo con el aura activa): los golpes del arma y las flechas hacen **+1 % → +10 %** de daño (se suma al anillo de Fuerza) y **aturden** al enemigo **0.1 → 1 s** (no se mueve ni ataca; no acorta una telaraña más larga); el mismo enemigo no se vuelve a aturdir hasta **1.5 s** después. El aura y el marco son **azules y amarillos** con chispas de esos dos colores.

| Nivel | Radio | Velocidad | Daño/s | Autodaño/s | Duración | Recarga | Coste En. | Arma | Aturde |
|---|---|---|---|---|---|---|---|---|---|
| 21 | 102 px | +18.5 % | 5.7 | 0.55 | 22 s | 62 s | 60 | +1 % | 0.1 s |
| 22 | 104 px | +22 % | 6.4 | 0.6 | 24 s | 64 s | 62 | +2 % | 0.2 s |
| 23 | 106 px | +25.5 % | 7.1 | 0.65 | 26 s | 66 s | 65 | +3 % | 0.3 s |
| 24 | 108 px | +29 % | 7.8 | 0.7 | 28 s | 68 s | 67 | +4 % | 0.4 s |
| 25 | 110 px | +32.5 % | 8.5 | 0.75 | 30 s | 70 s | 69 | +5 % | 0.5 s |
| 26 | 112 px | +36 % | 9.2 | 0.8 | 32 s | 72 s | 71 | +6 % | 0.6 s |
| 27 | 114 px | +39.5 % | 9.9 | 0.85 | 34 s | 74 s | 73 | +7 % | 0.7 s |
| 28 | 116 px | +43 % | 10.6 | 0.9 | 36 s | 76 s | 76 | +8 % | 0.8 s |
| 29 | 118 px | +46.5 % | 11.3 | 0.95 | 38 s | 78 s | 78 | +9 % | 0.9 s |
| 30 | 120 px | +50 % | 12 | 1 | 40 s | 80 s | 80 | +10 % | 1 s |

### 2.7 Reforzamiento Mágico

Campo de fuerza azul celeste (solo contorno), un 10 % más grande que el personaje, que bloquea daño físico y mágico. Absorbe todo el daño hasta agotar su dureza; si se agota antes de terminar la duración se rompe, entra en recarga y el sobrante pasa a los escudos y a la vida. Todo sube **lineal** entre los niveles 1, 5, 10, 15 y 20 (el coste se redondea al entero).

| Nivel | Dureza | Duración | Recarga | Coste En. |
|---|---|---|---|---|
| 1 | 200 | 1 s | 20 s | 10 |
| 2 | 215 | 1.5 s | 19.5 s | 11 |
| 3 | 230 | 2 s | 19 s | 13 |
| 4 | 245 | 2.5 s | 18.5 s | 14 |
| 5 | 260 | 3 s | 18 s | 15 |
| 6 | 275 | 3.4 s | 17.4 s | 16 |
| 7 | 290 | 3.8 s | 16.8 s | 17 |
| 8 | 305 | 4.2 s | 16.2 s | 18 |
| 9 | 320 | 4.6 s | 15.6 s | 19 |
| 10 | 335 | 5 s | 15 s | 20 |
| 11 | 350 | 5.4 s | 14 s | 21 |
| 12 | 365 | 5.8 s | 13 s | 22 |
| 13 | 380 | 6.2 s | 12 s | 23 |
| 14 | 395 | 6.6 s | 11 s | 24 |
| 15 | 410 | 7 s | 10 s | 25 |
| 16 | 428 | 7.6 s | 9.6 s | 26 |
| 17 | 446 | 8.2 s | 9.2 s | 27 |
| 18 | 464 | 8.8 s | 8.8 s | 28 |
| 19 | 482 | 9.4 s | 8.4 s | 29 |
| 20 | 500 | 10 s | 8 s | 30 |

**Reforzamiento Inverso (potenciada, nivel 20 con la potenciada desbloqueada y niveles 21 – 30).** Sale en el Gacha mejorado; cada nivel cuesta **2 puntos**. Campo **azul marino**. Se **enciende y se apaga con su tecla** y **no tiene duración**: gasta energía por segundo (la regeneración de energía sigue normal) y **encenderlo cuesta lo mismo que un segundo**. Si no queda energía se apaga solo. La dureza **no se regenera**: solo se rellena al volver a encenderlo. Al apagarse por cualquier motivo (tecla, rotura o sin energía) entra en recarga. Lineal entre los niveles 20, 22, 25, 27 y 30.

| Nivel | Dureza | Duración | Recarga | Energía por segundo (y al encender) |
|---|---|---|---|---|
| 20 | 500 | Infinita | 8 s | 5 |
| 21 | 550 | Infinita | 7.5 s | 4.75 |
| 22 | 600 | Infinita | 7 s | 4.5 |
| 23 | 633 | Infinita | 6.67 s | 4.333 |
| 24 | 667 | Infinita | 6.33 s | 4.167 |
| 25 | 700 | Infinita | 6 s | 4 |
| 26 | 750 | Infinita | 5.5 s | 3.75 |
| 27 | 800 | Infinita | 5 s | 3.5 |
| 28 | 833 | Infinita | 4.33 s | 3.333 |
| 29 | 867 | Infinita | 3.67 s | 3.167 |
| 30 | 900 | Infinita | 3 s | 3 |

### 2.8 Regeneración Inversa

Habilidad mágica que se **mantiene pulsada**, sin recarga. Cada intervalo completo cobra energía y cura vida (sin pasar de la vida máxima; si falta menos de lo que cura, cura solo eso con el coste normal); si no hay energía suficiente deja de curar. Mientras mantienes la tecla vas un **20 % más lento** (la Regeneración de Golpe de Suerte no frena). Nivel máximo **10**; cada mejora cuesta **2 puntos**. Mientras está activa muestra un contorno rosa.

| Nivel | Vida curada | Energía gastada | Intervalo | Vida por segundo | Energía por vida | Velocidad |
|---|---|---|---|---|---|---|
| 1 | +2 | -5 | 4 s | 0.5 | 2.5 | -20 % |
| 2 | +2 | -5 | 4 s | 0.5 | 2.5 | -20 % |
| 3 | +4 | -10 | 3.5 s | 1.14 | 2.5 | -20 % |
| 4 | +4 | -10 | 3.5 s | 1.14 | 2.5 | -20 % |
| 5 | +4 | -10 | 3.5 s | 1.14 | 2.5 | -20 % |
| 6 | +8 | -20 | 3 s | 2.67 | 2.5 | -20 % |
| 7 | +8 | -20 | 3 s | 2.67 | 2.5 | -20 % |
| 8 | +8 | -20 | 3 s | 2.67 | 2.5 | -20 % |
| 9 | +10 | -20 | 2.5 s | 4 | 2 | -20 % |
| 10 | +12 | -25 | 2 s | 6 | 2.08 | -20 % |

**Inversión Vital (potenciada, nivel 10 con la potenciada desbloqueada y niveles 11 – 15).** Sale en el Gacha mejorado; los niveles 11 – 15 cuestan **3 puntos**. Un botón **Modo** (tarjeta del panel e inventario) alterna entre **Regeneración Inversa** e **Inversión Vital**; comparten nivel, cambiar corta la canalización y hay **4 s** de espera entre cambios. Todo cada **2 s**. **Inversión Vital** cobra vida **directa** (sin escudos ni campos) y da energía sin pasar del máximo (con la energía llena no cobra); no se enciende ni sigue si el cobro te dejaría con menos de **5 de vida**. Cada cobro lanza una **onda rosa de 150 px** que cura a todas las sombras aliadas (invocaciones y anillos), no al personaje. Contorno rosa y azul marino. **Antiabuso:** una vuelta vida → energía → vida siempre pierde (nv15: 25 vida → 30 En. → 15 vida).

| Nivel | Regeneración: vida | Regeneración: energía | Inversión: vida | Inversión: energía | Onda a sombras | Velocidad |
|---|---|---|---|---|---|---|
| 10 | +12 | -25 | -4 | +5 | +2 | -20 % |
| 11 | +14 | -28 | -8 | +10 | +4 | -16 % |
| 12 | +16 | -32 | -12 | +14 | +6 | -12 % |
| 13 | +18 | -36 | -16 | +19 | +8 | -8 % |
| 14 | +20 | -40 | -20 | +24 | +10 | -4 % |
| 15 | +22 | -44 | -25 | +30 | +12 | -0 % |

### 2.9 Golpe de Suerte

Al lanzarla otorga un resultado aleatorio: una habilidad (Burst de Fuerza, Destello, Reforzamiento Mágico, Regeneración Inversa, Aura Eléctrica o Paso 0) como efecto temporal sin coste extra, energía al máximo, escudos al máximo, Disparo Venenoso (negativo: envenena al portador con la mitad del daño del veneno de ese nivel en la mitad de tiempo) o nada. La habilidad otorgada sale al nivel del tramo de Golpe de Suerte, con las estadísticas de ese nivel (el Destello otorgado no deja fatiga). "Nada" tiene un 30 % y los otros 9 resultados se reparten el resto a partes iguales; en nivel 20 "nada" baja al 5 %. Paso 0 otorgado no pasa de su nivel máximo (10). **Bloqueo:** no se puede volver a lanzar hasta que termine lo otorgado; después empieza la recarga. La habilidad otorgada dura según el tramo (la Regeneración usa sus propios tiempos) y un resultado instantáneo (energía, escudos o nada) bloquea durante una espera básica antes de la recarga.

| Nivel | Coste En. | Nivel de la habilidad otorgada | Duración de la habilidad otorgada | Espera (instantáneos) | Recarga | Prob. nada | Prob. de cada resultado |
|---|---|---|---|---|---|---|---|
| 1 | 15 | 1 | 5 s | 5 s | 5 s | 30 % | 7.78 % |
| 2 | 15 | 1 | 5 s | 5 s | 5 s | 30 % | 7.78 % |
| 3 | 15 | 1 | 5 s | 5 s | 5 s | 30 % | 7.78 % |
| 4 | 15 | 1 | 5 s | 5 s | 5 s | 30 % | 7.78 % |
| 5 | 20 | 5 | 10 s | 5 s | 8 s | 30 % | 7.78 % |
| 6 | 20 | 5 | 10 s | 5 s | 8 s | 30 % | 7.78 % |
| 7 | 20 | 5 | 10 s | 5 s | 8 s | 30 % | 7.78 % |
| 8 | 20 | 5 | 10 s | 5 s | 8 s | 30 % | 7.78 % |
| 9 | 20 | 5 | 10 s | 5 s | 8 s | 30 % | 7.78 % |
| 10 | 25 | 10 | 15 s | 5 s | 12 s | 30 % | 7.78 % |
| 11 | 25 | 10 | 15 s | 5 s | 12 s | 30 % | 7.78 % |
| 12 | 25 | 10 | 15 s | 5 s | 12 s | 30 % | 7.78 % |
| 13 | 25 | 10 | 15 s | 5 s | 12 s | 30 % | 7.78 % |
| 14 | 25 | 10 | 15 s | 5 s | 12 s | 30 % | 7.78 % |
| 15 | 30 | 15 | 20 s | 5 s | 15 s | 30 % | 7.78 % |
| 16 | 30 | 15 | 20 s | 5 s | 15 s | 30 % | 7.78 % |
| 17 | 30 | 15 | 20 s | 5 s | 15 s | 30 % | 7.78 % |
| 18 | 30 | 15 | 20 s | 5 s | 15 s | 30 % | 7.78 % |
| 19 | 30 | 15 | 20 s | 5 s | 15 s | 30 % | 7.78 % |
| 20 | 50 | 20 | 30 s | 2 s | 20 s | 5 % | 10.56 % |

**Regeneración Inversa otorgada** (cura sola, sin pulsar ni gastar energía):

| Nivel de Golpe de Suerte | Duración | Vida curada | Intervalo | Vida total |
|---|---|---|---|---|
| 1 – 4 | 4 s | +1 | 2 s | +2 |
| 5 – 9 | 6 s | +1 | 2 s | +3 |
| 10 – 14 | 8 s | +1 | 2 s | +4 |
| 15 – 19 | 10 s | +2 | 2 s | +10 |
| 20 | 10 s | +2 | 1 s | +20 |

**Afortunado (potenciada, nivel 20 con la potenciada desbloqueada y niveles 21 – 30).** Sale en el Gacha mejorado; cada nivel cuesta **2 puntos**. Los niveles impares usan los valores del par anterior. Al lanzarla otorga un resultado al azar entre **10** (y "nada"): **Fuerza Colosal, Relámpago, Reforzamiento Inverso, Vestigios Míticos, Espectro** (la potenciada al nivel de Afortunado, sin pasar de su máximo: Espectro sale al 15), **Nube de Corrosión** (solo el humo de Corrosión, con el tope del nivel: 10 % → 30 %, sin veneno), **Inversión Vital (vida)** y **(energía)** (curan o dan energía solas, sin gastar nada, con sus propios tiempos), **Energía +100 %** y **Escudos +100 %** (el máximo se duplica y se rellena durante **40 s**; al terminar vuelve a su máximo y se recorta lo que sobre). El resultado negativo de Disparo Venenoso desaparece. No hace falta tener desbloqueada la potenciada que sale.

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

### 2.10 Invocar Lobos

Invoca **3 lobos** (daño físico) detrás del personaje. No se puede reinvocar hasta que mueran todos; al morir el último hay **30 s de recarga**. Segunda de las 10 Artes de las Sombras. Cada golpe tiene un **33 %** de causar **desangrado** (5 golpes de 1 vida, uno cada 2 s; activo hasta el último golpe, no acumulable, y -50 % a toda curación). Las estadísticas son por lobo. **Ordenar el ataque** a un enemigo en modo combate (clic derecho sobre él) cuesta energía: **5 → 10** (lineal, redondeado); sin energía suficiente la orden no se da.

| Nivel | Vida | Velocidad | Daño | Coste En. | Orden ataque (En.) |
|---|---|---|---|---|---|
| 1 | 10 | 10 | 8 | 90 | 5 |
| 2 | 13 | 10 | 9.16 | 90 | 5 |
| 3 | 16 | 10 | 10.32 | 90 | 6 |
| 4 | 19 | 10 | 11.47 | 90 | 6 |
| 5 | 22 | 12 | 12.63 | 90 | 6 |
| 6 | 25 | 12 | 13.79 | 90 | 6 |
| 7 | 28 | 12 | 14.95 | 90 | 7 |
| 8 | 31 | 12 | 16.11 | 90 | 7 |
| 9 | 34 | 12 | 17.26 | 90 | 7 |
| 10 | 37 | 14 | 18.42 | 90 | 7 |
| 11 | 40 | 14 | 19.58 | 90 | 8 |
| 12 | 43 | 14 | 20.74 | 90 | 8 |
| 13 | 46 | 14 | 21.89 | 90 | 8 |
| 14 | 49 | 14 | 23.05 | 90 | 8 |
| 15 | 52 | 16 | 24.21 | 90 | 9 |
| 16 | 55 | 16 | 25.37 | 90 | 9 |
| 17 | 58 | 16 | 26.53 | 90 | 9 |
| 18 | 61 | 16 | 27.68 | 90 | 9 |
| 19 | 64 | 16 | 28.84 | 90 | 10 |
| 20 | 67 | 18 | 30 | 90 | 10 |

### 2.11 Cortar

Habilidad de **daño mágico**. Lanza una cuchilla recta (negra con contorno rojo, del largo de la Espada Ligera) que se detiene en el **primer enemigo**. Lanzada desde dentro de un arbusto no lo corta. Si llega a hacer daño, **anula el escudo mágico** del enemigo **8 s** (queda en 0 sin regenerar y luego vuelve al valor que tenía tras el golpe; otro corte reinicia los 8 s). Al chocar con una **roca, un arbusto o un árbol** lo destruye y se rompe (solo un objeto); las **rocas gigantes** y los **arbustos grandes** (más de 100 de diámetro) solo se destruyen a **nivel 20**. Daño **2 por nivel** (2 → 40). La recarga **sube** con el nivel a propósito.

| Nivel | Daño | Velocidad | Coste En. | Recarga | Corta gigantes/grandes |
|---|---|---|---|---|---|
| 1 | 2 | 5 | 15 | 2 s | No |
| 2 | 4 | 6 | 17 | 2 s | No |
| 3 | 6 | 7 | 19 | 2 s | No |
| 4 | 8 | 8 | 21 | 2 s | No |
| 5 | 10 | 9 | 23 | 4 s | No |
| 6 | 12 | 10 | 25 | 4 s | No |
| 7 | 14 | 11 | 27 | 4 s | No |
| 8 | 16 | 12 | 29 | 4 s | No |
| 9 | 18 | 13 | 31 | 4 s | No |
| 10 | 20 | 14 | 33 | 6 s | No |
| 11 | 22 | 15 | 35 | 6 s | No |
| 12 | 24 | 16 | 37 | 6 s | No |
| 13 | 26 | 17 | 39 | 6 s | No |
| 14 | 28 | 18 | 41 | 6 s | No |
| 15 | 30 | 19 | 43 | 8 s | No |
| 16 | 32 | 20 | 45 | 8 s | No |
| 17 | 34 | 21 | 47 | 8 s | No |
| 18 | 36 | 22 | 49 | 8 s | No |
| 19 | 38 | 23 | 51 | 8 s | No |
| 20 | 40 | 24 | 53 | 10 s | Sí |

**Desmantelar (potenciada, nivel 20 con la potenciada desbloqueada y niveles 21 – 30).** Sale en el Gacha mejorado; cada nivel cuesta **2 puntos**. Lanza **1 → 8 cuchillas totalmente rojas** alrededor del personaje (el **norte es hacia donde mira**; orden n, s, e, o, ne, no, so, se) con **600 px** de alcance. Cada una **atraviesa hasta 3 objetos** (rocas, arbustos y árboles, incluidas rocas gigantes y arbustos grandes; las **cuevas de oso** la rompen sin destruirse ni contar) y **se detiene en el primer enemigo** (daño 40 mágico y anula su escudo mágico 8 s). Al pararse deja **combustible**: pegado al enemigo que golpea, o en el suelo donde se rompió o donde terminó su alcance. **Combustible:** esfera negra con contorno rojo que dura lo que marca la tabla (1 → 10 s; tiempos independientes en el suelo y pegado). **En el suelo** se prende con una esfera de Carga de Fuego / Estrella Ígnea que pase por encima, una explosión o un suelo en llamas, y **explota 2 s después** (aunque se le acabe el tiempo); si un enemigo lo pisa sin estar prendido, se le pega con su tiempo desde cero. **Pegado** (máx. **3** por enemigo, se quitan al instante al tocar el agua de un lago y desaparecen si muere) explota **al instante** con cualquier quemadura: con el golpe de una esfera o explosión de Carga de Fuego / Estrella Ígnea suma **+50 % de ese golpe por carga** (×1.5 / ×2 / ×2.5 en total); con un tick de quemadura, un suelo en llamas o otra explosión de combustible hace **20 fijos** (así las cadenas terminan solas). **Explosión de combustible:** 20 de daño mágico en **100 px** (como Estrella Ígnea) y **suelo en llamas 5 s** (1/s, cuenta como quemadura); solo daña a enemigos, nunca al jugador ni al terreno. Lineal entre los niveles 20, 22, 24, 26, 28 y 30; las cuchillas cambian en el nivel indicado.

| Nivel | Daño | Velocidad | Coste En. | Recarga | Combustible | Cuchillas | Direcciones |
|---|---|---|---|---|---|---|---|
| 20 | 40 | 24 | 60 | 10 s | 1 s | 1 | n |
| 21 | 40 | 25 | 65 | 11 s | 1.5 s | 1 | n |
| 22 | 40 | 26 | 70 | 12 s | 2 s | 2 | n, s |
| 23 | 40 | 27 | 75 | 13 s | 3 s | 2 | n, s |
| 24 | 40 | 28 | 80 | 14 s | 4 s | 3 | n, s, e |
| 25 | 40 | 29 | 85 | 15 s | 5 s | 3 | n, s, e |
| 26 | 40 | 30 | 90 | 16 s | 6 s | 4 | n, s, e, o |
| 27 | 40 | 31 | 95 | 17 s | 7 s | 4 | n, s, e, o |
| 28 | 40 | 32 | 100 | 18 s | 8 s | 6 | n, s, e, o, ne, no |
| 29 | 40 | 33.5 | 110 | 19 s | 9 s | 6 | n, s, e, o, ne, no |
| 30 | 40 | 35 | 120 | 20 s | 10 s | 8 | n, s, e, o, ne, no, so, se |

### 2.12 Onda Sonora

Habilidad de **daño mágico** en área: anillos blancos en 360°, uno cada **0.8 s**, todos desde el punto de lanzamiento (no siguen al personaje). Daño fijo por onda: **10** (1.ª), **20** (2.ª, desde nivel 10) y **30** (3.ª, a nivel 20). Atraviesan obstáculos sin destruir nada y solo afectan a enemigos. Ralentiza **-5 / -10 / -20 %** durante 3 s según cuántas ondas golpeen. Agua → agua: daño y ralentización x2; cambio de medio: x0.5. Velocidad de la onda **300 px/s** (600 si se lanza desde el agua).

| Nivel | Ondas (daño) | Radio | Coste En. | Recarga |
|---|---|---|---|---|
| 1 | 1 (10) | 200 | 10 | 10 s |
| 2 | 1 (10) | 210.5 | 10 | 11.05 s |
| 3 | 1 (10) | 221.1 | 10 | 12.11 s |
| 4 | 1 (10) | 231.6 | 10 | 13.16 s |
| 5 | 1 (10) | 242.1 | 15 | 14.21 s |
| 6 | 1 (10) | 252.6 | 15 | 15.26 s |
| 7 | 1 (10) | 263.2 | 15 | 16.32 s |
| 8 | 1 (10) | 273.7 | 15 | 17.37 s |
| 9 | 1 (10) | 284.2 | 15 | 18.42 s |
| 10 | 2 (10 + 20) | 294.7 | 20 | 19.47 s |
| 11 | 2 (10 + 20) | 305.3 | 20 | 20.53 s |
| 12 | 2 (10 + 20) | 315.8 | 20 | 21.58 s |
| 13 | 2 (10 + 20) | 326.3 | 20 | 22.63 s |
| 14 | 2 (10 + 20) | 336.8 | 20 | 23.68 s |
| 15 | 2 (10 + 20) | 347.4 | 25 | 24.74 s |
| 16 | 2 (10 + 20) | 357.9 | 25 | 25.79 s |
| 17 | 2 (10 + 20) | 368.4 | 25 | 26.84 s |
| 18 | 2 (10 + 20) | 378.9 | 25 | 27.89 s |
| 19 | 2 (10 + 20) | 389.5 | 25 | 28.95 s |
| 20 | 3 (10 + 20 + 30) | 400 | 30 | 30 s |

**Palabras Malditas (potenciada, nivel 20 con la potenciada desbloqueada y niveles 21 – 30).** Sale en el Gacha mejorado; cada nivel cuesta **2 puntos**. La onda pasa a ser **un solo anillo rojo** de **30** de daño mágico que ralentiza **20 %**, con radio **480** (antes 400), y solo afecta a los **primeros enemigos que alcanza** (los más cercanos): **3 en el nivel 20 → 6 en el 30** (4 desde el 23, 5 desde el 27). La tumba no cuenta.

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

| Nivel | Objetivos máx. | Huye | Sal volado | No te muevas | Duerme | Explota | Muere |
|---|---|---|---|---|---|---|---|
| 20 | 3 | — | — | — | — | — | — |
| 21 | 3 | 2 | 30 | — | — | — | — |
| 22 | 3 | 2.33 | 33.33 | — | — | — | — |
| 23 | 4 | 2.67 | 36.67 | 1.5 | — | — | — |
| 24 | 4 | 3 | 40 | 1.71 | — | — | — |
| 25 | 4 | 3.33 | 43.33 | 1.93 | 4 | — | — |
| 26 | 4 | 3.67 | 46.67 | 2.14 | 5.2 | — | — |
| 27 | 5 | 4 | 50 | 2.36 | 6.4 | 20 | — |
| 28 | 5 | 4.33 | 53.33 | 2.57 | 7.6 | 26.67 | — |
| 29 | 5 | 4.67 | 56.67 | 2.79 | 8.8 | 33.33 | — |
| 30 | 6 | 5 | 60 | 3 | 10 | 40 | Sí |

### 2.13 Sombra Araña

Tercera de las Artes de las Sombras. Invoca **una araña** (1 HP, sin ataque, velocidad 6) detrás del personaje. Manteniendo la tecla (ojos rojos) el **clic derecho** la envía a un **punto** (no persigue enemigos); al llegar teje una **telaraña** de un solo uso, de radio 1.6 veces el del personaje, que **inmoviliza** (no puede moverse, pero sí atacar) al primer enemigo que la pise. Máximo **3 telarañas** (la nueva quita la más vieja). Tras tejer, o si la araña muere antes, hay **5 s de recarga**. A **nivel 20** la telaraña además hace **1 de daño mágico por segundo** mientras dura la inmovilización (lo amortigua el escudo mágico del enemigo). Coste e inmovilización escalan de forma lineal (redondeados).

| Nivel | Coste En. | Inmovilización | Daño mágico telaraña (por s) | Recarga |
|---|---|---|---|---|
| 1 | 50 | 5 s | 0 | 5 s |
| 2 | 53 | 5.8 s | 0 | 5 s |
| 3 | 55 | 6.6 s | 0 | 5 s |
| 4 | 58 | 7.4 s | 0 | 5 s |
| 5 | 61 | 8.2 s | 0 | 5 s |
| 6 | 63 | 8.9 s | 0 | 5 s |
| 7 | 66 | 9.7 s | 0 | 5 s |
| 8 | 68 | 10.5 s | 0 | 5 s |
| 9 | 71 | 11.3 s | 0 | 5 s |
| 10 | 74 | 12.1 s | 0 | 5 s |
| 11 | 76 | 12.9 s | 0 | 5 s |
| 12 | 79 | 13.7 s | 0 | 5 s |
| 13 | 82 | 14.5 s | 0 | 5 s |
| 14 | 84 | 15.3 s | 0 | 5 s |
| 15 | 87 | 16.1 s | 0 | 5 s |
| 16 | 89 | 16.8 s | 0 | 5 s |
| 17 | 92 | 17.6 s | 0 | 5 s |
| 18 | 95 | 18.4 s | 0 | 5 s |
| 19 | 97 | 19.2 s | 0 | 5 s |
| 20 | 100 | 20 s | 1 | 5 s |

### 2.14 Paso 0

Potenciador **mágico**: vuelve invisible al personaje (no a sus invocaciones). Los enemigos no lo detectan (no lo miran ni inician ataques contra él), pero sí puede recibir daño. **El primer ataque la cancela** (golpe del arma, flecha disparada o habilidad de daño: Disparo Veloz, Disparo Venenoso, Cortar, Onda Sonora, Carga de Fuego al soltarla, Aura Eléctrica y Relámpago); la recarga empieza al terminar o al cancelarse. Las invocaciones atacando no la cancelan. El mapa se oscurece como dentro de un arbusto (sin oscurecerse el doble). Nivel máximo **10**; cada mejora cuesta **2 puntos**. Escalado **lineal** (rebalance del 26/11/2026; antes 3 → 8 s, 30 → 60 En. y 6 → 16 s por tramos).

| Nivel | Invisibilidad | Coste En. | Recarga |
|---|---|---|---|
| 1 | 6 s | 20 | 8 s |
| 2 | 7 s | 24 | 8.89 s |
| 3 | 8 s | 29 | 9.78 s |
| 4 | 9 s | 33 | 10.67 s |
| 5 | 10 s | 38 | 11.56 s |
| 6 | 11 s | 42 | 12.44 s |
| 7 | 12 s | 47 | 13.33 s |
| 8 | 13 s | 51 | 14.22 s |
| 9 | 14 s | 56 | 15.11 s |
| 10 | 15 s | 60 | 16 s |

**Espectro (potenciada, nivel 10 con la potenciada desbloqueada y niveles 11 – 15).** Sale en el Gacha mejorado; los niveles 11 – 15 cuestan **3 puntos**. **Atacar ya no cancela** la invisibilidad. Mientras dura:
- **Emboscada:** el primer golpe del arma o flecha a **cada enemigo** hace **+50 % → +100 %** de daño (una vez por enemigo y activación; la tumba no cuenta). Chispa violeta sobre el enemigo.
- **Cuerpo de niebla:** atraviesa la fauna, el maniquí, las rocas (no las cuevas de oso) y los troncos, y **no recibe empuje**. Los arbustos en los que no cabe siguen bloqueando y el agua sigue frenando. Al terminar, si quedó dentro de algo, sale al **hueco libre más cercano**.
- **Ejecución (nivel 15):** rematar a un enemigo con la Emboscada alarga la invisibilidad **2 s** (máx. **+6 s** por activación).

Recarga fija de **16 s**. Contorno gris humo y violeta.

| Nivel | Invisibilidad | Coste En. | Recarga | Emboscada | Ejecución |
|---|---|---|---|---|---|
| 11 | 16 s | 64 | 16 s | +50 % | — |
| 12 | 17 s | 68 | 16 s | +62.5 % | — |
| 13 | 18 s | 72 | 16 s | +75 % | — |
| 14 | 19 s | 76 | 16 s | +87.5 % | — |
| 15 | 20 s | 80 | 16 s | +100 % | +2 s (máx. +6) |

### 2.15 Disparo Venenoso

Habilidad de **daño mágico**: esfera verde (núcleo morado, velocidad 12) que se detiene en el primer enemigo y lo **envenena**; el impacto no daña ni empuja. El veneno hace su daño total repartido en su duración (un golpe por segundo), lo amortigua el escudo mágico y no se acumula (reinicia). Escalado **lineal** (rebalance del 26/11/2026, ajustado tras simular): **1 → 2.5 de daño/s durante 20 → 40 s** (total 20 → 100); la recarga (15 → 10 s) siempre es menor que la duración, así que puedes tener varios enemigos envenenados a la vez. Coste 20 → 45 En.

| Nivel | Coste En. | Veneno total | Duración | Daño por segundo | Recarga |
|---|---|---|---|---|---|
| 1 | 20 | 20 | 20 s | 1 | 15 s |
| 2 | 21 | 22.8 | 21.1 s | 1.08 | 14.7 s |
| 3 | 23 | 25.6 | 22.1 s | 1.16 | 14.5 s |
| 4 | 24 | 28.8 | 23.2 s | 1.24 | 14.2 s |
| 5 | 25 | 31.9 | 24.2 s | 1.32 | 13.9 s |
| 6 | 27 | 35.2 | 25.3 s | 1.39 | 13.7 s |
| 7 | 28 | 38.7 | 26.3 s | 1.47 | 13.4 s |
| 8 | 29 | 42.5 | 27.4 s | 1.55 | 13.2 s |
| 9 | 31 | 46.3 | 28.4 s | 1.63 | 12.9 s |
| 10 | 32 | 50.4 | 29.5 s | 1.71 | 12.6 s |
| 11 | 33 | 54.6 | 30.5 s | 1.79 | 12.4 s |
| 12 | 34 | 59.1 | 31.6 s | 1.87 | 12.1 s |
| 13 | 36 | 63.6 | 32.6 s | 1.95 | 11.8 s |
| 14 | 37 | 68.4 | 33.7 s | 2.03 | 11.6 s |
| 15 | 38 | 73.2 | 34.7 s | 2.11 | 11.3 s |
| 16 | 40 | 78 | 35.8 s | 2.18 | 11.1 s |
| 17 | 41 | 83.2 | 36.8 s | 2.26 | 10.8 s |
| 18 | 42 | 88.7 | 37.9 s | 2.34 | 10.5 s |
| 19 | 44 | 94.1 | 38.9 s | 2.42 | 10.3 s |
| 20 | 45 | 100 | 40 s | 2.5 | 10 s |

**Autoveneno de Golpe de Suerte** (resultado negativo): mitad del daño total en la mitad de la duración, al nivel del tramo (nv1 → 10 en 10 s · nv5 → 15.95 en 12.1 s · nv10 → 25.2 en 14.75 s · nv15 → 36.6 en 17.35 s · nv20 → 50 en 20 s).

**Corrosión (potenciada, nivel 20 con la potenciada desbloqueada y niveles 21 – 30).** Sale en el Gacha mejorado; cada nivel cuesta **2 puntos**. Mismo disparo (se para en el primer enemigo, las rocas lo bloquean, el impacto no daña) con veneno **2.5 → 3.0 por segundo durante 60 s** (150 → 180), coste **45 → 60 En.** y recarga **10 s**, todo lineal.

- **Corrosión:** el enemigo alcanzado queda corroído mientras dure el veneno (60 s). Cada segundo la corrosión sube **1 %** hasta el **tope** del nivel (**10 % → 30 %**). Volver a dispararle reinicia el veneno pero **conserva la corrosión acumulada**.
- **Daño:** el corroído hace un **−X %** de daño (X = corrosión acumulada) en sus golpes: mordidas, embestidas y zarpazos de la fauna y la espada del maniquí. Las ondas del lobo solitario y del oso no se reducen.
- **Velocidad:** se mueve un **−X %** (se recorta su desplazamiento). No se suma con la ralentización de Onda Sonora: se queda la más fuerte.
- **Escudos físico y mágico:** cada subida de la corrosión les quita **1 % de su máximo** (hasta el tope) y **no se regeneran** mientras dure.
- **Energía** (si la tiene): no se regenera y pierde **1 % de su máximo por segundo**, sin tope. Hoy ningún enemigo usa energía.
- **Arma** (si la lleva): **1 de durabilidad al impactar** el disparo y **1 cada 5 s** mientras dure (hoy solo el maniquí lleva arma).
- **Humo (aura pasiva de 60 px):** mientras Corrosión esté equipada, el portador suelta humo café, verde y morado que corroe a los enemigos dentro (mismo tope) **sin el daño del veneno**. Al salir del humo la corrosión les dura **3 s**. No afecta a tus invocaciones ni a ti; con Paso 0 el humo no se ve pero sigue actuando.
- **Aspecto:** disparo café, verde y morado; los enemigos corroídos llevan un anillo café y morado; contorno de la tarjeta café y morado.

| Nivel | Coste En. | Veneno total | Duración | Daño por segundo | Recarga | Tope corrosión |
|---|---|---|---|---|---|---|
| 20 | 45 | 150 | 60 s | 2.5 | 10 s  10 % |
| 21 | 47 | 153 | 60 s | 2.55 | 10 s  12 % |
| 22 | 48 | 156 | 60 s | 2.6 | 10 s  14 % |
| 23 | 50 | 159 | 60 s | 2.65 | 10 s  16 % |
| 24 | 51 | 162 | 60 s | 2.7 | 10 s  18 % |
| 25 | 53 | 165 | 60 s | 2.75 | 10 s  20 % |
| 26 | 54 | 168 | 60 s | 2.8 | 10 s  22 % |
| 27 | 56 | 171 | 60 s | 2.85 | 10 s  24 % |
| 28 | 57 | 174 | 60 s | 2.9 | 10 s  26 % |
| 29 | 59 | 177 | 60 s | 2.95 | 10 s  28 % |
| 30 | 60 | 180 | 60 s | 3 | 10 s  30 % |
