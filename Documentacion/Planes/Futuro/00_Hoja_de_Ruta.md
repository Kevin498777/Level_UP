# LEVEL_UP — Hoja de ruta de las notas futuras

> Organiza todo lo que hay en `Documentacion/Planes/Notas_Futuras.md` (02/12/2026) por **temas** y por **fases**,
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

### Fase A — Sistema de calidad de armas (base) — **HECHA (03/12/2026)**
- Rarezas **Común / Especial / Épico / Legendario**: nivel máximo y coste por nivel de cada una.
- Las 5 armas comunes pasan de nivel máx. **5 a 10** (cuesta **1 punto** por nivel); sus valores de nivel 1 y
  de nivel máximo no cambian, solo se reparten en 10 niveles.
- Las **Dagas Simples** pasan a **Especial** (nivel 10, **2 puntos** por nivel).
- El **Gacha** reparte herramientas según su rareza (hoy son 6 iguales; con las nuevas serán 17).
- Arreglar todo lo que asume "nivel 5" (hoja dorada, tablas de escalado, simulador, pruebas).
- **Depende de:** nada. **Es la base de todo lo de armas.**

### Fase B — Armas Especiales — **HECHA (03/12/2026)**
- **Martillo de guerra** (onda de daño en área al golpear el suelo), **Lanza** (alcance medio),
  **Báculo** (multiplica el daño mágico de las habilidades) y **Arco Élfico** (flechas infinitas, línea roja de puntos).
- Nuevo mecanismo: **multiplicador del daño mágico de habilidades** (lo reutilizan los Orbes de D y G).
- **Depende de:** A.

### Fase C — Aparición por nivel y fauna temprana (nivel 1 → 10) — **HECHA (03/12/2026)**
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

### Fase D — Armas Épicas — **HECHA (04/12/2026)**
- **Hacha de batalla** (gira alrededor del personaje, acelera hasta un tope), **Ballesta** (sin recarga, línea roja),
  **Dagas del tirano** (sistema de **furia**) y **Orbe mágico** (multiplicador mágico + energía).
- **Depende de:** A y B (multiplicador mágico).

### Fase E — Fauna media (nivel 12 → 15) — **HECHA (04/12/2026)**
- nv12: **Ogros** (Mandoble, lobo de mascota, grupos), **Tigre blanco** (Ilusión con clones, bloquea tu habilidad [4]),
  **Espíritus elementales**
- nv15: **Ogro General** (Hacha de batalla de D), **Minotauros** (Rugido feroz, modo Taurus)
- **Depende de:** C (sistema de aparición) y D (Hacha de batalla).

### Fase F — Fauna alta (nivel 30 → 35) — **HECHA (04/12/2026)**
- nv30: **Demonios de rango bajo** (Palabras Malditas al máximo), **Dragones**, **Golems del infinito**
- nv35: **Demonios de rango superior** (Dagas del tirano, Palabras Malditas, Espectro, Corrosión, "Maldad"),
  **Bestia Mítica** (descartada por ahora)
- **Depende de:** C, D (Dagas del tirano).

### Fase G — Armas Legendarias — **HECHA (04/12/2026)**
- **Darkness** (3 modos según su nivel, furia, **corrupción**, demonio corrupto, evolución a
  **Eternal Darkness Requiem**), **Orbe divino del infinito**, **Juicio divino** (marca dorada y lluvia de flechas).
- Solo suben de nivel repitiendo en el Gacha (máx. 3).
- **Depende de:** D (furia, Orbe), F (IA de demonio para el demonio corrupto), Tumba (ya existe).

### Fase H — Nivel 50, hueco [5] y Dominios — **HECHA (04/12/2026)**
- Hechos los cuatro dominios, el Gacha azul y el kit del Infinito. El **Anillo Sol y Luna** (duda 54) también está hecho (04/12/2026).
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
Bestia mitica sera descartada por ahora

