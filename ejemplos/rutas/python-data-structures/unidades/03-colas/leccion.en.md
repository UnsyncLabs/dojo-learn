<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Queues and deque

## Why it matters

If several people request a turn at a workbench, you can serve them in the order they arrived. A queue keeps track of pending turns so you can take the one at the front when the bench is free.

## Serve the oldest turn first

A queue follows **FIFO** order, first in, first out. Each new turn joins behind everyone already waiting. In a list, you can add at the end with `append` and remove from the front with `pop(0)`. When you remove the first slot, Python shifts the remaining references one position left. The more turns you have, the more references it has to move.

```python run
line = ["C", "A", "B"]
print(line.pop(0))
print(*line)
```

Predict before you run. Which code comes out first? How many elements shift when you remove it?

## Let deque work at the ends

Import `deque` from `collections`, the module you met in Intermediate Python. A `deque` arranges its items in blocks and supports operations at both ends without shifting every item. For a queue, use `append` to add to the back and `popleft` to remove and return the item at the front. If someone needs another turn, put their code back at the end so the people who were waiting can move forward.

```python run
from collections import deque

line = deque(["C", "A", "B"])
first = line.popleft()
print(first)
line.append(first)
print(line.popleft())
print(*line)
```

Predict before you run. In what order are turns served, and who is left waiting after the two removals?

In Python, choose a `deque` for a queue that lives inside a program. When you need to look up many positions by index, a list offers direct access even in the middle. The table compares a queue of `n` items using each type.

| Operation | List | deque |
| --- | --- | --- |
| Add at the back | Amortized O(1) | O(1) |
| Remove from the front | O(n) | O(1) |
| Inspect the front without removing it | O(1) | O(1) |
| Look up a position near the middle | O(1) | O(n) |

## Keep only recent items

With `deque(maxlen=3)` you set a limit of three items. When you add on the right of a full deque, the oldest item automatically drops from the left. This is useful for keeping recent readings. You usually need to keep all waiting turns, so you can use an unbounded deque for the line and a bounded one for the history of people already served.

```python run
from collections import deque

recent = deque(maxlen=3)
for reading in [8, 2, 9, 4, 7]:
    recent.append(reading)
print(list(recent))
```

Predict before you run. Which two readings leave the window and in what order do the others remain? What prints if you change the capacity to zero?

## Common mistakes

- Using `pop()` when adding with `append`. Removing from the same end serves the newest turn first.
- Calling `popleft()` on an empty queue. Python raises `IndexError: pop from an empty deque`. Check that a turn is available before taking it out.
- Limiting the waiting line when you need to keep all turns. Once it is full, the next arrival discards the oldest turn.

## Try it

- Simulate three arrivals and four attempts to serve a turn. Show when the line becomes empty.
- Keep a window of four readings and print its sum after each arrival.
