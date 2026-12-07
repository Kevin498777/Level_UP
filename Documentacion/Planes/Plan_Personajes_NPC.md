# Plan por fases — Personajes NPC (razas) en el mundo

Documento de planificación (26/11/2026; añadida la Fase 2 del mundo fijo, cuadrado de 17 700 px y el personaje de inspección ShadowGOD). **Estado: Fases 0, 1 y 2 terminadas y comprobadas (27/11/2026; mapa principal v2 aprobado); Fases 3, 4 y 5 hechas y probadas por Claude (27/11 y 01/12/2026), pendientes de tu comprobación**; el resto aún no está implementado. Describe cómo añadir al mundo personajes controlados por la máquina (humanos, semihumanos, elfos, enanos y el guardián) que suben de nivel, usan armas y habilidades y pelean entre ellos, con la fauna y con el jugador, **sin romper lo que ya funciona y sin hundir el rendimiento**.

Cada fase se entrega por separado, con sus pruebas automáticas (las hace Claude), su lista de comprobación manual (la haces tú jugando), su medición de rendimiento y su commit. No se empieza una fase hasta que la anterior esté probada por los dos.

---

## Índice

0. Preparación: pruebas en el proyecto, medición base y **semilla fija**
1. Combate general (todo personaje es un "combatiente")
2. **Mundo fijo:** mapa guardado en archivo, diseñado contigo por iteraciones
3. Rendimiento: rejilla espacial, fondo pre-dibujado y nivel de detalle cerca/lejos de la cámara
4. Inteligencia del bot y navegación — primera raza: **Humanos**
5. Facciones, odio y relación con la fauna
6. Razas restantes: **Semihumanos**, **Elfos**, **Enanos** y **Guardián**
7. Cierre: balance con el simulador y documentación

Anexos: A) resumen de razas · B) presupuesto de rendimiento · C) preguntas abiertas · D) riesgos · E) características obligatorias del mundo

---

## Reglas comunes a todas las fases

1. **Nada cambia para el jugador** salvo lo que la fase añade a propósito. Toda la batería de pruebas existente debe seguir pasando al final de cada fase.
2. **Interruptor general:** una constante `NPC_ACTIVOS` (y un número máximo por raza) permite apagar los NPC sin tocar más código. Si algo va mal en una partida, se apaga y el juego queda como hoy.
3. **Medir antes y después:** cada fase compara su tiempo por fotograma con la línea base (ver Fase 0 y Anexo B). Si se pasa del presupuesto, la fase no se da por terminada.
4. **Semillas fijas en las pruebas:** los escenarios de prueba usan `random.seed(...)` para que los resultados sean repetibles.
5. **Commits pequeños:** al menos un commit por fase (y por paso grande dentro de la fase), con el formato de `reglas.md`.
6. **Documentación:** al cerrar cada fase se actualizan `CLAUDE.md`, la especificación (regla 3) y, si cambian valores, las tablas.

---

## Fase 0 — Preparación (sin cambios en el juego)

**Objetivo:** tener una red de seguridad antes de tocar el combate.

### Qué se hace
1. **Llevar las pruebas al proyecto.** Hoy las pruebas viven en la carpeta temporal de la sesión de Claude y se pueden perder. Se crea `pruebas/` en el proyecto con:
   - `pruebas/unitarias/`: las pruebas sin ventana ya escritas (Espectro, Disparo Venenoso, Corrosión, Palabras Malditas, Afortunado, vendedores y casa) más las de fases anteriores que se puedan recuperar.
   - `pruebas/humo/`: las pruebas del bucle real sin ventana (`humo_*`), que arrancan `mundo.iniciar_mundo` con eventos simulados.
   - `pruebas/ejecutar_todo.py`: lanza todo y muestra un resumen `N/N OK`. Se ejecuta con `SDL_VIDEODRIVER=dummy python -B pruebas/ejecutar_todo.py`.
2. **Medidor de rendimiento** `pruebas/rendimiento.py`: arranca el mundo sin ventana con semilla fija y recorre escenarios durante 30 s cada uno, midiendo el tiempo de cada fotograma:
   - **Centro:** casa del spawn, sin combate.
   - **Bosque:** junto a una manada de lobos, con combate (habilidades lanzándose).
   - **Lago:** orilla de un lago con cocodrilo.
   - **Caos:** muchas habilidades a la vez (Palabras Malditas, Estrella Ígnea, invocaciones).
   Para cada escenario guarda **media, percentil 95 y máximo** en `pruebas/rendimiento_base.json`.
3. **Línea base:** se ejecuta el medidor sobre el código actual y se apunta en este documento (tabla del Anexo B).
4. **Interruptor `NPC_ACTIVOS = False`** (todavía sin efecto).
5. **Semilla fija del mundo:** `SEMILLA_MUNDO` en `mundo.py`; el generador actual usa siempre la misma semilla, así el mapa sale idéntico en cada partida y las pruebas y mediciones son comparables. Es el paso intermedio hasta el mundo guardado de la Fase 2.

### Pruebas de Claude
- `ejecutar_todo.py` pasa entero sobre el código actual.
- El medidor da resultados estables: dos ejecuciones seguidas difieren menos de un 10 %.
- Con la semilla fija, dos arranques dan exactamente el mismo mapa (mismas rocas, lagos, árboles, arbustos y cuevas).

### Tu comprobación
- [ ] Ejecutar `python pruebas/ejecutar_todo.py` en tu equipo y ver `TODO OK`.
- [ ] Ejecutar `python pruebas/rendimiento.py` y anotar tus números (tu equipo puede ser más rápido o más lento que el de las pruebas).
- [ ] Empezar dos partidas: el mapa es el mismo en las dos.

**Terminada cuando:** las pruebas están en el proyecto, pasan en tu equipo y hay línea base.

### Resultado (27/11/2026)
- **Decisiones tuyas:** el mapa queda fijo también en las partidas normales (más adelante habrá un mapa principal y 4 extras, ver Fase 2); la semilla fija **solo el terreno** (lagos, rocas, árboles, arbustos, praderas, bosques y cuevas de oso con su entrada), y la fauna, los cofres y el botín siguen siendo aleatorios; las pruebas viejas se actualizan si lo que prueban sigue existiendo y se descartan si no; todas las pruebas y mediciones se hacen sin ventana.
- **Pruebas:** `pruebas/unitarias/` (29) y `pruebas/humo/` (22) recuperadas de las sesiones anteriores y puestas al día con los valores actuales (nivel máximo 40, 4 puntos por nivel, devolución del Gacha 10, todas las habilidades con potenciada, Paso 0 lineal 6→15 s, Disparo Veloz 8→25, la casa del spawn en el centro…). `python -B pruebas/ejecutar_todo.py` → **51/51 OK** (≈3 min). Cada archivo se puede ejecutar solo y nunca abre ventana.
- **Descartadas:** `test_gacha.py` y `test_gacha_cap.py` (el Gacha antiguo, sustituido; lo prueba el nuevo `test_gacha.py`) y `test_fase2_cap.py` (copia de `humo_coleccion.py`).
- **Pendiente (resuelto el 27/11):** la prueba del Autoapuntado con cada arma y habilidad fallaba en 3 casos; con tus respuestas se corrigieron y ahora es `pruebas/humo/humo_autoapuntado_total.py` (ver Anexo C, pregunta 14).
- **Semilla:** `SEMILLA_MUNDO` y `generar_terreno()` en `mundo.py`; las cuevas de oso las elige ahora el terreno (`fauna.marcar_cuevas`). Prueba nueva `test_semilla_mundo.py`.
- **Fallo encontrado y corregido:** en las cuevas con la entrada en diagonal, la boca, la salida del oso y el orbe de vida quedaban **dentro de la roca** (la roca es cuadrada), y el orbe de vida no se podía recoger. Ahora se calcula el borde real del cuadrado (`Oso.cueva_borde`). Prueba nueva `test_cuevas.py`.
- **Interruptor** `NPC_ACTIVOS = False` en `mundo.py` (sin efecto todavía).
- **Medidor:** `python -B pruebas/rendimiento.py` (≈2 min, sin ventana; `--base` guarda la línea base en `pruebas/rendimiento_base.json`). Dos ejecuciones seguidas difieren entre −6 % y +2 %. Además de los tiempos, muestra la actividad de cada escenario (enemigos heridos, proyectiles, invocaciones y habilidades) para comprobar que cada uno hace lo que dice. Línea base en el Anexo B.

---

## Fase 1 — Combate general ("combatiente")

**Objetivo:** que cualquier personaje (no solo el jugador) pueda moverse por el terreno, golpear, disparar, usar habilidades, recibir efectos y ser detectado, **sin cambiar en nada cómo juega el jugador**. Es la fase con más riesgo, por eso no añade NPC todavía.

### Qué hay que cambiar (y por qué)
Hoy `mundo.py` hace muchas cosas "solo para el jugador":

| Hoy (solo jugador) | Después (cualquier combatiente) |
|---|---|
| Golpe del arma: un bucle contra `enemigos` | `resolver_golpes_arma(combatiente, enemigos_de(combatiente))` |
| Proyectiles (`jugador.proyectiles`) contra `enemigos` | Proyectiles de cada combatiente contra *sus* enemigos |
| Ondas, cuchillas, explosiones, telarañas, auras: se recorre `jugador.habilidades` | Se recorren las habilidades de cada combatiente |
| `en_agua`, `en_agua_profunda`, daño del lago: solo el jugador | Para todo combatiente (necesario para el cocodrilo semihumano) |
| `vegetacion.actualizar(dt, jugador)`: oculto en arbusto, hierba venenosa, frutales | Para todo combatiente (necesario para los elfos) |
| La fauna solo mira si `jugador.detectable` | La fauna mira a todos los combatientes detectables cercanos |
| `Personaje.combustible`, sombras de anillo, efectos de Golpe de Suerte | Ya van por personaje; se revisa que no supongan "el jugador" |