---
Diseño Final de las siguientes
· Espíritus elementales
4 Espiritus elementales de diferente tipo
Todos son neutrales no atacan si no los atacas si te atacan
Espiritu del Fuego
|200 HP|D=30(M)|V=50|XP=50|Di=40|CM=1|E=20|DF=50,DM=50
Puede lanzar carga ignea cada 10s
Lanza Estrella ignea cada 30s
Puede activar paso 0 cada 15s
Sona de aparicion bosque de los elfos
Espiritu del Viento
|200 HP|D=30(M)|V=100|XP=50|Di=40|CM=1|E=20|DF=10,DM=10
Puede lanzar cortar cada 10s
Lanza desmantelar solo 3 cuchillas hacia adelante cada 30s
Puede activar destello cada 15s
Sona de aparicion bosque de los elfos

Espiritu del Agua
|300 HP|D=30(M)|V=50|XP=50|Di=40|CM=1|E=20|DF=10,DM=100
Puede lanzar onda sonora cada 10s
Sona de aparicion en lagos

Espiritu de la Tierra
|200 HP|D=30(M)|V=50|XP=50|Di=40|CM=1|E=20|DF=150,DM=150
Puede activar reforzamiento magico cada 10s
Puede lanzar onda sonora cada 15s
Puede lanzar burts de fuerza cada 30s

Todas las habilidaes estan al maximo

Sona de aparicion Rocas cerca de los enanos




habilidad "Maldad" del Demonio superior 
La habilidad devilita a quien este en un radio cerca de el usuario de 300 px
La devilitacion es lo siguiente
-1% de vida total cada 2s maximo -30%
-1% de velocidad cada 2s maximo -30%
-1% de ataque fisico (arma) cada 2s maximo -30%
-1% de defensa magica cada 2s maximo -30%
Si alguien con menos del 5% de vida esta en su presencia (radio de efecto) es aniquilado instantaneamnete 


Golems del infinito
    |500 HP|D=50(M)|V=50|XP=100|Di=60|CM=1|E=20|DF=500/DM=500
    activas
    Puño tectonico
    Despues de concentrar un puñetazo al suelo por dos segundos genera una onda de sonora de 300 px de diametro que genera 100 puntos de daño fiscico
    Fortaleza petrea
    Recubre su cuerpo con roca adicional el cual duplica su defensa magica y fisica por 30s con un cd de 30s si su defensa magica o fisica es menos a 500 al duplicarse este llega un minimo de 500
    Nucleo regenerativo
    Se queda quiero por 5s pero multiplica sus defensas por 4 y regenera 50 pntos de vida por segundo con un cd de 40s
    Juicio terrenal
    Cuando esta por debajo del 10% de vida invoca un meteoro el cual tarda 5s en chocar donde esta el generando una sona de impacto de 400 px de diametro el cual hace 300 de daño fisico y 400
    pasivas
    Piel de granito
    Su defensa resite un 20% extra los primeros 60s de combate despues esta pasiva se elimina hasta que comienze otra pelea
    Gigante indomable
    Reduce la duracion en un 50% de las habilidades de control(Quemadura, relentizacion, veneno, corrocion, rompescudos)
    Resistencia elemental
    Reduce el daño magico resivido en un 30%
    Coloso imparable
    Aumenta su daño conforme pierde vida con una maximo de +30% a mitad de vida 
    Aparece desde nivel 30

Dragones
    |700 HP|D=70(M)|V=120|XP=150|Di=100|CM=1|E=40|DF=100/DM=100
    activas
    Aliento de fuego
    Genera una estrella ignea a nivel maximo cada 5s 
    Rugigo ancestral
    Genera una onda sonora blanca que relentiza a sus enemigos un -50% cada 10s (no hace daño)
    Alas de dragon
    Genere una onda sonora de color rojo que repele a sus oponentes y hace 30 puntos de daño (magico)
    pasivas
    Escamas de dragon 
    Obtiene un escudo magico y fisico de 100 puntos cada 10s (Se suman los escudos a los que tiene como base no pueden pasar de 200)
    Cataclismo draconico
    Al morir instantaneamente genera una gran explocion de 400 px de diametro con un daño de 200 destruyendo todo a su paso (magico)
    Aparece desde nivel 30


Anillo Sol y Luna.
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
   Me refiero a las armas de rareza comun esta costara 1 punto de mejora simplificando sera los mismos puntos de mejora pero mas estirado el escalamiento. 
