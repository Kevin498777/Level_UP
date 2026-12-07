# LEVEL_UP — Fauna y enemigos por nivel de aparición (diseño futuro)

> Copiado de `Notas_Futuras.md` (sección Fauna mágica) y ordenado por el **nivel desde el que aparece** cada especie.
> Los valores no se han cambiado. Se indica el rango original (S, A, B, C, D, F), la fase y qué necesita.
> En **Existe** = ya está en el juego (solo cambia su nivel de aparición).

**Leyenda:** HP vida · D daño (F físico / M mágico) · V velocidad · H huida · E empuje · XP experiencia ·
Di dinero · CM cantidad en el mapa · R reaparición · EM/EF escudo mágico/físico · DF/DM defensa física/mágica.

## Resumen por nivel

| Nivel | Especie | Rango | Estado | Fase | Necesita |
|---|---|---|---|---|---|
| 1 | Conejo salvaje | F | Existe | C | — |
| 1 | Venado | F | Existe | C | — |
| 1 | Zorro | F | Existe | C | — |
| 1 | Jabalí | F | Existe | C | — |
| 1 | Oso | D | Existe | C | — |
| 1 | Slimes pequeños | F | Nuevo | C | — |
| 5 | Lobos (manada) | F | Existe (hoy desde nv1) | C | — |
| 5 | Lobo Alfa | D | Existe (hoy desde nv1) | C | — |
| 5 | Cocodrilo | F | Existe (hoy desde nv1) | C | — |
| 5 | Slimes | F | Nuevo | C | División en 4 |
| 5 | Gran Slime | D | Nuevo | C | División en 2, salto en área |
| 5 | Ranas venenosas | D | Nuevo | C | Lagos; veneno |
| 5 | Armadillo mágico | D | Nuevo | C | Zona montañosa |
| 5 | Goblins normales y arqueros | D | Nuevo | C | Madrigueras/cabañas; Arco |
| 7 | Lobo solitario | C | Existe (hoy desde nv1) | C | — |
| 7 | Goblin mágico | C | Nuevo | C | Carga de Fuego |
| 10 | Goblin General | C | Nuevo | C | Mazo (¿Martillo de guerra, fase B?) |
| 10 | Oso blanco | C | Nuevo | C | — |
| 12 | Ogros | C | Nuevo | E | Mandoble; lobo de mascota |
| 12 | Tigre blanco | B | Nuevo | E | Clones (Ilusión) |
| 12 | Espíritus elementales | B | **Sin diseñar** | E | — |
| 15 | Ogro General | B | Nuevo | E | Hacha de batalla (fase D) |
| 15 | Minotauros | B | Nuevo | E | Modo Taurus |
| 30 | Demonios de rango bajo | A | Nuevo | F | Palabras Malditas |
| 30 | Dragones | A | Nuevo (sin habilidades) | F | — |
| 30 | Golems del infinito | A | Nuevo (sin habilidades) | F | — |
| 35 | Demonios de rango superior | S | Nuevo | F | Dagas del tirano (D), Palabras Malditas, Espectro, Corrosión, "Maldad" |
| 30 | Bestia Mítica | S | **Sin diseñar** | F | — |

---

## Fase C — nivel 1 a 10 (HECHA el 03/12/2026, valores finales en `../../Diseno/Fauna.md`)

### Ya existen (solo se les pone nivel de aparición)

**Conejo salvaje** (nv1) — |5–20 HP|D=0|V/H=45/160|XP=0.5|Di=1(5%)|CM=15 madrigueras (2–10 c/u)|
Huye a su madriguera al detectar peligro a 100 px y se oculta 60 s.

**Venado** (nv1) — |20–40 HP|D=0|V/H=40/235|XP=2|Di=1–2(25%)|CM=70|
Muy tímido (huye a 160 px). Regenera +1 HP cada 2 s después de recibir daño.

**Zorro** (nv1) — |15–30 HP|D=5–10(F)|V/H=42/150(×1.3 cazando)/150|XP=3|Di=1–3(40%)|CM=30|E=1/daño|
Roba 30 % de velocidad al objetivo fijado. Caza conejos. 30 % de activar Paso 0 (invisibilidad 5 s).

**Jabalí** (nv1) — |40–70 HP|D=10–18(F)|V/H=30/195/175|XP=5|Di=2–5(70%)|CM=40|E=40|
Al recibir daño entra en Rabia 6 s y embiste al agresor con empuje masivo.

**Oso** (nv1) — |150 HP|D=15–25(F)|V/H=90/120|XP=15|Di=8–12|CM=12|E=25 fijo|
Rugido cada 10 s: 10 de daño mágico y 30 % de ralentización. Resta 30 % extra directamente al escudo. Habita en cuevas indestructibles.

