# LEVEL_UP — Hoja de ruta de las notas futuras

> Organiza todo lo que hay en `Documentacion/Notas_Futuras.md` (02/12/2026) por **temas** y por **fases**,
> según lo que cada cosa necesita para poder programarse. No cambia ningún valor del diseño: los valores
> están copiados tal cual en los archivos de cada tema. Lo que falta o no cuadra está en **Dudas** al final.
> `Notas_Futuras.md` se deja intacto como borrador original.

## Archivos de esta carpeta

| Archivo | Qué contiene |
|---|---|
| `00_Hoja_de_Ruta.md` | Este documento: fases, orden, dependencias y dudas |
| `01_Armas.md` | Nuevo sistema de calidad de armas: Común, Especial, Épico y Legendario (14 armas) |
| `02_Fauna.md` | Fauna y enemigos ordenados por el nivel desde el que aparecen (1 → 30) |
| `03_Dominios.md` | Expansiones de dominio: Templo del mal, JackPot, El Único y Vacío infinito |
| `04_Mapas_y_Anillos.md` | Los 4 mapas nuevos detrás de las puertas y el Anillo Sol y Luna |

---

## 1. Qué existe hoy y qué es nuevo

| Ya existe en el juego | Se usa en las notas para… |
|---|---|
| Espada Ligera, Espada Larga, Mandoble, Dagas Simples, Escudo, Arco (nivel máx. 5) | El sistema de calidades las pasa a nivel 10; los Ogros usan Mandoble, los Goblins arqueros el Arco |
| Carga de Fuego, Estrella Ígnea, Desmantelar, Onda Sonora, Palabras Malditas, Espectro, Fuerza Colosal, Corrosión, Afortunado | Goblin mágico, Demonios, Darkness, Templo del mal y JackPot |
| Desangrado, veneno, ralentización, rugidos/ondas de la fauna | Casi toda la fauna nueva |
| Lobos (manada y alfa), Lobo solitario, Oso, Cocodrilo, Jabalí, Zorro, Venado, Conejo, Ranas (ambientales) | La lista de fauna les pone un **nivel de aparición** que hoy no tienen |
| Tumba, Tótem de vida | La corrupción de Darkness |
| 4 puertas del mapa (inactivas, "Próximamente") | Los 4 mapas nuevos |
| `dominio.py` vacío ("Proyecto futuro nv 50"), nivel máximo **40**, **3** huecos de habilidad [2][3][4] | Los dominios hablan de nivel 50 y del hueco **[5]** |

| Nuevo (no existe nada parecido) |
|---|
| Rarezas de armas y 9 armas nuevas (Martillo de guerra, Lanza, Báculo, Arco Élfico, Hacha de batalla, Ballesta, Dagas del tirano, Orbe mágico, 3 legendarias) |
| Sistema de **furia** (Dagas del tirano, Darkness) y de **corrupción** (Darkness) |
| Multiplicador de **daño mágico de habilidades** por arma (Báculo, Orbes) |
| **Aparición de fauna por nivel** (y por zona: lagos, montaña, bosque oscuro) |
| 15 enemigos nuevos (Slimes, Ranas venenosas, Armadillo, Goblins, Oso blanco, Ogros, Tigre blanco, Minotauros, Demonios, Dragones, Golems…) |
| Dominios (4) y el kit del Infinito (Azul, Rojo, Barrera infinita, Vacío Púrpura) |
| Mapas separados (Ciudad Humana, mapa Élfico, Enano y Semihumano) |

---

## 2. Fases

Cada fase solo usa cosas que ya existen o que se hicieron en una fase anterior. Así ningún enemigo
aparece con un arma o habilidad que todavía no está construida.

```
A Calidades ─► B Especiales ─► C Fauna nv1-10 ─► D Épicas ─► E Fauna nv12-15 ─► F Fauna nv20-30 ─► G Legendarias ─► H Nivel 50 + Dominios
                                                                                                    
M Mapas nuevos: carril aparte (empieza cuando llegue cada maqueta en pixel art)
```

### Fase A — Sistema de calidad de armas (base)
- Rarezas **Común / Especial / Épico / Legendario**: nivel máximo y coste por nivel de cada una.
- Las 5 armas comunes pasan de nivel máx. **5 a 10** (cuesta **1 punto** por nivel); sus valores de nivel 1 y
  de nivel máximo no cambian, solo se reparten en 10 niveles.
