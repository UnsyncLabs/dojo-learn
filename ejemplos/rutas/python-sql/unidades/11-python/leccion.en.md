<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# SQLite from Python

## Why it matters

Until now, you wrote SQL inside a prepared program. Now you can read the data, decide when to execute a query, and use its results in your own code. The same interface works for a temporary database and one you want to reopen tomorrow.

## Connect and pass values

`sqlite3.connect(":memory:")` creates a database that lasts as long as the connection. If you pass a path such as `inventory.db`, SQLite opens that file or creates it if needed. Send a statement with `execute`. Put a `?` in place of each variable value, then pass a tuple with values in the same order. For a single value, include the trailing comma in the tuple.

To apply a statement to many rows, pass the statement once to `executemany` along with a sequence of tuples. For named parameters, write `:name` in SQL and pass a dictionary with keys that omit the colon. A parameter stands for a value. Table and column names are part of the SQL and can't be passed as parameters.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE bins (id INTEGER PRIMARY KEY, zone TEXT, units INTEGER)")
db.executemany("INSERT INTO bins VALUES (?, ?, ?)", [(3, "A", 2), (1, "B", 8), (2, "A", 7)])
query = "SELECT id, units FROM bins WHERE zone = :zone AND units >= :minimum ORDER BY id"
for row in db.execute(query, {"zone": "A", "minimum": 5}):
    print(*row, sep=" | ")
db.close()
```

Predict before you run. Which row matches both the zone and the minimum?

## Keep text separate from the query

The first query below is unsafe. It puts text into a `SELECT` using an f-string, with made-up data held in memory. An apostrophe in an ordinary value such as `worker's apron` changes how the statement is interpreted. When someone uses this mixing of data and SQL to change the query, it's called SQL injection. With a parameter, SQLite gets the value separately and treats the apostrophe as part of the text. Bind values even when they look harmless.

`fetchone()` returns the next row, or `None` if there are no more rows. By default each row is a tuple. Set `db.row_factory` to `sqlite3.Row` before querying to also look up fields by column name, including aliases you create with `AS`.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.row_factory = sqlite3.Row
db.execute("CREATE TABLE gear (name TEXT PRIMARY KEY, units INTEGER)")
name = "worker's apron"
db.execute("INSERT INTO gear VALUES (?, ?)", (name, 4))
try:
    db.execute(f"SELECT units FROM gear WHERE name = '{name}'").fetchone()
except sqlite3.OperationalError:
    print("ERROR")
row = db.execute("SELECT units FROM gear WHERE name = ?", (name,)).fetchone()
print(row["units"] if row is not None else "MISSING")
db.close()
```

Predict before you run. Which query fetches the apron? What would the second query print if the name didn't exist?

## Group changes with `with`

With the default connection settings used here, Python opens a transaction when you execute a write such as `INSERT`. On leaving `with db:`, it commits if the block finished normally and rolls back if an exception escaped. Catch the error outside the block so the context manager sees it. A connection with `isolation_level = None`, as in the previous unit, needs an explicit `BEGIN` to group writes.

`with db:` manages the transaction and leaves the connection open. Call `db.close()` when you're done reading or writing.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE trays (code TEXT PRIMARY KEY)")
with db:
    db.execute("INSERT INTO trays VALUES (?)", ("A",))
try:
    with db:
        db.executemany("INSERT INTO trays VALUES (?)", [("B",), ("A",)])
except sqlite3.IntegrityError:
    print("REJECTED")
for (code,) in db.execute("SELECT code FROM trays ORDER BY code"):
    print(code)
db.close()
```

Predict before you run. Which rows remain after the duplicate code insertion? Why can you query them after the block?

## Common mistakes

- Passing `(value)` as the second argument. Write `(value,)` to make a one-element tuple.
- Accessing the result from `fetchone()` before checking whether it is `None`.
- Catching the error inside `with db:` and continuing to the end of the block. The context manager may commit earlier changes.

## Try it

- Look up two item names with the same statement and show which lookup found nothing.
- Save the first example in a new file, close it, and open a second connection to query the rows.
