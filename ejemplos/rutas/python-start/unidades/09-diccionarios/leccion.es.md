<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Diccionarios y conteo

**Diccionario**. Colección que busca datos por clave. `{"L": 10}` asocia el código L con la capacidad 10.

Si conoces el código de un casillero y quieres saber su capacidad, un diccionario te da acceso por código. También puedes usarlo para contar cuántas veces aparece cada opción en una votación, incluso si conoces las opciones a medida que llegan los votos.

## Guarda y consulta por clave

**Clave**. Dato con el que buscas otro. En `{"L": 10}`, la clave es `"L"` y el valor es `10`.

En un diccionario, cada clave se asocia con un valor. Dentro de las llaves, separa cada clave de su valor con dos puntos y separa las entradas con comas. Puedes empezar con un diccionario vacío usando `{}`. Para consultar el valor de una clave, pon esa clave entre corchetes. Al asignar un valor con la misma notación, creas una entrada si la clave es nueva y reemplazas el valor si ya estaba. Cuando usas `in` sobre el diccionario, la pregunta se refiere a las claves.

```python run
capacity = {"S": 4, "L": 9}
capacity["L"] = 10
capacity["M"] = 6
print(capacity["L"])
print(6 in capacity)
```

Predice antes de ejecutar: ¿Qué valor tiene ahora la clave `"L"`? ¿La búsqueda del 6 lo encontrará como clave?

Comprueba la salida del ejemplo.

```text
10
False
```

## Acumula con get()

**Valor de respaldo**. Dato que recibes si no hay entrada para esa clave. `capacity.get("XL", 0)` puede dar cero.

`get()` recibe una clave y permite indicar un resultado alternativo si la clave falta. Resulta práctico al contar, porque la primera aparición parte de cero. Al sumar uno al valor consultado y guardar el resultado bajo la misma clave, acumulas el recuento paso a paso. Si solo llamas a `get()`, el diccionario queda igual. La asignación es la que guarda la cifra nueva.

```python run
counts = {}
for vote in ["B", "A", "B", "C"]:
    previous = counts.get(vote, 0)
    counts[vote] = previous + 1
print(counts["B"])
print(counts.get("D", 0))
print(len(counts))
```

Predice antes de ejecutar: ¿Qué devuelve la consulta para `"D"`? ¿Figura esa clave en el tamaño del diccionario?

Comprueba la salida del ejemplo.

```text
2
0
3
```

## Recorre claves y valores juntos

Cuando recorres directamente un diccionario con `for`, obtienes las claves. Con `items()` obtienes parejas de clave y valor, de modo que puedes asignar cada pareja a dos nombres en el encabezado de un bucle. Las parejas aparecen en el orden en que añadiste por primera vez sus claves. Cambiar un valor existente deja su clave en la misma posición. Puedes recorrer las parejas para generar una línea por entrada o acumular una cifra para un informe.

```python run
stock = {"C": 4, "A": 2}
stock["C"] = 5
stock["B"] = 1
total = 0
for code, quantity in stock.items():
    print(code, quantity, sep="=")
    total = total + quantity
print(total)
```

Predice antes de ejecutar: ¿Qué código sale primero? ¿Qué cantidad suma ese código al total?

Comprueba la salida del ejemplo.

```text
C=5
A=2
B=1
8
```

## Errores típicos

`capacity["XL"]` pide una clave que no existe. Si es normal que falte, elige un valor de respaldo con `capacity.get("XL", 0)`. El mensaje se ve así.

```text
KeyError: 'XL'
```

- Si omites el segundo argumento de `get()`, una clave ausente devuelve `None`. Para iniciar un contador, pide cero.
- Asignar siempre 1 al ver una clave olvida las apariciones anteriores. Prueba con la misma clave dos veces.

## Para practicar

- Cuenta votos y muestra el recuento de una opción que no recibió ningún voto.
- Recorre los códigos de varios materiales e imprime solo aquellos cuya cantidad supera un límite.

## Palabras nuevas

- **Diccionario**. Colección que busca datos por clave.
- **Clave**. Dato con el que buscas otro.
- **Valor de respaldo**. Dato que recibes si no hay entrada para esa clave.
