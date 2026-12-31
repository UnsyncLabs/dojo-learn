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

Mira otra red con los enlaces a-b, a-c, b-d, c-d y d-e, y con router-f aislado. Este dibujo coloca cada equipo bajo su número de saltos desde router-a.

```text
0        1           2           3          sin llegar
router-a router-b    router-d    router-e   router-f
         router-c
```

Router-d aparece una sola vez aunque puedas alcanzarlo por router-b o por router-c. Cuenta la primera vez que lo descubres, y su distancia es la del equipo que lo descubrió más uno. El ejemplo parte de esa lista de descubrimientos ya hecha y calcula las distancias. En el reto te toca conseguirla con la cola de la unidad 11.

```python run
discovered_by = [("router-b", "router-a"), ("router-c", "router-a"),
                 ("router-d", "router-b"), ("router-e", "router-d")]
distance = {"router-a": 0}
for device, previous in discovered_by:
    distance[device] = distance[previous] + 1
print(distance["router-d"])
print(distance["router-e"])
print("router-f" in distance)
```

Predice antes de correr. ¿A cuántos saltos queda router-e? ¿Qué te dice que router-f no esté en el diccionario?

## Minimiza la latencia y recupera el camino

Un enlace directo puede tardar más que dos enlaces rápidos. El algoritmo de **Dijkstra** usa un montículo para sacar el candidato de menor latencia acumulada. Si después de encolar un candidato encuentras uno mejor para el mismo nodo, guarda el nuevo y descarta el antiguo cuando salga.

Para resolver un empate en este proyecto, compara la secuencia completa de equipos, desde el origen hasta el destino, elemento por elemento. El primer nombre distinto decide. Si una secuencia fuera prefijo de la otra, iría primero la más corta. Guarda `(latencia, camino)` como la clave completa del candidato. Actualiza también cuando la latencia es igual y el camino nuevo va primero. Como cada enlace suma una latencia positiva, los prefijos de cualquier ruta óptima tienen menor latencia que la ruta completa. Se procesan antes de extraer el destino, con tiempo para resolver el empate.

Vuelve a la primera red y busca la ruta de router-a a router-c. Cada fila muestra el candidato que sale del montículo, los que añade y los que quedan esperando. Los nombres van abreviados.

```text
sale                añade               queda en el montículo
0 a                 2 a b, 7 a c        2 a b, 7 a c
2 a b               5 a b c             5 a b c, 7 a c
5 a b c             es el destino       7 a c
```

Al sacar `2 a b` también podrías volver a router-a con latencia 4, pero ya la conoces con 0, así que no se añade. El camino directo de 7 se encoló antes y aun así pierde contra el de 5. La respuesta se decide cuando el destino sale del montículo.

El siguiente ejemplo muestra solo el orden de salida de tres candidatos, dos de ellos empatados. En el reto tendrás que decidir cuáles añadir y cuáles descartar.

```python run
from heapq import heappop, heappush

heap = []
heappush(heap, (7, ("router-a", "router-c")))
heappush(heap, (5, ("router-a", "router-d", "router-c")))
heappush(heap, (5, ("router-a", "router-b", "router-c")))
while heap:
    latency, path = heappop(heap)
    print(latency, *path)
```

Predice antes de correr. ¿Cuál de los dos caminos de latencia 5 sale primero y por qué? ¿Qué candidato saldría en la última fila de la tabla si el enlace directo costara 4?

Si origen y destino coinciden, el camino tiene un solo equipo, cero saltos y latencia 0. Si el recorrido se agota sin llegar, el destino es inalcanzable.

## Errores típicos

- Usar el primer resultado de BFS como ruta de menor latencia. BFS cuenta enlaces.
- Dar por definitivo un candidato al añadirlo al montículo. Puede aparecer otro mejor antes de extraerlo.
- Resolver empates solo por el nombre del último vecino. El primer equipo distinto puede estar mucho antes en el camino.

## Para practicar

- Dibuja dos rutas que empaten en latencia con distinto número de saltos y ordénalas por sus secuencias.
- Añade un equipo aislado y comprueba el resultado de buscarlo desde sí mismo y desde otro equipo.
