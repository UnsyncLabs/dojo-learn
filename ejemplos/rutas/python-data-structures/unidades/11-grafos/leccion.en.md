<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Graphs

## Why it matters

On a map, two rooms can be connected even if neither is a child of the other. A graph stores those connections and lets you find which places you can reach from a starting point.

## Record who connects to whom

**Nodes** represent places, and **edges** represent connections. An adjacency list can be a dictionary. Each key is a node, and its list contains the neighbors you can reach in one step. In a directed graph, store an edge from source to destination. In an undirected graph, also store the way back. Create an empty list for every node up front to include isolated nodes.

```text
A -> B    C
```

```python run
graph = {node: [] for node in ["A", "B", "C"]}
graph["A"].append("B")
for node in sorted(graph):
    print(node, *sorted(graph[node]))
```

Predict before you run. Which lists stay empty in the directed map? What changes if you add the return edge?

## Visit in layers with a queue

In **BFS**, or breadth-first search, remove the node that has been waiting longest. Then queue its undiscovered neighbors. Mark each neighbor as visited **when you enqueue it**, and mark the starting node when you queue it too. Two nodes in one layer can then share a neighbor without queueing it twice. Scan neighbors in alphabetical order to fix the order within the next layer.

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

Predict before you run. Which node is queued first after A? From which node do you discover D?

## Follow one branch recursively

In **DFS**, or depth-first search, mark the node as soon as you enter it. Then recursively visit each neighbor that is still unmarked, in alphabetical order. That call finishes its branch before the previous call moves on to the next neighbor.

In an undirected graph, a **component** is a maximal group of nodes linked to one another by paths. To find every component, start a traversal at the first unvisited node alphabetically and keep the same visited set across traversals. An isolated node forms its own component.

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

Predict before you run. From which node does DFS reach C? Which visit produces a component of just one node?

With V nodes and E edges, an adjacency list takes O(V + E) space. Each undirected edge adds two entries. If you will traverse the same map often, you can sort each list once when you build it.

| Operation | Cost |
| --- | --- |
| Create the lists and add the edges | Amortized O(V + E) with average-case dictionary access |
| Check for an edge from a node by scanning its list | O(number of neighbors) |
| BFS, DFS, or all components | O(V + E) with presorted neighbors and average-case set access |

In Python, a dictionary of lists works well for maps with few edges per node. Use a `deque` for BFS and a set for visited marks in both traversals.

## Common mistakes

- Adding only one direction when an edge can be crossed both ways.
- Marking on removal from the queue and allowing a neighbor to be queued multiple times.
- Creating a fresh set in each DFS call. The branches need to share their marks.

## Try it

- Remove the edges that touch B. Predict which nodes BFS can reach from A.
- Connect E to C and list the components again.
