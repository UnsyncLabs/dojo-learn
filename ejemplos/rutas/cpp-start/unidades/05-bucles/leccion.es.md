<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Bucles

Imagina imprimir los números del 1 al 1000 con mil líneas de `std::cout`. Un **bucle** repite un bloque de instrucciones las veces que haga falta. Cada repetición se llama **iteración**.

## while: repetir mientras se cumpla

`while` funciona como un `if` que se repite: comprueba la condición, ejecuta el bloque y vuelve a comprobar. Para cuando la condición es falsa.

```cpp run
#include <iostream>

int main() {
    int count = 3;
    while (count > 0) {
        std::cout << count << '\n';
        count = count - 1;
    }
    std::cout << "go" << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿qué números salen y en qué orden? ¿Sale el 0?

Dentro del bloque algo tiene que cambiar la condición. Aquí, `count = count - 1` la acerca a falso en cada vuelta. Sin esa línea el bucle no terminaría nunca.

## Formas cortas: ++, -- y +=

Cambiar una variable en el bucle es tan común que hay atajos:

- `count++` es lo mismo que `count = count + 1`.
- `count--` es lo mismo que `count = count - 1`.
- `total += 5` es lo mismo que `total = total + 5`. También existen `-=`, `*=` y `/=`.

## for: repetir un número conocido de veces

Cuando sabes cuántas vueltas quieres, `for` junta las tres piezas en una línea: inicio; condición; paso.

```cpp run
#include <iostream>

int main() {
    for (int i = 1; i <= 5; i++) {
        std::cout << i << " ";
    }
    std::cout << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿sale el 5? ¿Y si cambias `<=` por `<`?

Se lee así: "empieza con `i` en 1; mientras `i <= 5`, ejecuta el bloque; después de cada vuelta, suma 1 a `i`". La variable `i` solo existe dentro del `for`.

## Contadores

Un **contador** es una variable que empieza en 0 y suma 1 cada vez que pasa algo. Sirve para responder "¿cuántos...?".

```cpp run
#include <iostream>

int main() {
    int multiples = 0;
    for (int i = 1; i <= 20; i++) {
        if (i % 3 == 0) {
            multiples++;
        }
    }
    std::cout << multiples << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿cuántos múltiplos de 3 hay entre 1 y 20?

Fíjate en dónde está cada cosa: el contador se crea **antes** del bucle (si no, volvería a 0 en cada vuelta) y se imprime **después** (si no, saldría muchas veces).

## Acumuladores

Un **acumulador** es parecido, pero en vez de sumar 1 suma un valor. Sirve para totales.

Este ejemplo **necesita entrada**: primero cuántos números vienen y luego los números. Prueba con `3`, `10`, `20` y `5`, uno por línea.

```cpp run
#include <iostream>

int main() {
    int n;
    std::cin >> n;
    int total = 0;
    for (int i = 0; i < n; i++) {
        int value;
        std::cin >> value;
        total += value;
    }
    std::cout << total << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿cuánto vale `total` al final? ¿Y si el primer número es `0`?

`for (int i = 0; i < n; i++)` da exactamente `n` vueltas: empieza en 0 y para antes de llegar a `n`. Es la forma más habitual de "repetir n veces" en C++.

## Leer hasta un valor de parada

A veces no sabes cuántos datos llegan, pero sí cuál marca el final. Ese valor se llama **centinela**. Lee antes del bucle y vuelve a leer al final de cada vuelta.

```cpp
int value;
std::cin >> value;
while (value != 0) {
    // use value
    std::cin >> value;
}
```

## Errores típicos

Bucle infinito: si la condición nunca se vuelve falsa, el programa no termina. No hay mensaje del compilador. Dojo corta la ejecución y muestra:

```text
⏱ tiempo agotado, ¿un bucle que nunca termina?
```

Revisa que algo dentro del bloque acerque la condición a falso (por ejemplo, que no falte `count--`).

Usar la variable del `for` fuera de él:

```text
main.cpp:7:18: error: 'i' was not declared in this scope
```

`i` solo existe dentro del `for`. Si necesitas el valor después, crea la variable antes del bucle.

Una vuelta de más o de menos: `i <= n` con `i = 0` da `n + 1` vueltas. No hay mensaje, pero el resultado sale mal. Elige `i = 0; i < n` o `i = 1; i <= n`, y no mezcles.

Un `;` después del paréntesis, `for (int i = 0; i < 3; i++);`, hace que el bucle repita "nada" y el bloque de debajo se ejecute una sola vez.

## Palabras nuevas

- **Bucle**: bloque que se repite. Ejemplo: `while`, `for`.
- **Iteración**: cada vuelta del bucle.
- **`++` / `--`**: sumar / restar 1. Ejemplo: `i++`.
- **`+=`**: sumar a lo que ya hay. Ejemplo: `total += value;`.
- **Contador**: variable que cuenta cuántas veces pasa algo.
- **Acumulador**: variable que va sumando valores para un total.
- **Centinela**: valor especial que marca el final de los datos. Ejemplo: `0`.
- **Bucle infinito**: bucle cuya condición nunca se vuelve falsa.
