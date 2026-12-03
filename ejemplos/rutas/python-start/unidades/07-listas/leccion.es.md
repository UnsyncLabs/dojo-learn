<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Listas e índices

**Lista**. Colección ordenada que puedes cambiar, como `["Rain", "Dawn"]`.

Con una lista puedes guardar las canciones de una sesión, cambiar su orden y quitar una cuando se cancela. Cada posición tiene un índice, como en las cadenas. La diferencia es que puedes cambiar lo que guarda una lista conforme llegan datos nuevos.

## Lee y modifica por posición

**Elemento**. Uno de los valores de una lista. En `[8, 3]` el primer elemento es `8`.

Los corchetes crean una lista y las comas separan sus elementos. Una lista vacía se escribe `[]`. Usa `len()` para averiguar cuántos elementos hay, aunque dos tengan el mismo valor. El primer elemento tiene índice cero y el último se puede consultar con el índice `-1`. Pon un índice válido a la izquierda de `=` para reemplazar el valor en esa posición. La cantidad de elementos sigue siendo la misma.

```python run
tracks = ["Rain", "Dawn", "Dawn"]
tracks[1] = "Wind"
print(tracks[0])
print(tracks[-1])
print(len(tracks))
```

Predice antes de ejecutar: ¿Qué copia de `"Dawn"` cambia? ¿Cuántas canciones se cuentan al final?

Comprueba la salida del ejemplo.

```text
Rain
Dawn
3
```

## Añade, quita y ordena

`append()` agrega un elemento al final. Con `insert()` eliges la posición delante de la que se coloca. Los elementos que estaban allí o más adelante se desplazan una posición. `remove()` borra la primera aparición de un valor. `pop()` quita un elemento por índice y devuelve su valor, así que puedes guardarlo para usarlo después. Si omites el índice de `pop()`, toma el último. `sort()` ordena la lista en su sitio. Coloca los números de menor a mayor y puedes recorrer el resultado con `for`.

```python run
scores = [8, 3, 8]
scores.append(5)
scores.insert(1, 2)
scores.remove(8)
last = scores.pop()
scores.sort()
print(last)
for score in scores:
    print(score)
```

Predice antes de ejecutar: ¿Qué valor se retira con `pop()`? ¿Qué números quedan al ordenar?

Comprueba la salida del ejemplo.

```text
5
2
3
8
```

## Recorre listas de listas

**Lista anidada**. Lista que contiene otras listas. `[[0, 1], [1]]` guarda dos filas.

Un elemento puede ser otra lista. Por ejemplo, puedes representar una grada con una lista que contiene una fila por sector. Con `seats[0][1]` eliges primero el sector de índice 0 y luego su asiento de índice 1. Si quieres visitar todos los asientos aunque las filas tengan longitudes distintas, recorre primero las filas. En cada vuelta, un segundo bucle recorre solo la fila actual.

```python run
seats = [[0, 1], [], [1, 1, 0]]
print(seats[0][1])
occupied = 0
for row in seats:
    for seat in row:
        occupied = occupied + seat
print(occupied)
```

Predice antes de ejecutar: ¿Se suma algo por la fila vacía? ¿Cuántos asientos están ocupados en toda la grada?

Comprueba la salida del ejemplo.

```text
1
3
```

## Errores típicos

`[1, 2, 3][3]` pide una posición fuera de la lista. Sus índices son 0, 1 y 2. Usa el índice 2 para la última posición o comprueba la longitud antes de acceder. El mensaje se ve así.

```text
IndexError: list index out of range
```

- `remove()` da `ValueError: list.remove(x): x not in list` si el valor falta. Comprueba antes con `in`.
- Si guardas el resultado de `sort()` en tu variable, esta pasa a contener `None`. Ordena primero y luego lee la lista.

## Para practicar

- Inserta una reserva delante de la segunda persona de una cola y comprueba quién queda al final.
- Cuenta los asientos libres en cada sector, incluso si uno no tiene asientos.

## Palabras nuevas

- **Lista**. Colección ordenada que puedes cambiar, como `["Rain", "Dawn"]`.
- **Elemento**. Uno de los valores de una lista.
- **Lista anidada**. Lista que contiene otras listas.
