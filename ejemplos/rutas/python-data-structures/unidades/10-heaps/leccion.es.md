<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Heaps y colas de prioridad

## Por qué importa

Un taller puede atender primero una reparación urgente aunque haya llegado después de las demás. Un montículo, o **heap**, permite añadir trabajos y sacar el más prioritario sin ordenar la cola completa en cada turno.

## Conserva el mínimo en la raíz

Un montículo binario llena los niveles de arriba abajo y de izquierda a derecha. En un **montículo mínimo**, cada padre es menor o igual que sus hijos. Esto basta para que el mínimo esté en la raíz. Los hermanos pueden aparecer en cualquier orden. En el dibujo, el 7 está antes que el 4 dentro de su nivel.

```text
      2
     / \
    7   4
   /
  9
```

`heapq` representa esos niveles en una lista. Para un índice `i`, los hijos, si existen, ocupan `2*i + 1` y `2*i + 2`. La lista interna no está ordenada por completo. Usa `heap[0]` para consultar el mínimo de un montículo no vacío. `heappush` añade al final y sube la nueva entrada si hace falta. `heappop` extrae la raíz y recoloca la última entrada hacia abajo cuando corresponde.

```python run
from heapq import heappop, heappush

heap = []
for order, priority in enumerate([7, 2, 4, 9]):
    heappush(heap, (priority, order, f"job-{order}"))
print(heap[0][0])
heappop(heap)
print(heap[0][0])
```

Predice antes de correr. ¿Qué prioridad ves antes de la extracción? ¿Cuál pasa a la raíz después?

## Resuelve empates por llegada

Python compara tuplas de izquierda a derecha. Guarda `(prioridad, orden de llegada, dato)` en cada entrada. Aquí el número de prioridad más bajo sale primero. Con un contador distinto por entrada, dos reparaciones con la misma prioridad salen por llegada. Con un contador único nunca hace falta comparar sus datos, que podrían ser diccionarios.

```python run
from heapq import heappop, heappush

jobs = [(2, {"code": "C"}), (1, {"code": "B"}), (2, {"code": "A"})]
heap = []
for order, (priority, job) in enumerate(jobs):
    heappush(heap, (priority, order, job))
while heap:
    priority, _, job = heappop(heap)
    print(priority, job["code"])
```

Predice antes de correr. ¿Qué reparación sale primero? ¿En qué orden salen las dos que empatan?

## Conserva los k mejores registros

Si buscas las k puntuaciones más altas, guarda hasta k entradas en un montículo mínimo. La raíz será la peor de las que aún conservas. Con igual puntuación, prefieres la lectura más antigua. Para que la más reciente de las empatadas quede más cerca de salir, guarda el orden de llegada con signo negativo en el segundo campo. Cada vez que superas k, expulsa el mínimo.

```python run
from heapq import heappop, heappush

best = []
for order, (name, score) in enumerate([("A", 4), ("B", 7), ("C", 4)]):
    heappush(best, (score, -order, name))
    if len(best) > 2:
        heappop(best)
while best:
    score, _, name = heappop(best)
    print(name, score)
```

Predice antes de correr. ¿Qué dos registros quedan? ¿Cuál sale primero si extraes directamente del montículo final?

| Operación con n entradas | Coste |
| --- | --- |
| Consultar el mínimo | O(1) |
| Insertar o extraer | O(log n) por los ajustes del árbol |
| Conservar los k mejores de n, con k mayor que 0 | O(n log(k + 1)) |

Para una cola que cambia durante el programa usa `heapq`. Si ya tienes todos los registros y quieres un informe completo en orden, usa `sorted`. Si solo quieres unos pocos, el montículo acotado guarda O(k) entradas durante el recorrido.

## Errores típicos

- Recorrer la lista interna esperando el mismo orden que al extraer con `heappop`.
- Omitir el contador y dejar que el dato decida el empate. Comparar dos diccionarios con un operador de orden puede dar `TypeError`.
- Llamar a `heappop` con el montículo vacío. Python da `IndexError: index out of range`.

## Para practicar

- Añade otra reparación con prioridad 1 al segundo ejemplo y predice dónde saldrá.
- Conserva tres lecturas y prueba cuatro con la misma puntuación.
