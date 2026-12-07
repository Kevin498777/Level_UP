# Habilidad

Nombre
    x
Categoría
    Ataque / Defensa / Movimiento / Invocación / Curación / Control
Forma de activación
    Pulsar / Mantener para cargar / Encender y apagar / Canalizar
Tipo de efecto
    Qué hace, paso a paso
Daño
    x de daño físico/mágico (si no hace daño: "sin daño")
Alcance / radio
    x px
Objetivos
    A quién afecta (enemigos, animales, tumba, rocas, arbustos) y cuántos como máximo
Efectos extra
    Empuje, ralentización, aturdimiento, quemadura, veneno... (valor y duración)
Escalado y balance (niveles 1 al 20)
    Qué sube con el nivel: lineal de x a y, o una tabla por nivel
Coste de energía
    Empieza en x y escala de forma lineal hasta x
Enfriamiento / recarga
    Empieza en x s y escala con el nivel hasta x s
Duración activa
    Empieza en x s y escala hasta x s (o "instantánea")
Restricciones
    Cuándo no se puede usar o qué la cancela (en agua, sin arma, con otra activa...)
Interacciones
    Con escudos, con otras habilidades (combos), con invocaciones
Aspecto
    Colores, forma y animación

$$$ Habilidad potenciada [Base --> Potenciada]

Nombre
    x
Desbloqueo
  Coste de energía
      Comienza con x de energia y escala de forma lineal a x de energia
  Enfriamiento / recarga
      Enfriamiento de x s y escala con el nivel a x s
  Duración activa
      Emieza con x s y escala hasta x s
  Restriciones

  Pasiva
      x
  Estilo

Sí, está bien: cubre lo principal (cómo se activa, qué hace, coste, recarga, duración y restricciones). Le cambiaría cuatro cosas para que encaje con cómo funciona el juego:

1. La potenciada no va del 1 al 20. Normalmente va del 21 al 30, y algunas del 10 al 15 (Inversión Vital, Espectro). Conviene poner en qué nivel se desbloquea, hasta qué nivel llega y cuántos puntos cuesta cada nivel (2 o 3).
2. Faltan datos que siempre necesito al programarla:
   - el daño y su tipo (físico o mágico);
   - el alcance o radio;
   - a qué afecta: enemigos, animales, tumba, rocas o arbustos;
   - el empuje;
   - cuántos objetivos alcanza.
3. "Estilo" está vacío. Si se refiere al aspecto, conviene pedir colores, forma y el marco de la potenciada.
4. Erratas: "Emieza" → "Empieza" y "Restriciones" → "Restricciones".

Plantilla de habilidad (corregida)

# Habilidad

Nombre
    x
Categoría
    Ataque / Defensa / Movimiento / Invocación / Curación / Control
Forma de activación
    Pulsar / Mantener para cargar / Encender y apagar / Canalizar
Tipo de efecto
    Qué hace, paso a paso
Daño
    x de daño físico/mágico (si no hace daño: "sin daño")
Alcance / radio
    x px
Objetivos
    A quién afecta (enemigos, animales, tumba, rocas, arbustos) y cuántos como máximo
Efectos extra
    Empuje, ralentización, aturdimiento, quemadura, veneno... (valor y duración)
Escalado y balance (niveles 1 al 20)
    Qué sube con el nivel: lineal de x a y, o una tabla por nivel
Coste de energía
    Empieza en x y escala de forma lineal hasta x
Enfriamiento / recarga
    Empieza en x s y escala con el nivel hasta x s
Duración activa
    Empieza en x s y escala hasta x s (o "instantánea")
Restricciones
    Cuándo no se puede usar o qué la cancela (en agua, sin arma, con otra activa...)
Interacciones
    Con escudos, con otras habilidades (combos), con invocaciones
Aspecto
    Colores, forma y animación

$$$ Habilidad potenciada [Base --> Potenciada]

Nombre
    x
Desbloqueo
    Nivel x de la habilidad (normalmente 20); llega hasta el nivel x (normalmente 30)
Costo por nivel
    x puntos
Cambios respecto a la base
    Qué se mantiene y qué cambia
Daño / alcance / objetivos / efectos extra

    x
Coste de energía
    Empieza en x y escala de forma lineal hasta x
Enfriamiento / recarga
    Empieza en x s y escala hasta x s
Duración activa
    Empieza en x s y escala hasta x s
Restricciones
    x
Pasiva
    Efecto permanente mientras está equipada (o "ninguna")
Aspecto
    Colores, forma y colores del marco de la potenciada
