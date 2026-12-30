<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Recursión

## Por qué importa

Para contar las fichas de una cadena enlazada, puedes contar la primera y dejarle a otra llamada el resto. La recursión permite escribir esa idea como una función que se llama a sí misma con un problema más pequeño.

## Encuentra dónde parar

El **caso base** tiene una respuesta directa. Para contar nodos, una cadena vacía tiene cero. El **caso recursivo** cuenta el nodo actual y pide el tamaño de la cadena que empieza en el siguiente. Cada llamada avanza un enlace hacia el final. Antes de escribir la llamada, comprueba qué medida se acerca al caso base. Aquí es la cantidad de nodos que quedan.

```python run
class Node:
    def __init__(self, value, following=None):
        self.value = value
        self.next = following


def count_nodes(node):
    if node is None:
        return 0
    return 1 + count_nodes(node.next)


head = Node(3, Node(5, Node(7)))
print(count_nodes(head))
print(count_nodes(None))
```

Predice antes de correr. ¿Cuántas veces se llama a la función para la cadena de tres nodos, contando la llamada que recibe `None`? ¿Qué imprime cada línea?

## Sigue la pila de llamadas

Recuerda la pila de la unidad 2: el último elemento que entra es el primero que sale. Python mantiene una **pila de llamadas** con los argumentos, las variables locales y el punto al que debe volver cada llamada. En este ejemplo una llamada espera que termine la siguiente antes de imprimir su segunda línea.

```text
Primero entran             Luego salen
cima -> visit(0)           visit(0) termina primero
        visit(1)           visit(1) retoma el control
base -> visit(2)           visit(2) termina al final
```

```python run
def visit(level):
    print("IN", level)
    if level > 0:
        visit(level - 1)
    print("OUT", level)


visit(2)
```

Predice antes de correr. ¿En qué orden aparecen los números de las líneas `OUT`? ¿Qué línea aparece justo antes del primer `OUT`?

## Guarda resultados que vuelves a necesitar

En la sucesión de Fibonacci los primeros valores son 0 y 1. Cada valor posterior suma los dos anteriores. Calcular ambos desde cero repite trabajo: al pedir el valor 5, tanto la rama de 4 como la de 3 necesitan el valor 2. La **memoización** guarda cada resultado bajo su argumento en un diccionario. Si otra llamada pide ese argumento, puede devolver el valor guardado.

```python run
def fibonacci(index, memo):
    if index not in memo:
        memo[index] = fibonacci(index - 1, memo) + fibonacci(index - 2, memo)
    return memo[index]


memo = {0: 0, 1: 1}
print(fibonacci(5, memo))
print(sorted(memo))
print(fibonacci(4, memo))
```

Predice antes de correr. ¿Qué claves quedan en el diccionario tras calcular el valor 5? Si pides el valor 4 después, ¿hace falta abrir otra rama?

Para recorrer una cadena larga, un bucle `while` usa espacio auxiliar constante. La versión recursiva guarda una llamada por nodo. Python limita la profundidad de la pila y puede lanzar `RecursionError` incluso cuando el caso base es correcto. Para sumar los términos previos de Fibonacci en orden, un bucle que conserva los últimos dos valores también basta.

| Operación | Tiempo | Espacio auxiliar |
| --- | --- | --- |
| Contar n nodos por recursión | O(n) | O(n) |
| Contar n nodos con un bucle | O(n) | O(1) |
| Calcular el término n con memoización | O(n) | O(n) |

Para Fibonacci contamos sumas y accesos promedio al diccionario, sin considerar cuánto crecen los enteros.

## Errores típicos

- Llamar con el mismo argumento y nunca alcanzar el caso base. Python puede dar `RecursionError: maximum recursion depth exceeded`.
- Llamar a la función sin devolver su resultado cuando la llamada anterior necesita ese valor.
- Crear un diccionario nuevo en cada llamada. Las ramas dejan de compartir los cálculos.

## Para practicar

- Escribe una función que sume los valores de una cadena enlazada corta y dibuja su pila.
- Imprime cuándo se calcula y cuándo se recupera un término de Fibonacci. Prueba con el término 6.
