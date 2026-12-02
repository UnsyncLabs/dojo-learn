<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Dictionaries and counting

If you know a locker code and want to find its capacity, a dictionary lets you look it up by code. You can also use a dictionary to tally a vote, even when you discover the available choices as ballots arrive.

## Store and look up by key

In a dictionary, each key maps to a value. Within the braces, a colon separates each key from its value and commas separate the entries. Start with `{}` to make an empty dictionary. To look up a value, put its key in square brackets. Assign a value using the same notation to create an entry for a new key or replace the value of an existing one. When you use `in` on a dictionary, Python looks among the keys.

```python run
capacity = {"S": 4, "L": 9}
capacity["L"] = 10
capacity["M"] = 6
print(capacity["L"])
print(6 in capacity)
```

Predict before running. What value does the key `"L"` hold now? Will the search find 6 as a key?

## Accumulate with get()

`get()` takes a key and lets you supply a fallback for a missing key. That's handy for counting, because the first occurrence starts from zero. Add one to the value you looked up and store the result under the same key to build up the tally. A call to `get()` leaves the dictionary as it was. The assignment is what saves the new count.

```python run
counts = {}
for vote in ["B", "A", "B", "C"]:
    previous = counts.get(vote, 0)
    counts[vote] = previous + 1
print(counts["B"])
print(counts.get("D", 0))
print(len(counts))
```

Predict before running. What does the lookup for `"D"` return? Does that key count toward the dictionary's length?

## Loop over keys and values together

Looping directly over a dictionary with `for` gives you its keys. With `items()`, you get key-value pairs, so you can assign each pair to two names in the loop header. The pairs appear in the order you first added their keys. Updating a value keeps its key in the same position. Loop over the pairs to produce a line for each entry or to add up a figure for a report.

```python run
stock = {"C": 4, "A": 2}
stock["C"] = 5
stock["B"] = 1
total = 0
for code, quantity in stock.items():
    print(code, quantity, sep="=")
    total = total + quantity
print(total)
```

Predict before running. Which code is printed first? How much does that code contribute to the total?

## Common mistakes

- Looking up `capacity["XL"]` raises `KeyError: 'XL'` if the key is missing.
- With no second argument to `get()`, a missing key returns `None`. Use zero to start a count.
- Assigning 1 every time you see a key discards earlier occurrences. Test with the same key twice.

## Try it

- Count ballots and display the tally for a choice that received no votes.
- Loop over codes for several materials and display only the ones whose quantities exceed a threshold.
