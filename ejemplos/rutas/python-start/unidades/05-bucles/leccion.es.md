<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Bucles y acumuladores

**Bucle**. Instrucciones que se repiten. Un `for` puede leer cuatro resultados uno tras otro.

Un bucle te permite procesar varias vueltas de una carrera con las mismas instrucciones. Puedes llevar la cuenta de las vueltas rápidas, sumar las distancias o detener la lectura cuando llega una señal. Decide qué cambia en cada repetición y cuándo acaba el trabajo.

## Repite con for y range

**Iteración**. Una vuelta del bucle. Con `range(3)` hay tres vueltas, para 0, 1 y 2.

Si conoces cuántas repeticiones necesitas, usa `for` con `range()`. `range(1, 4)` produce los números 1, 2 y 3. El inicio se incluye y el final queda fuera. Con un solo argumento se empieza en cero. Con un tercer argumento puedes cambiar el paso. Python asigna el siguiente número al nombre que va tras `for` y vuelve a ejecutar el bloque indentado. Un rango vacío ejecuta ese bloque cero veces.

```python run
for lap in range(1, 6, 2):
    print(lap)
```

Predice antes de ejecutar: ¿cuántos números saldrán? ¿Qué cambia en la salida si sustituyes el 6 por un 5?

Comprueba la salida del ejemplo.

```text
1
3
5
```

## Mantén un total con while

**Acumulador**. Valor que mantiene un total. Sumar la duración de una tarea actualiza ese total.

`while` comprueba su condición antes de cada vuelta. Úsalo cuando repetir dependa del estado actual. Un contador lleva el número de veces que ocurrió algo. Un acumulador guarda un total parcial: inicialízalo antes del bucle y actualízalo dentro con cada aporte. En el ejemplo, el contador de tareas restantes baja después de añadir su duración al total. Si empieza en cero, el programa aún puede imprimir el acumulador inicial.

```python run
remaining = 3
total = 0
while remaining > 0:
    total = total + 4
    remaining = remaining - 1
print(total)
```

Predice antes de ejecutar: ¿cuánto vale `total` después de dos vueltas? ¿Cuánto se imprime al final?

Comprueba la salida del ejemplo.

```text
12
```

## Salta una vuelta o termina el bucle

`continue` deja de ejecutar el cuerpo de la vuelta actual y pasa a la siguiente. `break` abandona el bucle y continúa con el código que va después. En este ejemplo, como en algunos registros, el 0 representa una medición descartada y un negativo marca el fin. Para probarlo, escribe `6`, `0`, `-1` y `50` en la caja de entrada, uno por línea.

```python run
count = 0
for slot in range(4):
    reading = int(input())
    if reading < 0:
        break
    if reading == 0:
        continue
    count = count + 1
print(count)
```

Predice antes de ejecutar: ¿cuántas mediciones se cuentan? ¿Qué línea de la entrada queda sin leer?

Comprueba la salida del ejemplo.

```text
1
```

## Errores típicos

`range(2.5)` falla porque el límite debe ser un entero. Si vas a repetir tres veces, usa `range(3)`. El mensaje se ve así.

```text
TypeError: 'float' object cannot be interpreted as an integer
```

- Si inicializas el acumulador dentro del bucle pierdes los valores de las vueltas anteriores.
- `range(1, limit)` termina antes de `limit`. Comprueba con un rango pequeño qué extremos recorre tu programa.
- Si un `continue` salta la actualización que hace cambiar la condición de un `while`, el bucle puede repetirse indefinidamente.

## Para practicar

- Suma las distancias de cinco etapas, una por línea, y cuenta cuántas superan 10.
- Lee hasta cuatro resultados. Ignora los ceros y termina al primer negativo.

## Palabras nuevas

- **Bucle**. Instrucciones que se repiten.
- **Iteración**. Una vuelta del bucle.
- **Acumulador**. Valor que mantiene un total.
