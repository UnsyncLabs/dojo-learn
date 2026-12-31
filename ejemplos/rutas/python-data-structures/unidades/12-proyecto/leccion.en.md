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

Take another network with the links a-b, a-c, b-d, c-d, and d-e, plus an isolated router-f. This drawing puts each device under its number of hops from router-a.

```text
0        1           2           3          unreached
router-a router-b    router-d    router-e   router-f
         router-c
```

Router-d appears only once even though you can reach it through router-b or router-c. What counts is the first time you discover it, and its distance is one more than that of the device that discovered it. The example starts with that list of discoveries already made and computes the distances. In the challenge, you'll build it yourself with the queue from unit 11.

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

Predict before you run. How many hops away is router-e? What does it tell you that router-f isn't in the dictionary?

## Minimize latency and recover the path

A direct link can take longer than two fast links. **Dijkstra's algorithm** uses a heap to remove the candidate with the lowest accumulated latency. If you find a better candidate for a node after queueing one, save the new one and skip the old one when it comes out.

To break a tie in this project, compare the full device sequences from source to destination, one element at a time. The first differing name decides. If one sequence were a prefix of the other, the shorter one would come first. Store `(latency, path)` as the full candidate key. Also update when latency is equal and the new path comes first. Because every link adds positive latency, the prefixes of any optimal route have lower latency than the full route. They get processed before the destination is removed, in time to break the tie.

Go back to the first network and look for the route from router-a to router-c. Each row shows the candidate that comes out of the heap, the ones it adds, and the ones left waiting. Names are shortened.

```text
comes out           adds                left in the heap
0 a                 2 a b, 7 a c        2 a b, 7 a c
2 a b               5 a b c             5 a b c, 7 a c
5 a b c             is the destination  7 a c
```

When `2 a b` comes out you could also go back to router-a with latency 4, but you already know it at 0, so nothing is added for it. The direct path of 7 was queued earlier and still loses to the one of 5. The answer is settled when the destination comes out of the heap.

The next example shows only the order in which three candidates come out, two of them tied. In the challenge, you'll decide which ones to add and which ones to skip.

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

Predict before you run. Which of the two paths with latency 5 comes out first, and why? Which candidate would come out in the last row of the table if the direct link cost 4?

When the source and destination match, the path contains one device, takes zero hops, and has latency 0. If the traversal runs out of candidates before reaching the destination, the destination is unreachable.

## Common mistakes

- Using the first BFS result as the lowest-latency route. BFS counts links.
- Treating a candidate as final when adding it to the heap. A better one can appear before it comes out.
- Breaking ties by the name of the last neighbor alone. The first differing device can be much earlier in the path.

## Try it

- Draw two paths that tie on latency but differ in hop count, then order them by their sequences.
- Add an isolated device and check what happens when searching for it from itself and from another device.
