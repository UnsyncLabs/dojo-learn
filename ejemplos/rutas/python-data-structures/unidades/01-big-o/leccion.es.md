<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Cuánto cuesta un programa

## Por qué importa

Una búsqueda que termina enseguida con diez fichas puede exigir mucho más trabajo con diez mil. Si cuentas operaciones, puedes anticipar cómo cambia ese trabajo al crecer la entrada y elegir una estructura antes de cargar más datos.

## Decide qué cuenta como un paso

Llama `n` al número de fichas. Cuenta un paso cada vez que comparas el código de una ficha con el que buscas. La lectura de los datos queda fuera de este conteo. Si el código aparece más de una vez, la búsqueda termina en la primera coincidencia. Buscar la primera ficha cuesta un paso. Buscar la última, o una que no está, cuesta `n` pasos. El **peor caso** es el mayor coste entre las entradas de un tamaño dado.

```python run
def count_checks(codes, target):
    steps = 0
    for code in codes:
        steps += 1
        if code == target:
            break
    return steps


codes = ["A", "C", "B", "D"]
print(count_checks(codes, "C"))
print(count_checks(codes, "X"))
```

Predice antes de correr. ¿Cuántas comparaciones hace cada búsqueda? ¿Qué pasa con el segundo total si agregas una ficha al final cuyo código tampoco coincide?

## Distingue tres ritmos de crecimiento

**Big O** describe una cota para el crecimiento del trabajo cuando aumenta `n`. Usaremos la cota que refleja el ritmo de crecimiento en cada ejemplo. Consultar la última ficha por índice cuesta **O(1)**, trabajo constante, si la lista ya está construida. Recorrer todas las fichas cuesta **O(n)**, trabajo lineal. Comparar cada ficha con todas las siguientes cuesta **O(n²)**, trabajo cuadrático. Hay `n * (n - 1) / 2` parejas: al duplicar una entrada grande, el número de parejas casi se cuadruplica. En la unidad de búsqueda verás **O(log n)**.

```python run
codes = ["A", "B", "C", "D"]
pairs = 0
for left in range(len(codes)):
    for right in range(left + 1, len(codes)):
        pairs += 1
print(pairs)
```

Predice antes de correr. ¿Cuántas parejas hay con cuatro fichas? ¿Qué total sale si lo pruebas con una sola?

## Elige cómo comprobar pertenencia

En una lista, `in` busca hasta encontrar una coincidencia o llegar al final. Su peor caso crece como O(n). En un conjunto, Python usa el hash del valor para llegar a una zona donde podría estar guardado. Una consulta suele costar O(1) en promedio. Con muchas colisiones, el peor caso puede ser O(n). Si tienes que consultar varios códigos sobre los mismos datos, puedes construir el conjunto una vez y reutilizarlo. Construirlo también cuesta trabajo, en promedio O(n), y ocupa memoria adicional.

```python run
codes = ["A", "C", "A", "B"]
available = set(codes)
for query in ["B", "X", "A"]:
    print(query, query in available)
```

Predice antes de correr. ¿Cuántos códigos de consulta están presentes? ¿Cambiaría el resultado si el código `A` apareciera otra vez en la lista original?

## Errores típicos

- Contar una comparación solo cuando el valor coincide. Cada intento consumió un paso.
- Atribuir coste constante a todo el programa porque el último acceso usa un índice. Si construyes primero la colección, cuenta también esa etapa al evaluar el programa completo.
- Clasificar cualquier par de bucles como O(n²). Dos recorridos separados de la misma lista suman `2 * n` pasos y crecen de forma lineal.

## Para practicar

- Compara el conteo de una búsqueda con el objetivo al inicio, al final y fuera de la lista.
- Cuenta las parejas para 5, 10 y 20 fichas y compara cuánto aumenta el contador entre los tamaños.
