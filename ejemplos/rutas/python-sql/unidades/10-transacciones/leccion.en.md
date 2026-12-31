<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Transactions

## Why it matters

When you move boxes between warehouses, one row loses boxes and another gains them. If the second change fails and the first sticks, the total is wrong. A transaction lets you save all changes in the operation together or return to the previous state.

## Compare the same failure with and without a transaction

Each warehouse can hold ten boxes here. Warehouse 1 has five, and warehouse 2 has nine. We try to move three boxes from the first to the second. The subtraction works, but the destination would end up with twelve, so a `CHECK` constraint blocks the second change.

We set `db.isolation_level = None` so the SQLite driver doesn't open transactions on its own. Outside an explicit transaction, each successful statement commits separately. After `BEGIN`, changes are pending. If a statement fails this `CHECK`, SQLite undoes that statement and keeps earlier changes in the transaction pending. The error handler issues `ROLLBACK` to undo them. If a batch run with `executescript` fails in the challenges, the program uses `execute` to recover within the transaction that is still open.

```text
                       warehouse 1  warehouse 2
before                           5            9
failure without BEGIN            2            9
failure with ROLLBACK             5            9
```

```python run
import sqlite3

for use_transaction in (False, True):
    db = sqlite3.connect(":memory:")
    db.isolation_level = None
    db.executescript("""
        CREATE TABLE stock (id INTEGER PRIMARY KEY, units INTEGER CHECK (units BETWEEN 0 AND 10));
        INSERT INTO stock VALUES (1, 5), (2, 9);
    """)
    if use_transaction:
        db.execute("BEGIN")
    try:
        db.execute("UPDATE stock SET units = units - 3 WHERE id = 1")
        db.execute("UPDATE stock SET units = units + 3 WHERE id = 2")
    except sqlite3.IntegrityError:
        if use_transaction:
            db.execute("ROLLBACK")
    else:
        if use_transaction:
            db.execute("COMMIT")
    for row in db.execute("SELECT id, units FROM stock ORDER BY id"):
        print(*row, sep=" | ")
    db.close()
```

Predict before you run. Which attempt preserves the total of fourteen boxes?

## Commit after the last change

Put `BEGIN` before you touch the first row. Make all the changes for the operation, then use `COMMIT` once they have all succeeded. Between changes, you can query the provisional state from the same connection. That query doesn't commit anything.

This example moves boxes between two lockers. Check both results just before the commit. In the challenges, the locked Python displays the final state by ID. You can check the source, the destination, and any rows that were supposed to stay the same.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.isolation_level = None
db.executescript("""
    CREATE TABLE lockers (id INTEGER PRIMARY KEY, boxes INTEGER);
    INSERT INTO lockers VALUES (1, 8), (2, 0);
""")
db.execute("BEGIN")
db.execute("UPDATE lockers SET boxes = boxes - 2 WHERE id = 1")
db.execute("UPDATE lockers SET boxes = boxes + 2 WHERE id = 2")
query = "SELECT id, boxes FROM lockers ORDER BY id"
for row in db.execute(query):
    print(*row, sep=" | ")
db.execute("COMMIT")
for row in db.execute(query):
    print(*row, sep=" | ")
```

Predict before you run. Which quantities will the query inside the transaction show? What about the one after it?

## Undo a valid change too

A SQLite error is one reason to roll back. You can also cancel a valid operation based on a rule in your program. Suppose you reserve batches for a fair and need to leave a minimum quantity for the next shift. The quantity can stay positive and still be too low. Check the provisional state, make the decision, and finish with `ROLLBACK` if the rule fails.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.isolation_level = None
db.executescript("""
    CREATE TABLE batches (id INTEGER PRIMARY KEY, available INTEGER);
    INSERT INTO batches VALUES (1, 6);
""")
db.execute("BEGIN")
db.execute("UPDATE batches SET available = available - 4 WHERE id = 1")
query = "SELECT available FROM batches WHERE id = 1"
for (available,) in db.execute(query):
    print(available)
    if available < 3:
        db.execute("ROLLBACK")
    else:
        db.execute("COMMIT")
for (available,) in db.execute(query):
    print(available)
```

Predict before you run. Which two quantities does the program print? What would happen if the minimum reserve dropped to two?

## Common mistakes

- Committing before the last change. A later `ROLLBACK` can't recover work that's already committed.
- Assuming an error always closes the transaction. Earlier changes are still pending after the `CHECK` failure in the example.
- Opening the transaction after the first `UPDATE`. That change falls outside the group.

## Try it

- Reduce the transfer in the first example to one box and compare the results.
- Add a third locker and try an operation that changes two destinations in the same group.
