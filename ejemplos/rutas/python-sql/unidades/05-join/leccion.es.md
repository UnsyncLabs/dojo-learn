<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->


# Unir tablas

## Por qué importa

Una biblioteca guarda los títulos por separado de sus préstamos. Así puede corregir un título una sola vez y seguir consultando tanto los préstamos actuales como los ejemplares que nadie ha pedido. Una unión relaciona las filas cuando preparas el informe.

## Encuentra parejas con INNER JOIN

La condición de `ON` dice qué filas son pareja. Aquí `b` y `l` son alias de tabla. El prefijo en `b.id` y `l.book_id` indica de qué tabla viene cada columna. Un libro puede aparecer varias veces si tiene varios préstamos.

```text
books           loans           resultado
id  title       id  book_id     title   loan_id
 1  Atlas       10        1     Atlas        10
 2  Poems       11        1     Atlas        11
                12        9
```

`INNER JOIN` deja fuera `Poems`, que no tiene préstamo, y el préstamo 12, que menciona un libro ausente. Las dos filas de `Atlas` representan parejas distintas. Ordena por identificador de préstamo para que el informe sea reproducible.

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

Predice antes de correr. ¿Cuántas veces aparecería `Atlas` si borraras el préstamo 11?

## Conserva las filas de la izquierda

`LEFT JOIN` conserva cada fila de la primera tabla. Cuando no encuentra pareja válida, completa las columnas de la segunda con `NULL`. Puedes buscar libros sin préstamos con `WHERE l.id IS NULL`, porque un préstamo real siempre tiene identificador.

Queremos contar préstamos abiertos e incluir todos los libros. En `ON`, el estado decide qué préstamos forman pareja. En `WHERE`, el estado se comprueba después de la unión y elimina las filas sin pareja, porque comparar `NULL` con `'open'` da un resultado desconocido. Un libro con solo préstamos cerrados también desaparece con esa segunda consulta.

Al agrupar tras la unión, `COUNT(l.id)` cuenta préstamos reales. `COUNT(*)` contaría también la fila que la unión creó para representar un libro sin préstamos abiertos.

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

Predice antes de correr. ¿Cuáles de los tres títulos aparecen en cada bloque de salida? ¿Con qué conteos?

## Sigue la relación hasta una tercera tabla

Un préstamo puede indicar en qué sucursal se registró. Une primero el libro con el préstamo y después el préstamo con la sucursal. Cada `ON` relaciona identificadores que representan la misma cosa. Si quieres conservar los libros sin préstamo y mostrar una sucursal cuando esté disponible, comprueba qué filas conserva cada unión del camino.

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

Predice antes de correr. ¿Qué título acompaña a `east`? ¿Qué pasa si conviertes solo la primera unión en `LEFT JOIN`?

## Errores típicos

- Usar `id` sin alias cuando dos tablas tienen esa columna produce `OperationalError: ambiguous column name: id`. Indica de qué tabla viene.
- Unir por nombres puede crear parejas de más si se repiten. Usa los identificadores que representan la relación.
- Una segunda unión interior puede descartar una fila conservada por la primera unión externa. Revisa el camino completo.

## Para practicar

- Muestra los libros sin préstamos del segundo ejemplo.
- Añade una sucursal y un segundo préstamo para `Atlas`. Muestra el título y la sucursal para cada préstamo.