### Cómo se hace
1. **Contexto del mundo:** un objeto `Contexto` con lo que hoy son variables locales de `iniciar_mundo` (rocas, vegetación, charcos, fauna, casa, maniquí, tumba, vendedores, lista de combatientes). Así las funciones nuevas no dependen de variables sueltas.
2. **Bucle por combatiente:** se extrae de `iniciar_mundo` una función `actualizar_combatiente(c, ctx, dt)` con exactamente lo que hoy se hace con el jugador (terreno, efectos, habilidades, arma, proyectiles, movimiento, empuje). El jugador pasa por esa misma función. **Primer paso: extraer sin cambiar nada** y comprobar que las pruebas siguen igual; **segundo paso:** permitir varios combatientes.
3. **Enemigos de cada uno:** `enemigos_de(c)` devuelve la lista de objetivos de ese combatiente. Para el jugador es exactamente la lista de hoy (maniquí, fauna cercana, vendedores, tumba).
4. **Controles separados de la acción ("intenciones"):** el teclado y el ratón ya no llaman directamente a las habilidades; producen intenciones (`mover_a`, `atacar`, `usar_habilidad(i)`, `mantener/soltar(i)`, `apuntar(objetivo)`, `ordenar_sombras(objetivo)`, `elegir_palabra(clave)`). El jugador las genera con teclado y ratón; un bot las generará con su inteligencia (Fase 4). Esto resuelve las habilidades manejadas con el ratón:
   - Invocaciones: `ordenar(punto/enemigo)` ya existe; el bot lo llamará directamente.
   - Palabras Malditas: el bot fija `palabra_pendiente` sin la ruleta.
   - Autoapuntado y cargas (Arco, Carga de Fuego, Regeneración): `iniciar_carga` / `soltar_carga` ya existen.
5. **Dibujo:** cada combatiente usa `Personaje.dibujar`; solo el jugador dibuja paneles, inventario, brújula y textos de XP.

### Pruebas de Claude
- **Regresión:** toda la batería de la Fase 0 pasa igual.
- **Equivalencia:** escenario con semilla fija (jugador contra maniquí y contra una manada, con cada arma y cada habilidad): mismos daños, mismas muertes y mismas posiciones antes y después de la extracción (se graba una "huella" del escenario y se compara).
- **Dos combatientes:** un segundo `Personaje` movido por script golpea al jugador con cada arma; lanza cada habilidad de daño contra el jugador; el jugador recibe daño, empuje y efectos (veneno, quemadura, corrosión, inmovilización…) igual que de un enemigo.
- **Terreno para todos:** un combatiente no jugador en el agua va más lento; en la zona profunda pierde vida; dentro de un arbusto queda oculto y la fauna no lo detecta.
- **Fauna:** un lobo persigue al combatiente no jugador más cercano y detectable.

### Tu comprobación
- [ ] Jugar 15 minutos normal (con varias armas y habilidades): todo se siente igual que antes.
- [ ] Probar en especial: Arco (cargar y disparar), Carga de Fuego, invocaciones con clic derecho, Palabras Malditas con la ruleta, Autoapuntado, inventario, Gacha, tienda del vendedor, morir y la tumba.
- [ ] Mirar que el juego no va más lento (no hay NPC todavía).

### Rendimiento
Sin NPC: **±0.5 ms** respecto a la línea base en todos los escenarios.

**Terminada cuando:** el juego es idéntico para el jugador y un combatiente de prueba puede pelear contra él.

### Resultado (27/11/2026)
> **Nota:** los bugs que señalaste ya están corregidos y probados: con **Invocar Lobos** se vuelve a poder apuntar (el maniquí estaba muerto; al revivir se fija bien), con **Sombra Araña** la orden con clic derecho ya no quita el Autoapuntado y **el veneno siempre te deja a 1 de vida** (también la hierba venenosa). Todas las pruebas se ejecutaron sin ventana: **56/56 OK**.

- **Hecho:** `Contexto`, `combatiente_golpes` / `combatiente_habilidades` / `combatiente_estado` (el jugador ya pasa por ellas), `actualizar_combatiente`, `enemigos_de`, `golpear_personaje`, `retirar_combatientes_muertos`; intenciones en `Personaje` (`mover_a`, `pulsar_ataque`, `mantiene_ataque`, `pulsar_habilidad`, `soltar_habilidad`, `ordenar_sombras`, `apuntar`, `elegir_palabra`); estados en `Personaje` (quemadura, corrosión, inmovilizado, dormido, huida); `vegetacion.actualizar_personaje`; la fauna ve a los demás combatientes; dibujo, parpadeo y cuerpos sólidos de todos.
- **Equivalencia:** `humo_equivalencia.py` (10 partidas con guion, las 6 armas y las 15 habilidades con sus potenciadas) da la **misma huella** que antes de la extracción: el juego hace exactamente lo mismo para el jugador.
- **Pruebas nuevas:** `test_combatientes.py` (un combatiente golpea al jugador con cada arma y le lanza las habilidades de daño; terreno; fauna; muerte), `humo_combatiente.py` (un bandido en el bucle real pelea con el jugador y muere), `test_veneno_no_mata.py`, y la del Autoapuntado completa pasa (`humo_autoapuntado_total.py`).
- **Fallos encontrados por el camino y corregidos:** (1) volver al menú y empezar otra partida con Palabras Malditas cerraba el juego al abrir la ruleta (fuente caducada); (2) el combustible de Desmantelar pegado a un personaje habría borrado el suyo propio (ahora `combustible_pegado`).
- **Rendimiento (sin NPC):** entre −3 % y +5 % respecto a la línea base en tres mediciones, lo mismo que el ruido entre ejecuciones de este equipo; el código nuevo por fotograma cuesta microsegundos.
- **Recompensas (tu respuesta del 27/11):** lo que remata un NPC (animales y vendedores) **no** te da XP ni monedas: cuenta quién dio el último golpe (`ultimo_golpe_npc`); lo prueba `test_combatientes.py`.
- **Pendiente para fases siguientes:** un NPC con Cuerpo de niebla ya sale al hueco libre como el jugador, pero los NPC todavía no tienen inteligencia (Fase 4).

---

## Fase 2 — Mundo fijo: mapa guardado y diseñado contigo

**Objetivo:** que el mundo sea **siempre el mismo**, guardado en un archivo, y que lo diseñemos juntos: tú das las indicaciones, yo las aplico, lo pruebas y repetimos hasta que te guste. Además deja preparadas dos mejoras de rendimiento que necesitan un mapa fijo: la rejilla de rutas guardada (Fase 4) y el fondo pre-dibujado (Fase 3).

### Qué se hace
0. **Mapa cuadrado de 17 700 × 17 700 px** (decisión del 26/11): la misma superficie que el círculo actual de radio 10 000, así la cantidad de fauna, los tiempos de viaje y las tablas del simulador no cambian. Un cuadrado no mejora los fps por sí mismo, pero encaja exacto en las rejillas, en la rejilla de rutas y en el fondo pre-dibujado por trozos (el círculo desperdicia ~21 % en las esquinas) y facilita describir el diseño (cuadrantes, bordes, esquinas). Hay que sustituir el límite circular (unas 55 referencias en `mundo.py`, `personaje.py`, `fauna.py`, `vegetacion.py`, `vendedores.py` y `habilidades.py`: movimiento, empuje, proyectiles, fauna, generación, vendedores, `sacar_a_hueco_libre`, dibujo del borde y la escala por área) por un límite cuadrado en un único sitio (`limite_mundo`), con la casa del spawn en el centro del cuadrado.
1. **Formato del mapa:** un archivo por mapa en `mapas/` (`mapas/principal.json`; más adelante **4 mapas extra** fijos, decisión del 27/11) con todo lo que hoy se genera al azar. El cargador, el validador, la vista previa y la rejilla de rutas trabajan con cualquier mapa, no solo con el principal:
   - Lagos (forma de nube, radio, zona profunda), rocas (posición, tamaño, si es cueva de oso), árboles (tipo y tamaño), arbustos (tipo: escondite, venenoso o frutal), praderas, bosques, madrigueras, cofres.
   - **Zonas con nombre** (polígonos o círculos): bosques élficos, norte del guardián, cuevas de enanos, zona de vendedores, zonas de caza por dificultad…
   - **Puntos de aparición** por raza y para la fauna (manadas, osos, cocodrilos, venados…).
   - Versión del formato, para poder cambiarlo sin romper mapas viejos.
2. **Cargador:** `mundo.py` crea el mundo leyendo el archivo en vez de generarlo. Si el archivo falta o está mal, avisa y usa el generador con la semilla fija (el juego nunca se queda sin mundo).
3. **Generador asistido** (`herramientas_mapa/generar_mapa.py`): parte del generador actual y aplica tus indicaciones como **reglas** ("bosque grande al noreste", "lago en el centro-oeste con isla", "cordillera de rocas al sur con dos pasos"…). Así no hay que colocar a mano 800 rocas y 1000 árboles: describes, se genera, y se retoca lo que haga falta. Lo que fijes a mano se respeta en las siguientes generaciones.
4. **Validador** (`herramientas_mapa/validar_mapa.py`): comprueba que el mapa cumple las **características obligatorias del Anexo E** (conectividad, pasillos, zonas de cada raza, densidades para el rendimiento…). Un mapa que no pasa el validador no se usa.
5. **Vista previa:** `herramientas_mapa/vista_previa.py` dibuja el mapa entero en una imagen (PNG) con las zonas, cuevas, lagos, puntos de aparición y la rejilla de rutas encima. Te paso la imagen en cada iteración para que no tengas que recorrer el mapa jugando para ver el diseño.
6. **Rejilla de rutas guardada:** una por mapa (`mapas/principal_rutas.bin`) con las celdas transitables (la usará la navegación de la Fase 4). Se recalcula solo cuando cambia el mapa.
7. **Personaje de inspección `ShadowGOD`** (personaje de pruebas, como `shadow498`): para revisar el mundo sin recorrerlo andando. Como mínimo, **ver el mapa desde más distancia** (alejar la cámara con zoom) y desplazarse rápido por él. Las características exactas las describirás tú más adelante (ver Anexo C); se implementa al principio de esta fase porque es la herramienta con la que revisarás cada versión del diseño. Solo existe con el nombre clave de pruebas y no afecta a las partidas normales.

