<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Tables and first queries

## Why it matters

A CSV gives you rows to read, but your program has to interpret each field and enforce rules such as keeping identifiers unique. A database can enforce rules as data goes in and lets you ask for the rows and columns you need using a language called SQL. Here you'll practice with SQLite and the kinds of data that go into a small catalog.

## Create a table

A table holds data about one kind of thing. Each row of `products` represents a product, and each column has a name and declared type. Use `INTEGER` for whole numbers, `TEXT` for text, and `REAL` for measurements that may have a fractional part. Store prices as whole cents to work with exact amounts.

An `id` column distinguishes two rows even when they have the same name. Declare the primary key with `PRIMARY KEY`. In SQLite, if you declare it exactly as `INTEGER PRIMARY KEY`, you can omit that column on insert and SQLite will choose an integer for the new row.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price INTEGER);
    INSERT INTO products (name, price) VALUES ('tape', 150);
''')
print(*db.execute("SELECT * FROM products ORDER BY id").fetchone(), sep=" | ")
```

Predict before you run. Which identifier will SQLite assign to the first row? How many columns will appear?

## Insert a row

`INSERT INTO` adds data to a table that already exists. Name the columns you want to fill, then put the values in that same order after `VALUES`. The list can use a different order from the table as long as each value matches its intended column. Put SQL text in single quotes and write numbers without quotes.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE readings (id INTEGER PRIMARY KEY, sensor TEXT, reading REAL);
    INSERT INTO readings (reading, sensor, id) VALUES (2.75, 'north', 7);
''')
print(*db.execute("SELECT * FROM readings ORDER BY id").fetchone(), sep=" | ")
```

Predict before you run. Which column appears first? Where will the measurement appear?

## Choose which columns to see

`SELECT *` returns every column in schema order. To display fewer fields or rearrange them, list the column names in the order you want, separated by commas. After `FROM`, name the table that supplies those rows.

In the challenges, Python opens a temporary in-memory database, prepares or loads the rows described in the prompt, and runs your SQL. Type between the triple quotes. You can leave the rest of the Python for unit 11. Printed columns are separated by ` | `. For queries that can return multiple rows, the locked `ORDER BY id` puts smaller identifiers first. When that line is already there, leave out the semicolon before it.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price INTEGER);
    INSERT INTO products VALUES (8, 'folder', 275);
    INSERT INTO products VALUES (3, 'clip', 25);
''')
for row in db.execute("SELECT price, name FROM products ORDER BY id"):
    print(*row, sep=" | ")
```

Predict before you run. What's the full first line? Does the identifier appear in any output column?

## Common mistakes

- Double quotes can make a string look like a column identifier. Write `'clip'` for the text value.
- Reusing an identifier in the same table raises `IntegrityError: UNIQUE constraint failed: products.id` in the catalog example.
- Leaving out the comma between two selected columns can make the second name act as an alias. Check how many columns your query returns.

## Try it

- Create a table holding the code and height of each library shelf. Add one row with a fractional height.
- Use the catalog from the last example to display the name before the price while keeping the products in the same order.
