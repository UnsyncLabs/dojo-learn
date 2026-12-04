<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Tu primer programa

Un programa puede mostrar un recibo, dejar constancia de un paso o darte una señal de que terminó. Hoy vas a decidir qué texto aparece y cómo se reparte entre líneas. Esa precisión te servirá cuando otro programa tenga que leer tu salida.

## Escribe texto con print()

**Cadena**. Texto que puedes guardar o mostrar, como `"Stage"`.

Una cadena es texto delimitado por comillas. Puedes usar comillas simples o dobles, siempre que abras y cierres con el mismo tipo. Las comillas marcan dónde empieza y termina el texto en el código. No aparecen en la salida. Una cadena puede contener espacios, signos o incluso ningún carácter. Si no contiene ninguno, se llama cadena vacía. Python ejecuta estas instrucciones en el orden en que las escribes.

```python run
print("Stage")
print('')
print('Lights ready')
```

Predice antes de ejecutar: ¿cuántas líneas ocupará la salida? Cuenta también las líneas en las que el cursor avanza aunque no se vea ninguna letra.

Comprueba la salida del ejemplo.

```text
Stage

Lights ready
```

## Controla los separadores y los saltos

**Llamada**. Una instrucción que pide a una función que trabaje, como `print("A")`.

**Separador**. Texto entre dos valores. Con `sep="/"`, aparece `/` entre ellos.

Si pasas varias cadenas a `print()`, las comas las separan en el código y la función coloca un espacio entre ellas en la salida. Con `sep` eliges qué aparece entre dos valores de la misma llamada. Con `end` eliges qué se escribe al terminar esa llamada. Si no indicas `end`, al final se escribe un salto de línea. Otra forma de introducir un salto dentro de una cadena es usar `\n`.

```python run
print("A", "B", sep="/", end=" ")
print("C\nD")
```

Predice antes de ejecutar: ¿dónde van la barra y el espacio? ¿La letra D queda en la primera línea o en la segunda?

Comprueba la salida del ejemplo.

```text
A/B C
D
```

## Explica el propósito con comentarios

**Comentario**. Nota del código que Python ignora, como `# Available seat`.

Python ignora lo que sigue al signo `#` fuera de las comillas hasta el final de la línea. Puedes usarlo para explicar por qué la salida tiene cierta forma. Un buen comentario conserva un detalle que no se ve al leer la instrucción, como el significado de un símbolo en un tablero. Dentro de una cadena, el signo forma parte del texto.

```python run
# The ticket uses a hash to mark a reserved seat.
print("#")
print(".")  # Available seat
```

Predice antes de ejecutar: ¿qué signo de almohadilla llega a la pantalla? Señala qué partes de las dos últimas líneas se tratan como texto.

Comprueba la salida del ejemplo.

```text
#
.
```

## Errores típicos

Si escribes `print("Hello)`, falta la comilla que cierra el texto. Busca esa comilla en la línea indicada y añádela antes del paréntesis. El mensaje se ve así.

```text
SyntaxError: unterminated string literal (detected at line 1)
```

- Si escribes una palabra suelta como argumento de `print()`, Python intenta buscar un nombre. Con `print(stage)` aparece `NameError: name 'stage' is not defined`.
- Una coma en el código añade un espacio por defecto entre valores. Cuéntalo si la salida pide una barra pegada a cada lado.

## Para practicar

- Diseña una entrada de teatro de tres líneas con una línea vacía justo antes del número de asiento.
- Dibuja una cuadrícula de dos filas que use signos de almohadilla para las casillas ocupadas. Deja un comentario con la regla.

## Palabras nuevas

- **Cadena**. Texto que puedes guardar o mostrar, como `"Stage"`.
- **Llamada**. Una instrucción que pide a una función que trabaje, como `print("A")`.
- **Separador**. Texto entre dos valores.
- **Comentario**. Nota del código que Python ignora, como `# Available seat`.
