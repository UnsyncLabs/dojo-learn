<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Orden, páginas y datos faltantes

## Por qué importa

Un informe de precios puede servir para buscar los productos más caros o para recorrer un catálogo de dos en dos. Dale un orden que se mantenga si cambian las filas. Decide además qué significan los precios que todavía no se han registrado.

## Elige el orden y el desempate

`ORDER BY` organiza las filas que devuelve una consulta. El orden es ascendente por defecto; puedes indicarlo con `ASC`. Usa `DESC` para ir de mayor a menor. Si añades varias columnas de ordenación, SQL solo consulta la segunda cuando hay empate en la primera. Cada dirección se aplica a la columna que la precede.

Un identificador único es un buen último criterio cuando aún puede haber empates. Incluso puedes ordenar por `id` al seleccionar únicamente el nombre y el precio. El orden con que insertaste las filas no establece el orden del resultado.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price INTEGER);
    INSERT INTO products VALUES (7, 'folder', 200);
    INSERT INTO products VALUES (3, 'tape', 200);
    INSERT INTO products VALUES (2, 'clip', 50);
''')
for row in db.execute("SELECT name, price FROM products ORDER BY price DESC, id"):
    print(*row, sep=" | ")
```

Predice antes de correr. ¿Cuál de los dos productos de 200 aparece primero? ¿Qué cambiaría con `id DESC`?

## Toma una página de resultados

Después de ordenar, `LIMIT` pone un máximo de filas y `OFFSET` indica cuántas saltar desde el comienzo. Si pides dos filas después de saltar dos, obtienes la segunda página de tamaño dos. Si ya no quedan suficientes filas, recibes solo las disponibles. `LIMIT` es la sintaxis que usamos en SQLite; el SQL estándar ofrece `FETCH FIRST` para limitar filas.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT);
    INSERT INTO products VALUES (6, 'folder');
    INSERT INTO products VALUES (2, 'clip');
    INSERT INTO products VALUES (4, 'tape');
''')
for row in db.execute("SELECT name FROM products ORDER BY id LIMIT 2 OFFSET 2"):
    print(*row)
```

Predice antes de correr. ¿Cuántas filas quedan después de saltar dos? ¿Qué nombre sale?

## Quita duplicados del resultado

`SELECT DISTINCT` devuelve una sola copia de cada combinación de columnas seleccionadas. Si solo pides el precio, dos productos con el mismo importe producen una sola fila. Si pides también el nombre, dos productos con el mismo precio pueden salir en filas distintas. Ordena la lista de importes por el precio seleccionado.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price INTEGER);
    INSERT INTO products VALUES (1, 'tape', 200);
    INSERT INTO products VALUES (2, 'folder', 200);
    INSERT INTO products VALUES (3, 'clip', 50);
''')
for row in db.execute("SELECT DISTINCT price FROM products ORDER BY price"):
    print(*row)
```

Predice antes de correr. ¿Cuántas filas salen? ¿Cuántas saldrían si seleccionaras precio y nombre?

## Busca valores que faltan

`NULL` señala un dato ausente. `price = NULL` produce un resultado desconocido, así que `WHERE` no conserva ninguna de esas filas. `price <> 5` tampoco conserva filas cuyo precio es `NULL`: la desigualdad también queda sin determinar. Usa `IS NULL` para buscar datos que faltan y `IS NOT NULL` para quedarte con los conocidos.

`COALESCE` devuelve el primer argumento que tiene valor. Aquí sirve para mostrar `-1` si no conoces el precio. Si imprimes un `NULL` sin sustituirlo, Python muestra `None`. En SQLite los `NULL` salen primero en orden ascendente por defecto; otras bases tienen reglas distintas. Usa `NULLS FIRST` o `NULLS LAST` para pedir una posición explícita. El ejemplo ordena por el precio original aunque muestra el valor alternativo.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE offers (id INTEGER PRIMARY KEY, name TEXT, price INTEGER);
    INSERT INTO offers VALUES (1, 'tape', NULL);
    INSERT INTO offers VALUES (2, 'clip', 0);
''')
for row in db.execute('''
    SELECT name, price, COALESCE(price, -1) FROM offers
    ORDER BY price ASC NULLS LAST, id
'''):
    print(*row, sep=" | ")
```

Predice antes de correr. ¿Qué sale en las dos columnas de precio de cada fila? ¿Qué fila aparece al final?

## Errores típicos

- `DESC` solo afecta al criterio que lo precede. Especifica la dirección de cada criterio según lo necesites.
- `OFFSET` cuenta filas que saltas, no páginas. Una segunda página de tres filas requiere saltar tres.
- Si ordenas por el precio sustituido con `COALESCE`, el valor alternativo compite con los precios reales. Ordena por la columna original cuando quieras tratar los ausentes aparte.

## Para practicar

- Muestra los tres precios registrados más bajos sin repetir importes.
- Prepara una página de dos productos, con precios ausentes al final, y muestra los ausentes como `None`.