2. ¿El Gacha sortea primero la **rareza** de la herramienta (como los anillos 60/30/9/1) o cada arma tiene su peso?
  Si primero sorteara la rareza como los anillos
3. Las Dagas Simples hoy se eligen en la creación: ¿siguen pudiendo elegirse al empezar siendo Especiales?
  No ya no se podran elegir solo las comunes esta pasa directamente al gacha

### Fase B
4. **Martillo de guerra**: radio de la onda y si golpea también de frente o solo la onda. Empuje 0: ¿la onda tampoco empuja?
El martillo golpea de frente y por cada golpe es una onda pero es lento al atacar la onda genera un pequeño empuje x cantidad balancealo a tu criterio.

5. **Lanza**: ¿cuál es su alcance en px?
El doble que el mandoble pero ataca en forma de estocada hacia adelante no de barrido
6. **Báculo**: no tiene cadencia ni daño de golpe: ¿no golpea con [Espacio]? ¿El ×0.1–×0.9 es un **extra** sobre el daño
Si es un multiplicador de habilidaes de tipo magico no hace daño es como traer el escudo poro sin defensa y solo esta activo dicho multiplicador si lo tienes en la mano

   mágico (×1.1–×1.9 en total) o **multiplica** (que lo dejaría más bajo)?
   No entendi exactamente esto lo que puedo decir es que mejora el daño de las habildiades de daño magico balancealo a tu criterio

### Fase C
7. "Aparece desde nivel X": ¿es el **nivel del jugador**? Al morir vuelves al nivel 1: ¿los enemigos de nivel alto
   desaparecen o se quedan?
   Se quedan pues se va mejorando el mundo conforme el nivel del jugador 
8. Lobos manada y alfa (nv5), lobo solitario (nv7) y cocodrilo (nv5) hoy salen desde el principio y dan la mayor parte de la
   XP temprana. ¿Confirmas moverlos? Entonces del 1 al 5 solo quedan jabalí, zorro, venado, conejo, oso y slimes pequeños.
Si confirmo
9. **Goblin mágico**: dice "Carga de fuego a nivel 20" en la ficha y "a nivel 15" en el texto. ¿Cuál?
Nivel de la carga de fuego 20 el nivel 15 fue un error humano

10. **Goblin normal** "con espada corta": ¿Espada Ligera o Dagas Simples? **Goblin General** "mazo": ¿es el Martillo de guerra?
Si espada ligera y el goblin general es el martillo de guerra
11. **Armadillo**: tiene dos CM (15 y 30). ¿Cuál es la cantidad en el mapa?
que saen 20 un punto medio
12. **Madrigueras goblin**: "lo más oscuro del bosque": ¿los bosques densos del mapa principal (el gran bosque del sur es de
    los elfos) o el bosque oscuro del futuro mapa Élfico?
En todo lo que sea bosque puse oscuro solo como ambientacion no tienen nada que ver 
13. **Oso blanco**: ¿dónde vive (cuevas, montaña)? ¿Comparte cuevas con el oso normal?
Viviera en el bosque nevado del mapa de los elfos invernales que aun no existen y abra uno en todo el mapa apareciendo en un cueva aleatorio como si se mejorar un oso normal de forma alearoria susutituyendo a dicho oso

### Fase D
14. **Hacha de batalla**: velocidad de giro inicial, cuánto acelera por segundo y el tope. ¿Gira sola al desenfundar o al mantener [Espacio]?
Gira al mantener y i tienen un limete de aceleracion de x cantidad y aumenta de x cantidad equilobralo tu segun tu criterio y tus pruebas de desarrollo

15. **Ballesta**: "costo de carga completa de flechas": ¿cuántas monedas para llenar el carcaj?
Cuesta energia no momendas como lo indico nv1 de 10 puntos de energia y nv5 30 puntos de energia que escala de forma lineal
16. **Orbe mágico**: la durabilidad dice "nv10 (150)" pero los épicos llegan a nv5. ¿Es nv5?
Si es nv5 error mio 

