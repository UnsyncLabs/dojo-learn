<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Sorting, pages, and missing data

## Why it matters

A price report might help someone find the most expensive products or browse a catalog two items at a time. Give it an order that holds as rows change. Decide, too, how to handle prices that have yet to be recorded.

## Choose an order and a tie-breaker

`ORDER BY` sorts the rows a query returns. The default is ascending, which you can write as `ASC`. Use `DESC` to go from highest to lowest. With multiple sort columns, SQL only looks at the second when rows tie on the first. Each direction applies to the column immediately before it.

A unique identifier makes a good final sort key when there can still be ties. You can sort by `id` even when you only select the name and price. The order in which you inserted rows does not establish their order in the result.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price INTEGER);
    INSERT INTO products VALUES (7, 'folder', 200);
    INSERT INTO products VALUES (3, 'tape', 200);
    INSERT INTO products VALUES (2, 'clip', 50);
''')
for row in db.execute("SELECT name, price FROM products ORDER BY price DESC, id"):
    print(*row, sep=" | ")
```

Predict before you run. Which of the two products priced at 200 comes first? What changes with `id DESC`?

## Take a page of results

After sorting, `LIMIT` caps the row count and `OFFSET` says how many rows to skip from the beginning. Asking for two rows after skipping two gives you page two at a page size of two. If too few rows remain, you only get the available rows. `LIMIT` is the syntax we use in SQLite; standard SQL offers `FETCH FIRST` to limit rows.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT);
    INSERT INTO products VALUES (6, 'folder');
    INSERT INTO products VALUES (2, 'clip');
    INSERT INTO products VALUES (4, 'tape');
''')
for row in db.execute("SELECT name FROM products ORDER BY id LIMIT 2 OFFSET 2"):
    print(*row)
```

Predict before you run. How many rows remain after skipping two? Which name appears?

## Remove duplicates from the result

`SELECT DISTINCT` returns one copy of each combination of selected columns. If you request only the price, two products with that amount yield one row. If you also request the name, two products with the same price can appear on separate rows. Sort the list of amounts by the selected price.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price INTEGER);
    INSERT INTO products VALUES (1, 'tape', 200);
    INSERT INTO products VALUES (2, 'folder', 200);
    INSERT INTO products VALUES (3, 'clip', 50);
''')
for row in db.execute("SELECT DISTINCT price FROM products ORDER BY price"):
    print(*row)
```

Predict before you run. How many rows appear? How many would appear if you selected both price and name?

## Look for missing values

`NULL` marks an absent value. `price = NULL` produces an unknown result, so `WHERE` keeps none of those rows. `price <> 5` also skips rows whose price is `NULL`, because the inequality remains unknown. Use `IS NULL` to find missing values and `IS NOT NULL` to keep known ones.

`COALESCE` returns the first argument with a value. Here it displays `-1` when the price is missing. If you print a `NULL` without substituting a value, Python displays `None`. SQLite sorts `NULL` values first in ascending order by default; other databases differ. Use `NULLS FIRST` or `NULLS LAST` to request an explicit position. The example sorts by original price even though it displays a fallback.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE offers (id INTEGER PRIMARY KEY, name TEXT, price INTEGER);
    INSERT INTO offers VALUES (1, 'tape', NULL);
    INSERT INTO offers VALUES (2, 'clip', 0);
''')
for row in db.execute('''
    SELECT name, price, COALESCE(price, -1) FROM offers
    ORDER BY price ASC NULLS LAST, id
'''):
    print(*row, sep=" | ")
```

Predict before you run. What appears in the two price columns for each row? Which row comes last?

## Common mistakes

- `DESC` only affects the sort key immediately before it. Set each key's direction as needed.
- `OFFSET` counts skipped rows. For the second page of three rows, skip three rows.
- Sorting by a `COALESCE` replacement makes the fallback compete with actual prices. Sort by the original column when missing prices need their own position.

## Try it

- Show the three lowest recorded prices without listing any amount twice.
- Prepare a page of two products with missing prices last, and display missing prices as `None`.
