<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Tuples and unpacking

## Why it matters

A location on a map often has two components that belong together. A tuple lets you store the pair as one value and unpack it into two names when you need to calculate with them. It also lets a function return two related results in one call.

## Group values in fixed positions

A tuple keeps its values in order and supports the same indices as a list. It is immutable: once you create one, its positions keep the values you put there. You can give the same variable a different tuple. The old tuple remains available if another name still refers to it. Use a list for a changing collection, such as a queue of pending shipments. A tuple fits values with fixed roles, such as column and row.

```python run
location = (3, 8)
original = location
location = (3, 9)
single = (3,)
print(original[1], location[1])
print(len(single))
```

Predict before you run: what value stays in the second position of the original location? How many items are in the tuple with the trailing comma?

## Give each part a name

When you unpack, the names on the left receive the values on the right in order. The number of names must match the number of values unless one name has a star. Python evaluates the whole right side first. That is why swapping works even when both names appear on both sides: Python has the two original values ready before it assigns the new ones.

```python run
first, second = (12, 7)
first, second = second, first
print(first, second)
```

Predict before you run: in what order do the numbers print? If you repeat the swap before printing, what order do you get?

## Return a pair and collect the rest

Writing two comma-separated expressions after `return` returns a tuple. The caller can keep it together or unpack it. On a route with several stops, a starred name can hold all the stops left between the first and last ones. The starred name receives a list, even if the starting collection is a tuple. With two stops, the middle section is empty.

```python run
def summarize(route):
    first, *middle, last = route
    return last - first, len(middle)

change, stops = summarize((4, 8, 6, 3))
print(change, stops)
```

Predict before you run: is the change positive or negative? How many stops does the function count when you call it with `(4, 3)`?

## Common mistakes

- `(3)` is an integer in parentheses. The comma in `(3,)` makes it a one-item tuple.
- Writing `location[0] = 6` gives `TypeError: 'tuple' object does not support item assignment`. Build a new tuple when the values change.
- Unpacking three values into two names without a star gives `ValueError: too many values to unpack (expected 2)`. Check how many values each name expects.

## Try it

- Create a tuple with the width and height of a rectangle. Unpack it and use both values to calculate the perimeter.
- Write a function that takes temperatures in time order and returns the first reading, the last reading, and how many readings came between them.
