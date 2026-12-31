<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Encuentra y arregla errores

Depurar consiste en averiguar por qué un programa se comporta de una forma distinta de la que esperas y comprobar que el arreglo funciona. En un reto «Depura», ejecuta primero el programa tal como está y compara el resultado con el enunciado.

## Distingue tres tipos de fallo

**El programa no arranca.** Python comprueba la sintaxis antes de ejecutar las instrucciones. Guarda este fragmento como `status.py` o cópialo a la mesa para ver el fallo.

```python
print("Reading")
print("Done"
```

Busca el archivo y la línea que señala el mensaje.

```text
  File "status.py", line 2
    print("Done"
         ^
SyntaxError: '(' was never closed
```

Empieza por la última línea del mensaje y sube hasta el lugar señalado. Aquí Python encuentra un paréntesis abierto en la segunda instrucción. Ni siquiera se imprime `Reading` hasta que cierres el paréntesis.

**El programa arranca y se detiene a mitad.** Este programa imprime `Reading` y después intenta convertir texto a entero.

```python
def read_count(text):
    return int(text)

print("Reading")
count = read_count("two")
print(count)
```

En un programa ejecutado desde una terminal, el mensaje termina así. El número de línea corresponde al archivo `count.py` con el código de arriba.

```text
  File "count.py", line 2, in read_count
    return int(text)
ValueError: invalid literal for int() with base 10: 'two'
```

Lee de abajo arriba. `ValueError` indica qué falló y `'two'` muestra qué dato provocó el fallo. La línea de arriba indica dónde falló la conversión. Si sigues subiendo en el mensaje completo, verás desde dónde se llamó a la función. Ejecuta esta variante, que captura la excepción para completar la prueba. Luego cambia `"two"` por `"2"` y observa la diferencia.

```python run
text = "two"
print("Reading")
try:
    count = int(text)
except ValueError:
    print("ERROR")
else:
    print(count)
```

**El programa termina con un resultado equivocado.** También se puede seguir la pista de un fallo cuando no aparece un mensaje. En la siguiente sección verás un programa que consigue imprimir un total, pero da el total de una sola entrega.

## Sigue el fallo con una prueba pequeña

1. **Reprodúcelo.** El programa debe sumar las unidades de todas las entregas. Una sola entrega de `2` da el total correcto. Prueba dos entregas, `2` y `3`. Es la entrada más pequeña que reproduce el fallo: sale `3` y debería salir `5`.
2. **Lee el mensaje si aparece uno.** Empieza abajo, identifica el tipo de error y sube hasta la línea y el dato que lo explican. Si solo sale un número equivocado, elige qué valor seguir. En este caso, sigue el total que pasa de una vuelta a la siguiente.
3. **Mira los valores en el punto dudoso.** Añade un `print` temporal justo antes y justo después de actualizar el total. Predice qué debería aparecer antes de la segunda actualización y corre el ejemplo.

```python run
deliveries = [2, 3]
total = 0
for units in deliveries:
    print("before:", total, "adding:", units)
    total = units
    print("after:", total)
print(total)
```

Antes de la segunda actualización, el total vale `2` y se van a añadir `3` unidades. Después vale `3`. Eso indica que la actualización sustituyó el total anterior.

4. **Cambia una sola cosa.** Conserva el total anterior al sumar las unidades de la entrega. Con los mismos datos, ahora esperas un total de `5`.
5. **Vuelve a probar.** Ejecuta otra vez el caso que fallaba y prueba los demás. En el ejemplo, cambia la lista a `[]` y espera `0`. Luego cámbiala a `[2]` y comprueba que el caso que ya funcionaba sigue dando `2`.

```python run
deliveries = [2, 3]
total = 0
for units in deliveries:
    total = total + units
print(total)
```

Si trabajas fuera de Dojo, el depurador de la unidad 13 te permite detenerte antes de la línea dudosa y mirar las variables.

## Antes de enviar un reto

Quita los `print` de prueba. Dojo compara la salida con la que pide el reto y las líneas de diagnóstico cambian esa salida. Vuelve a ejecutar el caso que fallaba y un caso borde con solo la salida que vas a enviar.

## Errores típicos al depurar

- Corregir la primera línea que menciona el mensaje sin leer la última. Puede ser la llamada a una función. La causa aparece más abajo.
- Cambiar varias cosas a la vez. Con un solo cambio puedes comprobar si se cumple tu predicción.
- Probar solo con la entrada que daba error. Un caso que ya funcionaba ayuda a detectar si el arreglo introduce otro fallo.

## Para practicar

- En el ejemplo que captura `ValueError`, prueba con texto vacío y luego con `"0"`. Antes de ejecutar, anota qué líneas esperas ver.
- En el ejemplo de las entregas, mueve la inicialización del total dentro del bucle con una lista de tres números. Busca la lista más corta con la que aparezca el fallo y sigue el total con `print`.