- Las **Dagas Simples** pasan a **Especial** (nivel 10, **2 puntos** por nivel).
- El **Gacha** reparte herramientas según su rareza (hoy son 6 iguales; con las nuevas serán 14).
- Arreglar todo lo que asume "nivel 5" (hoja dorada, tablas de escalado, simulador, pruebas).
- **Depende de:** nada. **Es la base de todo lo de armas.**

### Fase B — Armas Especiales
- **Martillo de guerra** (onda de daño en área al golpear el suelo), **Lanza** (alcance medio),
  **Báculo** (multiplica el daño mágico de las habilidades) y **Arco Élfico** (flechas infinitas, línea roja de puntos).
- Nuevo mecanismo: **multiplicador del daño mágico de habilidades** (lo reutilizan los Orbes de D y G).
- **Depende de:** A.

### Fase C — Aparición por nivel y fauna temprana (nivel 1 → 10)
- Sistema nuevo: cada especie tiene **nivel de aparición** y, si aplica, **zona** (lagos, montaña, bosque oscuro).
- Poner su nivel a la fauna actual (Lobos manada 5, Alfa 5, Cocodrilo 5, Lobo solitario 7, Oso 1…).
  **Ojo:** el lobo solitario y los lobos son hoy más de la mitad de la XP del principio; moverlos a 5/7
  obliga a rehacer el balance de nv1-5 (ver Dudas).
- Enemigos nuevos de esta fase (todos usan cosas existentes o de A/B):
  - nv1: **Slimes pequeños**
  - nv5: **Slimes**, **Gran Slime**, **Ranas venenosas** (lagos), **Armadillo mágico** (montaña),
    **Goblins** normales y arqueros con **madrigueras/cabañas** (bosque oscuro)
  - nv7: **Goblin mágico** (Carga de Fuego)
  - nv10: **Goblin General** (mazo = ¿Martillo de guerra de B?), **Oso blanco**
- **Depende de:** A y B (el mazo del Goblin General).

### Fase D — Armas Épicas
- **Hacha de batalla** (gira alrededor del personaje, acelera hasta un tope), **Ballesta** (sin recarga, línea roja),
  **Dagas del tirano** (sistema de **furia**) y **Orbe mágico** (multiplicador mágico + energía).
- **Depende de:** A y B (multiplicador mágico).

### Fase E — Fauna media (nivel 12 → 15)
- nv12: **Ogros** (Mandoble, lobo de mascota, grupos), **Tigre blanco** (Ilusión con clones, bloquea tu habilidad [4]),
  **Espíritus elementales** (sin diseñar: entran solo cuando estén diseñados)
- nv15: **Ogro General** (Hacha de batalla de D), **Minotauros** (Rugido feroz, modo Taurus)
- **Depende de:** C (sistema de aparición) y D (Hacha de batalla).

### Fase F — Fauna alta (nivel 20 → 30)
- nv20: **Demonios de rango bajo** (Palabras Malditas al máximo), **Dragones**, **Golems del infinito**
- nv30: **Demonios de rango superior** (Dagas del tirano, Palabras Malditas, Espectro, Corrosión, "Maldad"),
  **Bestia Mítica** (sin diseñar)
- **Depende de:** C, D (Dagas del tirano). Dragones y Golems no tienen habilidades todavía.

### Fase G — Armas Legendarias
- **Darkness** (3 modos según su nivel, furia, **corrupción**, demonio corrupto, evolución a
  **Eternal Darkness Requiem**), **Orbe divino del infinito**, **Juicio divino** (marca dorada y lluvia de flechas).
- Solo suben de nivel repitiendo en el Gacha (máx. 3).
- **Depende de:** D (furia, Orbe), F (IA de demonio para el demonio corrupto), Tumba (ya existe).

### Fase H — Nivel 50, hueco [5] y Dominios
- Subir `NIVEL_MAXIMO` 40 → 50 (`dominio.py` dice "Proyecto futuro nv 50") y crear el **4.º hueco de habilidad [5]**
  (todos los dominios bloquean [2][3][4][5] durante 199 s al terminar).
