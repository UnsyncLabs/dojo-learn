<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Tu primer programa

Un programa puede mostrar un recibo, dejar constancia de un paso o darte una señal de que terminó. Hoy vas a decidir qué texto aparece y cómo se reparte entre líneas. Esa precisión te servirá cuando otro programa tenga que leer tu salida.

## Escribe texto con print()

Una cadena es texto delimitado por comillas. Puedes usar comillas simples o dobles, siempre que abras y cierres con el mismo tipo. Las comillas marcan dónde empieza y termina el texto en el código. No aparecen en la salida. Una cadena puede contener espacios, signos o incluso ningún carácter. Si no contiene ninguno, se llama cadena vacía. Python ejecuta estas instrucciones en el orden en que las escribes.

```python run
print("Escenario")
print('')
print('Luces listas')
```

Predice antes de ejecutar: ¿cuántas líneas ocupará la salida? Cuenta también las líneas en las que el cursor avanza aunque no se vea ninguna letra.

## Controla los separadores y los saltos

Si pasas varias cadenas a `print()`, las comas las separan en el código y la función coloca un espacio entre ellas en la salida. Con `sep` eliges qué aparece entre dos valores de la misma llamada. Con `end` eliges qué se escribe al terminar esa llamada. Si no indicas `end`, al final se escribe un salto de línea. Otra forma de introducir un salto dentro de una cadena es usar `\n`.

```python run
print("A", "B", sep="/", end=" ")
print("C\nD")
```

Predice antes de ejecutar: ¿dónde van la barra y el espacio? ¿La letra D queda en la primera línea o en la segunda?

## Explica el propósito con comentarios

Python ignora lo que sigue al signo `#` fuera de las comillas hasta el final de la línea. Puedes usarlo para explicar por qué la salida tiene cierta forma. Un buen comentario conserva un detalle que no se ve al leer la instrucción, como el significado de un símbolo en un tablero. Dentro de una cadena, el signo forma parte del texto.

```python run
# La entrada usa una almohadilla para marcar un asiento reservado.
print("#")
print(".")  # Asiento libre
```

Predice antes de ejecutar: ¿qué signo de almohadilla llega a la pantalla? Señala qué partes de las dos últimas líneas se tratan como texto.

## Errores típicos

- Si dejas abierta una comilla en una cadena de una línea, Python indica `SyntaxError: unterminated string literal`.
- Si escribes una palabra suelta como argumento de `print()`, Python intenta buscar un nombre. Con `print(escenario)` aparece `NameError: name 'escenario' is not defined`.
- Una coma en el código añade un espacio por defecto entre valores. Cuéntalo si la salida pide una barra pegada a cada lado.

## Para practicar

- Diseña una entrada de teatro de tres líneas con una línea vacía justo antes del número de asiento.
- Dibuja una cuadrícula de dos filas que use signos de almohadilla para las casillas ocupadas. Deja un comentario con la regla.
