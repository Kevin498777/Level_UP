# LEVEL_UP — Razas (personajes NPC)

> Documento de información (no técnico) con la ficha de cada raza.
> Pensado como contexto de referencia para la IA y para el equipo.
> Actualizado: 2 de diciembre de 2026 (Fase 7 del plan de NPC, `Plan_Personajes_NPC.md`).
> Los valores ajustables están en el código: `humanos.py`, `semihumanos.py`, `elfos.py`,
> `enanos.py`, `guardian.py`, `facciones.py` y `titulos.py`.

---

## Resumen

| Raza | Cuántos | Nivel máx. | Armas | Aparecen en |
|---|---|---|---|---|
| Humanos | 6 | 40 | Cualquiera | Sus puntos del mapa |
| Semihumanos | 4 (lobo, conejo, oso, cocodrilo) | 20 | Según el tipo | Sus puntos del mapa (al este) |
| Elfos | 4 | 30 | Arco | El 80 % escondidos en un arbusto de bosque |
| Enanos | 4 | 30 | Espada Larga o Mandoble | A la salida de una cueva de oso |
| Guardianes | 2 | No suben | Mandoble al máximo | A cada lado de la puerta norte |

Total: **20 NPC**, además de los 3 vendedores y la fauna.

**Reglas comunes a todas las razas (salvo los guardianes):**

- **Habilidades:** 3 al azar al nacer, que no cambian. **Ningún NPC usa las Artes de las
  Sombras** (Invocar Conejos, Invocar Lobos, Sombra Araña); son solo del jugador.
- **Suben de nivel** con la XP de lo que cazan y reparten sus puntos con un estilo (tanque,
  daño, equilibrado, habilidades). En el nivel 20 consiguen una potenciada al azar.
- **No usan** monedas, el Gacha ni los vendedores, y no recogen cofres, frutales ni orbes.
- **Si mueren** reaparecen a los **5 min** en el nivel 1, recordando lo que los mató, que
  después evitan.
- **Lejos de la cámara** se simulan resumidos: ganan XP por minuto según una tabla, pueden
  morir según el peligro de la zona y resuelven las peleas entre ellos con una tirada.
- **Fuego amigo:** sus armas y habilidades no hieren a los de su raza.
- **Lo que no es un personaje** (tus sombras, el maniquí, los vendedores, la tumba) solo es
  objetivo de un NPC si le ataca. El maniquí, los vendedores y la tumba nunca atacan.
- **Matar a un NPC** te da **2 × su nivel** de XP y **5 + su nivel** monedas. Lo que mata un
  NPC no te da nada a ti.

---

## Odio entre razas

Cada 5 s, si dos personajes que se pueden odiar están a la vista (400 px) y ninguno está ya
peleando, se tira el porcentaje; si sale, empiezan a pelear "sin razón". **El jugador cuenta
como humano.** Cualquier personaje golpeado se defiende de su agresor.

| Quien odia ↓ / a quién → | Humanos (y tú) | Elfos | Enanos | Semihumanos |
|---|---|---|---|---|
| Humanos | — | 0 % | 0 % | 0 % |
| Semihumano lobo | 40 % | 0 % | 5 % | — |
| Semihumano conejo | 5 % | 0 % | 5 % | — |
| Semihumano oso | 20 % | 0 % | 5 % | — |
| Semihumano cocodrilo | 20 % | 0 % | 5 % | — |
| Elfos | 30 % | — | 20 % | 0 % |
| Elfos del frío (Mapa Élfico) | 60 % | — | 20 % | 0 % |
| Elfos oscuros (Mapa Élfico) | 100 % | — | 20 % | 0 % |
| Enanos | 10 % | 30 % | — | 10 % |
| Guardianes | 0 % | 0 % | 0 % | 0 % |

---

## Humanos

- **6**, con las estadísticas iniciales del jugador: vida 30, fuerza 2, velocidad 1,
  energía 100 y escudos 0.
- **Cualquier arma común** (desde el 03/12/2026 sin Dagas, que son especiales) y 3 habilidades al azar.
- **No odian a nadie:** solo se defienden.
- **Matar a un humano** suma **+10 de "asesino"**, una estadística oculta que se conserva al
  morir. Con 100 o más, los guardianes te cierran el paso a la puerta norte.

## Semihumanos

Uno de cada tipo. Equilibrados con duelos el 01/12/2026: cada tipo gana entre el 44 y el 53 % de
los duelos contra un jabalí y un lobo solitario.