### Cómo trabajamos el diseño (bucle de iteración)
1. Me das indicaciones (pueden ser generales o muy concretas, incluso un dibujo a mano alzada).
2. Aplico los cambios, paso el validador y te envío la **vista previa** con lo que cambió.
3. Lo pruebas jugando si hace falta (zona concreta, recorrido, sensación de tamaño).
4. Repetimos hasta que te guste. Cada versión aprobada se guarda con su commit (`mapas/principal.json` versionado), así siempre se puede volver a una anterior.

### Pruebas de Claude
- **Equivalencia:** el mundo cargado del archivo es idéntico al que se guardó (posiciones, tamaños y tipos de todo).
- **Arranque:** cargar el mapa tarda menos que generarlo hoy (0.32 s medido el 26/11).
- **Validador:** pasa con el mapa aprobado; falla, con un mensaje claro, en mapas de prueba rotos (una zona aislada, un pasillo demasiado estrecho, falta de cuevas…).
- **Toda la batería** (Fases 0 y 1) pasa con el mapa fijo.
- **Límite cuadrado:** nada (jugador, NPC, fauna, vendedores, proyectiles, empuje, `sacar_a_hueco_libre`) sale del cuadrado ni queda pegado al borde; la generación no coloca nada fuera; las esquinas son accesibles.
- **ShadowGOD:** el zoom y el desplazamiento rápido no cambian nada del mundo (es solo vista) y el rendimiento con la vista alejada se mide aparte (dibujar más superficie cuesta más; si hace falta, el fondo pre-dibujado o un mapa simplificado se usan a esa distancia).

### Tu comprobación
- [ ] Con **ShadowGOD**, alejar la vista y recorrer el mapa rápido para revisar cada versión.
- [ ] Revisar cada vista previa y decir qué cambiar.
- [ ] Recorrer el mapa aprobado: se puede llegar a todas partes y la distribución te gusta.
- [ ] Empezar dos partidas: el mundo es el mismo.

**Terminada cuando:** apruebas un diseño, pasa el validador y el juego lo carga siempre.

### Resultado (27/11/2026) — versión 1 del mapa, pendiente de tus indicaciones
- **Mapa cuadrado de 17 700 px:** `limite_mundo.py` (`LIMITE`) es el único sitio que define la forma del mundo; movimiento, empuje, proyectiles, cuchillas, generación, fauna, vendedores, `sacar_a_hueco_libre` y el dibujo del suelo y del borde ya usan el cuadrado. Nada se genera a menos de 300 px del borde.
- **Diseño por reglas** (`diseno_mapa.py`, `DisenoPrincipal`) con tus ideas: bosques pequeños por todas partes (34) y árboles casi por todo el mapa; un gran **bosque denso al sur** (elfos); **más praderas al este** (semihumanos); **más rocas, 7 montañas y 7 de las 12 cuevas al oeste** (enanos); **zona despejada del guardián al norte**, en el centro y junto al límite; **humanos en el norte**; lagos pequeños y **8 lagunas** (lagos grandes con zona profunda).
- **Archivo** `mapas/principal.json` (formato v1, una línea por objeto, cada objeto con su semilla para que su forma sea siempre la misma), **cargador** en el juego (si falta o está roto, avisa y genera con la semilla fija), **rejilla de rutas** `mapas/principal_rutas.bin` y **vista previa** `mapas/principal_vista.png` con cuadrícula A–J / 1–10 para que me digas los cambios ("en C4 un lago").
- **Validador:** pasa (12 cuevas separadas, 8 lagos profundos, 34 bosques, praderas, zona del guardián despejada, densidad máxima por pantalla 24 rocas / 75 árboles / 7 arbustos, 99,98 % de la tierra alcanzable con pasillos de 80 px desde la casa; solo quedan huecos pequeños aislados entre obstáculos, menores de 200 × 200 px). Falla con mensaje claro en mapas rotos (pocas cuevas, obstáculo junto al borde, guardián ocupado, zona encerrada, pasillo de 50 px).
- **Herramienta:** `python -B herramientas_mapa/generar_mapa.py [nombre] [semilla]` genera, valida, guarda y dibuja la vista previa (sin ventana).
- **ShadowGOD** (nombre `ShadowGOD` en la creación): no recibe daño, es invisible (nadie lo detecta), lo atraviesa todo, **se teletransporta al punto del clic**, acerca y aleja la vista con la **rueda del ratón**, las teclas **+ / −** o los **botones + / −** de la interfaz (8 niveles, de x1 al mapa entero), y muestra las **capas** (cuadrícula A–J / 1–10, zonas, puntos de aparición y cuevas) con **[V]** o el botón **Capas**. El zoom y las capas son solo vista (lo prueba `humo_inspector.py`). Coste de dibujo con la vista alejada: x1 ≈ 7 ms, x0.8 ≈ 13 ms, x0.6 ≈ 16 ms, x0.4 ≈ 24 ms (mundo real dibujado en un lienzo grande) y de x0.25 al mapa entero ≈ 8 ms (imagen del mapa).
- **Pruebas nuevas:** `test_mapa.py` (equivalencia del archivo, carga más rápida que la generación, validador con mapas rotos, límite cuadrado en las cuatro esquinas, respaldo sin archivo) y `humo_inspector.py`. La huella de `humo_equivalencia.py` se volvió a guardar a propósito (el mapa es otro).
- **Pendiente:** "lo que fijes a mano se respeta en las siguientes generaciones" aún no está hecho (hoy cada versión se genera entera con las reglas y la semilla).

### Versión 2 del mapa (27/11/2026, tus indicaciones sobre la vista previa)
- **Gran bosque de los elfos** en C10–H10 y la mitad de abajo de D9–G9 (unos 1100 árboles), con un **camino de 200 px** hasta la puerta **Entrada a la Aldea Élfica** (borde sur, entre E10 y F10).
- **Gran lago del este** en I8–J9: un solo lago de radio 1770 px, con zona profunda y sus cocodrilos, que **llega al borde** (sin la franja de 300 px).
- **Gran Montaña Antigua** en A4–A7: piedras especiales grises de 40 a 500 px, **indestructibles** (nada las rompe, el Cuerpo de niebla no las cruza y no pueden ser cuevas), que llegan al borde; un **paso de 250 px** lleva a su puerta (borde oeste, entre A5 y A6). Será el mapa de los enanos.
- **J5–J6 todo pradera**, con la puerta **Aldea Semihumana** (borde este, entre J5 y J6).
- **Puerta de la Ciudad Humana** en el borde norte, entre E1 y F1, con **2 guardianes con Mandoble**, uno a cada lado (puntos de aparición); el guardián pasa de 1 a 2 (Anexo A).
- Las **4 puertas** son arcos de piedra pegados al límite; al acercarse se ve su nombre con "(Próximamente)". Aún no funcionan: los mapas siguientes se harán cuando termine el desarrollo de este plan.
- El validador comprueba además que **se llega andando a cada puerta**, y la franja libre del borde no se exige en la montaña ni en el gran lago. Densidad máxima por pantalla: 46 rocas, 88 árboles, 8 arbustos. Formato del mapa v2 (piedras de montaña, zonas con casillas, puertas).
- El gran bosque cuenta como **2 bosques** para situar las manadas de lobos (si no, la mitad de las manadas acabarían en él).
- **Rendimiento:** la v2 tiene más objetos (2112 árboles, 1364 rocas con las piedras de la montaña). Dos arreglos sin cambiar nada del juego (la huella de equivalencia es idéntica): los arbustos descartan primero por su caja y el movimiento solo mira los obstáculos a menos de 400 px. Resultado frente a la línea base de la Fase 0: centro −3 %, lago +6 %, bosque +22 % y caos +24 % (16,2 y 23,8 ms; los escenarios caen en otros sitios del mapa nuevo). El resto lo resuelve la **Fase 3** (rejilla espacial, fondo pre-dibujado y nivel de detalle), que conviene hacer a continuación.


---

## Fase 3 — Rendimiento: rejilla espacial y nivel de detalle

**Objetivo:** que 19 personajes más los vendedores y la fauna quepan en el presupuesto de 16.7 ms por fotograma (60 fps).

Medición previa (26/11): mover 19 personajes con sus choques cuesta **~10 ms por fotograma** (2.3 ms en calcular obstáculos y 7.4 ms en moverlos), y hoy el juego ya usa 9–14 ms. Sin esta fase el juego bajaría a ~35–40 fps.

### Qué se hace
1. **Obstáculos estáticos en rejilla:** rocas, troncos, arbustos sólidos y paredes de la casa en una `RejillaEspacial` (ya existe para la vegetación). `obstaculos_para` y `mover` preguntan solo por las celdas cercanas en vez de recorrer las ~800 rocas y ~1000 árboles cada vez.
2. **Rejilla dinámica de personajes y fauna:** se rehace una vez por fotograma; sirve para "¿quién está cerca de mí?" (objetivos, solapamientos, auras, ondas) sin comparar todos con todos.
3. **Nivel de detalle (cerca / lejos):**
   - **Zona activa:** la vista de la cámara más un margen (≈ 1.5 pantallas). Dentro, simulación completa: se mueven, pelean y se ven.
   - **Fuera:** simulación **resumida** cada pocos segundos:
     - Se mueven por el mapa siguiendo su objetivo a grandes rasgos (sin choques finos).
     - Ganan XP por minuto según su nivel y su raza (tablas sacadas del simulador, que ya mide cuánta XP por minuto se gana en cada nivel).
     - Pueden morir con una probabilidad por minuto según su nivel y el peligro de la zona.
     - Gastan los puntos al subir de nivel como lo harían en la zona activa.
   - **Al entrar en la zona activa** el NPC "se materializa" en su posición resumida; si cae dentro de algo, sale al hueco libre más cercano (`sacar_a_hueco_libre`, ya existe para Espectro).
   - **Peleas lejos:** dos NPC hostiles en la zona resumida resuelven su pelea con una tirada según su poder (nivel, vida, daño estimado); el ganador se lleva la XP.
