<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Store database project

## Why it matters

A store needs to know what it sells, how many units are in stock, and how much it earned in a period. In this project you'll load a small database, query its sales, and change two tables as part of one operation. Give each part a clear job so you can verify it separately.

## Design the schema and load in order

`customers` and `products` describe customers and products. A row in `sales` refers to one customer and one product and records the quantity, date, and unit price charged. A sale keeps its price even when the catalog price changes. Use integer cents so your totals are exact. The stock figures in the challenges already describe current inventory. Loading historical sales doesn't subtract from it again.

Enable foreign keys before loading your data and start with the referenced tables. This example applies that idea to readers and loans. In the challenges you'll write the loader. Read each block's count, split the fields on commas, and pass the values as parameters. Test a block with zero rows too.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("PRAGMA foreign_keys = ON")
db.executescript("""
    CREATE TABLE readers (id INTEGER PRIMARY KEY);
    CREATE TABLE loans (
        id INTEGER PRIMARY KEY,
        reader_id INTEGER NOT NULL REFERENCES readers(id)
    );
""")
with db:
    db.execute("INSERT INTO readers VALUES (?)", (4,))
    db.execute("INSERT INTO loans VALUES (?, ?)", (7, 4))
print(*db.execute("SELECT id, reader_id FROM loans WHERE id = ?", (7,)).fetchone(), sep=" | ")
db.close()
```

Predict before you run. What would happen if you tried to save the loan before creating the reader?

## Decide which rows belong in the report

The catalog price is for a new sale. To summarize past sales, multiply the quantity on each sale by the price recorded on that row. Decide what to summarize and group by its ID. To select a month, compare `YYYY-MM-DD` dates as text, including the first day and excluding the first day of the next month.

When a report needs to include records with no activity in the period, decide which rows to keep first. The workshops below track attendance by day. Consider the difference between choosing attendance dates in the join and filtering after the join. For a report with several sections, give each section its own ordering and an ID tie breaker.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
    CREATE TABLE workshops (id INTEGER PRIMARY KEY, code TEXT);
    CREATE TABLE visits (id INTEGER PRIMARY KEY, workshop_id INTEGER, day TEXT);
    INSERT INTO workshops VALUES (1, 'wood'), (2, 'metal');
    INSERT INTO visits VALUES (9, 1, '2026-04-10'), (10, 2, '2026-04-11');
""")
for row in db.execute("""
    SELECT w.code, v.id
    FROM workshops AS w
    LEFT JOIN visits AS v ON v.workshop_id = w.id AND v.day = ?
    ORDER BY w.id, v.id
""", ("2026-04-10",)):
    print(*row, sep=" | ")
db.close()
```

Predict before you run. Which workshop appears with `None`, and why?

## Keep related writes together

Recording a sale and reducing stock are two changes in a single operation. Think about what to check before writing: whether the references exist, whether there's enough stock, and whether you can use the sale ID. Keep the checks and writes within the transaction. Decide whether to save the changes at the end.

This example performs a different operation, renaming two locations in one attempt. The second write violates a uniqueness constraint. Check the final state of both rows to see whether recovery worked.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
    CREATE TABLE locations (id INTEGER PRIMARY KEY, code TEXT UNIQUE);
    INSERT INTO locations VALUES (1, 'A'), (2, 'B');
""")
try:
    with db:
        db.execute("UPDATE locations SET code = ? WHERE id = ?", ("C", 1))
        db.execute("UPDATE locations SET code = ? WHERE id = ?", ("C", 2))
except sqlite3.IntegrityError:
    print("REJECTED")
for row in db.execute("SELECT id, code FROM locations ORDER BY id"):
    print(*row, sep=" | ")
db.close()
```

Predict before you run. Does the first change survive when the second one fails?

## Common mistakes

- Calculating past revenue with today's catalog price. Use the price on the sale row.
- Filtering after an outer join and losing unmatched rows. Decide where the date condition belongs.
- Checking only the report total. Test an empty month, date boundaries, and ties.
- Changing inventory during a historical import. The stock value in the input is already current.

## Try it

- Add returns and decide which changes would need to commit together.
- Try a database file, close it, and check which data survives.
- Export a summary to CSV with headers and a fixed row order.
- Choose a frequent query and compare its plan with and without an index.
