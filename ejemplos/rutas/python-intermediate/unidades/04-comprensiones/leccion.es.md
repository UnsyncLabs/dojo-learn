<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Comprensiones

## Por qué importa

Muchos programas hacen una selección de datos y luego transforman cada elemento elegido. Una comprensión reúne esas dos operaciones y construye una colección nueva. Por ejemplo, puedes conservar solo las lecturas válidas y expresarlas en otra unidad para compararlas.

## Construye una lista con un filtro

Lee la comprensión comenzando por `for`: toma cada valor de la colección. Si hay un `if` al final, conserva solo los valores que cumplen esa condición. La expresión del principio produce el elemento que quedará en la lista. Como en el bucle con `append`, el resultado conserva el orden de recorrido y puede contener repetidos. Sin filtro, se genera un elemento por cada valor de entrada.

```python run
distances = [3, 0, 5, 3]
meters = [distance * 1000 for distance in distances if distance >= 3]
print(meters)
```

Predice antes de correr: ¿qué valores pasan el filtro? ¿Aparece una vez o dos la marca de 3 kilómetros?

## Construye diccionarios y conjuntos

Una comprensión de diccionario usa llaves y una expresión de clave y valor separada por dos puntos. Si dos pares producen la misma clave, se conserva el último valor recorrido. Una comprensión de conjunto también usa llaves, con una sola expresión para cada elemento. El conjunto elimina las repeticiones y su recorrido no garantiza el orden de entrada. Para mostrar los elementos de forma predecible puedes usar `sorted`.

```python run
counts = [("N", 2), ("E", 1), ("N", 4), ("S", 0)]
capacity = {code: count * 10 for code, count in counts if count > 0}
unique = {count for code, count in counts if count > 0}
print(capacity["N"])
print(sorted(unique))
```

Predice antes de correr: ¿qué valor queda para `N`? ¿Qué cambiaría en cada salida si el segundo registro también tuviera 4?

## Pregunta si cumple alguno o todos

`any` devuelve verdadero en cuanto encuentra un valor verdadero. `all` devuelve falso en cuanto encuentra uno falso. Con un generador puedes entregar los resultados de la comparación de uno en uno. Para una colección vacía, `any` devuelve `False` y `all` devuelve `True`, porque no hubo ningún elemento que incumpliera la condición. Usa un bucle normal cuando necesites varios pasos por elemento, por ejemplo para acumular resultados y explicar cada descarte. Puedes escribir el bucle primero y convertirlo en comprensión si la regla queda clara al leerla en una línea.

```python run
readings = [12, 30, 17]
limit = 30
print(any(reading > limit for reading in readings))
print(all(reading <= limit for reading in readings))
```

Predice antes de correr: ¿qué imprime el programa? ¿Qué cambia si sustituyes `readings` por una lista con un único 31? ¿Y por una lista vacía?

## Errores típicos

- El filtro examina el dato original de cada vuelta. Si lo comparas en metros con un límite en kilómetros, estarás mezclando unidades.
- Una clave repetida en un diccionario reemplaza su valor anterior. Usa un bucle acumulador si necesitas sumar valores de una misma clave.
- `all` puede dar verdadero sin que haya datos. Comprueba que haya lecturas cuando tu regla exige al menos una.

## Para practicar

- A partir de varios pares de producto y precio, crea un diccionario con el doble del precio solo para productos que cuestan menos de 5.
- Dada una lista de mediciones, comprueba si alguna es negativa y si todas están dentro de un intervalo. Prueba también la lista vacía.