4. **Fondo pre-dibujado por trozos:** con el mapa fijo, el suelo, el agua, la flora acuática, las rocas, los troncos, la casa y el pasto se dibujan una vez en "trozos" (p. ej. 1024 × 1024 px) y en cada fotograma solo se pegan los trozos visibles. Lo que se mueve o cambia (personajes, fauna, copas que se desvanecen, rocas destruidas) se sigue dibujando encima; cuando algo del fondo cambia (una roca destruida, un lago evaporado) solo se redibuja su trozo. **Esta es la mejora real de fps del mapa fijo.**
5. **Límite de seguridad:** como mucho `MAX_NPC_ACTIVOS` (p. ej. 8) con simulación completa a la vez; si hay más en pantalla, los más lejanos pasan a una versión intermedia (se mueven y se ven, pero piensan menos a menudo).
6. **IA escalonada:** cada bot "piensa" (elige objetivo, ruta, habilidad) cada 0.2–0.5 s, repartidos entre fotogramas, no todos en el mismo.

### Pruebas de Claude
- **Rejilla:** `obstaculos_para` y `mover` dan exactamente los mismos resultados con la rejilla que sin ella (miles de posiciones al azar).
- **Fondo pre-dibujado:** la imagen del mundo con trozos es idéntica (píxel a píxel) a la dibujada como hoy en varias posiciones de cámara; destruir una roca o evaporar un lago actualiza su trozo. Sin NPC, el escenario **Centro** y el **Bosque** deben bajar de tiempo respecto a la línea base.
- **Rendimiento con NPC de prueba quietos o paseando** (todavía sin inteligencia):
  - 19 NPC lejos de la cámara: **≤ +1 ms**.
  - 8 NPC en pantalla paseando: **≤ +3 ms**.
- **Transición cerca/lejos:** un NPC que entra y sale de la zona activa 100 veces nunca queda dentro de una roca ni pierde su nivel, vida o equipo.
- **Simulación resumida:** en 1 h de juego simulada, la XP que gana un NPC lejos se parece (±20 %) a la que gana cerca.

### Tu comprobación
- [ ] Mirar el contador de rendimiento (se añade un indicador de ms por fotograma con una tecla de prueba) en el centro, en un bosque y en una pelea grande.
- [ ] Recorrer el mapa con [C]: los NPC (de prueba) aparecen en su sitio al acercarte, nunca dentro de rocas.

**Terminada cuando:** el presupuesto del Anexo B se cumple con NPC de prueba.

### Resultado (27/11/2026)
- **Rejilla de obstáculos** (`espacial.RejillaObstaculos`): rocas, paredes, troncos y arbustos por celdas de 256 px; mover, la vegetación de cada NPC y las copas visibles solo miran lo cercano. Da exactamente lo mismo que recorrer las listas (5000 zonas al azar, también tras destruir rocas y árboles y tras reaparecer un frutal) y se rehace sola cuando algo cambia.
- **Fondo por trozos** (`espacial.FondoPorTrozos`, trozos de 512 px dibujados con 128 px de margen, hasta 96 en memoria): suelo, casa, agua, rocas, pasto, flores y la base de los árboles. **Idéntico píxel a píxel** al dibujo directo en 5 posiciones de cámara; destruir una roca o evaporar agua redibuja su trozo. Para conseguirlo, lo que se dibuja en el fondo redondea siempre igual (`vegetacion.a_pixel`): antes un árbol podía moverse 1 px según la cámara.
- **Arreglos sin cambiar el juego:** arbustos y lagos descartan primero por su caja; la Estrella Ígnea en vuelo solo mira los árboles y arbustos que puede tocar. La huella de equivalencia sigue idéntica.
- **Rendimiento sin NPC** frente a la línea base de la Fase 0: **centro −28 %, bosque −11 %, lago −17 %, caos −27 %** (8,3 / 11,8 / 8,6 / 14,1 ms). El caos de habilidades ya va a 60 fps.
- **Nivel de detalle** (`mundo.actualizar_otros_combatientes`): zona activa = la vista agrandada al doble; dentro, los `MAX_NPC_ACTIVOS` (8) más cercanos al jugador van completos y el resto "intermedio" (se mueven y se ven, piensan 3 veces menos); fuera, **simulación resumida** cada 2 s (avanzan hacia su destino sin choques, ganan la XP por minuto de su nivel y pueden morir según el peligro de la zona) y al volver **se materializan** en un hueco libre (100 de 100 veces fuera de las rocas, sin perder nivel, vida ni equipo).
- **IA escalonada:** cada NPC tiene un `cerebro` que piensa cada 0,2–0,5 s con desfase (nunca más de 4 de 12 en el mismo fotograma).
- **Presupuesto con NPC de prueba** (pasean, sin inteligencia), en `pruebas/rendimiento.py`: **19 NPC lejos +0,14 ms** (≤ +1) y **8 NPC en pantalla +1,96 ms** (≤ +3). Para que cupiera: la fauna de la zona activa se busca una vez por fotograma para todos los NPC, los arbustos de cada NPC salen de la rejilla y el nombre de cada personaje se renderiza una sola vez.
- **Indicador [P]:** ms por fotograma (media del último segundo) y fps, en verde por debajo de 16,7 ms.
- **Valores provisionales** (se calibran en la Fase 7): XP por minuto lejos según el nivel (2,46 / 10,34 / 11,05 / 14,5, sacada de la simulación del 24/11) y 5,9 muertes cada 134 min multiplicadas por el peligro de la zona (×0,5 en el centro a ×1,5 en el borde).
- **Pendiente para las fases que lo necesitan:** comparar la XP lejos con la de cerca (±20 %) cuando los NPC cacen (Fase 4); gastar los puntos en la simulación resumida (Fase 4, con su inteligencia); peleas resueltas por tirada entre NPC hostiles lejos (Fase 5, facciones); el presupuesto con NPC **peleando** (Anexo B) se mide con la inteligencia (Fase 4).

---

## Fase 4 — Inteligencia del bot y navegación (primera raza: Humanos)

**Objetivo:** bots que se mueven por el mapa sin atascarse, cazan, huyen, se curan, suben de nivel y usan sus armas y habilidades. Se estrena con los **Humanos** porque no odian a nadie (solo se defienden): es la raza más sencilla para probar.

### Navegación
- **Rejilla de paso** gruesa (celdas de ~40 px), **cargada del archivo del mapa** (Fase 2) y actualizada si se destruye un obstáculo, marcando rocas, troncos, paredes de la casa, arbustos sólidos y la zona profunda de los lagos (el agua normal se puede cruzar, pero cuesta más).
- **Ruta con A\*** sobre esa rejilla, calculada solo cuando hace falta (nuevo destino, o el bot no avanza) y guardada; el bot sigue los puntos de la ruta.
- **Antiatascos:** si en 1 s no avanza, recalcula la ruta; si sigue igual, se sale al hueco libre más cercano.
- **Coste controlado:** como mucho unas pocas rutas nuevas por fotograma (cola de peticiones).

### "Cerebro" (máquina de estados)
| Estado | Qué hace | Cuándo cambia |
|---|---|---|
| Explorar | Camina hacia zonas con presas de su nivel | Ve una presa que puede ganar → Cazar |
| Cazar | Se acerca, usa habilidades y el arma | Gana → Explorar · vida < 30 % → Huir |
| Huir | Se aleja; usa Destello, Paso 0, Palabras (Huye/Sal volado)… | A salvo → Curarse |
| Curarse | Busca frutales / espera a regenerar / Regeneración Inversa | Vida alta → Explorar |
| Defenderse | Si alguien le golpea, contraataca o huye según su poder | Agresor muerto o lejos → anterior |

- **Elegir presa:** la misma idea que el simulador (XP esperada / tiempo, evitando lo que le ha matado antes), con lo que ve a su alrededor.
- **Habilidades:** reglas por habilidad (cuándo lanzar Disparo Veloz, cuándo cargar el Arco o la Carga de Fuego, cuándo invocar y a quién ordenar, qué palabra pronunciar, cuándo encender Reforzamiento…). Se reutiliza la lógica del simulador.
- **Subir de nivel:** reparte los puntos con una de las políticas del simulador (tanque, daño, equilibrado, habilidades).

### Humanos
- **6** en el mapa, estadísticas iniciales normales (vida 30 · fuerza 2 · velocidad 1 · cadencia +0 · energía 100 · escudos 0), cualquier arma y cualquier habilidad (3 al azar).
- **Sin odio:** no empiezan peleas con otros personajes; si les golpean se defienden.
- Suben de nivel con la XP real de lo que cazan.
- **Si muere:** reaparece en un punto al azar desde el nivel 1.

### Pruebas de Claude
- **Navegación:** desde 200 puntos al azar a 200 destinos al azar, el bot llega en el 98 % de los casos sin quedarse atascado más de 3 s; nunca atraviesa rocas ni paredes.
- **Cada arma y cada habilidad usada por un bot** en un escenario fijo: sin errores, hace daño y respeta costes y recargas (incluidas las potenciadas).
- **Ciclo de vida:** un humano caza, sube de nivel, muere y reaparece al nivel 1 en otro punto.
- **Defensa:** un humano al que golpeas se defiende; si no le haces nada, te ignora.
- **Rendimiento:** 6 humanos activos en pantalla peleando: **dentro del presupuesto** (Anexo B).
- **Prueba de resistencia:** 30 min de juego acelerado sin ventana con los 6 humanos: sin errores ni fugas de memoria.

### Tu comprobación
- [ ] Seguir a un humano un rato con [C]: caza, huye cuando va mal y no se queda atascado en rocas ni en lagos.
- [ ] Golpear a un humano: se defiende. No golpearle: te ignora.
- [ ] Ver a un humano usar habilidades vistosas (Estrella Ígnea, Palabras Malditas, Onda Sonora) sin cosas raras. (Desde el 02/12 los NPC no usan invocaciones.)
- [ ] Partida larga (30–60 min): el juego no se vuelve más lento con el tiempo.

