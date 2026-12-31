<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Indexes and query plans

## Why it matters

Finding one sensor's readings among thousands of records can make SQLite check the entire table. An index keeps a separate, ordered structure with references to rows. As the table grows, finding the start of the matches in the index takes far fewer steps than scanning every row.

## Compare the plan before and after

`CREATE INDEX` needs a name, the table, and the columns in order. The index below lets SQLite locate one zone without checking readings from the other zones one by one. Running the query with or without the index returns the same rows. We sort them by ID both times.

`EXPLAIN QUERY PLAN` is specific to SQLite. It returns rows describing how SQLite plans to execute a query, with the description in the last field. If it contains `USING INDEX` or `USING COVERING INDEX`, the challenge program prints `INDEX`. Otherwise it prints `SCAN`. A covering index holds all the data that a query needs. In the challenges, you'll see the label followed by the result rows, without the plan details.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
    CREATE TABLE readings (id INTEGER PRIMARY KEY, zone TEXT, level INTEGER);
    INSERT INTO readings VALUES (3, 'A', 9), (1, 'B', 4), (2, 'A', 8);
""")
query = "SELECT id, level FROM readings WHERE zone = 'A' ORDER BY id"
for setup in ("", "CREATE INDEX readings_zone ON readings (zone)"):
    db.executescript(setup)
    details = [row[-1] for row in db.execute("EXPLAIN QUERY PLAN " + query)]
    print("INDEX" if any("USING INDEX" in d or "USING COVERING INDEX" in d for d in details) else "SCAN")
    for row in db.execute(query):
        print(*row, sep=" | ")
```

Predict before you run. Which label appears first? Which rows appear in both runs?

## Filter on the indexed column

An ordinary index on `level` knows the stored values of `level`. It can find an exact match or the start of a range such as `level >= 8`. With `level + 2 >= 10`, SQLite has to calculate the expression for each row in this example. The two conditions select the same rows, but only the first can look up the range directly.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
    CREATE TABLE readings (id INTEGER PRIMARY KEY, level INTEGER);
    INSERT INTO readings VALUES (1, 7), (2, 8), (3, 12);
    CREATE INDEX readings_level ON readings (level);
""")
queries = (
    "SELECT id FROM readings WHERE level >= 8 ORDER BY id",
    "SELECT id FROM readings WHERE level + 2 >= 10 ORDER BY id",
)
for query in queries:
    details = [row[-1] for row in db.execute("EXPLAIN QUERY PLAN " + query)]
    print("INDEX" if any("USING INDEX" in d or "USING COVERING INDEX" in d for d in details) else "SCAN")
    for (reading_id,) in db.execute(query):
        print(reading_id)
```

Predict before you run. Does the reading at level 8 appear with both filters? Which label changes?

## Choose the first column

An index on `(zone, level)` sorts by zone first and by level within each zone. It can look up a zone and then find a range of levels within it. With only a level, the matches can be scattered across many zones. Compare the two queries in the example.

Updating an indexed value also means updating the index. Inserting and deleting rows requires maintaining every index on the table, and each consumes space. Choose your columns based on the queries you need to run often.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
    CREATE TABLE readings (id INTEGER PRIMARY KEY, zone TEXT, level INTEGER, note TEXT);
    INSERT INTO readings VALUES (1, 'A', 9, 'dry'), (2, 'B', 5, 'wet'), (3, 'B', 9, 'dry');
    CREATE INDEX readings_zone_level ON readings (zone, level);
""")
queries = (
    "SELECT id, note FROM readings WHERE zone = 'B' AND level >= 8 ORDER BY id",
    "SELECT id, note FROM readings WHERE level >= 8 ORDER BY id",
)
for query in queries:
    details = [row[-1] for row in db.execute("EXPLAIN QUERY PLAN " + query)]
    print("INDEX" if any("USING INDEX" in d or "USING COVERING INDEX" in d for d in details) else "SCAN")
    for row in db.execute(query):
        print(*row, sep=" | ")
```

Predict before you run. Which query can start its search in zone B? Which one also finds rows in zone A?

## Common mistakes

- Relying on index order for display. Use `ORDER BY` with a tie breaker.
- Ordering a two-column index to match the columns in the report. Put the column that starts the search first.
- Changing the condition just to get `INDEX`. Check that the results still mean the same thing.

## Try it

- Compare an index on level with an index on zone for a query that looks up only the zone.
- Search for a closed range of levels and check what happens to the readings at both endpoints.
