<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Antes de programar

Esta unidad es para ti si nunca has escrito código. No hace falta saber nada. Al final sabrás qué es un programa, qué hace el compilador, cómo leer un mensaje de error y cómo practicar en Dojo.

## Un programa es una receta

Un **programa** es una lista de instrucciones que el ordenador sigue en orden, de arriba abajo. Es como una receta de cocina, con una diferencia: el ordenador la sigue al pie de la letra. No adivina lo que quisiste decir. Si escribes "Hola" con una sola "l" mal puesta, saldrá mal puesta.

Este es un programa completo en C++:

```cpp run
#include <iostream>

int main() {
    std::cout << "Hello" << '\n';
    std::cout << "Dojo" << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿qué palabra sale primero? ¿Cuántas líneas verás?

Casi todo lo que ves es el **molde**: las líneas que escribimos siempre alrededor de nuestro código. `#include <iostream>`, `int main() {`, `return 0;` y la llave final `}` forman ese molde. Lo entenderás bien en la unidad 1. Por ahora, fíjate solo en las líneas de en medio: cada una escribe una palabra en la pantalla.

## El compilador traduce tu receta

El ordenador no entiende C++ directamente. Necesita un **compilador**: un programa que lee tu código y lo traduce a instrucciones de máquina. Por ejemplo, `g++` es un compilador de C++.

Esto pasa en dos pasos:

1. **Compilar**: el compilador revisa todo el código. Si encuentra algo que no entiende, se para y te dice dónde está el problema. El programa no llega a ejecutarse.
2. **Ejecutar**: si todo está bien, el programa traducido se pone en marcha y hace lo que pide la receta.

En Dojo los dos pasos ocurren solos cuando pulsas **▶ Run**.

## Salida y entrada

La **salida** es lo que el programa muestra en la pantalla. En C++ se escribe con `std::cout`, por ejemplo `std::cout << "Hello";`.

La **entrada** es lo que el programa recibe desde fuera, como un número que escribe una persona. En C++ se lee con `std::cin`:

```cpp run
#include <iostream>

int main() {
    int number;
    std::cin >> number;
    std::cout << number << '\n';
    return 0;
}
```

Este programa necesita entrada. En Dojo, escribe un número en la caja de entrada antes de pulsar ▶ Run, por ejemplo `7`. Si la dejas vacía, no llega ningún número y sale un valor sin sentido, porque la caja nunca se llenó.

Predice antes de ejecutar: si escribes `7` en la entrada, ¿qué sale en la pantalla?

`int number;` crea una caja llamada `number` para guardar un número entero. `std::cin >> number;` llena esa caja con lo que llega de la entrada. Lo verás con calma en las unidades 2 y 3.

## Qué es un error y cómo leerlo

Un **error de compilación** es un mensaje del compilador que dice "aquí hay algo que no entiendo". No es un fracaso: es una pista con dirección exacta. Mira este código con un fallo: falta el punto y coma al final de la línea 4.

```cpp
#include <iostream>

int main() {
    std::cout << "Hello" << '\n'
    return 0;
}
```

El compilador responde esto:

```text
main.cpp: In function 'int main()':
main.cpp:4:33: error: expected ';' before 'return'
    4 |     std::cout << "Hello" << '\n'
      |                                 ^
      |                                 ;
    5 |     return 0;
```

Léelo línea a línea:

- `In function 'int main()'`: el problema está dentro de `main`.
- `main.cpp:4:33`: archivo `main.cpp`, línea **4**, columna 33. Ve a esa línea.
- `error: expected ';' before 'return'`: "esperaba un `;` antes de `return`". Es la frase importante.
- Las líneas con `|` copian tu código y una flecha `^` marca el sitio exacto. Debajo, el compilador incluso propone el `;` que falta.

Arreglo: añade `;` al final de la línea 4 y vuelve a pulsar ▶ Run.

Dos consejos: lee siempre el **primer** error, porque a veces uno solo provoca varios mensajes más. Y mira también la línea de antes, porque el fallo suele estar justo encima de donde avisa el compilador.

## Cómo usar Dojo

Cada unidad sigue el mismo camino:

1. **Lee** la lección con calma. Una idea por sección.
2. **Ejecuta** los ejemplos. Antes de pulsar ▶ Run, haz la predicción que te pide la lección. Después compara. Si fallaste, ahí aprendes más.
3. **Cambia** el ejemplo con **Probar en la mesa**: cambia un texto o un número y mira qué pasa.
4. **Practica** con los retos. Cada reto trae un código inicial con pasos numerados en comentarios, como `// 1. Read the number`. Escribe tu código debajo.
5. Si te atascas, pide una **Pista**. Hay tres, cada una más concreta que la anterior. Ninguna te da la solución.

Al pulsar ▶ Run en un reto, Dojo prueba tu programa con varias entradas y compara tu salida con la esperada, letra a letra. Un espacio de más o una mayúscula distinta cuentan como diferencia.

## Errores típicos

- `error: expected ';' before ...`: falta un punto y coma al final de la línea anterior. Añádelo.
- `error: 'cout' was not declared in this scope; did you mean 'std::cout'?`: escribiste `cout` sin `std::`. Escribe `std::cout`, tal como te sugiere el mensaje.
- `error: missing terminating " character`: abriste comillas y no las cerraste. Cada texto necesita comillas al principio y al final.

## Palabras nuevas

- **Programa**: lista de instrucciones que el ordenador sigue en orden. Ejemplo: la receta de arriba que escribe "Hello".
- **Compilador**: programa que traduce tu código a instrucciones de máquina. Ejemplo: `g++`.
- **Compilar**: revisar y traducir el código antes de ejecutarlo.
- **Ejecutar**: poner el programa en marcha.
- **Salida**: lo que el programa muestra. Ejemplo: `std::cout << "Hello";`.
- **Entrada**: lo que el programa recibe. Ejemplo: `std::cin >> number;`.
- **Error de compilación**: mensaje que dice qué línea no entiende el compilador. Ejemplo: `expected ';'`.
- **Molde**: las líneas que escribimos siempre alrededor del código (`#include`, `int main()`). Se explica en la unidad 1.