**Terminada cuando:** los humanos viven en el mapa de forma creíble y el rendimiento aguanta.

### Resultado (27/11 y 01/12/2026)
- **Código** (27/11): `navegacion.py` (rejilla de paso de 40 px cargada del mapa, A\* con ruta parcial, cola de 2 rutas por fotograma, antiatascos), `cerebro.py` (`CerebroBot`: Explorar, Cazar, Huir, Curarse, Defenderse; reglas por habilidad; puntos con 4 estilos; una potenciada en el nivel 20; regeneración fuera de pelea) y `humanos.py` (6 humanos, reaparecen a los 5 min al nivel 1, recompensa y "asesino"). `NPC_ACTIVOS` encendido. Lo que remata un NPC da la XP al NPC y su especie se repone 5 veces más rápido.
- **Arreglos del 01/12** (salieron al medir):
  - **Los bots golpeaban al aire:** su alcance de arma (55/70/85/40 px más el radio de la presa) era casi el doble del real. Medido con las hitboxes del golpe: Ligera 31, Larga 41, Mandoble 53, Dagas 25 px hasta el borde de la presa. Ahora aciertan.
  - **Niveles de presa medidos con duelos** (`pruebas/duelos_npc.py`, humanos reales contra un animal): el jabalí les gana casi siempre hasta el nivel 16, el lobo solitario se gana desde el 8 cuerpo a cuerpo y desde el 3 a distancia, zorros y venados solo a distancia desde el 1. Antes la tabla dejaba a los humanos sin arco ni habilidades a distancia **sin nada que cazar** en los niveles 1–9.
  - **Explorar rastrea presas** de su nivel a 4000 px (el 75 % de las veces; antes siempre al azar) y **hambre**: sin ganar XP se atreve con presas 1 nivel más fuertes por minuto (hasta +10), para que nadie se quede atascado en el nivel 1.
  - Las **invocaciones cazan** con él las presas que huyen; Carga de Fuego y los disparos apuntan solos al usarse (antes solo al llegar al alcance del arma); mientras carga el Arco o la Carga de Fuego sigue usando el resto de habilidades; recorre sus habilidades en orden al azar.
  - **Energía:** guarda la de su habilidad de huida (Destello, Paso 0, Reforzamiento) y, con arma cuerpo a cuerpo, la de sus habilidades de cerca (Aura, Burst, Onda) mientras se acerca. Huyendo canaliza Regeneración Inversa si nadie está a 250 px. Con eso usan Regeneración Inversa y Paso 0, que antes nunca usaban.
  - La XP de la simulación resumida se acumula en centésimas (con poca XP por paso se perdía hasta un 6 % por redondeo).
- **Pruebas:** `test_fase4.py` (fauna rematada por NPC, humanos, cerebro, asesino), `test_navegacion.py` (200 rutas: ≥ 98 % llegan, ninguno atascado más de 3 s, nunca pisan rocas) y `humo_bots.py` (6 armas y 15 habilidades usadas por bots, normales y potenciadas, pasando por Defenderse, Huir y Curarse). Las pruebas de humo anteriores arrancan con `npc=False`.
- **Rendimiento** (`pruebas/rendimiento.py`, escenarios nuevos `pelea0/4/6/8`: humanos de nivel 15 con cerebro cazando lobos que se reponen, todos en el mismo sitio; `pelea0` es el mismo sitio sin humanos): **4 humanos peleando p95 12,4 ms** (≤ 16), **6 → 12,4 ms** y **8 → 15,3 ms** (≤ 16,7); de media +0,1 / +0,8 / +2,9 ms frente a `pelea0`. El resto sigue por debajo de la línea base (centro −31 %, bosque −29 %, caos −31 %). Batería completa: 62/62.
- **Resistencia** (`pruebas/resistencia_npc.py`, bucle real, 6 humanos con simulación completa en todo el mapa): **30 min de juego sin errores**, memoria estable (+3 MB en la segunda mitad), el fotograma no se vuelve más lento (8,2 → 8,4 ms), 41 subidas de nivel (del 3 al 13). Desde los niveles 10, 15 y 20: sin errores ni fugas; un humano muere y reaparece a los 5 min.
- **XP lejos ≈ cerca (pendiente de la Fase 3):** con simulación completa los humanos ganan 2,56 XP/min hasta el nivel 9 (el jugador simulado 2,46), 5,55 en el 10–14, 5,25 en el 15–19 y 5,14 desde el 20 (el jugador 10–14,5). `XP_POR_MINUTO_RESUMEN` usa ya esas cifras y `MUERTES_POR_MINUTO_RESUMEN` pasa a 1 cada 350 min (lo medido); la resistencia comprueba el ±20 % en cada tramo con datos. Se revisan en la Fase 7.
- **Para la Fase 5:** las habilidades de área de un humano (Onda Sonora, Estrella Ígnea, Explota…) también dañan a otros humanos cercanos, que entonces se defienden de él: en las peleas de prueba un humano mató a otro así. Lo resuelven las facciones (`enemigos_de`).

---

## Fase 5 — Facciones, odio y relación con la fauna

**Objetivo:** que las razas se odien con las probabilidades que diste y que cada una tenga su relación especial con la fauna.

### Odio
- **Matriz de odio** por raza (porcentaje hacia cada otra raza), en un único sitio del código para poder ajustarla.
- **Cómo funciona:** cuando dos personajes que se pueden odiar están a la vista (≈ 400 px) y ninguno está ya peleando, cada cierto tiempo (p. ej. cada 5 s) se tira el porcentaje de odio; si sale, empiezan a pelear "sin razón".
- **Defensa:** cualquier personaje golpeado considera enemigo a su agresor durante un tiempo (se reutiliza la idea de `marcar_agresor` de los anillos de sombra).
- **El jugador** cuenta como humano para el odio de las demás razas.

### Relación con la fauna
| Raza | Regla |
|---|---|
| Elfos | Solo atacan a animales hostiles (no a pasivos ni neutrales). |
| Enanos | No atacan osos y los osos no los atacan. |
| Guardián | Ningún animal lo ataca. |
| Resto | Como el jugador. |

Se implementa con dos filtros: "¿a quién puede atacar este personaje?" y "¿a quién puede atacar este animal?".

### Pruebas de Claude
- **Probabilidades:** con 10 000 encuentros simulados, la frecuencia de peleas espontáneas se ajusta al porcentaje de la matriz (±2 %).
- **Casos fijos:** un oso pasa junto a un enano sin atacarlo; un elfo no ataca a un venado pero sí a un lobo; ningún animal ataca al guardián.
- **Defensa y memoria:** golpeado, se defiende; pasado el tiempo de memoria, deja de perseguir.

### Tu comprobación
- [ ] Observar encuentros entre razas: se pelean más las que más se odian.
- [ ] Ver un enano junto a un oso sin pelear.

**Terminada cuando:** las relaciones se comportan según la matriz.

### Resultado (01/12/2026)
- **`facciones.py`** reúne todo lo ajustable: la matriz `ODIO` (los semihumanos odian según su tipo; el odio "hacia semihumanos" de elfos y enanos vale igual para los 4 tipos), `ODIO_CADA` (5 s), `ODIO_DISTANCIA` (400 px), los animales hostiles y los dos filtros: `puede_atacar_animal` (elfos solo hostiles, enanos nunca osos) y `animal_puede_atacar` (nadie al guardián, el oso no a los enanos). El jugador cuenta como humano.
- **Encuentros** (`mundo.actualizar_odio`, cada 5 s): un NPC que no pelea y ve a alguien de otra raza que tampoco pelea tira su odio; si sale, lo toma por agresor y va a por él (el otro se defiende al recibir el golpe). Mientras le sigue golpeando no lo olvida; si deja de alcanzarlo, a los 6 s (`AGRESION_MEMORIA`) lo deja.
- **Sin fuego amigo** (tu respuesta): las armas y habilidades de un NPC no hieren a los de su raza; al jugador sí (y un humano se defiende de él).
- **Tus sombras** (tu respuesta): un NPC solo las ataca si le atacan. Si te hiere en tu turno una sombra tuya pegada a él y tú estás a más de 120 px, se defiende de la sombra; si la sombra lo remata, la recompensa es tuya. El maniquí, los vendedores y la tumba nunca son sus enemigos.
- **Peleas lejos de la cámara** (pendiente de la Fase 3): dos NPC resumidos que se ven y se odian se resuelven con una tirada según su poder (vida máxima × fuerza): el perdedor muere y el ganador gana 2 × su nivel de XP y queda herido en proporción.
- **Pruebas** (`test_fase5.py`): 10 000 tiradas por pareja de la matriz (todas dentro de ±2 %), 10 000 encuentros reales elfo-humano (30,0 %), casos fijos (lejos, misma raza, ya peleando, humanos sin odio), Onda Sonora de un humano que daña al elfo y no al otro humano, oso que ataca a un humano y no a un enano, lobo solitario que nunca ataca al guardián, elfo que no caza venados, enano que no ataca osos, defensa y olvido a los 6 s, sombras y peleas lejos (el más fuerte gana el 90 %, esperado 89 %).
- **Hoy solo hay humanos**, que no odian a nadie: en partida todavía no verás peleas espontáneas. Las razas que odian llegan en la Fase 6, y tu comprobación de esta fase se hace con ellas.

---

## Fase 6 — Razas restantes

Se añaden **una a una**, cada una con su commit, sus pruebas y su comprobación manual. Todas usan el combate, el rendimiento, la inteligencia y el odio de las fases anteriores; solo cambian estadísticas, equipo, aparición y reglas propias.

### 5.1 Semihumanos (4, uno de cada tipo)
Comunes: habilidades **al azar y fijas** (no las cambian), **nivel máximo 20**, y al llegar al 20 **una de sus habilidades al azar pasa a potenciada**.

