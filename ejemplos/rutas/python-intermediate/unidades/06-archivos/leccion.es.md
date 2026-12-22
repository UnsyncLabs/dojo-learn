<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Archivos

## Por qué importa

Una lista guarda datos mientras se ejecuta un programa. Un archivo permite recuperarlos en otra parte del programa o en otra ejecución. Aquí vas a escribir en la carpeta actual y volver a abrir el archivo para trabajar con lo que quedó guardado.

## Abre y cierra archivos con `with`

`open` devuelve un objeto que representa el archivo abierto. Úsalo dentro de un bloque `with`: al salir del bloque, Python cierra el archivo, incluso si hubo un error. El modo `w` abre para escritura y vacía cualquier contenido anterior. Al cerrar, queda guardado lo que escribiste. Abre de nuevo en modo `r` para leer desde el principio. Indica `encoding="utf-8"` en ambas aperturas para que los caracteres con tilde se recuperen igual.

```python run
with open("menu.txt", "w", encoding="utf-8") as file:
    file.write("café\nté\n")

with open("menu.txt", "r", encoding="utf-8") as file:
    print(file.read(), end="")
```

Predice antes de correr: ¿Cuántas líneas aparecen? Si ejecutas el ejemplo dos veces, ¿cuántas entradas quedan guardadas?

## Añade y recorre línea a línea

El modo `a` escribe al final y conserva el contenido que ya había. Usa `w` al empezar una lista nueva y `a` al añadir entradas a esa misma lista. `write()` escribe la cadena que recibe, así que incluye `\n` para separar líneas. Al recorrer un archivo con `for` recibes una línea por vuelta, normalmente con su salto final. Puedes usar `rstrip("\n")` para quitar ese salto y conservar los espacios que formen parte del dato. El recorrido lee según lo necesitas, lo que evita cargar todo el archivo de una vez.

```python run
with open("scores.txt", "w", encoding="utf-8") as file:
    file.write("8\n6\n")

with open("scores.txt", "a", encoding="utf-8") as file:
    file.write("9\n")

with open("scores.txt", "r", encoding="utf-8") as file:
    for position, line in enumerate(file, start=1):
        score = line.rstrip("\n")
        print(f"{position}: {score}")
```

Predice antes de correr: ¿Qué posición lleva el 9? ¿Qué queda en el archivo si cambias la segunda apertura a modo `w`?

## Representa el nombre con Path

`Path`, de la biblioteca estándar, representa una ruta. Construir el objeto todavía deja el archivo sin abrir. Si solo le das un nombre, como `"stock.txt"`, la ruta es relativa a la carpeta actual cuando la usas. Puedes pasar el objeto a `open()` o llamar al método `open()` del propio objeto. Guardar la ruta en un nombre ayuda a usar el mismo archivo para escribir y leer.

```python run
from pathlib import Path

path = Path("stock.txt")
with path.open("w", encoding="utf-8") as file:
    file.write("4\n7\n")

with path.open("r", encoding="utf-8") as file:
    print(sum(int(line) for line in file))
```

Predice antes de correr: ¿Qué total se imprime? ¿Cuál sería el total si escribieras una cadena vacía?

## Errores típicos

- Leer un archivo que todavía no has creado puede dar `FileNotFoundError`. Revisa el nombre y abre el archivo para escritura antes de leerlo.
- Después del bloque, operar sobre el objeto cerrado da `ValueError: I/O operation on closed file.` Haz la operación dentro del bloque correspondiente.
- Si escribes dos valores sin un salto entre ellos, quedan pegados. Si imprimes una línea leída con `print(line)`, puedes sumar un salto extra al que ya trae.

## Para practicar

- Escribe tres títulos en un archivo y vuelve a abrirlo para imprimir solo los de más de cinco caracteres, sin contar el salto de línea.
- Guarda dos líneas de una lista de compras, añade otra en modo `a` e imprime cuántas líneas quedaron.