### Fase E
17. **Ogros** salen en el 12 en grupos "de 2 ogros y un ogro general", pero el Ogro General sale en el 15. Del 12 al 15,
    ¿los grupos van sin general?
  Si son 3 ogros ya despues el tercer ogro evoluciona a general 
18. **Tigre blanco**: los clones (25 % de sus estadísticas), ¿cuánto duran y cada cuánto los crea?
Si un 25% de sus estadisticas duran 10s y pueden morir los crea cada 20s con un cd de 10s

### Fase F
19. **Demonio de rango superior**: usa Dagas del tirano (arma física) pero su daño es mágico (D=100 M). ¿Es así?
Si hace daño magico
20. "Palabras Malditas al máximo **sin debuff de vida**" (el superior) frente a "al máximo" (el bajo): ¿el bajo sí paga vida?
Si paga vida el domonio de rango bajo el de rango alto no pero no pueden usar la palabra maldita muere

### Fase G
21. **Darkness**: la ficha general dice velocidad −40 %→+30 % (nv5) y el modo Neutral −30 %→0 % (nv3); también aparecen
    nv5 y nv10 aunque el máximo es 3. ¿Valen solo los valores de cada modo?
Perdon me confundi de nuevo el nivel maximo es 3 y escalan deacuerdo a estos valores de mejora
ademas si cambian en cada modo deacuerdo a lo escrito
22. **Corrupción**: si llega a 100 y **ganas** al demonio, obtienes sus estadísticas: ¿se **suman** a las tuyas o las sustituyen?
se suman a las mias
    Si mueres con corrupción y revives con tótem, ¿la corrupción se queda?
Es una estadistica que se queda guardada en la arma asi que mientras no la pierdas la corrupcion sigue
23. **Juicio divino**: "después de 10 s de carga": ¿la flecha se carga 10 s o la marca aparece 10 s después del impacto?
La marca aparece desde que resive el daño pero tarda 10s en empezar a llover las flecas divinas

### Fase H
24. ¿Cómo se **consigue** un dominio? (¿Gacha con 0.01 % como en `Tablas_Tipos.xlsx`, al llegar al 50, al tener la potenciada al máximo?)
El dominio se consigue solo cuando llegas a nivel 50 y el gacha evoluciona con un color azul donde ya se puede conseguir un dominio el cual la probabilidad es fija 0.01 % de salir muy complicado y solo se puede tener 1 dominio por jugador no se pueden desbloquer mas

25. **JackPot**: "cada vez que se tira aumenta +9 %": ¿cada uso de Afortunado? Nivel máximo 35: ¿qué mejora cada nivel?
En 9% me refiero a la brobabilidad de que salga de nuevo el dominio
O no te entendi a que te refieres
26. **El Único**: ¿qué cuesta, se puede apagar antes de los 420 s? Los ×0.2, ×0.4… ¿son un **bonus** (+20 %) o un
    **multiplicador** (te deja al 20 %)? Cadencia del tramo 120–180 s dice ×0.6 y el resto sigue ×0.1/×0.2: ¿errata? 
    Vamos a cambiar dicha habilidad pues no tenia contemplado el dia y noche raelizemos lo siguiente durante la noche esta no se puede activar solo de dia
    Esta esta activa en todo momento pues comienza desde el segundo 1 cuando es de dia
    Empieza a escalar de forma costante hasta el punto medio del dia, en el medio dia por un minuto su poder se vuelve insuperable con estadisticas muy fuertes despues del minuto el poder o multiplicador recae asta que se hace de noche y en la noche resive un debuff de estadisticas 
    Equilibralo segun tu criterio

27. **Templo del mal**: "costará entre 200 de energía": ¿200 fijo o un rango?
200 de energia fijo 

28. **Vacío infinito**: ¿Azul, Rojo y Barrera infinita solo se pueden usar **dentro** del dominio o son habilidades aparte?
Son nuevas habilidades aparte pero estas solo se consiguen si tienens el dominio
    ¿Qué teclas usan? Vacío Púrpura está en "Pasivas" pero se lanza: ¿es activa?