**Lobos (manada)** (nv5) — |25 HP|D=8(F)|V/H=40/165/210|XP=5|Di=5–10|CM=8 manadas (4 c/u)|E=1/daño|
10 % de aplicar Desangrado. Huyen si queda solo 1.

**Lobo Alfa** (nv5) — |40 HP|D=15(F)|V/H=40/165|XP=8|Di=7–10|CM=1 por manada|E=1/daño|
30 % de aplicar Desangrado. Lidera la manada y da +3 XP al eliminarla completa.

**Cocodrilo** (nv5) — |70 HP + 30 Escudo(F)|D=18–30(F)|V/H=210/65|XP=10|Di=6–12|CM=2–3 por lago|E=20 fijo|
Emboscada sumergida: intocable hasta entrar en la zona profunda del lago. Escudo físico regenerable.

**Lobo solitario** (nv7) — |50 HP|D=18(F)|V/H=40/165|XP=10|Di=10|CM=6|E=10|
Onda Sonora cada 10 s: 5 de daño mágico y 10 % de ralentización. 20 % de aplicar Desangrado.

> **Aviso de balance:** hoy los lobos y el lobo solitario son la mayor parte de la XP de nv1-5. Si salen desde 5 y 7 hay que
> volver a medir el tiempo a nv5/nv10 (ver duda 8 de la hoja de ruta).

### Nuevos

**Slimes pequeños** (nv1) — |10 HP|D=4(M)|V=20|XP=0.5|Di=2(50%)|CM=40|E=10|R=2 cada 1 min mientras exista cualquier tipo de slime|

**Slimes** (nv5) — |40 HP|D=16(M)|V=40|XP=3|Di=4(100%)|CM=20|E=20|R=1 cada 1 min mientras exista 1|
Pasiva: se divide en 4 slimes pequeños.

**Gran Slime** (nv5) — |80 HP|D=22(M)|V=50|XP=5|Di=6(100%)|CM=10|E=40|R=1 cada 1 min mientras exista 1|
- Activa: cada 5 s da un gran salto que hace daño en área (D=10) en una onda pequeña y ralentiza un 15 %.
- Pasiva: se divide en dos slimes.

**Ranas venenosas** (nv5) — verdes con la espalda morada, distintas y más grandes que las ranas normales.
|30 HP|D=5(M)|V=50|XP=8|Di=8|CM=20|E=10|
- Pasiva Veneno: si te golpea, veneno 30 s, 1 de daño mágico por segundo.
- Solo 1 o 2 por lago (cualquier tipo de lago); reaparece 1 cada minuto sin pasar el máximo.

**Armadillo mágico** (nv5) — |100 HP|D=20(M)|V=80|XP=10|Di=8|CM=15 (¿o 30?)|E=25 fijo|EM=50/EF=50|
- Activa **Coraza Dual**: al bajar del 50 % de vida genera escudo adicional EM=150/EF=150.
- Pasiva **Caparazón de acero**: al bajar del 10 % de vida da 3 parpadeos azules (uno por segundo) y se vuelve invulnerable,
  curándose 5 de vida/s hasta el máximo. **Cortar** o **Desmantelar** cancelan esta pasiva.
- Sale más en la zona montañosa; reaparece 1 cada minuto sin pasar el máximo.

**Goblins (manada)** (nv5) — viven en lo más oscuro del bosque, en **3 cabañas pequeñas** (madrigueras).
- Goblin normal (espada corta): |40 HP|D=10(F)|V=60|XP=6|Di=7|CM=5 madrigueras|E=10|DF=5|
- Goblin arquero (tarda 3 s en disparar): |30 HP|D=8(F)|V=40|XP=6|Di=7|CM=5 madrigueras|E=20|DM=10|
  30 % de tirar una flecha envenenada (1 de daño por segundo durante 10 s).
- **Por madriguera:** Goblin General 50 % · Goblin mágico 30 % · 2–3 normales · 2–3 arqueros · máximo **6** goblins.
- Las cabañas se pueden destruir y dan **1 moneda** cada una. Si no se destruye, los goblins reaparecen ahí a los **3 min**.
  Si se destruye, a los 3 min aparece otra en **otro bosque aleatorio**.

**Goblin mágico** (nv7) — |30 HP|Carga de Fuego a nivel 20 (¿o 15?)|V=50|XP=10|Di=10|CM=5 manadas|E=20|DM=15|
Dispara Carga de Fuego cargándola de 3 a 5 s.

**Goblin General** (nv10) — usa un mazo. |100 HP|D=20(F)|V=70|XP=15|Di=15|CM=5 madrigueras|E=20|DF=25|
Golpe brutal: golpe al suelo que genera una onda sonora de 40 de daño mágico y 20 % de ralentización.

**Oso blanco** (nv10) — |200 HP|D=30(F)|V/H=100/130|XP=25|Di=20|CM=10|E=30 fijo|
- Activa: Rugido feroz cada 10 s: 35 de daño mágico y 20 % de ralentización.
- Se cura en combate 1 de vida cada 2 s.

