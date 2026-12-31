<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Índices y planes de consulta

## Por qué importa

Buscar las lecturas de un sensor entre miles de registros puede obligar a SQLite a revisar la tabla entera. Un índice conserva una estructura ordenada aparte, con referencias a las filas. A medida que crece la tabla, encontrar el comienzo de las coincidencias en el índice requiere muchos menos pasos que recorrer todas las filas.

## Compara el plan antes y después

`CREATE INDEX` necesita un nombre, la tabla y las columnas en orden. El índice del ejemplo permite localizar una zona concreta sin revisar una por una las mediciones de las demás zonas. Ejecutar la consulta con o sin el índice devuelve las mismas filas. Aquí las ordenamos por identificador en ambos casos.

`EXPLAIN QUERY PLAN` es propio de SQLite. Devuelve filas que describen cómo planea ejecutar la consulta; el último campo contiene la descripción. Si ves `USING INDEX` o `USING COVERING INDEX`, el programa de los retos imprime `INDEX`; en los demás casos imprime `SCAN`. Un índice de cobertura contiene todos los datos que necesita esa consulta. En los retos verás la etiqueta y luego las filas, sin los detalles del plan.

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

Predice antes de correr. ¿Qué etiqueta sale primero? ¿Qué filas aparecen en las dos ejecuciones?

## Filtra sobre la columna del índice

Un índice normal de `level` conoce los valores guardados de `level`. Puede encontrar una igualdad o el inicio de un rango como `level >= 8`. Si escribes `level + 2 >= 10`, SQLite tiene que calcular la expresión para comprobar cada fila en este ejemplo. Las dos condiciones seleccionan las mismas filas, pero solo la primera puede buscar el rango de forma directa.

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

Predice antes de correr. ¿Aparece la lectura de nivel 8 con ambos filtros? ¿Qué etiqueta cambia?

## Elige la primera columna

Un índice de `(zone, level)` ordena primero por zona y, dentro de cada zona, por nivel. Puede buscar una zona y, dentro de ella, un rango de niveles. Si solo conoces el nivel, las coincidencias pueden estar repartidas por muchas zonas. Mira el contraste entre las dos consultas del ejemplo.

Actualizar un valor indexado también implica actualizar el índice. Insertar y borrar filas exige mantener cada índice de la tabla, y cada uno ocupa espacio. Elige columnas según las consultas que necesitas hacer con frecuencia.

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

Predice antes de correr. ¿Qué consulta puede empezar a buscar en la zona B? ¿Cuál también encuentra filas de la zona A?

## Errores típicos

- Confiar en el orden del índice para mostrar las filas. Usa `ORDER BY` con desempate.
- Crear un índice de dos columnas en el orden en que aparecen en el informe. Pon primero la columna que necesitas para iniciar la búsqueda.
- Cambiar la condición solo para que aparezca `INDEX`. Comprueba que los resultados sigan representando lo mismo.

## Para practicar

- Compara un índice por nivel con uno por zona para una consulta que busca solo por zona.
- Busca un intervalo cerrado de niveles y comprueba qué pasa con las lecturas en ambos extremos.