El vacio purpura se crea cargando al maximo rojo y azul cuando estas estan cargadas al maximo se fucionan creando vacio purpura igualmente se esta cargando y se puede lanzar en cualquier momento
29. Los dominios dicen nivel 50: ¿se sube el nivel máximo a 50 en esta fase? ¿Con cuánta XP por nivel?
Quisiera que el dominio sea nivel maximo 3 pero tendria que ajustar diferentes cosas pues si esta complejo ayudame en esta parte para que este un poco valanceado

### Carril M
30. Mapa Humano: "10 000 px cuadrado de diámetro": ¿10 000 × 10 000 px?
31. ¿Los mapas nuevos tienen fauna propia (p. ej. goblins en el bosque oscuro élfico) o solo NPC?
Si tienen fauna propia y para ahorrar recursos el mapa anterior queda pausado y se pone activo donde entras lo unico que no se detienen es el tiempo de dia y noche
La fauna y flora de cada mapa es la siguiente:
Mapa Humano
Solo humanos 
Arboles simetricos
Mapa semihumano
Solo ambiental sin interaciones pues no se les puede matar ni tienen hitbox
Conejos,venados,jabalis,zorros,osos fuera de sus cuevas, osos blancos, ranas normales, cocodrilos, espiritus elementales de fuego,agua,viento.
Si interactuables con hitbox pero no matables
Semihumanos de todo tipo
Aldea elfica
Solo ambiental sin interaciones pues no se les puede matar ni tienen hitbox
Conejos,venados,jabalis,zorros, ranas normales, espiritus elementales de viento. 
Si interactuables con hitbox pero no matables
Por ahora en el medio solo elfos
Matables
goblins, osos blanco
Aldea enana
Solo ambiental sin interaciones pues no se les puede matar ni tienen hitbox
Osos, armadillos magicos, 1 golem del infinito, minotaurus, Espiritus elementales de piedra
Si interactuables con hitbox pero no matables
Enanos

Los bosetos de los mapas estan en la carpeta D:\Proyectos_Personales\Bosetos de mapas
Solo son bosetos asi que tu los desarrollaras de mejor manera si tienes alguna duda de alguna fijura hasmela saber





Cambios que surguieron por la llegada del nivel 50
Ahora el nivel maximo del jugador sera nivel 50
Ahora desde el nivel 1 dara 5 puntos de mejora por nivel


Agrega un nuevo anillo
Nombre
    Anillo del ladron
Rareza
    Especial (7)
Colores
    1 color dorado
Efecto
    Aumenta la canitdad de monedas conseguidas
Escalado (nivel 1 → nivel máximo)
    Lineal de +10% a 40% 
Condición
    Siempre activo mientras este puesto
Recarga / duración
    "no aplica"
Desventaja
    ninguna
Con otros anillos
    Se suma con los parecidos pero no hal algo parecido por el momento
Topes
    "sin tope"
Al morir
    Se pierde con la vida
Durabilidad
    "no"
Texto en el juego
    Nose agregala tu
Aspecto
    ninguna


---

## 4. Dudas nuevas (03/12/2026)

Salen de revisar tus respuestas, los diseños nuevos, los bocetos y el código. Cada una trae una **propuesta**:
si te gusta, escribe solo "sí" en *Respuesta*. No hace falta contestarlas todas, basta con las de la fase que vayamos a empezar.

**Las más importantes:** 33 (armas legendarias), 39 (destrucción del mapa), 47 (probabilidad del dominio) y 54 (Anillo Sol y Luna).

### Antes de la Fase A
32. **Nivel 50 y 5 puntos por nivel:** ¿se ponen ya o se espera a la Fase H?
    *Propuesta:* ya, antes de la Fase A, para balancear las armas una sola vez. La XP del 40 al 50 sigue la curva actual
    (760 → 1180 por nivel): 9630 XP más, 19 088 en total.
    - Respuesta:sí

### Fase A
33. **Armas legendarias en el Gacha:** en los anillos, cuando una rareza se agota, su probabilidad pasa a las demás. Con las armas,
    al tener todas las comunes, especiales y épicas, **todas las armas que salgan serían legendarias** (cerca del 20 % de las tiradas).
    *Propuesta:* la legendaria se queda siempre en el 1 % de las armas, y lo que sobre da un anillo roto.
    - Respuesta:sí

