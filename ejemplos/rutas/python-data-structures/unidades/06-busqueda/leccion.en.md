<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Linear and binary search

## Why it matters

You can find a reading by scanning the whole log or, if the log is already sorted, rule out a large chunk at a glance. Which method fits depends on the order you have and how many queries you need to run.

## Scan when order cannot help

Linear search checks values one after another. With `enumerate` you get the index and value at each step. If there are duplicates, this example returns the first matching index. It returns `-1` if it runs out of items, including for an empty list. Count one comparison for each value inspected, whether it matches or not.

```python run
def linear_search(values, target):
    for index, value in enumerate(values):
        if value == target:
            return index
    return -1


values = [7, 4, 8, 4]
print(linear_search(values, 4))
print(linear_search(values, 9))
```

Predict before you run. Which index does the search for 4 return? How many values does the search for 9 inspect?

## Rule out half the list at a time

On a list sorted in ascending order, keep an interval of possible indices. Both ends, `low` and `high`, are **inclusive**. Start at 0 and the last index. As long as the bounds have not crossed, calculate `mid = (low + high) // 2`. If the middle value is too small, every index up through `mid` can be ruled out. If it is too large, rule out `mid` and everything to its right. The example returns the first matching index it visits, which may differ from the first occurrence. Count one comparison per middle position inspected, even if Python evaluates several conditions there.

```python run
def binary_search(values, target):
    low = 0
    high = len(values) - 1
    while low <= high:
        mid = (low + high) // 2
        print("MID", mid)
        if values[mid] == target:
            return mid
        if values[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


values = [2, 4, 4, 7, 9]
print(binary_search(values, 4))
print(binary_search(values, 6))
```

Predict before you run. Which middle indices does each query visit? Why does the second query finish even though it never finds the number?

Each step leaves at most half of the previous positions. Doubling the length of the sorted list adds one step to the bound. That growth is **O(log n)**. If the data arrives unsorted and you only have one query, you can scan it directly. A collection that is already kept in order lets you take advantage of binary search on every query.

| Operation on a list of n items | Best case | Worst case |
| --- | --- | --- |
| Scan one item at a time | O(1) | O(n) |
| Search by halves in a sorted list | O(1) | O(log n) |

## Find the insertion point

In Python, `bisect_left` returns the first index where a value can go while keeping the list sorted, before any equal values. It can return the length of the list. To tell if the value is present, first check that the index is inside the list and then compare the value at that position. Finding the point takes O(log n). Inserting there in a list can take O(n) because items may need to shift.

```python run
from bisect import bisect_left

values = [2, 4, 4, 7, 9]
for target in [4, 5, 10]:
    position = bisect_left(values, target)
    found = position < len(values) and values[position] == target
    print(position, found)
```

Predict before you run. What does the function return for 4, 5, and 10? For which value is the index the same as the length?

## Common mistakes

- Using binary search on an unsorted list. A discarded half might still contain the value.
- Keeping `mid` as a bound after ruling it out. The interval may stay the same and the loop may stop making progress.
- Reading the position returned by `bisect_left` without checking the bound. If the index equals the length, Python raises `IndexError: list index out of range`.

## Try it

- Search for the smallest and largest values in a sorted list of eight items and write down the intervals.
- Compare the index from binary search and the index from `bisect_left` when the list contains four copies of the same number.
