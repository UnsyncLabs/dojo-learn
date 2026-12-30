<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Heaps and priority queues

## Why it matters

A workshop can handle an urgent repair first even if it arrived after the others. A **heap** lets you add jobs and take the highest-priority one without sorting the entire queue at every turn.

## Keep the minimum at the root

A binary heap fills its levels from top to bottom and from left to right. In a **min-heap**, each parent is less than or equal to its children. That is enough to keep the minimum at the root. Siblings can appear in any order. In the diagram, 7 comes before 4 at its level.

```text
      2
     / \
    7   4
   /
  9
```

`heapq` stores those levels in a list. For index `i`, its children, if present, are at `2*i + 1` and `2*i + 2`. The internal list is only partially ordered. Use `heap[0]` to inspect the minimum of a nonempty heap. `heappush` appends an entry and moves it up as needed. `heappop` removes the root and moves the last entry down where appropriate.

```python run
from heapq import heappop, heappush

heap = []
for order, priority in enumerate([7, 2, 4, 9]):
    heappush(heap, (priority, order, f"job-{order}"))
print(heap[0][0])
heappop(heap)
print(heap[0][0])
```

Predict before you run. Which priority do you see before removing an entry? Which one moves to the root afterward?

## Break ties by arrival

Python compares tuples from left to right. Store each entry as `(priority, arrival order, item)`. Here, the lowest priority number comes out first. With a different counter value per entry, two repairs at the same priority come out in arrival order. A unique counter also keeps Python from having to compare the items, which could be dictionaries.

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

Predict before you run. Which repair comes out first? In what order do the two tied repairs come out?

## Keep the top k records

If you want the k highest scores, keep up to k entries in a min-heap. Its root is the worst entry you still have. At equal scores, prefer the earlier reading. To make the most recent tied reading come out sooner, store the negative arrival order in the second field. Whenever you go over k, remove the minimum.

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

Predict before you run. Which two records survive? Which one comes out first if you pop directly from the final heap?

| Operation with n entries | Cost |
| --- | --- |
| Inspect the minimum | O(1) |
| Insert or remove | O(log n) for the tree adjustments |
| Keep the top k out of n, for k greater than 0 | O(n log(k + 1)) |

Use `heapq` for a queue that changes as your program runs. If you have all the records and need a full report in order, use `sorted`. If you only need a few records, the bounded heap holds O(k) entries as you go.

## Common mistakes

- Reading the internal list and expecting the same order as repeated `heappop` calls.
- Leaving out the counter and letting the item break the tie. Ordering two dictionaries can raise `TypeError`.
- Calling `heappop` on an empty heap. Python raises `IndexError: index out of range`.

## Try it

- Add another priority-1 repair to the second example and predict when it comes out.
- Keep three readings and try four with the same score.
