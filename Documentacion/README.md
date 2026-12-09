# Documentación — Level_UP

Esta carpeta contiene todos los documentos de información del proyecto (no código),
ordenados por tema. Las reglas de desarrollo se mantienen en la raíz: `../reglas.md`;
el mapa del código está en `../CLAUDE.md`.

## Diseno/ — cómo es el juego (fuente de verdad)

| Documento | Contenido |
|---|---|
| `Diseno/Level_UP_Especificaciones.md` | Especificaciones de juego (no técnico): mundo, terreno, vegetación, personaje, progresión, armas, habilidades, interfaz y controles. Se actualiza cada 3 cambios grandes (ver `reglas.md`, regla 3). |
| `Diseno/Razas.md` | Fichas de las razas NPC (humanos, semihumanos, elfos, enanos y guardianes): estadísticas, armas, odio entre razas, relación con la fauna y el título Hereje. |
| `Diseno/Fauna.md` | Fauna del mundo por fases: ambiental, pasiva, neutral y hostil (conejos, venados, jabalíes, zorros, lobos, lobos solitarios, osos, cocodrilos) y cofres, con sus valores y notas de diseño. |
| `Diseno/Mapa_Elfico.md` | Mapa Élfico (09/12/2026): puertas, tres zonas (Bosque Oscuro, Bosque Élfico, bosque nevado) con su oscuridad, muro, río, castillo, árboles gigantes, fauna y monstruos por zona, elfos del frío y oscuros, muerte y pluma, pruebas. |
| `Diseno/sistema_xp.md` | Sistema de experiencia (XP por nivel hasta el 50 y por animal, cofres), monedas por animal, reaparición de la fauna y muerte del jugador. |
| `Diseno/Gacha_Talismanes.md` | Gacha (por fases, regla proporcional, legendario garantizado, Gacha mejorado con habilidades potenciadas) y talismanes: anillos por rareza con sus efectos y niveles, Tótem de vida, huecos de equipo. |
| `Diseno/Plantilla_Habilidad` | Plantilla para describir una habilidad nueva. |

## Balance/ — números, tablas y tier list

| Documento | Contenido |
|---|---|
| `Balance/Balance_Estado.md` | Estado del balance: criterio de medida, cambios ya aplicados, tier list actual de herramientas y habilidades, y propuestas pendientes para las siguientes fases. |
| `Balance/Tablas_Escalado.md` | Tablas de escalado por nivel de cada herramienta y habilidad, generadas a partir de los valores del código. |
| `Balance/Tablas_Escalado.xlsx` | Las mismas tablas de `Tablas_Escalado.md` en Excel: una hoja por herramienta y por habilidad. |
| `Balance/Tablas_Tipos.xlsx` | Clasificación de herramientas y habilidades por tipo (armas físicas/mágicas/defensivas, potenciadores, daño mágico/físico, invocaciones) y evoluciones previstas **Normal → Única → Dominio** con su probabilidad. Diseño a futuro: aún no está en el código. |

## Planes/ — lo que viene

| Documento | Contenido |
|---|---|
| `Planes/Plan_Personajes_NPC.md` | Plan por fases (Fase 0 hecha el 27/11/2026: pruebas en `pruebas/`, medidor de rendimiento y semilla fija del terreno; Fase 1 hecha el 27/11/2026: todo personaje es un combatiente; Fase 2 en curso: mapa cuadrado fijo en `mapas/`, validador, vista previa y ShadowGOD) para añadir personajes NPC de varias razas: combate general, rendimiento, inteligencia y navegación, odio entre razas, cada raza, pruebas automáticas y manuales, presupuesto de rendimiento y preguntas abiertas. |
| `Planes/Notas_Futuras.md` | Ideas y notas sueltas para el diseño futuro (aún no implementadas). |
| `Planes/Futuro/` | Las notas futuras ordenadas por tema (armas por calidad, fauna por nivel, dominios, mapas y anillos) y `00_Hoja_de_Ruta.md` con las fases A–H + carril de mapas, dependencias y dudas resueltas (Fases A, B y C hechas el 03/12/2026). |

## PixelArt/ — guía y dibujos originales

| Documento | Contenido |
|---|---|
| `PixelArt/Medidas_PixelArt.md` | Guía de pixel art por fases (todo el juego menos los anillos): lo terminado y, de cada objeto, lienzo, número de PNG, colores y notas. Actualizada el 09/12/2026 con los monstruos nuevos y el Mapa Élfico. |
| `PixelArt/Medidas_PixelArt.docx` | La misma guía en Word, con miniaturas de cómo se ve hoy cada objeto y casillas para marcar el avance. |
| `PixelArt/Sprits_PixelArt/` | Dibujos originales del usuario por tema (`Personaje_Principal_Shadow/`, `Flora/`, `Fauna/`, `Bosetos_fALLIDOS/`). El juego no lee esta carpeta: lo que se usa se copia a `assets/sprites/`. |

## Historial/ — reportes de cambios

| Documento | Contenido |
|---|---|
| `Historial/Cambios_2026-11-24.md` | Reporte de los cambios del 24/11/2026 (balance, combate, Gacha, nivel 40 y 5 habilidades potenciadas) con una lista de verificación manual. |

## Estudios/ — estudios visuales

| Documento | Contenido |
|---|---|
| `Estudios/Escala_Dominio/` | Proporción de una Expansión de Dominio de 600 px sobre la vista del mapa (imágenes y `README.md`). |

Cualquier documento nuevo va en la subcarpeta de su tema y se añade a este índice.