### Fase B
34. **Báculo y Orbes:** tienen durabilidad, pero no golpean ni bloquean. ¿Qué los desgasta?
    *Propuesta:* 1 punto por cada habilidad de daño mágico que lances con ellos en la mano.
    - Respuesta:sí

### Fase C
35. **Goblin mágico (nv7):** Carga de Fuego nivel 20 cargada de 3 a 5 s hace **51 a 78 de daño**. Un jugador de nivel 7 tiene
    30 de vida más 2 por cada punto que le ponga, así que casi siempre muere de un golpe.
    *Propuesta:* su Carga de Fuego empieza en nivel 5 y sube con el nivel del jugador hasta el 20.
    - Respuesta:sí
36. **Cabañas goblin:** el texto dice **3** y la ficha dice **5**. ¿Cuántas?
    *Propuesta:* 5 en el mapa principal.
    - Respuesta:sí
37. **Oso blanco:** entendí que hay **1** en el mapa principal (sustituye a un oso normal al azar). La ficha decía 10:
    ¿esos 10 son los del bosque nevado élfico? 
    *Propuesta:* sí, 1 en el principal y 10 en el élfico.
    - Respuesta:sí

### Fase D
38. **Ballesta y Juicio divino:** "cada clic dispara" sin recarga: quien haga clic más rápido hace más daño, sin límite.
    *Propuesta:* mínimo 0.4 s entre disparos.
    - Respuesta:sí

### Fases E y F
39. **Destrucción del mapa:** el Espíritu del Fuego (cada 30 s) y el Dragón (cada 5 s) lanzan Estrella Ígnea, que rompe rocas y árboles y
    **evapora los lagos para siempre**. En una partida larga dejarían el mapa vacío.
    *Propuesta:* las habilidades de los enemigos hacen daño, pero no destruyen rocas, árboles ni lagos.
    - Respuesta:sí
40. **¿Dónde viven** en el mapa principal los Ogros, Tigres blancos, Minotauros, Demonios, Dragones y Golems?
    *Propuesta:* Ogros y Tigres en bosques; Minotauros, Golems y Dragones cerca de la Gran Montaña Antigua; Demonios en cualquier
    sitio lejos del spawn. Ninguno a menos de 3000 px de la casa.
    - Respuesta:sí
41. **Golem, Juicio terrenal:** dice "300 de daño físico y 400": ¿400 de daño **mágico**? ¿El meteoro cae donde está el golem o donde estás tú?
    *Propuesta:* 400 mágico, y cae donde está el golem (con 5 s para alejarte).
    - Respuesta:sí
42. **Dragón, Cataclismo:** 200 de daño al instante al morir mata a casi cualquiera que lo remate de cerca.
    *Propuesta:* 1.5 s de aviso con el círculo rojo antes de explotar.
    - Respuesta:sí
43. **Maldad:** ¿lo que te quita se recupera al salir del radio? ¿La muerte instantánea con menos del 5 % de vida la evita el tótem?
    *Propuesta:* se recupera un 1 % cada 2 s fuera del radio, y el tótem sí te salva.
    - Respuesta:sí
44. **Palabra "Muere":** escribiste que "no pueden usarla". ¿Ninguno de los dos demonios, o solo el de rango superior?
    *Propuesta:* ninguno (al de rango bajo le costaría del 50 al 90 % de su propia vida).
    - Respuesta: ninguno lo puede usar

### Fase G
45. **Darkness:** ¿cómo se cambia de modo?
    *Propuesta:* tecla **[Q]** y un botón "Modo" en el panel, como en Inversión Vital.
    - Respuesta:sí
46. **Demonio corrupto:** tiene el 200 % de tus estadísticas. Si se suman a las tuyas, quedas con el **triple** de todo, para siempre
    hasta que mueras. ¿Es lo que quieres?
    *Propuesta:* sumar solo la mitad de las suyas, para quedar con el **doble**.
    - Respuesta:sí

