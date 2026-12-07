﻿# Estudio de Escala de Dominio (600px) — Level_UP

Carpeta de pruebas para visualizar las proporciones de una **Expansión de Dominio** (o área circular de 600 px) sobre el mapa del juego (`principal_vista.png`).

---

## 1. Datos Técnicos y Relación de Escala

* **Longitud del Mundo Real (`limite_mundo.LIMITE`):** $17\,700 \times 17\,700\text{ px}$.
* **Dimensiones del Terreno en la Vista Previa:** $1\,770 \times 1\,770\text{ px}$ (imagen total de $2\,180 \times 1\,850\text{ px}$ incluyendo márgenes y panel de leyenda).
* **Factor de Conversión:** 
  $$\text{Escala} = \frac{1\,770\text{ px (imagen)}}{17\,700\text{ px (mundo)}} = 0.1 \quad (1\text{ px en imagen} = 10\text{ px en mundo})$$

---

## 2. Imágenes Generadas

| Archivo | Diámetro en Imagen | Diámetro en Mundo | Descripción |
|---|:---:|:---:|---|
| `mapa_dominio_comparativa_600px.png` | 60 px / 600 px | 600 px / 6 000 px | Mapa completo con ambos círculos superpuestos, leyenda y cotas de medida. |
| `dominio_detalle_zoom_600px.png` | Ampliación 3x | 600 px | Vista recortada y ampliada en el Spawn (centro) mostrando la cúpula frente a la casa (300 px) y el jardín (350 px). |
| `mapa_circulo_600px_escala_mundo.png`| 60 px | 600 px | Vista limpia del mapa con el Dominio a escala real de motor de juego (ideal para cúpula de combate de 1 pantalla). |
| `mapa_circulo_600px_directo_imagen.png`| 600 px | 6 000 px | Vista limpia del mapa con el círculo trazado a 600 px directos de la imagen (área masiva de 1/3 del mapa). |

---

## 3. Conclusiones para el Diseño del Dominio

* **Si el Dominio mide 600 px en el motor de juego (`600 px de mundo`):**
  * Abarca aproximadamente la pantalla que ve el jugador en resolución estándar.
  * Encierra holgadamente al jugador, a los enemigos cercanos que se encuentren en un radio de combate cuerpo a cuerpo y la casa central.
  * Coincide exactamente con la nota en `Documentacion/Planes/Notas_Futuras.md`: *"Al activar el dominio atrapa a todos los que estén a su alrededor en un área de unos 500-600 px"*.
* **Si el Dominio mide 600 px en la vista previa del mapa (`6 000 px de mundo`):**
  * Cubre más de 3 casillas completas de la cuadrícula (ej. de C5 a F5).
  * Afectaría a biomas enteros (medio bosque o un lago completo), funcionando como un evento de distorsión geográfica global más que como una barrera de combate personal.