| Tipo | Armas | Vida | Fuerza | Velocidad | Cadencia | Energía | Escudos | Odio (humano / elfo / enano) | Regla propia |
|---|---|---|---|---|---|---|---|---|---|
| Lobo | Cualquiera salvo Arco y Escudo | ~~50~~ **35** | ~~4~~ **3** | 2 | +0 | 50 | ~~10~~ **0** | 40 % / 0 % / 5 % | — |
| Conejo | Espada Ligera o Dagas | ~~10~~ **20** | ~~2~~ **2.5** | 4 | +0 | 50 | 0 | 5 % / 0 % / 5 % | — |
| Oso | Espada Ligera, Espada Larga o Escudo | 80 | ~~4~~ **5** | ~~−1~~ **0.8** | ~~+4~~ **+1** | 30 | 20 | 20 % / 0 % / 5 % | — |
| Cocodrilo | Espada Larga o Dagas | ~~50~~ **40** | 2 | 1 | +0 | 50 | ~~40~~ **25** | 20 % / 0 % / 5 % | Velocidad ×3 en el agua |

*Valores en negrita: balance del 01/12/2026 (ver Resultado 6.1). "Escudos" es a la vez el escudo físico y el mágico.*

#### Resultado 6.1 (01/12/2026)
- **`semihumanos.py`**: `TIPOS` (armas y estadísticas), `crear_semihumano(tipo, punto, rng)` y la población (la de los humanos, ahora genérica: `PoblacionHumanos(..., crear, reaparicion)`), uno de cada tipo en los 4 puntos `Semihumanos` del mapa (al este); reaparecen a los 5 min al nivel 1 en uno de ellos. `Personaje.nivel_maximo` (20) y `Personaje.factor_agua` (cocodrilo ×3; los demás se frenan como siempre).
- **Balance** (pediste equilibrarlos según sus características): con los valores del plan el oso no se movía (velocidad 1 − 1 = 0) y su cadencia +4 equivalía a 40 puntos de mejora. En 160 duelos por tipo contra jabalí y lobo solitario (niveles 1, 5, 10 y 15, `pruebas/duelos_npc.py --npc tipo`) ganaban: lobo 72 %, cocodrilo 60 %, oso 43 %, conejo 28 % (humano 36 %). Tras el ajuste de la tabla: **lobo 48 %, oso 48 %, cocodrilo 53 %, conejo 44 %**, cada uno con su carácter (lobo rápido y agresivo, conejo frágil y muy rápido, oso lento y duro, cocodrilo acorazado y veloz en el agua).
- Matar a un semihumano te da lo mismo que un humano (2 × nivel de XP, 5 + nivel monedas) pero **no suma "asesino"** (eso es solo por humanos). La brújula de prueba marca el semihumano más cercano con una "S".
- **Pruebas:** `test_semihumanos.py` (4 en sus puntos, uno de cada tipo, estadísticas, armas permitidas en 500 creaciones, nivel máximo 20 con una potenciada, cocodrilo ×3 en el agua, reaparición con estadísticas iniciales); el odio por tipo ya lo cubre `test_fase5.py`.

### 5.2 Elfos (4)
- Solo **Arco**; habilidades al azar y fijas; vida 80 · fuerza 5 · velocidad 1 · cadencia +0 · energía 200 · escudos 0.
- **Nivel máximo 30**; una potenciada al azar en el 20 y ninguna más.
- Odio: humano 30 % · enano 20 % · semihumano 0 %.
- Solo atacan animales hostiles.
- **El 80 % aparece en bosques** y se esconde entre arbustos (usa el sistema de "oculto" de la Fase 1).

#### Resultado 6.2 (01/12/2026)
- **`elfos.py`**: `crear_elfo` (Arco, estadísticas del plan, nivel máximo 30), `elegir_punto` (el 80 % nace en el centro de un arbusto de bosque —130 posibles en el mapa principal—, el resto en sus 4 puntos del sur) y `CerebroElfo`, el cerebro de siempre con los arbustos:
  - **Explorando** va a menudo (60 %) a esconderse en un arbusto a 1500 px como mucho y espera dentro de 15 a 40 s.
  - **Emboscada** (decidido el 01/12, a falta de tu respuesta: atacan desde el arbusto): escondido solo va a por lo que se pone a 280 px y le dispara con el arco cargado al máximo sin salir.
  - **Huyendo** corre al arbusto más cercano (600 px) y se queda dentro: los animales no lo ven.
  - Solo cazan animales hostiles (ya en la Fase 5). La hierba venenosa no les sirve de escondite.
- **Balance:** con los valores del plan ganan el 78 % de los duelos contra el lobo solitario (niveles 1-15; los semihumanos 61-96 %, el humano 56 %): no hizo falta tocarlos. Contra el jabalí no se mide porque no lo cazan.
- **Pruebas:** `test_elfos.py` (estadísticas, nivel 30, 79 % de 2000 nacimientos en bosque, ocultos al nacer, se esconden explorando y esperan, emboscada a 230 px sin salir del arbusto, no salen a por presas lejanas escondidos, huyen a un arbusto). `duelos_npc.py --npc elfo`.

### 5.3 Enanos (4)
- **Espada Larga o Mandoble**; habilidades al azar y fijas; vida ~~120~~ **100** · fuerza ~~4~~ **3.5** · velocidad 1 · cadencia +0 · energía 50 · escudos ~~30~~ **20** (balance del 01/12).
- **Nivel máximo 30**.
- Odio: humano 10 % · elfo 30 % · semihumano 10 %.
- No atacan osos y los osos no los atacan.
- **Aparecen en cuevas de oso** (no se quedan en ellas).

#### Resultado 6.3 (01/12/2026)
- **`enanos.py`**: `crear_enano` (Espada Larga o Mandoble, nivel máximo 30, una potenciada al azar en el 20 —lo confirmaste—) y `elegir_punto`: nacen a la salida de una cueva de oso al azar (17 en el mapa, en celda libre) y enseguida se van a explorar. Los osos no les atacan ni ellos a los osos (Fase 5).
- **Balance:** con los valores del plan (vida 120, fuerza 4, escudos 30) ganaban el 82 % de los duelos contra jabalí y lobo solitario, muy por encima del resto (semihumanos 44–53 %, elfos 78 % solo contra el lobo). Quedan en **vida 100, fuerza 3.5, escudos 20**: 75 %. Siguen siendo los más duros (tanques con armas pesadas).
- **Pruebas:** `test_enanos.py` (estadísticas, armas, nivel 30 con potenciada, nacen junto a las cuevas en celda libre, se alejan a explorar, reaparecen en una cueva). `duelos_npc.py --npc enano`.

### 5.4 Guardianes (semidioses, ~~1~~ **2**)
- **Mandoble al máximo**, sin habilidades; vida 999 · fuerza 9 · velocidad ~~1~~ **70 px/s con el Mandoble fuera** · cadencia ~~+4~~ **+2** · energía 0 · escudos 999.
- **No sube de nivel.** Sin odio: solo se defiende si le golpean.
- Ningún animal lo ataca. ~~Suele estar en el norte del mapa.~~ **Dos, uno a cada lado de la puerta norte, protegiéndola siempre; no se mueven de ahí salvo que les golpeen. El doble de grandes que el jugador y con el Mandoble siempre desenfundado** (tus indicaciones del 02/12).

#### Resultado 6.4 (02/12/2026)
- **`guardian.py`**: `crear_guardian` (tamaño 2 = radio 40, el doble que el jugador; Mandoble al nivel máximo, desenfundado y sin desgaste; nivel máximo 1), `elegir_punto` (cada uno siempre en su puesto: los 2 puntos `Guardian` del mapa, a 160 px a cada lado de la puerta norte) y `CerebroGuardian`:
  - **Guardia:** quieto en su puesto mirando al sur, con el arma fuera. No caza ni explora.
  - **Defenderse (en equipo):** si golpeas a uno van **los dos** a por ti durante **15 s** desde el último golpe, sin alejarse más de **800 px** de su puesto; luego vuelven.
  - **Bloquear:** a un **asesino** (asesino 100 o más) que se acerca a 500 px de la puerta le cierran el paso: se ponen hombro con hombro delante de ella, mirándole, sin atacarle. Si es **Hereje** no se lo cierran. Aún no hay Ciudad Humana: `guardian.puede_pasar(jugador)` queda listo para cuando la puerta funcione.
  - Lejos de la cámara vuelve a su puesto, no muere por el peligro de la zona y no pelea.
- **Cadencia +2** (en vez de +4) y **se pueden matar**: matar a uno da **200 XP, 200 monedas y el título Hereje**; reaparece en su mismo puesto a los **5 min**. Fuera de pelea se regenera como los demás NPC (3 % de la vida por segundo): hay que matarlo de una vez.
- **Título Hereje** (`titulos.py`): los vendedores te cobran un **+30 %**. Se quita **pasada 1 hora de juego** (desde el último guardián que mataste) o si **mueres y pierdes la tumba** (caduca sin recuperarla); morir y recuperar la tumba no lo quita. Se ve en la ficha del personaje con el tiempo que le queda.
- **Alcance y velocidad:** su Mandoble (por su tamaño) golpea hasta 80 px de centro a centro; con el arma fuera camina a **70 px/s** (un jugador de nivel 1 va a 60).
- **NPC sin Artes de las Sombras** (02/12): ni humanos, ni semihumanos, ni elfos, ni enanos pueden salir con Invocar Conejos, Invocar Lobos ni Sombra Araña (`habilidades.ARTES_DE_LAS_SOMBRAS`, `habilidades.HABILIDADES_NPC`).
- **Pruebas:** `test_guardian.py` (2 en sus puestos a cada lado de la puerta, tamaño, estadísticas, Mandoble al máximo sin desgaste, no sube de nivel, sin odio y sin ataques de animales, 20 s quieto, persiguen los dos y hieren al agresor a 70 px/s, lo dejan a los 15 s o a 800 px y vuelven, cierran el paso a un asesino sin atacarle y no a un Hereje, resumido vuelve y no muere, recompensa, reaparece en su puesto); `humo_hereje.py` (precios +30 %, 1 hora, en el bucle real: matar a un guardián da el título, morir no lo quita, perder la tumba sí); `test_fase4.py` (1000 humanos y 500 de cada otra raza sin Artes de las Sombras).

