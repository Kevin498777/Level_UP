# LEVEL_UP — Nuevo sistema de calidad de armas (diseño futuro)

> Copiado de `Notas_Futuras.md` (sección Herramientas) y ordenado en tablas. Los valores no se han cambiado.
> Fases: Común → **A**, Especial → **B**, Épico → **D**, Legendario → **G** (ver `00_Hoja_de_Ruta.md`).
> Notación: "a → b" = de nivel 1 a nivel máximo. El daño es **× Fuerza**.

## Rarezas

| Rareza | Nivel máximo | Coste por nivel | Cómo sube | Fase |
|---|---|---|---|---|
| Común | 10 | 1 punto | Puntos de mejora | A |
| Especial | 10 | 2 puntos | Puntos de mejora | B |
| Épico | 5 | 3 puntos | Puntos de mejora | D |
| Legendario | 3 | — | Solo si vuelve a salir en el Gacha | G |

---

## Común (Fase A) — las armas actuales, ahora hasta nivel 10

| Arma | Daño | Velocidad | Durabilidad | Cadencia | Empuje | Extra |
|---|---|---|---|---|---|---|
| Espada Ligera | 2.2 → 3.0 | −17 % → −5 % | 220 → 300 | 1.48 → 1.78 | 8 | |
| Espada Larga | 3.4 → 5.0 | −34 % → −10 % | 190 → 230 | 1.06 → 1.30 | 12 | |
| Mandoble | 6.6 → 9.0 | −70 % → −30 % | 148 → 180 | 0.64 → 0.80 | 20 | |
| Escudo | 0 | −34 % → −10 % | 100 → 300 | — | 40 | Reducción de desgaste 20 % → 70 %; bonus a escudos +15 % → +30 % |
| Arco | 5.0 → 10.0 | −15 % → −3 % | 100 → 150 | — | 25 | Flechas 10 → 30; coste de 10 flechas 10 → 30. Mientras carga, el portador va un 10 % más lento además de su debuff |

> Comparado con hoy: mismos valores de nivel 1 y de nivel máximo; solo cambia que el máximo es 10 en vez de 5.
> Lo nuevo del Escudo es el **bonus a escudos +15 % → +30 %** (hoy no existe).

Nota original: "Estadísticas normales: nuevo nivel 10 pero cuesta 1 punto subir cada nivel" (ver duda 1 de la hoja de ruta).

---

## Especial (Fase B)

| Arma | Daño | Velocidad | Durabilidad | Cadencia | Empuje | Extra |
|---|---|---|---|---|---|---|
| Dagas Simples *(ya existe, pasa a Especial)* | 1.5 → 2.5 | −20 % → +10 % | 150 → 400 | 2.13 → 2.63 | 4 | |
| Martillo de guerra | 4 → 8 | −60 % → −20 % | 150 → 200 | 1.0 → 2 | 0 | No golpea a un solo objetivo: golpea el suelo y genera una **onda pequeña** de daño en área |
| Lanza | 4 → 7 | −30 % → −5 % | 200 → 250 | 1.4 → 2 | 4 | Arma larga, para daño a distancia media |
| Báculo | Daño mágico de las habilidades × 0.1 → × 0.9 | −20 % → −5 % | 50 → 120 | — | — | Potencia el daño mágico de las habilidades |
| Arco Élfico | 10.0 → 20.0 | −20 % → +10 % | 150 → 200 | — | 30 | **Flechas infinitas**. Se dibuja una línea roja de puntitos separados (mira) |

---

## Épico (Fase D)

| Arma | Daño | Velocidad | Durabilidad | Cadencia | Empuje | Extra |
|---|---|---|---|---|---|---|
| Hacha de batalla | 10 → 20 | −50 % → −10 % | 200 → 300 | 1.5 → 2.5 | 10 | Gira alrededor del personaje haciendo daño en área; empieza despacio y acelera cada segundo hasta un tope de giro |
| Ballesta | 4 → 8 | −10 % → +20 % | 300 → 500 | — | 20 | Flechas 50 → 100; coste de llenar el carcaj 10 → 30. **Sin recarga**: cada clic dispara al daño y distancia máximos. Línea roja de puntitos |
| Dagas del tirano | 3 → 6 | −10 % → +30 % | 300 → 600 | 3 → 5 | 10 | **Furia** (abajo) |
| Orbe mágico | Daño mágico de las habilidades × 0.3 → × 1.5 | −15 % → 0 % | 70 → 150 | — | — | Regeneración de energía +2 cada 1 s; energía máxima +20 |

### Furia de las Dagas del tirano
- Mientras golpeas: **+1 furia/s**; si dejas de atacar: **−1 furia/s**. No hace falta acertar a nadie.
- Al llegar a **100**: durante **10 s** → Vida +10 %, velocidad +10 %, daño +10 %.
- Enfriamiento de la furia **20 s** (no se carga furia en ese tiempo).

---

## Legendario (Fase G) — nivel máximo 3, solo sube si vuelve a salir en el Gacha

### Darkness (Mandoble)
Ficha general: daño 20 → 50 · velocidad −40 % → +30 % · durabilidad 498 → 999 · cadencia 0.8 → 1 · empuje 40.
Tiene **3 modos**; cada uno se desbloquea con el nivel del arma.