### Fase H: dominios
47. **Probabilidad de 0.01 %:** es 1 de cada 10 000 tiradas. Con las monedas que se ganaban en la simulación del 24/11 (unas 21 tiradas por hora)
    son **cerca de 465 horas de juego**. Con los enemigos nuevos habrá más monedas, pero seguirá siendo casi imposible.
    *Propuesta:* 0.5 % por tirada y dominio garantizado en la tirada 300 (unas 14 horas como máximo con esas monedas).
    - Respuesta:sí
48. **¿Qué dominio te toca?** ¿Uno al azar de los 4, o hace falta tener su habilidad (Desmantelar para Templo del mal, Afortunado para JackPot)?
    Como solo se puede tener uno, ¿se puede rechazar?
    *Propuesta:* solo salen los de las potenciadas que tengas; El Único y Vacío infinito no piden nada, pero el infinito es 10 veces
    más raro. Se puede rechazar y seguir tirando.
    - Respuesta:sí, El unico ocupas tener el Fuerza colosal y el infinito no pide nada
49. **Dominio de nivel máximo 3** (me pediste ayuda con esto). Como solo se puede tener uno y no vuelve a salir, no puede subir repitiéndolo.
    *Propuesta:* sube con puntos: **10** para el nivel 2 y **20** para el nivel 3. El nivel 3 es lo que tú diseñaste:

    | Dominio | Nivel 1 | Nivel 2 | Nivel 3 |
    |---|---|---|---|
    | Templo del mal | 6 ondas, 600 px | 8 ondas, 800 px | 10 ondas, 1000 px |
    | JackPot | 33 s, bonos al 33 % | 55 s, bonos al 55 % | 77 s, bonos al 77 % (y 177 %) |
    | El Único | ver duda 53 | ver duda 53 | ver duda 53 |
    | Vacío infinito | 300 px, 33 de daño/s, estadísticas ×3 | 400 px, 66/s, ×6 | 500 px, 99/s, ×9 |

    - Respuesta:si
50. **Hueco [5]:** ¿es solo para el dominio o es un cuarto hueco para cualquier habilidad?
    *Propuesta:* solo para el dominio, y se abre al conseguirlo.
    - Respuesta:si
51. **Azul, Rojo y Barrera infinita:** ¿ocupan tus huecos [2] [3] [4] como las demás habilidades?
    *Propuesta:* sí. Para el Vacío Púrpura mantienes a la vez las teclas de Azul y Rojo, y sueltas para lanzarlo.
    - Respuesta:sí
52. **JackPot** (lo pregunto mejor): entiendo que empieza en 0 % y que **cada vez que usas Afortunado** sube 9 %: 9 %, 18 %, 27 %…
    En cada uso se sortea si entras en JackPot y, al entrar, vuelve a 0 %. ¿Es así? Entonces no se activaría con una tecla.
    *Propuesta:* así; la tecla [5] solo sirve para apagarlo antes de tiempo.
    - Respuesta: si
53. **El Único nuevo** (me pediste equilibrarlo): el día dura 10 minutos, así que el mediodía va del minuto 4:30 al 5:30.
    Multiplica vida, fuerza, escudos y energía; la velocidad y la cadencia nunca pasan de ×2 para que se pueda controlar.

    | Nivel | Sube durante la mañana | Mediodía (1 min) | Baja durante la tarde | Noche |
    |---|---|---|---|---|
    | 1 | ×1 → ×1.5 | ×2.5 | ×1.5 → ×1 | ×0.7 |
    | 2 | ×1 → ×2 | ×3.5 | ×2 → ×1 | ×0.8 |
    | 3 | ×1 → ×2.5 | ×5 (vida ×10) | ×2.5 → ×1 | ×0.9 |

    Como siempre está activo, no tendría tecla, coste ni el castigo de 199 s. ¿Te parece bien?
    - Respuesta:si
54. **Anillo Sol y Luna:** de día eres inmortal y con su botón puedes hacer que sea de día cada 10 s: serías **inmortal para siempre**, con energía
    infinita. Además, 0.001 % son unas 100 000 tiradas (unas 4650 horas).
    *Propuesta:* el cambio de hora con el botón dura 60 s y recarga en 300 s; sale al 0.05 %, solo desde el nivel 50.
    - Respuesta:si

