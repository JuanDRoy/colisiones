# Colisiones — Simulaciones de Física Computacional

English | [Español](README.es.md)

Colección de simulaciones numéricas de colisiones. Cada una genera datos
experimentales sintéticos con ruido de medición, aplica las leyes de
conservación de la mecánica clásica y compara los valores recuperados con los
valores verdaderos conocidos.

El objetivo es mostrar qué leyes de conservación se cumplen bajo qué
condiciones: el momento lineal se conserva siempre, mientras que la energía
cinética y el momento angular solo se conservan en casos específicos.

---

## Las simulaciones

1. **Suma vectorial de momentos** — dos vectores de momento perpendiculares,
   cinco repeticiones, comparación entre suma vectorial y suma escalar.
2. **Colisión 2D elástica vs inelástica** — el coeficiente de restitución `e`
   se barre de 0 a 1, mostrando cuánta energía sobrevive en cada caso.
3. **Péndulo balístico** — una bala se incrusta en un bloque colgado; la
   velocidad se recupera a partir de la altura máxima.
4. **Billar con rotación** — dos bolas colisionan oblicuamente; la fricción
   genera spin y desplaza los ángulos de salida.

Cada simulación corre cinco repeticiones por configuración y guarda sus
resultados en su propia carpeta dentro de `resultados/`.

---

## Resultados

### 1. Suma vectorial de momentos

![Suma vectorial](resultados/opcion_01_momento_vectorial/diagrama_rep_1.png)

La magnitud reconstruida coincide con la original dentro de unos pocos puntos
porcentuales. La suma escalar la sobreestima entre un 30 % y un 40 %,
mostrando que la suma vectorial no puede reemplazarse por sumar magnitudes.

### 2. Colisión elástica vs inelástica

![Energía vs e](resultados/opcion_02_elasticas_inelasticas/grafica_energia_vs_e.png)

El momento se conserva en todos los casos (error por debajo del 1 %). La
energía cinética no: en `e = 1` sobrevive toda, en `e = 0` se disipa
aproximadamente el 44 %. El `e` medido recupera el valor verdadero dentro de
una desviación estándar.

### 3. Péndulo balístico

![Error vs v](resultados/opcion_03_pendulo_balistico/grafica_error_vs_v.png)

El momento se conserva exactamente. Solo sobrevive el 0.5 % de la energía
inicial — el resto se disipa. La velocidad recuperada tiene un error relativo
`δv/v = ½·δh/h`, por lo que el método es preciso a altas velocidades y poco
fiable a bajas.

### 4. Billar con rotación

![Desviación](resultados/opcion_04_billar_rotacion/grafica_desviacion.png)

Sin fricción los ángulos de salida siguen exactamente la línea de centros. Con
fricción la segunda bola se desvía de esa línea y adquiere spin. El momento
angular total se conserva en todos los casos.

---

## Conclusiones

- **El momento lineal se conserva en toda colisión.** Es la más robusta de las
  tres leyes de conservación y la única que se cumple sin matices.
- **La energía cinética solo se conserva en colisiones elásticas.** La fracción
  que sobrevive queda fijada por el coeficiente de restitución y la relación de
  masas. La energía que desaparece se convierte en calor, sonido y deformación.
- **El momento angular se conserva incluso con fricción**, siempre que se
  incluya el spin de cada cuerpo. Ignorar el spin produce una aparente
  violación.
- **La incertidumbre se propaga con un escalado predecible.** Un error relativo
  en una posición medida se traduce en un error relativo en la velocidad
  reconstruida que depende de la sensibilidad de la fórmula. Cada simulación
  reporta la incertidumbre, no solo el valor central.
- **La fricción cambia el resultado, no las leyes de conservación.** Rota las
  trayectorias y genera spin, pero el momento y el momento angular siguen
  conservándose.

---

## Libre uso

Este es software libre y sin restricciones, liberado al dominio público bajo
The Unlicense. Puedes copiarlo, modificarlo, publicarlo, usarlo, venderlo o
distribuirlo con cualquier propósito, comercial o no, sin atribución ni
restricción alguna.

Ver `LICENSE` para el texto completo.