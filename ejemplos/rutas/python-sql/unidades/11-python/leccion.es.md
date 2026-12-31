<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# SQLite desde Python

## Por qué importa

Hasta aquí escribiste SQL dentro de un programa preparado. Ahora puedes leer los datos, decidir cuándo ejecutar una consulta y usar el resultado en tu propio código. La misma interfaz sirve para una base temporal y para una que quieras abrir de nuevo mañana.

## Conecta y pasa valores

`sqlite3.connect(":memory:")` crea una base que dura lo que dure la conexión. Si pasas una ruta como `inventory.db`, SQLite abre ese archivo o lo crea si no existe. Envía la sentencia con `execute`. Sustituye cada valor variable por `?` y pasa una tupla con los datos en ese orden. Si solo pasas un valor, escribe la coma final de la tupla.

Para aplicar una misma sentencia a muchas filas, `executemany` recibe la sentencia una vez y una secuencia de tuplas. Con parámetros con nombre, escribe `:nombre` en SQL y entrega un diccionario cuyas claves no tienen los dos puntos. Un parámetro representa un valor. Los nombres de tablas y columnas forman parte del SQL y no se pueden pasar como parámetros.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE bins (id INTEGER PRIMARY KEY, zone TEXT, units INTEGER)")
db.executemany("INSERT INTO bins VALUES (?, ?, ?)", [(3, "A", 2), (1, "B", 8), (2, "A", 7)])
query = "SELECT id, units FROM bins WHERE zone = :zone AND units >= :minimum ORDER BY id"
for row in db.execute(query, {"zone": "A", "minimum": 5}):
    print(*row, sep=" | ")
db.close()
```

Predice antes de correr. ¿Qué fila coincide con la zona y el mínimo?

## Separa el texto de la consulta

La primera consulta del ejemplo es insegura. Incluye texto mediante una f-string en un `SELECT` sobre estos datos inventados en memoria. Una comilla de un dato normal, como en `worker's apron`, cambia cómo se interpreta la sentencia. Cuando alguien aprovecha esta mezcla para cambiar la consulta, hablamos de inyección SQL. Con un parámetro SQLite recibe el valor por separado y trata la comilla como parte del texto. Usa parámetros también para los valores que parezcan benignos.

`fetchone()` entrega la siguiente fila, o `None` si no queda ninguna. Por defecto, cada fila es una tupla. Si asignas `sqlite3.Row` a `db.row_factory` antes de consultar, también puedes acceder por nombre de columna, incluido un alias que formes con `AS`.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.row_factory = sqlite3.Row
db.execute("CREATE TABLE gear (name TEXT PRIMARY KEY, units INTEGER)")
name = "worker's apron"
db.execute("INSERT INTO gear VALUES (?, ?)", (name, 4))
try:
    db.execute(f"SELECT units FROM gear WHERE name = '{name}'").fetchone()
except sqlite3.OperationalError:
    print("ERROR")
row = db.execute("SELECT units FROM gear WHERE name = ?", (name,)).fetchone()
print(row["units"] if row is not None else "MISSING")
db.close()
```

Predice antes de correr. ¿Cuál de las consultas recupera el delantal? ¿Qué imprimiría la segunda si el nombre no existiera?

## Agrupa los cambios con `with`

Con la configuración normal de la conexión que usamos aquí, Python abre una transacción al ejecutar una escritura como `INSERT`. Al salir de `with db:`, confirma si el bloque terminó bien y deshace si salió con una excepción. Captura el error fuera del bloque para que la excepción llegue al gestor. Una conexión con `isolation_level = None`, como en la unidad anterior, requiere un `BEGIN` explícito para agrupar las escrituras.

`with db:` gestiona la transacción y deja abierta la conexión. Usa `db.close()` cuando hayas terminado de leer o escribir.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE trays (code TEXT PRIMARY KEY)")
with db:
    db.execute("INSERT INTO trays VALUES (?)", ("A",))
try:
    with db:
        db.executemany("INSERT INTO trays VALUES (?)", [("B",), ("A",)])
except sqlite3.IntegrityError:
    print("REJECTED")
for (code,) in db.execute("SELECT code FROM trays ORDER BY code"):
    print(code)
db.close()
```

Predice antes de correr. ¿Qué filas quedan después de intentar insertar el código repetido? ¿Por qué puedes consultarlas después del bloque?

## Errores típicos

- Pasar `(value)` como segundo argumento. Usar `(value,)` crea la tupla de un elemento.
- Acceder al resultado de `fetchone()` antes de comprobar si es `None`.
- Capturar el error dentro de `with db:` y seguir hasta el final del bloque. El gestor puede confirmar los cambios previos.

## Para practicar

- Busca dos nombres de artículos con la misma sentencia y muestra qué búsqueda no encontró nada.
- Guarda el primer ejemplo en un archivo nuevo, ciérralo y abre otra conexión para consultar las filas.
