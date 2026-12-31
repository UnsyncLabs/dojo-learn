<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Tablas y primeras consultas

## Por qué importa

Un CSV te da filas para leer, pero el programa tiene que interpretar cada campo y comprobar reglas como que no se repitan identificadores. Una base de datos puede aplicar reglas al guardar los datos y deja que pidas las filas y columnas que necesitas con un lenguaje llamado SQL. Aquí practicarás con SQLite y los mismos tipos de datos que usarías en un catálogo pequeño.

## Crea una tabla

Una tabla reúne datos sobre una clase de cosas. Cada fila de `products` representa un producto; cada columna tiene un nombre y un tipo declarado. Usa `INTEGER` para enteros, `TEXT` para texto y `REAL` para medidas que pueden tener decimales. Guarda los precios en centavos enteros para trabajar con importes exactos.

Pon una columna `id` para distinguir dos filas aunque tengan el mismo nombre. La declaración `PRIMARY KEY` identifica la clave primaria. En SQLite, si la declaras exactamente como `INTEGER PRIMARY KEY`, puedes omitir esa columna al insertar y SQLite elige un entero para la nueva fila.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price INTEGER);
    INSERT INTO products (name, price) VALUES ('tape', 150);
''')
print(*db.execute("SELECT * FROM products ORDER BY id").fetchone(), sep=" | ")
```

Predice antes de correr. ¿Qué identificador asignará SQLite a la primera fila? ¿Cuántas columnas saldrán?

## Inserta una fila

`INSERT INTO` añade datos a una tabla que ya existe. Nombra las columnas que vas a llenar y coloca los valores en el mismo orden después de `VALUES`. Puedes usar un orden distinto al de la tabla si cada valor se corresponde con la columna correcta. Pon el texto entre comillas simples en SQL y escribe los números sin comillas.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE readings (id INTEGER PRIMARY KEY, sensor TEXT, reading REAL);
    INSERT INTO readings (reading, sensor, id) VALUES (2.75, 'north', 7);
''')
print(*db.execute("SELECT * FROM readings ORDER BY id").fetchone(), sep=" | ")
```

Predice antes de correr. ¿Qué columna se muestra primero? ¿Dónde aparecerá la medida?

## Elige qué columnas ver

`SELECT *` devuelve todas las columnas en el orden del esquema. Para mostrar menos datos o cambiar su orden, indica los nombres que quieres ver, en el orden de salida, separados por comas. Después de `FROM` va la tabla que proporciona esas filas.

En los retos, el Python abre una base temporal en memoria, prepara o carga las filas que indica el enunciado y ejecuta tu SQL. Escribe entre las comillas triples. Puedes dejar el resto del Python para la unidad 11. La impresión separa las columnas con ` | `. Cuando toca consultar varias filas, `ORDER BY id` ya viene bloqueado para que los identificadores menores salgan primero. Si esa línea ya está ahí, escribe la consulta sin punto y coma antes de ella.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price INTEGER);
    INSERT INTO products VALUES (8, 'folder', 275);
    INSERT INTO products VALUES (3, 'clip', 25);
''')
for row in db.execute("SELECT price, name FROM products ORDER BY id"):
    print(*row, sep=" | ")
```

Predice antes de correr. ¿Cuál es la primera línea completa? ¿Aparece el identificador en alguna columna?

## Errores típicos

- Citar una cadena con comillas dobles puede confundirte con un identificador de columna. Escribe `'clip'` para el texto.
- Repetir un identificador en la misma tabla provoca `IntegrityError: UNIQUE constraint failed: products.id` en el ejemplo del catálogo.
- Omitir la coma entre dos columnas de una consulta puede hacer que la segunda se lea como un alias. Comprueba cuántas columnas devuelve tu consulta.

## Para practicar

- Crea una tabla para guardar el código y la altura de cada estante de una biblioteca. Añade una fila con una altura decimal.
- Usa el catálogo del último ejemplo para mostrar el nombre antes del precio, con los productos en el mismo orden.
