<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Ordenamiento

## Por qué importa

Ordenar lecturas facilita buscar por mitades. Ordenar fichas por prioridad tiene otra exigencia: si dos empatan, puede interesarte conservar quién llegó primero. Dos algoritmos pueden producir el mismo orden de prioridades y requerir cantidades de trabajo distintas.

## Inserta en una parte ya ordenada

El ordenamiento por **inserción** empieza con el primer elemento como parte ordenada. Guarda el siguiente elemento y recorre la parte ordenada hacia la izquierda. Desplaza un lugar a la derecha cada valor estrictamente mayor. Al parar, deja el elemento guardado en el hueco. En este ejemplo, una comparación es cada prueba entre un valor previo y el guardado. Cuenta también la prueba que detiene los desplazamientos por valor, pero no la que comprueba el límite del índice. Un movimiento es cada desplazamiento a la derecha, sin contar la escritura final del elemento guardado.

```python run
values = [4, 2, 2, 1]
for index in range(1, len(values)):
    item = values[index]
    slot = index
    comparisons = 0
    moves = 0
    while slot > 0:
        comparisons += 1
        if values[slot - 1] <= item:
            break
        values[slot] = values[slot - 1]
        moves += 1
        slot -= 1
    values[slot] = item
    print(values, comparisons, moves)
```

Predice antes de correr. ¿Cuántas comparaciones y movimientos hace la última inserción? ¿La segunda copia de 2 desplaza a la primera?

## Divide y mezcla dos mitades

El ordenamiento por **mezcla** divide la lista en dos mitades hasta tener listas de cero o un elemento. Esas listas ya están ordenadas. Para reunir dos mitades ordenadas, compara sus primeros elementos pendientes, copia el menor al resultado y avanza en su mitad. Si una mitad se agota, copia el resto de la otra. Hazlo al volver de cada par de llamadas.

```python run
def merge(left, right):
    result = []
    first = 0
    second = 0
    while first < len(left) and second < len(right):
        if left[first] <= right[second]:
            result.append(left[first])
            first += 1
        else:
            result.append(right[second])
            second += 1
    result.extend(left[first:])
    result.extend(right[second:])
    return result


def merge_sort(values):
    if len(values) <= 1:
        return values
    middle = len(values) // 2
    return merge(merge_sort(values[:middle]), merge_sort(values[middle:]))


print(merge_sort([6, 2, 4, 1]))
```

Predice antes de correr. En la mezcla final, ¿qué mitades llegan ordenadas? ¿De cuál sale el primer valor? ¿Qué valor se copia al agotarse una mitad?

Inserción puede recorrer casi toda la parte ordenada para cada elemento. Si los datos ya están ordenados, cada inserción para al primer intento. Mezcla recorre en total O(n) elementos por nivel de división y tiene O(log n) niveles. Esta implementación usa listas auxiliares para construir los resultados.

| Ordenar n elementos | Mejor caso | Peor caso | Espacio auxiliar |
| --- | --- | --- | --- |
| Inserción | O(n) | O(n²) | O(1) |
| Mezcla como en el ejemplo | O(n log n) | O(n log n) | O(n) |

## Conserva el orden de llegada en los empates

Un ordenamiento **estable** deja en el orden original a los elementos con la misma clave. En inserción, desplaza solo los valores estrictamente mayores. En mezcla, ante empate toma primero de la mitad izquierda porque esos elementos llegaron antes. En un programa de Python, usa `sorted` para obtener una lista ordenada nueva. Puedes darle una función `key` que extraiga el dato por el que quieres ordenar. Tanto `sorted` como `list.sort` son estables.

```python run
def priority(card):
    return card[1]


cards = [("B", 2), ("C", 1), ("A", 2)]
print(sorted(cards, key=priority))
print(cards)
```

Predice antes de correr. ¿Qué ficha de prioridad 2 aparece primero? ¿En qué orden quedan las fichas en la lista original?

## Errores típicos

- Sobrescribir el valor que quieres insertar antes de guardarlo. El desplazamiento puede borrar tu única copia.
- Olvidar copiar lo que queda en la mitad que todavía tiene valores. El resultado pierde elementos.
- Usar el código de una ficha para desempatar cuando se pide conservar el orden de llegada.

## Para practicar

- Cuenta los movimientos en inserción para la misma lista en orden ascendente y descendente.
- Dibuja la mezcla final de dos mitades con etiquetas empatadas y comprueba cuál sale primero.
