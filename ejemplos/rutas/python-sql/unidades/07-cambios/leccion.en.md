<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->


# Changing data

## Why it matters

An inventory changes when supplies arrive, a quantity needs correcting, or an entry is retired. A statement can change many rows at once. Check which rows it will reach before running it.

## Add several rows

`INSERT INTO` adds rows. Write the destination columns, then one group of values per row after `VALUES`. Each group follows the order of the named columns. Separate the groups with commas to load several rows in one statement.

A primary key identifies a row. An ordinary `INSERT` raises a uniqueness error when the ID already exists. In the challenges, the locked program prepares the inventory and then displays the rows by ID. Check the original entries as well to confirm they are still present.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE stock (id INTEGER PRIMARY KEY, item TEXT, units INTEGER);
    INSERT INTO stock VALUES (1, 'tape', 3);
    INSERT INTO stock (id, item, units)
    VALUES (5, 'clip', 12), (3, 'folder', 2);
''')
for row in db.execute("SELECT id, item, units FROM stock ORDER BY id"):
    print(*row, sep=" | ")
```

Predict before you run. Which entry appears second, and how many units does it have?

## Preview the filter before changing rows

`UPDATE` assigns new values with `SET`, and the calculation can use the old value. `DELETE` removes entire rows. Both statements accept `WHERE`. Without that filter, `UPDATE` changes every row and `DELETE` empties the table.

Start with a `SELECT` using the same `WHERE`. Look at the IDs and current values. After checking shelf A in this example, we add two units to each of its entries and then remove the zero-stock entries on shelf B. The program prints `rowcount` after each change to show how many rows that execution affected.

```text
before                   after UPDATE
id  shelf  units         id  shelf  units
 1  A          3          1  A          5
 2  B          0          2  B          0
 3  B          4          3  B          4
```

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE stock (id INTEGER PRIMARY KEY, shelf TEXT, units INTEGER);
    INSERT INTO stock VALUES (1, 'A', 3), (2, 'B', 0), (3, 'B', 4);
''')
for row in db.execute("SELECT id, units FROM stock WHERE shelf = 'A' ORDER BY id"):
    print(*row, sep=" | ")
print(db.execute("UPDATE stock SET units = units + 2 WHERE shelf = 'A'").rowcount)
print(db.execute("DELETE FROM stock WHERE shelf = 'B' AND units = 0").rowcount)
for row in db.execute("SELECT id, shelf, units FROM stock ORDER BY id"):
    print(*row, sep=" | ")
```

Predict before you run. Which ID does the preview show? Which IDs remain at the end?

## Insert or resolve a conflict

SQLite and PostgreSQL support `ON CONFLICT ... DO UPDATE`. Choose the unique key where you expect a conflict. A new row is inserted. When a row already has that key, the `DO UPDATE` action runs. This is commonly called an *upsert*.

`excluded.units` is the quantity you tried to insert. `stock.units` is the stored quantity. Here we record two deliveries and add the received amount when an entry already exists. When a challenge asks for several statements, the locked code runs them with `executescript` and checks the final state.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE stock (id INTEGER PRIMARY KEY, units INTEGER);
    INSERT INTO stock VALUES (1, 9), (2, 1);
    INSERT INTO stock (id, units) VALUES (1, 4), (3, 2)
    ON CONFLICT (id) DO UPDATE SET units = stock.units + excluded.units;
''')
for row in db.execute("SELECT id, units FROM stock ORDER BY id"):
    print(*row, sep=" | ")
```

Predict before you run. Which entry changes, which is new, and which keeps its original quantity?

## Common mistakes

- Leaving out `WHERE` affects the whole table. Copy the filter you checked with `SELECT`.
- Using `OR` when both conditions must hold can delete entries that meet just one condition.
- Assigning only the `excluded` value replaces the old quantity. Use both quantities when adding a delivery.

## Try it

- Before removing the empty entries on shelf B, display their IDs in order.
- Change the last example so each delivery updates the quantity only when the incoming amount exceeds the stored one.
