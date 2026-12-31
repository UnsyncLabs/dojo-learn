<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->


# Designing related tables

## Why it matters

If you copy a workshop's name into every registration, a rename takes many edits. Store the name once and link the registrations to the workshop. The schema can also stop anyone from saving a registration for a workshop that was never created.

## Model a one-to-many relationship

A branch can have many lockers. Each locker belongs to one branch. In `lockers`, the foreign key `branch_id` references the ID in `branches`. Store the key on the side with many rows and join to get the name when you need it. The referenced ID must be unique in the parent table.

In these examples and in the challenges, the locked Python runs `PRAGMA foreign_keys = ON` on the SQLite connection before loading data. SQLite then checks references. `NOT NULL` makes the branch mandatory. If you allowed `NULL`, the foreign key alone would accept it as a missing relationship.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("PRAGMA foreign_keys = ON")
db.executescript('''
    CREATE TABLE branches (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
    CREATE TABLE lockers (
        id INTEGER PRIMARY KEY,
        branch_id INTEGER NOT NULL REFERENCES branches(id)
    );
    INSERT INTO branches VALUES (1, 'east'), (2, 'west');
''')
for row in [(1, 1), (2, 1), (3, 9)]:
    try:
        db.execute("INSERT INTO lockers (id, branch_id) VALUES (?, ?)", row)
        print("OK")
    except sqlite3.IntegrityError:
        print("REJECTED")
```

Predict before you run. Can the first two lockers share a branch? What happens with branch 9?

## Set boundaries on values

`NOT NULL` requires a value. `UNIQUE` prevents a known value from being repeated. `CHECK` expresses a limit, such as a capacity greater than zero. When the value is `NULL`, the comparison can be unknown, which `CHECK` allows. Add `NOT NULL` when a bounded value is required.

The challenge code tries the inserts in the stated order and prints `OK` when they succeed or `REJECTED` when a constraint blocks them. An accepted row can cause a later attempt to be rejected as a duplicate.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("PRAGMA foreign_keys = ON")
db.executescript('''
    CREATE TABLE rooms (
        code TEXT NOT NULL UNIQUE,
        capacity INTEGER NOT NULL CHECK (capacity > 0)
    );
''')
for row in [('A', 2), ('A', 3), ('B', 0), ('C', None)]:
    try:
        db.execute("INSERT INTO rooms (code, capacity) VALUES (?, ?)", row)
        print("OK")
    except sqlite3.IntegrityError:
        print("REJECTED")
```

Predict before you run. Which attempt fails due to a duplicate, and which would pass if you removed `NOT NULL` from `capacity`?

## Store pairs in a third table

A game can have several tags, and a tag can apply to several games. The linking table stores an ID from each side. A composite primary key uses the whole pair to identify the row. Each individual ID can occur again as part of a different pair.

In ordinary SQLite tables, a primary key other than `INTEGER PRIMARY KEY` can accept `NULL` if you omit `NOT NULL`. Declare it on each column of the composite key to require both ends of the relationship.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("PRAGMA foreign_keys = ON")
db.executescript('''
    CREATE TABLE games (id INTEGER PRIMARY KEY);
    CREATE TABLE tags (id INTEGER PRIMARY KEY);
    CREATE TABLE game_tags (
        game_id INTEGER NOT NULL REFERENCES games(id),
        tag_id INTEGER NOT NULL REFERENCES tags(id),
        PRIMARY KEY (game_id, tag_id)
    );
    INSERT INTO games VALUES (1), (2);
    INSERT INTO tags VALUES (7), (8);
''')
for row in [(1, 7), (1, 8), (2, 7), (1, 7), (None, 7)]:
    try:
        db.execute("INSERT INTO game_tags (game_id, tag_id) VALUES (?, ?)", row)
        print("OK")
    except sqlite3.IntegrityError:
        print("REJECTED")
```

Predict before you run. Which pairs that reuse an ID are saved? Which one repeats the complete pair?

## Common mistakes

- A reference to a missing parent row raises `IntegrityError: FOREIGN KEY constraint failed` when enforcement is enabled. Create the parent record first.
- Making each column in the pair unique blocks valid relationships with other records. Make the whole pair unique.
- A list of IDs inside one text column makes individual references hard to validate. Store one row per pair.

## Try it

- Require a name for each branch and prevent two branches from sharing a name.
- Add a priority column to the game-to-tag link. Limit its values to the integers 1 through 3 in your test data.
