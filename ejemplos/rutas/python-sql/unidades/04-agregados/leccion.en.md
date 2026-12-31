<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Totals and groups

## Why it matters

When reviewing readings from several sensors, a list of measurements can hide the information you need. SQL can turn thousands of rows into a summary of the whole table or one result per sensor.

## Summarize the whole table

An aggregate function combines values across rows. `SUM` adds them, `AVG` calculates their average, `MIN` keeps the smallest, and `MAX` the largest. These functions ignore `NULL`. Use `ROUND(AVG(reading), 2)` to round an average to two decimal places. Python's output here can show `12.5` or `350.0` without padding to a fixed two decimal places.

`COUNT(*)` counts every row. `COUNT(price)` counts rows with a known price, including zero. Without `GROUP BY`, an aggregate query returns one summary row: if no rows go in, `COUNT` returns 0, and `SUM`, `AVG`, `MIN`, and `MAX` return `NULL`. They also return `NULL` if the aggregated column has no known values. Python displays those results as `None`.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE offers (id INTEGER PRIMARY KEY, price INTEGER);
    INSERT INTO offers VALUES (1, 0);
    INSERT INTO offers VALUES (2, NULL);
    INSERT INTO offers VALUES (3, 25);
''')
for row in db.execute("SELECT COUNT(*), COUNT(price), SUM(price), AVG(price) FROM offers"):
    print(*row, sep=" | ")
for row in db.execute("SELECT COUNT(*), SUM(price), AVG(price) FROM offers WHERE id < 0"):
    print(*row, sep=" | ")
```

Predict before you run. Does zero count toward the average? What values appear on the second line?

## Put rows into groups

`GROUP BY sensor` gathers rows for the same sensor. Each group calculates its own aggregates and gives you one output row. If the table is empty, there are no groups and the query returns no rows.

```text
sensor  reading    group       readings    average
north         8    north       8, 10       9.0
south         2    south       2           2.0
north        10
```

Select grouping columns such as `sensor` and aggregate expressions. If you try to show one individual reading alongside the average, a group may have several candidates. SQLite allows some selections like that, but your report should say which value you want from the group, such as `MAX(reading)`. Add an order to make the grouped report stable.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE readings (sensor TEXT, reading INTEGER);
    INSERT INTO readings VALUES ('north', 8);
    INSERT INTO readings VALUES ('south', 2);
    INSERT INTO readings VALUES ('north', 10);
''')
for row in db.execute('''
    SELECT sensor, COUNT(*), ROUND(AVG(reading), 2) FROM readings
    GROUP BY sensor ORDER BY sensor
'''):
    print(*row, sep=" | ")
```

Predict before you run. How many rows appear? What count will `north` have?

## Filter before and after grouping

`WHERE` keeps rows before grouping. `HAVING` keeps groups after their aggregates have been calculated. To require at least two valid readings, first discard readings that don't qualify. Then check each group's size. A row removed by `WHERE` contributes to neither the sum nor the average.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE readings (sensor TEXT, reading INTEGER);
    INSERT INTO readings VALUES ('north', 8);
    INSERT INTO readings VALUES ('south', 2);
    INSERT INTO readings VALUES ('north', 10);
    INSERT INTO readings VALUES ('south', -1);
''')
for row in db.execute('''
    SELECT sensor, COUNT(*), SUM(reading) FROM readings
    WHERE reading >= 0
    GROUP BY sensor
    HAVING COUNT(*) >= 2
    ORDER BY sensor
'''):
    print(*row, sep=" | ")
```

Predict before you run. Which sensor is left out of the report, and what would its count be if you removed `WHERE`?

## Common mistakes

- Putting `COUNT(*) >= 2` in `WHERE` raises an error such as `OperationalError: misuse of aggregate: COUNT()`. Apply the count condition once groups exist.
- Counting all rows to find how many prices are known includes missing prices. Count the price column to exclude them.
- Dividing an integer sum by an integer count can lose the fractional part in SQLite. Use the average aggregate.

## Try it

- Show each sensor's minimum and maximum reading and sort the results by sensor code.
- Build a report that discards negative readings and keeps only groups whose sum exceeds ten.
