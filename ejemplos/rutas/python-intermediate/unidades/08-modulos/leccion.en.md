<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Standard library modules

## Why it matters

Python ships with tools for calculations, dates, and grouping data. Import the right module and you can focus your code on the rules of the problem. You can use the same import syntax to split your own functions across files.

## Import a module or a name

With `import math`, you get the module name and call a function such as `math.ceil`. With `from math import floor`, you get the name `floor` directly. The module prefix makes it easy to see where a function comes from. `ceil` rounds up to the nearest integer and `floor` rounds down. When counting vehicles with fixed capacity, a fraction of a vehicle means you need another whole one.

```python run
import math
from math import floor

print(math.ceil(17 / 6))
print(floor(17 / 6))
print(math.ceil(-2.4), floor(-2.4))
```

Predict before you run: How many vehicles do you need for 17 items if each holds 6? Which function gives the more negative integer for `-2.4`?

## Move a date by days

In the `datetime` module, `date` represents a calendar date and `timedelta` represents a duration. Use `date.fromisoformat()` to read a date such as `2024-02-28`. Add a duration to the date and Python handles month and year boundaries. `isoformat()` returns a string with the year, month, and day. Taking the starting date from the data gives a repeatable result on any day.

```python run
from datetime import date, timedelta

start = date.fromisoformat("2024-02-28")
for days in (0, 1, 2, -1):
    updated = start + timedelta(days=days)
    print(updated.isoformat())
```

Predict before you run: What date do you get after one day? What about two days? What does a negative duration mean in this example?

## Count or group with collections

`Counter` counts how often each item occurs. A `defaultdict` calls the function you supplied when you look up a missing key with square brackets. With `list`, it creates an empty list for each new group so you can append to it. Use the counter for frequencies and the grouping dictionary to keep each group's data. Items within a group keep the order you added them in.

```python run
from collections import Counter, defaultdict

records = [("A", 4), ("B", 7), ("A", 3)]
counts = Counter(code for code, score in records)
scores = defaultdict(list)
for code, score in records:
    scores[code].append(score)
print(counts["A"], scores["A"])
```

Predict before you run: How many records does `A` have, and what values does its list hold? What would change if the first record were repeated?

## Keep the startup code in the main file

Each Python file can act as a module. If a program grows, put reusable functions in a file such as `report_tools.py` and use `from report_tools import summarize` in another file in the same folder. Keep input and report printing inside `main()`. Python sets `__name__` to `__main__` in the file run directly. When imported, the name identifies the module. The condition below lets another file use the functions without being asked for input on import.

```python run
def summarize(values):
    return sum(values)


def main():
    print(summarize([2, 7, 3]))


if __name__ == "__main__":
    main()
```

Predict before you run: What appears when you run the example? If you save and import the code from another file, does `main()` get called?

## Common mistakes

- If you only wrote `import math`, calling `ceil(2.4)` raises `NameError: name 'ceil' is not defined`. Look up the function on the module.
- Pass `days=` when building a duration in days. The keyword argument makes the unit clear at the call site.
- `defaultdict(list())` passes a list and raises `TypeError: first argument must be callable or None`. Pass the function that can create a fresh list.

## Try it

- Find how many boxes you need for a quantity that fills several boxes exactly, then try with one extra item.
- Group song lengths by playlist and print the total number of minutes in each playlist.
