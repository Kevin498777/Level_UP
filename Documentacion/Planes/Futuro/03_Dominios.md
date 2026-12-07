# LEVEL_UP — Expansiones de dominio (Fase H, hecha el 04/12/2026)

> Copiado de `Notas_Futuras.md` y ordenado. Los valores no se han cambiado.
> El código está en `dominio.py`. En `Tablas_Tipos.xlsx` cada habilidad tiene la evolución
> **Normal → Única → Dominio** (0.01) y aparece **INFINITO** con 0.1 % (0.0001).

## Reglas comunes a todos los dominios

- Se activa y se desactiva con **la misma tecla** de la expansión de dominio.
- Al desactivarse, tus habilidades **[2] [3] [4] [5]** quedan inhabilitadas **199 s**. *(Hoy solo existen [2] [3] [4]:
  el hueco [5] hay que crearlo.)*
- Pueden ser **con barrera** (no se puede salir) o **sin barrera** (si sales escapas del efecto).

| Dominio | Viene de | Barrera | Lo nuevo que hay que programar | Orden |
|---|---|---|---|---|
| Templo del mal | Cortar / Desmantelar | No | Combina Onda Sonora + Desmantelar + Estrella Ígnea | 1 |
| JackPot | Golpe de Suerte / Afortunado | No (solo afecta al portador) | Probabilidad acumulada y estado de 77 s | 2 |
| El Único | (Burst / Reforzamiento según `Tablas_Tipos.xlsx`) | No | Escalado por tramos durante 420 s | 3 |
| Vacío infinito | INFINITO | **Sí** | Kit nuevo completo: Azul, Rojo, Barrera infinita, Vacío Púrpura, 4 pasivas, vista interior | 4 |

---

## 1. Templo del mal

Dominio sin barrera. Área de **1000 px** marcada con una **circunferencia roja**. En el centro, de donde salen las ondas,
**5 tumbas amontonadas grotescas**, rojas y negras.

1. **1 s** después de activarse salen **10 ondas sonoras**, una cada **0.5 s**, de **1000 px** de alcance. Cada una tiene las
   propiedades de **Desmantelar al máximo**, pero las **cargas de combustible no se eliminan** hasta que termine el dominio.
2. Cuando han salido las 10, tarda **3 s** en cargar **Estrella Ígnea al máximo**.
3. Explota en una **onda sonora** con las propiedades de Estrella Ígnea al máximo que **destruye todo**: rocas, lagos, árboles,
   cuevas de oso. Deja un **hueco negro quemado**.
- Las entidades dentro reciben el daño cuando la onda las golpea; si tienen cargas de combustible, estas explotan y potencian
  el daño con su mecánica normal.
- Sin barrera: si sales del área escapas del daño.
- Coste: "entre 200 de energía" (ver duda 27).

## 2. JackPot (Afortunado → JackPot)

Dominio sin barrera; **solo afecta al portador**. Nivel máximo **35**; no se mejora con puntos, solo **cuando vuelve a salir en la ruleta**.

- Probabilidad base de JackPot **0 %**; cada vez que se tira, **+9 %**.
- **Duración 77 s.** Pasivas:
  - Cura el 77 % de vida por segundo y aumenta un 177 % la vida máxima.
  - +77 % velocidad de movimiento.
  - Regenera el 77 % de escudo (mágico y físico) por segundo y aumenta un 77 % el escudo (mágico y físico).
  - +77 % daño base.
  - +77 % energía base y regenera el 177 % de energía por segundo.
  - +77 % cadencia.
  - Puede disparar Disparo Veloz nivel 20 con un 77 % de probabilidad de que salga Ráfaga Veloz nivel 30.
- Dentro de JackPot se puede seguir usando Afortunado: se **suman** las estadísticas de Afortunado y JackPot y sube la
  probabilidad de que salga JackPot otra vez.

## 3. El Único

Dominio sin barrera. Al activarlo empieza un **temporizador de 420 s** que va cambiando las estadísticas por tramos de 60 s
("la habilidad como tal es un escalado"). Sube hasta el pico (180–240 s) y vuelve a bajar.

