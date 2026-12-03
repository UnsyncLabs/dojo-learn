<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Proyecto de informe de inventario

**Lote**. Cantidad de un producto que llega junta. `B:3` registra un lote de tres unidades de B.

**Subtotal**. Suma de una parte del informe. El subtotal de B reúne solo las cantidades de B.

Un taller recibe una línea por lote con un código de producto y una cantidad. Vas a convertir esas líneas en un informe con el total de unidades, el número de líneas inválidas, el número de productos distintos y un subtotal por producto. Prueba cada pieza por separado antes de unirlas.

## Divide y valida un registro

El formato es `código:cantidad`. Los códigos permitidos son `A`, `B` y `C`, en mayúscula. Los dos campos admiten espacios alrededor y la cantidad debe poder convertirse con `int()` y ser mayor o igual a cero. Define una función que reciba una línea. Comprueba primero la forma y el código. Después comprueba la conversión y el signo. La función puede devolver una lista de dos elementos si acepta la línea y una lista vacía cuando la rechaza. Prueba primero la forma y el código.

```python run
def read_fields(line):
    fields = line.split(":")
    if len(fields) != 2:
        return []
    code = fields[0].strip()
    allowed = {"A", "B", "C"}
    if code not in allowed:
        return []
    return [code, fields[1].strip()]

print(read_fields(" A : 3 "))
print(read_fields("D:2"))
```

Predice antes de ejecutar: ¿Cuál se convierte en lista vacía? ¿De qué tipo es el segundo elemento de la otra lista? Incorpora ahora la conversión y la comprobación del signo a tu función.

Comprueba la salida del ejemplo.

```text
['A', '3']
[]
```

## Lee hasta el final de la entrada

**Fin de la entrada**. Punto donde ya no puedes leer otra línea. `input()` lo señala con `EOFError`.

Usa `input()` para leer una línea de la entrada estándar, también llamada stdin. Cuando ya no queda ninguna, `input()` lanza `EOFError`. Captúralo justo alrededor de la lectura para terminar el bucle. Una línea en blanco también cuenta como una línea leída. Prueba con `B:1`, una línea en blanco y `A:0` en la caja de entrada. En el programa final, valida cada línea dentro del bucle e incrementa un contador si la función devuelve una lista vacía.

```python run
read_count = 0
while True:
    try:
        line = input()
    except EOFError:
        break
    read_count = read_count + 1
print(read_count)
```

Predice antes de ejecutar: ¿Cuántas lecturas tienen éxito? ¿Cuál es la salida con la caja vacía?

Comprueba la salida del ejemplo.

```text
3
```

## Acumula por producto

Después de validar una línea, toma los dos elementos devueltos por tu función. Suma la cantidad al total general y al subtotal del código. Un diccionario permite empezar cada subtotal en cero con `get()`. Guarda cada actualización incluso si la cantidad era cero. Una línea válida con cero registra la presencia del producto. En este ensayo la lista contiene tres registros ya validados para que puedas seguir las actualizaciones.

```python run
amounts = {}
for record in [["B", 2], ["A", 0], ["B", 3]]:
    code, quantity = record
    amounts[code] = amounts.get(code, 0) + quantity
print(amounts)
```

Predice antes de ejecutar: ¿Qué subtotal queda para `B`? ¿Aparece `A` aunque su cantidad sea cero?

Comprueba la salida del ejemplo.

```text
{'B': 5, 'A': 0}
```

## Imprime después de leer

Cuando termine el bucle, imprime en líneas separadas el total general, el número de líneas inválidas y la cantidad de productos distintos. Luego escribe una línea `código=subtotal` para cada producto, en el orden de su primera línea válida. `items()` conserva ese orden. En este ensayo se formatea solo la parte de los subtotales. Comprueba el informe completo con la entrada vacía y con entradas en las que se repite un código.

```python run
amounts = {"B": 5, "A": 0}
amounts["B"] = 7
for code, quantity in amounts.items():
    print(code, quantity, sep="=")
```

Predice antes de ejecutar: ¿Qué línea sale primero? ¿Cuántas veces sale `B`?

Comprueba la salida del ejemplo.

```text
B=7
A=0
```

## Errores típicos

Al llamar a `input()` sin líneas disponibles, Python avisa que llegó al fin de la entrada. Atrapa `EOFError` donde haces la lectura y sal del bucle. Sigue leyendo si acabas de recibir una línea vacía. El mensaje se ve así.

```text
EOFError: EOF when reading a line
```

- Si asignas cada cantidad como subtotal, las cantidades previas de ese código se pierden.
- Ordenar las claves al imprimir cambia el orden de llegada. Prueba un código posterior en el alfabeto que aparezca primero.

## Para practicar

- Ensaya un lote inválido seguido del primer lote válido para el mismo código y comprueba cuándo aparece en el informe.
- Haz una variante que imprima cuántos lotes válidos tuvo cada producto. Incluye un lote de cero unidades.

## Palabras nuevas

- **Lote**. Cantidad de un producto que llega junta.
- **Subtotal**. Suma de una parte del informe.
- **Fin de la entrada**. Punto donde ya no puedes leer otra línea.
