<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Better ways to loop

## Why it matters

To number stops, pair measurements, or rank records, you can ask Python for the kind of traversal you need. Each iteration then hands you the values you will use, leaving you free to focus on the calculation.

## Loop with positions or in pairs

`enumerate` produces position and value pairs. Numbering begins at zero by default, and you can set a different starting point with `start`. `zip` also produces tuples, but it takes one item from each collection per iteration. When one collection runs out, the loop ends and any leftover values stay unpaired. If your task requires equal-length lists, check their lengths before pairing them.

```python run
stops = ["N", "E", "S"]
minutes = [4, 9]
for position, stop in enumerate(stops, start=1):
    print(position, stop)

for stop, delay in zip(stops, minutes):
    print(stop, delay)
```

Predict before you run: what number does the last stop get? Does that stop also appear in the second loop?

## Choose which field sets the order

`sorted` returns a sorted list and leaves the original collection intact. With `key`, you give it a function that extracts each item's comparison value. In this example we compare minutes and keep the code for each stop. `min` and `max` take the same argument and return the entire item. When items tie, `sorted` preserves their original order, even with `reverse=True`. `min` and `max` return the first tied item.

```python run
stops = [("N", 9), ("E", 4), ("S", 9)]


def duration(stop):
    return stop[1]


print(sorted(stops, key=duration, reverse=True))
print(min(stops, key=duration))
print(max(stops, key=duration))
```

Predict before you run: which of the nine-minute stops comes first in the sorted list? Which one does `max` return?

## Loop backward and sum as you go

`reversed` visits a sequence from its last item to its first, using the order it already had. That can help you visit stops on the way back. When you need only a total, `sum` accepts a generator: an expression followed by `for` that yields one computed value per iteration. Here the sum receives each segment's cost directly, without storing a list of costs. An empty generator gives a sum of zero.

```python run
stops = ["N", "E", "S"]
for stop in reversed(stops):
    print(stop)

segments = [(3, 2), (4, 5)]
total = sum(distance * rate for distance, rate in segments)
print(total)
```

Predict before you run: in what order do the stops appear? What would the total be if you removed the second segment?

## Common mistakes

- Without `start=1`, the first number from `enumerate` is 0. Choose the starting number your output needs.
- Without `key`, tuples are compared starting with their first field. Extract the field that matters.
- `min([])` gives `ValueError: min() arg is an empty sequence`. Decide first what to do when there is no data.
- `reversed` flips the existing order. Sort first if you need a criterion such as score or duration.

## Try it

- Print the songs in a list starting with the last song, numbering them from 1 in that order.
- Take a price list and a quantity list, pair their items, and sum the cost of the complete pairs.
