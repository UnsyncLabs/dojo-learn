<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->


# Cambiar los datos

## Por qué importa

Un inventario cambia cuando llega material, se corrige una cantidad o se retira una ficha. Una sentencia puede cambiar muchas filas. Antes de ejecutarla, comprueba que alcanza justo las que quieres tocar.

## Añade varias filas

`INSERT INTO` añade filas. Escribe la lista de columnas de destino y, después de `VALUES`, un grupo de valores por fila. Cada grupo usa el mismo orden que las columnas nombradas. Separar los grupos con comas te permite cargar varias filas con una sola sentencia.

Una clave primaria identifica una fila. Si el identificador ya existe, un `INSERT` normal genera un error de unicidad. En los retos, el programa bloqueado prepara el inventario y luego muestra las filas por identificador. Mira también las fichas que ya existían para confirmar que siguen presentes.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE stock (id INTEGER PRIMARY KEY, item TEXT, units INTEGER);
    INSERT INTO stock VALUES (1, 'tape', 3);
    INSERT INTO stock (id, item, units)
    VALUES (5, 'clip', 12), (3, 'folder', 2);
''')
for row in db.execute("SELECT id, item, units FROM stock ORDER BY id"):
    print(*row, sep=" | ")
```

Predice antes de correr. ¿Qué ficha aparece en segundo lugar y cuántas unidades tiene?

## Revisa el filtro antes de cambiar filas

`UPDATE` asigna nuevos valores con `SET`; puedes usar el valor anterior en el cálculo. `DELETE` quita filas enteras. Las dos sentencias aceptan `WHERE`. Sin ese filtro, `UPDATE` cambia todas las filas y `DELETE` vacía la tabla.

Prueba primero un `SELECT` con el mismo `WHERE`. Mira los identificadores y los valores actuales. En el ejemplo, tras comprobar el estante A, añadimos dos unidades a cada una de sus fichas y luego retiramos las fichas del estante B que quedaron en cero. El programa imprime `rowcount` después de cada cambio para mostrar cuántas filas afectó esa ejecución.

```text
antes                    después de UPDATE
id  shelf  units         id  shelf  units
 1  A          3          1  A          5
 2  B          0          2  B          0
 3  B          4          3  B          4
```

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE stock (id INTEGER PRIMARY KEY, shelf TEXT, units INTEGER);
    INSERT INTO stock VALUES (1, 'A', 3), (2, 'B', 0), (3, 'B', 4);
''')
for row in db.execute("SELECT id, units FROM stock WHERE shelf = 'A' ORDER BY id"):
    print(*row, sep=" | ")
print(db.execute("UPDATE stock SET units = units + 2 WHERE shelf = 'A'").rowcount)
print(db.execute("DELETE FROM stock WHERE shelf = 'B' AND units = 0").rowcount)
for row in db.execute("SELECT id, shelf, units FROM stock ORDER BY id"):
    print(*row, sep=" | ")
```

Predice antes de correr. ¿Qué identificador muestra la vista previa? ¿Cuáles quedan al final?

## Inserta o resuelve un conflicto

SQLite y PostgreSQL ofrecen `ON CONFLICT ... DO UPDATE`. Elige la clave única donde esperas el conflicto. Si la fila es nueva, se inserta. Si ya hay una fila con esa clave, se aplica el cambio de `DO UPDATE`. A esta operación se le suele llamar *upsert*.

`excluded.units` es la cantidad que intentabas insertar. `stock.units` es la cantidad almacenada. Aquí registramos dos entregas y, cuando la ficha ya existe, sumamos lo recibido. Si un reto pide varias sentencias, el código bloqueado las ejecuta juntas con `executescript` y comprueba el estado al final.

```python run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript('''
    CREATE TABLE stock (id INTEGER PRIMARY KEY, units INTEGER);
    INSERT INTO stock VALUES (1, 9), (2, 1);
    INSERT INTO stock (id, units) VALUES (1, 4), (3, 2)
    ON CONFLICT (id) DO UPDATE SET units = stock.units + excluded.units;
''')
for row in db.execute("SELECT id, units FROM stock ORDER BY id"):
    print(*row, sep=" | ")
```

Predice antes de correr. ¿Qué ficha cambia, cuál es nueva y cuál conserva su cantidad?

## Errores típicos

- Olvidar el `WHERE` afecta a toda la tabla. Copia el filtro que comprobaste con el `SELECT`.
- Usar `OR` donde deben cumplirse dos condiciones puede borrar fichas que solo cumplen una.
- Asignar solo el valor de `excluded` reemplaza la cantidad anterior. Para sumar una entrega, usa ambas cantidades.

## Para practicar

- Antes de retirar las fichas vacías del estante B, muestra sus identificadores en orden.
- Cambia el último ejemplo para que cada entrega actualice la cantidad solo cuando sea mayor que la que ya figura.