- Mecánica común de dominio: misma tecla activa/desactiva, área, con o sin barrera, castigo de 199 s.
- Orden propuesto, de menos a más trabajo nuevo:
  1. **Templo del mal** (Cortar → reutiliza Desmantelar, Onda Sonora y Estrella Ígnea)
  2. **JackPot** (Afortunado)
  3. **El Único** (escalado por tiempo de 420 s)
  4. **Vacío infinito** (kit nuevo completo: Azul, Rojo, Barrera infinita, Vacío Púrpura y 4 pasivas)
- **Depende de:** todas las potenciadas (hechas) y de que se decida cómo se obtiene un dominio
  (en `Tablas_Tipos.xlsx` aparece la evolución **Normal → Única → Dominio** con 0.01 y el Infinito con 0.0001).

### Carril M — Mapas nuevos (en paralelo)
- **Ciudad Humana** (10 000 px, 20 humanos), **mapa Élfico** (3 bosques + castillo), **mapa Enano**
  (camino rocoso, grieta, aldea y castillo), **mapa Semihumano** (pradera, lago con cascada de aguas negras).
- Las puertas ya están en el mapa principal; falta que funcionen (cambio de mapa).
- **Depende de:** las maquetas en pixel art que harás tú. Se puede hacer en cualquier momento entre fases.

### Ideas sin diseñar (no entran en ninguna fase hasta tener sus datos)
Espíritus elementales · Bestia Mítica · habilidad "Maldad" del Demonio superior · habilidades de Dragones y Golems ·
Anillo Sol y Luna.

---
Diseño Final de las siguientes
· Espíritus elementales
· Bestia Mítica 
· habilidad "Maldad" del Demonio superior 
· habilidades de Dragones y Golems 
Dragones
    |700 HP|D=70(M)|V=120|XP=150|Di=100|CM=1|E=40|DF=100/DM=100
    activas
    pasivas
    Aparece desde nivel 30


· Anillo Sol y Luna.
Nueva rareza de anillo (Tracendental solo se puede utilizar en nivel 50)
Probaibilidad de que salga 0.001% de salir 1 unico nivel 
De dia tienes los sigueinte efectos
  Te vuelve inmortal mientras lo tengas puesto (Tiene que ser de dia)
  Elimina el cd de tus habilidades y domino
  Tu energia se llena completamente cada segundo
  Tu energia pasa a 9999
  Puedes hacer de noche y de dia con un boton especial con un cd de 10s
De noche
  Te da un +1000% de daño de habilidades magicas
  Te da un +1000% de daño de arma
  Te da un aumento de velocidad de click instantaneo
  Te da potenciacion de invocaciones del 1000% 
  Tienes un radio de 400 px el cual dismuniyes la velocidad de los que estan en este rango del -90%
  Si mueres reapareces en el spawn con los efectos del totem pero el anillo se rompe sin poderce reparar se vuelve un anillo roto 
  Donde moriste se genera una explocion de 600 px de radio que destruye todo a su paso generando un daño de 9999 a todo lo que este dentro de este radio 


---

## 3. Dudas (hay que resolverlas antes de su fase)

### Fase A
1. "Estadísticas normales: nuevo nivel 10, cuesta 1 punto subir cada nivel": ¿son las **estadísticas del personaje**
   (vida, fuerza…) o se refiere otra vez a las armas comunes?
2. ¿El Gacha sortea primero la **rareza** de la herramienta (como los anillos 60/30/9/1) o cada arma tiene su peso?
3. Las Dagas Simples hoy se eligen en la creación: ¿siguen pudiendo elegirse al empezar siendo Especiales?

### Fase B
4. **Martillo de guerra**: radio de la onda y si golpea también de frente o solo la onda. Empuje 0: ¿la onda tampoco empuja?
5. **Lanza**: ¿cuál es su alcance en px?
6. **Báculo**: no tiene cadencia ni daño de golpe: ¿no golpea con [Espacio]? ¿El ×0.1–×0.9 es un **extra** sobre el daño
   mágico (×1.1–×1.9 en total) o **multiplica** (que lo dejaría más bajo)?

### Fase C
7. "Aparece desde nivel X": ¿es el **nivel del jugador**? Al morir vuelves al nivel 1: ¿los enemigos de nivel alto
   desaparecen o se quedan?
