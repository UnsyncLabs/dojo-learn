<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Antes de programar

## Da dos instrucciones

Un **programa** es una lista de instrucciones que la computadora sigue literalmente, como una receta. En este ejemplo, la primera instrucción escribe `Hello` y la segunda escribe `Dojo`. Si cambias una letra, cambia lo que aparece.

```python run
print("Hello")
print("Dojo")
```

Predice antes de ejecutar: ¿cuál de las dos palabras aparecerá primero?

Python usa un **intérprete**, un programa que puede leer y ejecutar tus instrucciones. Dojo lo pone en marcha al pulsar **Run**. Cada `print()` escribe una línea. Las comillas dobles encierran el texto que quieres mostrar. Los paréntesis rodean la información que le das a `print`. La unidad 1 explica cómo controlar lo que aparece en pantalla.

## Escribe un dato para tu programa

La **salida** es lo que muestra el programa, como las dos líneas del primer ejemplo. La **entrada** es el dato que el programa recibe, como un número que tú escribes.

Para este ejemplo escribe `7` en el cuadro de entrada antes de pulsar **Run**. La salida es una línea con `7`.

```python run
number = int(input())
print(number)
```

Predice antes de ejecutar: ¿qué saldría si escribes `-3`?

`input()` lee una línea de texto. `int()` la convierte en un entero, un número sin parte decimal. `number` es el nombre que guarda ese número para poder imprimirlo después. La unidad 3 practica la lectura paso a paso.

## Lee el primer error

Un **error** es un problema que detiene el programa o impide que empiece. Mira esta versión con un carácter de menos:

```python
print("Hello"
```

Busca el archivo y el número de línea en el mensaje. Luego lee la descripción y mira dónde apunta el símbolo `^`. A veces debes corregir el final de la línea anterior.

```text
File "main.py", line 1
SyntaxError: '(' was never closed
```

El mensaje indica que falta cerrar un paréntesis. La línea que empieza por `File` nombra el archivo y dice que el problema está en la primera línea. Añade `)` tras las comillas de cierre. Ejecuta otra vez para comprobar el arreglo.

## Practica en Dojo

1. Lee el ejemplo y predice qué va a salir.
2. Pulsa **Probar en la mesa** para copiar el ejemplo al editor. Pulsa **Run** y compara la salida con tu predicción.
3. Cambia el texto o el número en el editor y prueba otra vez.
4. Abre un reto y sigue los pasos numerados del código inicial. Los **comentarios** son notas para ti y no se ejecutan. Empiezan con `#`.
5. Si te atoras, lee una **pista**. En los retos Dojo prueba tu código con varios datos. Respeta las palabras, mayúsculas y número de líneas que pide el enunciado.

## Errores típicos

```text
ValueError: invalid literal for int() with base 10: 'seven'
```

La entrada `seven` es texto que `int()` no puede convertir. Escribe las cifras, por ejemplo `7`, y vuelve a ejecutar.

## Palabras nuevas

- **Programa**: instrucciones que sigue la computadora. Por ejemplo, mostrar un saludo.
- **Intérprete**: programa que lee y ejecuta código Python.
- **Entrada**: dato que recibe el programa. Por ejemplo, `7` en el cuadro de entrada.
- **Salida**: lo que muestra el programa. Por ejemplo, una línea con `Hello`.
- **Error**: un problema que impide continuar. El mensaje señala dónde buscar.
- **Comentario**: una nota que se ignora al ejecutar el programa.
