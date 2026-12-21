<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Recorre mejor tus datos

## Por qué importa

Para numerar paradas, emparejar mediciones u ordenar registros, puedes pedirle a Python el recorrido que necesitas. Así cada vuelta te da los datos que vas a usar y puedes concentrarte en lo que quieres calcular.

## Recorre con posición o por pares

`enumerate` entrega pares de posición y valor. La numeración empieza en cero por defecto, y puedes elegir otro inicio con `start`. `zip` también entrega tuplas, pero toma un valor de cada colección por vuelta. Si una colección se acaba primero, el recorrido termina en ese punto y los valores sobrantes quedan sin pareja. Si tu tarea exige listas del mismo tamaño, comprueba sus longitudes antes de emparejarlas.

```python run
stops = ["N", "E", "S"]
minutes = [4, 9]
for position, stop in enumerate(stops, start=1):
    print(position, stop)

for stop, delay in zip(stops, minutes):
    print(stop, delay)
```

Predice antes de correr: ¿qué número lleva la última parada? ¿Aparece esa parada también en el segundo recorrido?

## Elige qué parte decide el orden

`sorted` devuelve una lista ordenada y conserva intacta la colección de origen. Con `key`, le das una función que extrae el valor de comparación de cada elemento. En este ejemplo comparamos los minutos y conservamos el código de cada parada. `min` y `max` aceptan el mismo argumento y devuelven el elemento completo. Si hay empate, `sorted` conserva el orden original de esos elementos, incluso con `reverse=True`. `min` y `max` devuelven el primero de los elementos empatados.

```python run
stops = [("N", 9), ("E", 4), ("S", 9)]


def duration(stop):
    return stop[1]


print(sorted(stops, key=duration, reverse=True))
print(min(stops, key=duration))
print(max(stops, key=duration))
```

Predice antes de correr: ¿cuál de las paradas de nueve minutos aparece primero al ordenar? ¿Cuál devuelve `max`?

## Invierte el recorrido y suma al vuelo

`reversed` visita una secuencia desde el último elemento hasta el primero, respetando el orden que ya tenía. Puede servir para pasar por las paradas de regreso. Cuando solo necesitas un total, `sum` acepta un generador: una expresión seguida de `for` que entrega un valor calculado por vuelta. En el ejemplo la suma recibe el costo de cada tramo directamente, sin guardar una lista de costos. Si el generador queda vacío, la suma devuelve cero.

```python run
stops = ["N", "E", "S"]
for stop in reversed(stops):
    print(stop)

segments = [(3, 2), (4, 5)]
total = sum(distance * rate for distance, rate in segments)
print(total)
```

Predice antes de correr: ¿en qué orden aparecen las paradas? ¿Cuál sería el total si quitaras el segundo tramo?

## Errores típicos

- Sin `start=1`, el primer número de `enumerate` es 0. Usa el inicio que pida la salida.
- Sin `key`, las tuplas se comparan empezando por su primer campo. Extrae el campo que interese.
- `min([])` da `ValueError: min() arg is an empty sequence`. Decide primero qué hacer si no hay datos.
- `reversed` invierte el orden existente. Ordena primero si necesitas un criterio como puntaje o duración.

## Para practicar

- Imprime las canciones de una lista empezando por la última, con números desde 1 en ese orden.
- Toma dos listas de precios y cantidades, empareja sus elementos y suma el costo de los pares completos.
