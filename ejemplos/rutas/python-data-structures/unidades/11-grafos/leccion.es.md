<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Grafos

## Por qué importa

En un mapa, dos salas pueden estar conectadas aunque ninguna sea hija de la otra. Un grafo guarda esas conexiones y te deja descubrir qué lugares puedes alcanzar desde un punto de partida.

## Registra quién conecta con quién

Los **nodos** representan lugares y las **aristas** representan conexiones. Una lista de adyacencia puede ser un diccionario. Cada clave es un nodo y su lista contiene los vecinos a los que puedes ir en un paso. En un grafo dirigido, guarda un enlace de origen a destino. En uno no dirigido, guarda también su vuelta. Crea la lista vacía de cada nodo por adelantado para incluir los aislados.

```text
A -> B    C
```

```python run
graph = {node: [] for node in ["A", "B", "C"]}
graph["A"].append("B")
for node in sorted(graph):
    print(node, *sorted(graph[node]))
```

Predice antes de correr. ¿Qué listas quedan vacías en el mapa dirigido? ¿Qué cambia si guardas la vuelta del enlace?

## Recorre por anchura con una cola

En **BFS**, o recorrido por anchura, sacas primero el nodo que lleva más tiempo en la cola. Luego encolas sus vecinos aún sin descubrir. Marca cada vecino como visitado **al encolarlo** y marca también el inicio cuando lo encoles. Así, dos nodos de una misma capa pueden compartir un vecino sin que entre dos veces. Recorre los vecinos en orden alfabético para fijar el orden dentro de la siguiente capa.

```python run
from collections import deque

graph = {"A": ["C", "B"], "B": ["A", "D"], "C": ["A", "D"],
         "D": ["B", "C"], "E": []}
queue = deque(["A"])
seen = {"A"}
while queue:
    node = queue.popleft()
    print(node)
    for neighbor in sorted(graph[node]):
        if neighbor not in seen:
            seen.add(neighbor)
            queue.append(neighbor)
```

Predice antes de correr. ¿Qué nodo se encola primero después de A? ¿Desde qué nodo se descubre D?

## Baja por una rama con recursión

En **DFS**, o recorrido por profundidad, marcas el nodo al entrar. Después visitas recursivamente cada vecino que siga sin marcar, en orden alfabético. Esa llamada completa su rama antes de que la llamada anterior siga con el siguiente vecino.

En un grafo no dirigido, una **componente** es un grupo máximo de nodos conectados entre sí por caminos. Para descubrir todas las componentes, inicia un recorrido en el primer nodo alfabético aún sin visitar y conserva el mismo conjunto entre recorridos. Un nodo aislado forma su propia componente.

```python run
graph = {"A": ["C", "B"], "B": ["A", "D"], "C": ["A", "D"],
         "D": ["B", "C"], "E": []}


def visit(node, seen, component):
    seen.add(node)
    component.append(node)
    for neighbor in sorted(graph[node]):
        if neighbor not in seen:
            visit(neighbor, seen, component)


seen = set()
for node in sorted(graph):
    if node not in seen:
        component = []
        visit(node, seen, component)
        print(*component)
```

Predice antes de correr. ¿Desde qué nodo llega DFS a C? ¿Qué visita produce una componente de un solo nodo?

Con V nodos y E enlaces, una lista de adyacencia ocupa O(V + E) espacio. Cada enlace no dirigido aporta dos entradas. Si vas a recorrer el mismo mapa muchas veces, puedes ordenar cada lista una vez al construirla.

| Operación | Coste |
| --- | --- |
| Crear las listas y añadir los enlaces | O(V + E) amortizado, con acceso promedio al diccionario |
| Comprobar si hay enlace de un nodo a otro en su lista | O(cantidad de vecinos) |
| BFS, DFS o todas las componentes | O(V + E) con vecinos ya ordenados y acceso promedio al conjunto |

En Python, un diccionario de listas funciona bien para mapas con pocos enlaces por nodo. Usa `deque` para BFS y un conjunto para las marcas de ambos recorridos.

## Errores típicos

- Añadir solo un sentido cuando el enlace se puede cruzar en ambos.
- Marcar al sacar de la cola y permitir que el mismo vecino entre varias veces.
- Crear un conjunto nuevo en cada llamada de DFS. Las ramas deben compartir las marcas.

## Para practicar

- Quita los enlaces que tocan a B. Predice qué nodos alcanza BFS desde A.
- Conecta E con C y vuelve a enumerar las componentes.