| Segundos | Vida | Fuerza | Velocidad | Cadencia | Esc. Físico | Esc. Mágico | Energía | Regen. Energía | Tamaño | Aura |
|---|---|---|---|---|---|---|---|---|---|---|
| 0–60 | ×0.2 | ×0.2 | ×0.2 | ×0.1 | ×0.2 | ×0.2 | ×0.2 | ×0.2 | 1.2 | — |
| 60–120 | ×0.4 | ×0.4 | ×0.4 | ×0.2 | ×0.4 | ×0.4 | ×0.4 | ×0.4 | 1.4 | Naranja |
| 120–180 | ×0.6 | ×0.6 | ×0.6 | ×0.6 | ×0.6 | ×0.6 | ×0.6 | ×0.6 | 1.6 | Naranja, 1 daño/s |
| **180–240 (EL ÚNICO)** | **×99** | ×10 | ×10 | ×10 | ×10 | ×10 | ×10 | ×10 | 3 | Naranja y roja, más grande, 3 daño/s |
| 240–300 | ×0.6 | ×0.6 | ×0.6 | ×0.6 | ×0.6 | ×0.6 | ×0.6 | ×0.6 | 1.6 | Naranja, 1 daño/s |
| 300–360 | ×0.4 | ×0.4 | ×0.4 | ×0.2 | ×0.4 | ×0.4 | ×0.4 | ×0.4 | 1.4 | Naranja |
| 360–420 | ×0.2 | ×0.2 | ×0.2 | ×0.1 | ×0.2 | ×0.2 | ×0.2 | ×0.2 | 1.2 | — |

## 4. Vacío infinito (INFINITO)

### El dominio
- Activar el dominio **sin enfriamiento** para ninguna habilidad.
- Estadísticas básicas (vida, defensa, energía) **×9**.
- Atrapa a todos los que estén a **500 px** al activarse. Se crea una **barrera**: nadie puede salir hasta que se desactive.
  Solo quien lo activó puede desactivarlo; si muere, se desactiva.
- **1 s** después: paraliza a quien esté dentro (no puede atacar ni moverse) y le hace **99 de daño instantáneo por segundo**
  mientras siga activo.
- Coste **1 de energía por segundo** activo (10 s = 10 de energía).
- Aspecto: desde fuera, una **esfera oscura pequeña de ~150 px** de diámetro. Desde dentro, un cuadrante circular que llena la
  pantalla: el **espacio con estrellas** y en medio un **agujero negro** con difuminado oscuro y morado en los laterales.

### Habilidades del Infinito ("Energía del infinito")

| | Azul | Rojo |
|---|---|---|
| Coste | 1 energía/s | 1 energía/s |
| Enfriamiento | 1 s | 1 s |
| Aspecto | Esfera cian | Esfera rojo oscuro |
| Tamaño | Como Carga de Fuego: crece al cargar hasta su tamaño máximo | Igual |
| Nivel máximo / coste | 10 / 3 puntos por nivel | 10 / 3 puntos por nivel |
| Daño | 50 + 50 por nivel (500 a nv10), **mágico** | 50 + 50 por nivel (500 a nv10), **físico** |
| Pasiva | **Atrae** lo que hay en un radio pequeño (fuerza leve) | **Repele** lo que hay en un radio pequeño (fuerza leve) |
| No afecta a | Al usuario ni a sus sombras | Igual |
| Al chocar | Rompe cualquier objeto y desaparece | Igual |
| Bloqueo | Con un **arma**: el arma recibe el daño en durabilidad; la esfera no desaparece al momento, arrastra al que bloquea y le hace 20 % del daño por segundo hasta completarlo (5 s) | Con un **arma o el Escudo**: igual que Azul |
| Carga | Hasta 5 s: +10 % de daño por segundo cargado (50 → 75 en 5 s) | Igual |

