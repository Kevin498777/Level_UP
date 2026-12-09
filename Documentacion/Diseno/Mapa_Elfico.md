# LEVEL_UP — Mapa Élfico (Aldea Élfica)

> Implementado el 09/12/2026 a partir de `Planes/Notas_Futuras.md` (Mapa Elfos) y de las 25
> recomendaciones aprobadas. Código: `juego/terreno/mapa_elfico.py`, `juego/criaturas/fauna_elfica.py`,
> la sección "Mapa Elfico" de `juego/npc/elfos.py` y `cambiar_mapa` en `juego/nucleo/mundo.py`.

## Cómo se llega

- **Puerta sur del mapa principal ↔ puerta norte del Mapa Élfico.** Al cruzar apareces 150 px delante de
  la puerta del otro lado.
- Junto a la puerta se lee **"¡Peligro! Criaturas de todos los niveles"**: allí todo existe desde el
  principio (no hay aparición por nivel; todos los monstruos van al nivel 50 del mundo).
- **Prueba:** shadow498 cambia de mapa con **[Z]**.
- El mapa se genera la primera vez que entras, siempre igual (semilla fija **49770**), y se queda en
  memoria. **Mientras estás en el otro mapa, el que dejaste se congela.**

## Forma: 20 000 × 10 000 px, tres zonas

| Zona | Dónde | Suelo | Oscuridad |
|---|---|---|---|
| **Bosque Oscuro** (oeste) | ~5000 px en el centro, se estrecha arriba y abajo (curva) | Negro verdoso | **Al menos 60 %**; de noche, la de la noche si es mayor. Para sus criaturas siempre es de noche |
| **Bosque Élfico** (centro) | ~10 000 px | Verde algo más oscuro | **15 %** de día; de noche la curva normal **+10 puntos, hasta 90 %** |
| **Bosque nevado** (este) | El resto, hasta el río | Nieve | La normal |

Al cruzar de una zona a otra la oscuridad se funde en 600 px.

### Bosque Oscuro (oeste)

- **Muro de enredaderas** a lo largo de toda la frontera, indestructible, con **un hueco de 300 px** a
  media altura. **Los monstruos nunca lo cruzan** (ni por el hueco); tú y los elfos sí.
- Todos los árboles parecen EverTree (frondosos grandes); **60 son EverTree de verdad**. 15 árboles gigantes.
- **3 campamentos goblin** (430 px de radio, 2 cabañas cada uno) y **8 cabañas de elfos oscuros**.
- Monstruos: 60 EverTree, 12 plantas carnívoras (la mitad ya devoradoras), 14 slimes umbríos,
  10 espíritus malignos, 12 esqueletos, 2 tigres blancos, 2 minotauros, 2 demonios bajos, 2 grupos de
  ogros y 6 colonias de hongos (3 de Micelio infectado y 3 de Abominación Fúngica). Los nocturnos
  reaparecen cada 90 s (allí no amanece). **Sin animales ni pájaros.**
- **La pluma de cuervo no funciona desde aquí.**

### Bosque Élfico (centro)

- **40 árboles gigantes indestructibles** (3 veces un frondoso grande): ni Cortar, ni la explosión de la
  Estrella Ígnea, ni los dominios los rompen. Cortar se rompe contra su tronco.
- **4 aldeas** de 4 casas élficas, el **círculo élfico** en el centro (10 piedras) y el **castillo** al sur
  en el centro: 3500 × 1500, murallas de 70 px, una torre en cada esquina, puerta de 320 px al norte y
  torreón al fondo del patio.
- **8 lagos** (con ranas venenosas y espíritus del agua) y **3 cuevas de oso**.
- Venados, jabalíes, zorros y manadas de lobos (repartidos por superficie como en el mapa principal),
  12 ranas venenosas, 10 armadillos y los 4 espíritus elementales.

### Bosque nevado (este)

- Suelo de nieve, **pinos nevados**, **5 lagos helados** (se camina encima) y un **óvalo gris con 3 cuevas
  de oso blanco**.
- Variantes **blancas** de conejo, zorro y lobos (manada, alfa y solitarios); pájaros blancos y negros.
  Sin mariposas ni luciérnagas.
- 2 tigres blancos, 2 minotauros y 2 grupos de ogros.

### Río del borde este

- **Mitad norte helada** (se camina por encima); **mitad sur de agua con el centro profundo** (hace daño).

## Elfos

| | Normales | Del frío | Oscuros |
|---|---|---|---|
| Cuántos / dónde | 12 en el centro (4 en el castillo) | 6 en el este | 6 en el Bosque Oscuro |
| Estadísticas y XP/monedas | ×1 | **×1.2** | **×1.6** |
| Odio a los humanos (y a ti) | 30 % | **60 %** | **100 %** |
| Flecha | Normal | **Hielo:** −20 % de velocidad 2 s (no se suma: se renueva) | **Veneno:** 1 por segundo durante 10 s (no se suma ni se reinicia) |
| Con los monstruos | Se pelean | Se pelean | **Se ignoran** (ni ellos atacan a los monstruos ni los monstruos a ellos) |

Cada elfo se queda en su zona (`Territorio`): si sale, vuelve.

## Reglas del mapa

- **Pacto Botánico:** todo el mapa cuenta como bosque.
- **Nadie sale de su zona:** animales y monstruos que se acercan a la cámara se devuelven a su zona cada
  fotograma; los lejanos no se mueven.
- **Morir en el Mapa Élfico:** reapareces en el mapa principal; la tumba se queda en el Mapa Élfico y su
  tiempo sigue corriendo (aunque ese mapa esté congelado). La pluma de cuervo no cruza mapas.
- Las construcciones (muro, casas, castillo, torres, cabañas, piedras) son sólidas e indestructibles y
  no se entra en ellas.

## Pruebas y rendimiento

- `pruebas/unitarias/test_mapa_elfico.py` (95 comprobaciones): límite rectangular, mapa siempre igual,
  zonas, muro y su hueco, río, castillo, alcanzable a pie, gigantes indestructibles, oscuridad, fauna y
  monstruos por zona, nadie cruza el muro, elfos del frío y oscuros.
- `pruebas/humo/humo_mapa_elfico.py`: cruzar las puertas en el bucle real, [Z], morir allí (tumba,
  reaparición y pluma).
- `pruebas/rendimiento.py`: escenarios `elfico_medio`, `elfico_oeste` y `elfico_este` (presupuesto del
  p95 ≤ 16.7 ms). Generar el mapa tarda ~0.7 s la primera vez.
