<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Log analysis project

## Why it matters

A sensor can leave many readings in a text log. A report shows how many arrived, which stations recorded data, and which rows need a closer look. You will work through the stages with a sample log before putting them together in the challenges.

## Read and split each line

In the project, the first line tells you how many rows follow. With that number you can read even a blank row and tell it apart from the end of the batch. Each valid row has the form `station|reading`, with station `A`, `B`, or `C` and a nonnegative integer reading. You may trim spaces around each field. Start with good data and check that each row produces two values. In this block the sample rows are already in a list. In the challenges, the rows come from standard input.

```python run
lines = [" B | 10 ", "A|6", "B|2"]
for line in lines:
    station, text = line.split("|")
    print(station.strip(), int(text.strip()))
```

Predict before you run. Which number goes with the second reading for `B`? What whitespace is left around station `A` after trimming?

## Build objects and flag bad rows

A parsing function can check the whole row before creating an object. That leaves the list of readings ready for calculations. Use a custom exception to say that a row breaks the format. When `int()` fails, you can preserve its error as the cause. Catch the row error inside the loop and keep the row number so you can find it later. Call `append` only after parsing returns a reading. That lets you continue with the remaining rows even if an early one fails.

```python run
from dataclasses import dataclass


@dataclass
class Reading:
    station: str
    value: int


class LogRowError(Exception):
    pass


def parse_row(line):
    fields = line.split("|")
    if len(fields) != 2:
        raise LogRowError("FIELDS")
    station, text = (field.strip() for field in fields)
    try:
        value = int(text)
    except ValueError as error:
        raise LogRowError("NUMBER") from error
    if station not in {"A", "B", "C"} or value < 0:
        raise LogRowError("RANGE")
    return Reading(station, value)


readings = []
for number, line in enumerate(["B|10", "A|?", "A|6"], start=1):
    try:
        readings.append(parse_row(line))
    except LogRowError:
        print("BAD", number)
print(len(readings), readings[0].station)
```

Predict before you run. Which number identifies the bad row? How many valid readings remain, and which station produced the first one?

## Produce a stable report

Compute statistics from the objects that made it through parsing. This table adds up the readings for each station. Alphabetical order makes the result easy to compare across batches. Use f-strings to lay out the columns. The width is a minimum, and the precision controls the number of decimal places shown. For averages, you can keep a count of readings per station alongside the sum. A station has an average only when it has at least one reading, even when its sum is zero.

```python run
from dataclasses import dataclass


@dataclass
class Reading:
    station: str
    value: int


readings = [Reading("B", 10), Reading("A", 6), Reading("B", 2)]
totals = {}
for reading in readings:
    station = reading.station
    totals[station] = totals.get(station, 0) + reading.value
for station in sorted(totals):
    print(f"{station:<3}|{totals[station]:>5.1f}|")
```

Predict before you run. Which station prints first? If all the readings came from `B`, how many rows would the table have?

## Common mistakes

- Unpacking a row with three parts into two variables gives `ValueError: too many values to unpack (expected 2)`. Check the number of fields.
- If `try` surrounds the whole loop, the first error can prevent you from reading the rest of the batch. Handle the failure on the corresponding pass through the loop.
- If you count every attempt in the denominator of an average, bad rows change the result. Use only the valid objects for that station.

## Try it

- Try a batch with a blank row, a reading of zero, and a row with an extra separator. Check how many readings make it to the report.
- Make a table of maximum readings by station and run it on two batches with the same rows in different orders.