**Barrera infinita** — coste 0.5 energía/s, enfriamiento 0. Como la de Reforzamiento pero más azul (cian) y algo más grande.
Dureza **9999**, no se regenera; al reactivarla vuelve a 9999. Campo de repulsión: nada atraviesa su rango. No le afectan
habilidades cuerpo a cuerpo, a distancia, en área ni el daño ambiental.

**Vacío Púrpura**
- Solo si Azul y Rojo están al **nivel máximo** y con **carga máxima**: se cargan los dos a la vez y, tras una animación en la que se
  fusionan, aparece el Vacío Púrpura.
- Enfriamiento **9 s**. Daño **9999**, ignora defensa mágica y física. **Imbloqueable**: destruye al instante todo lo que no aguante su daño.
- Esfera morada; tamaño inicial = Carga de Fuego al máximo y crece cada 2 s (carga máxima 10 s).
- Cargada o no, viaja a gran velocidad destruyendo todo a su paso, sin destruirse, hasta salir del mapa.

### Pasivas del Infinito
- **Regeneración del infinito:** 1 de energía cada 1 s.
- **Curación inversa del infinito:** cura 9 de vida/s y cuesta 1 de energía/s; se activa al cargar Rojo.
- **Potencia del infinito:** golpes ×9 de daño durante 9 s al lanzar Azul.
- **Velocidad infinita:** velocidad base ×2.99 después de lanzar Vacío Púrpura.
- Salir de la expansión de dominio **inhabilita todas las pasivas**.

---

## Decisiones del 03/12/2026 (mandan sobre lo de arriba)

- **Cómo se consigue:** en el Gacha azul, desde el nivel 50: 0.5 % por tirada y garantizado en la 300. Solo uno por jugador; se puede rechazar.
- **Requisitos:** Templo del mal pide Desmantelar, JackPot pide Afortunado, El Único pide Fuerza Colosal y Vacío infinito nada (pero es 10 veces más raro).
- **Nivel máximo 3**, con puntos: 10 para el nivel 2 y 20 para el 3. Tabla en la duda 49 de la hoja de ruta.
- **Hueco [5]:** solo para el dominio. Azul, Rojo y Barrera infinita ocupan [2] [3] [4]; el Vacío Púrpura sale manteniendo a la vez Azul y Rojo al máximo.
- **Templo del mal:** 200 de energía. **JackPot:** +9 % por cada uso de Afortunado; al entrar vuelve a 0 %; [5] lo apaga.
- **El Único** se rediseña: siempre activo, sigue el ciclo del día (tabla en la duda 53). Sin tecla, coste ni castigo.

## Cómo quedó programado (04/12/2026)

Los números son los de las dudas 47-53. Lo que no estaba escrito se decidió así:

- **Azul, Rojo y Barrera infinita** entran solas en [2] [3] [4] si hay hueco libre; si no, se equipan desde el inventario.
  Se pueden usar dentro y fuera del dominio.
- **Templo del mal:** las ondas no rompen el terreno; todo se destruye a la vez al empezar la explosión y el daño llega con la onda.
  La casa y las montañas no se rompen. Lo destruido y el hueco quemado duran lo que dure la partida.
- **JackPot:** si vuelve a salir estando dentro, la duración empieza de nuevo. Disparo Veloz sale manteniendo [Espacio].
- **Vacío infinito:** el portador tampoco sale de la barrera y los de fuera no entran ni lo ven. El mapa no existe dentro.
  La esfera de 150 px vista desde fuera no está hecha: con un solo jugador nadie la vería.
- **Velocidad infinita** dura 9 s, como la potencia.
- **El Único:** el aura es solo visual (no hace daño) y el personaje no cambia de tamaño.
- **Gacha:** si solo puede salir el Vacío infinito, la probabilidad es del 0.05 % y no hay garantía. Al rechazar, el contador vuelve a 0.
- **Muerte:** el dominio activo se apaga; con un tótem también. El Único no se apaga nunca.
- **Pruebas (solo Shadow498):** [O] da el siguiente dominio a nivel 3, [0] quita el castigo y [N] con El Único salta antes al mediodía.
