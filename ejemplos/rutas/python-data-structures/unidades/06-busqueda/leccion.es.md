<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Búsqueda lineal y binaria

## Por qué importa

Puedes buscar una lectura revisando el registro entero o, si el registro ya está ordenado, descartar una buena parte de un vistazo. Elegir el método depende del orden disponible y de cuántas consultas necesitas hacer.

## Recorre cuando el orden no te ayuda

La búsqueda lineal prueba un valor tras otro. Con `enumerate` tienes el índice y el valor en cada vuelta. Si hay repetidos, este ejemplo devuelve el primer índice que coincide. Devuelve `-1` si se agotan los elementos, incluso con una lista vacía. Cuenta una comparación por cada valor consultado, tanto si coincide como si no.

```python run
def linear_search(values, target):
    for index, value in enumerate(values):
        if value == target:
            return index
    return -1


values = [7, 4, 8, 4]
print(linear_search(values, 4))
print(linear_search(values, 9))
```

Predice antes de correr. ¿Qué índice se devuelve al buscar 4? ¿Cuántos valores se consultan en la búsqueda de 9?

## Descarta media lista de un paso

En una lista ordenada en forma ascendente, mantén un intervalo de índices posibles. `low` y `high` son extremos **incluidos**. Empieza en 0 y en el último índice. Mientras los límites no se crucen, calcula `mid = (low + high) // 2`. Si el valor central es demasiado pequeño, todos los índices hasta `mid` también quedan descartados. Si es demasiado grande, descarta desde `mid` hacia la derecha. El ejemplo devuelve el primer índice que visita con el valor buscado, que puede ser distinto de la primera aparición. Cuenta una comparación por posición central consultada, aunque Python evalúe más de una condición allí.

```python run
def binary_search(values, target):
    low = 0
    high = len(values) - 1
    while low <= high:
        mid = (low + high) // 2
        print("MID", mid)
        if values[mid] == target:
            return mid
        if values[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


values = [2, 4, 4, 7, 9]
print(binary_search(values, 4))
print(binary_search(values, 6))
```

Predice antes de correr. ¿Qué índices centrales visita cada consulta? ¿Por qué termina la segunda aunque no encuentra el número?

Cada paso deja como máximo la mitad de las posiciones anteriores. Al doblar una lista ordenada, el máximo de pasos sube en uno. Ese crecimiento es **O(log n)**. Si los datos llegan desordenados y solo tienes una consulta, puedes recorrerlos directamente. Una colección que ya se mantiene ordenada permite aprovechar el coste de la búsqueda binaria en cada consulta.

| Operación sobre una lista de n elementos | Mejor caso | Peor caso |
| --- | --- | --- |
| Buscar recorriendo uno por uno | O(1) | O(n) |
| Buscar por mitades en una lista ordenada | O(1) | O(log n) |

## Encuentra el punto de inserción

En Python, `bisect_left` devuelve el primer índice donde se puede insertar un valor sin romper el orden, antes de cualquier empate. Puede devolver la longitud de la lista. Para saber si el valor está, primero comprueba que el índice esté dentro de la lista y después compara el valor de esa posición. Encontrar el punto cuesta O(log n). Insertar allí en una lista puede costar O(n) por los desplazamientos.

```python run
from bisect import bisect_left

values = [2, 4, 4, 7, 9]
for target in [4, 5, 10]:
    position = bisect_left(values, target)
    found = position < len(values) and values[position] == target
    print(position, found)
```

Predice antes de correr. ¿Qué devuelve la función para 4, 5 y 10? ¿Para cuál de esos valores coincide el índice con la longitud?

## Errores típicos

- Aplicar búsqueda binaria a una lista desordenada. Una mitad descartada podría contener el valor.
- Conservar `mid` como extremo tras descartarlo. El intervalo puede quedar igual y el bucle no avanzar.
- Leer la posición que devuelve `bisect_left` sin revisar el límite. Si el índice es la longitud, Python da `IndexError: list index out of range`.

## Para practicar

- Busca el menor y el mayor valor de una lista ordenada de ocho elementos y anota los intervalos.
- Compara el índice de la búsqueda binaria y el de `bisect_left` cuando la lista contiene cuatro copias del mismo número.
