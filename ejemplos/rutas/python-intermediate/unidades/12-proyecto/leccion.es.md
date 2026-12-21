<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Proyecto de análisis de registros

## Por qué importa

Un sensor puede dejar muchas lecturas en texto. Un informe permite ver cuántas llegaron, qué estaciones registraron datos y qué filas requieren revisión. Vas a recorrer las etapas con un registro de ejemplo antes de juntarlas en los retos.

## Lee y separa cada línea

En el proyecto, la primera línea indica cuántas filas siguen. El número te permite leer incluso una fila vacía y distinguirla del final del lote. Cada fila válida sigue el formato `estación|medida`, con una estación `A`, `B` o `C` y una medida entera no negativa. Se permite limpiar espacios alrededor de los campos. Empieza con datos correctos y revisa que cada fila produzca dos valores. En este bloque las filas de prueba ya están en una lista. Al resolver los retos, recibes las filas desde la entrada estándar.

```python run
lines = [" B | 10 ", "A|6", "B|2"]
for line in lines:
    station, text = line.split("|")
    print(station.strip(), int(text.strip()))
```

Predice antes de correr. ¿Qué número acompaña a la segunda lectura de `B`? ¿Qué espacio queda alrededor de la estación `A` después de limpiarla?

## Construye objetos y señala filas malas

Una función de parseo puede revisar toda la fila antes de crear un objeto. Así la lista de lecturas queda lista para calcular. Usa una excepción propia para comunicar que la fila rompe el formato. Cuando `int()` falla, puedes guardar su error como causa. Captura el error de la fila dentro del bucle y conserva su número para localizarla. Llama a `append` solo después de que el parseo devuelva una lectura. Eso permite seguir con las demás filas, incluso si una falla al principio.

```python run
from dataclasses import dataclass


@dataclass
class Reading:
    station: str
    value: int


class LogRowError(Exception):
    pass


def parse_row(line):
    fields = line.split("|")
    if len(fields) != 2:
        raise LogRowError("FIELDS")
    station, text = (field.strip() for field in fields)
    try:
        value = int(text)
    except ValueError as error:
        raise LogRowError("NUMBER") from error
    if station not in {"A", "B", "C"} or value < 0:
        raise LogRowError("RANGE")
    return Reading(station, value)


readings = []
for number, line in enumerate(["B|10", "A|?", "A|6"], start=1):
    try:
        readings.append(parse_row(line))
    except LogRowError:
        print("BAD", number)
print(len(readings), readings[0].station)
```

Predice antes de correr. ¿Qué número identifica la fila mala? ¿Cuántas lecturas válidas quedan y de qué estación es la primera?

## Presenta un informe estable

Calcula las estadísticas a partir de los objetos que sobrevivieron al parseo. En esta tabla se suman las medidas por estación. El orden alfabético hace que el resultado sea fácil de comparar entre dos lotes. Usa f-strings para colocar los valores en columnas. El ancho indica un mínimo, y la precisión indica cuántos decimales se muestran. Para mostrar promedios puedes guardar la cuenta de lecturas por estación junto con la suma. Solo hay promedio para una estación con al menos una lectura, incluso cuando su suma vale cero.

```python run
from dataclasses import dataclass


@dataclass
class Reading:
    station: str
    value: int


readings = [Reading("B", 10), Reading("A", 6), Reading("B", 2)]
totals = {}
for reading in readings:
    station = reading.station
    totals[station] = totals.get(station, 0) + reading.value
for station in sorted(totals):
    print(f"{station:<3}|{totals[station]:>5.1f}|")
```

Predice antes de correr. ¿Qué estación se imprime primero? Si todas las lecturas fueran de `B`, ¿cuántas filas tendría la tabla?

## Errores típicos

- Desempaquetar una fila con tres partes en dos variables da `ValueError: too many values to unpack (expected 2)`. Revisa la cantidad de campos.
- Si el `try` rodea el bucle entero, el primer error puede evitar que leas el resto del lote. Maneja el fallo en la vuelta que corresponde.
- Si cuentas intentos en el denominador del promedio, las filas malas alteran el resultado. Usa solo los objetos válidos de cada estación.

## Para practicar

- Prueba un lote con una fila vacía, una medida de cero y una fila con un separador de más. Revisa cuántas lecturas llegan al informe.
- Haz una tabla de máximos por estación y úsala con dos lotes que contengan las mismas filas en órdenes distintos.
