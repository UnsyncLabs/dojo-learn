<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Sets and duplicates

**Set**. A collection that keeps one copy of each value. `{2, 2, 3}` contains 2 and 3.

A list of sign-ups may include the same code several times. If you only need to know who signed up or who also appears in another activity, a set lets you work with each code once. If you also care who arrived first, you can use a set alongside a list.

## Store unique values

A set holds elements without duplicates. You can write several values inside braces, separated by commas. Use `set()` to make an empty set and `add()` to register a value. If it's already present, the number of elements stays the same. Use `in` to check whether the set contains a value and `len()` to count the elements. A set has no positions, and its iteration order doesn't represent the order of arrival.

```python run
badges = {"C", "A", "C"}
badges.add("B")
badges.add("A")
print(len(badges))
print("D" in badges)
```

Predict before you run: How many times does `"C"` count? Does either call to `add()` leave the size unchanged?

Check the example output.

```text
3
False
```

## Combine sets

**Union**. All the values that appear in at least one set. `{1, 2} | {2, 3}` gives all three values.

**Intersection**. Values that appear in both sets. `{1, 2} & {2, 3}` gives only `{2}`.

The union contains values present in either set. Use `|` to combine two attendance lists that you've already represented as sets. The intersection, written as `&`, contains only values that appear in both. Each operation produces a new set and leaves the originals available. A duplicate code still counts as a single element in either operation. Use lengths or membership checks when display order doesn't matter.

```python run
morning = {"A", "B"}
afternoon = {"B", "C"}
either = morning | afternoon
both = morning & afternoon
print(len(either))
print(len(both))
print("C" in both)
```

Predict before you run: Which code appears in both shifts? How many codes appear in at least one?

Check the example output.

```text
3
1
False
```

## Preserve arrival order

Walk through the original list and use a set to remember what you've seen. When you find a new value, add it to the set and append it to a second list. You can then check quickly whether a value has appeared before and use the second list to print in arrival order. Decide which values should count as equal before you store them. This example compares codes as written.

```python run
arrivals = ["C", "B", "C", "A", "B"]
seen = set()
unique = []
for code in arrivals:
    if code not in seen:
        seen.add(code)
        unique.append(code)
for code in unique:
    print(code)
```

Predict before you run: What will the first line be? Will there be a second line for `"C"`?

Check the example output.

```text
C
B
A
```

## Common errors

With `badges = {}`, Python creates a dictionary. Calling `badges.add("C")` then raises the error. Create the empty set with `set()`. The message looks like this.

```text
AttributeError: 'dict' object has no attribute 'add'
```

- Sets don't support indexing. `badges[0]` raises `TypeError: 'set' object is not subscriptable`.
- If you print by looping directly over a set, the order may vary between runs. Use the arrival list if order matters for the result.

## Try it

- Count how many codes appear on both reservation lists and how many appear on at least one.
- Clean up a queue with duplicate reservations. Include one that repeats right at the end.

## New words

- **Set**. A collection that keeps one copy of each value.
- **Union**. All the values that appear in at least one set.
- **Intersection**. Values that appear in both sets.
