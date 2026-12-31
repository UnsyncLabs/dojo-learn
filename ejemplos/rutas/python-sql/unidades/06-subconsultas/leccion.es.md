<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->


# Subconsultas y consultas con nombre

## Por qué importa

Para encontrar lecturas por encima del promedio, primero necesitas el promedio. Una consulta puede usar el resultado de otra en la misma sentencia. Puedes separar así el cálculo de referencia de la selección final.

## Compara con un valor calculado

Una subconsulta es un `SELECT` dentro de una consulta. Puedes ponerla en `WHERE` para comparar una columna con un único valor calculado. El promedio sin grupos devuelve una fila y una columna, justo el formato que necesita la comparación. Si no hay valores conocidos, el promedio es `NULL` y ninguna fila supera ese resultado.

Piensa qué filas deben contribuir al promedio. Si quieres una referencia de toda la tabla, la subconsulta puede leerla entera. Si la referencia usa solo lecturas válidas, ese filtro tiene que aparecer donde calculas el promedio.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE readings (id INTEGER PRIMARY KEY, value INTEGER);
    INSERT INTO readings VALUES (1, 4), (2, 6), (3, 8), (4, NULL);
''')
for row in db.execute('''
    SELECT id, value FROM readings
    WHERE value > (SELECT AVG(value) FROM readings)
    ORDER BY id
'''):
    print(*row, sep=" | ")
```

Predice antes de correr. ¿Qué identificador sale? ¿Qué cambiaría con `>=`?

## Comprueba si hay una fila con EXISTS

`EXISTS` es verdadero si la subconsulta devuelve al menos una fila. La consulta interior puede usar un alias de la exterior, como `b.id`, para buscar una pareja del libro actual. Eso se llama subconsulta correlacionada. `SELECT 1` indica que solo importa si hay alguna fila, incluso si hay varias coincidencias.

Para encontrar libros sin reserva, usa `NOT EXISTS`. Si la lista de un `NOT IN` contiene un `NULL`, no devuelve filas con ese filtro: las coincidencias dan falso y las demás comparaciones quedan desconocidas. La igualdad del ejemplo busca una pareja concreta, así que una reserva sin libro asignado no estropea el resultado.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE books (id INTEGER PRIMARY KEY, title TEXT);
    CREATE TABLE holds (book_id INTEGER);
    INSERT INTO books VALUES (1, 'Atlas'), (2, 'Poems');
    INSERT INTO holds VALUES (1), (NULL);
''')
for row in db.execute('''
    SELECT b.title FROM books AS b
    WHERE NOT EXISTS (SELECT 1 FROM holds AS h WHERE h.book_id = b.id)
    ORDER BY b.id
'''):
    print(*row)
```

Predice antes de correr. ¿Qué título sale? ¿Qué pasaría con `b.id NOT IN (SELECT book_id FROM holds)`?

## Usa una tabla intermedia con FROM o WITH

Una subconsulta en `FROM` devuelve una tabla para la consulta exterior. Puedes agrupar pedidos por zona dentro y preguntar fuera por las zonas cuyos totales alcanzan cierto mínimo. El alias `totals` representa esas filas resumidas.

Una CTE, o expresión de tabla común, le da nombre al mismo resultado con `WITH` al comienzo de la sentencia. El nombre existe para esa sentencia y puede aparecer en más de una parte. El ejemplo hace el mismo cálculo de las dos formas. Las funciones de ventana son otro tema de SQL: permiten calcular valores sobre grupos relacionados conservando las filas individuales.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE orders (zone TEXT, units INTEGER);
    INSERT INTO orders VALUES ('east', 3), ('east', 4), ('west', 5);
''')
for row in db.execute('''
    SELECT zone, total FROM (
        SELECT zone, SUM(units) AS total FROM orders GROUP BY zone
    ) AS totals
    WHERE total >= 6 ORDER BY zone
'''):
    print(*row, sep=" | ")
for row in db.execute('''
    WITH totals AS (
        SELECT zone, SUM(units) AS total FROM orders GROUP BY zone
    )
    SELECT zone, total FROM totals WHERE total >= 6 ORDER BY zone
'''):
    print(*row, sep=" | ")
```

Predice antes de correr. ¿Cuántas líneas salen? ¿Qué zona saldría también si bajaras el mínimo a cinco en ambas consultas?

## Errores típicos

- Un `EXISTS` sin vínculo con la fila exterior da la misma respuesta para todas las filas. Comprueba los alias a ambos lados de la comparación.
- Una subconsulta usada como valor debe producir una sola columna y como mucho una fila. SQLite puede tomar la primera fila si la consulta devuelve varias. Usa un cálculo que dé un resultado único.
- El orden que importa para mostrar el informe es el de la consulta exterior.

## Para practicar

- Busca todas las lecturas que igualan o superan el promedio de las lecturas positivas.
- Cambia el ejemplo de zonas para devolver también cuántos pedidos componen cada total.
