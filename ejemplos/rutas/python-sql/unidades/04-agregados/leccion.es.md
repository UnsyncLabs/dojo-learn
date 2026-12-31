<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Totales y grupos

## Por qué importa

Cuando revisas las lecturas de varios sensores, una lista de medidas puede ocultar lo que te interesa. SQL puede reducir miles de filas a un resumen de toda la tabla o a un resultado por sensor.

## Resume toda la tabla

Una función de agregado combina los valores de varias filas. `SUM` suma, `AVG` calcula el promedio, `MIN` conserva el menor y `MAX` el mayor. Estas funciones ignoran `NULL`. Para redondear un promedio a dos decimales, usa `ROUND(AVG(reading), 2)`. Aquí la impresión en Python puede mostrar `12.5` o `350.0`: no rellena la salida a dos decimales fijos.

`COUNT(*)` cuenta todas las filas. `COUNT(price)` cuenta cuántas tienen un precio conocido, incluido cero. Sin `GROUP BY`, una consulta de agregados devuelve una sola fila de resumen: si no entran filas, `COUNT` da 0 y `SUM`, `AVG`, `MIN` y `MAX` dan `NULL`. También dan `NULL` si no hay ningún valor conocido en la columna agregada. Python muestra esos resultados como `None`.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE offers (id INTEGER PRIMARY KEY, price INTEGER);
    INSERT INTO offers VALUES (1, 0);
    INSERT INTO offers VALUES (2, NULL);
    INSERT INTO offers VALUES (3, 25);
''')
for row in db.execute("SELECT COUNT(*), COUNT(price), SUM(price), AVG(price) FROM offers"):
    print(*row, sep=" | ")
for row in db.execute("SELECT COUNT(*), SUM(price), AVG(price) FROM offers WHERE id < 0"):
    print(*row, sep=" | ")
```

Predice antes de correr. ¿El cero cuenta en el promedio? ¿Qué valores salen en la segunda línea?

## Junta filas en grupos

`GROUP BY sensor` reúne las filas del mismo sensor. Cada grupo calcula sus propios agregados y da una fila de salida. Si la tabla está vacía, no hay grupos y la consulta no devuelve filas.

```text
sensor  reading    grupo       lectura     promedio
north         8    north       8, 10       9.0
south         2    south       2           2.0
north        10
```

Selecciona columnas agrupadas, como `sensor`, y expresiones de agregado. Si intentas mostrar una lectura individual junto al promedio, puede haber varias candidatas en un grupo. SQLite permite algunas selecciones así, pero el informe debe decir qué valor del grupo quieres, por ejemplo `MAX(reading)`. Añade un orden para que el resumen por grupos sea estable.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE readings (sensor TEXT, reading INTEGER);
    INSERT INTO readings VALUES ('north', 8);
    INSERT INTO readings VALUES ('south', 2);
    INSERT INTO readings VALUES ('north', 10);
''')
for row in db.execute('''
    SELECT sensor, COUNT(*), ROUND(AVG(reading), 2) FROM readings
    GROUP BY sensor ORDER BY sensor
'''):
    print(*row, sep=" | ")
```

Predice antes de correr. ¿Cuántas filas salen? ¿Cuál será el conteo de `north`?

## Filtra antes y después de agrupar

`WHERE` conserva filas antes de agrupar. `HAVING` conserva grupos después de calcular sus agregados. Para pedir al menos dos lecturas válidas, primero retira las lecturas que no cuentan. Después comprueba el tamaño de cada grupo. Si quitas una fila desde `WHERE`, esa fila tampoco contribuye a la suma ni al promedio.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE readings (sensor TEXT, reading INTEGER);
    INSERT INTO readings VALUES ('north', 8);
    INSERT INTO readings VALUES ('south', 2);
    INSERT INTO readings VALUES ('north', 10);
    INSERT INTO readings VALUES ('south', -1);
''')
for row in db.execute('''
    SELECT sensor, COUNT(*), SUM(reading) FROM readings
    WHERE reading >= 0
    GROUP BY sensor
    HAVING COUNT(*) >= 2
    ORDER BY sensor
'''):
    print(*row, sep=" | ")
```

Predice antes de correr. ¿Qué sensor queda fuera del informe y cuál sería su conteo si quitaras `WHERE`?

## Errores típicos

- Colocar `COUNT(*) >= 2` en `WHERE` produce un error como `OperationalError: misuse of aggregate: COUNT()`. Usa la condición de conteo cuando ya existan grupos.
- Contar todas las filas para saber cuántos precios se conocen incluye también los precios ausentes. Cuenta la columna de precio para excluirlos.
- Dividir una suma entera por un conteo entero puede perder la parte decimal en SQLite. Usa el agregado de promedio.

## Para practicar

- Muestra la lectura mínima y máxima de cada sensor y ordena los resultados por su código.
- Prepara un informe que descarte las lecturas negativas y conserve solo los grupos cuya suma supera diez.