### Regla común de muerte
Si muere cualquier NPC, **reaparece en un punto al azar** (según su raza: bosque, cueva, norte…) con sus estadísticas iniciales.

### Pruebas de Claude (por raza)
- Aparece con estadísticas, armas permitidas y habilidades correctas (1000 apariciones al azar).
- Respeta su nivel máximo; en el 20 desbloquea exactamente una potenciada (cuando corresponde).
- Su regla propia funciona (cocodrilo ×3 en agua, elfos ocultos en arbustos, enanos y osos, guardián intocable por la fauna).
- Reaparece bien al morir.
- Rendimiento con todas las razas a la vez dentro del presupuesto.

### Tu comprobación (por raza)
- [ ] Encontrar uno con [C] y ver que se comporta según su raza.
- [ ] Pelear con él: la dificultad es razonable para su nivel.

---

## Fase 7 — Cierre: balance y documentación

- **Simulador:** se amplía para incluir a los NPC (como peligro y como competencia por la XP) y se mide de nuevo cuánto se tarda en llegar al 20 y al 30.
- **Ajustes** de cantidades, odio y estadísticas según lo medido y lo que veas jugando.
- **Documentación:** especificación, `CLAUDE.md`, `Fauna.md` (relaciones con las razas), un `Razas.md` nuevo con las fichas de cada raza y una lista de comprobación final.

### Avance (02/12/2026)
- **Ningún NPC usa las Artes de las Sombras** (humanos, semihumanos, elfos y enanos): `habilidades.HABILIDADES_NPC`.
- **XP de los NPC recalibrada** sin invocaciones (`pruebas/resistencia_npc.py --semilla`, 6 partidas de 30 min de juego con simulación completa, sin errores ni fugas): nv1–9 **1,38** XP/min (media de 3 semillas: 0,87 / 1,50 / 1,74), nv10–14 **4,32**, nv15–19 **2,62**, nv20+ **5,64** (antes 2,56 / 5,55 / 5,25 / 5,14). Muertes: 9 en 1080 humano-min → `MUERTES_POR_MINUTO_RESUMEN` = 1/120 (antes 1/350). El margen de la resistencia pasa a ±40 %, porque entre semillas varía ±37 % según las armas y habilidades que les tocan.
- **Lectura:** un NPC que no muere tarda **~6,6 h en llegar al nivel 20** y ~15 h al 30 (el jugador simulado: 2,2 h al 20). El tramo 15–19 es el más lento (2,62 XP/min, una sola semilla: los 6 humanos se quedaron en el 15 toda la partida); hay que revisar qué presas eligen en ese tramo.
- **Pendiente:** el simulador de progresión del jugador del 24/11 (10 000 partidas) no está en el repositorio, así que no se puede "ampliar" tal cual. Propuesta: medir al jugador en el bucle real con el cerebro de un humano y los 20 NPC presentes, y comparar con un mundo sin NPC.

### Nivel 15 y cacerías que no compensan (02/12/2026)
- **Diagnóstico** (12 min de juego desde los niveles 1, 10 y 15, contando estados y presas): en el 15 los humanos pasaban hasta el **76 % del tiempo cazando**, sobre todo venados y zorros que casi nunca alcanzan (65 cacerías de venado para 11 presas). Los osos (15 XP) están casi siempre dentro de su cueva y los cocodrilos en la zona profunda, así que no son cazables; el jabalí se abre en el 16.
- **Cambio en `cerebro.py`:** cada cerebro **aprende el éxito de sus cacerías** por especie (`exito_caza`, empieza en el 50 % y se conserva al reaparecer) y elige por XP × éxito / distancia. Además **no caza lo que no compensa a su nivel**: lo que da de media menos de `XP_ESPERADA_POR_NIVEL` (0,04) × su nivel; con hambre el mínimo baja hasta 0.
- **Efecto** (misma semilla, antes → después): nivel 15 semilla 7: 1,57 → **3,24** XP/min; nivel 15 semilla 4040: 2,36 → 2,33; nivel 10: 3,36 → 3,24; nivel 1: 1,18 → 1,08. Arregla el caso atascado y no empeora los demás de forma apreciable (son partidas cortas de una semilla).

### Cuánto estorban los NPC (02/12/2026)
- `resistencia_npc.py --solo-humanos` (opción de mundo `config["npc_razas"]`) deja solo a los humanos. Comparación de 20 min de juego con las mismas semillas, humanos como "jugador simulado":

| Partida | Con todas las razas | Solo humanos |
|---|---|---|
| Nivel 1, semilla 4040 | 0,94 XP/min, 1 muerte | 3,04 XP/min, 0 muertes |
| Nivel 1, semilla 7 | 0,44 XP/min, 3 muertes (las 3 por otros personajes) | 0,37 XP/min, 0 muertes |
| Nivel 10, semilla 4040 | 5,51 XP/min, 1 muerte (por otro personaje) | 3,36 XP/min, 0 muertes |

- **Lectura:** la diferencia entre partidas (armas y habilidades al azar) es mayor que el efecto de las demás razas, así que con estos datos **no se puede dar una cifra fiable** de cuánto retrasan al jugador. Lo que sí es claro: **4 de las 5 muertes** fueron a manos de otros personajes (sin ellos, ninguna). Las demás razas son, sobre todo, un **peligro**, no una competencia por las presas.
- Para el jugador no hay cifra: sigue valiendo la de la simulación del 24/11 (134 min hasta el 20, sin NPC). Lo que hay que vigilar jugando es si los encuentros con elfos y semihumanos lobo (los que más odian a los humanos) son demasiado frecuentes o mortales.

### Lista de comprobación final (tuya, jugando)
- [ ] **Batería:** `python -B pruebas/ejecutar_todo.py` da `TODO OK` en tu equipo.
- [ ] **Rendimiento:** con [C] en un sitio con varios NPC peleando, el juego va fluido (60 fps).
- [ ] **Humanos:** cazan, huyen cuando van mal y no se atascan; si les golpeas se defienden; no usan invocaciones.
- [ ] **Semihumanos:** los 4 tipos se distinguen (el lobo rápido y agresivo, el conejo frágil y veloz, el oso lento y duro, el cocodrilo rápido en el agua).
- [ ] **Elfos:** se esconden en arbustos y te disparan desde ahí; huyen a los arbustos.
- [ ] **Enanos:** salen de las cuevas de oso y conviven con los osos sin pelear.
- [ ] **Guardianes:** quietos a los lados de la puerta norte; si golpeas a uno van los dos; te persiguen y vuelven; con "asesino" 100 se ponen delante de la puerta.
- [ ] **Hereje:** al matar a un guardián, precios +30 % en los vendedores y el contador en la ficha; se quita al perder la tumba o pasada 1 hora.
- [ ] **Odio:** los encuentros entre razas te parecen razonables (ni constantes ni inexistentes).
- [ ] **Dificultad:** pelear con un NPC de tu nivel es un reto razonable; los NPC no te matan demasiado a menudo al ir subiendo.
- [ ] **Progresión:** en una partida normal llegas al 20 en un tiempo parecido al de antes (~2 h).
- **Documentación:** `Razas.md` (nuevo) y `Fauna.md` (sección "Fauna y razas NPC").

---

## Anexo A — Resumen de razas

| Raza | Cantidad | Nivel máx. | Armas | Habilidades | Potenciada | Aparición |
|---|---|---|---|---|---|---|
| Humanos | 6 | Normal | Cualquiera | Cualquiera (al azar) | Como el jugador (ver Anexo C) | Al azar |
| Semihumano lobo | 1 | 20 | No Arco ni Escudo | Al azar, fijas | 1 al azar en el 20 | Al azar |
| Semihumano conejo | 1 | 20 | Ligera o Dagas | Al azar, fijas | 1 al azar en el 20 | Al azar |
| Semihumano oso | 1 | 20 | Ligera, Larga o Escudo | Al azar, fijas | 1 al azar en el 20 | Al azar |
| Semihumano cocodrilo | 1 | 20 | Larga o Dagas | Al azar, fijas | 1 al azar en el 20 | Al azar (¿cerca de lagos?) |
| Elfos | 4 | 30 | Arco | Al azar, fijas | 1 al azar en el 20 | 80 % en bosques |
| Enanos | 4 | 30 | Larga o Mandoble | Al azar, fijas | (ver Anexo C) | Cuevas de oso |
| Guardián | 2 | No sube | Mandoble al máximo | Ninguna | — | Norte: uno a cada lado de la puerta de la Ciudad Humana (27/11) |

Total: **20 NPC** (+ 3 vendedores + la fauna).

## Anexo B — Presupuesto de rendimiento

Objetivo: **60 fps** (16.7 ms por fotograma) con margen. Línea base de la Fase 0 (27/11/2026, `pruebas/rendimiento.py`, sin ventana, 1920×1080, en el equipo de las pruebas de Claude; media / percentil 95 en ms por fotograma):

| Escenario | Línea base (Fase 0) | Máximo permitido al final |
|---|---|---|
| Centro, sin NPC cerca | 11.6 / 13.5 | base + 1 ms |
| Bosque con manada, sin NPC cerca | 13.3 / 15.1 | base + 1 ms |
| Lago con cocodrilo | 10.4 / 12.0 | base + 1 ms |
| Caos de habilidades (Estrella Ígnea, Palabras Malditas, lobos) | **19.2 / 26.3** | base + 1 ms |
| 4 NPC en pantalla peleando | — | p95 ≤ 16 ms |
| 8 NPC en pantalla peleando (caso extremo) | — | p95 ≤ 16.7 ms |
| 19 NPC lejos (simulación resumida) | Fase 3: +0,14 ms | base + 1 ms |
| 8 NPC en pantalla paseando (sin inteligencia) | Fase 3: +1,96 ms | base + 3 ms |

