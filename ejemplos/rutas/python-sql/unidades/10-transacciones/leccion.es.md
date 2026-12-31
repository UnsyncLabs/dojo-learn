<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Transacciones

## Por qué importa

Al mover cajas de un almacén a otro, una fila pierde cajas y otra las gana. Si falla el segundo cambio y se conserva el primero, el total queda mal. Una transacción permite decidir si se guardan todos los cambios de la operación o se vuelve al estado anterior.

## Compara el mismo fallo con y sin transacción

Aquí cada almacén tiene capacidad para diez cajas. Hay cinco en el almacén 1 y nueve en el 2. Intentamos mover tres cajas del primero al segundo. La resta es válida, pero el destino quedaría con doce y la restricción `CHECK` impide el segundo cambio.

Ponemos `db.isolation_level = None` para que el controlador de SQLite no abra transacciones por su cuenta. Fuera de una transacción explícita, cada sentencia que termina bien queda confirmada por separado. Con `BEGIN`, los cambios quedan pendientes. Si una sentencia falla debido a este `CHECK`, SQLite cancela esa sentencia, pero conserva los cambios anteriores de la misma transacción pendientes. El bloque que captura el error emite `ROLLBACK` para deshacerlos. Si en los retos falla un lote ejecutado con `executescript`, el programa usa `execute` para la recuperación en la transacción que sigue abierta.

```text
                    almacén 1  almacén 2
antes                       5          9
fallo sin BEGIN             2          9
fallo con ROLLBACK          5          9
```

```python run
import sqlite3

for use_transaction in (False, True):
    db = sqlite3.connect(":memory:")
    db.isolation_level = None
    db.executescript("""
        CREATE TABLE stock (id INTEGER PRIMARY KEY, units INTEGER CHECK (units BETWEEN 0 AND 10));
        INSERT INTO stock VALUES (1, 5), (2, 9);
    """)
    if use_transaction:
        db.execute("BEGIN")
    try:
        db.execute("UPDATE stock SET units = units - 3 WHERE id = 1")
        db.execute("UPDATE stock SET units = units + 3 WHERE id = 2")
    except sqlite3.IntegrityError:
        if use_transaction:
            db.execute("ROLLBACK")
    else:
        if use_transaction:
            db.execute("COMMIT")
    for row in db.execute("SELECT id, units FROM stock ORDER BY id"):
        print(*row, sep=" | ")
    db.close()
```

Predice antes de correr. ¿En cuál de los intentos se conserva el total de catorce cajas?

## Confirma después del último cambio

Coloca `BEGIN` antes de tocar la primera fila. Haz todos los cambios de la operación y usa `COMMIT` solo después de que hayan salido bien. Entre los cambios puedes consultar el estado provisional desde la misma conexión. Esa consulta no confirma nada.

El ejemplo traslada cajas entre dos casilleros. Revisa ambos resultados justo antes de confirmar. En los retos, el Python bloqueado muestra el estado final por identificador. Así puedes comprobar la fila de origen, la de destino y cualquier fila que no debía cambiar.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.isolation_level = None
db.executescript("""
    CREATE TABLE lockers (id INTEGER PRIMARY KEY, boxes INTEGER);
    INSERT INTO lockers VALUES (1, 8), (2, 0);
""")
db.execute("BEGIN")
db.execute("UPDATE lockers SET boxes = boxes - 2 WHERE id = 1")
db.execute("UPDATE lockers SET boxes = boxes + 2 WHERE id = 2")
query = "SELECT id, boxes FROM lockers ORDER BY id"
for row in db.execute(query):
    print(*row, sep=" | ")
db.execute("COMMIT")
for row in db.execute(query):
    print(*row, sep=" | ")
```

Predice antes de correr. ¿Qué cantidades mostrarán la consulta de dentro y la de después?

## Deshaz también un cambio válido

Un error de SQLite es un motivo para deshacer, pero puedes cancelar una operación válida por una regla de tu programa. Imagina que reservas lotes para una feria y necesitas dejar una reserva mínima para el turno siguiente. La cantidad puede ser positiva y aun así ser demasiado baja. Mira el estado provisional, toma la decisión y cierra con `ROLLBACK` si se incumple la regla.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.isolation_level = None
db.executescript("""
    CREATE TABLE batches (id INTEGER PRIMARY KEY, available INTEGER);
    INSERT INTO batches VALUES (1, 6);
""")
db.execute("BEGIN")
db.execute("UPDATE batches SET available = available - 4 WHERE id = 1")
query = "SELECT available FROM batches WHERE id = 1"
for (available,) in db.execute(query):
    print(available)
    if available < 3:
        db.execute("ROLLBACK")
    else:
        db.execute("COMMIT")
for (available,) in db.execute(query):
    print(available)
```

Predice antes de correr. ¿Qué dos cantidades imprime el programa? ¿Qué ocurriría si la reserva mínima bajara a dos?

## Errores típicos

- Confirmar antes del último cambio. Un `ROLLBACK` posterior no recupera lo ya confirmado.
- Suponer que un error cierra siempre la transacción. En el ejemplo del `CHECK`, los cambios anteriores siguen pendientes.
- Abrir la transacción después del primer `UPDATE`. Ese cambio queda fuera del grupo.

## Para practicar

- Reduce el traslado del primer ejemplo a una caja y compara ambos resultados.
- Añade un tercer casillero y prueba una operación que cambie dos destinos dentro del mismo grupo.
