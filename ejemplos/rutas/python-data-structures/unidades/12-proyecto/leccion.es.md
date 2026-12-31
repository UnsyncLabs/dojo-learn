<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Proyecto de ruta más corta

## Por qué importa

Un mensaje puede pasar por varios equipos de una red para llegar a su destino. Según lo que necesites, interesa saber si llega, cuántos enlaces cruza o cuánta latencia suma.

## Construye el mapa de la red

El proyecto declara los nombres de los equipos antes de listar los enlaces. Crea una lista por equipo, aunque se quede vacía. Un enlace es bidireccional y su latencia es un entero positivo en milisegundos. Añade el par de vecino y latencia a la lista de cada extremo. Así puedes recorrer los vecinos con los mismos pasos de la unidad 11 y consultar el coste de cruzar cada enlace.

```text
router-a --7-- router-c    router-d
    |            |
    2            3
    |            |
router-b --------+
```

```python run
devices = ["router-a", "router-b", "router-c", "router-d"]
links = [("router-a", "router-c", 7), ("router-a", "router-b", 2),
         ("router-b", "router-c", 3)]
graph = {device: [] for device in devices}
for left, right, latency in links:
    graph[left].append((right, latency))
    graph[right].append((left, latency))
print(sorted(graph["router-c"]))
print(graph["router-d"])
```

Predice antes de correr. ¿Qué aparece en la lista de router-c? ¿Qué se imprime para router-d?

## Comprueba si llega y cuenta los saltos

Si solo importa la conectividad, un recorrido desde el origen basta. Para hallar el mínimo número de saltos, usa BFS. Pon el origen en la cola con distancia 0 y registra cada vecino al encolarlo por primera vez. La cola procesa los nodos por capas. La primera vez que llegas a una capa ya conoces la menor cantidad de enlaces que necesitas para llegar a esos nodos.

```python run
from collections import deque

graph = {"router-a": ["router-b", "router-c"],
         "router-b": ["router-a", "router-c"],
         "router-c": ["router-a", "router-b"], "router-d": []}


def hops(graph, source, destination):
    queue = deque([source])
    distance = {source: 0}
    while queue:
        device = queue.popleft()
        if device == destination:
            return distance[device]
        for neighbor in sorted(graph[device]):
            if neighbor not in distance:
                distance[neighbor] = distance[device] + 1
                queue.append(neighbor)
    return -1


print(hops(graph, "router-a", "router-c"))
print(hops(graph, "router-d", "router-d"))
```

Predice antes de correr. ¿Cuántos saltos necesita el camino mínimo hasta router-c? ¿Qué devuelve la búsqueda si ambos extremos son router-d?

## Minimiza la latencia y recupera el camino

Un enlace directo puede tardar más que dos enlaces rápidos. El algoritmo de **Dijkstra** usa un montículo para sacar el candidato de menor latencia acumulada. Si después de encolar un candidato encuentras uno mejor para el mismo nodo, guarda el nuevo y descarta el antiguo cuando salga.

Para resolver un empate en este proyecto, compara la secuencia completa de equipos, desde el origen hasta el destino, elemento por elemento. El primer nombre distinto decide. Si una secuencia fuera prefijo de la otra, iría primero la más corta. Guarda `(latencia, camino)` como la clave completa del candidato. Actualiza también cuando la latencia es igual y el camino nuevo va primero. Como cada enlace suma una latencia positiva, los prefijos de cualquier ruta óptima tienen menor latencia que la ruta completa. Se procesan antes de extraer el destino, con tiempo para resolver el empate.

```python run
from heapq import heappop, heappush

graph = {"router-a": [("router-b", 2), ("router-c", 7)],
         "router-b": [("router-a", 2), ("router-c", 3)],
         "router-c": [("router-a", 7), ("router-b", 3)], "router-d": []}


def shortest(graph, source, destination):
    start = (0, (source,))
    heap = [start]
    best = {source: start}
    while heap:
        latency, path = heappop(heap)
        device = path[-1]
        if best[device] != (latency, path):
            continue
        if device == destination:
            return latency, path
        for neighbor, weight in sorted(graph[device]):
            candidate = (latency + weight, path + (neighbor,))
            if neighbor not in best or candidate < best[neighbor]:
                best[neighbor] = candidate
                heappush(heap, candidate)
    return None


latency, path = shortest(graph, "router-a", "router-c")
print(latency)
print(*path)
```

Predice antes de correr. ¿Cuánto cuesta pasar por router-b? ¿Qué camino gana si cambias el enlace directo de 7 a 5?

Si origen y destino coinciden, el camino tiene un solo equipo, cero saltos y latencia 0. Si el recorrido se agota sin llegar, el destino es inalcanzable.

## Errores típicos

- Usar el primer resultado de BFS como ruta de menor latencia. BFS cuenta enlaces.
- Dar por definitivo un candidato al añadirlo al montículo. Puede aparecer otro mejor antes de extraerlo.
- Resolver empates solo por el nombre del último vecino. El primer equipo distinto puede estar mucho antes en el camino.

## Para practicar

- Dibuja dos rutas que empaten en latencia con distinto número de saltos y ordénalas por sus secuencias.
- Añade un equipo aislado y comprueba el resultado de buscarlo desde sí mismo y desde otro equipo.
