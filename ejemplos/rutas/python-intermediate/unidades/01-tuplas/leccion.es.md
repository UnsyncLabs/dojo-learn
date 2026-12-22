<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Tuplas y desempaquetado

## Por qué importa

Una posición en un mapa suele tener dos componentes que se usan juntos. Una tupla te permite guardar ese par como un solo dato y abrirlo en dos nombres cuando necesitas calcular con ellos. También sirve para que una función devuelva dos resultados relacionados en una sola llamada.

## Agrupa posiciones fijas

Una tupla mantiene sus valores en orden y admite los mismos índices que una lista. Es inmutable: después de crearla, sus posiciones conservan los valores que les asignaste. Puedes darle otra tupla a la misma variable. La tupla anterior seguirá existiendo si otro nombre apunta a ella. Usa una lista cuando la colección deba cambiar, como una fila de envíos pendientes. Una tupla encaja cuando cada posición tiene un papel fijo, como columna y fila.

```python run
location = (3, 8)
original = location
location = (3, 9)
single = (3,)
print(original[1], location[1])
print(len(single))
```

Predice antes de correr: ¿qué valor conserva la segunda posición de la ubicación original? ¿Cuántos elementos tiene la tupla con coma final?

## Ponle nombre a cada parte

Al desempaquetar, los nombres de la izquierda reciben los valores de la derecha en el mismo orden. Debe haber tantos nombres como valores, salvo que uno de los nombres lleve una estrella. Python evalúa primero todo el lado derecho. Por eso el intercambio funciona aunque cada nombre se use a ambos lados: los dos valores anteriores ya están preparados antes de asignar los nuevos.

```python run
first, second = (12, 7)
first, second = second, first
print(first, second)
```

Predice antes de correr: ¿en qué orden se imprimen los números? Si repites la asignación de intercambio antes de imprimir, ¿qué orden obtienes?

## Devuelve un par y recoge lo que sobra

Escribir dos expresiones separadas por coma después de `return` devuelve una tupla. Quien llama puede guardarla entera o desempaquetarla. En un recorrido con varias paradas, un nombre con estrella puede guardar todas las paradas que queden entre la primera y la última. Ese nombre recibe una lista, incluso si la colección original es una tupla. Con dos paradas, el tramo intermedio queda vacío.

```python run
def summarize(route):
    first, *middle, last = route
    return last - first, len(middle)

change, stops = summarize((4, 8, 6, 3))
print(change, stops)
```

Predice antes de correr: ¿es positivo o negativo el cambio? ¿Cuántas paradas cuenta la función si la llamas con `(4, 3)`?

## Errores típicos

- `(3)` es un entero entre paréntesis. La coma en `(3,)` hace que sea una tupla de un elemento.
- Escribir `location[0] = 6` da `TypeError: 'tuple' object does not support item assignment`. Construye otra tupla si cambian los valores.
- Repartir tres valores entre dos nombres sin estrella da `ValueError: too many values to unpack (expected 2)`. Revisa cuántos valores pide cada nombre.

## Para practicar

- Crea una tupla con el ancho y el alto de un rectángulo. Desempaquétala y usa los dos valores para calcular el perímetro.
- Escribe una función que tome temperaturas ordenadas por hora y devuelva la primera, la última y cuántas lecturas hubo entre ambas.
