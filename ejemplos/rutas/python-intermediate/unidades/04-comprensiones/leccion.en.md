<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Comprehensions

## Why it matters

Many programs select some data and then transform each selected item. A comprehension combines those two operations and builds a new collection. For example, you can keep valid readings and express them in a different unit to compare them.

## Build a list with a filter

Read the comprehension starting at `for`: take each value from the collection. If there is an `if` at the end, keep the values that meet its condition. The expression at the front produces the item that goes into the list. As with a loop using `append`, the result preserves iteration order and can contain duplicates. Without a filter, you get one new item for every input value.

```python run
distances = [3, 0, 5, 3]
meters = [distance * 1000 for distance in distances if distance >= 3]
print(meters)
```

Predict before you run: which values pass the filter? Does the 3-kilometer marker appear once or twice?

## Build dictionaries and sets

A dictionary comprehension uses braces with a key and value expression separated by a colon. If two pairs produce the same key, the last value visited wins. A set comprehension also uses braces, with one expression for each item. The set removes duplicates and its iteration order is not guaranteed to match the input. To display the items predictably, you can use `sorted`.

```python run
counts = [("N", 2), ("E", 1), ("N", 4), ("S", 0)]
capacity = {code: count * 10 for code, count in counts if count > 0}
unique = {count for code, count in counts if count > 0}
print(capacity["N"])
print(sorted(unique))
```

Predict before you run: which value stays under `N`? How would each output change if the second record also had a count of 4?

## Ask whether any or all qualify

`any` returns true as soon as it finds a true value. `all` returns false as soon as it finds a false one. With a generator, you can pass in the results of the comparison one at a time. For an empty collection, `any` returns `False` and `all` returns `True` because there was no item that broke the condition. Use a regular loop when you need several steps per item, such as accumulating results and explaining each rejection. You can write the loop first and turn it into a comprehension if the rule reads clearly on one line.

```python run
readings = [12, 30, 17]
limit = 30
print(any(reading > limit for reading in readings))
print(all(reading <= limit for reading in readings))
```

Predict before you run: what does the program print? What changes if you replace `readings` with a list containing only 31? What about an empty list?

## Common mistakes

- The filter examines the original item in each iteration. If you compare it in meters against a limit in kilometers, you mix units.
- A repeated dictionary key replaces the earlier value. Use an accumulating loop if you need to add the values for each key.
- `all` can be true on empty input. Check that you have a reading when your rule requires at least one.

## Try it

- From several product and price pairs, build a dictionary that doubles the price only for products costing less than 5.
- Given a list of measurements, check whether any are negative and whether all fall in a range. Try the empty list too.
