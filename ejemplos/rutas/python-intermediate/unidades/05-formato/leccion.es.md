<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Texto con formato

## Por qué importa

Un informe se lee mejor cuando los datos de cada fila caen en la misma columna. Con las herramientas de esta unidad puedes separar los campos que recibes, limpiar sus bordes y decidir cómo presentarlos sin cambiar los valores que usarás en los cálculos.

## Alinea las columnas

En una f-string, lo que va después de los dos puntos prepara la presentación del valor. En `{price:>8.2f}`, el signo `>` coloca el número a la derecha, el 8 fija un ancho mínimo y `.2f` muestra dos decimales. Para un nombre puedes usar `<` y así dejar los espacios de relleno a la derecha. El signo `^` centra el campo. Las barras del ejemplo dejan ver el relleno, incluso al final del campo.

```python run
rows = [("A", 7.5), ("BBB", 0.25), ("LONG CODE", -12.75)]
for code, price in rows:
    print(f"|{code:<6}|{price:>8.2f}|")
```

Predice antes de correr: ¿En qué fila ocupa el código más de seis caracteres? ¿Dónde quedan los espacios para el número más corto?

## Separa un campo del resto

Cuando un registro empieza con un código y el resto es una nota, quizá solo el primer separador marque un cambio de campo. Usa `split` con el separador y un límite de 1. Una vez separados los dos campos, aplica `strip()` a cada uno para recortar sus extremos. Recortar antes de separar deja intactos los espacios que rodean el separador por dentro. Los espacios que separan palabras en la nota se conservan.

```python run
record = "  B : check gate: east  "
code, note = record.split(":", 1)
print(f"[{code.strip()}]")
print(f"[{note.strip()}]")
```

Predice antes de correr: ¿Aparecerá el segundo signo de dos puntos en algún campo? ¿Qué quedaría si después del primer separador solo hubiera espacios?

## Une piezas con un separador

Al preparar una fila, a veces conoces las columnas de antemano y te conviene ponerlas en una sola f-string. Para una cantidad variable de piezas, usa `join`. Se llama sobre el separador y recibe una colección de cadenas. Coloca ese separador entre dos piezas vecinas. Si no hay piezas, devuelve una cadena vacía. Cuando las piezas son números, conviértelas a texto con el formato que quieras antes de unirlas.

```python run
readings = [3.5, -1, 2.25]
parts = [f"{reading:.2f}" for reading in readings]
print(" / ".join(parts))
```

Predice antes de correr: ¿Cuántos separadores se imprimen? Si dejas una sola lectura, ¿queda alguna barra?

## Errores típicos

- El ancho es un mínimo. Si la etiqueta es más larga, ocupa su longitud completa. Escoge el ancho según los datos cuando necesites columnas parejas.
- Desempaquetar el resultado de un `split` sin límite puede dar `ValueError: too many values to unpack (expected 2)` cuando la nota contiene otro separador.
- Con `', '.join([1, 2])` obtienes `TypeError: sequence item 0: expected str instance, int found`. Prepara el texto de cada elemento antes de la llamada.

## Para practicar

- Haz una tabla de tres productos con nombre, cantidad y precio. Marca los bordes de las columnas con barras para comprobar cómo se alinean.
- Lee una nota que empiece con un código y tenga varios signos de dos puntos. Imprime el código y la nota limpia, separados por una barra.
