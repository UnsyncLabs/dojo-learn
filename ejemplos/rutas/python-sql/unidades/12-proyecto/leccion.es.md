<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Proyecto de base de datos de una tienda

## Por qué importa

Una tienda necesita saber qué vende, cuántas unidades tiene y cuánto ingresó en un periodo. En el proyecto vas a cargar una base pequeña, consultar sus ventas y cambiar dos tablas como parte de una misma operación. Separa esas responsabilidades para poder comprobar cada paso.

## Diseña el esquema y carga en orden

`customers` y `products` describen clientes y productos. Una fila de `sales` apunta a un cliente y a un producto, y guarda cantidad, fecha y precio aplicado por unidad. El precio de una venta se conserva aunque cambie el precio de catálogo. Usa centavos enteros para que la suma de importes sea exacta. Las existencias de entrada en los retos representan el estado actual. La carga del historial no vuelve a restarlas.

Activa las claves foráneas antes de cargar y empieza por las tablas referenciadas. El ejemplo aplica esa idea a lectores y préstamos. En los retos vas a escribir la carga: lee el contador de cada bloque, separa los campos por comas y pasa los valores como parámetros. Prueba también el caso de un bloque con cero filas.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("PRAGMA foreign_keys = ON")
db.executescript("""
    CREATE TABLE readers (id INTEGER PRIMARY KEY);
    CREATE TABLE loans (
        id INTEGER PRIMARY KEY,
        reader_id INTEGER NOT NULL REFERENCES readers(id)
    );
""")
with db:
    db.execute("INSERT INTO readers VALUES (?)", (4,))
    db.execute("INSERT INTO loans VALUES (?, ?)", (7, 4))
print(*db.execute("SELECT id, reader_id FROM loans WHERE id = ?", (7,)).fetchone(), sep=" | ")
db.close()
```

Predice antes de correr. ¿Qué ocurriría si intentaras guardar el préstamo antes de crear el lector?

## Decide qué filas pertenecen al informe

Un precio de catálogo sirve para una venta nueva. Para resumir ventas pasadas, multiplica la cantidad de cada venta por el precio guardado en esa fila. Decide qué quieres resumir y agrupa por su identificador. Para un mes, basta comparar las fechas `AAAA-MM-DD` como texto con el primer día incluido y el primer día del mes siguiente excluido.

Cuando un informe debe incluir entidades sin actividad en el periodo, decide primero qué filas conservar. En este ejemplo, los talleres tienen asistencias por día. Mira la diferencia entre elegir asistencias en el cruce y filtrar cuando el resultado ya está unido. En un informe con varias secciones, define el orden y un desempate por identificador para cada una.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
    CREATE TABLE workshops (id INTEGER PRIMARY KEY, code TEXT);
    CREATE TABLE visits (id INTEGER PRIMARY KEY, workshop_id INTEGER, day TEXT);
    INSERT INTO workshops VALUES (1, 'wood'), (2, 'metal');
    INSERT INTO visits VALUES (9, 1, '2026-04-10'), (10, 2, '2026-04-11');
""")
for row in db.execute("""
    SELECT w.code, v.id
    FROM workshops AS w
    LEFT JOIN visits AS v ON v.workshop_id = w.id AND v.day = ?
    ORDER BY w.id, v.id
""", ("2026-04-10",)):
    print(*row, sep=" | ")
db.close()
```

Predice antes de correr. ¿Qué taller aparecerá con `None` y por qué?

## Mantén juntas las escrituras relacionadas

Registrar una venta y descontar el inventario son dos cambios de la misma operación. Piensa qué datos tienes que comprobar antes de escribir: si existen las referencias, si hay existencias y si puedes usar el identificador de venta. Coloca las comprobaciones y las escrituras dentro de los límites de una transacción. La decisión de guardar se toma al final.

El ejemplo usa una operación distinta: renombra dos ubicaciones en un solo intento. La segunda escritura viola una restricción de unicidad. Comprueba el estado final de ambas filas antes de dar por buena la recuperación.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
    CREATE TABLE locations (id INTEGER PRIMARY KEY, code TEXT UNIQUE);
    INSERT INTO locations VALUES (1, 'A'), (2, 'B');
""")
try:
    with db:
        db.execute("UPDATE locations SET code = ? WHERE id = ?", ("C", 1))
        db.execute("UPDATE locations SET code = ? WHERE id = ?", ("C", 2))
except sqlite3.IntegrityError:
    print("REJECTED")
for row in db.execute("SELECT id, code FROM locations ORDER BY id"):
    print(*row, sep=" | ")
db.close()
```

Predice antes de correr. ¿Se conserva el primer cambio si falla el segundo?

## Errores típicos

- Calcular ingresos históricos con el precio actual del catálogo. Usa el precio de la venta.
- Filtrar después de una unión externa y perder las filas sin pareja. Decide dónde aplicar la condición del periodo.
- Verificar solo el total de un informe. Prueba el mes vacío, el límite de fecha y los empates.
- Cambiar las existencias durante la importación del historial. El saldo que recibes ya es el actual.

## Para practicar

- Añade devoluciones y decide qué cambios tendrían que confirmarse juntos.
- Prueba una base en archivo, ciérrala y comprueba qué datos se conservan.
- Exporta un resumen a CSV con encabezados y un orden fijo de filas.
- Elige una consulta frecuente y compara su plan con y sin un índice.
