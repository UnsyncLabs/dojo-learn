<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Entrada y conversión de tipos

Hasta ahora los valores de un programa venían escritos en el código. Con `input()` puedes usar el mismo programa para calcular el importe de compras distintas. Decide primero cómo se organiza la entrada y cómo debe verse el resultado.

## Lee una línea cada vez

Cada llamada a `input()` toma la siguiente línea y quita el salto que la termina. Devuelve una cadena, incluso si la línea contiene solo dígitos. Puedes leer nombres, códigos o etiquetas tal como se escribieron. Conviene omitir el texto dentro de los paréntesis en los retos: el formato de salida suele pedir solo el resultado. Escribe `007` y `12` en dos líneas, en ese orden, en la caja de entrada.

```python run
ticket = input()
zone = input()
print(zone, ticket, sep="/")
```

Predice antes de ejecutar: ¿cuál de los dos valores aparece primero? ¿Qué pasa con los ceros que van al principio del número de billete?

## Convierte antes de calcular

Usa `int()` para pasar de texto a un entero y `float()` para obtener un número con parte fraccionaria. Elige según lo que representa cada línea. Un recuento de botellas usa enteros. Una medida puede tener decimales. Después de convertir puedes multiplicar los valores. Escribe `3` en la primera línea de la entrada y `1.25` en la segunda. El ejemplo usa la primera para la cantidad y la segunda para el precio unitario.

```python run
quantity = int(input())
price = float(input())
print(quantity * price)
```

Predice antes de ejecutar: ¿cuál será el importe? Si cambias la segunda línea por `2.0`, ¿esperas ver un resultado con parte decimal visible?

## Da forma al resultado

Con `str()` puedes obtener texto a partir de un número para unirlo con otra cadena mediante `+`. Una f-string, escrita con `f` antes de las comillas, inserta el valor de una expresión entre llaves. Puedes añadir `:.2f` dentro de las llaves para mostrar exactamente dos decimales, algo útil al imprimir un precio. Ese formato actúa al producir el texto. La variable numérica sigue disponible para otros cálculos. Escribe `7` y `4.5`, en ese orden, en líneas distintas.

```python run
seat = int(input())
price = float(input())
print("A" + str(seat))
print(f"{price:.2f}")
```

Predice antes de ejecutar: ¿en qué línea verás una letra? ¿Con cuántos dígitos decimales se imprimirá el precio?

## Errores típicos

- `int("3.5")` produce `ValueError: invalid literal for int() with base 10: '3.5'`. Para esa entrada decimal usa `float()`.
- `"A" + 7` da `TypeError: can only concatenate str (not "int") to str`. Convierte el número a texto antes de usar `+`.
- Si te olvidas de la `f` inicial, las llaves quedan como parte literal de la cadena, junto con el nombre escrito dentro.

## Para practicar

- Lee un código con ceros iniciales y un número de fila. Imprime ambos separados por un punto.
- Lee la distancia de una vuelta y el número de vueltas. Muestra la distancia total con dos decimales.
