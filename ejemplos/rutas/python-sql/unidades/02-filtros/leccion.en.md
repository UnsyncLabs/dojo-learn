<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Filters and expressions

## Why it matters

A catalog can have more rows than you want to look through. A condition lets you request just the rows relevant to a report and calculate the price of several units while keeping the stored price intact.

## Pick rows with WHERE

Use `WHERE` to describe what must be true for a row to qualify. Use `=` for equality, `<>` for inequality, and `<`, `<=`, `>`, or `>=` for comparisons. The price here is an integer in cents, so compare it to a number. For text comparisons, put the value in single quotes.

In this unit's challenges, the locked `ORDER BY id` still displays rows by ascending identifier. Leave out the semicolon at the end of your part so the ordering stays part of the same query.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price INTEGER);
    INSERT INTO products VALUES (1, 'clip', 100);
    INSERT INTO products VALUES (2, 'tape', 200);
''')
for row in db.execute("SELECT name FROM products WHERE price <= 200 ORDER BY id"):
    print(*row)
```

Predict before you run. Does the row priced at exactly 200 qualify? What changes with `<`?

## Combine conditions

`AND` requires both conditions. `OR` accepts either condition, including when both are true. `NOT` reverses a condition. SQL applies `NOT` before `AND`, and `AND` before `OR`. Put alternatives in parentheses when a limit applies to all of them. Notice what happens to this offer when the parentheses go away.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price INTEGER);
    INSERT INTO products VALUES (1, 'clip', 250);
    INSERT INTO products VALUES (2, 'tape', 150);
''')
for query in (
    "SELECT name FROM products WHERE (name = 'clip' OR name = 'tape') AND price <= 200 ORDER BY id",
    "SELECT name FROM products WHERE name = 'clip' OR name = 'tape' AND price <= 200 ORDER BY id",
):
    print(", ".join(row[0] for row in db.execute(query)))
```

Predict before you run. Which line includes `clip` even though it costs 250?

## Match lists, ranges, and patterns

`IN` matches a value against a list of alternatives. `BETWEEN` includes both ends of a range. Use `LIKE` to match a text pattern. In a pattern, `%` represents zero or more characters and `_` represents exactly one character. By default SQLite's `LIKE` is case-insensitive for ASCII letters. Challenges that use patterns give you lowercase input.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE books (id INTEGER PRIMARY KEY, title TEXT, copies INTEGER);
    INSERT INTO books VALUES (1, 'atlas', 2);
    INSERT INTO books VALUES (2, 'almanac', 5);
    INSERT INTO books VALUES (3, 'map', 2);
''')
for row in db.execute('''
    SELECT title FROM books
    WHERE title IN ('atlas', 'almanac') AND copies BETWEEN 2 AND 4
    AND title LIKE 'a%'
    ORDER BY id
'''):
    print(*row)
```

Predict before you run. Which title passes all three filters? Why is `almanac` left out?

## Calculate a column

You can put an expression in the `SELECT` list. `AS` names the result, here `pair_price`. The stored value is still the unit price. Write the filter using the table's original columns: when reading the query, first decide which rows you need and then work out what you want to display from them.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price INTEGER);
    INSERT INTO products VALUES (1, 'clip', 120);
    INSERT INTO products VALUES (2, 'folder', 275);
''')
for row in db.execute('''
    SELECT name, price * 2 AS pair_price FROM products
    WHERE NOT (price >= 200) ORDER BY id
'''):
    print(*row, sep=" | ")
```

Predict before you run. Which price is compared with 200? What amount is printed?

## Common mistakes

- An ungrouped `OR` can admit rows that exceed a limit. Try one product of each name above the cap.
- `BETWEEN` includes both endpoints. Use two strict comparisons when you need an open interval.
- `LIKE '%a%'` matches an `a` anywhere. Check the wildcard's position when matching a prefix.

## Try it

- Find titles that start with a particular letter and are exactly five characters long.
- Pick two kinds of products, apply one price cap to both, and show what four units would cost.
