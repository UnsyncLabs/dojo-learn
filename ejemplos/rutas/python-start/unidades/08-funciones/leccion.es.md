<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Funciones y valores de retorno

**Función**. Grupo de instrucciones con nombre. Una función de área puede recibir dos medidas.

Cuando varias partes de un programa hacen el mismo cálculo, puedes darle un nombre y reutilizarlo. Una función también te permite probar una regla con pocos datos, como el coste de un alquiler de cero horas, antes de usarla con una lista entera de importes.

## Define, llama y devuelve

**Parámetro**. Nombre de un dato que espera la función. En `def area(width, depth):`, `width` es un parámetro.

**Argumento**. Dato que entregas al llamar a la función. En `area(4, 6)`, `4` es un argumento.

Con `def` escribes el nombre de la función y los nombres de sus parámetros entre paréntesis. Las instrucciones que van dentro quedan indentadas. Definirla deja preparado el código. Al llamarla, los valores que entregas son los argumentos y se asignan a esos parámetros para esa llamada. `return` termina la función y entrega un valor a quien la llamó. Puedes guardar el resultado, usarlo en otra cuenta o imprimirlo en el lugar donde lo necesitas.

```python run
def area(width, depth):
    return width * depth

floor = area(4, 3)
shelf = area(2, 3)
print(floor + shelf)
```

Predice antes de ejecutar: ¿Cuántas veces se ejecuta la multiplicación? ¿Qué número aparece en la única línea de salida?

Comprueba la salida del ejemplo.

```text
18
```

## Decide qué valores se pueden omitir

Puedes dar un valor por defecto a un parámetro si la mayoría de las llamadas usan el mismo. En la definición, escribe el valor junto al nombre del parámetro. Coloca primero los parámetros obligatorios y después los opcionales. Si pasas los argumentos por posición, su orden corresponde al de la definición. En este ejemplo, el alquiler cobra tres unidades por hora de forma habitual y una llamada puede indicar una tarifa diferente.

```python run
def rental_cost(hours, rate=3):
    return hours * rate

print(rental_cost(4))
print(rental_cost(4, 5))
print(rental_cost(0))
```

Predice antes de ejecutar: ¿Qué tarifa usa cada llamada? ¿El cambio de tarifa de la segunda llamada afecta a la tercera?

Comprueba la salida del ejemplo.

```text
12
20
0
```

## Sigue el ámbito de cada nombre

**Alcance**. Parte del código donde puedes usar un nombre. El parámetro `width` pertenece a su función.

Dentro de una función, los parámetros y los nombres que asignas allí son locales a esa llamada. La función puede consultar un valor que viene de fuera, pero pasar los datos mediante parámetros deja claro de qué depende. En este ejemplo hay dos variables llamadas `total`. La asignación local calcula un resultado propio y deja el valor exterior tal como estaba. Sigue el valor que se devuelve para distinguir ambos.

```python run
def with_deposit(price):
    total = price + 4
    return total

total = 10
print(with_deposit(total))
print(total)
```

Predice antes de ejecutar: ¿Qué valor recibe `price`? ¿De qué `total` sale el número de la última línea?

Comprueba la salida del ejemplo.

```text
14
10
```

## Errores típicos

`area(4)` da una sola medida a una función que necesita ancho y fondo. Pasa ambos argumentos, por ejemplo `area(4, 6)`. El mensaje se ve así.

```text
TypeError: area() missing 1 required positional argument: 'depth'
```

- `print()` dentro de una función muestra texto. Si llegas al final sin ejecutar `return`, el resultado de la llamada es `None`.
- Escribir `print(price)` fuera de `with_deposit()` en este ejemplo da `NameError: name 'price' is not defined`.

## Para practicar

- Define un cálculo para el precio de entradas con un coste unitario habitual y prueba una tarifa especial.
- Escribe una función que devuelva el recuento de mediciones que superan un umbral. Llama a la función con una lista vacía y con una lista de varias mediciones.

## Palabras nuevas

- **Función**. Grupo de instrucciones con nombre.
- **Parámetro**. Nombre de un dato que espera la función.
- **Argumento**. Dato que entregas al llamar a la función.
- **Alcance**. Parte del código donde puedes usar un nombre.
