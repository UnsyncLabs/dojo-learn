<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->


# Diseñar tablas relacionadas

## Por qué importa

Si copias el nombre de un taller en cada inscripción, tendrás que editar muchas filas cuando cambie. Guarda el nombre una vez y relaciona las inscripciones con el taller. El esquema también puede impedir que se guarde una inscripción para un taller que nunca se creó.

## Representa una relación uno a muchos

Una sucursal puede tener muchos casilleros. Cada casillero pertenece a una sola sucursal. En `lockers`, la clave foránea `branch_id` referencia el identificador de `branches`. Guarda la clave en el lado que tiene muchas filas y consulta el nombre con una unión cuando lo necesites. El identificador referenciado debe ser único en la tabla padre.

En estos ejemplos y en los retos, el Python bloqueado activa `PRAGMA foreign_keys = ON` en la conexión SQLite antes de cargar datos. Así SQLite comprueba las referencias. `NOT NULL` hace obligatoria la sucursal. Si permitieras `NULL`, la clave foránea sola aceptaría ese valor como una relación ausente.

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

Predice antes de correr. ¿Pueden los dos primeros casilleros compartir sucursal? ¿Qué pasa con la sucursal 9?

## Pon límites a los valores

`NOT NULL` exige un valor. `UNIQUE` impide repetir un valor conocido. `CHECK` permite expresar un límite, como una capacidad mayor que cero. Si el valor es `NULL`, la comparación puede dar desconocido y `CHECK` lo permite. Combina el límite con `NOT NULL` cuando el dato sea obligatorio.

El código del reto intenta las inserciones en el orden indicado e imprime `OK` cuando funcionan o `REJECTED` cuando una restricción las impide. Una fila aceptada puede hacer que otro intento posterior sea rechazado por repetición.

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

Predice antes de correr. ¿Qué intento fallaría por repetición y cuál dejaría de fallar si quitaras el `NOT NULL` de `capacity`?

## Guarda parejas en una tercera tabla

Un juego puede tener varias etiquetas y una etiqueta puede corresponder a varios juegos. La tabla intermedia guarda un identificador de cada lado. Con una clave primaria compuesta, la pareja completa identifica la fila. Cada identificador puede repetirse al formar otra pareja.

En tablas ordinarias de SQLite, una clave primaria distinta de `INTEGER PRIMARY KEY` puede admitir `NULL` si omites `NOT NULL`. Decláralo en cada columna de la clave compuesta para exigir que ambos extremos existan.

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

Predice antes de correr. ¿Cuáles de las parejas que repiten un identificador se guardan? ¿Cuál repite la pareja completa?

## Errores típicos

- Una referencia a una fila padre ausente produce `IntegrityError: FOREIGN KEY constraint failed` si la comprobación está activa. Crea primero el registro padre.
- Declarar cada columna de la pareja como única bloquea las relaciones válidas con otros registros. La unicidad corresponde a la pareja completa.
- Usar una lista de identificadores dentro de una columna de texto dificulta validar cada referencia. Guarda una fila por pareja.

## Para practicar

- Haz obligatorio el nombre de cada sucursal y evita que dos sucursales tengan el mismo nombre.
- Añade una columna de prioridad al vínculo entre juego y etiqueta y limita sus valores a los enteros del 1 al 3 en los datos de prueba.