| Tipo | Armas | Vida | Fuerza | Velocidad | Cadencia | Energía | Escudos | Carácter |
|---|---|---|---|---|---|---|---|---|
| Lobo | Ligera, Larga, Mandoble, Dagas | 35 | 3 | 2 | +0 | 50 | 0 | Rápido y agresivo |
| Conejo | Ligera, Dagas | 20 | 2,5 | 4 | +0 | 50 | 0 | Frágil y muy rápido |
| Oso | Ligera, Larga, Escudo | 80 | 5 | 0,8 | +1 | 30 | 20 | Lento y duro |
| Cocodrilo | Larga, Dagas | 40 | 2 | 1 | +0 | 50 | 25 | Acorazado; ×3 de velocidad en el agua |

Los escudos de la tabla valen tanto para el escudo físico como para el mágico.

## Elfos

- **4**, solo con **Arco**: vida 80, fuerza 5, velocidad 1, energía 200 y escudos 0.
- **Solo atacan animales hostiles** (lobos, osos, cocodrilos); no cazan pasivos ni neutrales.
- **Arbustos:**
  - Explorando, a menudo se esconden en un arbusto cercano y esperan allí de 15 a 40 s.
  - Escondidos no se les ve, y disparan el arco cargado al máximo a lo que se ponga a
    280 px, sin salir del arbusto. Es una emboscada.
  - Huyendo buscan el arbusto más cercano; dentro, los animales les pierden la pista.
- El 80 % nace (y reaparece) escondido en un arbusto de un bosque.
- **Mapa Élfico (09/12/2026)**: 12 elfos normales en el centro (4 en el castillo), 6 **elfos del frío**
  en el este (×1.2 estadísticas y recompensa, 60 % de odio a los humanos, flecha de hielo: −20 % de
  velocidad 2 s sin sumarse) y 6 **elfos oscuros** en el Bosque Oscuro (×1.6, 100 % de odio a los
  humanos, flecha envenenada de 1 por segundo 10 s; ellos y los monstruos se ignoran). Cada uno se
  queda en su zona. Detalle en `Mapa_Elfico.md`.

## Enanos

- **4**, con **Espada Larga o Mandoble**: vida 100, fuerza 3,5, velocidad 1, energía 50 y
  escudos 20. Son los más duros (ganan el 75 % de los duelos de referencia).
- **No atacan osos y los osos no los atacan.**
- Aparecen a la salida de una cueva de oso al azar y después exploran.

## Guardianes

- **2**, uno a cada lado de la **puerta norte** (de la futura Ciudad Humana), del **doble de
  tamaño** que el jugador.
- **Mandoble** al máximo, siempre desenfundado y sin desgaste. Sin habilidades.
- Vida 999, fuerza 9, cadencia +2, energía 0 y escudos 999. Caminan a **70 px/s**. No suben de
  nivel y regeneran vida fuera de pelea.
- **No se mueven de su puesto** salvo que les golpees. **Pelean en equipo:** si golpeas a uno,
  van los dos a por ti. Te persiguen hasta 15 s después del último golpe, sin alejarse más de
  800 px de su puesto, y después vuelven.
- **Ningún animal los ataca** y ellos no cazan.
- **Cierran el paso** (se ponen delante de la puerta, mirándote, sin atacar) a un jugador con
  **asesino ≥ 100** que se acerque a 500 px, **salvo que sea Hereje**.
- **Matar a un guardián** da **200 XP**, **200 monedas** y el **título Hereje**. Reaparece en
  su puesto a los 5 min.

### Título Hereje

- Los vendedores te cobran un **30 % más** (un anillo de 100 cuesta 130).
- Los guardianes no te cierran el paso aunque seas asesino.
- Se ve en rojo en la ficha del personaje, con el tiempo que le queda.
- **Se quita** pasada **1 hora de juego** desde el último guardián que mataste, o si mueres y
  la tumba desaparece sin que la recuperes. Morir y recuperar la tumba no lo quita.

---

## Relación con la fauna

| Raza | Regla |
|---|---|
| Elfos | Solo atacan animales hostiles. |
| Enanos | No atacan osos y los osos no los atacan. |
| Guardianes | Ningún animal los ataca y ellos no cazan. |
| Humanos y semihumanos | Como el jugador. |

Lo que caza un NPC le da la XP al NPC, no deja orbes de oso, y su especie se repone 5 veces
más rápido de lo normal hasta recuperar lo perdido (ver `Fauna.md`).
