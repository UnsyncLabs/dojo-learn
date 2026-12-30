<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Sorting

## Why it matters

Sorting readings makes it possible to search by halves. Sorting cards by priority can have another requirement: if two tie, you may want to keep the one that arrived first ahead of the other. Two algorithms can produce the same order of priorities while doing different amounts of work.

## Insert into a sorted portion

**Insertion sort** starts with the first item as the sorted portion. Save the next item and walk left through the sorted portion. Shift each strictly greater value one place to the right. When you stop, put the saved item in the gap. In this example, a comparison is each test between a previous value and the saved value. Include the test that stops the shifts based on the value, and leave out the index bounds check. A move is each shift to the right, excluding the final write of the saved item.

```python run
values = [4, 2, 2, 1]
for index in range(1, len(values)):
    item = values[index]
    slot = index
    comparisons = 0
    moves = 0
    while slot > 0:
        comparisons += 1
        if values[slot - 1] <= item:
            break
        values[slot] = values[slot - 1]
        moves += 1
        slot -= 1
    values[slot] = item
    print(values, comparisons, moves)
```

Predict before you run. How many comparisons and moves does the last insertion make? Does the second copy of 2 shift the first?

## Split and merge two halves

**Merge sort** splits the list in half until the lists have zero or one item. Those lists are already sorted. To put two sorted halves together, compare their first remaining items, copy the smaller one into the result, and advance in its half. When one half runs out, copy the rest of the other. Do this as each pair of calls returns.

```python run
def merge(left, right):
    result = []
    first = 0
    second = 0
    while first < len(left) and second < len(right):
        if left[first] <= right[second]:
            result.append(left[first])
            first += 1
        else:
            result.append(right[second])
            second += 1
    result.extend(left[first:])
    result.extend(right[second:])
    return result


def merge_sort(values):
    if len(values) <= 1:
        return values
    middle = len(values) // 2
    return merge(merge_sort(values[:middle]), merge_sort(values[middle:]))


print(merge_sort([6, 2, 4, 1]))
```

Predict before you run. In the final merge, which sorted halves come in? Which half supplies the first value? Which value is copied once one half runs out?

Insertion sort can scan almost the entire sorted portion for each item. If the data is already sorted, each insertion stops at the first check. Merge sort visits O(n) items in total at each level of splitting and has O(log n) levels. This implementation builds its results in extra lists.

| Sorting n items | Best case | Worst case | Extra space |
| --- | --- | --- | --- |
| Insertion sort | O(n) | O(n²) | O(1) |
| Merge sort as shown here | O(n log n) | O(n log n) | O(n) |

## Keep arrival order when items tie

A **stable** sort keeps items with the same key in their original order. In insertion sort, shift only strictly greater values. In merge sort, take from the left half first on a tie because those items arrived earlier. In a Python program, use `sorted` to get a new sorted list. You can pass it a `key` function that extracts the value to sort by. Both `sorted` and `list.sort` are stable.

```python run
def priority(card):
    return card[1]


cards = [("B", 2), ("C", 1), ("A", 2)]
print(sorted(cards, key=priority))
print(cards)
```

Predict before you run. Which card with priority 2 comes first? What order do the cards have in the original list?

## Common mistakes

- Overwriting the value you want to insert before saving it. A shift can erase your only copy.
- Forgetting to copy what is left in the half that still has values. The result loses items.
- Using a card's code to break a tie when you were asked to keep arrival order.

## Try it

- Count insertion sort moves on the same list in ascending and descending order.
- Draw the final merge of two halves with labeled ties and check which label comes out first.
