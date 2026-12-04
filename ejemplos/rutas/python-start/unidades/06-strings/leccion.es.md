<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Cadenas e índices

**Carácter**. Una parte individual de un texto, como la letra A en `"AB"`.

Los códigos de viaje, las etiquetas y los nombres de archivos guardan información en el texto. Puedes extraer un fragmento, comparar dos etiquetas con mayúsculas distintas o contar cuántas veces aparece un carácter. Primero decide si necesitas un carácter, una porción o toda la cadena.

## Lee posiciones y porciones

**Índice**. Número de posición. `"AB"[0]` selecciona `"A"`.

**Corte**. Tramo de un texto o colección. `"AB"[:1]` toma el primer carácter.

Un índice selecciona un carácter. El índice 0 apunta al primero y el índice -1 al último. Una porción, o slice, escrita como `text[start:stop]`, empieza en `start` y termina justo antes de `stop`. Si omites el inicio, se toma desde el principio. Si omites el fin, llega al final de la cadena. Los límites negativos cuentan desde el final. Una porción recorta sus límites si sobran posiciones. Un índice individual fuera de la cadena sí produce un error.

```python run
code = "AB317"
print(code[0])
print(code[-1])
print(code[2:4])
print(code[-2:])
```

Predice antes de ejecutar: ¿qué dígitos selecciona la tercera línea de salida? ¿Qué se imprimirá al pedir desde la penúltima posición hasta el final?

Comprueba la salida del ejemplo.

```text
A
7
31
17
```

## Prepara y busca texto

**Método**. Operación que llamas con un punto sobre un valor. `"ab".upper()` produce `"AB"`.

`strip()` devuelve una cadena sin los espacios en blanco de los extremos. `lower()` devuelve texto en minúsculas y `upper()` en mayúsculas. Estos métodos crean un valor nuevo. Si quieres reutilizarlo, guárdalo en una variable. Usa `in` para comprobar si una cadena contiene un fragmento consecutivo. La búsqueda distingue mayúsculas y minúsculas, así que puedes normalizar ambos lados antes de comparar.

```python run
label = "  NORTH Gate  "
clean = label.strip().lower()
print(clean)
print("gate" in clean)
print("gate" in label)
```

Predice antes de ejecutar: ¿se conserva el espacio entre las dos palabras? ¿En cuál de las dos búsquedas se encuentra el fragmento?

Comprueba la salida del ejemplo.

```text
north gate
True
False
```

## Recorre los caracteres

Con `for` puedes tomar un carácter a la vez, en el orden en que aparece. Esto te permite contar coincidencias sin manejar índices. En el ejemplo, la cadena `"aeiou"` sirve como grupo de caracteres válidos: solo se incrementa el contador si el carácter actual pertenece a ese grupo. La conversión a minúsculas hace que las vocales mayúsculas también cuenten. Un texto vacío deja el contador en el valor inicial.

```python run
word = "Radio"
count = 0
for letter in word.lower():
    if letter in "aeiou":
        count = count + 1
print(count)
```

Predice antes de ejecutar: ¿cuántas letras cuentan? Si cambias la palabra por `"RADIO"`, ¿cambia el número?

Comprueba la salida del ejemplo.

```text
3
```

## Errores típicos

`""[0]` pide un carácter que no existe en un texto vacío. Si quieres hasta un carácter, usa `text[:1]`, que puede devolver texto vacío. El mensaje se ve así.

```text
IndexError: string index out of range
```

- Llamar a `strip()` por sí solo deja intacto el valor guardado. Usa el resultado de la llamada.
- El límite derecho de una porción se queda fuera. Prueba la porción con una etiqueta corta cuyo último carácter puedas reconocer.

## Para practicar

- Extrae los dos últimos caracteres de un código, aunque tenga menos de dos.
- Cuenta las apariciones de una letra en un título sin distinguir mayúsculas.

## Palabras nuevas

- **Carácter**. Una parte individual de un texto, como la letra A en `"AB"`.
- **Índice**. Número de posición.
- **Corte**. Tramo de un texto o colección.
- **Método**. Operación que llamas con un punto sobre un valor.
