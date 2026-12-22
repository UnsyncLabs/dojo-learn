<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# CSV y JSON

## Por qué importa

Los datos llegan de muchas formas. Un recuento de existencias puede venir como filas en CSV, mientras que una ficha con opciones y listas encaja en JSON. La biblioteca estándar te permite convertir ambos formatos a valores de Python y preparar una salida que se pueda leer o comparar con facilidad.

## Respeta las comillas del CSV

Un CSV separa campos con comas. Cuando un campo lleva una coma como parte del texto, se puede encerrar entre comillas dobles. Separar la línea con `split(",")` confunde esa coma con un cambio de columna. Pasa a `csv.reader` una colección de líneas completas, por ejemplo una lista de cadenas que leíste con `input()`. El lector recorre las filas y devuelve una lista de cadenas por fila. Una cantidad como `"4"` sigue siendo texto hasta que la conviertas.

```python run
import csv

lines = ['"A, B",4', 'C,0', '"D",2']
for label, quantity in csv.reader(lines):
    print(f"[{label}] {int(quantity) * 2}")
```

Predice antes de correr: ¿Qué texto queda dentro de los primeros corchetes? ¿Cuántos campos tiene esa fila?

## Lee por nombre de columna

Con una fila de encabezados, `csv.DictReader` usa esa primera fila como nombres y entrega un diccionario por cada fila de datos. Cuando consultas por nombre, puedes cambiar el orden de las columnas en el archivo sin tener que cambiar el cálculo. Los valores siguen siendo cadenas. Si solo hay encabezados, el lector no entrega filas de datos y una suma de cantidades empieza y termina en cero.

```python run
import csv

lines = ["shelf,qty", "B,3", "A,2"]
rows = csv.DictReader(lines)
print(sum(int(row["qty"]) for row in rows))
```

Predice antes de correr: ¿Qué total sale? Si intercambias las dos columnas en todas las filas, incluido el encabezado, ¿qué total obtienes?

## Pasa de texto JSON a valores y de vuelta

`json.loads` recibe una cadena con JSON y devuelve valores de Python. Un objeto JSON se convierte en un diccionario y un arreglo en una lista. Los booleanos `true` y `false` se convierten en `True` y `False`. Tras trabajar con esos valores puedes usar `json.dumps` para obtener una cadena JSON. `sort_keys=True` ordena las claves de los objetos al escribir. `indent=2` indenta dos espacios por nivel y facilita leer estructuras anidadas.

```python run
import json

record = json.loads('{"ready": false, "levels": [3, 1]}')
record["ready"] = True
print(json.dumps(record, sort_keys=True, indent=2))
```

Predice antes de correr: ¿Qué clave sale primero? ¿Cambiará el orden de los elementos de la lista? ¿Cómo se escribe el booleano en la salida?

## Errores típicos

- Un campo vacío es una columna del CSV. Si lo eliminas antes de leer por posición, los campos que vienen después se desplazan.
- Si el encabezado dice `qty` y pides `row["Qty"]`, obtienes `KeyError: 'Qty'`. Usa el nombre exacto del encabezado.
- El texto JSON exige comillas dobles para las claves. Pasar `"{'qty': 2}"` a `json.loads` da `JSONDecodeError: Expecting property name enclosed in double quotes`.

## Para practicar

- Prepara tres filas CSV con encabezado y un campo de texto entre comillas que contenga una coma. Lee e imprime solo ese campo.
- Lee un objeto JSON con una lista de cantidades, añade una cantidad al final y devuelve el objeto con claves ordenadas y sangría.
