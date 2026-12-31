<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->


# Subqueries and named queries

## Why it matters

To find readings above average, you need the average first. One query can use the result of another within the same statement. That lets you keep the calculation separate from the final selection.

## Compare with a calculated value

A subquery is a `SELECT` inside a query. Use one in `WHERE` to compare a column against a single calculated value. An average without groups returns one row and one column, which is what the comparison needs. If no values are known, the average is `NULL` and no row exceeds it.

Decide which rows should contribute to the average. For a baseline across the whole table, the subquery can read every row. For a baseline based on valid readings, put the validity filter where you calculate the average.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE readings (id INTEGER PRIMARY KEY, value INTEGER);
    INSERT INTO readings VALUES (1, 4), (2, 6), (3, 8), (4, NULL);
''')
for row in db.execute('''
    SELECT id, value FROM readings
    WHERE value > (SELECT AVG(value) FROM readings)
    ORDER BY id
'''):
    print(*row, sep=" | ")
```

Predict before you run. Which ID appears? What changes with `>=`?

## Check whether a row exists

`EXISTS` is true if the subquery returns at least one row. The inner query can refer to an outer alias like `b.id` to look for a match for the current book. This is a correlated subquery. `SELECT 1` signals that only the presence of a row matters, even when several rows match.

To find books without a reservation, prefer `NOT EXISTS`. If a `NOT IN` subquery list contains a `NULL`, the filter returns no rows: matches give false and the remaining comparisons are unknown. The equality in this example checks for a specific match, so a reservation without an assigned book doesn't spoil the result.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE books (id INTEGER PRIMARY KEY, title TEXT);
    CREATE TABLE holds (book_id INTEGER);
    INSERT INTO books VALUES (1, 'Atlas'), (2, 'Poems');
    INSERT INTO holds VALUES (1), (NULL);
''')
for row in db.execute('''
    SELECT b.title FROM books AS b
    WHERE NOT EXISTS (SELECT 1 FROM holds AS h WHERE h.book_id = b.id)
    ORDER BY b.id
'''):
    print(*row)
```

Predict before you run. Which title appears? What would happen with `b.id NOT IN (SELECT book_id FROM holds)`?

## Use an intermediate table with FROM or WITH

A subquery in `FROM` returns a table for the outer query to read. You can group orders by zone inside and then ask the outer query for zones whose totals reach a threshold. The alias `totals` represents those summary rows.

A CTE, or common table expression, names the same result with `WITH` at the start of the statement. Its name is available for that statement and can be used in more than one place. The example performs the same calculation both ways. Window functions are another SQL topic: they calculate values over related groups while keeping individual rows.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE orders (zone TEXT, units INTEGER);
    INSERT INTO orders VALUES ('east', 3), ('east', 4), ('west', 5);
''')
for row in db.execute('''
    SELECT zone, total FROM (
        SELECT zone, SUM(units) AS total FROM orders GROUP BY zone
    ) AS totals
    WHERE total >= 6 ORDER BY zone
'''):
    print(*row, sep=" | ")
for row in db.execute('''
    WITH totals AS (
        SELECT zone, SUM(units) AS total FROM orders GROUP BY zone
    )
    SELECT zone, total FROM totals WHERE total >= 6 ORDER BY zone
'''):
    print(*row, sep=" | ")
```

Predict before you run. How many lines appear? Which other zone would appear if you lowered the threshold to five in both queries?

## Common mistakes

- An `EXISTS` with no link to the outer row gives the same answer for every row. Check the aliases on both sides of the comparison.
- A subquery used as a value should return one column and at most one row. SQLite can take the first row if the query returns several. Use a calculation with a single result.
- Use the outer query to set the report's display order.

## Try it

- Find every reading at or above the average of the positive readings.
- Change the zone example to also show how many orders contribute to each total.