---

## Fase E — nivel 12 a 15 (HECHA el 04/12/2026, valores finales en `../../Diseno/Fauna.md`)

**Ogros** (nv12) — usan Mandoble. |120 HP|D=25(F)|V=50|XP=20|Di=20|CM=4 grupos|E=15|DF=30|
Tienen un lobo normal de mascota; atacan el lobo y el ogro. Grupos de 2 ogros y un Ogro General.

**Tigre blanco** (nv12) — |350 HP|D=40(M)|V=120|XP=50|Di=60|CM=3|E=20|
- Activa **Ilusión**: genera 2 clones de sí mismo con el 25 % de sus estadísticas que atacan al objetivo.
- Pasivas: 30 % de aplicar Desangrado. **Rugido intimidante** cada 15 s: 1 de daño mágico, 20 % de ralentización y
  **bloquea tu habilidad [4] durante 10 s**.

**Espíritus elementales** (nv12) — Fuego, Agua, Tierra y Viento. *Aún no pensados.*

**Ogro General** (nv15) — usa Hacha de batalla. |250 HP|D=30(F)|V=60|XP=30|Di=30|CM=4 grupos|E=20|DF=50|
Tiene un lobo normal de mascota. Primero atacan los ogros normales; si muere alguno, ataca él.

**Minotauros** (nv15) — |300 HP|D=35(M)|V=80|XP=40|Di=40|CM=5|E=20|DF=50/DM=50|
- Activa: Rugido feroz cada 10 s: 35 de daño mágico y 20 % de ralentización.
- Activa **Taurus**: ojos rojos y embiste con D=40(M), V=100.
- Pasivas: 20 % de aplicar Desangrado. Si su vida baja del 50 % activa el modo Taurus.

---

## Fase F — nivel 30 a 35 (HECHA el 04/12/2026, valores finales en `../../Diseno/Fauna.md`)

**Demonios de rango bajo** (nv30) — |500 HP|D=50(M)|V=100|XP=100|Di=60|CM=1|E=30|DF=70/DM=70|
Activa: Palabras Malditas al máximo. Pasiva: regeneración 1 de vida por segundo.

**Dragones** (nv30) — |700 HP|D=70(M)|V=120|XP=150|Di=100|CM=1|E=40|DF=100/DM=100|
Activas y pasivas: *sin definir.*

**Golems del infinito** (nv30) — |500 HP|D=50(M)|V=50|XP=100|Di=60|CM=1|E=20|DF=500/DM=500|
Activas y pasivas: *sin definir.*

**Demonios de rango superior** (nv35) — usan Dagas del tirano. |1000 HP|D=100(M)|V=150|XP=200|Di=150|CM=1|E=30|DF=100/DM=100|
- Activas: Palabras Malditas al máximo **sin debuff de vida**, Espectro al máximo, **Maldad** (*sin definir*).
- Pasivas: regenera 10 de vida/s; regenera 1 de defensa física y mágica por segundo; Corrosión en sus disparos cada 5 s (no acumulable).

**Bestia Mítica** (nv30) — *sin diseñar.*

---

## Decisiones del 03/12/2026 (mandan sobre lo de arriba)

Los diseños de **Espíritus elementales, Golems, Dragones y "Maldad"** están en `00_Hoja_de_Ruta.md` (Ideas sin diseñar). La Bestia Mítica queda descartada por ahora.

- **Aparición:** cuenta el nivel más alto alcanzado en la partida; al morir el mundo no retrocede.
- **Las habilidades de los enemigos no destruyen** rocas, árboles ni lagos.
- **Goblins:** normal con Espada Ligera, General con Martillo de guerra; 5 cabañas, en cualquier bosque. La Carga de Fuego del mágico empieza en nivel 5 y sube con el jugador hasta el 20.
- **Armadillo:** 20 en el mapa. **Oso blanco:** 1 en el mapa principal (sustituye a un oso al azar) y 10 en el élfico.
- **Ogros:** grupos de 3; desde el nivel 15 el tercero es el General. **Tigre blanco:** clones de 10 s, cada 20 s.
- **Zonas:** Ogros y Tigres en bosques; Minotauros, Golems y Dragones cerca de la Gran Montaña Antigua; Demonios en cualquier sitio. Ninguno a menos de 3000 px de la casa.
- **Espíritus:** 1 de cada tipo en el mapa principal, desde el nivel 12.
- **Golem:** el Juicio terrenal hace 300 físico y 400 mágico, y cae donde está el golem. **Dragón:** 1.5 s de aviso antes del Cataclismo.
- **Maldad:** se recupera un 1 % cada 2 s fuera del radio; el tótem salva de la muerte instantánea.
- **Demonios:** ninguno usa la palabra "Muere"; el de rango bajo paga vida por las demás y el superior no. El superior hace daño mágico.
