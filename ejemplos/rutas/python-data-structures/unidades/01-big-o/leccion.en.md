<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# How much work does a program do?

## Why it matters

A search that finishes quickly with ten cards can take much more work with ten thousand. Counting operations helps you predict how the work changes as the input grows and choose a structure before loading more data.

## Decide what counts as one step

Let `n` be the number of cards. Count one step each time you compare a card's code with the target. Reading the data falls outside this count. If the code occurs more than once, the search stops at the first match. Finding the first card takes one step. Finding the last one, or looking for a missing card, takes `n` steps. The **worst case** is the highest cost among inputs of a given size.

```python run
def count_checks(codes, target):
    steps = 0
    for code in codes:
        steps += 1
        if code == target:
            break
    return steps


codes = ["A", "C", "B", "D"]
print(count_checks(codes, "C"))
print(count_checks(codes, "X"))
```

Predict before you run. How many comparisons does each search make? What happens to the second total if you append a card whose code also fails to match?

## Recognize three growth rates

**Big O** describes a bound on how work grows as `n` increases. We'll use the bound that captures the growth rate in each example. Looking up the last card by index takes **O(1)**, constant work, if the list already exists. Scanning all cards takes **O(n)**, linear work. Comparing each card with every later card takes **O(n²)**, quadratic work. There are `n * (n - 1) / 2` pairs. Doubling a large input almost quadruples the number of pairs. You'll meet **O(log n)** in the search unit.

```python run
codes = ["A", "B", "C", "D"]
pairs = 0
for left in range(len(codes)):
    for right in range(left + 1, len(codes)):
        pairs += 1
print(pairs)
```

Predict before you run. How many pairs do four cards make? What total do you get with a single card?

## Choose how to check membership

In a list, `in` searches until it finds a match or reaches the end. Its worst case grows as O(n). In a set, Python uses the value's hash to locate an area where the value might be stored. A lookup typically costs O(1) on average. With many collisions, the worst case can be O(n). If you need to look up several codes in the same data, you can build the set once and reuse it. Building it also takes work, O(n) on average, and uses extra memory.

```python run
codes = ["A", "C", "A", "B"]
available = set(codes)
for query in ["B", "X", "A"]:
    print(query, query in available)
```

Predict before you run. How many of the query codes are present? Would the result change if code `A` appeared again in the original list?

## Common mistakes

- Counting a comparison only when the value matches. Every attempt took one step.
- Calling the whole program constant-time because the last access uses an index. If you build the collection first, include that stage when evaluating the entire program.
- Calling every pair of loops O(n²). Two separate scans of the same list add up to `2 * n` steps and grow linearly.

## Try it

- Compare the search counts with the target at the start, at the end, and outside the list.
- Count the pairs for 5, 10, and 20 cards and compare how much the counter increases between sizes.
