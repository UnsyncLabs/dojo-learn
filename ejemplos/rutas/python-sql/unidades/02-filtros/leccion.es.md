<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Filtros y expresiones

## Por qué importa

Un catálogo puede tener más filas de las que quieres mirar. Con una condición puedes pedir solo lo que sirve para un informe y calcular el precio de varias unidades sin cambiar lo guardado en la tabla.

## Elige filas con WHERE

En `WHERE` describes qué debe ser cierto para conservar una fila. Usa `=` para igualdad, `<>` para desigualdad y `<`, `<=`, `>` o `>=` para comparar magnitudes. Aquí el precio es un entero en centavos, así que se compara con un número. Cuando compares texto, escribe el valor entre comillas simples.

En los retos de esta unidad, la línea bloqueada `ORDER BY id` muestra las filas por identificador ascendente, igual que antes. Termina tu parte de la consulta sin punto y coma para que el orden siga siendo parte de la misma consulta.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price INTEGER);
    INSERT INTO products VALUES (1, 'clip', 100);
    INSERT INTO products VALUES (2, 'tape', 200);
''')
for row in db.execute("SELECT name FROM products WHERE price <= 200 ORDER BY id"):
    print(*row)
```

Predice antes de correr. ¿Pasa la fila que cuesta justo 200? ¿Qué cambia con `<`?

## Junta condiciones

`AND` exige que se cumplan las dos condiciones. `OR` acepta cualquiera de las dos, incluso ambas. `NOT` invierte una condición. SQL evalúa `NOT` antes que `AND`, y `AND` antes que `OR`. Usa paréntesis para agrupar las alternativas cuando un límite se aplica a todas. Mira cómo cambia esta oferta al quitar los paréntesis.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price INTEGER);
    INSERT INTO products VALUES (1, 'clip', 250);
    INSERT INTO products VALUES (2, 'tape', 150);
''')
for query in (
    "SELECT name FROM products WHERE (name = 'clip' OR name = 'tape') AND price <= 200 ORDER BY id",
    "SELECT name FROM products WHERE name = 'clip' OR name = 'tape' AND price <= 200 ORDER BY id",
):
    print(", ".join(row[0] for row in db.execute(query)))
```

Predice antes de correr. ¿En qué línea aparece `clip` aunque cueste 250?

## Listas, intervalos y patrones

`IN` compara un valor con una lista de alternativas. `BETWEEN` incluye los dos extremos del intervalo. Usa `LIKE` para buscar un patrón de texto. En el patrón, `%` representa cero o más caracteres y `_` representa un carácter. SQLite, con su configuración habitual, no distingue mayúsculas y minúsculas ASCII al usar `LIKE`. En los retos recibirás texto en minúsculas cuando uses patrones.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE books (id INTEGER PRIMARY KEY, title TEXT, copies INTEGER);
    INSERT INTO books VALUES (1, 'atlas', 2);
    INSERT INTO books VALUES (2, 'almanac', 5);
    INSERT INTO books VALUES (3, 'map', 2);
''')
for row in db.execute('''
    SELECT title FROM books
    WHERE title IN ('atlas', 'almanac') AND copies BETWEEN 2 AND 4
    AND title LIKE 'a%'
    ORDER BY id
'''):
    print(*row)
```

Predice antes de correr. ¿Qué título supera los tres filtros? ¿Por qué `almanac` queda fuera?

## Calcula una columna

En la lista de `SELECT` puedes poner una expresión. `AS` le asigna un nombre al resultado, aquí `pair_price`. El precio guardado sigue siendo unitario. Escribe el filtro con las columnas originales de la tabla: al leer la consulta, primero decides qué filas necesitas y luego calculas qué quieres mostrar de ellas.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price INTEGER);
    INSERT INTO products VALUES (1, 'clip', 120);
    INSERT INTO products VALUES (2, 'folder', 275);
''')
for row in db.execute('''
    SELECT name, price * 2 AS pair_price FROM products
    WHERE NOT (price >= 200) ORDER BY id
'''):
    print(*row, sep=" | ")
```

Predice antes de correr. ¿Qué precio se compara con 200? ¿Qué importe se imprime?

## Errores típicos

- Un `OR` sin agrupar puede dejar pasar filas que incumplen un límite. Prueba un producto de cada nombre por encima del tope.
- `BETWEEN` incluye los extremos. Si necesitas un intervalo abierto, usa dos comparaciones estrictas.
- `LIKE '%a%'` encuentra una `a` en cualquier parte. Comprueba la posición del comodín si buscas un prefijo.

## Para practicar

- Busca títulos que empiezan por una letra concreta y tienen exactamente cinco caracteres.
- Elige dos clases de producto, aplica un único tope de precio y muestra cuánto costarían cuatro unidades.
