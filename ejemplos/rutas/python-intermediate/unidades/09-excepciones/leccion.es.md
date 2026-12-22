<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Excepciones a fondo

## Por qué importa

Si una lectura llega rota, quizá puedas seguir con la siguiente. Si falla el archivo que contiene todas las lecturas, quizá debas detenerte. Las excepciones te permiten decidir quién detecta cada problema y quién sabe qué hacer con él.

## Lanza un error cuando el dato rompe una regla

Ya conoces el `ValueError` que produce `int()` cuando recibe texto como `"nube"`. Una conversión exitosa todavía puede darte un resultado que tu programa rechaza. Si una capacidad debe estar entre cero y diez, `raise` detiene la función cuando la regla se rompe. Puedes declarar una excepción propia que herede de `Exception` para que quien llama distinga este problema de otros errores. La clase puede empezar vacía con `pass`.

```python run
class CapacityError(Exception):
    pass


def read_capacity(text):
    capacity = int(text)
    if not 0 <= capacity <= 10:
        raise CapacityError(capacity)
    return capacity


for text in ("0", "11", "?"):
    try:
        print(read_capacity(text))
    except CapacityError:
        print("RANGE")
    except ValueError:
        print("NUMBER")
```

Predice antes de correr. ¿Qué imprime para el cero? ¿Cuáles de las tres cadenas llegan a convertirse en un entero?

## Pon el camino exitoso en else y la limpieza en finally

El bloque `else` se ejecuta cuando el `try` llega a su final sin lanzar una excepción. Deja en el `try` la operación cuyo fallo quieres capturar. Si mueves el trabajo posterior a `else`, los errores de ese trabajo quedan fuera del alcance de ese `except`. El bloque `finally` se ejecuta al salir del conjunto, tanto si hubo una excepción como si el código terminó normalmente. Úsalo para liberar un recurso o cerrar un intento, incluso cuando el error deba seguir hacia afuera.

```python run
for text in ("4", "?"):
    try:
        points = int(text)
    except ValueError:
        print("INVALID")
    else:
        print(points + 1)
    finally:
        print("END")
```

Predice antes de correr. ¿Cuántas veces ves `END`? ¿En qué vuelta se suma el punto?

## Añade contexto y deja que decida quien llama

A veces una función conoce el significado del dato pero ignora qué conviene hacer si falla. Puedes convertir un `ValueError` de la conversión en un error propio con `raise ... from error`. Python conserva la causa original para que puedas leerla al depurar. Si atrapas un error para registrar en qué paso pasó, y quieres que continúe tal cual, usa `raise` sin argumento dentro del `except`. El ejemplo vuelve a lanzar el error de la función y lo maneja en el último nivel.

```python run
class ReadingError(Exception):
    pass


def parse_reading(text):
    try:
        return int(text)
    except ValueError as error:
        raise ReadingError(text) from error


def show_reading(text):
    try:
        value = parse_reading(text)
    except ReadingError:
        print("PARSE")
        raise
    print("Reading:", value)


try:
    show_reading("?")
except ReadingError:
    print("SKIP")
```

Predice antes de correr. ¿Aparece la línea con `Reading:`? ¿Qué clase captura el último `except`?

## Errores típicos

- Si dejas un `raise` sin argumento fuera del manejo de una excepción activa, Python da `RuntimeError: No active exception to reraise`.
- Un `except Exception` también atrapa errores de programación como un `NameError`. Captura el tipo que sabes manejar.
- Un `return` dentro de `finally` puede ocultar una excepción pendiente. Deja la limpieza en ese bloque y devuelve el resultado por otro camino.

## Para practicar

- Valida una posición de tablero donde cero sea admisible y el tamaño del tablero quede fuera del rango.
- Recorre tres lecturas, incluida una inválida, y cuenta por separado los éxitos y los intentos.