8. Lobos manada y alfa (nv5), lobo solitario (nv7) y cocodrilo (nv5) hoy salen desde el principio y dan la mayor parte de la
   XP temprana. ¿Confirmas moverlos? Entonces del 1 al 5 solo quedan jabalí, zorro, venado, conejo, oso y slimes pequeños.
9. **Goblin mágico**: dice "Carga de fuego a nivel 20" en la ficha y "a nivel 15" en el texto. ¿Cuál?
10. **Goblin normal** "con espada corta": ¿Espada Ligera o Dagas Simples? **Goblin General** "mazo": ¿es el Martillo de guerra?
11. **Armadillo**: tiene dos CM (15 y 30). ¿Cuál es la cantidad en el mapa?
12. **Madrigueras goblin**: "lo más oscuro del bosque": ¿los bosques densos del mapa principal (el gran bosque del sur es de
    los elfos) o el bosque oscuro del futuro mapa Élfico?
13. **Oso blanco**: ¿dónde vive (cuevas, montaña)? ¿Comparte cuevas con el oso normal?

### Fase D
14. **Hacha de batalla**: velocidad de giro inicial, cuánto acelera por segundo y el tope. ¿Gira sola al desenfundar o al mantener [Espacio]?
15. **Ballesta**: "costo de carga completa de flechas": ¿cuántas monedas para llenar el carcaj?
16. **Orbe mágico**: la durabilidad dice "nv10 (150)" pero los épicos llegan a nv5. ¿Es nv5?

### Fase E
17. **Ogros** salen en el 12 en grupos "de 2 ogros y un ogro general", pero el Ogro General sale en el 15. Del 12 al 15,
    ¿los grupos van sin general?
18. **Tigre blanco**: los clones (25 % de sus estadísticas), ¿cuánto duran y cada cuánto los crea?

### Fase F
19. **Demonio de rango superior**: usa Dagas del tirano (arma física) pero su daño es mágico (D=100 M). ¿Es así?
20. "Palabras Malditas al máximo **sin debuff de vida**" (el superior) frente a "al máximo" (el bajo): ¿el bajo sí paga vida?

### Fase G
21. **Darkness**: la ficha general dice velocidad −40 %→+30 % (nv5) y el modo Neutral −30 %→0 % (nv3); también aparecen
    nv5 y nv10 aunque el máximo es 3. ¿Valen solo los valores de cada modo?
22. **Corrupción**: si llega a 100 y **ganas** al demonio, obtienes sus estadísticas: ¿se **suman** a las tuyas o las sustituyen?
    Si mueres con corrupción y revives con tótem, ¿la corrupción se queda?
23. **Juicio divino**: "después de 10 s de carga": ¿la flecha se carga 10 s o la marca aparece 10 s después del impacto?

### Fase H
24. ¿Cómo se **consigue** un dominio? (¿Gacha con 0.01 % como en `Tablas_Tipos.xlsx`, al llegar al 50, al tener la potenciada al máximo?)
25. **JackPot**: "cada vez que se tira aumenta +9 %": ¿cada uso de Afortunado? Nivel máximo 35: ¿qué mejora cada nivel?
26. **El Único**: ¿qué cuesta, se puede apagar antes de los 420 s? Los ×0.2, ×0.4… ¿son un **bonus** (+20 %) o un
    **multiplicador** (te deja al 20 %)? Cadencia del tramo 120–180 s dice ×0.6 y el resto sigue ×0.1/×0.2: ¿errata?
27. **Templo del mal**: "costará entre 200 de energía": ¿200 fijo o un rango?
28. **Vacío infinito**: ¿Azul, Rojo y Barrera infinita solo se pueden usar **dentro** del dominio o son habilidades aparte?
    ¿Qué teclas usan? Vacío Púrpura está en "Pasivas" pero se lanza: ¿es activa?
29. Los dominios dicen nivel 50: ¿se sube el nivel máximo a 50 en esta fase? ¿Con cuánta XP por nivel?

### Carril M
30. Mapa Humano: "10 000 px cuadrado de diámetro": ¿10 000 × 10 000 px?
31. ¿Los mapas nuevos tienen fauna propia (p. ej. goblins en el bosque oscuro élfico) o solo NPC?
