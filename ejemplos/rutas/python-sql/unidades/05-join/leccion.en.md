<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->


# Joining tables

## Why it matters

A library stores titles separately from its loans. It can correct a title in one place and still report on current loans or books nobody has borrowed. A join connects the rows when you build the report.

## Match rows with INNER JOIN

The `ON` condition defines a match. Here `b` and `l` are table aliases. The prefixes in `b.id` and `l.book_id` show where each column comes from. A book can appear several times if it has several loans.

```text
books           loans           result
id  title       id  book_id     title   loan_id
 1  Atlas       10        1     Atlas        10
 2  Poems       11        1     Atlas        11
                12        9
```

The `INNER JOIN` leaves out `Poems`, which has no loan, and loan 12, which references a missing book. The two `Atlas` rows are different pairs. Sorting by loan ID makes the report reproducible.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE books (id INTEGER PRIMARY KEY, title TEXT);
    CREATE TABLE loans (id INTEGER PRIMARY KEY, book_id INTEGER);
    INSERT INTO books VALUES (1, 'Atlas'), (2, 'Poems');
    INSERT INTO loans VALUES (10, 1), (11, 1), (12, 9);
''')
for row in db.execute('''
    SELECT b.title, l.id FROM books AS b
    INNER JOIN loans AS l ON b.id = l.book_id
    ORDER BY l.id
'''):
    print(*row, sep=" | ")
```

Predict before you run. How many times would `Atlas` appear if you deleted loan 11?

## Keep the rows on the left

`LEFT JOIN` keeps every row from the first table. When it finds no qualifying match, it fills the second table's columns with `NULL`. Find books without loans using `WHERE l.id IS NULL`, since every real loan has an ID.

Suppose the report needs a count of open loans for every book. In `ON`, the status controls which loans qualify as matches. In `WHERE`, the status is checked after the join and removes unmatched rows, because comparing `NULL` with `'open'` gives an unknown result. A book with only closed loans also disappears from the second query.

After grouping the joined rows, `COUNT(l.id)` counts actual loans. `COUNT(*)` would also count the row the join made to represent a book without open loans.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE books (id INTEGER PRIMARY KEY, title TEXT);
    CREATE TABLE loans (id INTEGER PRIMARY KEY, book_id INTEGER, status TEXT);
    INSERT INTO books VALUES (1, 'Atlas'), (2, 'Poems'), (3, 'Maps');
    INSERT INTO loans VALUES (10, 1, 'open'), (11, 2, 'closed');
''')
for row in db.execute('''
    SELECT b.title, COUNT(l.id) FROM books AS b
    LEFT JOIN loans AS l ON b.id = l.book_id AND l.status = 'open'
    GROUP BY b.id, b.title ORDER BY b.id
'''):
    print(*row, sep=" | ")
print()
for row in db.execute('''
    SELECT b.title, COUNT(l.id) FROM books AS b
    LEFT JOIN loans AS l ON b.id = l.book_id
    WHERE l.status = 'open'
    GROUP BY b.id, b.title ORDER BY b.id
'''):
    print(*row, sep=" | ")
```

Predict before you run. Which of the three titles appear in each block of output? What are their counts?

## Follow the relationship to a third table

A loan can record which branch handled it. Join the book to the loan, then the loan to the branch. Each `ON` matches IDs that refer to the same thing. If you want to keep books without loans and show a branch when available, check which rows each join along the way keeps.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE books (id INTEGER PRIMARY KEY, title TEXT);
    CREATE TABLE loans (id INTEGER PRIMARY KEY, book_id INTEGER, branch_id INTEGER);
    CREATE TABLE branches (id INTEGER PRIMARY KEY, name TEXT);
    INSERT INTO books VALUES (1, 'Atlas'), (2, 'Poems');
    INSERT INTO loans VALUES (10, 1, 4);
    INSERT INTO branches VALUES (4, 'east');
''')
for row in db.execute('''
    SELECT b.title, r.name FROM books AS b
    INNER JOIN loans AS l ON b.id = l.book_id
    INNER JOIN branches AS r ON l.branch_id = r.id
    ORDER BY l.id
'''):
    print(*row, sep=" | ")
```

Predict before you run. Which title appears alongside `east`? What happens if you change just the first join to `LEFT JOIN`?

## Common mistakes

- Using `id` without an alias when two tables have that column raises `OperationalError: ambiguous column name: id`. Qualify the column.
- Joining by name can create extra pairs when names repeat. Use the IDs that represent the relationship.
- A second inner join can discard a row kept by the first outer join. Check the full path.

## Try it

- Show the books without loans in the second example.
- Add a branch and a second loan for `Atlas`. Show the title and branch for each loan.
