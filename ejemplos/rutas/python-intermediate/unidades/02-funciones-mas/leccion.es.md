<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Funciones con más poder

## Por qué importa

A veces sabes qué datos recibe una función pero quieres que el significado de cada argumento se vea en la llamada. Otras veces la cantidad de datos varía, o el mismo cálculo debe aceptar una regla que cambia. Puedes resolver los tres casos con las herramientas de esta lección.

## Nombra los argumentos en la llamada

Un argumento por posición ocupa el siguiente parámetro disponible en el orden de la definición. Con un argumento por nombre, escribes el nombre del parámetro junto al valor. Puedes cambiar el orden de los argumentos nombrados. Coloca los argumentos por posición al principio si combinas las dos formas. Usa nombres cuando una serie de números o valores booleanos haga difícil reconocer qué representa cada valor.

```python run
def trip_cost(days, daily_rate, fee=5):
    return days * daily_rate + fee

print(trip_cost(daily_rate=8, days=2))
print(trip_cost(2, fee=0, daily_rate=8))
```

Predice antes de correr: ¿qué llamada usa el valor por defecto? ¿Cuánto cambia el importe cuando la cuota vale cero?

## Recibe o reparte cantidades variables

En una definición, `*args` recoge los argumentos por posición restantes en una tupla y `**kwargs` agrupa los argumentos por nombre restantes en un diccionario. Son nombres habituales. Puedes elegir nombres que indiquen qué contienen, como `readings` y `options`. En una llamada, la estrella hace la operación complementaria: `*` reparte los elementos de una colección por posición y `**` pasa las claves de texto de un diccionario con sus valores como argumentos por nombre.

```python run
def report(*readings, **options):
    baseline = options.get("baseline", 0)
    for reading in readings:
        print(reading - baseline)

samples = [8, 11, 6]
settings = {"baseline": 8}
report(*samples, **settings)
```

Predice antes de correr: ¿cuántas lecturas recoge la tupla? ¿Qué valores saldrán si llamas a la función solo con `*samples`?

## Pasa una función para elegir una regla

Una función es un valor que puedes guardar en una variable o pasar a otra función. Escribir su nombre sin paréntesis entrega la función para usarla después. Con una `lambda` defines una función pequeña cuyo cuerpo es una sola expresión. El resultado de esa expresión se devuelve automáticamente. Si la regla necesita varias instrucciones o merece un nombre descriptivo, usa `def`.

```python run
def transform_pair(pair, transform):
    first, second = pair
    return transform(first), transform(second)

print(transform_pair((3, 7), lambda value: value * 2))
print(transform_pair((3, 7), lambda value: value - 5))
```

Predice antes de correr: ¿qué par devuelve cada llamada? ¿En cuál aparece un valor negativo?

## Errores típicos

- Repetir un parámetro por posición y por nombre, como en `trip_cost(2, 8, days=3)`, da `TypeError: trip_cost() got multiple values for argument 'days'`.
- Pasar `samples` sin la estrella da una lista como un solo argumento. Pon la estrella si quieres repartir cada lectura como un argumento separado.
- Pasar el resultado de llamar a una función entrega ese valor de retorno. Si la función receptora necesita aplicar la regla más tarde, pásale la función.

## Para practicar

- Define una función con una cuota fija y una cantidad de entradas. Llama con los dos argumentos por nombre y luego cambia su orden.
- Escribe una función que recorra varios pares de coordenadas y aplique a cada uno una regla recibida, como mover la columna una posición.
