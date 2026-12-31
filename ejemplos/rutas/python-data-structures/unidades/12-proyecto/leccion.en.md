<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Shortest path project

## Why it matters

A message can cross several devices in a network to reach its destination. Depending on what you need, you might ask whether it arrives, how many links it crosses, or how much latency it adds up along the way.

## Build a map of the network

The project declares device names before listing the links. Create a list for each device even if it stays empty. A link goes both ways, and its latency is a positive integer in milliseconds. Add the neighbor and latency pair to the list at each end. You can then visit neighbors using the same steps as in unit 11 and look up the cost of crossing each link.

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

Predict before you run. What goes in the list for router-c? What prints for router-d?

## Check reachability and count hops

If you only care about reachability, one traversal from the source is enough. To find the fewest hops, use BFS. Put the source in the queue at distance 0 and record each neighbor when you first enqueue it. The queue processes nodes in layers. The first time you reach a layer, you already know the fewest links needed to get to its nodes.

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

Predict before you run. How many hops does the shortest path to router-c take? What does the search return when both endpoints are router-d?

## Minimize latency and recover the path

A direct link can take longer than two fast links. **Dijkstra's algorithm** uses a heap to remove the candidate with the lowest accumulated latency. If you find a better candidate for a node after queueing one, save the new one and skip the old one when it comes out.

To break a tie in this project, compare the full device sequences from source to destination, one element at a time. The first differing name decides. If one sequence were a prefix of the other, the shorter one would come first. Store `(latency, path)` as the full candidate key. Also update when latency is equal and the new path comes first. Because every link adds positive latency, the prefixes of any optimal route have lower latency than the full route. They get processed before the destination is removed, in time to break the tie.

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

Predict before you run. How much does going through router-b cost? Which path wins if you change the direct link from 7 to 5?

When the source and destination match, the path contains one device, takes zero hops, and has latency 0. If the traversal runs out of candidates before reaching the destination, the destination is unreachable.

## Common mistakes

- Using the first BFS result as the lowest-latency route. BFS counts links.
- Treating a candidate as final when adding it to the heap. A better one can appear before it comes out.
- Breaking ties by the name of the last neighbor alone. The first differing device can be much earlier in the path.

## Try it

- Draw two paths that tie on latency but differ in hop count, then order them by their sequences.
- Add an isolated device and check what happens when searching for it from itself and from another device.
