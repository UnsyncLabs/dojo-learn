<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Funciones

Cuando un programa crece, repites trozos de código. Una **función** es un trozo de código con nombre: lo escribes una vez y lo usas todas las veces que quieras. Ya conoces una: `main`.

## Definir y llamar una función

**Definir** una función es escribir su nombre y su bloque. **Llamar** a la función es usarla: escribes su nombre con paréntesis y C++ salta a su bloque, lo ejecuta y vuelve.

```cpp run
#include <iostream>

void printLine() {
    std::cout << "----------" << '\n';
}

int main() {
    printLine();
    std::cout << "Title" << '\n';
    printLine();
    return 0;
}
```

Predice antes de ejecutar: ¿cuántas líneas de guiones salen?

`void` significa que la función no devuelve nada: solo hace algo. La función va **antes** de `main`, porque C++ lee el archivo de arriba abajo y tiene que conocer el nombre antes de que lo uses.

## Parámetros: pasar datos a la función

Un **parámetro** es una variable que la función recibe al ser llamada. Se declara entre los paréntesis, con su tipo. El valor que pones en la llamada se llama **argumento**.

```cpp run
#include <iostream>

void printRow(int size) {
    for (int i = 0; i < size; i++) {
        std::cout << "*";
    }
    std::cout << '\n';
}

int main() {
    printRow(3);
    printRow(1);
    printRow(5);
    return 0;
}
```

Predice antes de ejecutar: ¿cuántos asteriscos tiene cada línea?

En cada llamada, `size` toma el valor del argumento: primero 3, luego 1, luego 5. Si hay varios parámetros, se separan con comas, y los argumentos se asignan en el mismo orden.

## return: devolver un resultado

Una función puede calcular un valor y **devolverlo** con `return`. El tipo que va delante del nombre dice qué devuelve: `int`, `double`, `bool`, `std::string`...

```cpp run
#include <iostream>

int square(int n) {
    return n * n;
}

double average(int a, int b) {
    return (a + b) / 2.0;
}

int main() {
    int s = square(4);
    std::cout << s << '\n';
    std::cout << square(3) + square(2) << '\n';
    std::cout << average(7, 8) << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿qué tres valores salen?

La llamada `square(4)` se sustituye por lo que devuelve, `16`. Por eso puedes guardarla en una variable, imprimirla o usarla en una cuenta. `return` además termina la función en ese momento: lo que haya debajo no se ejecuta.

## Devolver un bool

Las funciones que responden "sí o no" devuelven `bool` y se usan directamente en un `if`.

```cpp run
#include <iostream>

bool isEven(int n) {
    return n % 2 == 0;
}

int main() {
    for (int i = 1; i <= 4; i++) {
        if (isEven(i)) {
            std::cout << i << " even" << '\n';
        } else {
            std::cout << i << " odd" << '\n';
        }
    }
    return 0;
}
```

Predice antes de ejecutar: ¿qué palabra acompaña a cada número?

## El molde, por fin

Ahora entiendes `int main()`: es una función que se llama `main`, no recibe parámetros y devuelve un `int`. El sistema la llama al arrancar el programa, y `return 0;` le devuelve un 0 que significa "todo bien".

## Imprimir o devolver

Una función que imprime muestra algo en pantalla, pero no te da el valor para seguir calculando. Una que devuelve te da el valor y tú decides qué hacer con él. Regla práctica: los cálculos devuelven, y `main` imprime.

## Errores típicos

Llamar a una función definida **después** de `main`:

```text
main.cpp:4:18: error: 'square' was not declared in this scope
```

C++ todavía no la conoce en ese punto. Arreglo: mueve la función encima de `main`.

Pasar menos argumentos de los que pide:

```text
main.cpp:8:21: error: too few arguments to function 'int add(int, int)'
main.cpp:3:5: note: declared here
```

`add` pide dos `int` y le diste uno. La nota señala dónde está definida para que veas qué parámetros espera.

Usar el resultado de una función `void`:

```text
main.cpp:8:18: error: void value not ignored as it ought to be
```

La función no devuelve nada, así que no puedes guardarlo en una variable. Cambia `void` por el tipo correcto y añade `return`.

Olvidar `return` en una función que devuelve algo: compila, pero el valor que sale no tiene sentido. Dojo no avisa. Con `g++ -Wall` verías `warning: control reaches end of non-void function`. Arreglo: asegúrate de que todos los caminos terminan con `return`.

## Palabras nuevas

- **Función**: trozo de código con nombre que puedes llamar. Ejemplo: `square`.
- **Definir**: escribir la función con su tipo, nombre, parámetros y bloque.
- **Llamar**: usar la función. Ejemplo: `square(4)`.
- **Parámetro**: variable que recibe la función. Ejemplo: `int n`.
- **Argumento**: valor que pasas en la llamada. Ejemplo: el `4` de `square(4)`.
- **`return`**: devuelve un valor y termina la función.
- **`void`**: la función no devuelve nada.
- **Tipo de retorno**: el tipo delante del nombre. Ejemplo: `int` en `int square(int n)`.