| Modo | Desde | Daño | Velocidad | Durabilidad | Cadencia | Empuje |
|---|---|---|---|---|---|---|
| Darkness Neutral | nv1 | 20 → 50 | −30 % → 0 % | 498 → 999 | 0.8 → 1 | 40 |
| Shadow Darkness | nv2 | 60 → 150 | −80 % → −40 % | 498 → 999 | 0.4 → 0.9 | 49 |
| Darkness of the Crimson Shadow | nv3 | 10 → 40 | 0 % → +40 % | 498 → 999 | 3 → 5 | 10 |

**Pasivas por modo**
- **Neutral:** Espectro activo sin restricciones. Si golpeas a alguien se cancela, espera 2 s y se vuelve a activar solo, mientras estés en este modo.
- **Shadow:** Fuerza Colosal al máximo sin restricciones; se quita al cambiar de modo.
- **Crimson Shadow:** furia **+5/s** golpeando, **−1/s** sin atacar (no hace falta acertar). Al llegar a 100, durante **15 s**:
  vida total +20 %, velocidad +20 %, daño +20 %, cadencia +0.5, regeneración de vida 10/s y **corrupción +0.1/s**.
  Enfriamiento de la furia 10 s.

**Corrupción**
- No se elimina con nada. Solo desaparece si el personaje muere y pierde todo; se guarda en la tumba y vuelve al revivir con tótem.
- Si llega a **100**, el personaje se divide en dos: la mitad, con el **200 % de tus estadísticas totales**, se vuelve
  **demonio** y te ataca.
  - Si **te mata**: destruye la tumba en una explosión oscura que deja un **cráter rojo**; el progreso no se puede recuperar.
  - Si **lo eliminas**: obtienes sus estadísticas base (vida, defensa, energía, regeneración de energía…), ya nunca tienes
    corrupción y la espada evoluciona a **Eternal Darkness Requiem**.

### Eternal Darkness Requiem (evolución de Darkness)
Daño 299 · velocidad +49 % · durabilidad 9498 · cadencia 4 · empuje 9.
- Espectro sin restricciones (como el modo Neutral: se cancela al golpear, 2 s y vuelve).
- Fuerza Colosal al máximo siempre que esté desenfundada.
- Furia **+10/s** golpeando y **no baja** al dejar de atacar. Al llegar a 100, durante **30 s**: vida total +99 %,
  velocidad +99 %, daño +99 %, cadencia +9, regeneración de vida 99/s. Sin corrupción. Enfriamiento de la furia 10 s.

### Orbe divino del infinito
Velocidad 0 % → +20 % · durabilidad 100 → 200 · daño mágico de las habilidades × 2 → × 5 ·
regeneración de energía +5 cada 1 s · energía máxima +100.

### Juicio divino (Arco)
Daño 10 → 30 · velocidad 0 % → +30 % · durabilidad 500 → 999 · flechas infinitas · empuje 0.
- Sin recarga: cada clic dispara al daño y distancia máximos. Línea **dorada** de puntitos.
- **Pasiva:** si una flecha golpea a un objetivo, tras **10 s de carga** queda marcado con un punto de mira dorado:
  cada **0.3 s** aparecen **4 flechas** (una en cada punto cardinal) que salen hacia él a gran velocidad, **50 de daño** cada una,
  durante **20 s**. Las flechas no lo persiguen.

---

## Quién usa estas armas (enemigos)

| Arma | Enemigo | Fase del enemigo |
|---|---|---|
| Mandoble | Ogros | E |
| Arco | Goblins arqueros | C |
| Espada corta (¿Ligera / Dagas?) | Goblins normales | C |
| Mazo (¿Martillo de guerra?) | Goblin General | C |
| Hacha de batalla | Ogro General | E |
| Dagas del tirano | Demonios de rango superior | F |

---

## Decisiones del 03/12/2026 (mandan sobre lo de arriba)

- **Fase A hecha:** las 6 armas actuales ya usan este sistema. En la creación solo se eligen comunes.
- **Fase B hecha:** Martillo de guerra, Lanza, Báculo y Arco Élfico.
- **Fase D hecha (04/12):** Hacha de batalla, Ballesta, Dagas del tirano y Orbe mágico. El giro del Hacha empieza al 40 % de su cadencia y llega al tope en 3 s.
- **Fase G hecha (04/12):** las 3 legendarias y Eternal Darkness Requiem. Al romperse conservan su nivel y se reparan por 4 puntos. Valores finales en `../../Diseno/Level_UP_Especificaciones.md` (8).
- **Gacha:** rareza 60/30/9/1 y la legendaria siempre al 1 % de las armas.
- **Martillo:** golpea de frente y además suelta una onda con un pequeño empuje. **Lanza:** el doble de alcance que el Mandoble, en estocada.
- **Báculo y Orbes:** no golpean; el número es un extra (×0.1 = +10 % de daño mágico) solo con el arma en la mano. Pierden 1 de durabilidad por cada habilidad de daño mágico. El Orbe mágico llega a nivel 5.
- **Hacha:** gira al mantener [Espacio], con un límite de aceleración. **Ballesta y Juicio divino:** mínimo 0.4 s entre disparos; las flechas de la Ballesta cuestan energía.
- **Juicio divino:** la marca sale al recibir el daño y las flechas empiezan a los 10 s.
- **Darkness:** se cambia de modo con [Q] o el botón "Modo". La corrupción se guarda en el arma. Al vencer al demonio se suma la mitad de sus estadísticas (quedas con el doble).