**Lectura de la línea base:** sin NPC, el juego ya usa ~70 % del fotograma en el centro y el caos de habilidades **ya baja de 60 fps** (19 ms de media) en este equipo. Por eso la Fase 3 (rendimiento) va antes que los NPC, y los NPC tendrán poco margen hasta entonces.

Si una fase se pasa del presupuesto: primero se optimiza (rejillas, pensar menos a menudo, menos detalle lejos), después se baja `MAX_NPC_ACTIVOS`.

## Anexo C — Preguntas abiertas (se resuelven al llegar a cada fase)

1. **Semihumano oso, velocidad −1:** con velocidad base 1 quedaría en 0 (no se movería). ¿Es "−1 respecto al normal" (es decir, 0.5?), o un modificador del −10 %? *(Resuelto el 01/12: era un error; velocidad 0.8 con el balance de la Fase 6.1.)*
2. **Cadencia +4** (oso semihumano, guardián): es mucho (el máximo del jugador al nivel 30 todo en cadencia es +12). ¿Se queda así? *(Oso: +1 tras el balance del 01/12. Guardián: +2, propuesta aceptada el 02/12.)*
3. **Humanos y enanos, potenciadas:** ¿los humanos pueden conseguir potenciadas (como el jugador, con el Gacha) o ninguna? ¿Y los enanos, que suben al 30? *(Resuelto: humanos y enanos, una sola potenciada al azar en el nivel 20; enanos confirmado el 01/12.)*
4. **Nivel máximo de los humanos:** ¿40 como el jugador? *(Resuelto en la Fase 4: 40.)*
5. **Economía de los NPC:** ¿usan monedas, el Gacha o los vendedores? ¿Recogen cofres, frutales y orbes? *(Resuelto en la Fase 4 para los humanos: no usan monedas, Gacha ni vendedores y no tocan frutales, cofres ni orbes.)*
6. **Recompensa por matar a un NPC:** ¿cuánta XP y monedas te dan (según su nivel)? *(Resuelto el 27/11: lo que mata un NPC no te da XP ni monedas. Humanos, Fase 4: matar a uno te da 2 × su nivel de XP, 5 + su nivel de monedas y +10 de "asesino". El resto de razas, en la Fase 6.)*
7. **Tiempo de reaparición** de los NPC (los vendedores tardan 5 min). *(Humanos, Fase 4: 5 min, al nivel 1, en uno de sus puntos de aparición.)*
8. **¿Los NPC atacan a tus invocaciones y anillos de sombra?** ¿Y al maniquí, a los vendedores y a tu tumba? *(Resuelto el 01/12: a tus sombras solo si les atacan; al maniquí, a los vendedores y a la tumba nunca.)*
9. **Guardián "se defiende":** ¿cuánto tiempo te persigue después de un golpe? Con 999 de vida y escudos, ¿se puede matar (y qué da)? *(Resuelto el 02/12 con la propuesta de Claude: 15 s desde el último golpe y nunca a más de 800 px de su puesto; se puede matar, da 200 XP, 200 monedas y el título Hereje (+30 % en los vendedores) y reaparece a los 5 min en su puesto. Son 2, uno a cada lado de la puerta norte, y pelean en equipo.)*
10. **Elfos ocultos:** dentro de un arbusto, ¿atacan desde ahí (emboscada) o solo se esconden para huir? *(01/12: las dos cosas; emboscan a 280 px y huyen a los arbustos. Si prefieres solo una, se cambia en `elfos.py`.)*
11. **Semihumano cocodrilo:** ¿aparece cerca de lagos? *(Por ahora no: los 4 semihumanos salen en sus puntos del mapa, al este.)*
12. **Odio "hacia semihumanos"** de elfos y enanos: ¿vale igual para los 4 tipos? *(Resuelto el 01/12: sí, igual para los 4.)*
13. **ShadowGOD:** características exactas (zoom máximo, desplazamiento rápido o teletransporte, ver zonas y puntos de aparición, ser invisible o invulnerable, mover la cámara sin el personaje…). *(Resuelta el 27/11: sin daño, invisible, lo atraviesa todo, teletransporte al clic, zoom con rueda / + − / botones y capas con un botón. Hecho en la Fase 2.)*
14. **Prueba de Autoapuntado pendiente** (`pruebas/pendientes/prueba_total_apuntado.py`), 3 casos que fallan y no sé si son fallos del juego: (a) con **Invocar Lobos**, tras soltar el autoapuntado, el clic derecho sobre el maniquí (a 280 px) no lo vuelve a fijar; (b) con **Sombra Araña**, mantener la tecla y dar la orden con clic derecho quita el autoapuntado; (c) **Arco + Golpe de Suerte** depende del azar (Golpe de Suerte puede envenenarte y matar al personaje). ¿(a) y (b) son el comportamiento que quieres? **Resuelta (27/11):** (a) los lobos habían matado al maniquí (no se puede apuntar a algo muerto); al revivir se vuelve a fijar, lo comprueba la prueba; (b) era un fallo: con la tecla de una invocación mantenida el clic derecho ya nunca cambia el Autoapuntado; (c) el veneno ya no mata a un personaje: lo deja a 1 de vida.

## Anexo D — Riesgos y cómo se controlan

| Riesgo | Control |
|---|---|
| La Fase 1 cambia sin querer cómo juega el jugador | Prueba de equivalencia con "huella" del escenario + tu partida de 15 min |
| Bajada de fps al añadir NPC | Fase 3 antes de la inteligencia; medidor en cada fase; `MAX_NPC_ACTIVOS` |
| Bots atascados en rocas o lagos | A\* + antiatascos + prueba de 200 rutas |
| Habilidades que asumen ratón o teclado | Intenciones (Fase 1); prueba de cada habilidad usada por un bot (Fase 4) |
| Peleas entre NPC lejos de la cámara poco creíbles | Resolución resumida calibrada con el simulador (Fase 3) y revisada en la Fase 7 |
| Errores que solo salen tras mucho tiempo | Pruebas de resistencia de 30 min acelerados sin ventana |
| Se pierden las pruebas | Fase 0: las pruebas viven en `pruebas/` dentro del proyecto |
| Algo falla en una partida tuya | Interruptor `NPC_ACTIVOS = False` |
| El diseño del mapa deja zonas inaccesibles o demasiado densas | Validador (Anexo E) antes de aceptar cada versión; vista previa en cada iteración |
| Se rompe o se pierde el archivo del mapa | `mapas/mundo.json` versionado en git; si falta, el juego genera el mundo con la semilla fija |

## Anexo E — Características obligatorias del mundo

El diseño lo decides tú; estas condiciones son las que el **validador** exige para que el resto del plan funcione (personajes, fauna, rendimiento). Si alguna choca con lo que quieres, se habla y se ajusta.

### Forma y tamaño
- Mapa **cuadrado de 17 700 × 17 700 px** (misma superficie que el círculo actual de radio 10 000). Cambiar el tamaño afecta a la cantidad de fauna, al tiempo de viaje de los vendedores y a las tablas del simulador: se puede, pero se recalibra.
- **Casa del spawn en el centro del cuadrado** con su jardín de 350 px libre de obstáculos y de fauna.

### Recorrido (para que nada ni nadie se quede atascado)
- **Conectividad:** desde la puerta de la casa se puede llegar andando a **todo** punto de tierra del mapa (sin zonas encerradas por rocas o lagos).
- **Pasillos de al menos 80 px** de ancho entre obstáculos sólidos (rocas, troncos, paredes, arbustos en los que no se cabe), para que pase un personaje (40 px) y otro en sentido contrario.
- **Lagos:** la zona profunda nunca corta el único camino entre dos partes del mapa; siempre hay orilla transitable alrededor.
- Sin obstáculos a menos de 300 px del borde del mapa (los vendedores y bots se mantienen dentro), salvo en las regiones del diseño que llegan al borde a propósito (la Gran Montaña Antigua y el gran lago del este).
- **Puertas** a otros mapas pegadas al límite, y se llega andando a cada una.

### Zonas por raza y por sistema
| Para | Requisito mínimo |
|---|---|
| Guardián | Una zona "norte" marcada (por encima del centro) con espacio abierto de al menos 600 px de radio: la puerta de la Ciudad Humana con sus 2 guardianes. |
| Elfos | Al menos **4 bosques** densos con arbustos de escondite (el 80 % de los elfos aparece en bosques). |
| Enanos y osos | Al menos **12 cuevas de oso** (rocas gigantes), separadas entre sí más de 1500 px; los enanos aparecen en ellas. |
| Semihumano cocodrilo y cocodrilos | Al menos **6 lagos con zona profunda** (radio > 300). |
| Fauna pasiva | Praderas para las madrigueras (al menos 8) y espacio para 70 venados y 40 jabalíes. |
| Manadas de lobos | Al menos 8 bosques donde situar manadas, a más de 1500 px del centro. |
| Vendedores | Tierra firme a más de 1500 px del centro (pasean por ahí). |
| Humanos y semihumanos | Puntos de aparición repartidos por todo el mapa, a más de 1000 px del centro. |
| Cofres | Entre 20 y 40, repartidos. |

### Densidad (para el rendimiento)
- Como mucho, en cualquier zona del tamaño de una pantalla: **~60 rocas, ~150 árboles y ~80 arbustos** (los bosques más densos de hoy están por debajo). Por encima, el dibujo y los choques se encarecen.
- Totales orientativos parecidos a los de hoy: 600 – 1200 rocas, ~1000 árboles, 24 – 40 lagos. Si el diseño necesita más, se mide antes con el medidor de la Fase 0.

### Dificultad (recomendación, no obligatoria)
- Anillos de peligro: cerca del centro animales fáciles (conejos, venados), en la mitad del radio lobos y jabalíes, y hacia el borde osos y cocodrilos, para que el jugador y los bots suban de nivel alejándose poco a poco.

### Qué puedes pedir libremente
Situación y forma de bosques, lagos, praderas y cordilleras de rocas; ríos (como cadenas de lagos); islas; zonas con nombre; caminos; dónde está cada raza; la cantidad de cada cosa (dentro de la densidad de arriba); y cualquier elemento decorativo.
