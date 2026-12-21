<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Módulos de la biblioteca estándar

## Por qué importa

Python ya trae herramientas para calcular, manejar fechas y agrupar datos. Importar el módulo adecuado te permite dedicar tu código a las reglas del problema. La misma forma de importar también te sirve para repartir tus propias funciones en archivos.

## Importa un módulo o un nombre

Con `import math` tienes el nombre del módulo y llamas a una función como `math.ceil`. Con `from math import floor` tienes el nombre `floor` disponible directamente. El prefijo del módulo ayuda a reconocer de dónde viene una función. `ceil` redondea al entero mayor o igual más cercano y `floor` al entero menor o igual más cercano. Para contar vehículos con capacidad fija, una fracción de vehículo significa que necesitas otro entero.

```python run
import math
from math import floor

print(math.ceil(17 / 6))
print(floor(17 / 6))
print(math.ceil(-2.4), floor(-2.4))
```

Predice antes de correr: ¿Cuántos vehículos necesitas para 17 unidades si caben 6 en cada uno? ¿Cuál de las dos funciones devuelve el entero más negativo para `-2.4`?

## Mueve una fecha por días

En el módulo `datetime`, `date` representa una fecha de calendario y `timedelta` representa una duración. Usa `date.fromisoformat()` para leer una fecha como `2024-02-28`. Suma una duración a la fecha y Python se ocupa de los cambios de mes y de año. `isoformat()` devuelve una cadena con año, mes y día. Si la fecha de partida viene de los datos, el resultado se puede repetir cualquier día.

```python run
from datetime import date, timedelta

start = date.fromisoformat("2024-02-28")
for days in (0, 1, 2, -1):
    updated = start + timedelta(days=days)
    print(updated.isoformat())
```

Predice antes de correr: ¿Qué fecha sale al sumar un día? ¿Y al sumar dos? ¿Qué indica una duración negativa en este ejemplo?

## Cuenta o agrupa con collections

`Counter` cuenta cuántas veces aparece cada elemento. Un `defaultdict` llama a la función que le diste cuando consultas una clave que falta con corchetes. Con `list` crea una lista vacía para cada grupo nuevo y luego puedes añadirle elementos. Usa el contador cuando necesites frecuencias y el agrupador cuando quieras conservar los datos de cada grupo. El orden de un grupo sigue el orden en que añadiste sus elementos.

```python run
from collections import Counter, defaultdict

records = [("A", 4), ("B", 7), ("A", 3)]
counts = Counter(code for code, score in records)
scores = defaultdict(list)
for code, score in records:
    scores[code].append(score)
print(counts["A"], scores["A"])
```

Predice antes de correr: ¿Cuántos registros tiene `A` y qué valores guarda su lista? ¿Qué cambiaría si se repitiera el primer registro?

## Deja el arranque en el archivo principal

Cada archivo Python puede actuar como módulo. Si un programa crece, pon las funciones reutilizables en un archivo como `report_tools.py` y usa `from report_tools import summarize` en otro archivo de la misma carpeta. Mantén la lectura de entrada y la impresión del informe dentro de `main()`. Python asigna `__main__` a `__name__` en el archivo ejecutado directamente. Cuando se importa, ese nombre identifica el módulo. La condición del ejemplo permite usar las funciones desde otro archivo sin pedir datos al importar.

```python run
def summarize(values):
    return sum(values)


def main():
    print(summarize([2, 7, 3]))


if __name__ == "__main__":
    main()
```

Predice antes de correr: ¿Qué aparece al ejecutar el ejemplo? Si guardas el código y lo importas desde otro archivo, ¿se llama a `main()`?

## Errores típicos

- Si solo escribiste `import math`, llamar a `ceil(2.4)` da `NameError: name 'ceil' is not defined`. Busca la función en el módulo.
- Pasa `days=` al crear una duración en días. El argumento por nombre deja la unidad clara en la llamada.
- Con `defaultdict(list())` entregas una lista y Python da `TypeError: first argument must be callable or None`. Entrega la función que puede crear una lista nueva.

## Para practicar

- Prueba cuántas cajas necesitas para una cantidad que llena varias cajas exactas y para otra con una pieza más.
- Agrupa las duraciones de varias canciones por lista de reproducción e imprime los minutos totales de cada lista.