### Carril M: mapas y bocetos
55. **Tamaños** (la duda 30 quedó sin respuesta y el boceto élfico es el doble de ancho que de alto).
    *Propuesta:* Humano, Semihumano y Enano de 10 000 × 10 000 px; Élfico de 20 000 × 10 000 px.
    - Respuesta:si
56. **Boceto humano:** entiendo que arriba está el castillo, en el centro una fuente y los cuadros pequeños son casas. ¿Qué son el **cuadrado morado
    grande** de abajo a la izquierda y el **edificio rojo en forma de "m"** de abajo a la derecha?
    *Propuesta:* un coliseo y un mercado.
    - Respuesta:si
57. **Boceto élfico:** ¿qué son los **3 círculos** del bosque oscuro y el **óvalo gris** de la nieve?
    *Propuesta:* zonas de goblins y zona de osos blancos.
    - Respuesta:si
58. **Boceto semihumano:** el camino también sale por el **borde derecho**. ¿Lleva a algún sitio?
    *Propuesta:* no; se entra por la izquierda y la derecha queda cerrada.
    - Respuesta:si
59. **Boceto enano:** ¿la aldea de abajo está **dentro de una cueva** (oscura, con antorchas) o al aire libre? ¿La zona gris de arriba se puede pisar?
    *Propuesta:* dentro de una cueva, y la zona gris es roca maciza.
    - Respuesta:dentro de una cueva con antorchas y arriba abra un dragon pero no se podra llegar aun a el solo pongo como ambiental
60. **Habitantes "interactuables pero no matables":** ¿qué se hace con ellos: hablar, comprar, misiones? ¿Te atacan si los golpeas?
    ¿Los 20 humanos de la ciudad tampoco se pueden matar?
    *Propuesta:* por ahora solo hablan (una frase al azar con [E]), no atacan y ninguno se puede matar, tampoco los humanos.
    - Respuesta:si
61. **Morir en otro mapa:** si el mapa se pausa al salir, ¿también se pausan los 10 minutos de tu tumba?
    *Propuesta:* no se pausan; reapareces en la casa del mapa principal y tienes 10 minutos para volver.
    - Respuesta:si

**Todas resueltas (03/12/2026): no quedan dudas abiertas.** Las decisiones están también en los archivos 01 a 04.

---

## 5. Lo que doy por decidido (corrígeme si algo está mal)

- **Armas:** son **17** en total (5 comunes, 5 especiales, 4 épicas y 3 legendarias), no 14 como decía la Fase A. Las rarezas salen 60/30/9/1, como los anillos.
- **Martillo, Lanza y Hacha:** los valores que dejaste a mi criterio los saco de pruebas en su fase.
- **Báculo y Orbes:** el número es un **extra**: ×0.1 significa +10 % de daño mágico y ×5 significa +500 %.
- **Aparición por nivel:** cuenta el nivel más alto que hayas alcanzado en la partida. Al morir, el mundo no retrocede.
- **Lobos a nv5 y lobo solitario a nv7:** del nivel 1 al 5 solo hacen falta 15 XP, así que la fauna que queda debería bastar. Lo mediré en la Fase C.
- **Demonios, Dragones y Golems:** salen desde el nivel **30** y el Demonio superior desde el **35**, como en `Notas_Futuras.md`. (La Fase F y `02_Fauna.md` ya están corregidas.)
- **Darkness:** cada modo usa el valor del nivel actual del arma, así que Crimson Shadow (nv3) siempre usa sus valores máximos.
- **Espíritus elementales:** 1 de cada tipo en el mapa principal, desde nv12. Los de los otros mapas son solo ambientales.
- **Dominio y Anillo Sol y Luna:** se pierden al morir sin tótem y se guardan en la tumba, como todo lo demás.
- **Anillo del ladrón:** aumenta las monedas de caza y cofres, no las de vender anillos rotos ni las de subir de nivel.
  Texto: "Lo ajeno siempre encuentra tu bolsillo".
